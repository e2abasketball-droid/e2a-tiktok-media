#!/usr/bin/env python3
"""MASTER YOUR POSITION cover kit (text inside the 4:5 IG grid crop, y 285-1635) (reusable per episode): 3 IG cover options 1080x1920 from plate frames.
A = 1 from behind at player height + 'THE POINT GUARD'; B = overhead + 'THINK TWO MOVES AHEAD'; C = facing the defense +
'MASTER THE POINT GUARD POSITION'. Navy gradient, Anton, gold accent line, 2026 logo, series badge text.
  python3 tactical/episodes/pointguard/_make-pg-covers.py PLATES.mp4 OUTDIR --anton anton.ttf --a 1.0 --b 3.2 --c 35.6"""
import argparse, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

NAVY, GOLD, WHITE = (11, 28, 61), (201, 162, 77), (255, 255, 255)
HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(HERE, '..', '..', '..', 'public', 'brand', 'e2a-logo-2026.png')
INTER = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'


def frame(src, t, out):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', src, '-frames:v', '1', out], check=True)
    return Image.open(out).convert('RGB').resize((1080, 1920))


def grad(im, top, bot):
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(1920):
        a = 0
        if y < top[0]: a = int(top[1] * (1 - y / top[0]))
        if y > bot[0]: a = max(a, int(bot[1] * (y - bot[0]) / (1920 - bot[0])))
        d.line([(0, y), (1080, y)], fill=NAVY + (a,))
    return Image.alpha_composite(im.convert('RGBA'), ov)


def text_block(im, lines, y, size, anton, accent, kicker=None):
    d = ImageDraw.Draw(im)
    if kicker:
        fk = ImageFont.truetype(INTER, 34)
        w = d.textlength(kicker, font=fk); d.text(((1080 - w) / 2, y), kicker, font=fk, fill=GOLD); y += 62
    for i, ln in enumerate(lines):
        f = ImageFont.truetype(anton, size)
        while d.textlength(ln, font=f) > 960:
            size -= 4; f = ImageFont.truetype(anton, size)
        w = d.textlength(ln, font=f)
        d.text(((1080 - w) / 2, y), ln, font=f, fill=GOLD if i in accent else WHITE, stroke_width=2, stroke_fill=NAVY)
        y += int(size * 1.08)
    d.rectangle([440, y + 34, 640, y + 40], fill=GOLD)
    return y + 40


def logo(im, y=1700, w=170):
    L = Image.open(LOGO).convert('RGBA'); L = L.resize((w, int(L.height * w / L.width)))
    im.alpha_composite(L, ((1080 - w) // 2, y))


def make(src, t, out, lines, accent, kicker, anton, ytext, bright=1.0):
    im = ImageEnhance.Brightness(frame(src, t, out + '.raw.png')).enhance(bright)
    im = grad(im, (1000, 235), (1450, 250))
    text_block(im, lines, ytext, 150, anton, accent, kicker)
    logo(im)
    im.convert('RGB').save(out, quality=95); os.remove(out + '.raw.png')
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('plates'); ap.add_argument('outdir'); ap.add_argument('--anton', required=True)
    ap.add_argument('--a', type=float, default=1.0); ap.add_argument('--b', type=float, default=3.2); ap.add_argument('--c', type=float, default=35.6)
    a = ap.parse_args(); os.makedirs(a.outdir, exist_ok=True)
    K = 'MASTER YOUR POSITION · EP01'
    print(make(a.plates, a.a, f'{a.outdir}/cover_A_the_point_guard.jpg', ['THE POINT', 'GUARD'], [1], K, a.anton, 330))
    print(make(a.plates, a.b, f'{a.outdir}/cover_B_think_two_moves_ahead.jpg', ['THINK TWO', 'MOVES AHEAD'], [1], K, a.anton, 330))
    print(make(a.plates, a.c, f'{a.outdir}/cover_C_master_the_position.jpg', ['MASTER THE', 'POINT GUARD', 'POSITION'], [1], K, a.anton, 330))
