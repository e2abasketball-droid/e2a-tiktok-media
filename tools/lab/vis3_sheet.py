#!/usr/bin/env python3
"""E2A Innovation Lab S2 - TEAM B vis3: A/B/C comparison sheets + phone-size (360x640) legibility metric.

    python3 tools/lab/vis3_sheet.py OUT_DIR(png stills) SHEET_DIR
For each concept: one sheet (rows = overhead / player-height camera, columns = baseline + A + B + C) at full size and the
same sheet downscaled to 360x640 per cell (what a phone feed shows). Metrics per treatment, measured at 360x640 against the
baseline still of the same frame and camera (no layer):
  signal  = mean |treatment - baseline| over the pixels the layer changed (how strongly the layer reads), 0..255
  cover   = % of the frame the layer changed by > 12 levels (how much of the picture it takes: clutter proxy)
  players = mean change on the athletes' screen area is NOT measured (no mask) - judged by eye in the verdict.
Writes SHEET_DIR/<concept>_sheet.jpg, <concept>_phone.jpg and metrics.json.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

CONCEPTS = ['space', 'spot', 'sup', 'cones']
NAMES = {
    'space': {'A': 'floor glow', 'B': 'contour lines', 'C': 'dot field', 'D': 'R2 gold edge + faint fill'},
    'spot': {'A': 'floor dim', 'B': 'screen vignette', 'C': 'dim + ring + shaft', 'D': 'R2 dim + ring'},
    'sup': {'A': 'soft bubble', 'B': 'links + rings', 'C': 'rings + numeral'},
    'cones': {'A': 'filled sector', 'B': 'outline arc', 'C': 'gradient fan'},
}


def font(sz):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def phone(img):
    return img.convert('RGB').resize((360, 640), Image.LANCZOS)


def metric(base, img):
    a = np.asarray(phone(base), dtype=np.float32)
    b = np.asarray(phone(img), dtype=np.float32)
    d = np.abs(a - b).max(axis=2)
    m = d > 12
    return {'signal': round(float(d[m].mean()) if m.any() else 0.0, 1), 'cover': round(float(m.mean() * 100), 1)}


def main(src, out):
    os.makedirs(out, exist_ok=True)
    allm = {}
    for c in CONCEPTS:
        cols = ['0', 'A', 'B', 'C', 'D']
        rows = ['top', 'low', 'low2']
        ims = {}
        for r in rows:
            for v in cols:
                p = os.path.join(src, f'C_{c}_{v}_{r}.png')
                if os.path.exists(p):
                    ims[(r, v)] = Image.open(p).convert('RGB')
        if not ims:
            continue
        rows = [r for r in rows if any((r, v) in ims for v in cols)]
        cols = [v for v in cols if any((r, v) in ims for r in rows)]
        for r in rows:
            for v in 'ABCD':
                if (r, '0') in ims and (r, v) in ims:
                    allm[f'{c}_{v}_{r}'] = metric(ims[(r, '0')], ims[(r, v)])
        for mode, cw, ch in (('sheet', 540, 960), ('phone', 360, 640)):
            head = 70 if mode == 'sheet' else 50
            sheet = Image.new('RGB', (cw * len(cols), (ch + head) * len(rows)), (11, 28, 61))
            dr = ImageDraw.Draw(sheet)
            f = font(26 if mode == 'sheet' else 17)
            for ri, r in enumerate(rows):
                for ci, v in enumerate(cols):
                    im = ims.get((r, v))
                    y0 = ri * (ch + head)
                    label = ('baseline' if v == '0' else f'{v} · {NAMES[c][v]}') + f'  [{ {"top": "overhead", "low": "player height", "low2": "player height re-framed"}[r] }]'
                    k = f'{c}_{v}_{r}'
                    if k in allm:
                        label += f'\nsignal {allm[k]["signal"]} · cover {allm[k]["cover"]}%'
                    dr.multiline_text((ci * cw + 10, y0 + 6), label, fill=(201, 162, 77), font=f, spacing=2)
                    if im:
                        sheet.paste(im.resize((cw, ch), Image.LANCZOS), (ci * cw, y0 + head))
            sheet.save(os.path.join(out, f'{c}_{mode}.jpg'), quality=86)
    with open(os.path.join(out, 'metrics.json'), 'w') as fh:
        json.dump(allm, fh, indent=1)
    print(json.dumps(allm, indent=1))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
