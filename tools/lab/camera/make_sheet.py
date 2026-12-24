#!/usr/bin/env python3
"""contact sheet for the camera / lighting comparisons: rows of stills with a label and a caption line per row.
  python3 -I tools/lab/camera/make_sheet.py sheet.json out.jpg
  sheet.json = {"title": "...", "cols": ["start", "pass", "shot"], "safe": [l, r, t, b] | null,
                "rows": [{"label": "...", "caption": "...", "images": ["a.jpg", ...], "captions": [optional per image]}]}"""
import json, sys
from PIL import Image, ImageDraw, ImageFont

def font(sz, bold=False):
    for p in (['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if bold else []) + ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        try:
            return ImageFont.truetype(p, sz)
        except OSError:
            pass
    return ImageFont.load_default()

def main(spec_path, out):
    S = json.load(open(spec_path))
    tw = S.get('thumb_w', 360)
    ims = [[Image.open(p).convert('RGB') for p in r['images']] for r in S['rows']]
    th = int(ims[0][0].height * tw / ims[0][0].width)
    head, lab = 70, 64
    W = 20 + len(S['cols']) * (tw + 12)
    H = head + 30 + len(S['rows']) * (th + lab + 16)
    sheet = Image.new('RGB', (W, H), (11, 28, 61))
    d = ImageDraw.Draw(sheet)
    d.text((20, 18), S['title'], fill=(201, 162, 77), font=font(26, True))
    for c, name in enumerate(S['cols']):
        d.text((20 + c * (tw + 12), head), name, fill=(255, 255, 255), font=font(18, True))
    y = head + 30
    for r, row in enumerate(S['rows']):
        d.text((20, y), row['label'], fill=(201, 162, 77), font=font(18, True))
        d.text((20, y + 24), row.get('caption', ''), fill=(230, 230, 230), font=font(14))
        y += lab - 14
        for c, im in enumerate(ims[r]):
            t = im.resize((tw, th), Image.LANCZOS)
            x0 = 20 + c * (tw + 12)
            sheet.paste(t, (x0, y))
            if row.get('captions'):
                d.text((x0, y + th + 4), row['captions'][c], fill=(255, 255, 255), font=font(13))
            if S.get('safe'):
                l, rr, tp, b = S['safe']
                d.rectangle([x0 + l * tw, y + tp * th, x0 + tw - rr * tw, y + th - b * th], outline=(255, 210, 0), width=1)
        y += th + 30
    sheet.save(out, quality=88)
    print(out, sheet.size)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
