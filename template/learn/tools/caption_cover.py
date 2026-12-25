#!/usr/bin/env python3
"""SYS-3 (13 Dec 2026, owner QA): does a caption strip cover the ball or the ball carrier?

For every learn item of type 'caption', the ball and its carrier (feet, waist, head) are projected with the shot's own
camera (scripts/tactical_framing.py: same orbit maths as the render) every 0.1 s of the caption interval. A caption at the
bottom (E2ALearn.tsx: bottom 112) or at the top (top 150) covers the action when one of those points falls inside its box.

  python3 learn/tools/caption_cover.py props.json            -> report (exit 1 if a caption covers the action)
  from caption_cover import place_captions; place_captions(props)  -> sets pos='top' where the bottom strip covers it;
                                                                      returns the captions that still cover in both places
"""
import json, math, os, sys

T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import project, pos_at, remap_pt, cam_at  # noqa: E402

W, H, A = 1920, 1080, 16 / 9


def _box(c, where):
    w = 70 + 21.5 * len(c['text'])                 # Anton 46 px, letterSpacing 2 (measured on the V1 frames)
    if c.get('sub'):
        w = max(w, 70 + 17.0 * len(c['sub']))
    h = 92 + (34 if c.get('sub') else 0)
    x0, x1 = (W - w) / 2 - 12, (W + w) / 2 + 12
    if where == 'top':
        return x0, x1, 150 - 10, 150 + h + 10
    return x0, x1, H - 112 - h - 10, H - 112 + 10


def ball_xy(play, t):
    """(carrier or None, ground xy of the ball) at play time t (engine frame)"""
    for e in play['ball']:
        if e['type'] == 'pass' and e['t0'] <= t <= e['t1']:
            u = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
            a, b = pos_at(play['tracks'][e['from']], t), pos_at(play['tracks'][e['to']], t)
            return None, [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]
        if e['type'] in ('hold', 'shot', 'layup', 'miss') and e.get('player') and e.get('from', e.get('t0', 0)) <= t <= e.get('to', e.get('t1', 0)):
            return e['player'], pos_at(play['tracks'][e['player']], t)
    return None, None


def covers(props, c):
    ep = props['episode']
    shots = sorted(ep['shots'], key=lambda s: s['at'])
    hits = {'bottom': [], 'top': []}
    t = c['from'] + 0.35                                 # after the caption's fade-in
    while t <= c['to'] - 0.2:
        sh = [s for s in shots if s['at'] <= t]
        if sh:
            s = sh[-1]
            play = ep['plays'].get(s['play'])
            if play:
                lt = t - s['at']
                pt = remap_pt(s['remap'], lt)
                cam = cam_at(play, s['camera'], lt, pt)
                who, bxy = ball_xy(play, pt)
                pts = []
                if bxy:
                    pts.append((bxy[0], bxy[1], 1.1))
                if who:
                    p = pos_at(play['tracks'][who], pt)
                    pts += [(p[0], p[1], 0.05), (p[0], p[1], 1.0), (p[0], p[1], 1.85)]
                for where in hits:
                    x0, x1, y0, y1 = _box(c, where)
                    for q in pts:
                        nx, ny, d = project(cam, q, A)
                        px, py = (nx + 1) / 2 * W, (1 - ny) / 2 * H
                        if d > 0 and x0 <= px <= x1 and y0 <= py <= y1:
                            hits[where].append(round(t, 2))
                            break
        t += 0.1
    return hits


def place_captions(props):
    left = []
    for c in props['learn']:
        if c['type'] != 'caption' or c.get('pos') == 'top':
            continue
        h = covers(props, c)
        if h['bottom']:
            if not h['top']:
                c['pos'] = 'top'
            else:
                left.append((c['from'], c['text'], h['bottom'][:3], h['top'][:3]))
    return left


if __name__ == '__main__':
    pr = json.load(open(sys.argv[1]))
    bad = 0
    for c in pr['learn']:
        if c['type'] == 'caption':
            h = covers(pr, c)
            where = c.get('pos', 'bottom')
            if h[where]:
                bad += 1
                print(f"COVER {c['from']:7.2f}-{c['to']:7.2f} [{where}] {c['text'][:50]}  at {h[where][:4]}  (other side: {len(h['top' if where == 'bottom' else 'bottom'])} hits)")
    print(bad, 'captions cover the ball / ball carrier')
    sys.exit(1 if bad else 0)
