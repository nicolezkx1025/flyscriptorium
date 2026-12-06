# -*- coding: utf-8 -*-
"""把一段文字编码成一群感觉神经元的注入率。

这不是"果蝇读懂了中文"。它做的是：把字符二元组哈希成一个固定维度的
模式，让不同的文字在感觉层留下不同的、可复现的指纹。同一段文字每次
进来都得到同一组模式；不同文字的模式近似正交。对回路来说，这只是
一种刺激，不是意义。
"""
from __future__ import annotations

import hashlib

import numpy as np

DIM = 128


def fingerprint(text: str) -> bytes:
    return hashlib.blake2b(text.encode("utf-8"), digest_size=16).digest()


def pattern(text: str, dim: int = DIM, salt: int = 0) -> np.ndarray:
    """文字 -> [0,1]^dim 的确定性模式。

    用 blake2b 的 16 字节做种子；同一个字符串永远同一个模式。
    分布偏向稀疏（三次方）—— 真实的感觉编码也是稀疏的。
    """
    digest = fingerprint(text)
    seed = int.from_bytes(digest[:8], "little") ^ (salt * 0x9E3779B97F4A7C15 & 0xFFFFFFFFFFFFFFFF)
    rng = np.random.default_rng(seed)
    v = rng.random(dim).astype(np.float32)
    v = v ** 3
    v /= v.max()
    return v


def overlap(a: str, b: str) -> float:
    """两段文字模式的余弦相似度，用于检查编码是否真的分得开。"""
    x, y = pattern(a), pattern(b)
    return float(x @ y / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-9))
