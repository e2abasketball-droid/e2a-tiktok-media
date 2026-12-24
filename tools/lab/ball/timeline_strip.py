#!/usr/bin/env python3
"""E2A INNOVATION LAB - ball: 2D timeline strip of the ball state machine (Pillow only, no Remotion) (2026-12-20).

One block per play: state band (owner written inside), ball height with floor contacts, legality errors as markers.
  python3 -I tools/lab/ball/timeline_strip.py --out strip.png A.timeline.json [B.timeline.json ...] [--dump A.dump.json ...]
(the timeline JSON is ball_state.py --out; the dumps, in the same order, add the ball-height trace)
"""
import argparse
import json

from PIL import Image, ImageDraw, ImageFont

NAVY, GOLD, DGOLD = (11, 28, 61), (201, 162, 77), (169, 132, 47)
COL = {'HELD': NAVY, 'CATCH': (58, 90, 140), 'DRIBBLE': GOLD, 'PASS_RELEASE': DGOLD, 'PASS_FLIGHT': (230, 211, 163),
       'SHOT_RELEASE': (70, 110, 150), 'SHOT_FLIGHT': (143, 179, 217), 'REBOUND': (110, 110, 110), 'LOOSE': (176, 176, 176),
       'SCORED': (236, 240, 245)}
ERR = (214, 69, 69)
FONT = '/usr/share/fonts/opentype/inter/Inter-{}.otf'


def font(w, s):
    try:
        return ImageFont.truetype(FONT.format(w), s)
    except OSError:
        return ImageFont.load_default()


def text_on(c):
    return (255, 255, 255) if sum(c) < 380 else NAVY


def draw(timelines, dumps, out, W=1800):
    L, R, BAND, ZH, GAP = 150, 40, 46, 90, 70
    H = 70 + len(timelines) * (BAND + ZH + GAP + 40) + 90
    im = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(im)
    f_t, f_b, f_s = font('Bold', 26), font('SemiBold', 15), font('Regular', 13)
    d.text((L, 18), 'E2A Lab - ball state machine timeline (engine dump, 60 Hz)', fill=NAVY, font=f_t)
    y = 70
    for k, tl in enumerate(timelines):
        fr = tl['frames']
        T = fr[-1]['t'] or 1
        X = lambda t: L + (W - L - R) * t / T  # noqa: E731
        d.text((L, y), f"{tl['play']}   FAIL: {', '.join(tl['fail']) or 'none'}   WARN: {', '.join(tl['warn']) or 'none'}",
               fill=NAVY, font=f_b)
        y += 26
        d.text((10, y + 14), 'state / owner', fill=NAVY, font=f_s)
        for s in tl['segments']:
            x0, x1 = X(s['t0']), max(X(s['t0']) + 1, X(s['t1'] + 1 / tl['fps']))
            c = COL[s['state']]
            d.rectangle([x0, y, x1, y + BAND], fill=c, outline=(200, 200, 200) if s['state'] == 'SCORED' else None)
            lab = f"{s['state'].replace('_', ' ')}{' ' + s['owner'] if s['owner'] else ''}"
            if d.textlength(lab, font=f_s) < x1 - x0 - 6:
                d.text((x0 + 4, y + 15), lab, fill=text_on(c), font=f_s)
            elif s['owner'] and d.textlength(s['owner'], font=f_s) < x1 - x0 - 2:
                d.text((x0 + 2, y + 15), s['owner'], fill=text_on(c), font=f_s)
        for e in tl['errors']:
            x = X(e['t'])
            col = ERR if e['level'] == 'FAIL' else DGOLD
            d.polygon([(x, y - 2), (x - 7, y - 14), (x + 7, y - 14)], fill=col)
            d.text((x + 9, y - 16), f"{e['code']} ({e['basis']})", fill=col, font=f_s)
        y += BAND + 8
        d.text((10, y + 30), 'ball height', fill=NAVY, font=f_s)
        d.rectangle([L, y, W - R, y + ZH], outline=(220, 220, 220))
        zs = [5.0 * 0.25 * i for i in range(5)]
        for z in zs:
            yy = y + ZH - ZH * z / 5.0
            d.line([L, yy, W - R, yy], fill=(238, 238, 238))
            d.text((L - 46, yy - 8), f'{z:.1f} m', fill=(120, 120, 120), font=f_s)
        if k < len(dumps) and dumps[k]:
            pts = [(X(f['t']), y + ZH - ZH * min(5.0, f["B"][2]) / 5.0) for f in dumps[k]['frames']]
            d.line(pts, fill=NAVY, width=2)
            for f, r in zip(dumps[k]['frames'], fr):
                if r.get('floor') and r['s'] == 'DRIBBLE':
                    d.ellipse([X(f['t']) - 3, y + ZH - 5, X(f['t']) + 3, y + ZH + 1], fill=GOLD)
        y += ZH + 6
        for s in range(int(T) + 1):
            d.line([X(s), y, X(s), y + 6], fill=NAVY)
            d.text((X(s) - 6, y + 8), f'{s}s', fill=NAVY, font=f_s)
        y += GAP
    x = L
    for st, c in COL.items():
        d.rectangle([x, y, x + 18, y + 18], fill=c, outline=(180, 180, 180))
        d.text((x + 24, y + 1), st, fill=NAVY, font=f_s)
        x += 34 + d.textlength(st, font=f_s)
    d.ellipse([x, y + 5, x + 8, y + 13], fill=GOLD); d.text((x + 14, y + 1), 'dribble floor contact', fill=NAVY, font=f_s)
    d.text((L, y + 30), 'Markers above the band: legality errors (red FAIL, gold WARN) with their basis '
           '(provable / bound / heuristic / feet).', fill=NAVY, font=f_s)
    im.save(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('timelines', nargs='+'); ap.add_argument('--dump', action='append', default=[])
    a = ap.parse_args()
    draw([json.load(open(p)) for p in a.timelines], [json.load(open(p)) for p in a.dump], a.out)
    print(a.out)


if __name__ == '__main__':
    main()
