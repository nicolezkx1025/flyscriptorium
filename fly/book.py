# -*- coding: utf-8 -*-
"""成书：把走出来的文本落成文件，并生成渲染器要吃的事件流。"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEYS = "的一是了我不人在他有这个上们来到时大地为子中你说生国年着就那和要她出也得里后自以会家可下而过天去能对小多然于心学么之都好看起发当没成只如事把还用第样道想作种开美总从无情己面最女但现前些所同日手又行意动方期它头经长儿回位分爱老因很给名法间斯知世什两次使身者被高已亲其进此话常与活正感"


def char_to_key(ch: str) -> int:
    """把一个字映射到打字机的一个键位（0..NKEYS-1），用于渲染。"""
    if ch in KEYS:
        return KEYS.index(ch) % 42
    return (ord(ch) * 7 + len(ch)) % 42


@dataclass
class Events:
    lines: list[dict]

    def write(self, path: str) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            for ev in self.lines:
                fh.write(json.dumps(ev, ensure_ascii=False) + "\n")


def build_events(walk, chapters_meta: list[dict], seed: int = 0,
                 ms_per_char: float = 90.0) -> Events:
    """从成书过程生成事件流。

    时间轴是**作品时间**：每个字一击，一击 90 ms，换行、翻页、章节切换
    各有固定节拍。整本书的击键时间 ≈ 字数 × 90 ms。
    """
    rng = np.random.default_rng(seed + 7717)
    out: list[dict] = []
    t = 0.0
    line_chars = 0
    line_no = 0
    page = 1
    char_index = 0
    for ci, chap in enumerate(walk.chapters):
        out.append({"t": t, "kind": "chapter", "chapter": chap["number"],
                    "title": chap["title"]})
        t += 900.0
        for ch in chap["text"]:
            if ch == "\n":
                out.append({"t": t, "kind": "linefeed"})
                t += 120.0
                line_no += 1
                line_chars = 0
                if line_no % 24 == 0:
                    page += 1
                    out.append({"t": t, "kind": "page", "page": page})
                    t += 700.0
                continue
            if ch.strip() == "":
                continue
            # 不在这里按字数断行：渲染器知道纸有多宽，也会把标点留在行尾。
            out.append({"t": t, "kind": "key", "char": ch,
                        "key": char_to_key(ch), "page": page})
            t += ms_per_char * float(rng.uniform(0.82, 1.18))
            line_chars += 1
            char_index += 1
    # 决策事件：按它们在书里的位置重新分配时间（粗略：均匀铺开）
    n = len(walk.decisions)
    span = t
    for i, dec in enumerate(walk.decisions):
        out.append({
            "t": span * (i + 0.5) / max(n, 1),
            "kind": "decision",
            "node": dec.node,
            "candidates": len(dec.candidates),
            "winner": dec.candidates[dec.winner] if dec.candidates else "",
            "scores": [round(float(s), 3) for s in dec.scores],
            "counts": dec.counts,
            "mood": [round(float(m), 3) for m in dec.mood_state],
        })
    out.sort(key=lambda e: e["t"])
    return Events(out)


def save_spikes(walk, path: str) -> None:
    """把每次决策的脉冲光栅存成一个 npz，给视频的 raster 动画用。"""
    ts, idxs, trials, pops = [], [], [], []
    for i, dec in enumerate(walk.decisions):
        if len(dec.spikes) == 0:
            continue
        ts.append(dec.spikes.t)
        idxs.append(dec.spikes.idx)
        trials.append(np.full(len(dec.spikes), i, np.int32))
        pops.append(np.full(len(dec.spikes), dec.node, dtype=object))
    if not ts:
        return
    np.savez_compressed(
        path,
        t=np.concatenate(ts).astype(np.float32),
        idx=np.concatenate(idxs).astype(np.int32),
        trial=np.concatenate(trials),
        node=np.concatenate(pops).astype(str),
    )
