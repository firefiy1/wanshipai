#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网点印刷语言 · 卡背原型
================================
对标参考图的核心手法，不是为了模仿它的构图，而是取它的三件事：

1. 整张只有一个印刷语言（AM 网点），照片和符号共用同一套网点
2. 主体是"剪影 + 网点"，用密度表达明暗，不是线框
3. 几何层与主体互相穿插遮挡，形成层次，而不是并排放置

单色紫灰，暖白纸。
"""

import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

W, H = 1024, 1434
HALF = H // 2

INK = (74, 68, 96)          # 紫灰主墨
INK_SOFT = (108, 101, 132)
PAPER = (243, 241, 235)

FONT_DIR = "C:/Windows/Fonts"
F_MONO = os.path.join(FONT_DIR, "LiberationMono-Regular.ttf")
F_MONO_B = os.path.join(FONT_DIR, "LiberationMono-Bold.ttf")

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "pier-night.png")


# ---------------------------------------------------------------- 网点

def halftone(img_l, cell=5, contrast=1.0):
    """AM 网点：每 cell 一个圆点，半径由该 cell 的暗度决定。"""
    w, h = img_l.size
    gw, gh = max(1, w // cell), max(1, h // cell)
    small = img_l.resize((gw, gh), Image.BOX)
    a = np.asarray(small, dtype=np.float32) / 255.0
    a = np.clip((a - 0.5) * contrast + 0.5, 0, 1)

    dots = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(dots)
    rmax = cell * 0.78
    for j in range(gh):
        for i in range(gw):
            r = (1.0 - a[j, i]) * rmax
            if r < 0.45:
                continue
            cx, cy = i * cell + cell * 0.5, j * cell + cell * 0.5
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=0)
    return dots


def mono(img_l, black=INK, white=PAPER):
    return ImageOps.colorize(img_l, black=black, white=white)


# ---------------------------------------------------------------- 素材

def cover(im, w, h):
    r, tr = im.width / im.height, w / h
    if r > tr:
        nh, nw = h, max(1, round(im.width * h / im.height))
    else:
        nw, nh = w, max(1, round(im.height * w / im.width))
    im2 = im.resize((nw, nh), Image.LANCZOS)
    left, top = (nw - w) // 2, (nh - h) // 2
    return im2.crop((left, top, left + w, top + h))


def to_gray_contrast(im, lo=0.06, hi=0.78, gamma=0.94):
    g = im.convert("L")
    a = np.asarray(g, dtype=np.float32) / 255.0
    a = np.clip((a - lo) / (hi - lo), 0, 1) ** gamma
    return Image.fromarray((a * 255).astype(np.uint8), "L")


def subject_crop(path):
    """从原图里取船作为本次的主体（事件的载体）。"""
    im = Image.open(path)
    # 原图 1672x941；船在右侧
    box = (1060, 300, 1520, 790)
    return im.crop(box)


# ---------------------------------------------------------------- 几何层（1x 逻辑坐标）

def draw_geo_back(layer):
    """主墨层之下的几何：被主体遮挡的部分。"""
    d = ImageDraw.Draw(layer)
    lw = 1
    # 大圆环
    d.ellipse([512 - 306, 330 - 306, 512 + 306, 330 + 306], outline=INK_SOFT + (120,), width=lw)
    # 斜向长椭圆轨道
    trk = Image.new("RGBA", (760, 300), (0, 0, 0, 0))
    td = ImageDraw.Draw(trk)
    td.ellipse([0, 0, 759, 299], outline=INK + (150,), width=lw)
    trk = trk.rotate(-17, resample=Image.BICUBIC, expand=False)
    layer.alpha_composite(trk, (120, 300))
    # 左下小圆点轨道
    for i in range(9):
        ang = math.radians(150 + i * 11)
        x = 300 + 240 * math.cos(ang)
        y = 560 + 120 * math.sin(ang)
        r = 2.2
        d.ellipse([x - r, y - r, x + r, y + r], fill=INK_SOFT + (110,))


def draw_geo_front(layer):
    """压在主体之上的几何：穿插的关键。"""
    d = ImageDraw.Draw(layer)
    lw = 1
    # 四角星芒（细长、长短交替）
    cx, cy = 470, 300
    for ang, ln in ((-90, 92), (90, 74), (-45, 58), (135, 58),
                    (-137, 44), (43, 44), (0, 66), (180, 52)):
        a = math.radians(ang)
        d.line([(cx, cy), (cx + ln * math.cos(a), cy + ln * math.sin(a))],
               fill=INK + (200,), width=lw)
    # 星芒中心菱形
    k = 7
    d.polygon([(cx, cy - k), (cx + k * 0.55, cy), (cx, cy + k), (cx - k * 0.55, cy)],
              fill=INK + (230,))
    # 垂直标尺箭头
    ax = 430
    d.line([(ax, 470), (ax, 646)], fill=INK + (170,), width=lw)
    d.polygon([(ax, 660), (ax - 5, 644), (ax + 5, 644)], fill=INK + (200,))
    for i in range(4):
        d.line([(ax - 3, 500 + i * 34), (ax + 3, 500 + i * 34)], fill=INK + (150,), width=lw)
    # 右上信息条（未写内容的横线，留想象）
    d.line([(700, 118), (836, 118)], fill=INK + (190,), width=lw)
    d.line([(700, 132), (792, 132)], fill=INK_SOFT + (150,), width=lw)
    # 椭圆轨道前端压在主体上的一小段
    trk = Image.new("RGBA", (760, 300), (0, 0, 0, 0))
    td = ImageDraw.Draw(trk)
    td.arc([0, 0, 759, 299], start=196, end=250, fill=INK + (190,), width=1)
    trk = trk.rotate(-17, resample=Image.BICUBIC, expand=False)
    layer.alpha_composite(trk, (120, 300))


# ---------------------------------------------------------------- 下半区

def build_bottom():
    layer = Image.new("RGBA", (W, HALF), PAPER + (255,))
    geo_back = Image.new("RGBA", (W, HALF), (0, 0, 0, 0))
    draw_geo_back(geo_back)
    layer.alpha_composite(geo_back)

    # 主体：船的网点剪影
    sub = subject_crop(SRC)
    sub = to_gray_contrast(sub, lo=0.02, hi=0.62, gamma=1.15)
    sw, sh = 300, 330
    sub = cover(sub, sw, sh)
    dots = halftone(sub, cell=4, contrast=1.5)
    tile = mono(dots, black=INK + (255,), white=(0, 0, 0, 0))

    # 让网点白底透明：直接用 L 通道做 alpha 反相
    alpha = ImageOps.invert(dots)
    tile = Image.new("RGBA", dots.size, INK + (0,))
    tile.putalpha(alpha)
    layer.alpha_composite(tile, (556, 178))

    geo_front = Image.new("RGBA", (W, HALF), (0, 0, 0, 0))
    draw_geo_front(geo_front)
    layer.alpha_composite(geo_front)

    # 纸纹 + 轻微扫描杂点，让网点和纸不分层
    arr = np.asarray(layer.convert("RGB"), dtype=np.float32) / 255.0
    rng = np.random.default_rng(21)
    hh, ww = arr.shape[:2]
    tex = rng.normal(0, 1, (hh // 2, ww // 2)).astype(np.float32)
    tex = np.asarray(Image.fromarray(((tex * 0.5 + 0.5) * 255).clip(0, 255).astype(np.uint8))
                     .resize((ww, hh), Image.BICUBIC), dtype=np.float32) / 255.0
    arr *= (1.0 + (tex - 0.5) * 0.045)[..., None]
    return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGB")


# ---------------------------------------------------------------- 上半区

def build_top():
    im = cover(Image.open(SRC).convert("L"), W, HALF)
    im = to_gray_contrast(im, lo=0.04, hi=0.80, gamma=0.92)
    dots = halftone(im, cell=4)
    return mono(dots)


# ---------------------------------------------------------------- 合成 + 排版

def build(out):
    top = build_top()
    bot = build_bottom()

    out_im = Image.new("RGB", (W, H), PAPER)
    out_im.paste(top, (0, 0))
    out_im.paste(bot, (0, HALF))

    d = ImageDraw.Draw(out_im)
    # 系统标注：只作为索引，不做标题
    f1 = ImageFont.truetype(F_MONO_B, 15)
    f2 = ImageFont.truetype(F_MONO, 9)
    d.text((56, 1358), "04", font=f1, fill=INK)
    d.line([(96, 1367), (134, 1367)], fill=INK_SOFT, width=1)
    d.text((W - 56, 1362), "E V - 0 4", font=f2, fill=INK_SOFT, anchor="ra")
    d.text((56, HALF + 34), "E V E N T", font=f2, fill=INK_SOFT)

    out_im.save(out, "PNG", optimize=True)
    print("wrote", out)


if __name__ == "__main__":
    o = os.path.join(HERE, "out", "halftone-04-event.png")
    os.makedirs(os.path.dirname(o), exist_ok=True)
    build(o)
