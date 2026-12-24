#!/usr/bin/env python3
"""E2A Lab P10: N-column comparison sheet (rows = intro / 3D play / outro) from stills named <ID>_<row>.png.
  python3 -I tools/lab/brand_compare_sheet.py <stills_dir> <out.png> A_CLUB:Pro club B_ACADEMY:Academy ..."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

def main():
    d, out, cols = sys.argv[1], sys.argv[2], [c.split(':', 1) for c in sys.argv[3:]]
    rows = ['intro', 'play', 'outro']; W, H, pad, head = 432, 768, 24, 90
    font = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'template/public/inter.woff2')
    f1 = ImageFont.truetype(font, 30); f2 = ImageFont.truetype(font, 20)
    sheet = Image.new('RGB', (pad + len(cols) * (W + pad), head + len(rows) * (H + pad) + 50), (20, 21, 24)); g = ImageDraw.Draw(sheet)
    for i, (cid, label) in enumerate(cols):
        x = pad + i * (W + pad)
        g.text((x, 28), label, font=f1, fill=(240, 240, 240))
        for j, r in enumerate(rows):
            p = os.path.join(d, f'{cid}_{r}.png'); y = head + j * (H + pad)
            if os.path.exists(p): sheet.paste(Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS), (x, y))
            else: g.rectangle([x, y, x + W, y + H], outline=(200, 60, 60)); g.text((x + 20, y + 20), 'missing ' + r, font=f2, fill=(200, 60, 60))
    g.text((pad, sheet.height - 40), 'E2A Lab P10 Client Studio - same validated play (horns-rp-a-help), 4 FICTIONAL concept identities. Not real organisations.', font=f2, fill=(170, 170, 170))
    sheet.save(out); print(out, sheet.size)

if __name__ == '__main__':
    main()
