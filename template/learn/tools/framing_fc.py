#!/usr/bin/env python3
"""E2A Learn 16:9 framing probe (2026-12-13, E2AL-005 V4): per frame of one or more shots of an E2ALearn props file, how
many of the 10 players (feet + head) and the ball are inside the frame and clear of a side panel. Same camera maths as the
render (scripts/tactical_framing.py: camera3d orbit + inOut keys, three.js projection), aspect 1920x1080.
Ball = holder's chest while held, straight line release -> catch while in flight (the height does not matter here).
  python3 learn/tools/framing_fc.py props.json SHOT [SHOT...] [--panel L|R] [--min 8] [--every 3]
Exit code 1 when a frame has fewer than --min players or the ball out of frame / under the panel."""
import json, os, sys, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scripts'))
from tactical_framing import project, body_pts, pos_at, remap_pt, cam_at  # noqa: E402

PANEL = {'L': 0.36, 'R': 0.36}


def ball_xy(play, pt):
    for e in play['ball']:
        if e['type'] == 'pass' and e['t0'] <= pt < e['t1']:
            u = (pt - e['t0']) / (e['t1'] - e['t0'])
            a, b = pos_at(play['tracks'][e['from']], e['t0']), pos_at(play['tracks'][e['to']], e['t1'])
            return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]
        if e['type'] == 'hold' and e['from'] <= pt <= e['to']:
            return pos_at(play['tracks'][e['player']], pt)
    last = [e for e in play['ball'] if e['type'] == 'hold'][-1]
    return pos_at(play['tracks'][last['player']], pt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('props'); ap.add_argument('shots', nargs='+'); ap.add_argument('--panel'); ap.add_argument('--min', type=int, default=8)
    ap.add_argument('--every', type=int, default=3); ap.add_argument('--fps', type=int, default=30)
    a = ap.parse_args()
    ep = json.load(open(a.props))['episode']
    shots = ep['shots']
    total = ep['words'][-1]['end'] + ep['tail']
    aspect = 1920 / 1080
    lim = -1 + 2 * PANEL['L'] if a.panel == 'L' else -2
    rim = 1 - 2 * PANEL['R'] if a.panel == 'R' else 2
    bad_all = 0
    for sid in a.shots:
        i = [k for k, s in enumerate(shots) if s['id'] == sid][0]
        s = shots[i]
        end = shots[i + 1]['at'] if i + 1 < len(shots) else total
        play = ep['plays'][s['play']]
        f, n, bad, worst = 0, 0, 0, 10
        t = s['at']
        while t < end - 1e-6:
            lt = t - s['at']
            pt = remap_pt(s['remap'], lt)
            o = cam_at(play, s['camera'], lt, pt)
            ok_players = []
            for pid in play['tracks']:
                pr = [project(o, p, aspect) for p in body_pts(pos_at(play['tracks'][pid], pt))]
                if all(abs(q[0]) <= 1 and abs(q[1]) <= 1 and lim <= q[0] <= rim for q in pr):
                    ok_players.append(pid)
            bx = ball_xy(play, pt)
            qb = project(o, (bx[0], bx[1], 1.2), aspect)
            ball_ok = abs(qb[0]) <= 1 and abs(qb[1]) <= 1 and lim <= qb[0] <= rim
            n += 1
            worst = min(worst, len(ok_players))
            if len(ok_players) < a.min or not ball_ok:
                bad += 1
                if bad <= 6 or f % (a.every * 10) == 0:
                    missing = sorted(set(play['tracks']) - set(ok_players))
                    print(f'  {sid} t={t:.2f} ({int(round(t * a.fps))}) players {len(ok_players)}/10 ball {"ok" if ball_ok else "OUT"} missing {missing}')
            t += a.every / a.fps
            f += a.every
        print(f"{'OK  ' if not bad else 'WARN'} {sid}: {n} samples, {bad} below {a.min} players or ball out, worst {worst}/10")
        bad_all += bad
    sys.exit(1 if bad_all else 0)


if __name__ == '__main__':
    main()
