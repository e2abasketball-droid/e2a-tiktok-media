#!/usr/bin/env python3
"""E2A Learn 16:9 overlay-cover audit (2026-12-13, E2AL-019 V2, S-PANEL): for every graphic of an E2ALearn props file
(caption, tag, point panel, verdict stamp/badge, badge, legend, bug) and every sampled frame it is on screen, do any
player bodies (feet/head/hips) or the ball fall under it? Rectangles follow src/learn/E2ALearn.tsx (estimated text widths).
Same camera maths as framing_fc.py. Spans: consecutive covered samples merged per (graphic, shot).
  python3 learn/tools/overlay_cover_audit.py props.json [--every 3] [--json out.json]     exit 1 when any span is found"""
import json, os, sys, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scripts'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tactical_framing import project, body_pts, pos_at, remap_pt, cam_at  # noqa: E402
from framing_fc import ball_xy  # noqa: E402

W, H = 1920, 1080


def rects(it, t):
    """screen rectangles (x0, y0, x1, y1) of a graphic at episode time t (with a 12 px margin)"""
    ty, age, dur = it['type'], t - it['from'], it['to'] - it['from']
    r = []
    if ty == 'caption':
        w = 60 + 24 * len(it['text'])
        if it.get('sub'):
            w = max(w, 60 + 17 * len(it['sub']))
        h = 76 + (30 if it.get('sub') else 0)
        r.append(((W - w) / 2, H - 112 - h, (W + w) / 2, H - 112))   # SYS-4: caption at bottom 112
    elif ty == 'tag':
        r.append((64, 54, 64 + 120 + 17 * len(it['title']), 110))
    elif ty == 'badge':
        r.append((W - 64 - (70 + 17 * len(it['text'])), 54, W - 64, 104))
    elif ty == 'point':
        n = sum(1 for k in it['items'] if k['at'] <= t)
        h = 46 + 40 + sum(18 + 43 * (1 + len(k['text']) // 24) for k in it['items'][:n])
        x0 = 64 if it.get('side') == 'left' else W - 64 - 520
        r.append((x0, 170, x0 + 520, 170 + h))
    elif ty == 'verdict':
        hold = min(it.get('hold', 1.5), max(0.6, dur - 0.8))
        if age < hold + 0.35:
            w = 104 + 80 + 40 * len(it['label'])
            top = it.get('stampTop', 118)
            r.append(((W - w) / 2, top, (W + w) / 2, top + 116))
        if age > hold + 0.1:
            r.append((W - 64 - (90 + 18 * len(it['label'])), 54, W - 64, 104))
    elif ty == 'legend2':
        r.append((64, H - 56 - 46, 64 + 520, H - 56))
    elif ty == 'bug':
        r.append((W - 64 - 260, H - 44 - 58, W - 64, H - 44))
    return [(a - 12, b - 12, c + 12, d + 12) for a, b, c, d in r]


def px(q):
    return (q[0] + 1) / 2 * W, (1 - q[1]) / 2 * H


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('props'); ap.add_argument('--every', type=int, default=3); ap.add_argument('--json')
    ap.add_argument('--types', default='caption,tag,badge,point,verdict,legend2,bug')
    a = ap.parse_args()
    d = json.load(open(a.props))
    ep, items = d['episode'], [i for i in d['learn'] if i['type'] in a.types.split(',')]
    shots = ep['shots']
    total = ep['words'][-1]['end'] + ep['tail']
    spans, open_ = [], {}
    t, dt = 0.0, a.every / 30
    while t < total:
        si = max(k for k, s in enumerate(shots) if s['at'] <= t + 1e-9) if shots[0]['at'] <= t else None
        hits = set()
        if si is not None and shots[si].get('play'):
            s = shots[si]
            play = ep['plays'][s['play']]
            lt = t - s['at']
            pt = remap_pt(s['remap'], lt)
            o = cam_at(play, s['camera'], lt, pt)
            objs = {pid: [px(project(o, p, W / H)) for p in body_pts(pos_at(play['tracks'][pid], pt))] for pid in play['tracks']}
            bx = ball_xy(play, pt)
            objs['ball'] = [px(project(o, (bx[0], bx[1], 1.2), W / H))]
            for k, it in enumerate(items):
                if not (it['from'] + 0.15 <= t <= it['to'] - 0.15):
                    continue
                for (x0, y0, x1, y1) in rects(it, t):
                    who = [pid for pid, pts in objs.items() if any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in pts)]
                    if who:
                        hits.add((k, s['id'], tuple(sorted(who))))
        keys = {(k, sid) for k, sid, _ in hits}
        for key in list(open_):
            if key not in keys:
                spans.append(open_.pop(key))
        for k, sid, who in hits:
            sp = open_.setdefault((k, sid), {'item': items[k]['type'], 'text': items[k].get('text') or items[k].get('title') or items[k].get('label') or items[k].get('heading'),
                                             'shot': sid, 'from': round(t, 2), 'to': round(t, 2), 'who': set()})
            sp['to'] = round(t, 2)
            sp['who'] |= set(who)
        t += dt
    spans += list(open_.values())
    spans = [s for s in spans if s['to'] - s['from'] >= 0.2]
    for s in sorted(spans, key=lambda s: s['from']):
        s['who'] = sorted(s['who'])
        print(f"COVER {s['from']:7.2f}-{s['to']:7.2f}  {s['item']:8s} {s['shot']:14s} {','.join(s['who']):24s} {s['text']}")
    print(f'{len(spans)} covered spans')
    if a.json:
        json.dump(spans, open(a.json, 'w'), indent=1)
    sys.exit(1 if spans else 0)


if __name__ == '__main__':
    main()
