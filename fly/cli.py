# -*- coding: utf-8 -*-
"""FLYSCRIPTORIUM 命令行。

    python -m fly.cli net            重建连接组尺度的替代网络
    python -m fly.cli run            让神经动力学选择一本书的路径（默认 1-6 章）
    python -m fly.cli run --chapters 1 2  只写前两章（调试用）
    python -m fly.cli info           看看网络里有什么
"""
from __future__ import annotations

import argparse
import json
import os
import time

from .network import NETDIR, Network, load_or_build
from .sim import SimConfig
from .decide import DecisionEngine
from .story import Chapter, walk
from .book import build_events, char_to_key, save_spikes

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "out")


def _engine(net: Network, seed: int, verbose: bool) -> DecisionEngine:
    cfg = SimConfig(seed=seed, gain=0.28, tonic=1.2, adapt=3.0, noise=1.0)
    return DecisionEngine(net, cfg=cfg, seed=seed, verbose=verbose)


def cmd_net(args: argparse.Namespace) -> int:
    from .network import build
    net = build(seed=args.seed, verbose=True)
    os.makedirs(NETDIR, exist_ok=True)
    path = os.path.join(NETDIR, "surrogate_v783.npz")
    net.save(path)
    print(f"saved {path}")
    return 0


def cmd_info(args: argparse.Namespace) -> int:
    net = load_or_build(seed=args.seed)
    print(net.summary())
    import numpy as np
    deg = np.bincount(net.post, minlength=net.n)
    print(f"  in-degree median {int(np.median(deg))}  p99 {int(np.percentile(deg, 99))}  max {deg.max()}")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    net = load_or_build(seed=args.seed, verbose=args.verbose)
    engine = _engine(net, args.seed, args.verbose)
    print(f"[run] engine ready in {time.time() - t0:.1f}s; writing chapters {args.chapters}")
    result = walk(engine, chapters=args.chapters, verbose=True)
    from .story import epilogue
    tail = epilogue()
    if tail:
        result.chapters.append({"number": 7, "title": "尾声 空", "text": tail, "nodes": 1})
        result.text += "\n\n" + tail

    # 事件流
    events = build_events(result, result.chapters, seed=args.seed)
    events.write(os.path.join(OUT, "events.jsonl"))
    save_spikes(result, os.path.join(OUT, "spikes.npz"))

    # 书稿
    bookdir = os.path.join(OUT, "book")
    os.makedirs(bookdir, exist_ok=True)
    for chap in result.chapters:
        with open(os.path.join(bookdir, f"ch{chap['number']:03d}.md"), "w", encoding="utf-8") as fh:
            fh.write(f"# {chap['title']}\n\n{chap['text']}\n")
    with open(os.path.join(bookdir, "微光成书.md"), "w", encoding="utf-8") as fh:
        fh.write("# 微光成书\n\n> 人写句子，神经动力学选择路径，机械留下痕迹\n\n")
        for chap in result.chapters:
            fh.write(f"## {chap['title']}\n\n{chap['text']}\n\n")
    meta = {
        "title": "微光成书",
        "subtitle": "人写句子，神经动力学选择路径，机械留下痕迹",
        "seed": args.seed,
        "chapters": [c["number"] for c in result.chapters],
        "characters": len(result.text),
        "decisions": [
            {"node": d.node, "candidates": d.candidates, "winner": d.candidates[d.winner],
             "counts": d.counts, "scores": [round(float(s), 4) for s in d.scores]}
            for d in result.decisions
        ],
        "elapsed_seconds": round(time.time() - t0, 1),
        "network": {
            "neurons": net.n,
            "synapses_background": int(net.pre.size),
            "synapses_with_structured": int(engine.net.pre.size),
        },
    }
    with open(os.path.join(OUT, "book.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=2)
    print(f"[done] {len(result.text)} chars, {len(result.decisions)} decisions, "
          f"{time.time() - t0:.0f}s")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="fly")
    ap.add_argument("--seed", type=int, default=20261126)
    ap.add_argument("--verbose", action="store_true")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("net", help="rebuild the surrogate connectome")
    sub.add_parser("info", help="describe the network")
    run = sub.add_parser("run", help="write the book")
    run.add_argument("--chapters", type=int, nargs="+", default=[1, 2, 3, 4, 5, 6])
    args = ap.parse_args(argv)
    if not os.path.exists(os.path.join(HERE, "data", "stats", "flywire_v783.json")):
        ap.error("Full artwork resources are not distributed in this starter. Run: python -m examples.quickstart --render")
    if args.cmd == "net":
        return cmd_net(args)
    if args.cmd == "info":
        return cmd_info(args)
    if args.cmd == "run":
        return cmd_run(args)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
