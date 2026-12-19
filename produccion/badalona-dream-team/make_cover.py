# E2A Badalona Dream Team cover (1080x1920) from a clean stairs frame
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BG, LOGO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
F = '/tmp/bdl/fonts'
im = Image.open(BG).convert('RGB'); W, H = im.size
a = np.asarray(im).astype(np.float32) / 255
y = np.linspace(0, 1, H)[:, None, None]
dark = np.clip((y - 0.55) / 0.35, 0, 1) ** 1.4 * 0.78 + np.clip((0.16 - y) / 0.16, 0, 1) * 0.45
a = a * (1 - dark) + np.array([11, 28, 61]) / 255 * dark * 0.6
im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
t1 = ImageFont.truetype(f'{F}/BarlowCondensed-800.ttf', 190)
t2 = ImageFont.truetype(f'{F}/BarlowSemiCondensed-700.ttf', 64)
def ctext(yy, s, f, fill, track=0):
    w = sum(d.textlength(c, font=f) for c in s) + track * (len(s) - 1); x = (W - w) / 2
    for c in s:
        d.text((x, yy), c, font=f, fill=fill); x += d.textlength(c, font=f) + track
ctext(1330, 'THE DREAM', t1, (255, 255, 255, 255))
ctext(1500, 'TEAM', t1, (255, 255, 255, 255))
d.rectangle([W/2 - 70, 1712, W/2 + 70, 1718], fill=(201, 162, 77, 255))
ctext(1740, 'BADALONA 1992', t2, (201, 162, 77, 255), track=10)
sh = ov.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.55))
im = im.convert('RGBA'); im.paste((0, 0, 0, 255), (0, 0), sh); im = Image.alpha_composite(im, ov)
logo = Image.open(LOGO).convert('RGBA'); lw = 140; logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
im.paste(logo, ((W - lw) // 2, 90), logo if logo.mode == 'RGBA' else None)
im.convert('RGB').save(OUT, quality=93)
