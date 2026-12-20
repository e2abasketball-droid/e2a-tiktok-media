#!/usr/bin/env python3
"""E2A Learn DESIGN LAB: measured luminance contrast on rendered stills (P10 kits, P11 court looks, P02 spotlight).
usage: contrast_stills.py points.json still.jpg [scale=0.5] [--spot PLAYER]
For every visible player: median relative luminance of a torso patch vs the median of its floor probes (points.json from
player_points.mts), WCAG-style ratio (L1+0.05)/(L2+0.05). Prints per-team medians and the attack/defence torso contrast.
--spot X: luminance of a disc around player X vs the frame border band (focus ratio)."""
import json, statistics, sys
import numpy as np
from PIL import Image

def rel_lum(rgb):
    c = rgb / 255.0
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]

def patch(L, x, y, r):
    h, w = L.shape
    x0, x1, y0, y1 = max(0, x - r), min(w, x + r + 1), max(0, y - r), min(h, y + r + 1)
    return float(np.median(L[y0:y1, x0:x1]))

def ratio(a, b):
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)

def main():
    pts = json.load(open(sys.argv[1]))
    img = np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(np.float64)
    sc = float(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else 0.5
    L = rel_lum(img)
    res = {'O': [], 'X': []}
    tor = {'O': [], 'X': []}
    for p in pts['players']:
        if not p['visible'] or not p['floor']:
            continue
        r = max(2, int(p['bodyPx'] * sc * 0.06))
        lt = patch(L, int(p['torso'][0] * sc), int(p['torso'][1] * sc), r)
        lf = statistics.median(patch(L, int(x * sc), int(y * sc), r) for x, y in p['floor'])
        res[p['team']].append(ratio(lt, lf))
        tor[p['team']].append(lt)
    out = {k: round(statistics.median(v), 2) if v else None for k, v in res.items()}
    out['O_vs_X_torso'] = round(ratio(statistics.median(tor['O']), statistics.median(tor['X'])), 2) if tor['O'] and tor['X'] else None
    if '--spot' in sys.argv:
        pid = sys.argv[sys.argv.index('--spot') + 1]
        p = next(q for q in pts['players'] if q['id'] == pid)
        h, w = L.shape
        yy, xx = np.mgrid[0:h, 0:w]
        cx, cy = p['torso'][0] * sc, p['torso'][1] * sc
        disc = (xx - cx) ** 2 + (yy - cy) ** 2 <= (p['bodyPx'] * sc) ** 2
        band = (xx < w * 0.12) | (xx > w * 0.88) | (yy < h * 0.12) | (yy > h * 0.88)
        out['focus_mean_L'] = round(float(L[disc].mean()), 4)
        out['border_mean_L'] = round(float(L[band].mean()), 4)
        out['focus_over_border'] = round(float(L[disc].mean() / max(1e-6, L[band].mean())), 2)
        rr = (xx - cx) ** 2 + (yy - cy) ** 2
        hb = (p['bodyPx'] * sc) ** 2
        ann = (rr >= 2.25 * hb) & (rr <= 12.25 * hb)
        out['annulus_mean_L'] = round(float(L[ann].mean()), 4)
        out['focus_over_annulus'] = round(float(L[disc].mean() / max(1e-6, L[ann].mean())), 2)
    print(json.dumps(out))

if __name__ == '__main__':
    main()
