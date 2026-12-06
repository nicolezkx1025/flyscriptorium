# -*- coding: utf-8 -*-
"""LIF 仿真引擎（纯 numpy，无 scipy）。

网络是 139,255 个神经元、约 1,500 万条连接。每一步要算一次
稀疏矩阵乘向量 —— 这里用 bincount 实现，避免引入 scipy：

    I = bincount(post, weights = w * s[pre], minlength = N)

`pre`/`post`/`w` 是三个连续数组，缓存友好。单步成本 ≈ 读 3 × 1500 万个
float32。在普通笔记本上大约 40–70 ms，所以 120 ms 生物时间 ≈ 10 s 墙钟。

单位约定（工程单位，不追求物理精确）：
- 膜电位 mV；时间 ms；
- 突触权重是"每单位发放给突触后贡献的 mV/ms"；
- `gain` 是全局放大系数，由 `calibrate()` 在一段无输入仿真里调到
  自发发放率 1–5 Hz —— 真实果蝇在静息时也很安静。
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np

from .network import Network


@dataclass
class SimConfig:
    dt: float = 1.0
    tau_m: float = 20.0
    tau_syn: float = 5.0
    v_rest: float = -65.0
    v_th: float = -50.0
    v_reset: float = -70.0
    refractory: float = 2.0
    noise: float = 1.2          # mV / sqrt(ms)
    gain: float = 1.0
    # 紧张性输入：真实脑子从不"关着"。一点恒定的去极化让网络停在
    # 低发放率的可兴奋状态，而不是要么全灭、要么癫痫。
    tonic: float = 0.0
    # 适应：每次发放后有一个慢电流把膜电位往回拉。真实神经元有，
    # 这里更重要的是它让网络不进入癫痫式的饱和发放。
    adapt: float = 0.9
    tau_adapt: float = 150.0
    seed: int = 0


@dataclass
class Spikes:
    t: np.ndarray = field(default_factory=lambda: np.empty(0, np.float32))
    idx: np.ndarray = field(default_factory=lambda: np.empty(0, np.int32))

    def __len__(self) -> int:
        return int(self.t.size)

    def rate(self, n: int, mask: np.ndarray, ms: float) -> np.ndarray:
        """mask 内神经元的发放率（Hz）。"""
        if ms <= 0:
            return np.zeros(n, np.float32)
        counts = np.bincount(self.idx, minlength=n).astype(np.float32)
        counts[~mask] = 0.0
        return counts / (ms / 1000.0)


class LifSim:
    def __init__(self, net: Network, cfg: SimConfig | None = None):
        self.net = net
        self.cfg = cfg or SimConfig()
        c = self.cfg
        self.n = net.n
        self.v = np.full(self.n, c.v_rest, np.float32)
        self.s = np.zeros(self.n, np.float32)
        self.a = np.zeros(self.n, np.float32)
        self.ref = np.zeros(self.n, np.float32)
        self._decay = float(np.exp(-c.dt / c.tau_syn))
        self._adapt_decay = float(np.exp(-c.dt / c.tau_adapt))
        self._leak = np.float32(c.dt / c.tau_m)
        self.rng = np.random.default_rng(c.seed)
        # 每个神经元属于哪个群体（掩码缓存）
        self.pop_masks = {p: (net.pop == p) for p in np.unique(net.pop)}
        self.spikes: list[tuple[float, np.ndarray]] = []
        self.last_step_ms = 0.0
        self._build_csr()

    def _build_csr(self) -> None:
        """按突触前神经元把边排好。

        15M 条边，但每一步只有百分之几的神经元在发放。按 pre 排序后，
        只需要处理"发放了的那些神经元"的出边，而不是扫全部 1500 万条。
        """
        net = self.net
        order = np.argsort(net.pre, kind="stable")
        self._pre_sorted = net.post[order].astype(np.int32)
        self._w_sorted = net.weight[order].astype(np.float32)
        counts = np.bincount(net.pre, minlength=self.n)
        self._indptr = np.zeros(self.n + 1, dtype=np.int64)
        np.cumsum(counts, out=self._indptr[1:])

    def rebuild(self) -> None:
        """网络被追加了结构边之后调用。"""
        self._build_csr()

    # ── 一步 ────────────────────────────────────────────────────────
    def step(self, drive: np.ndarray | None = None) -> np.ndarray:
        c = self.cfg
        rows = np.flatnonzero(self.s)
        if rows.size:
            starts = self._indptr[rows]
            cnt = self._indptr[rows + 1] - starts
            total = int(cnt.sum())
            if total > 0:
                offsets = np.arange(total, dtype=np.int64)
                flat = np.repeat(starts, cnt) + (offsets - np.repeat(np.cumsum(cnt) - cnt, cnt))
                vals = self._w_sorted[flat] * np.repeat(self.s[rows], cnt)
                current = np.bincount(self._pre_sorted[flat], weights=vals,
                                      minlength=self.n).astype(np.float32)
            else:
                current = np.zeros(self.n, np.float32)
        else:
            current = np.zeros(self.n, np.float32)
        if drive is not None:
            current += drive
        if c.tonic:
            current += np.float32(c.tonic)
        # 适应电流（负反馈）
        current -= self.a
        self.s *= self._decay
        self.a *= self._adapt_decay
        noise = (self.rng.standard_normal(self.n, dtype=np.float32)
                 * np.float32(c.noise * np.sqrt(c.dt)))
        self.v += np.float32(-c.dt) * (self.v - c.v_rest) / np.float32(c.tau_m)
        self.v += current * np.float32(c.gain * c.dt)
        self.v += noise
        self.ref -= np.float32(c.dt)
        fired = (self.v >= c.v_th) & (self.ref <= 0)
        if fired.any():
            self.v[fired] = c.v_reset
            self.ref[fired] = c.refractory
            self.s[fired] += 1.0
            self.a[fired] += np.float32(c.adapt)
        return fired

    # ── 一段 ────────────────────────────────────────────────────────
    def run(self, ms: float, drive_fn=None, record: bool = True) -> Spikes:
        c = self.cfg
        steps = int(round(ms / c.dt))
        t0 = time.time()
        out_t: list[np.ndarray] = []
        out_i: list[np.ndarray] = []
        for k in range(steps):
            t = k * c.dt
            drive = drive_fn(t) if drive_fn is not None else None
            fired = self.step(drive)
            if record and fired.any():
                idx = np.flatnonzero(fired)
                out_t.append(np.full(idx.size, t, np.float32))
                out_i.append(idx.astype(np.int32))
        self.last_step_ms = (time.time() - t0) * 1000.0 / max(steps, 1)
        if not record or not out_t:
            return Spikes()
        return Spikes(t=np.concatenate(out_t), idx=np.concatenate(out_i))

    # ── 校准 ────────────────────────────────────────────────────────
    def calibrate(self, target_hz: tuple[float, float] = (1.0, 5.0),
                  ms: float = 80.0, verbose: bool = True) -> float:
        """把 gain 调到自发发放率落在 target_hz。返回最终 gain。

        真实果蝇静息时极安静；一个 15 Hz 的"静息脑"是仿真没调好的症状。
        """
        lo, hi = 0.05, 4.0
        best = self.cfg.gain
        for _ in range(7):
            mid = (lo + hi) / 2
            self.cfg.gain = mid
            self.reset()
            sp = self.run(ms, record=True)
            hz = len(sp) / (self.n * ms / 1000.0)
            if verbose:
                print(f"[calibrate] gain={mid:.4f}  spontaneous={hz:.2f} Hz")
            if hz < target_hz[0]:
                lo = mid
                best = mid
            elif hz > target_hz[1]:
                hi = mid
            else:
                best = mid
                break
        self.cfg.gain = best
        self.reset()
        return best

    def reset(self) -> None:
        self.v.fill(self.cfg.v_rest)
        self.s.fill(0.0)
        self.a.fill(0.0)
        self.ref.fill(0.0)
        self.spikes.clear()
