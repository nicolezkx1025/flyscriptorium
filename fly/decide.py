# -*- coding: utf-8 -*-
"""岔口决策：让回路自己选。

一个岔口有 k 个候选（2 或 3）。每个候选分配三组神经元：

    S_i  128 个感觉神经元     —— 候选的文字模式从这里注入
    R_i  256 个局部中间神经元 —— 候选自己的接力池
    D_i   32 个下行神经元     —— 读出：这一组谁发放得多，谁赢

另有一个共享的抑制池 H（512 个局部中间神经元），从所有 R 接收兴奋，
向所有 R 和 D 投射抑制。这就是一个赢者通吃的回路：
候选越强，越能压住别人；抑制越强，越只有一个能站住。

这些结构边被**追加**在 1,500 万条背景连接之上 —— 背景照常发放，
给决策提供噪声与上下文。不是把背景关掉再算一个小网络。
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from . import encode
from .network import Network, POP
from .sim import LifSim, SimConfig, Spikes

# 结构边的权重（在这个模型里，1 单位 ≈ 1 mV/ms 的突触后推动）
W_S_R = 12.0
W_R_D = 14.0
W_R_H = 6.0
W_H_R = -14.0
W_H_D = -4.0
W_D_SELF = 8.0    # 读出组自兴奋：赢家锁住自己
W_D_CROSS = -30.0  # 读出组之间横向抑制：这就是"竞争"本身
DRIVE = 6.0
PULSE = 50.0


@dataclass
class Candidate:
    key: str
    text: str
    mood: tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0)
    drive: float = 1.0


@dataclass
class Decision:
    node: str
    winner: int
    scores: list[float]
    counts: list[int]
    rates: list[float]
    mood_state: list[float]
    ms: float
    spikes: Spikes = field(repr=False, default_factory=Spikes)
    candidates: list[str] = field(default_factory=list)

    @property
    def key(self) -> str:
        return self.candidates[self.winner] if self.candidates else ""


class DecisionEngine:
    def __init__(self, net: Network, cfg: SimConfig | None = None,
                 seed: int = 0, verbose: bool = False):
        self.net = net
        self.cfg = cfg or SimConfig(seed=seed, gain=0.28, tonic=1.2, adapt=3.0, noise=1.0)
        self.sim = LifSim(net, self.cfg)
        self.rng = np.random.default_rng(seed + 991)
        self.verbose = verbose
        self.mood = np.zeros(4, np.float32)
        self.history: list[Decision] = []
        self._allocate()
        self._augment()
        # MBON 读出矩阵：4 维效价 = 随机投影 + tanh
        self._mbon = self.rng.standard_normal((4, net.n)).astype(np.float32) * 0.02

    # ── 分配神经元 ──────────────────────────────────────────────────
    def _allocate(self) -> None:
        net = self.net
        rng = self.rng
        sensory = rng.permutation(np.flatnonzero(net.pop == POP["sensory"]))
        local = rng.permutation(np.flatnonzero(net.pop == POP["local"]))
        dn = rng.permutation(np.flatnonzero(net.pop == POP["dn"]))
        self.S = sensory[: 3 * 128].reshape(3, 128)
        self.R = local[: 3 * 256].reshape(3, 256)
        self.D = dn[: 3 * 32].reshape(3, 32)
        self.H = local[3 * 256: 3 * 256 + 512]
        if self.verbose:
            print(f"[decide] groups: S{self.S.shape} R{self.R.shape} D{self.D.shape} H{self.H.size}")

    # ── 追加结构边 ──────────────────────────────────────────────────
    def _augment(self) -> None:
        net = self.net
        rng = self.rng
        pre_parts, post_parts, w_parts = [net.pre], [net.post], [net.weight]

        def add(pre: np.ndarray, post: np.ndarray, w: float) -> None:
            pre_parts.append(pre.astype(np.int32))
            post_parts.append(post.astype(np.int32))
            w_parts.append(np.full(pre.size, w, np.float32))

        for i in range(3):
            s, r, d = self.S[i], self.R[i], self.D[i]
            # S -> R：每个感觉神经元连 10 个接力
            add(np.repeat(s, 10), rng.choice(r, size=s.size * 10), W_S_R)
            # R -> D：每个接力连 4 个下行神经元
            add(np.repeat(r, 4), rng.choice(d, size=r.size * 4), W_R_D)
            # R -> H：每个接力连 2 个抑制中间神经元
            add(np.repeat(r, 2), rng.choice(self.H, size=r.size * 2), W_R_H)
            # H -> R：每个抑制神经元连 8 个接力（全局抑制）
            add(np.repeat(self.H, 8), rng.choice(r, size=self.H.size * 8), W_H_R)
            # H -> D：抑制神经元压住所有读出（弱：读出主要靠自兴奋锁定）
            add(np.repeat(self.H, 4), rng.choice(d, size=self.H.size * 4), W_H_D)
            # D -> D 组内自兴奋
            add(np.repeat(d, 4), rng.choice(d, size=d.size * 4), W_D_SELF)

        # D 组之间两两横向抑制：读出层自己的竞争
        for i in range(3):
            for j in range(3):
                if i == j:
                    continue
                add(np.repeat(self.D[i], self.D[j].size),
                    np.tile(self.D[j], self.D[i].size), W_D_CROSS)

        self.net = Network(
            n=net.n,
            pre=np.concatenate(pre_parts),
            post=np.concatenate(post_parts),
            weight=np.concatenate(w_parts),
            pop=net.pop,
            module=net.module,
            meta={**net.meta, "structured_edges": int(sum(p.size for p in pre_parts[1:]))},
        )
        self.sim.net = self.net
        self.sim.rebuild()
        if self.verbose:
            print(f"[decide] +{self.net.meta['structured_edges']} structured edges "
                  f"(total {self.net.pre.size})")

    # ── 一次决策 ────────────────────────────────────────────────────
    def decide(self, candidates: list[Candidate], node: str = "",
               ms: float = 120.0, warmup: float = 20.0,
               readout: float = 25.0) -> Decision:
        k = len(candidates)
        assert 2 <= k <= 3, "2 or 3 candidates"
        self.sim.reset()
        # 候选与神经元组的对应关系按节点名轮换：否则第一个候选永远占着
        # 同一组神经元，赢家会被"接线位置"而不是文本决定。
        offset = int.from_bytes(encode.fingerprint(node)[:2], "little") % 3
        groups = [(i + offset) % 3 for i in range(k)]
        pats = [encode.pattern(c.text) for c in candidates]
        # 每个候选拿到的总驱动相同：差别在**空间模式**，不在强度。
        # 强度上做差就成了"谁声音大谁赢"，那不是神经竞争。
        pats = [p / float(p.mean() + 1e-6) for p in pats]
        gains = [float(np.dot(np.asarray(c.mood, np.float32), self.mood)) for c in candidates]

        def drive_fn(t: float) -> np.ndarray | None:
            if t < warmup or t > warmup + PULSE:
                return None
            d = np.zeros(self.net.n, np.float32)
            for i in range(k):
                amp = DRIVE * pats[i] * candidates[i].drive
                # 作者标的气质 × 果蝇的神经状态：最多 ±18% 的偏置
                amp = amp * (1.0 + 0.18 * np.tanh(gains[i]))
                d[self.S[groups[i]]] += amp
            return d

        spikes = self.sim.run(ms, drive_fn=drive_fn)
        t0 = warmup
        late = spikes.t >= t0
        idx_late = spikes.idx[late]
        counts = [int(np.isin(idx_late, self.D[groups[i]]).sum()) for i in range(k)]
        denom = max(sum(counts), 1)
        scores = [c / denom for c in counts]
        rates = [c / (self.D.shape[1] * (ms - t0) / 1000.0) for c in counts]
        winner = int(np.argmax(counts))
        if counts.count(max(counts)) > 1:
            # 平手：谁先凑够 6 个脉冲，谁算赢
            first = []
            for i in range(k):
                hit = spikes.t[np.isin(spikes.idx, self.D[groups[i]])]
                first.append(float(hit[5]) if hit.size >= 6 else 1e9)
            winner = int(np.argmin(first))
        # 效价：整个 DN 群体的随机投影，不是标量奖励
        dn_rate = np.bincount(spikes.idx[spikes.idx < self.net.n],
                              minlength=self.net.n).astype(np.float32)
        v = np.tanh(self._mbon @ dn_rate / 50.0)
        self.mood = (0.92 * self.mood + 0.08 * v).astype(np.float32)

        dec = Decision(
            node=node, winner=winner, scores=scores, counts=counts, rates=rates,
            mood_state=[float(x) for x in self.mood], ms=ms, spikes=spikes,
            candidates=[c.key for c in candidates],
        )
        self.history.append(dec)
        return dec


if __name__ == "__main__":
    import argparse, json, time

    from .network import load_or_build

    ap = argparse.ArgumentParser()
    ap.add_argument("--texts", nargs="+", default=["她推开窗，霜落在纸上。", "她把纸翻过来，背面是空的。", "她什么也没做。"])
    ap.add_argument("--ms", type=float, default=120)
    args = ap.parse_args()
    net = load_or_build(verbose=True)
    eng = DecisionEngine(net, verbose=True)
    t = time.time()
    cands = [Candidate(key=str(i), text=s) for i, s in enumerate(args.texts)]
    dec = eng.decide(cands, node="demo", ms=args.ms)
    print(f"decision took {time.time() - t:.1f}s")
    print(json.dumps({
        "winner": dec.winner, "scores": dec.scores, "counts": dec.counts,
        "rates": [round(r, 1) for r in dec.rates], "mood": dec.mood_state,
        "spikes": len(dec.spikes),
    }, ensure_ascii=False, indent=2))
