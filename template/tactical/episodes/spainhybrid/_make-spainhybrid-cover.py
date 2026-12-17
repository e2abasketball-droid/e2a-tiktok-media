#!/usr/bin/env python3
"""Cover (IG) / thumbnail (YT Shorts) 1080x1920 from an own 3D frame (never from the NBA clip).
  python3 _make-spainhybrid-cover.py FRAME.png OUT.png --kind ig|yt [--anton /tmp/sp/fonts/Anton.ttf]"""
import argparse, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(H, '..', '..', '..', 'public', 'brand', 'e2a-logo-2026.png')
NAVY, GOLD, WHITE = (11, 28, 61), (201, 162, 77), (255, 255, 255)
INTER = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
ap = argparse.ArgumentParser(); ap.add_argument('frame'); ap.add_argument('out'); ap.add_argument('--kind', default='ig')
ap.add_argument('--shift', type=int, default=430); ap.add_argument('--anton', default='/tmp/sp/fonts/Anton.ttf'); a = ap.parse_args()
src = Image.open(a.frame).convert('RGB').resize((1080, 1920))
im = Image.new('RGB', (1080, 1920), NAVY); im.paste(src, (0, a.shift))   # push the action below the title
# navy gradient over the top 45 % for the title, light one at the bottom for the logo
g = Image.new('L', (1, 1920))
for y in range(1920):
    t = 1 - (y - 300) / 640 if y < 940 else max(0, (y - 1560) / 360) * 0.75
    g.putpixel((0, y), int(255 * min(1, max(0, t)) * 0.92))
im = Image.composite(Image.new('RGB', im.size, NAVY), im, g.resize(im.size))
d = ImageDraw.Draw(im)
A = lambda s: ImageFont.truetype(a.anton, s)
I = lambda s: ImageFont.truetype(INTER, s)
def txt(x, y, s, f, c, sh=6):
    d.text((x + sh, y + sh), s, font=f, fill=(0, 0, 0)); d.text((x, y), s, font=f, fill=c)
if a.kind == 'ig':
    txt(80, 150, 'E2A FILM BREAKDOWN', I(44), GOLD, 3)
    txt(80, 220, 'SPAIN', A(250), GOLD)
    txt(80, 470, 'PICK & ROLL', A(170), WHITE)
    d.rectangle([80, 690, 330, 700], fill=GOLD)
    txt(80, 725, 'TWO SCREENS. ONE DILEMMA.', I(52), WHITE, 3)
else:
    txt(80, 160, 'WATCH THE', A(150), WHITE)
    txt(80, 330, 'THIRD', A(270), GOLD)
    txt(80, 600, 'PLAYER', A(200), WHITE)
    d.rectangle([80, 835, 330, 845], fill=GOLD)
    txt(80, 865, 'SPAIN PICK & ROLL', I(56), WHITE, 3)
lg = Image.open(LOGO).convert('RGBA'); w = 300; lg = lg.resize((w, int(lg.height * w / lg.width)))
im.paste(lg, ((1080 - w) // 2, 1880 - lg.height), lg)
im.save(a.out); print(a.out)
