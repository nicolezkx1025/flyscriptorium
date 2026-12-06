#!/usr/bin/env python3
"""FLYSCRIPTORIUM · render/typewriter.py
================================================================
19 世纪机械打字机（3/4 侧视）的程序化渲染器。
读 SPEC §4 的 JSONL 事件流，把每一次击键渲成 1920x1080 / 30fps 的帧，
经 rawvideo 管道直接喂给 ffmpeg，输出无音轨 MP4。

    python -m render.typewriter \
        --events out/events.mock.jsonl \
        --out out/clips/typewriter_mock.mp4 \
        --width 1920 --height 1080 --fps 30 --speed 1.0 \
        --stills out/stills

设计要点
--------
* 静态层（墙、桌面、机身、压纸筒、纸面、纸纹、暗角、颗粒）一次性预渲染成
  一张 RGB 图；每帧只 `copy()` 再画动态部分：字锤、色带盘、HUD、工程插图、
  新增的字。
* 纸面文字画在一张「纸卷」RGBA 画布上，每次击键只裁一次可见窗口贴到帧上，
  不做逐像素 Python 循环。
* 字锤动力学：I·θ̈ = τ - k(θ-θ0) - c·θ̇，在事件时间轴上以 0.25 ms 步长积分并
  缓存成曲线（与 --speed 无关）；命中压纸筒时按 e=0.34 反弹并阻尼振荡。
* 击打冲量换算成打字力 F (N)：F = m_eff · v_tip · (1+e) / t_contact，
  m_eff 含字锤等效质量与「字重」（按字形墨量估计）。

机械参数见 render/README.md 的参数表。
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# =====================================================================
# 设计空间（1920x1080）与调色板
# =====================================================================
DW, DH = 1920, 1080

PAL = {
    "bg":        (11, 11, 13),
    "bg_hi":     (26, 23, 21),
    "paper":     (233, 227, 213),
    "paper_dim": (214, 207, 192),
    "paper_sh":  (176, 169, 156),
    "brass":     (176, 141, 87),
    "brass_hi":  (226, 189, 126),
    "brass_dk":  (104, 80, 47),
    "steel":     (111, 143, 159),
    "steel_dk":  (52, 66, 74),
    "iron":      (26, 26, 27),
    "iron_hi":   (58, 56, 52),
    "blood":     (143, 47, 47),
    "ink":       (33, 27, 22),
    "ink_soft":  (61, 52, 44),
    "hud":       (208, 198, 182),
}

FONT_CJK_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
]
FONT_CJK_BOLD = [
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\msyh.ttc",
]
FONT_MONO_CANDIDATES = [
    r"C:\Windows\Fonts\consola.ttf",
    r"C:\Windows\Fonts\cour.ttf",
]

# 纸张 / 排字
PAPER_X0, PAPER_X1 = 470, 1390          # 纸面在屏幕上的左右边
PAPER_W = PAPER_X1 - PAPER_X0           # 920
PAPER_BOT = 620                         # 纸的下沿（被压纸筒挡住）
TEXT_X0 = 68                            # 纸内左边距（纸卷坐标）
CHAR_PITCH = 28                         # 字符步进（28 字 = 784 px）
N_COLS = 28
LINE_H = 48                             # 1.7 x 28 ≈ 48
TEXT_TOP = 380                          # 第 0 行在纸卷里的 y
STRIKE_LINE_TOP = 500                   # 当前行在屏幕上的 y（行顶）
STRIKE_Y = 514                          # 字锤击中纸面的高度
N_LINES = 24
CANVAS_H = 1800

MACHINE_Y = 500                         # 机身层在整帧里的裁切起点

STRIKE_COL_X = lambda c: PAPER_X0 + TEXT_X0 + c * CHAR_PITCH + CHAR_PITCH * 0.5

# 字锤
PIVOT = (936.0, 902.0)
REST_VEC = (108.0, 70.0)                # 静止时朝向观者（透视缩短）

# 机械参数（归一化：I=1 时 θ̈ = τ - kθ - cθ̇）
MECH = {
    "I":        1.0,
    "k":        170.0,       # 回位弹簧刚度
    "c_drive":  3.0,         # 上升段阻尼
    "c_return": 26.0,        # 回程阻尼
    "tau":      870.0,       # 电磁铁衔铁驱动力矩
    "e":        0.34,        # 撞击恢复系数
    "t_contact": 0.026,      # 字头/压纸筒等效接触时间 (s)
    "R":        0.142,       # 字头等效半径 (m)
    "I_bar":    2.30e-4,     # 字锤转动惯量 (kg m^2)
    "m_bar_eff": 8.2,        # 折算到字头的字锤等效质量 (g)
    "dt_ms":    0.25,        # 积分步长
    "duration_ms": 460.0,    # 缓存曲线长度
}


# =====================================================================
# 小工具
# =====================================================================
def clamp(x, a, b):
    return a if x < a else (b if x > b else x)


def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def ease_out(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    return 1.0 - (1.0 - t) ** 3


def pick_font(cands: Sequence[str], size: int, index: int = 0) -> ImageFont.FreeTypeFont:
    for p in cands:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size, index=index)
            except Exception:
                try:
                    return ImageFont.truetype(p, size)
                except Exception:
                    continue
    return ImageFont.load_default(size)


def vgrad(w: int, h: int, stops: Sequence[Tuple[float, Tuple[int, int, int]]]) -> Image.Image:
    """竖直渐变（numpy，一次生成）。stops: [(pos0..1, rgb)]"""
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)
    cols = np.zeros((h, 3), np.float32)
    ps = [s[0] for s in stops]
    for i, (p, rgb) in enumerate(stops):
        cols[:, i % 3] = 0  # noop, real work below
        _ = p
    for c in range(3):
        vals = np.array([s[1][c] for s in stops], np.float32)
        cols[:, c] = np.interp(ys, np.array(ps, np.float32), vals)
    arr = np.repeat(cols[:, None, :], w, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


def radial_field(w: int, h: int, cx: float, cy: float, rx: float, ry: float,
                 power: float = 2.0) -> np.ndarray:
    """返回 0..1 的径向权重场（中心 1，边缘 0）。"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    f = np.clip(1.0 - d, 0.0, 1.0) ** power
    return f


def add_glow(img: Image.Image, cx, cy, rx, ry, rgb, strength, power=2.2) -> Image.Image:
    """把一团暖光以 screen 方式叠到 RGB 图上（一次生成，非逐帧）。"""
    arr = np.asarray(img).astype(np.float32)
    f = radial_field(img.width, img.height, cx, cy, rx, ry, power) * strength
    col = np.array(rgb, np.float32)
    out = 1.0 - (1.0 - arr / 255.0) * (1.0 - np.clip(f[..., None] * col / 255.0, 0, 1))
    return Image.fromarray(np.clip(out * 255.0, 0, 255).astype(np.uint8), "RGB")


def vignette(img: Image.Image, strength=0.86, power=1.5) -> Image.Image:
    w, h = img.size
    f = radial_field(w, h, w * 0.46, h * 0.40, w * 0.78, h * 0.80, power)
    arr = np.asarray(img).astype(np.float32)
    mul = (1.0 - strength) + strength * f[..., None]
    return Image.fromarray(np.clip(arr * mul, 0, 255).astype(np.uint8), "RGB")


def grain(img: Image.Image, sigma: float = 9.0, amount: float = 0.055, seed: int = 7) -> Image.Image:
    rng = np.random.default_rng(seed)
    n = rng.normal(0.0, sigma, (img.height, img.width, 1)).astype(np.float32)
    fine = rng.normal(0.0, sigma * 0.6, (img.height, img.width, 1)).astype(np.float32)
    arr = np.asarray(img).astype(np.float32)
    arr = arr + (n + fine) * amount * 6.0
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def rgba(size, fill=(0, 0, 0, 0)) -> Image.Image:
    return Image.new("RGBA", size, fill)


def blur_layer(img: Image.Image, radius: float) -> Image.Image:
    return img.filter(ImageFilter.GaussianBlur(radius))


# =====================================================================
# 字体 / 字形质量
# =====================================================================
class Fonts:
    def __init__(self, scale: float = 1.0):
        s = scale
        self.paper = pick_font(FONT_CJK_BOLD, max(10, int(30 * s)))
        self.title = pick_font(FONT_CJK_CANDIDATES, max(10, int(40 * s)))
        self.seal = pick_font(FONT_CJK_CANDIDATES, max(8, int(26 * s)))
        self.hud = pick_font(FONT_MONO_CANDIDATES, max(8, int(21 * s)))
        self.hud_sm = pick_font(FONT_MONO_CANDIDATES, max(7, int(15 * s)))
        self.fig = pick_font(FONT_MONO_CANDIDATES, max(6, int(11 * s)))
        self.fig_sm = pick_font(FONT_MONO_CANDIDATES, max(6, int(9 * s)))
        self.caption = pick_font(FONT_CJK_CANDIDATES, max(8, int(19 * s)))


def glyph_ink(mass_font: ImageFont.FreeTypeFont, ch: str) -> float:
    """字形墨量（0..1）：把字栅格化后数非空像素。用作「字重」的代理。"""
    size = 56
    img = Image.new("L", (64, 64), 0)
    d = ImageDraw.Draw(img)
    try:
        d.text((4, 0), ch, font=mass_font, fill=255)
    except Exception:
        return 0.12
    a = np.asarray(img)
    return float((a > 48).mean())


# =====================================================================
# 字锤动力学
# =====================================================================
@dataclass
class Strike:
    t0: float                 # 事件时间（ms）
    char: str
    mass_g: float
    theta: np.ndarray         # 0.25ms 步长的 θ 曲线（rad）
    t_impact: float           # 相对 t0 的命中时刻（ms）
    omega: float              # 命中角速度（rad/s）
    force: float              # 打字力（N）
    imprinted: bool = False


def solve_strike(t0: float, ch: str, mass_g: float) -> Strike:
    """积分 I·θ̈ = τ - k(θ-θ0) - c·θ̇，直到命中、反弹、回位。"""
    dt = MECH["dt_ms"] * 1e-3
    n = int(MECH["duration_ms"] / MECH["dt_ms"]) + 1
    theta = np.zeros(n, np.float32)

    # 字越重，电磁铁给的能量越多（衔铁行程被字重决定），命中时间仍落在 60-80ms
    tau = MECH["tau"] * (0.55 + 0.45 * mass_g / 1.3)
    inertia = MECH["I"] * (1.0 + 0.35 * (mass_g - 1.3))
    k = MECH["k"]
    th, om = 0.0, 0.0
    t_imp = -1.0
    om_imp = 0.0
    stop = math.pi / 2.0
    c = MECH["c_drive"]
    for i in range(n):
        theta[i] = th
        if t_imp < 0:
            acc = (tau - k * th - c * om) / inertia
            c = MECH["c_drive"]
        else:
            acc = (-k * th - MECH["c_return"] * om) / inertia
        om += acc * dt
        th += om * dt
        if t_imp < 0 and th >= stop:
            th = stop
            om_imp = abs(om)
            om = -MECH["e"] * abs(om)
            t_imp = (i + 1) * MECH["dt_ms"]
        elif t_imp >= 0 and th <= 0.0:
            th = 0.0
            if om < 0:
                om = -om * 0.22
            if abs(om) < 1.2:
                om = 0.0
    if t_imp < 0:            # 数值上没到 90°：兜底
        t_imp = 66.0
        om_imp = 20.0

    v_tip = om_imp * MECH["R"]
    m_eff = (MECH["m_bar_eff"] + mass_g) * 1e-3
    force = m_eff * v_tip * (1.0 + MECH["e"]) / MECH["t_contact"]
    return Strike(t0=t0, char=ch, mass_g=mass_g, theta=theta,
                  t_impact=t_imp, omega=om_imp, force=force)


# =====================================================================
# 事件流
# =====================================================================
@dataclass
class Event:
    t: float
    kind: str
    data: dict


def load_events(path: str) -> List[Event]:
    out: List[Event] = []
    with open(path, "r", encoding="utf-8") as f:
        for ln, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
            except json.JSONDecodeError as exc:
                print(f"[warn] {path}:{ln} bad json: {exc}", file=sys.stderr)
                continue
            if "t" not in d or "kind" not in d:
                continue
            out.append(Event(float(d["t"]), str(d["kind"]), d))
    out.sort(key=lambda e: e.t)
    return out


# =====================================================================
# 静态美术：背景 / 机身 / 前景
# =====================================================================
SS = 2  # 机身超采样倍数


def build_background(w: int, h: int) -> Image.Image:
    # 墙：极暗的竖直渐变
    bg = vgrad(w, h, [(0.0, (17, 16, 17)), (0.30, (12, 12, 14)),
                      (0.68, (9, 9, 10)), (1.0, (5, 5, 6))])

    art = rgba((w, h))
    d = ImageDraw.Draw(art)

    # 远处窗（极淡的冷色，在左上墙面上）
    wx0, wy0, wx1, wy1 = 36, 96, 312, 742
    d.rectangle([wx0, wy0, wx1, wy1], fill=(10, 13, 16, 255))
    glass = vgrad(wx1 - wx0 - 10, wy1 - wy0 - 10,
                  [(0.0, (30, 40, 47)), (0.5, (20, 27, 32)), (1.0, (11, 15, 18))])
    art.paste(glass, (wx0 + 5, wy0 + 5))
    # 竖棂 + 横棂
    for i in range(1, 3):
        x = lerp(wx0, wx1, i / 3.0)
        d.rectangle([x - 5, wy0, x + 5, wy1], fill=(9, 11, 13, 255))
    for j in range(1, 4):
        y = lerp(wy0, wy1, j / 4.0)
        d.rectangle([wx0, y - 4, wx1, y + 4], fill=(9, 11, 13, 255))
    d.rectangle([wx0, wy0, wx1, wy1], outline=(7, 8, 10, 255), width=6)

    # 墙面竖向拼板缝
    for x in (52, 300, 1180, 1450):
        d.line([(x, 0), (x + 8, 880)], fill=(18, 18, 21, 255), width=2)
        d.line([(x + 4, 0), (x + 12, 880)], fill=(6, 6, 7, 255), width=2)

    art = art.filter(ImageFilter.GaussianBlur(0.7))
    bg = Image.alpha_composite(bg.convert("RGBA"), art).convert("RGB")

    # 单一暖光源：左上（一道斜向的软边光，别做成圆形聚光灯）
    bg = add_glow(bg, 150, -180, 980, 760, (146, 96, 46), 0.55, 2.0)
    # 墙面被光扫过的斜亮带
    ramp = np.clip((1.0 - (np.mgrid[0:h, 0:w][1] / float(w)) * 0.9 -
                    np.mgrid[0:h, 0:w][0] / float(h) * 0.7), 0, 1) ** 2.0
    arr = np.asarray(bg).astype(np.float32) + ramp[..., None] * np.array([26, 18, 8], np.float32)
    bg = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    # 右侧冷反光（很弱）
    bg = add_glow(bg, 1930, 430, 480, 860, (46, 66, 80), 0.20, 2.0)

    # 桌面
    desk = rgba((w, h))
    dd = ImageDraw.Draw(desk)
    dd.polygon([(0, 760), (w, 726), (w, h), (0, h)], fill=(22, 17, 12, 255))
    desk = desk.filter(ImageFilter.GaussianBlur(1.4))
    bg = Image.alpha_composite(bg.convert("RGBA"), desk).convert("RGB")

    # 桌面上的一道暖光 + 前缘
    bg = add_glow(bg, 330, 742, 700, 170, (104, 68, 30), 0.42, 2.3)
    desk2 = rgba((w, h))
    d2 = ImageDraw.Draw(desk2)
    d2.line([(0, 764), (w, 730)], fill=(150, 116, 74, 95), width=3)
    d2.line([(0, 770), (w, 736)], fill=(64, 48, 32, 130), width=2)
    bg = Image.alpha_composite(bg.convert("RGBA"), desk2).convert("RGB")

    # 桌下（沉入黑暗）
    bottom = rgba((w, 380))
    arr = np.asarray(bottom).copy()
    arr[..., 3] = np.linspace(0, 245, 380, dtype=np.uint8)[:, None]
    bottom = Image.fromarray(arr, "RGBA")
    bg.paste(bottom, (0, 700), bottom)
    return bg


def _platen_poly(cx0, cy0, r0, cx1, cy1, r1, n=44):
    top, bot = [], []
    for i in range(n + 1):
        t = i / n
        cx = lerp(cx0, cx1, t)
        cy = lerp(cy0, cy1, t)
        r = lerp(r0, r1, t)
        top.append((cx, cy - r))
        bot.append((cx, cy + r))
    return top + bot[::-1]


def build_machine(w: int, h: int) -> Tuple[Image.Image, Image.Image]:
    """返回 (机身层 RGBA, 前景层 RGBA)。全部按 SS 倍超采样后缩小。"""
    W, H = w * SS, h * SS
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def P(pts):
        return [(x * SS, y * SS) for x, y in pts]

    def R(x0, y0, x1, y1, fill, outline=None, width=1):
        d.rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=fill, outline=outline,
                    width=width * SS)

    def E(cx, cy, rx, ry, fill, outline=None, width=1):
        d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS],
                  fill=fill, outline=outline, width=width * SS)

    def L(pts, fill, width=1):
        d.line(P(pts), fill=fill, width=max(1, int(width * SS)))

    def POLY(pts, fill, outline=None, width=1):
        d.polygon(P(pts), fill=fill, outline=outline, width=max(1, int(width * SS)))

    IRON_D = (14, 14, 15, 255)
    IRON = (30, 28, 26, 255)
    IRON_L = (52, 47, 40, 255)
    BRASS = (146, 114, 68, 255)
    BRASS_L = (205, 166, 106, 255)
    RIM = (188, 152, 98, 165)

    # ---------------- 机身底座 ----------------
    POLY([(196, 1044), (1706, 1044), (1660, 764), (1440, 726), (470, 734), (250, 786)],
         fill=(19, 17, 15, 255))
    POLY([(238, 1044), (1676, 1044), (1632, 780), (1434, 740), (486, 748), (272, 796)],
         fill=(34, 31, 27, 255))
    # 前脸受光
    POLY([(272, 796), (486, 748), (516, 1040), (246, 1044)], fill=(48, 42, 34, 255))
    POLY([(486, 748), (1434, 740), (1430, 764), (516, 774)], fill=(60, 52, 41, 255))
    # 名字牌
    POLY([(700, 884), (1236, 876), (1228, 952), (692, 960)], fill=(28, 25, 21, 255))
    POLY([(706, 890), (1230, 882), (1224, 946), (698, 954)], fill=(42, 35, 26, 255))
    L([(708, 892), (1228, 884)], (146, 114, 68, 200), 2)
    L([(698, 952), (1222, 944)], (104, 80, 48, 170), 2)

    # ---------------- 下颚 / 压纸筒托架 ----------------
    POLY([(296, 736), (1660, 706), (1666, 776), (300, 806)], fill=(17, 16, 15, 255))
    L([(300, 738), (1660, 708)], (78, 66, 48, 120), 2)

    # ---------------- 压纸筒 ----------------
    platen_pts = _platen_poly(300, 668, 84, 1650, 640, 70)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(P(platen_pts), fill=255)
    # 圆柱着色：按截面的 v 坐标算高光，再叠加左亮右暗的方向光
    bx0, bx1, by0, by1 = 170, 1700, 520, 810
    yy, xx = np.mgrid[by0:by1, bx0:bx1].astype(np.float32)
    t = np.clip((xx - 300.0) / 1350.0, 0.0, 1.0)
    cyv = 668.0 + (640.0 - 668.0) * t
    rrv = 84.0 + (70.0 - 84.0) * t
    v = np.clip((yy - (cyv - rrv)) / (2.0 * rrv + 1e-6), 0.0, 1.0)
    hx = (1.05 - 0.34 * np.clip((xx - 300.0) / 1350.0, 0.0, 1.0))
    warm = np.exp(-((v - 0.19) / 0.10) ** 2)
    bounce = np.exp(-((v - 0.84) / 0.17) ** 2) * 0.26
    base_c = np.array([23, 22, 20], np.float32)
    hi = np.array([62, 54, 41], np.float32) * warm[..., None] * hx[..., None]
    bn = np.array([46, 38, 29], np.float32) * bounce[..., None]
    col = np.clip(base_c + hi + bn, 0, 255).astype(np.uint8)
    shade = Image.fromarray(col, "RGB").resize(((bx1 - bx0) * SS, (by1 - by0) * SS),
                                               Image.Resampling.BILINEAR)
    sub = mask.crop((bx0 * SS, by0 * SS, bx1 * SS, by1 * SS))
    im.paste(shade, (bx0 * SS, by0 * SS), sub)
    # 胶面极细的横向纹理
    for i in range(0, 40):
        x = lerp(316, 1642, i / 39.0)
        y = lerp(668, 640, i / 39.0)
        r = lerp(84, 70, i / 39.0)
        L([(x, y - r * 0.95), (x, y - r * 0.55)], (120, 106, 84, 12), 1)
    top_pts = platen_pts[:45]
    d.line(P([(x, y - 1) for x, y in top_pts]), fill=(178, 152, 110, 120), width=1 * SS)
    d.line(P([(x, y + 2) for x, y in top_pts]), fill=(70, 58, 40, 90), width=2 * SS)

    # 端盖
    E(300, 668, 24, 84, (13, 13, 14, 255))
    E(300, 668, 17, 68, (24, 22, 20, 255))
    E(300, 668, 11, 40, (146, 114, 68, 255))
    E(300, 668, 6, 21, (28, 25, 20, 255))
    E(1650, 640, 19, 70, (13, 13, 14, 255))
    E(1650, 640, 9, 35, (134, 104, 62, 255))
    E(1650, 640, 5, 18, (26, 23, 19, 255))

    # 轴 + 左端旋钮
    R(188, 652, 300, 684, (27, 26, 24, 255))
    L([(192, 654), (298, 656)], (110, 92, 66, 200), 2)
    E(188, 668, 12, 62, (34, 31, 27, 255))
    E(188, 668, 7, 46, (16, 16, 15, 255))
    E(188, 668, 5, 21, (146, 114, 68, 255))

    # ---------------- 字锤篮（静态扇） ----------------
    for i in range(17):
        a = -1.28 + 2.56 * i / 16.0
        base = (936 + math.sin(a) * 236, 902 - math.cos(a) * 8)
        tipx = 936 + math.sin(a) * 300
        tipy = 902 - math.cos(a) * 96 - 26
        L([base, (tipx, tipy)], (24, 23, 21, 255), 5)
        L([base, (tipx, tipy)], (52, 47, 39, 70), 1)
        E(tipx, tipy, 3, 3, (34, 31, 27, 255))
    # 篮沿
    d.arc([676 * SS, 806 * SS, 1196 * SS, 1032 * SS], 196, 344, fill=(40, 37, 32, 255),
          width=7 * SS)
    d.arc([694 * SS, 824 * SS, 1178 * SS, 1016 * SS], 196, 344, fill=(92, 80, 60, 100),
          width=2 * SS)

    # ---------------- 色带盘 ----------------
    for cx, cy, r in ((648, 700, 54), (1336, 672, 46)):
        E(cx, cy, r + 11, r + 11, (17, 16, 15, 255))
        E(cx, cy, r + 5, r + 5, (146, 114, 68, 255))
        E(cx, cy, r, r, (24, 22, 20, 255))
        E(cx, cy, r - 6, r - 6, (56, 28, 26, 255))
        E(cx, cy, r - 14, r - 14, (32, 18, 18, 255))
        E(cx, cy, 10, 10, (146, 114, 68, 255))
        E(cx, cy, 4, 4, (26, 23, 19, 255))
        d.arc([(cx - r - 7) * SS, (cy - r - 7) * SS, (cx + r + 7) * SS, (cy + r + 7) * SS],
              186, 302, fill=RIM, width=2 * SS)

    # 色带导轨
    for (x0, y0), (x1, y1) in (((648, 654), (700, 626)), ((1336, 628), (1150, 612))):
        L([(x0, y0), (x1, y1)], (52, 49, 42, 255), 6)
        L([(x0, y0), (x1, y1)], (128, 102, 66, 190), 2)
    L([(700, 626), (1150, 612)], (110, 54, 46, 225), 4)

    # ---------------- 键盘 ----------------
    POLY([(280, 782), (980, 768), (1052, 1046), (186, 1046)], fill=(25, 23, 20, 255))
    POLY([(292, 790), (968, 776), (1036, 1034), (204, 1034)], fill=(32, 29, 25, 255))
    rows = [(800, 10, 25, 0), (854, 10, 22, 16), (906, 10, 19, 30), (954, 9, 16, 42)]
    for ry, cnt, rad, dx in rows:
        for i in range(cnt):
            fx = 268 + dx + i * (rad * 2.5)
            if fx > 1000:
                continue
            fy = ry + i * (rad * 0.24)
            L([(fx, fy + rad), (fx + 2, fy + rad + 22)], (38, 35, 31, 255), 3)
            E(fx, fy + rad + 6, rad * 0.86, rad * 0.44, (9, 9, 10, 255))
            E(fx, fy, rad, rad * 0.84, (13, 13, 14, 255))
            E(fx, fy - 2, rad * 0.9, rad * 0.76, (62, 55, 46, 255))
            E(fx, fy - 3, rad * 0.68, rad * 0.56, (34, 32, 28, 255))
            d.arc([(fx - rad * 0.86) * SS, (fy - rad * 0.96) * SS, (fx + rad * 0.86) * SS,
                   (fy + rad * 0.62) * SS], 198, 310, fill=(182, 152, 108, 185), width=2 * SS)

    # ---------------- 侧板 / 回车杆 ----------------
    POLY([(272, 796), (486, 748), (500, 786), (286, 822)], fill=(64, 55, 44, 255))
    L([(274, 798), (486, 750)], RIM, 2)
    L([(330, 772), (244, 700), (204, 600)], (50, 44, 36, 255), 11)
    L([(330, 772), (244, 700), (204, 600)], (132, 106, 70, 230), 4)
    E(202, 590, 25, 25, (146, 114, 68, 255))
    E(202, 590, 15, 15, (42, 35, 27, 255))
    E(202, 583, 8, 8, (205, 166, 106, 140))

    # ---------------- 刻度尺（压纸筒前脸上的细刻线） ----------------
    R(566, 738, 1436, 740, (118, 94, 60, 120))
    for i in range(0, 59, 2):
        x = 566 + i * 15
        L([(x, 740), (x, 746)], (132, 108, 74, 95), 1)

    im = im.resize((w, h), Image.Resampling.LANCZOS)
    # 前景景深：下半部（键盘、机身）轻微失焦
    sharp = im
    bl = im.filter(ImageFilter.GaussianBlur(4.2))
    yy = np.mgrid[0:h, 0:w][0].astype(np.float32)
    alpha = np.clip((yy - 700.0) / 300.0, 0.0, 1.0) ** 1.4 * 215.0
    fmask = Image.fromarray(alpha.astype(np.uint8), "L")
    im = Image.composite(bl, sharp, fmask)

    # ---------------- 前景：压纸尺（bail） ----------------
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fr)
    # 支架
    for bx in (PAPER_X0 - 10, PAPER_X1 - 4):
        fd.rectangle([bx * SS, 520 * SS, (bx + 15) * SS, 604 * SS], fill=(32, 30, 27, 255))
        fd.rectangle([(bx + 2) * SS, 524 * SS, (bx + 6) * SS, 600 * SS], fill=(78, 68, 54, 190))
    # 压纸杆（下移，别压在字上）
    fd.rectangle([(PAPER_X0 - 22) * SS, 560 * SS, (PAPER_X1 + 12) * SS, 572 * SS],
                 fill=(35, 33, 30, 255))
    fd.rectangle([(PAPER_X0 - 22) * SS, 561 * SS, (PAPER_X1 + 12) * SS, 564 * SS],
                 fill=(168, 138, 96, 190))
    fd.rectangle([(PAPER_X0 - 22) * SS, 569 * SS, (PAPER_X1 + 12) * SS, 571 * SS],
                 fill=(8, 8, 9, 230))
    # 压纸轮
    for cx in (760, 1160):
        fd.ellipse([(cx - 16) * SS, 548 * SS, (cx + 16) * SS, 586 * SS], fill=(17, 17, 18, 255))
        fd.ellipse([(cx - 11) * SS, 553 * SS, (cx + 11) * SS, 581 * SS], fill=(46, 43, 39, 255))
        fd.ellipse([(cx - 5) * SS, 559 * SS, (cx + 5) * SS, 575 * SS], fill=(104, 88, 64, 255))
    fr = fr.resize((w, h), Image.Resampling.LANCZOS)
    band = fr.crop((0, 510, w, 602))
    out_fr = rgba((w, h))
    out_fr.paste(band, (0, 510))
    return im.crop((0, MACHINE_Y, w, h)), out_fr


def build_sheet(w: int, h: int, rng: np.random.Generator) -> Image.Image:
    """纸面静态层（不含文字）：纸色、方向光、纤维、边缘、卷过压纸筒的阴影。"""
    pw, ph = PAPER_W, PAPER_BOT
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    u = xx / pw
    v = yy / ph
    # 左上受光、右下入暗（不是聚光灯，是方向光）
    lum = (0.90 - 0.46 * u - 0.28 * v)
    lum = np.clip(lum, 0.30, 1.0)
    base = np.array(PAL["paper"], np.float32)
    warm = np.stack([np.ones_like(u) * 1.02, np.ones_like(u) * 1.0, np.ones_like(u) * 0.975], -1)
    arr = base[None, None, :] * lum[..., None] * warm
    # 极轻的纤维 + 大尺度不匀
    n1 = rng.normal(0.0, 1.0, (ph, pw)).astype(np.float32)
    n2 = rng.normal(0.0, 1.0, (ph // 8 + 1, pw // 8 + 1)).astype(np.float32)
    n2 = np.asarray(Image.fromarray(((n2 * 0.5 + 0.5) * 255).astype(np.uint8), "L")
                    .resize((pw, ph), Image.Resampling.BICUBIC)).astype(np.float32) / 255.0 - 0.5
    # 纸张的皱褶：低频起伏，让白纸不死板
    lf = rng.normal(0.0, 1.0, (10, 18)).astype(np.float32)
    lf = np.asarray(Image.fromarray(((lf * 0.5 + 0.5) * 255).astype(np.uint8), "L")
                    .resize((pw, ph), Image.Resampling.BICUBIC)).astype(np.float32) / 255.0 - 0.5
    wr = Image.fromarray(np.clip(128 + lf * 40, 0, 255).astype(np.uint8), "L")
    wr = wr.filter(ImageFilter.GaussianBlur(22))
    wa = (np.asarray(wr).astype(np.float32) - 128.0) / 128.0
    arr += wa[..., None] * 15.0
    # 细纤维（横向为主）
    fib = rng.normal(0.0, 1.0, (ph, pw)).astype(np.float32)
    fibi = Image.fromarray(np.clip(128 + fib * 60, 0, 255).astype(np.uint8), "L")
    fibi = fibi.filter(ImageFilter.GaussianBlur(0.4)).resize((pw, ph))
    fa = (np.asarray(fibi).astype(np.float32) - 128.0) / 128.0
    arr += fa[..., None] * 2.2
    arr += (n1 * 2.0 + n2 * 8.0)[..., None]
    sheet = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    # 纸上的暖光池（光从左上来）
    sheet = add_glow(sheet, 150, -260, 980, 780, (150, 108, 58), 0.26, 1.9)
    sheet = sheet.convert("RGBA")

    # 纸内阴影：压纸尺下方
    sh = Image.new("RGBA", (pw, 84), (14, 13, 14, 0))
    sa = np.asarray(sh).copy()
    sa[..., 3] = (np.linspace(0, 1, 84, dtype=np.float32) ** 1.7 * 74).astype(np.uint8)[:, None]
    sheet.alpha_composite(Image.fromarray(sa, "RGBA"), (0, 478))

    # 下沿：卷过压纸筒的暗
    sh = Image.new("RGBA", (pw, 84), (10, 10, 12, 0))
    sa = np.asarray(sh).copy()
    sa[..., 3] = (np.linspace(0, 1, 84, dtype=np.float32) ** 2.0 * 150).astype(np.uint8)[:, None]
    sheet.alpha_composite(Image.fromarray(sa, "RGBA"), (0, ph - 84))

    # 顶部：向画框外沉入暗处
    tp = Image.new("RGBA", (pw, 260), (7, 7, 9, 0))
    ta = np.asarray(tp).copy()
    ta[..., 3] = (np.linspace(1, 0, 260, dtype=np.float32) ** 1.4 * 240).astype(np.uint8)[:, None]
    sheet.alpha_composite(Image.fromarray(ta, "RGBA"), (0, 0))

    # 左缘受光 / 右缘入暗 / 硬边
    left = Image.new("RGBA", (16, ph), (0, 0, 0, 0))
    la = np.asarray(left).copy()
    la[..., 0] = 255
    la[..., 1] = 247
    la[..., 2] = 228
    la[..., 3] = np.linspace(34, 0, 16, dtype=np.uint8)[None, :]
    sheet.alpha_composite(Image.fromarray(la, "RGBA"), (0, 0))
    right = Image.new("RGBA", (60, ph), (0, 0, 0, 0))
    ra = np.asarray(right).copy()
    ra[..., 0] = 30
    ra[..., 1] = 27
    ra[..., 2] = 23
    ra[..., 3] = np.linspace(0, 205, 60, dtype=np.uint8)[None, :]
    sheet.alpha_composite(Image.fromarray(ra, "RGBA"), (pw - 60, 0))
    ed = ImageDraw.Draw(sheet)
    ed.line([(0, 0), (0, ph)], fill=(168, 154, 132, 150), width=1)
    ed.line([(pw - 1, 0), (pw - 1, ph)], fill=(74, 66, 54, 200), width=2)

    # 胶片颗粒（纸是最亮的表面，颗粒在这里最明显）
    return grain(sheet.convert("RGB"), 5.0, 0.03)


# =====================================================================
# 工程制图插图（右上角）
# =====================================================================
PANEL_X0, PANEL_Y0, PANEL_X1, PANEL_Y1 = 1588, 62, 1898, 434
PANEL_W, PANEL_H = PANEL_X1 - PANEL_X0, PANEL_Y1 - PANEL_Y0


def build_panel_base(fonts: Fonts) -> Image.Image:
    p = rgba((PANEL_W, PANEL_H))
    d = ImageDraw.Draw(p)
    d.rectangle([0, 0, PANEL_W - 1, PANEL_H - 1], fill=(12, 13, 15, 236))
    d.rectangle([0, 0, PANEL_W - 1, PANEL_H - 1], outline=(96, 84, 64, 120), width=1)
    d.line([(0, 26), (PANEL_W, 26)], fill=(96, 84, 64, 70), width=1)

    def tracked(x, y, s, font, fill, tr=1.1):
        cx = x
        for ch in s:
            d.text((cx, y), ch, font=font, fill=fill)
            cx += font.getlength(ch) + tr
        return cx

    tracked(10, 7, "FIG.3  TYPEBAR LINKAGE", fonts.fig_sm, (150, 168, 176, 150), 1.2)
    tracked(10, 34, "SOLENOID -> ARMATURE -> TYPEBAR -> PLATEN", fonts.fig_sm,
            (120, 132, 138, 105), 0.4)

    # 小示意：线圈 / 衔铁 / 支点 / 压纸筒弧 / 击打点
    ox, oy = 34, 150          # 支点
    d.line([(ox - 24, oy + 26), (ox + 18, oy - 20)], fill=(110, 124, 131, 90), width=2)
    for i in range(3):        # 线圈
        d.rectangle([6, oy + 30 + i * 8, 30, oy + 36 + i * 8], outline=(120, 100, 70, 120))
    d.line([(30, oy + 40), (ox - 6, oy + 12)], fill=(140, 120, 90, 110), width=2)
    d.ellipse([ox - 3, oy - 3, ox + 3, oy + 3], fill=(176, 141, 87, 200))
    d.arc([ox - 96, oy - 176, ox + 168, oy + 40], 200, 340, fill=(120, 140, 150, 90), width=1)
    d.text((ox + 104, oy - 96), "PLATEN", font=fonts.fig_sm, fill=(120, 132, 138, 110))

    # 曲线图框
    px0, py0, px1, py1 = 12, 208, PANEL_W - 12, PANEL_H - 30
    d.rectangle([px0, py0, px1, py1], outline=(96, 84, 64, 90), width=1)
    for i in range(1, 6):
        x = lerp(px0, px1, i / 6.0)
        d.line([(x, py0), (x, py1)], fill=(96, 84, 64, 34))
    for j in range(1, 4):
        y = lerp(py0, py1, j / 4.0)
        d.line([(px0, y), (px1, y)], fill=(96, 84, 64, 34))
    tracked(px0 + 3, py0 - 14, "THETA(T)", fonts.fig_sm, (150, 168, 176, 130), 0.9)
    tracked(px1 - 44, py1 + 4, "-2.4s", fonts.fig_sm, (110, 120, 126, 110), 0.5)
    tracked(px1 - 12, py1 + 4, "NOW", fonts.fig_sm, (150, 168, 176, 130), 0.5)
    tracked(px0 + 3, py0 + 2, "90", fonts.fig_sm, (110, 120, 126, 100), 0.4)
    tracked(px0 + 3, py1 - 12, "0", fonts.fig_sm, (110, 120, 126, 100), 0.4)
    # 90° 目标虚线
    y90 = py0 + 3
    for x in range(px0 + 22, px1, 8):
        d.line([(x, y90), (x + 4, y90)], fill=(143, 47, 47, 90), width=1)
    return p


# =====================================================================
# 纸卷（文字层）
# =====================================================================
class Paper:
    """纸面文字：一张高画布，按行/列画字，再裁可见窗口。"""

    def __init__(self, fonts: Fonts, w: int):
        self.fonts = fonts
        self.canvas = rgba((PAPER_W, CANVAS_H))
        self.d = ImageDraw.Draw(self.canvas)
        self.line = 0
        self.col = 0
        self.page = 1
        self.chapter = 0
        self.heading = ""
        self.rng = np.random.default_rng(0xC0FFEE)
        self.cache: Optional[Image.Image] = None
        self.cache_key = None
        self.total_chars = 0

    # ---- 新纸 ----
    def new_sheet(self, heading: str = "", chapter: int = 0):
        self.canvas = rgba((PAPER_W, CANVAS_H))
        self.d = ImageDraw.Draw(self.canvas)
        self.line = 0
        self.col = 0
        self.heading = heading
        self.chapter = chapter
        if heading:
            self._draw_heading(heading, chapter)
        self.cache = None

    def _draw_heading(self, title: str, chapter: int):
        d = self.d
        x = TEXT_X0
        # 细横线
        d.line([(x, 168), (x + 300, 168)], fill=(150, 118, 71, 170), width=1)
        # 章号（等宽、字距）
        cx = x
        for ch in title:
            d.text((cx, 196), ch, font=self.fonts.title, fill=(52, 43, 34, 255))
            cx += self.fonts.title.getlength(ch) + 5
        # 红线 + 钤印
        d.line([(x, 268), (x + 240, 268)], fill=(143, 47, 47, 120), width=1)
        sx, sy, ss = x, 292, 46
        d.rectangle([sx, sy, sx + ss, sy + ss], fill=(143, 47, 47, 230))
        d.rectangle([sx + 3, sy + 3, sx + ss - 3, sy + ss - 3], outline=(233, 227, 213, 110),
                    width=1)
        ch = str(chapter) if chapter else "·"
        f = self.fonts.seal
        tw = f.getlength(ch)
        d.text((sx + (ss - tw) / 2, sy + 8), ch, font=f, fill=(233, 227, 213, 235))
        self.text_top = 372
        self.d.line([(x, 344), (x + PAPER_W - 2 * TEXT_X0, 344)], fill=(90, 82, 70, 60), width=1)

    # ---- 画一个字 ----
    def put_char(self, ch: str, chapter: int = 0) -> Tuple[int, int]:
        x = TEXT_X0 + self.col * CHAR_PITCH
        y = getattr(self, "text_top", TEXT_TOP) + self.line * LINE_H
        jx = int(self.rng.integers(-1, 2))
        jy = int(self.rng.integers(-1, 2))
        shade = int(self.rng.integers(0, 14))
        col = (PAL["ink"][0] + shade, PAL["ink"][1] + shade, PAL["ink"][2] + shade, 255)
        self.d.text((x + jx, y + jy), ch, font=self.fonts.paper, fill=col)
        self.col += 1
        self.total_chars += 1
        self.cache = None
        return (x, y)

    def yoff(self) -> int:
        top = getattr(self, "text_top", TEXT_TOP)
        return STRIKE_LINE_TOP - (top + self.line * LINE_H)

    def visible(self) -> Image.Image:
        """裁出屏幕可见的 1172x620 文字层（透明背景）。"""
        key = (self.line, self.col, id(self.canvas), getattr(self, "text_top", TEXT_TOP))
        if self.cache is not None and self.cache_key == key:
            return self.cache
        oy = self.yoff()
        dst = rgba((PAPER_W, PAPER_BOT))
        # 画布 y=oy 对应屏幕 y=0
        sy0 = max(0, -oy)
        sy1 = min(CANVAS_H, PAPER_BOT - oy)
        if sy1 > sy0:
            part = self.canvas.crop((0, sy0, PAPER_W, sy1))
            dst.paste(part, (0, oy + sy0))
        self.cache = dst
        self.cache_key = key
        return dst


# =====================================================================
# 动态小件
# =====================================================================
def draw_spool(im: Image.Image, cx: float, cy: float, r: float, ang: float, brass_l, dark):
    d = ImageDraw.Draw(im)
    # 内芯：三条辐条随色带转动
    for i in range(3):
        a = ang + i * 2.0944
        x1 = cx + math.cos(a) * (r - 17)
        y1 = cy + math.sin(a) * (r - 17)
        d.line([(cx, cy), (x1, y1)], fill=(96, 78, 54), width=3)
        d.line([(cx, cy), (x1, y1)], fill=(150, 122, 82), width=1)
    # 色带卷上的一个标记
    a = -ang * 0.7
    d.arc([cx - (r - 9), cy - (r - 9), cx + (r - 9), cy + (r - 9)],
          math.degrees(a) - 6, math.degrees(a) + 6, fill=(150, 76, 66), width=3)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=brass_l)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=dark)


def draw_knob(im: Image.Image, cx, cy, r, ang, dark, brass):
    d = ImageDraw.Draw(im)
    for i in range(4):
        a = ang + i * 1.5708
        d.line([(cx + math.cos(a) * 8, cy + math.sin(a) * r * 0.55),
                (cx + math.cos(a) * 22, cy + math.sin(a) * r * 0.92)], fill=brass, width=3)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=dark)


def draw_vibrator(im: Image.Image, x: float, lift: float):
    """色带提升器：击打时把色带抬到字头与纸之间。"""
    d = ImageDraw.Draw(im)
    y = 596 - lift
    d.line([(x - 48, 648), (x - 24, y + 8)], fill=(96, 80, 56, 230), width=3)
    d.line([(x + 48, 644), (x + 24, y + 8)], fill=(96, 80, 56, 230), width=3)
    d.rectangle([x - 26, y, x + 26, y + 9], fill=(96, 30, 30, 235))
    d.rectangle([x - 26, y + 1, x + 26, y + 3], fill=(150, 70, 60, 140))


def draw_typebar(im: Image.Image, theta: float, target: Tuple[float, float],
                 force_glow: float, fonts: Fonts):
    """按 θ 画字锤（2x 超采样后贴回，避免锯齿）。静止时字锤收在篮里，不画。"""
    if theta < 0.02 and force_glow < 0.02:
        return
    px, py = PIVOT
    ct, sn = math.cos(theta), math.sin(theta)
    trx, try_ = REST_VEC
    tx = px + trx * ct + (target[0] - px) * sn
    ty = py + try_ * ct + (target[1] - py) * sn
    if theta < 0.001:
        tx, ty = px + trx, py + try_

    # 抱一个紧凑的包围盒
    pad = 26
    x0 = int(max(0, min(px, tx) - pad))
    y0 = int(max(0, min(py, ty) - pad))
    x1 = int(min(im.width, max(px, tx) + pad))
    y1 = int(min(im.height, max(py, ty) + pad))
    if x1 <= x0 or y1 <= y0:
        return
    S = 2
    bw, bh = (x1 - x0) * S, (y1 - y0) * S
    lay = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ox, oy = x0, y0

    def T(p):
        return ((p[0] - ox) * S, (p[1] - oy) * S)

    dx, dy = tx - px, ty - py
    ln = max(1e-3, math.hypot(dx, dy))
    nx, ny = -dy / ln, dx / ln
    w0, w1 = 11.0, 5.4
    p0 = T((px, py))
    p1 = T((tx - nx * w1, ty - ny * w1))
    p2 = T((tx + nx * w1, ty + ny * w1))
    p3 = T((px + nx * w0, py + ny * w0))
    p4 = T((px - nx * w0, py - ny * w0))
    d.polygon([p0, p1, p2, p3], fill=(38, 36, 33, 255))
    d.polygon([p0, p1, p4], fill=(62, 57, 49, 255))
    d.line([p0, p1], fill=(104, 94, 77, 150), width=max(1, S))

    # 字头（type slug）
    sx, sy = T((tx, ty))
    d.rectangle([sx - 8 * S, sy - 5 * S, sx + 8 * S, sy + 5 * S], fill=(22, 21, 20, 255))
    d.rectangle([sx - 8 * S, sy - 5 * S, sx + 8 * S, sy - 3 * S], fill=(126, 108, 80, 180))
    d.rectangle([sx - 4 * S, sy - 2 * S, sx + 4 * S, sy + 3 * S], fill=(50, 43, 35, 255))

    # 支点与衔铁
    ax, ay = T((px, py))
    d.ellipse([ax - 9 * S, ay - 9 * S, ax + 9 * S, ay + 9 * S], fill=(30, 29, 27, 255))
    d.ellipse([ax - 4 * S, ay - 4 * S, ax + 4 * S, ay + 4 * S], fill=(150, 118, 71, 255))
    rod_end = T((px - 120 + 34 * math.sin(theta), py + 96))
    d.line([(ax, ay), rod_end], fill=(60, 56, 48, 255), width=5 * S)
    d.line([(ax, ay), rod_end], fill=(120, 104, 78, 140), width=2 * S)

    lay = lay.resize((x1 - x0, y1 - y0), Image.Resampling.LANCZOS)
    im.paste(lay, (x0, y0), lay)

    # 命中瞬间的暖光
    if force_glow > 0.01:
        g = Image.new("RGBA", (90, 90), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        a = int(90 * force_glow)
        gd.ellipse([12, 12, 78, 78], fill=(255, 214, 150, a))
        g = g.filter(ImageFilter.GaussianBlur(9))
        im.paste(g, (int(tx) - 45, int(ty) - 45), g)


# =====================================================================
# HUD
# =====================================================================
def tracked_text(d: ImageDraw.ImageDraw, x: float, y: float, s: str,
                 font: ImageFont.FreeTypeFont, fill, tracking: float):
    cx = x
    for ch in s:
        d.text((cx, y), ch, font=font, fill=fill)
        cx += font.getlength(ch) + tracking


class Hud:
    def __init__(self, fonts: Fonts):
        self.fonts = fonts
        self.lines: Dict[int, Tuple[str, Image.Image]] = {}

    def _render(self, text: str, alpha: int = 108) -> Image.Image:
        w = 900
        img = rgba((w, 34))
        d = ImageDraw.Draw(img)
        tracked_text(d, 2, 3, text, self.fonts.hud, (PAL["hud"][0], PAL["hud"][1],
                                                      PAL["hud"][2], alpha), 1.05)
        return img

    def line(self, i: int, text: str) -> Image.Image:
        cur = self.lines.get(i)
        if cur is None or cur[0] != text:
            img = self._render(text)
            self.lines[i] = (text, img)
            return img
        return cur[1]


# =====================================================================
# 场景
# =====================================================================
class Scene:
    def __init__(self, events: List[Event], width=DW, height=DH, fps=30, verbose=True):
        self.events = events
        self.w, self.h = width, height
        self.fps = fps
        self.verbose = verbose
        self.fonts = Fonts(1.0)
        self.rng = np.random.default_rng(20261126)
        self.t_end = (events[-1].t if events else 0.0) + 1200.0

        t0 = time.perf_counter()
        self.base = build_background(DW, DH)
        self.base = vignette(self.base, 0.55, 1.45)
        self.base = grain(self.base, 7.0, 0.05)
        # 纸背后是机身内部（换纸时能看见的暗腔）
        dark = rgba((DW, DH))
        ImageDraw.Draw(dark).rectangle([PAPER_X0 - 14, 0, PAPER_X1 + 14, PAPER_BOT + 24],
                                       fill=(8, 8, 9, 255))
        self.base = Image.alpha_composite(self.base.convert("RGBA"), dark).convert("RGB")

        self.sheet = build_sheet(DW, DH, self.rng)          # RGB, PAPER_W x PAPER_BOT
        machine, front = build_machine(DW, DH)              # RGBA, 裁到 MACHINE_Y 起
        # 机器下半沉入暗处
        mh = machine.size[1]
        yy = np.mgrid[0:mh, 0:DW][0].astype(np.float32) + MACHINE_Y
        al = np.clip((yy - 700.0) / 380.0, 0.0, 1.0) ** 1.45 * 250.0
        dk = np.zeros((mh, DW, 4), np.uint8)
        dk[..., 0] = 5
        dk[..., 1] = 5
        dk[..., 2] = 6
        dk[..., 3] = al.astype(np.uint8)
        machine = Image.alpha_composite(machine, Image.fromarray(dk, "RGBA"))
        # 左下角再压一层，给 HUD 留干净的阅读面
        hh, hw = 340, 1120
        hy0 = 740 - MACHINE_Y
        ha = np.zeros((hh, hw, 4), np.uint8)
        hy, hx = np.mgrid[0:hh, 0:hw].astype(np.float32)
        g = np.clip(1.0 - (hx / hw) * 0.72 - (hy / hh) * 0.52, 0.0, 1.0) ** 1.3
        ha[..., 0] = 4
        ha[..., 1] = 4
        ha[..., 2] = 5
        ha[..., 3] = (g * 205.0).astype(np.uint8)
        hdi = Image.fromarray(ha, "RGBA")
        layer = Image.new("RGBA", machine.size, (0, 0, 0, 0))
        layer.paste(hdi, (0, hy0))
        machine = Image.alpha_composite(machine, layer)
        self.machine = machine
        self.front = front
        self.paper_comp = self.sheet.copy()
        self.old_paper_comp = None
        self.build_ms = (time.perf_counter() - t0) * 1000.0

        self.panel = build_panel_base(self.fonts)
        self.hud = Hud(self.fonts)
        self.paper = Paper(self.fonts, DW)

        # 状态
        self.ev_i = 0
        self.strikes: List[Strike] = []
        self.cur: Optional[Strike] = None
        self.theta = 0.0
        self.force = 0.0
        self.col = 0
        self.line = 0
        self.car = 0
        self.sheet_ser = 0
        self.heading = ""
        self.heading_pending = False
        self.chapter_no = 0
        self.spool_a = 0.0
        self.spool_b = 0.0
        self.platen_ang = 0.0
        self.page_anim: Optional[dict] = None
        self.lf_anim: Optional[dict] = None
        self.decision_no = 0
        self.last_decision = "decision 000 · - candidates · winner - (-)"
        self.dn_rate = 0.0
        self._sync_paper()
        self.pending_impact: List[Strike] = []
        self.last_note = ""
        self.flash = 0.0
        self.t_now = 0.0

    def _sync_paper(self):
        """把可见文字层合到纸上（每次落字/换行/翻页调用；逐帧不调）。"""
        tl = self.paper.visible()
        self.text_layer = tl
        pc = self.sheet.copy()
        pc.paste(tl, (0, 0), tl)
        self.paper_comp = pc

    # ---------------- 事件 ----------------
    def _has_soon(self, t: float, kinds: Tuple[str, ...], window: float) -> bool:
        for e in self.events[self.ev_i:self.ev_i + 8]:
            if e.t - t > window:
                break
            if e.kind in kinds:
                return True
        return False

    def advance(self, te: float) -> List[str]:
        """推进到事件时间 te；返回这一帧新落纸的字。"""
        self.t_now = te
        typed: List[str] = []
        while self.ev_i < len(self.events) and self.events[self.ev_i].t <= te:
            e = self.events[self.ev_i]
            self.ev_i += 1
            if e.kind == "key":
                self._on_key(e)
            elif e.kind == "linefeed":
                # 先把这一刻之前已经落下的字结算掉，再换行；
                # 否则一个段落的最后一个标点会掉到下一行去。
                typed += self._resolve_impacts(e.t)
                self._do_linefeed(soft=False)
            elif e.kind == "page":
                typed += self._resolve_impacts(e.t)
                self._do_page(int(e.data.get("page", 2)))
            elif e.kind == "chapter":
                typed += self._resolve_impacts(e.t)
                self._do_chapter(e)
            elif e.kind == "decision":
                self.decision_no += 1
                sc = e.data.get("scores") or [0.0]
                win = str(e.data.get("winner", "?"))
                idx = "abcd".find(win[0]) if win else 0
                score = sc[idx] if 0 <= idx < len(sc) else (sc[0] if sc else 0.0)
                self.last_decision = (
                    f"decision {self.decision_no:03d} · {int(e.data.get('candidates', len(sc)))} "
                    f"candidates · winner {win} ({score:.2f})")
            elif e.kind == "spike":
                self.dn_rate = float(e.data.get("rate", 0.0))

        # 命中
        typed += self._resolve_impacts(te)
        self._update_anims(te)
        return typed

    def _on_key(self, e: Event):
        ch = str(e.data.get("char", "·"))[:1] or "·"
        m = 0.8 + 6.0 * clamp(glyph_ink(self.fonts.paper, ch) / 0.22, 0.0, 1.0)
        st = solve_strike(e.t, ch, m)
        self.strikes.append(st)
        # 看下一个要落的字：如果是标点，就别急着换行（中文标点不落行首）
        self._peek = ""
        for j in range(self.ev_i, min(self.ev_i + 5, len(self.events))):
            nxt = self.events[j]
            if nxt.kind == "key":
                self._peek = str(nxt.data.get("char", ""))[:1]
                break
            if nxt.kind in ("chapter", "page"):
                break
        if self.cur is None or st.t0 >= self.cur.t0:
            self.cur = st
        if len(self.strikes) > 6:
            self.strikes = self.strikes[-6:]

    def _resolve_impacts(self, te: float) -> List[str]:
        typed = []
        for st in self.strikes:
            if st.imprinted or te < st.t0 + st.t_impact:
                continue
            st.imprinted = True
            # 落纸
            if self.page_anim is not None and self.page_anim["phase"] == "out":
                self._finish_page()
            if self.lf_anim is not None:
                self.lf_anim = None
            self.paper.put_char(st.char, self.chapter_no)
            self.col += 1
            self.car += 1
            self.force = st.force
            self.spool_a += 0.42
            self.spool_b -= 0.42
            self.platen_ang += 0.03      # 一个字符宽 ≈ 1/28 行
            typed.append(st.char)
            # 换行
            if self.col >= N_COLS:
                # 中文标点不落在行首：下一个字若是标点，这一行再挤一挤。
                peek = getattr(self, "_peek", "")
                if peek and peek in "。，、；：？！）」』…”’" and self.col < N_COLS + 6:
                    pass
                elif st.char in "。，、；：？！）」』…”’" and self.col < N_COLS + 4:
                    pass
                elif self._has_soon(te, ("linefeed", "page", "chapter"), 420.0):
                    pass
                else:
                    self._do_linefeed(soft=True)
            if self.line >= N_LINES and not self._has_soon(te, ("page", "chapter"), 900.0):
                self._do_page(self.paper.page + 1)
        self._sync_paper()
        return typed

    def _update_anims(self, te: float):
        # θ
        if self.cur is not None:
            idx = int((te - self.cur.t0) / MECH["dt_ms"])
            if 0 <= idx < len(self.cur.theta):
                self.theta = float(self.cur.theta[idx])
                self.flash = 0.0
            else:
                self.theta = 0.0
        else:
            self.theta = 0.0
        # 命中闪光
        f = 0.0
        for st in self.strikes:
            dt = te - (st.t0 + st.t_impact)
            if -8 <= dt <= 110:
                f = max(f, math.exp(-max(0.0, dt) / 34.0) * 0.9)
        self.flash = f

        # 换行动画
        if self.lf_anim is not None:
            p = clamp((te - self.lf_anim["t0"]) / 150.0, 0, 1)
            if p >= 1.0:
                self.lf_anim = None
        # 翻页动画
        if self.page_anim is not None:
            el = te - self.page_anim["t0"]
            if self.page_anim["phase"] == "out" and el >= 380:
                self._finish_page()
            elif self.page_anim["phase"] == "in" and el >= 420:
                self.page_anim = None

    # ---------------- 结构事件 ----------------
    def _do_linefeed(self, soft: bool):
        self.paper.line += 1
        self.paper.col = 0
        self.col = 0
        self.line = self.paper.line
        self.car = 0
        self.platen_ang += 0.9
        self.lf_anim = {"t0": self.t_now, "soft": soft}
        self._sync_paper()
        if self.line >= N_LINES:
            self._do_page(self.paper.page + 1)

    def _do_page(self, page_no: int):
        if self.page_anim is not None:
            return
        self.page_anim = {"t0": self.t_now, "phase": "out", "page": page_no,
                          "old_comp": self.paper_comp}
        self.paper.page = page_no

    def _finish_page(self):
        if self.page_anim is None:
            return
        # 章标题只印在本章的第一页；后续翻页不再重复
        heading = self.heading if self.heading_pending else ""
        ch_no = self.chapter_no
        self.heading_pending = False
        self.paper.new_sheet(heading, ch_no)
        self.sheet_ser += 1
        self.col = 0
        self.line = 0
        self.car = 0
        self._sync_paper()
        self.page_anim = {"t0": self.t_now, "phase": "in", "page": self.paper.page}

    def _do_chapter(self, e: Event):
        self.chapter_no = int(e.data.get("chapter", self.chapter_no + 1))
        self.heading = str(e.data.get("title", ""))
        self.heading_pending = False
        self.paper.heading = self.heading
        self.paper.chapter = self.chapter_no
        # 新纸 + 章标题
        self.paper.new_sheet(self.heading, self.chapter_no)
        self._sync_paper()
        self.col = 0
        self.line = 0
        self.car = 0
        self.platen_ang += 1.7
        self.page_anim = None
        self.lf_anim = None

    # ---------------- 合成 ----------------
    def compose(self) -> Image.Image:
        im = self.base.copy()

        # 纸面文字（纸 + 字，逐帧只贴一次）
        if self.page_anim is not None:
            el = self.t_now - self.page_anim["t0"]
            if self.page_anim["phase"] == "out":
                dy = -int(740 * smoothstep(el / 380.0))
                im.paste(self.page_anim.get("old_comp") or self.paper_comp, (PAPER_X0, dy))
            else:
                dy = int(740 * (1.0 - smoothstep(el / 420.0)))
                im.paste(self.paper_comp, (PAPER_X0, dy))
        elif self.lf_anim is not None:
            # 换行：纸不动，只有纸上的字往上走一行（纸的下沿始终压在压纸筒上）
            el = self.t_now - self.lf_anim["t0"]
            dy = int(round(LINE_H * (1.0 - smoothstep(el / 150.0))))
            im.paste(self.sheet, (PAPER_X0, 0))
            im.paste(self.text_layer, (PAPER_X0, dy), self.text_layer)
        else:
            im.paste(self.paper_comp, (PAPER_X0, 0))

        # 机身（压在纸面上，纸的下沿没入压纸筒）
        im.paste(self.machine, (0, MACHINE_Y), self.machine)

        # 压纸尺
        im.paste(self.front, (0, 0), self.front)

        # 色带提升器 + 字锤
        if self.cur is not None and self.theta > 0.02:
            lift = 26.0 * min(1.0, self.theta / (math.pi / 2))
            draw_vibrator(im, STRIKE_COL_X(min(self.col, N_COLS - 1)), lift)
        if self.cur is not None:
            col = min(self.car, N_COLS - 1)
            target = (STRIKE_COL_X(col), STRIKE_Y)
            draw_typebar(im, self.theta, target, self.flash, self.fonts)

        # 色带盘 / 旋钮
        draw_spool(im, 648, 700, 50, self.spool_a, PAL["brass_hi"], (26, 20, 18))
        draw_spool(im, 1336, 672, 42, self.spool_b, PAL["brass_hi"], (26, 20, 18))
        draw_knob(im, 188, 668, 60, self.platen_ang, (24, 22, 20), (168, 134, 84))

        # 工程插图
        im.paste(self.panel, (PANEL_X0, PANEL_Y0), self.panel)
        self._draw_panel_live(im)

        # HUD
        self._draw_hud(im)
        return im

    def _draw_panel_live(self, im: Image.Image):
        lay = rgba((PANEL_W, PANEL_H))
        d = ImageDraw.Draw(lay)
        # 小型连杆示意：θ 实时
        ox, oy = 34, 150
        th = self.theta
        tl = 92
        tx = ox + math.cos(math.pi / 2 - th) * tl * 0.55
        ty = oy - math.sin(math.pi / 2 - th) * tl
        d.line([(ox, oy), (tx, ty)], fill=(206, 178, 128, 220), width=2)
        d.ellipse([tx - 3, ty - 3, tx + 3, ty + 3], fill=(255, 226, 176, 230))
        d.arc([ox - 34, oy - 34, ox + 34, oy + 34], 270, 270 + th * 180 / math.pi,
              fill=(143, 47, 47, 200), width=1)
        try:
            d.text((ox + 40, oy - 46), f"{math.degrees(th):.0f}deg", font=self.fonts.fig_sm,
                   fill=(196, 172, 132, 210))
        except Exception:
            pass

        # θ(t) 曲线（过去 2.4s）
        px0, py0, px1, py1 = 12, 208, PANEL_W - 12, PANEL_H - 30
        ns = 220
        pts = []
        for i in range(ns):
            ts = self.t_now - 2400.0 + 2400.0 * i / (ns - 1)
            v = self._theta_at(ts)
            x = px0 + (px1 - px0) * i / (ns - 1)
            y = py1 - (py1 - py0) * (v / (math.pi / 2))
            pts.append((x, y))
        d.line(pts, fill=(178, 206, 216, 210), width=1)
        # 播放头
        d.line([(pts[-1][0], py0), (pts[-1][0], py1)], fill=(143, 47, 47, 130), width=1)
        d.ellipse([pts[-1][0] - 3, pts[-1][1] - 3, pts[-1][0] + 3, pts[-1][1] + 3],
                  fill=(240, 226, 200, 230))
        im.paste(lay, (PANEL_X0, PANEL_Y0), lay)

    def _theta_at(self, ts: float) -> float:
        for st in reversed(self.strikes):
            if st.t0 <= ts:
                idx = int((ts - st.t0) / MECH["dt_ms"])
                if 0 <= idx < len(st.theta):
                    return float(st.theta[idx])
                return 0.0
        return 0.0

    def _draw_hud(self, im: Image.Image):
        x = 74
        y = 902
        l1 = getattr(self, "model_caption", "LIF model | metadata not supplied")
        l2 = self.last_decision
        deg = math.degrees(self.theta)
        l3 = f"strike F {self.force:4.1f} N · θ {deg:3.0f}°"
        im.paste(self.hud.line(1, l1), (x, y), self.hud.line(1, l1))
        im.paste(self.hud.line(2, l2), (x, y + 32), self.hud.line(2, l2))
        im.paste(self.hud.line(3, l3), (x, y + 64), self.hud.line(3, l3))

        # 左上角片名
        t = "FLYSCRIPTORIUM · 微光成书机"
        img = rgba((520, 40))
        dd = ImageDraw.Draw(img)
        tracked_text(dd, 2, 6, t, self.fonts.caption, (196, 186, 168, 120), 2.2)
        im.paste(img, (74, 52), img)


# =====================================================================
# 渲染 / 编码
# =====================================================================
def ffmpeg_cmd(out: str, w: int, h: int, fps: int, crf: int, preset: str,
               scale_from: Tuple[int, int]) -> List[str]:
    vf = []
    if (w, h) != scale_from:
        vf = ["-vf", f"scale={w}:{h}:flags=lanczos"]
    return ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{scale_from[0]}x{scale_from[1]}",
            "-r", str(fps), "-i", "-", "-an"] + vf + [
            "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]


def choose_stills(events: List[Event], start_ms: float, end_ms: float,
                  strikes: Dict[float, Strike]) -> List[Tuple[str, float]]:
    def first(kind, lo, hi):
        for e in events:
            if e.kind == kind and lo <= e.t <= hi:
                return e
        return None

    out: List[Tuple[str, float]] = []
    span = max(1.0, end_ms - start_ms)
    fr = 1000.0 / 30.0

    out.append(("01_opening", start_ms + min(900.0, span * 0.05)))
    k = first("key", start_ms, end_ms)
    if k:
        ch = str(k.data.get("char", "·"))[:1] or "·"
        imp = solve_strike(k.t, ch, 2.2).t_impact
        out.append(("02_first_key", min(k.t + imp + fr, end_ms - fr)))
    else:
        out.append(("02_first_key", start_ms + span * 0.2))
    lf = first("linefeed", start_ms, end_ms)
    out.append(("03_linefeed", (lf.t + 80.0) if lf else start_ms + span * 0.35))
    pg = first("page", start_ms, end_ms)
    out.append(("04_page_turn", (pg.t + 150.0) if pg else start_ms + span * 0.5))
    ch = first("chapter", start_ms, end_ms)
    out.append(("05_chapter", (ch.t + 760.0) if ch else start_ms + span * 0.65))
    out.append(("06_ending", end_ms - fr))
    return [(n, clamp(t, start_ms, end_ms)) for n, t in out]


def render(args) -> dict:
    events = load_events(args.events)
    if not events:
        raise SystemExit("no events")
    scene = Scene(events, args.width, args.height, args.fps)
    speed = max(1e-6, args.speed)
    frame_ms_v = 1000.0 / args.fps             # 视频帧长
    frame_ms_e = frame_ms_v * speed            # 事件时间步长

    start_ms = max(0.0, args.start * 1000.0)
    if args.duration is not None:
        dur_ms = args.duration * 1000.0
    else:
        dur_ms = max(frame_ms_v, scene.t_end - start_ms) / speed
    end_ms = min(scene.t_end, start_ms + dur_ms * speed)
    n_frames = int(math.floor((end_ms - start_ms) / frame_ms_e + 1e-6))
    n_frames = max(1, n_frames)

    if scene.verbose:
        print(f"[typewriter] events={len(events)} t={events[0].t:.0f}..{events[-1].t:.0f}ms "
              f"speed={speed} frames={n_frames} base={scene.build_ms:.0f}ms")

    # 预解 strikes 以挑静帧时刻
    all_strikes = {round(st.t0, 3): st for st in scene.strikes}
    stills = choose_stills(events, start_ms, end_ms, all_strikes) if args.stills else []
    still_frames: Dict[int, str] = {}
    for name, te in stills:
        idx = int(round((te - start_ms) / frame_ms_e))
        idx = max(0, min(n_frames - 1, idx))
        still_frames[idx] = name
    if stills and scene.verbose:
        for name, te in stills:
            print(f"[typewriter] still {name} @ {te/1000:7.2f}s")

    outdir = os.path.dirname(os.path.abspath(args.out))
    if outdir:
        os.makedirs(outdir, exist_ok=True)
    if args.stills:
        os.makedirs(args.stills, exist_ok=True)

    proc = subprocess.Popen(ffmpeg_cmd(args.out, args.width, args.height, args.fps,
                                       args.crf, args.preset, (DW, DH)),
                            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                            stderr=subprocess.PIPE)
    assert proc.stdin is not None

    t_start = time.perf_counter()
    written = 0
    still_files: List[str] = []
    for i in range(n_frames):
        te = start_ms + i * frame_ms_e
        scene.advance(te)
        img = scene.compose()
        data = img.tobytes()
        try:
            proc.stdin.write(data)
        except (BrokenPipeError, OSError):
            err = proc.stderr.read().decode("utf-8", "replace") if proc.stderr else ""
            raise SystemExit(f"ffmpeg died:\n{err}")
        written += 1
        if i in still_frames:
            name = still_frames[i]
            fn = os.path.join(args.stills, f"{name}_{te/1000:07.3f}s.png")
            out_img = img
            if args.width != DW or args.height != DH:
                out_img = img.resize((args.width, args.height), Image.Resampling.LANCZOS)
            out_img.save(fn)
            still_files.append(fn)
        if scene.verbose and i and i % 300 == 0:
            el = time.perf_counter() - t_start
            print(f"  .. {i}/{n_frames} frames  {i/el:5.1f} fps  {el:6.1f}s")

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        err = proc.stderr.read().decode("utf-8", "replace") if proc.stderr else ""
        raise SystemExit(f"ffmpeg exited {rc}\n{err}")
    wall = time.perf_counter() - t_start

    res = {
        "frames": written,
        "wall_s": wall,
        "fps": written / wall if wall > 0 else 0.0,
        "stills": still_files,
        "base_ms": scene.build_ms,
    }
    if scene.verbose:
        print(f"[typewriter] wrote {written} frames in {wall:.2f}s "
              f"({written/wall:.1f} fps) -> {args.out}")
        for f in still_files:
            print(f"[typewriter] still: {f}")
    return res


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        prog="python -m render.typewriter",
        description="19 世纪机械打字机程序化渲染（事件流 -> MP4）")
    ap.add_argument("--events", required=True, help="SPEC §4 的 JSONL 事件流")
    ap.add_argument("--out", required=True, help="输出 MP4")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--speed", type=float, default=1.0,
                    help="播放倍率：1.0 表示 1ms 事件时间 = 1ms 视频时间")
    ap.add_argument("--stills", default=None, help="存 6 张审查 PNG 的目录")
    ap.add_argument("--start", type=float, default=0.0, help="起始位置（事件时间，秒）")
    ap.add_argument("--duration", type=float, default=None,
                    help="成片长度（视频秒）；默认铺满整条事件流")
    ap.add_argument("--crf", type=int, default=19)
    ap.add_argument("--preset", default="fast")
    ap.add_argument("--preview", type=float, default=None,
                    help="只渲一帧到 PNG 以便调试（事件时间 ms）")
    ap.add_argument("--preview-out", default=None)
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)

    if a.preview is not None:
        events = load_events(a.events)
        scene = Scene(events, a.width, a.height, a.fps, verbose=not a.quiet)
        speed = max(1e-6, a.speed)
        step = 1000.0 / a.fps * speed
        te = 0.0
        while te < a.preview:
            te = min(a.preview, te + step)
            scene.advance(te)
        img = scene.compose()
        out = a.preview_out or "preview.png"
        os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
        img.save(out)
        print(f"preview -> {out}  (t={te:.1f}ms, base={scene.build_ms:.0f}ms)")
        return 0

    render(a)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
