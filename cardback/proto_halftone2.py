#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网点印刷语言 · 卡背原型 v2
================================
修正 v1 的致命问题：风景图没有孤立轮廓，网点会铺满整张。
v2 的做法：

- 上半区：照片提亮到中间调，网点只在暗部密集，形成可读的明暗层次
- 下半区：自绘剪影形状，网点只在形状内部按渐变分布，形状外是纸白
- 几何层与剪影互相穿插（圆环在剪影后，椭圆前段压在剪影上）
"""

import math
import os

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

W, H = 1024, 1434
HALF = H // 2

INK = (74, 68, 96)
INK_SOFT = (112, 105, 136)
PAPER = (243, 241, 235)

FONT_DIR = "C:/Windows/Fonts"
F_MONO = os.path.join(FONT_DIR, "LiberationMono-Regular.ttf")
F_MONO_B = os.path.join(FONT_DIR, "LiberationMono-Bold.ttf")

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "pier-night.png")


# ---------------------------------------------------------------- 网点

def halftone(img_l, cell=5):
    w, h = img_l.size
    gw, gh = max(1, w // cell), max(1, h // cell)
    small = img_l.resize((gw, gh), Image.BOX)
    a = np.asarray(small, dtype=np.float32) / 255.0

    dots = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(dots)
    rmax = cell * 0.80
    for j in range(gh):
        row = a[j]
        for i in range(gw):
            r = (1.0 - row[i]) * rmax
            if r < 0.45:
                continue
            cx, cy = i * cell + cell * 0.5, j * cell + cell * 0.5
            if r >= rmax - 0.2:                     # 全黑 cell 直接铺满，避免缝
                d.rectangle([cx - rmax, cy - rmax, cx + rmax, cy + rmax], fill=0)
            else:
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=0)
    return dots


def mono(img_l):
    return ImageOps.colorize(img_l, black=INK, white=PAPER)


def cover(im, w, h):
    r, tr = im.width / im.height, w / h
    if r > tr:
        nh, nw = h, max(1, round(im.width * h / im.height))
    else:
        nw, nh = w, max(1, round(im.height * w / im.width))
    im2 = im.resize((nw, nh), Image.LANCZOS)
    left, top = (nw - w) // 2, (nh - h) // 2
    return im2.crop((left, top, left + w, top + h))


def tone(im, lift=0.0, gamma=1.0, lo=0.0, hi=1.0):
    """提亮 + 曲线。lift 越大越亮。"""
    g = im.convert("L")
    a = np.asarray(g, dtype=np.float32) / 255.0
    a = np.clip((a - lo) / max(1e-6, hi - lo), 0, 1)
    a = a ** gamma
    a = a * (1 - lift) + lift
    return Image.fromarray((a * 255).astype(np.uint8), "L")


# ---------------------------------------------------------------- 主体剪影

def sail_mask(size=344):
    """自绘帆船剪影：船体 + 桅杆 + 主帆 + 前帆。"""
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    s = size / 344.0

    def P(pts):
        return [(x * s, y * s) for x, y in pts]

    # 船体（上宽下窄，底边略弧）
    d.polygon(P([(44, 246), (300, 246), (272, 306), (150, 316), (74, 302)]), fill=255)
    # 桅杆
    d.polygon(P([(168, 36), (176, 36), (176, 250), (168, 250)]), fill=255)
    # 主帆（右侧三角，边缘略鼓）
    d.polygon(P([(180, 58), (180, 238), (296, 238)]), fill=255)
    # 前帆（左侧三角）
    d.polygon(P([(160, 96), (160, 238), (56, 238)]), fill=255)
    return m


def silhouette_dots(size=344, cell=4):
    """剪影内按垂直渐变布网点：帆尖浅、船体深。"""
    grad = Image.linear_gradient("L").resize((size, size), Image.BICUBIC)
    # linear_gradient 上黑下白；我们要帆尖浅、船体深 → 直接用
    dots = halftone(grad, cell=cell)
    mask = sail_mask(size)
    alpha = ImageChops.multiply(ImageOps.invert(dots), mask)
    tile = Image.new("RGBA", (size, size), INK + (0,))
    tile.putalpha(alpha)
    return tile


# ---------------------------------------------------------------- 几何层

def geo_back():
    layer = Image.new("RGBA", (W, HALF), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # 大圆环
    d.ellipse([512 - 300, 352 - 300, 512 + 300, 352 + 300],
              outline=INK_SOFT + (135,), width=1)
    # 斜长椭圆轨道
    trk = Image.new("RGBA", (820, 260), (0, 0, 0, 0))
    ImageDraw.Draw(trk).ellipse([0, 0, 819, 259], outline=INK + (160,), width=1)
    layer.alpha_composite(trk.rotate(-16, resample=Image.BICUBIC, expand=False), (86, 320))
    # 左下小圆点弧
    for i in range(10):
        ang = math.radians(146 + i * 9.5)
        x, y = 268 + 250 * math.cos(ang), 556 + 128 * math.sin(ang)
        r = 2.0
        d.ellipse([x - r, y - r, x + r, y + r], fill=INK_SOFT + (120,))
    return layer


def geo_front():
    layer = Image.new("RGBA", (W, HALF), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # 四角星芒（短、克制）
    cx, cy = 468, 286
    for ang, ln in ((-90, 74), (90, 60), (-48, 46), (132, 46),
                    (-140, 34), (40, 34), (0, 52), (180, 42)):
        a = math.radians(ang)
        d.line([(cx, cy), (cx + ln * math.cos(a), cy + ln * math.sin(a))],
               fill=INK + (185,), width=1)
    k = 6
    d.polygon([(cx, cy - k), (cx + k * 0.6, cy), (cx, cy + k), (cx - k * 0.6, cy)],
              fill=INK + (225,))
    # 垂直标尺 + 箭头
    ax = 424
    d.line([(ax, 486), (ax, 640)], fill=INK + (165,), width=1)
    d.polygon([(ax, 656), (ax - 4.5, 640), (ax + 4.5, 640)], fill=INK + (205,))
    for i in range(3):
        d.line([(ax - 3, 512 + i * 38), (ax + 3, 512 + i * 38)], fill=INK + (140,), width=1)
    # 右上信息条
    d.line([(706, 116), (840, 116)], fill=INK + (185,), width=1)
    d.line([(706, 130), (786, 130)], fill=INK_SOFT + (150,), width=1)
    return layer


# ---------------------------------------------------------------- 半区

def build_bottom():
    base = Image.new("RGBA", (W, HALF), PAPER + (255,))
    base.alpha_composite(geo_back())

    sil = silhouette_dots(344, cell=4)
    base.alpha_composite(sil, (566, 196))

    base.alpha_composite(geo_front())

    arr = np.asarray(base.convert("RGB"), dtype=np.float32) / 255.0
    rng = np.random.default_rng(21)
    hh, ww = arr.shape[:2]
    t = rng.normal(0, 1, (hh // 3, ww // 3)).astype(np.float32)
    t = np.asarray(Image.fromarray(((t * 0.5 + 0.5) * 255).clip(0, 255).astype(np.uint8))
                   .resize((ww, hh), Image.BICUBIC), dtype=np.float32) / 255.0
    arr *= (1.0 + (t - 0.5) * 0.05)[..., None]
    return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGB")


def build_top():
    im = cover(Image.open(SRC), W, HALF)
    im = tone(im, lift=0.62, gamma=0.50, lo=0.02, hi=0.95)
    return mono(halftone(im, cell=4))


# ---------------------------------------------------------------- 合成

def build(out):
    out_im = Image.new("RGB", (W, H), PAPER)
    out_im.paste(build_top(), (0, 0))
    out_im.paste(build_bottom(), (0, HALF))

    d = ImageDraw.Draw(out_im)
    f1 = ImageFont.truetype(F_MONO_B, 15)
    f2 = ImageFont.truetype(F_MONO, 9)
    d.text((56, 1360), "04", font=f1, fill=INK)
    d.line([(96, 1369), (134, 1369)], fill=INK_SOFT, width=1)
    d.text((W - 56, 1364), "E V - 0 4", font=f2, fill=INK_SOFT, anchor="ra")
    d.text((56, HALF + 36), "E V E N T", font=f2, fill=INK_SOFT)

    out_im.save(out, "PNG", optimize=True)
    print("wrote", out)


if __name__ == "__main__":
    o = os.path.join(HERE, "out", "halftone-v2.png")
    os.makedirs(os.path.dirname(o), exist_ok=True)
    build(o)
