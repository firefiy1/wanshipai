#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""用免密公开接口拉取卡面主视觉（不依赖任何 API key）。

用法：python gen_visual.py <输出路径> <宽> <高> <seed> <prompt>
"""
import sys
import urllib.parse
import urllib.request

out, w, h, seed, prompt = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]

url = (
    "https://image.pollinations.ai/prompt/"
    + urllib.parse.quote(prompt, safe="")
    + f"?width={w}&height={h}&model=flux&nologo=true&enhance=false&seed={seed}"
)

req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=240) as r:
    data = r.read()
    ctype = r.headers.get("Content-Type", "")

with open(out, "wb") as f:
    f.write(data)
print(f"ok bytes={len(data)} type={ctype} -> {out}")
