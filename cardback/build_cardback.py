#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
卡背生成器 · CARD BACK BUILDER
================================
一张卡背 = 上半区真实摄影（等比延展，主体零变形） + 下半区抽象符号（几何解构系统）

画幅：1024 x 1434（严格 5:7，与 exec/web/styles.css 的 .card-face aspect-ratio:5/7 一致）
分割：y = 717 处水平硬切，上下各 717px，严格 50% / 50%

用法：
  python build_cardback.py --all --photo ../pier-night.png
  python build_cardback.py --type event --photo ../pier-night.png --out out/04-event.png

符号系统四类（共享同一套几何语法）：
  character 角色   头肩轮廓弧 + 模块肩平面 + 颈节点
  item      道具   容器梯形轮廓 + 截面线 + 内容节点 + 提手弧
  equipment 装备   三层错位装甲板 + 贯通轴线 + 板心节点
  event     事件   意图弦（虚）vs 实际路径弧（实）+ 转折断口 + 终点环
"""

import argparse
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------- 基础规格

W, H = 1024, 1434          # 5:7 竖版
HALF = H // 2              # 717 —— 严格上下各一半
SS = 4                     # 超采样倍率（符号层）
SW, SH = W * SS, HALF * SS

INK = {
    "character": (31, 94, 90),    # 青绿 archive teal
    "item":      (184, 90, 40),   # 橙 burnt orange
    "equipment": (42, 74, 140),   # 蓝 steel blue
    "event":     (192, 35, 107),  # 洋红 magenta
}
PAPER = (242, 239, 232)       # 暖白纸
GREY = (140, 133, 120)        # 档案灰
DEEP = (26, 26, 24)           # 深墨

SPEC = {
    "character": dict(idx="01", code="CH-01", en="FIG / CHARACTER"),
    "item":      dict(idx="02", code="IT-02", en="FIG / ITEM"),
    "equipment": dict(idx="03", code="EQ-03", en="FIG / EQUIPMENT"),
    "event":     dict(idx="04", code="EV-04", en="FIG / EVENT"),
}

FONT_DIR = "C:/Windows/Fonts"
F_MONO = os.path.join(FONT_DIR, "LiberationMono-Regular.ttf")
F_MONO_B = os.path.join(FONT_DIR, "LiberationMono-Bold.ttf")


# ---------------------------------------------------------------- 绘图工具

def arc_pts(cx, cy, rx, ry, a0, a1, n=200):
    """椭圆弧采样点。角度：0°=3点钟，顺时针为正（y 向下）。"""
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return pts


def rot_rect(cx, cy, w, h, deg):
    """旋转矩形四角。"""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        out.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    return out


def dashed(d, p0, p1, dash=7, gap=7, width=1, fill=(0, 0, 0, 255)):
    x0, y0 = p0
    x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0)
    if L <= 0:
        return
    step = dash + gap
    i = 0.0
    while i < L:
        t0, t1 = i / L, min(1.0, (i + dash) / L)
        d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0),
                (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=fill, width=width)
        i += step


def spaced_text(d, xy, text, font, fill, spacing=0.0, align="left"):
    """带字距的文本，手动逐字排版（PIL 无原生 letter-spacing）。"""
    widths = [d.textlength(ch, font=font) for ch in text]
    total = sum(widths) + spacing * max(0, len(text) - 1)
    x = xy[0]
    if align == "right":
        x -= total
    elif align == "center":
        x -= total / 2
    for ch, w in zip(text, widths):
        d.text((x, xy[1]), ch, font=font, fill=fill)
        x += w + spacing
    return total


class SD:
    """坐标缩放代理：符号函数用逻辑像素书写，自动映射到超采样空间。
    线宽不做缩放（调用方已按 SS 给出物理像素）。"""

    def __init__(self, d, s):
        self.d, self.s = d, s

    def _s(self, pts):
        return [(x * self.s, y * self.s) for x, y in pts]

    def line(self, pts, fill=None, width=1, joint=None):
        self.d.line(self._s(pts), fill=fill, width=width, joint=joint)

    def ellipse(self, box, outline=None, fill=None, width=1):
        self.d.ellipse([v * self.s for v in box], outline=outline, fill=fill, width=width)

    def rectangle(self, box, outline=None, fill=None, width=1):
        self.d.rectangle([v * self.s for v in box], outline=outline, fill=fill, width=width)

    def polygon(self, pts, outline=None, fill=None, width=1):
        self.d.polygon(self._s(pts), outline=outline, fill=fill, width=width)


# ---------------------------------------------------------------- 符号（SS 空间）

def sym_character(d, cx, cy, ink, lw):
    """角色：头环（开口朝向叙事方向）+ 颈双线 + 解构肩梯形。
    可读为人形标识，但用负空间和解构保留了距离感。"""
    hy = cy - 88
    # 头：一个 250° 的环，缺口在右下 —— 不画满，是"未完成的半身"
    d.line(arc_pts(cx, hy, 60, 60, -58, 196), fill=ink, width=lw, joint="curve")
    # 头内节点：视线/意识中心
    d.rectangle([cx - 5, hy - 5, cx + 5, hy + 5], fill=ink)
    # 颈：两条极短的承重线，中间留空
    d.line([(cx - 15, hy + 58), (cx - 15, hy + 80)], fill=ink, width=lw)
    d.line([(cx + 15, hy + 58), (cx + 15, hy + 80)], fill=ink, width=lw)
    # 肩：梯形平面，顶边被水平线切成负空间
    ty = hy + 80
    d.line([(cx - 74, ty), (cx + 74, ty), (cx + 126, ty + 96), (cx - 126, ty + 96), (cx - 74, ty)],
           fill=ink, width=lw, joint="curve")
    d.line([(cx - 100, ty + 46), (cx + 100, ty + 46)], fill=ink, width=max(1, lw - 1))


def sym_item(d, cx, cy, ink, lw):
    """道具：容器剖面 —— 上宽下窄的器形 + 截面线 + 内容物节点 + 提手弧。"""
    top, bot = cy - 108, cy + 92
    tw, bw = 66, 48
    d.line([(cx - tw, top), (cx + tw, top), (cx + bw, bot), (cx - bw, bot), (cx - tw, top)],
           fill=ink, width=lw, joint="curve")
    # 截面线：向左侧越出器身，作为"测量/剖面"的语言
    yl = top + (bot - top) * 0.34
    d.line([(cx - tw - 38, yl), (cx + tw, yl)], fill=ink, width=lw)
    # 内容节点
    r = 13
    d.ellipse([cx - r, cy + 34 - r, cx + r, cy + 34 + r], fill=ink)
    # 提手：上半圆弧，与器身留出缝隙
    d.line(arc_pts(cx, top, 46, 46, 182, 358), fill=ink, width=lw, joint="curve")


def sym_equipment(d, cx, cy, ink, lw):
    """装备：三层错位装甲板 —— 同一模块被手工堆叠，角度依次偏转。"""
    d.line([(cx, cy - 168), (cx, cy + 168)], fill=ink, width=lw)
    for dyy, deg in ((-104, -3.2), (0, 1.4), (104, 4.6)):
        d.polygon(rot_rect(cx, cy + dyy, 148, 78, deg), outline=ink, width=lw)
    # 板心节点
    d.rectangle([cx - 6, cy - 6, cx + 6, cy + 6], fill=ink)


def sym_event(d, cx, cy, ink, lw):
    """事件：意图弦（虚）与实际路径弧（实）的偏离 —— 叙事关系本身成为图形。"""
    rx, ry = 170, 138
    p0 = (cx + rx * math.cos(math.radians(168)), cy + ry * math.sin(math.radians(168)))
    p1 = (cx + rx * math.cos(math.radians(8)), cy + ry * math.sin(math.radians(8)))
    # 意图：两点之间的直线（虚线，弱）
    dashed(d, p0, p1, dash=7, gap=8, width=max(1, lw - 1), fill=ink[:3] + (140,))
    # 实际：向下绕行的弧
    d.line(arc_pts(cx, cy, rx, ry, 168, 8), fill=ink, width=lw, joint="curve")
    # 起点：实心
    d.ellipse([p0[0] - 8, p0[1] - 8, p0[0] + 8, p0[1] + 8], fill=ink)
    # 最低点：断口（转折发生在这里）
    d.ellipse([cx - 13, cy + ry - 13, cx + 13, cy + ry + 13], outline=ink, width=lw)
    # 终点：空心环
    d.ellipse([p1[0] - 21, p1[1] - 21, p1[0] + 21, p1[1] + 21], outline=ink, width=lw)


SYMBOLS = {
    "character": sym_character,
    "item": sym_item,
    "equipment": sym_equipment,
    "event": sym_event,
}


def build_symbol_layer(kind):
    """在超采样空间画符号（逻辑坐标 1024x717），返回 RGBA（W x HALF）。"""
    ink = INK[kind]
    layer = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = SD(ImageDraw.Draw(layer), SS)
    cx, cy = W / 2, HALF * 0.44
    SYMBOLS[kind](d, cx, cy, ink + (255,), max(2, round(1.8 * SS)))

    # 印刷对位标记（registration mark）：符号右上，极细
    grey = GREY + (110,)
    mx, my = W - 96, 74
    d.ellipse([mx - 9, my - 9, mx + 9, my + 9], outline=grey, width=max(1, round(0.8 * SS)))
    d.line([(mx - 15, my), (mx + 15, my)], fill=grey, width=max(1, round(0.8 * SS)))
    d.line([(mx, my - 15), (mx, my + 15)], fill=grey, width=max(1, round(0.8 * SS)))

    # 系统基线：下半区顶部一条 hairline（分栏逻辑，不承重）
    d.line([(64, 30), (W - 64, 30)], fill=GREY + (70,), width=max(1, round(0.8 * SS)))

    return layer.resize((W, HALF), Image.LANCZOS)


# ---------------------------------------------------------------- 纹理

def value_noise(h, w, cell, seed):
    rng = np.random.default_rng(seed)
    small = rng.random((max(2, h // cell), max(2, w // cell))).astype(np.float32)
    img = Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(img, dtype=np.float32) / 255.0


def paper_texture(h, w):
    """多尺度纸纹 —— 只看得到纤维，看不到脏块。"""
    t = (0.55 * value_noise(h, w, 22, 11)
         + 0.45 * value_noise(h, w, 5, 33))
    return t


def apply_print_texture(rgb, seed=7):
    """复印颗粒 / 扫描噪点 / 纸纹 / 边缘印刷不均。"""
    h, w, _ = rgb.shape
    rng = np.random.default_rng(seed)
    a = rgb.astype(np.float32) / 255.0

    # 纸纹（极轻的亮度起伏）
    tex = paper_texture(h, w)
    a *= (1.0 + (tex - 0.5) * 0.028)[..., None]

    # 复印颗粒：偏暗部的致密斑点
    lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    grain = rng.normal(0.0, 1.0, (h, w, 1)).astype(np.float32)
    a += grain * (0.016 + 0.030 * (1.0 - lum))[..., None]

    # 扫描噪点：极淡的横向条纹
    rows = rng.normal(0.0, 1.0, (h, 1, 1)).astype(np.float32)
    rows = np.repeat(rows, 2, axis=0)[:h]
    a += rows * 0.0035

    return np.clip(a, 0.0, 1.0)


def bottom_panel(kind):
    """下半区：纸 + 符号 + 错位 + 纹理 + 排版。返回 RGB (W x HALF)。"""
    base = Image.new("RGB", (W, HALF), PAPER)

    sym = build_symbol_layer(kind)
    ink = INK[kind]
    idx = np.asarray(sym, dtype=np.float32) / 255.0
    alpha = idx[..., 3:4]

    # 印刷错位：主墨层 + 偏移的浅色鬼影层（模拟二版套印不准）
    pale = tuple(int(c + (255 - c) * 0.52) for c in ink)
    ghost = Image.new("RGBA", (W, HALF), pale + (0,))
    ghost.putalpha(sym.getchannel("A").point(lambda v: int(v * 0.62)))
    shifted = Image.new("RGBA", (W, HALF), (0, 0, 0, 0))
    shifted.paste(ghost, (5, -4), ghost)
    base = Image.alpha_composite(base.convert("RGBA"), shifted).convert("RGB")

    # 主墨层（色相微偏，模拟二色叠印的偏差）
    solid = Image.new("RGB", (W, HALF), ink)
    base = Image.composite(solid, base, Image.fromarray((alpha[..., 0] * 255).astype(np.uint8)))

    # 排版（1x 分辨率，保证锐利）
    d = ImageDraw.Draw(base)
    f_idx = ImageFont.truetype(F_MONO_B, 20)
    f_tag = ImageFont.truetype(F_MONO, 10)
    f_side = ImageFont.truetype(F_MONO, 10)
    tag_grey = (120, 114, 102)
    sp = SPEC[kind]

    # 编号
    spaced_text(d, (64, 637), sp["idx"], f_idx, DEEP, spacing=7)
    # 编号 — 类别 之间的连接细线
    d.line([(124, 647), (176, 647)], fill=GREY, width=1)
    # 类别（右对齐）
    spaced_text(d, (960, 641), sp["en"], f_tag, tag_grey, spacing=2.2, align="right")

    # 系统位标：四类共用一个索引条，当前类以主色实心占据其位
    cur = int(sp["idx"])
    for i in range(1, 5):
        bx, by = 960 - (5 - i) * 15, 613
        if i == cur:
            d.rectangle([bx, by, bx + 5, by + 5], fill=ink)
        else:
            d.rectangle([bx, by, bx + 5, by + 5], outline=(178, 172, 160), width=1)

    # 左侧竖排档案代码
    vtxt = Image.new("RGBA", (200, 40), (0, 0, 0, 0))
    spaced_text(ImageDraw.Draw(vtxt), (0, 8), sp["code"], f_side, GREY, spacing=2.0)
    vtxt = vtxt.crop(vtxt.getbbox()).rotate(90, expand=True)
    base.paste(vtxt, (40, 402), vtxt)

    seed = {"character": 101, "item": 202, "equipment": 303, "event": 404}[kind]
    rgb = apply_print_texture(np.asarray(base, dtype=np.float32), seed=seed)
    return Image.fromarray((rgb * 255).astype(np.uint8), "RGB")


# ---------------------------------------------------------------- 上半区摄影

def fit_cover(im, w, h):
    """等比缩放铺满画幅后居中裁切 —— 主体比例零改变，画面无黑边。"""
    im = im.convert("RGB")
    r, tr = im.width / im.height, w / h
    if r > tr:                        # 更宽 → 按高适配，裁左右
        nh = h
        nw = max(1, round(im.width * h / im.height))
    else:                             # 更高 → 按宽适配，裁上下
        nw = w
        nh = max(1, round(im.height * w / im.width))
    im2 = im.resize((nw, nh), Image.LANCZOS)
    left, top = (nw - w) // 2, (nh - h) // 2
    return im2.crop((left, top, left + w, top + h))


def grade_photo(im):
    """轻量艺术摄影调色：去饱和、柔和 S 曲线、冷暗部 / 暖亮部、颗粒、极轻暗角。"""
    w, h = im.size
    a = np.asarray(im, dtype=np.float32) / 255.0

    lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    a = lum[..., None] + (a - lum[..., None]) * 0.90      # 轻微去饱和

    st = a * a * (3.0 - 2.0 * a)                          # smoothstep
    a = a * 0.62 + st * 0.38                              # 柔和对比
    a = a * 0.972 + 0.014                                 # 提黑位，压死黑

    # 冷暗部 / 暖亮部（分离色调）
    t = np.clip(lum, 0.0, 1.0)[..., None]
    cool = np.array([-0.008, 0.004, 0.016], dtype=np.float32)
    warm = np.array([0.014, 0.006, -0.010], dtype=np.float32)
    a += cool * (1.0 - t) + warm * t

    # 颗粒
    rng = np.random.default_rng(3)
    a += rng.normal(0.0, 1.0, (h, w, 1)).astype(np.float32) * (0.010 + 0.014 * (1.0 - t))

    # 极轻暗角
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = (xx / w - 0.5) * 2, (yy / h - 0.5) * 2
    r2 = nx * nx + ny * ny
    a *= (1.0 - 0.16 * np.clip(r2, 0, 1))[..., None]

    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "RGB")


def top_panel(photo_path):
    im = Image.open(photo_path)
    return grade_photo(fit_cover(im, W, HALF))


# ---------------------------------------------------------------- 合成

def build(kind, photo_path, out_path):
    top = top_panel(photo_path)
    bot = bottom_panel(kind)

    out = Image.new("RGB", (W, H), PAPER)
    out.paste(top, (0, 0))          # 0 .. 716
    out.paste(bot, (0, HALF))       # 717 .. 1433
    out.save(out_path, "PNG", optimize=True)
    return out_path


def preview(paths, out_path):
    """四张并排预览。"""
    ims = [Image.open(p) for p in paths]
    gap = 24
    w = sum(i.width for i in ims) + gap * (len(ims) - 1)
    h = max(i.height for i in ims)
    canvas = Image.new("RGB", (w, h), (232, 228, 218))
    x = 0
    for i in ims:
        canvas.paste(i, (x, 0))
        x += i.width + gap
    canvas.resize((w // 2, h // 2), Image.LANCZOS).save(out_path, "PNG", optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--type", choices=list(SPEC), help="只做某一类")
    ap.add_argument("--all", action="store_true", help="四类全做")
    ap.add_argument("--photo", required=True, help="上半区照片路径")
    ap.add_argument("--outdir", default=os.path.join(os.path.dirname(__file__), "out"))
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    kinds = list(SPEC) if args.all else [args.type]
    if not kinds or kinds == [None]:
        ap.error("需要 --type 或 --all")

    paths = []
    for k in kinds:
        p = os.path.join(args.outdir, f"{SPEC[k]['idx']}-{k}.png")
        build(k, args.photo, p)
        paths.append(p)
        print("wrote", p, f"{W}x{H}")

    if args.all:
        pv = os.path.join(args.outdir, "preview.png")
        preview(paths, pv)
        print("wrote", pv)


if __name__ == "__main__":
    main()
