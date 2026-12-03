#!/usr/bin/env python3
"""FBCV pilot covers (private demo). 9:16 (1080x1920) or 16:9 (1920x1080) PNG from a clean Remotion still.
The official FBCV symbol (public/brand/fbcv/fbcv_symbol_white.png, see scripts/fbcv-brand-assets.sh) is pasted
as is: aspect ratio locked, never upscaled beyond its source size, no recolouring or effects.
  python3 scripts/fbcv-cover.py still.png out.png --format 9x16 --title "SPAIN PICK & ROLL" --sub "DOS BLOQUEOS. MÚLTIPLES AMENAZAS."
  python3 scripts/fbcv-cover.py still.png out.png --format 16x9 ... --tag "TÁCTICA COLECTIVA"
"""
import argparse, os, tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(HERE)
ap = argparse.ArgumentParser()
ap.add_argument("still"); ap.add_argument("out")
ap.add_argument("--format", choices=["9x16", "16x9"], required=True)
ap.add_argument("--title", required=True); ap.add_argument("--sub", default=""); ap.add_argument("--tag", default="")
ap.add_argument("--logo", default=os.path.join(T, "public", "brand", "fbcv", "fbcv_symbol_white.png"))
a = ap.parse_args()
NAVY, NAVY_D, ORANGE, ORANGE_T, WHITE = (0, 56, 130), (0, 24, 58), (242, 79, 0), (255, 106, 26), (255, 255, 255)
W, H = (1080, 1920) if a.format == "9x16" else (1920, 1080)


def anton(size):
    for p in [os.path.join(T, "public", "fonts", "Anton-Regular.ttf"), "/usr/share/fonts/truetype/anton/Anton-Regular.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    from fontTools.ttLib import TTFont
    tt = os.path.join(tempfile.gettempdir(), "anton-cover.ttf")
    if not os.path.exists(tt):
        f = TTFont(os.path.join(T, "public", "anton.woff2")); f.flavor = None; f.save(tt)
    return ImageFont.truetype(tt, size)


def inter(size):
    for p in ["/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def fit(font_fn, text, size, maxw, d):
    while size > 20:
        f = font_fn(size)
        if d.textlength(text, font=f) <= maxw:
            return f
        size -= 4
    return font_fn(size)


im = Image.open(a.still).convert("RGB")
# cover-crop to the target frame (no stretching)
s = max(W / im.width, H / im.height)
im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
l, t = (im.width - W) // 2, (im.height - H) // 2
im = im.crop((l, t, l + W, t + H)).convert("RGBA")

ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(ov)
if a.format == "9x16":
    band = 820
    for y in range(band):
        d.line([(0, y), (W, y)], fill=NAVY_D + (int(240 * (1 - y / band) ** 1.2),))
    for y in range(1480, H):
        d.line([(0, y), (W, y)], fill=NAVY_D + (int(225 * ((y - 1480) / (H - 1480)) ** 1.1),))
else:
    band = 1150
    for x in range(band):
        d.line([(x, 0), (x, H)], fill=NAVY_D + (int(245 * (1 - x / band) ** 1.15),))
im = Image.alpha_composite(im, ov)
d = ImageDraw.Draw(im)

if a.format == "9x16":
    x0, y, maxw = 80, 230, W - 160
else:
    x0, y, maxw = 110, 250, 1000
if a.tag:
    ft = inter(34 if a.format == "16x9" else 36)
    tw = d.textlength(a.tag, font=ft)
    d.rounded_rectangle([x0, y - 92, x0 + tw + 48, y - 30], radius=8, fill=ORANGE)
    d.text((x0 + 24, y - 61), a.tag, font=ft, fill=WHITE, anchor="lm")
words = a.title.split(" ")
# title on up to two lines: "SPAIN" / "PICK & ROLL" style split at the first space for 9:16
lines = [a.title] if a.format == "16x9" else [words[0], " ".join(words[1:])] if len(words) > 1 else [a.title]
for i, ln in enumerate(lines):
    f = fit(anton, ln, 230 if a.format == "9x16" else 170, maxw, d)
    col = WHITE if i == 0 or a.format == "16x9" else ORANGE_T
    d.text((x0 + 5, y + 7), ln, font=f, fill=(0, 0, 0, 150))
    d.text((x0, y), ln, font=f, fill=col)
    y = d.textbbox((x0, y), ln, font=f)[3] + 18
if a.sub:
    y += 10
    d.rectangle([x0, y, x0 + 120, y + 10], fill=ORANGE)
    y += 34
    for part in [p.strip() for p in a.sub.split(".") if p.strip()]:
        fs = fit(anton, part + ".", 96 if a.format == "9x16" else 76, maxw, d)
        d.text((x0 + 3, y + 4), part + ".", font=fs, fill=(0, 0, 0, 140))
        d.text((x0, y), part + ".", font=fs, fill=WHITE)
        y = d.textbbox((x0, y), part + ".", font=fs)[3] + 14

logo = Image.open(a.logo).convert("RGBA")
lh = 210 if a.format == "9x16" else 170
lh = min(lh, logo.height)  # never upscale the official raster
lw = round(logo.width * lh / logo.height)
logo = logo.resize((lw, lh), Image.LANCZOS)
if a.format == "9x16":
    im.alpha_composite(logo, ((W - lw) // 2, H - lh - 150))
else:
    im.alpha_composite(logo, (x0, H - lh - 90))
im.convert("RGB").save(a.out, optimize=True)
print("wrote", a.out, W, H)
