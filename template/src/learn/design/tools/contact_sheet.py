#!/usr/bin/env python3
"""E2A Learn DESIGN LAB contact sheet: one row per proposal, before | after (| after 2), labelled.
usage: contact_sheet.py spec.json out.jpg   spec = [{"label": "P01 ...", "verdict": "RECOMMENDED", "images": ["a.jpg", ...]}]
Also: --phone W  writes each row's images downscaled to W px wide (phone simulation) instead of 640."""
import json, sys
from PIL import Image, ImageDraw, ImageFont

def font(size, bold=True):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()

def main():
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    cw = int(sys.argv[sys.argv.index('--phone') + 1]) if '--phone' in sys.argv else 640
    cols = max(len(r['images']) for r in spec)
    rows = []
    for r in spec:
        ims = [Image.open(p).convert('RGB') for p in r['images']]
        ims = [im.resize((cw, round(im.height * cw / im.width)), Image.LANCZOS) if im.width >= im.height else im.resize((round(im.width * (cw * 9 / 16) / im.height), round(cw * 9 / 16)), Image.LANCZOS) for im in ims]
        h = max(im.height for im in ims)
        row = Image.new('RGB', (cols * (cw + 8) + 8, h + 46), (11, 28, 61))
        d = ImageDraw.Draw(row)
        col = {'RECOMMENDED': (201, 162, 77), 'PROMISING': (255, 255, 255), 'DISCARDED': (229, 72, 58)}.get(r.get('verdict', ''), (255, 255, 255))
        d.text((10, 10), r['label'], font=font(20), fill=(255, 255, 255))
        if r.get('verdict'):
            d.text((cols * (cw + 8) - 200, 10), r['verdict'], font=font(20), fill=col)
        x = 8
        for k, im in enumerate(ims):
            row.paste(im, (x, 40))
            tag = (r.get('tags') or ['BEFORE', 'AFTER', 'AFTER 2', 'AFTER 3'])[k]
            d.rectangle((x, 40, x + 12 + 9 * len(tag), 62), fill=(11, 28, 61))
            d.text((x + 6, 42), tag, font=font(14), fill=col if k else (200, 200, 200))
            x += cw + 8
        rows.append(row)
    W = max(r.width for r in rows)
    sheet = Image.new('RGB', (W, sum(r.height for r in rows) + 60), (6, 15, 34))
    ImageDraw.Draw(sheet).text((10, 16), 'E2A LEARN V004 - DESIGN LAB - before / after (opt-in proposals, nothing is a default)', font=font(24), fill=(201, 162, 77))
    y = 60
    for r in rows:
        sheet.paste(r, (0, y)); y += r.height
    sheet.save(out, quality=88)
    print(out, sheet.size)

if __name__ == '__main__':
    main()
