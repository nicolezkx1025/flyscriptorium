# -*- coding: utf-8 -*-
"""FLYSCRIPTORIUM — 果蝇连接组尺度 LIF 网络：构建与装载。

这个模块只做一件事：把 139,255 个神经元、约 15,091,983 条化学连接
装配成三个数组（pre, post, weight），并且**可复现**。

它不是逐突触连接组。见 docs/白皮书.md §2：度分布、E/I、模块划分、
部分点名回路按 FAFB v783 的公开统计拟合；连线由配置模型生成，
再在其中嵌入决策用的结构化子回路。

设计取舍：
- 只用 numpy。没有 scipy，所以稀疏乘自己写（见 sim.py）。
- 边按 (pre, post, w) 存成三个连续数组；重复的 (pre, post) 保留，
  那是多突触，真实脑子里本来就有。
- 所有随机性来自一个 seed。
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATS = os.path.join(HERE, "data", "stats", "flywire_v783.json")
NETDIR = os.path.join(HERE, "data", "net")

# ── 群体编号（决定谁是谁） ────────────────────────────────────────────
POP = {
    "sensory": 0,
    "local": 1,
    "kc": 2,
    "mbon": 3,
    "dan": 4,
    "dn": 5,
    "motor": 6,
    "background": 7,
}
POP_NAMES = {v: k for k, v in POP.items()}


@dataclass
class Network:
    n: int
    pre: np.ndarray      # int32
    post: np.ndarray     # int32
    weight: np.ndarray   # float32, nS; 负数 = 抑制
    pop: np.ndarray      # uint8, 每个神经元属于哪个群体
    module: np.ndarray   # uint8, 解剖模块
    meta: dict

    def validate(self) -> None:
        """Raise ValueError when the in-memory network violates its data contract."""
        if self.n <= 0:
            raise ValueError("network.n must be positive")
        arrays = {
            "pre": self.pre, "post": self.post, "weight": self.weight,
        }
        for name, arr in arrays.items():
            if arr.ndim != 1:
                raise ValueError(f"network.{name} must be one-dimensional")
        if not (self.pre.size == self.post.size == self.weight.size):
            raise ValueError("pre, post and weight must have equal lengths")
        if self.pop.shape != (self.n,) or self.module.shape != (self.n,):
            raise ValueError("pop and module must contain one value per neuron")
        if self.pre.size and (self.pre.min() < 0 or self.post.min() < 0
                              or self.pre.max() >= self.n or self.post.max() >= self.n):
            raise ValueError("edge endpoint outside [0, network.n)")
        if not np.isfinite(self.weight).all():
            raise ValueError("synaptic weights must be finite")
        if self.meta.get("not_a_real_connectome") is not True:
            raise ValueError("network metadata must explicitly mark this as a surrogate")

    def save(self, path: str) -> None:
        self.validate()
        np.savez_compressed(
            path,
            pre=self.pre, post=self.post, weight=self.weight,
            pop=self.pop, module=self.module,
        )
        with open(path + ".json", "w", encoding="utf-8") as fh:
            json.dump(self.meta, fh, ensure_ascii=False, indent=2)

    @staticmethod
    def load(path: str) -> "Network":
        with np.load(path, allow_pickle=False) as z:
            pre = z["pre"]
            post = z["post"]
            weight = z["weight"]
            pop = z["pop"]
            module = z["module"]
        with open(path + ".json", encoding="utf-8") as fh:
            meta = json.load(fh)
        return Network(
            n=int(meta["n"]),
            pre=pre, post=post, weight=weight,
            pop=pop, module=module, meta=meta,
        )
        net.validate()
        return net

    def summary(self) -> str:
        rows = []
        for pid, name in sorted(POP_NAMES.items()):
            mask = self.pop == pid
            rows.append(f"  {name:10s} {int(mask.sum()):>7d}")
        deg = np.bincount(self.post, minlength=self.n)
        return (
            f"FLYSCRIPTORIUM network\n"
            f"  neurons   {self.n:>7d}\n"
            f"  synapses  {self.pre.size:>7d}\n"
            f"  mean in-degree {deg.mean():.1f}  max {deg.max()}\n"
            f"  inhibitory {100.0 * (self.weight < 0).mean():.1f} %\n"
            + "\n".join(rows)
        )


def _lognormal_degrees(rng: np.random.Generator, n: int, mean_degree: float,
                       sigma: float = 0.85) -> np.ndarray:
    """每个神经元的出度：对数正态，期望 = mean_degree，总数精确等于 mean_degree*n。

    拟合对象是 FAFB 的度分布：中位数远低于均值，尾部很长（少数枢纽神经元
    有上千个伙伴）。用 lognormal 而不是纯幂律，因为实测更接近它。
    """
    mu = np.log(mean_degree) - 0.5 * sigma ** 2
    raw = rng.lognormal(mu, sigma, n)
    target = int(round(mean_degree * n))
    deg = np.maximum(1, np.round(raw * target / raw.sum()).astype(np.int64))
    diff = target - int(deg.sum())
    for _ in range(8):
        if diff == 0:
            break
        if diff > 0:
            idx = rng.integers(0, n, size=diff)
            np.add.at(deg, idx, 1)
        else:
            cand = np.flatnonzero(deg > 1)
            if cand.size == 0:
                break
            pick = rng.choice(cand, size=min(-diff, cand.size), replace=False)
            deg[pick] -= 1
        diff = target - int(deg.sum())
    return deg


def _assign_modules(rng: np.random.Generator, n: int, stats: dict) -> np.ndarray:
    """把神经元分到 12 个解剖模块，份额来自 FAFB 的细胞数普查。"""
    mods = stats["modules"]
    shares = np.array([m["share"] for m in mods], dtype=np.float64)
    shares = shares / shares.sum()
    counts = np.floor(shares * n).astype(np.int64)
    counts[-1] += n - counts.sum()
    labels = np.repeat(np.arange(len(mods), dtype=np.uint8), counts)
    rng.shuffle(labels)
    return labels


def _assign_pops(rng: np.random.Generator, n: int, stats: dict,
                 module: np.ndarray) -> np.ndarray:
    """群体划分：按真实细胞数给关键群体，其余按比例填到 local/background。

    sensory 1,024 / kc 2,300 / mbon 68 / dan 260 / dn 1,300 / motor 1,024
    这些数字不是装饰：它们决定决策回路的形状。
    """
    pop = np.full(n, POP["background"], dtype=np.uint8)
    order = rng.permutation(n)
    cursor = 0

    def take(k: int, pid: int) -> None:
        nonlocal cursor
        pop[order[cursor:cursor + k]] = pid
        cursor += k

    take(1024, POP["sensory"])
    take(int(stats.get("kenyon_cells", 2300)), POP["kc"])
    take(int(stats.get("mbon", 68)), POP["mbon"])
    take(int(stats.get("dan", 260)), POP["dan"])
    take(int(stats.get("descending_neurons", 1300)), POP["dn"])
    take(1024, POP["motor"])
    take(int(stats.get("local_interneurons", 30000)), POP["local"])
    # 余下的是 background
    return pop


def _inhibitory(rng: np.random.Generator, pop: np.ndarray, n: int,
                fraction: float) -> np.ndarray:
    """谁是抑制性的。局部中间神经元几乎全抑制，KC/DN 里也有 GABA 能的。"""
    inh = np.zeros(n, dtype=bool)
    local = np.flatnonzero(pop == POP["local"])
    inh[local] = rng.random(local.size) < 0.95
    rest = np.flatnonzero(~inh)
    need = int(round(fraction * n)) - int(inh.sum())
    if need > 0:
        pick = rng.choice(rest, size=min(need, rest.size), replace=False)
        inh[pick] = True
    return inh


def _match_within_module(rng: np.random.Generator, out_idx: np.ndarray,
                         in_idx: np.ndarray, module: np.ndarray,
                         within: float) -> tuple[np.ndarray, np.ndarray]:
    """把出/入短线按模块配对：`within` 比例的边落在同一模块内，其余全局配。

    这一步保证"模块度"这个解剖事实，同时不改变每个神经元的度。
    """
    out_by = {m: np.flatnonzero(module[out_idx] == m) for m in range(int(module.max()) + 1)}
    in_by = {m: np.flatnonzero(module[in_idx] == m) for m in range(int(module.max()) + 1)}
    # 每个模块实际能配多少：两侧短线的较小者
    take = {m: int(min(len(out_by[m]), len(in_by[m])) * within) for m in out_by}
    src_parts, dst_parts = [], []
    used_out = np.zeros(out_idx.size, dtype=bool)
    used_in = np.zeros(in_idx.size, dtype=bool)
    for m, k in take.items():
        if k <= 0:
            continue
        oi = out_by[m][:k]
        ii = in_by[m][rng.permutation(len(in_by[m]))[:k]]
        src_parts.append(oi)
        dst_parts.append(ii)
        used_out[oi] = True
        used_in[ii] = True
    # 其余：全局随机配对，长度一致（出度总数 == 入度总数）
    rest_out = np.flatnonzero(~used_out)
    rest_in = np.flatnonzero(~used_in)
    k = min(rest_out.size, rest_in.size)
    if k > 0:
        src_parts.append(rest_out[:k])
        dst_parts.append(rest_in[rng.permutation(rest_in.size)[:k]])
    pre = out_idx[np.concatenate(src_parts)]
    post = in_idx[np.concatenate(dst_parts)]
    return pre, post


def build(seed: int = 20261126, n: int | None = None,
          edges: int | None = None, within: float = 0.42,
          verbose: bool = True) -> Network:
    with open(STATS, encoding="utf-8") as fh:
        stats = json.load(fh)
    n = int(stats["neuron_count"] if n is None else n)
    edges = int(stats["modeled_connections"] if edges is None else edges)
    required = (1024 + int(stats.get("kenyon_cells", 2300))
                + int(stats.get("mbon", 68)) + int(stats.get("dan", 260))
                + int(stats.get("descending_neurons", 1300)) + 1024
                + int(stats.get("local_interneurons", 30000)))
    if n < required:
        raise ValueError(f"n={n} is too small for configured populations (need at least {required})")
    if edges <= 0:
        raise ValueError("edges must be positive")
    if not 0.0 <= within <= 1.0:
        raise ValueError("within must be between 0 and 1")
    rng = np.random.default_rng(seed)

    if verbose:
        print(f"[network] {n} neurons, target {edges} synapses, seed {seed}")

    module = _assign_modules(rng, n, stats)
    pop = _assign_pops(rng, n, stats, module)
    inh = _inhibitory(rng, pop, n, float(stats["inhibitory_fraction"]))

    mean_out = edges / n
    out_deg = _lognormal_degrees(rng, n, mean_out)
    in_deg = _lognormal_degrees(rng, n, mean_out)
    # 两侧短线数可能差几个（取整残差）；_match_within_module 取两侧较小者配对。

    out_idx = np.repeat(np.arange(n, dtype=np.int32), out_deg)
    in_idx = np.repeat(np.arange(n, dtype=np.int32), in_deg)
    rng.shuffle(in_idx)
    pre, post = _match_within_module(rng, out_idx, in_idx, module, within)
    if pre.size > edges:  # 取前 edges 条，保持度分布（近似）
        keep = rng.choice(pre.size, size=edges, replace=False)
        pre, post = pre[keep], post[keep]

    # 权重：对数正态，均值 1.5 mV/ms（一次突触前发放给突触后约 1.5 mV 的
    # 峰值推动）。抑制性突触取负，并且再放大 1.5 倍 —— E/I 的平衡靠这个，
    # 而不是靠数量：抑制性神经元只占 38%，却要压住 62% 的兴奋。
    w = rng.lognormal(np.log(1.5) - 0.5 * 0.6 ** 2, 0.6, pre.size).astype(np.float32)
    w *= np.where(inh[pre], -1.5, 1.0)
    w = w.astype(np.float32)

    meta = {
        "seed": seed,
        "n": n,
        "edges": int(pre.size),
        "within_module_fraction": within,
        "mean_in_degree": float(edges / n),
        "inhibitory_fraction": float(inh.mean()),
        "stats_source": "data/stats/flywire_v783.json",
        "populations": {k: int((pop == v).sum()) for k, v in POP.items()},
        "built_by": "fly.network.build",
        "not_a_real_connectome": True,
    }
    net = Network(n=n, pre=pre, post=post, weight=w, pop=pop, module=module, meta=meta)
    net.validate()
    if verbose:
        print(net.summary())
    return net


def load_or_build(seed: int = 20261126, verbose: bool = True) -> Network:
    os.makedirs(NETDIR, exist_ok=True)
    path = os.path.join(NETDIR, "surrogate_v783.npz")
    if os.path.exists(path) and os.path.exists(path + ".json"):
        net = Network.load(path)
        if verbose:
            print(f"[network] loaded {path}")
        return net
    net = build(seed=seed, verbose=verbose)
    net.save(path)
    if verbose:
        print(f"[network] saved {path}")
    return net


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20261126)
    ap.add_argument("--n", type=int, default=None)
    ap.add_argument("--edges", type=int, default=None)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    if args.force:
        net = build(seed=args.seed, n=args.n, edges=args.edges)
        os.makedirs(NETDIR, exist_ok=True)
        net.save(os.path.join(NETDIR, "surrogate_v783.npz"))
    else:
        load_or_build(seed=args.seed)
