# -*- coding: utf-8 -*-
"""把 7 个章节 DAG 走成一本具体的小说：每个岔口交给回路去选。

走法：
    章首节点 -> 打印正文 -> 若该节点有 >1 个岔口，交给 DecisionEngine
             -> 打印选中的那一段 -> 进入 next，直到章末 -> 下一章

只有"有岔口"的节点才需要决策；承接段（1 个 choice）照章直走。
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field

from .decide import Candidate, Decision, DecisionEngine

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORY = os.path.join(HERE, "data", "story")


@dataclass
class Chapter:
    number: int
    title: str
    entry: str
    nodes: dict

    @staticmethod
    def load(number: int) -> "Chapter":
        path = os.path.join(STORY, f"ch{number:02d}.json")
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
        return Chapter(number=int(doc["chapter"]), title=doc["title"],
                       entry=doc["entry"], nodes=doc["nodes"])


@dataclass
class Walk:
    chapters: list[dict] = field(default_factory=list)
    decisions: list[Decision] = field(default_factory=list)
    path: list[str] = field(default_factory=list)
    text: str = ""

    @property
    def words(self) -> int:
        return len(self.text)

    def chapter_text(self, n: int) -> str:
        return self.chapters[n]["text"]


def walk(engine: DecisionEngine, chapters: list[int] | None = None,
         verbose: bool = True) -> Walk:
    numbers = chapters or [1, 2, 3, 4, 5, 6]
    result = Walk()
    for num in numbers:
        ch = Chapter.load(num)
        nid = ch.entry
        parts: list[str] = []
        steps = 0
        while True:
            node = ch.nodes[nid]
            parts.append(node["text"].strip())
            result.path.append(f"ch{num}:{nid}")
            choices = node.get("choices") or []
            if not choices:
                break
            if len(choices) == 1:
                pick = choices[0]
            else:
                cands = [Candidate(key=str(c["id"]), text=str(c["text"]),
                                   mood=tuple(c.get("mood", [0, 0, 0, 0])))
                         for c in choices]
                dec = engine.decide(cands, node=f"ch{num}:{nid}")
                result.decisions.append(dec)
                pick = choices[dec.winner]
                if verbose:
                    print(f"  [choice] {nid}: {len(choices)} -> {pick['id']} "
                          f"(counts {dec.counts})")
            parts.append(str(pick["text"]).strip())
            steps += 1
            if steps > 12:
                raise RuntimeError(f"chapter {num} did not terminate at {nid}")
            nid = pick["next"]
        text = "\n\n".join(p for p in parts if p)
        result.chapters.append({"number": num, "title": ch.title, "text": text,
                                "nodes": steps + 1})
        result.text += ("\n\n" if result.text else "") + text
        if verbose:
            print(f"[chapter {num}] {ch.title}: {len(text)} chars, {steps + 1} nodes")
    return result


def epilogue() -> str:
    path = os.path.join(STORY, "epilogue.md")
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as fh:
        return fh.read().strip()
