#!/usr/bin/env python3
"""E2A Lab D02: generated crest for a brand config WITHOUT an authorised logo (demo identities, or a client before its
logo arrives). Circle in the identity colour, accent ring, monogram in Anton. Never redraws a third-party logo.
  python3 -I tools/lab/make_brand_crest.py <brand.json> <out.png>
brand.json = BrandConfig fields (client_id, short, primary, secondary, ink)."""
import json, sys
from PIL import Image, ImageDraw, ImageFont

def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def main():
    b = json.load(open(sys.argv[1])); out = sys.argv[2]
    light = (lum(b['primary']) + 0.05) / 0.05 > 9
    fill, ring = (b['secondary'], b['primary']) if light else (b['primary'], b['secondary'])
    ink = '#FFFFFF' if lum(fill) < 0.3 else '#15171A'
    S = 1024; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([8, 8, S - 8, S - 8], fill=ring)
    d.ellipse([64, 64, S - 64, S - 64], fill=fill)
    d.ellipse([104, 104, S - 104, S - 104], outline=ring, width=10)
    font = ImageFont.truetype(sys.argv[3] if len(sys.argv) > 3 else 'template/public/anton.woff2', 420 if len(b['short']) <= 2 else 300)
    bb = d.textbbox((0, 0), b['short'], font=font)
    d.text(((S - (bb[2] - bb[0])) / 2 - bb[0], (S - (bb[3] - bb[1])) / 2 - bb[1]), b['short'], font=font, fill=ink)
    im.resize((512, 512), Image.LANCZOS).save(out)
    print(out, 'fill', fill, 'ring', ring, 'ink', ink)

if __name__ == '__main__':
    main()
