#!/usr/bin/env python3
"""E2A Lab D02: generated crest for a brand config WITHOUT an authorised logo (demo identities, or a client before its
logo arrives). Circle in the identity colour, accent ring, monogram in Anton. Never redraws a third-party logo.
  python3 -I tools/lab/make_brand_crest.py <brand.json> <out.png> [font]
brand.json = BrandConfig fields (client_id, short, primary, secondary, ink).
2026-12-20 Lab P10 (Brand Engine v2, opt-in): brand.v2.crest_shape = circle | shield | roundsquare | hexagon and
brand.v2.display_font pick the shape and the monogram font (bundled files only). Without `v2` the output is the v1 crest."""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

PUB = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'template', 'public')
FONT_FILE = {'Anton': ('anton.woff2', None), 'Inter': ('inter.woff2', 'Black'),
             'Barlow Condensed': ('fonts/e2a/BarlowCondensed-800.woff2', None), 'Barlow Semi Condensed': ('fonts/e2a/BarlowSemiCondensed-700.woff2', None),
             'Archivo': ('fonts/e2a/Archivo-var.woff2', 'ExtraBold'), 'Archivo Black': ('fonts/e2a/ArchivoBlack-400.woff2', None),
             'Inter Tight': ('fonts/e2a/InterTight-var.woff2', 'ExtraBold')}

def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def shape_pts(shape, S, inset):
    """polygon for the v2 shapes, inset px from the 0..S box"""
    a, b = inset, S - inset
    if shape == 'hexagon':
        cx = cy = S / 2; r = S / 2 - inset
        return [(cx + r * math.cos(math.radians(90 + 60 * k)), cy + r * math.sin(math.radians(90 + 60 * k))) for k in range(6)]
    if shape == 'shield':
        w = b - a; pts = [(a, a + w * 0.04), (S / 2, a), (b, a + w * 0.04), (b, a + w * 0.52)]
        for k in range(1, 20):  # curved lower flanks to the point
            u = k / 20
            pts.append((b - (w / 2) * u ** 1.15, a + w * 0.52 + (w * 0.46) * math.sin(u * math.pi / 2)))
        pts.append((S / 2, b))
        for k in range(19, 0, -1):
            u = k / 20
            pts.append((a + (w / 2) * u ** 1.15, a + w * 0.52 + (w * 0.46) * math.sin(u * math.pi / 2)))
        pts.append((a, a + w * 0.52))
        return pts
    return None

def main():
    b = json.load(open(sys.argv[1])); out = sys.argv[2]
    v2 = b.get('v2') or {}
    light = (lum(b['primary']) + 0.05) / 0.05 > 9
    fill, ring = (b['secondary'], b['primary']) if light else (b['primary'], b['secondary'])
    ink = '#FFFFFF' if lum(fill) < 0.3 else '#15171A'
    S = 1024; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    shape = v2.get('crest_shape', 'circle')
    if shape == 'roundsquare':
        d.rounded_rectangle([8, 8, S - 8, S - 8], radius=210, fill=ring)
        d.rounded_rectangle([64, 64, S - 64, S - 64], radius=170, fill=fill)
        d.rounded_rectangle([104, 104, S - 104, S - 104], radius=135, outline=ring, width=10)
    elif shape in ('hexagon', 'shield'):
        d.polygon(shape_pts(shape, S, 8), fill=ring)
        d.polygon(shape_pts(shape, S, 60), fill=fill)
        d.line(shape_pts(shape, S, 100) + [shape_pts(shape, S, 100)[0]], fill=ring, width=10, joint='curve')
    else:
        d.ellipse([8, 8, S - 8, S - 8], fill=ring)
        d.ellipse([64, 64, S - 64, S - 64], fill=fill)
        d.ellipse([104, 104, S - 104, S - 104], outline=ring, width=10)
    if 'display_font' in v2:
        fpath, var = FONT_FILE[v2['display_font']]; fpath = os.path.join(PUB, fpath)
    else:
        fpath, var = (sys.argv[3] if len(sys.argv) > 3 else 'template/public/anton.woff2'), None
    size = 420 if len(b['short']) <= 2 else 300
    if shape == 'shield': size = int(size * 0.9)
    font = ImageFont.truetype(fpath, size)
    if var:
        try: font.set_variation_by_name(var)
        except Exception as e: print('variation not applied:', e)
    bb = d.textbbox((0, 0), b['short'], font=font)
    dy = -40 if shape == 'shield' else 0
    d.text(((S - (bb[2] - bb[0])) / 2 - bb[0], (S - (bb[3] - bb[1])) / 2 - bb[1] + dy), b['short'], font=font, fill=ink)
    im.resize((512, 512), Image.LANCZOS).save(out)
    print(out, 'shape', shape, 'fill', fill, 'ring', ring, 'ink', ink)

if __name__ == '__main__':
    main()
