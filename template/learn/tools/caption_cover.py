#!/usr/bin/env python3
"""E2A Learn SYS-3 (owner 2026-12-13): a caption must not cover the ball or the ball handler.

For every caption of an E2ALearn props file, every 1/15 s of its interval: the shot on screen, its camera
(scripts/tactical_framing.py, same orbit maths as the engine) and the play give the ball (3D, on the holder / along the
pass) and the holder's body (feet, hips, head). If any of them falls inside the caption box (src/learn/E2ALearn.tsx:
Anton 46 px + Inter 700 22 px sub, centred, bottom 112 or top 150), the caption is moved to the top (fix=True) when the
top box is clear; what stays covered is returned (the generator then fails).
  python3 learn/tools/caption_cover.py props.json            (report only)
"""
import json, math, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scripts'))
from tactical_framing import project, remap_pt, cam_at, pos_at  # noqa: E402

W, H, FPS = 1920, 1080, 15
ASPECT = W / H


def box(c, pos=None):
    """caption box in px (x0, y0, x1, y1), + 12 px margin"""
    w = max(len(c['text']) * 25, len(c.get('sub', '')) * 17) + 68
    h = 76 + (35 if c.get('sub') else 0)
    if (pos or c.get('pos', 'bottom')) == 'top':
        y0 = 150
    else:
        y0 = H - 112 - h
    return (W / 2 - w / 2 - 12, y0 - 12, W / 2 + w / 2 + 12, y0 + h + 12)


def holder_ball(play, pt):
    """(holder id or None, ball xyz) at play time pt (engine frame, z up)"""
    tr = play['tracks']
    for e in play['ball']:
        if e['type'] == 'hold' and e['from'] - 1e-6 <= pt <= e['to'] + 1e-6:
            p = pos_at(tr[e['player']], pt)
            return e['player'], (p[0], p[1], 1.1)
        if e['type'] == 'pass' and e['t0'] <= pt <= e['t1']:
            a, b = pos_at(tr[e['from']], e['t0']), pos_at(tr[e['to']], e['t1'])
            u = (pt - e['t0']) / max(1e-6, e['t1'] - e['t0'])
            z = 1.3 + 9.81 * (e['t1'] - e['t0']) ** 2 / 8 * 4 * u * (1 - u)
            return None, (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, z)
        if e['type'] in ('shot', 'layup') and e['t0'] <= pt <= e.get('t1', e['t0'] + 1.0):
            p = pos_at(tr[e['player']], e['t0'])
            u = (pt - e['t0']) / max(1e-6, e.get('t1', e['t0'] + 1.0) - e['t0'])
            return e['player'] if u < 0.2 else None, (p[0] + (0 - p[0]) * u, p[1] + (1.575 - p[1]) * u, 2.2 + 1.0 * u)
    return None, None


def hits(props, c, pos=None):
    """times (s) at which the ball / holder is inside caption c's box"""
    plays = props['episode']['plays']
    shots = sorted(props['episode']['shots'], key=lambda s: s['at'])
    bx = box(c, pos)
    out, t = [], c['from']
    while t <= c['to']:
        s = next((s for s in shots if s['at'] - 1e-6 <= t < s['at'] + s['remap'][-1][0]), None)
        if s and s.get('play') in plays:
            play = plays[s['play']]
            lt = t - s['at']
            pt = remap_pt(s['remap'], lt)
            o = cam_at(play, s['camera'], lt, pt)
            hid, ball = holder_ball(play, pt)
            pts = [ball] if ball else []
            if hid:
                p = pos_at(play['tracks'][hid], pt)
                pts += [(p[0], p[1], 0.0), (p[0], p[1], 1.0), (p[0], p[1], 1.9)]
            for p3 in pts:
                nx, ny, d = project(o, p3, ASPECT)
                if d <= 0:
                    continue
                px, py = (nx + 1) / 2 * W, (1 - ny) / 2 * H
                if bx[0] <= px <= bx[2] and bx[1] <= py <= bx[3]:
                    out.append(round(t, 2))
                    break
        t += 1 / FPS
    return out


GRAZE = 3   # samples (0.2 s): a ball crossing the box margin for 1-2 samples is a graze, not a cover


def top_busy(props, c):
    """the top band is taken by a verdict stamp (top 118, held ~1.5 s) during the caption"""
    for v in props['learn']:
        if v['type'] == 'verdict' and v['from'] < c['to'] and v['from'] + v.get('hold', 1.5) + 0.35 > c['from']:
            return True
    return False


def check(props, fix=True):
    bad = []
    for c in props['learn']:
        if c['type'] != 'caption':
            continue
        h = hits(props, c)
        if len(h) < GRAZE:
            continue
        if c.get('pos') == 'top' and top_busy(props, c):
            bad.append((c['text'], c['from'], 'top band taken by a verdict stamp', 0, 0))
            continue
        if fix and c.get('pos', 'bottom') == 'bottom' and not top_busy(props, c):
            ht = hits(props, c, 'top')
            ht = ht if len(ht) >= GRAZE else []
            if not ht:
                c['pos'] = 'top'
                print(f"SYS-3: caption {c['text']!r} {c['from']:.2f}s covered the ball/handler at {h[0]}-{h[-1]} s -> pos top", file=sys.stderr)
                continue
            # the top box only meets the ball at the finish (rim): top, and the caption leaves just before it, if it
            # still keeps its reading time (SYS-7: words / 3.3 + 0.6 s)
            need = len((c['text'] + ' ' + c.get('sub', '')).replace('·', ' ').split()) / 3.3 + 0.6
            if ht[0] - 0.1 - c['from'] >= need:
                c['pos'], c['to'] = 'top', round(ht[0] - 0.1, 3)
                print(f"SYS-3: caption {c['text']!r} {c['from']:.2f}s -> pos top, ends {c['to']:.2f}s (before the finish at the rim)", file=sys.stderr)
                continue
        bad.append((c['text'], c['from'], h[0], h[-1], len(h)))
    return bad


if __name__ == '__main__':
    pr = json.load(open(sys.argv[1]))
    res = check(pr, fix=False)
    for r in res:
        print('COVER', r)
    print(len(res), 'captions cover the ball or the ball handler')
