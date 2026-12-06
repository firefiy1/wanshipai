# 六张卡牌主视觉 · 提示词定稿

**统一规格**：出图 1024×1536 → 居中裁为 1024×1434（严格 5:7，与 `.card-face` 一致）→ 底部叠加 410px 信息区（编号 / 三维标签 / 系统刻度）。

**统一约束**（每条 prompt 末尾都要带）：`full bleed illustration, no text, no letters, no logo, no border, no frame`

---

## 01 · PIXEL / WASTELAND / SURVIVAL
标签：`PIXEL` `WASTELAND` `SURVIVAL`　seed 101

```
pixel art wasteland desert at dusk, chunky 32x32 pixel blocks, no anti-aliasing,
layered rust orange and dusty tan sky bands, low sun disk, black silhouette of a
collapsed highway overpass and a half-buried bus on the horizon, cracked earth in
the foreground, one tiny lone figure with a backpack seen from behind, burnt orange
sand deep brown near-black palette, retro 8-bit game scene, flat colors, visible
pixel grid, full bleed illustration, no text, no letters, no logo, no border, no frame
```

---

## 02 · HALFTONE / MODERN / CHALLENGE
标签：`HALFTONE` `MODERN` `CHALLENGE`　seed 202

```
high contrast black and white halftone photograph, 1960s newspaper print texture,
modern city skyline of glass towers shot from street level looking up, dramatic
side light, coarse visible halftone dot screen, slight ink misregistration, paper
fiber grain, cool grey blue tone, editorial photojournalism, full bleed illustration,
no text, no letters, no logo, no border, no frame
```

---

## 03 · MINIMAL / ANCIENT / PUZZLE
标签：`MINIMAL` `ANCIENT` `PUZZLE`　seed 303

```
minimal ink wash painting on warm rice paper, a single distant mountain range drawn
with one thin confident brush line, a large pale red sun disc low on the horizon,
enormous empty space above, vast negative space, muted ink black and vermilion on
off white, traditional east asian landscape reduced to its fewest strokes, subtle
paper texture, full bleed illustration, no text, no letters, no logo, no border, no frame
```

---

## 04 · ANIME / OTHERWORLD / NURTURE
标签：`ANIME` `OTHERWORLD` `NURTURE`　seed 404

```
anime key visual, soft pastel twilight over a floating island world, low clouds,
distant floating rock islands with tiny glowing trees, a huge pale moon, pink and
lavender gradient sky, delicate volumetric god rays, gentle bloom, clean cel shading
mixed with soft painting, cinematic wide composition, high detail, full bleed
illustration, no text, no letters, no logo, no border, no frame
```

---

## 05 · SCI-FI / FUTURE / EXPLORE
标签：`SCI-FI` `FUTURE` `EXPLORE`　seed 505

```
hard science fiction concept art, a colossal ringed planet rising over a black
basalt plain, thin cyan atmospheric haze along the horizon, a small survey rover
with headlights in the middle distance, deep navy and teal palette with a single
amber accent light, crisp volumetric dust, ultra wide angle, realistic scale and
light behaviour, full bleed illustration, no text, no letters, no logo, no border, no frame
```

---

## 06 · INK / MODERN / STORY
标签：`INK` `MODERN` `STORY`　seed 606

```
black ink brush linework over warm off white paper, a rainy contemporary street at
night reduced to expressive strokes, one lone figure under an umbrella seen from
behind, wet asphalt reflections suggested with a few washes, heavy negative space,
sumi-e meets graphic novel, limited palette of ink black warm grey and one pale
ochre, visible brush texture, full bleed illustration, no text, no letters, no logo,
no border, no frame
```

---

## 生成命令（通道可用后）

```bash
cd D:/my_game/exec/web/cardback
python gen_visual.py out/cards/01-pixel.png 1024 1536 101 "<01 的 prompt>"
# ……其余五张同理，seed 依次 202 / 303 / 404 / 505 / 606
```

生成后由 `compose_cards.py` 统一裁切 5:7、叠信息区、加编号与三维标签。
