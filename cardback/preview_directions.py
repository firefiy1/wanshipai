#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
四个卡背符号方向的实图对比
================================
每个方向用同一种墨色画同一组三类符号（道具 ITEM / 装备 EQUIPMENT / 事件 EVENT），
只比较"形态语言"的差异，不掺色彩变量。

输出：dir-A.png .. dir-D.png（1200x560）
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 560
SS = 3
SW, SH = W * SS, H * SS

PAPER = (244, 241, 234)
INK = (31, 94, 90)
GREY = (138, 131, 118)

FONT_DIR = "C:/Windows/Fonts"
F_MONO = os.path.join(FONT_DIR, "LiberationMono-Regular.ttf")
F_MONO_B = os.path.join(FONT_DIR, "LiberationMono-Bold.ttf")
F_CN = os.path.join(FONT_DIR, "msyh.ttc")


def cn_font(size):
    return ImageFont.truetype(F_CN, size)


# ------------------------------------------------------------------ 工具

class SD:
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


def arc_pts(cx, cy, rx, ry, a0, a1, n=180):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def rot_rect(cx, cy, w, h, deg):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)
            for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]


def spaced(d, xy, text, font, fill, spacing=0.0, align="left"):
    ws = [d.textlength(c, font=font) for c in text]
    total = sum(ws) + spacing * max(0, len(text) - 1)
    x = xy[0] - (total if align == "right" else total / 2 if align == "center" else 0)
    for c, w in zip(text, ws):
        d.text((x, xy[1]), c, font=font, fill=fill)
        x += w + spacing


# ------------------------------------------------------------------ A · SWISS GRID
# 直角、等宽线、被网格切割的负空间。参考 Grid 系列排版扑克牌的国际主义原则。

def A_item(d, cx, cy, ink, lw):
    d.rectangle([cx - 46, cy - 84, cx + 46, cy + 84], outline=ink, width=lw)
    d.line([(cx - 58, cy - 26), (cx + 58, cy - 26)], fill=ink, width=lw)
    d.line([(cx - 46, cy + 30), (cx + 58, cy + 30)], fill=ink, width=lw)
    d.rectangle([cx - 5, cy - 108, cx + 5, cy - 98], fill=ink)


def A_equipment(d, cx, cy, ink, lw):
    d.line([(cx, cy - 108), (cx, cy + 104)], fill=ink, width=lw)
    for i, y in enumerate((-66, 0, 66)):
        d.rectangle([cx - 48 + i * 18, cy + y - 22, cx + 48 + i * 18, cy + y + 22],
                    outline=ink, width=lw)


def A_event(d, cx, cy, ink, lw):
    pts = [(cx - 96, cy + 62), (cx - 18, cy + 62), (cx - 18, cy - 24), (cx + 96, cy - 24)]
    d.line(pts, fill=ink, width=lw, joint="curve")
    d.ellipse([cx - 104, cy + 54, cx - 88, cy + 70], fill=ink)
    d.ellipse([cx - 27, cy - 33, cx - 9, cy - 15], outline=ink, width=lw)
    d.ellipse([cx + 88, cy - 32, cx + 104, cy - 16], fill=ink)


# ------------------------------------------------------------------ B · ARCHIVE SPECIMEN
# 符号被当作藏品剖面：测量线、引线、比例尺、层号。档案 / 实验刊物语言。

def B_item(d, cx, cy, ink, lw):
    # 容器剖面（梯形）
    d.line([(cx - 38, cy - 74), (cx + 38, cy - 74), (cx + 26, cy + 78), (cx - 26, cy + 78),
            (cx - 38, cy - 74)], fill=ink, width=lw, joint="curve")
    # 左侧垂直尺寸线 + 端横
    sx = cx - 88
    d.line([(sx, cy - 74), (sx, cy + 78)], fill=ink, width=max(1, lw - 1))
    for yy in (cy - 74, cy + 78):
        d.line([(sx - 7, yy), (sx + 7, yy)], fill=ink, width=max(1, lw - 1))
    # 引线：从器身指向右上
    d.line([(cx + 20, cy - 30), (cx + 78, cy - 76)], fill=ink, width=max(1, lw - 1))
    d.ellipse([cx + 74, cy - 80, cx + 82, cy - 72], fill=ink)
    # 底部比例尺
    for i in range(3):
        d.line([(cx - 30 + i * 30, cy + 100), (cx - 30 + i * 30, cy + 92)],
               fill=ink, width=max(1, lw - 1))


def B_equipment(d, cx, cy, ink, lw):
    for i, (yy, ww) in enumerate(((-64, 62), (0, 74), (64, 62))):
        d.polygon(rot_rect(cx, cy + yy, ww * 2, 30, 0), outline=ink, width=lw)
        # 右侧层号：以短横线数量编码 01 / 02 / 03
        for k in range(i + 1):
            d.line([(cx + 88 + k * 10, cy + yy), (cx + 88 + k * 10, cy + yy - 6)],
                   fill=ink, width=max(1, lw - 1))
    d.line([(cx, cy - 104), (cx, cy + 104)], fill=ink, width=max(1, lw - 1))


def B_event(d, cx, cy, ink, lw):
    # 路径弧
    d.line(arc_pts(cx, cy - 18, 96, 70, 172, 8), fill=ink, width=lw, joint="curve")
    # 下方时间轴（虚线）+ 刻度
    ty = cy + 84
    x = cx - 96
    while x < cx + 96:
        d.line([(x, ty), (x + 7, ty)], fill=ink, width=max(1, lw - 1))
        x += 13
    for i in range(5):
        xx = cx - 96 + i * 48
        d.line([(xx, ty - 6), (xx, ty + 6)], fill=ink, width=max(1, lw - 1))
    # 指向弧最低点
    d.line([(cx, cy + 54), (cx, cy + 74)], fill=ink, width=max(1, lw - 1))
    d.ellipse([cx - 4, cy + 50, cx + 4, cy + 58], fill=ink)


# ------------------------------------------------------------------ C · GLYPH SYSTEM
# 最极简：粗笔画、接近字形、靠形态记忆识别。像一套自制象形字。

def C_item(d, cx, cy, ink, lw):
    w = max(4, lw + 3)
    d.line([(cx - 42, cy - 62), (cx - 42, cy + 52), (cx + 42, cy + 52), (cx + 42, cy - 62)],
           fill=ink, width=w, joint="curve")
    d.line([(cx - 62, cy - 74), (cx + 62, cy - 74)], fill=ink, width=w)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=ink)


def C_equipment(d, cx, cy, ink, lw):
    w = max(4, lw + 3)
    # 梯形甲片 + 中央竖线（去掉了尖顶，避免读成"房子"）
    d.line([(cx - 58, cy + 58), (cx - 40, cy - 76), (cx + 40, cy - 76), (cx + 58, cy + 58)],
           fill=ink, width=w, joint="curve")
    d.line([(cx, cy - 30), (cx, cy + 58)], fill=ink, width=w)


def C_event(d, cx, cy, ink, lw):
    w = max(4, lw + 3)
    d.line([(cx - 66, cy - 56), (cx + 66, cy - 56), (cx - 66, cy + 56), (cx + 66, cy + 56)],
           fill=ink, width=w, joint="curve")
    d.ellipse([cx - 76, cy - 66, cx - 60, cy - 50], fill=ink)
    d.ellipse([cx + 60, cy + 50, cx + 76, cy + 66], fill=ink)


# ------------------------------------------------------------------ D · GENERATIVE ORBIT
# 极坐标、同心弧、螺旋、断点。数学生成感。

def D_item(d, cx, cy, ink, lw):
    for r, a0, a1 in ((34, -40, 260), (56, 40, 330), (78, 120, 420)):
        d.line(arc_pts(cx, cy, r, r, a0, a1), fill=ink, width=lw, joint="curve")
    d.line([(cx, cy), (cx + 78 * math.cos(math.radians(380)),
                       cy + 78 * math.sin(math.radians(380)))], fill=ink, width=lw)
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=ink)


def D_equipment(d, cx, cy, ink, lw):
    for r in (46, 68, 90):
        d.line(arc_pts(cx, cy + 30, r, r, 200, 340), fill=ink, width=lw, joint="curve")
    d.line([(cx, cy - 90), (cx, cy + 30)], fill=ink, width=max(1, lw - 1))
    for r in (46, 68, 90):
        d.ellipse([cx - 4, cy + 30 - r - 4, cx + 4, cy + 30 - r + 4], fill=ink)


def D_event(d, cx, cy, ink, lw):
    # 螺旋
    pts = []
    for i in range(0, 481, 4):
        r = 12 + i * 0.17
        pts.append((cx + r * math.cos(math.radians(i)), cy + r * math.sin(math.radians(i))))
    # 在 300° 附近断开
    cut = [p for p, i in zip(pts, range(0, 481, 4)) if not (295 <= i <= 320)]
    d.line(cut, fill=ink, width=lw, joint="curve")
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=ink)


DIRS = {
    "A": dict(name="SWISS GRID", cn="瑞士网格", fns=(A_item, A_equipment, A_event),
              note="直角 / 等宽细线 / 负空间切割"),
    "B": dict(name="ARCHIVE SPECIMEN", cn="档案标本", fns=(B_item, B_equipment, B_event),
              note="测量线 / 引线 / 层号 / 比例尺"),
    "C": dict(name="GLYPH SYSTEM", cn="字符系统", fns=(C_item, C_equipment, C_event),
              note="粗笔画 / 象形记忆 / 最少元素"),
    "D": dict(name="GENERATIVE ORBIT", cn="生成轨道", fns=(D_item, D_equipment, D_event),
              note="同心弧 / 螺旋 / 断点 / 极坐标"),
}

LANES = (200, 600, 1000)
LANE_LABELS = ("ITEM", "EQUIPMENT", "EVENT")


def build(key):
    spec = DIRS[key]
    layer = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = SD(ImageDraw.Draw(layer), SS)
    lw = max(2, round(1.6 * SS))
    for fn, cx in zip(spec["fns"], LANES):
        fn(d, cx, 244, INK + (255,), lw)
    layer = layer.resize((W, H), Image.LANCZOS)

    out = Image.new("RGB", (W, H), PAPER)
    out = Image.alpha_composite(out.convert("RGBA"), layer).convert("RGB")
    d2 = ImageDraw.Draw(out)

    # 顶部方向索引
    f_big = ImageFont.truetype(F_MONO_B, 30)
    f_mid = ImageFont.truetype(F_MONO, 13)
    f_small = ImageFont.truetype(F_MONO, 10)

    d2.text((56, 42), key, font=f_big, fill=INK)
    spaced(d2, (96, 56), spec["name"], f_mid, (52, 52, 48), spacing=3.4)
    d2.text((96, 78), spec["cn"], font=cn_font(12), fill=GREY)
    d2.text((W - 56, 60), spec["note"], font=cn_font(11), fill=GREY, anchor="ra")

    # 基线
    d2.line([(56, 112), (W - 56, 112)], fill=(196, 189, 175), width=1)

    # 每道下方标签
    for cx, lab in zip(LANES, LANE_LABELS):
        spaced(d2, (cx, 424), lab, ImageFont.truetype(F_MONO, 9), GREY, spacing=2.4, align="center")
        d2.line([(cx - 14, 410), (cx + 14, 410)], fill=(196, 189, 175), width=1)

    # 底部刻度：网格暗示
    for i in range(24):
        x = 56 + i * (W - 112) / 23
        d2.line([(x, 506), (x, 512 if i % 4 == 0 else 509)], fill=(205, 198, 184), width=1)

    return out


def main():
    here = os.path.dirname(__file__)
    out_dir = os.path.join(here, "out")
    os.makedirs(out_dir, exist_ok=True)
    for k in DIRS:
        p = os.path.join(out_dir, f"dir-{k}.png")
        build(k).save(p, "PNG", optimize=True)
        print("wrote", p)


if __name__ == "__main__":
    main()
