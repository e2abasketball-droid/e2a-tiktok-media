#!/usr/bin/env python3
"""Text overlays (transparent 1080x1920 PNGs) for the REAL-footage window of the BHBS reel. Owner 12 Dec 14:00Z:
La Laguna Tenerife (yellow, offence) ran the play against Galatasaray. Captions follow the E2A Minimal White Subtitle Standard
(white, soft shadow, no box). The real clip itself is NEVER committed (public repo): it is read from a private path.
  python3 tactical/episodes/bhbs/_real-bhbs-overlays.py OUTDIR ANTON_TTF"""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT, ANTON = sys.argv[1], sys.argv[2]
INTER_B = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
INTER_SB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
GOLD, WHITE = (201, 162, 77, 255), (255, 255, 255, 255)
W, H = 1080, 1920


def shadowed(draw_fn):
    sh = Image.new('RGBA', (W, H)); draw_fn(ImageDraw.Draw(sh), (0, 0, 0, 150)); sh = sh.filter(ImageFilter.GaussianBlur(6))
    fg = Image.new('RGBA', (W, H)); draw_fn(ImageDraw.Draw(fg), None)
    return Image.alpha_composite(sh, fg)


def centered(d, y, text, font, fill, track=0):
    if track:
        widths = [d.textlength(c, font=font) for c in text]
        x = (W - (sum(widths) + track * (len(text) - 1))) / 2
        for c, w in zip(text, widths):
            d.text((x, y), c, font=font, fill=fill); x += w + track
    else:
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)


def header():
    fa, fb, fs = ImageFont.truetype(ANTON, 96), ImageFont.truetype(ANTON, 76), ImageFont.truetype(INTER_B, 34)
    def fn(d, sc):
        centered(d, 250, 'THE REAL PLAY', fs, sc or GOLD, 8)
        centered(d, 310, 'LA LAGUNA TENERIFE', fa, sc or WHITE)
        vs, rest = 'vs ', 'GALATASARAY'
        w = d.textlength(vs + rest, font=fb); x = (W - w) / 2
        d.text((x, 432), vs, font=fb, fill=sc or GOLD); d.text((x + d.textlength(vs, font=fb), 432), rest, font=fb, fill=sc or WHITE)
    return fn


def caption(lines):
    f = ImageFont.truetype(INTER_SB, 46)
    def fn(d, sc):
        for i, l in enumerate(lines):
            centered(d, 1470 + i * 60, l, f, sc or (250, 250, 250, 255))
    return fn


import os
CAP = ({'real-a': ['La Laguna Tenerife ran this exact play', 'against Galatasaray.'],            # narrated version: = the spoken words
        'real-b': ['Same handoff, same back screen,', 'same dunk.']} if os.environ.get('BHBS_VOICE', '1') != '0' else
       {'real-a': ['Tenerife, in yellow,', 'runs this exact set.'], 'real-b': ['Same handoff. Same back screen.', 'Same dunk.']})
for name, fns in {k: [header(), caption(v)] for k, v in CAP.items()}.items():
    im = Image.new('RGBA', (W, H))
    for fn in fns:
        im = Image.alpha_composite(im, shadowed(fn))
    im.save(f'{OUT}/{name}.png')
print('ok')
