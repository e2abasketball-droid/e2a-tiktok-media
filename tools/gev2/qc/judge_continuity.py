#!/usr/bin/env python3
"""E2A Graphics Engine: CONTINUITY of an edit. Does the ball make every way that the film shows, from hand to hand, without a hole (Coaching Lab 001 V004)?

  python3 tools/gev2/qc/judge_continuity.py edit.json [--anim DIR] [--json out.json]          runs in seconds: it needs the edit and the baked bodies, no picture

The other judges look at one play or one picture. The pass at 0:33 of Coaching Lab 001 V003 was right in its play and right in every picture, and still broken in the film: the edit had cut 1.3 s of
the play away while the ball changed hands. This judge walks through the film frame by frame, as a viewer does:
cut       two shots of the same play whose clock jumps FORWARD by more than `GAP` while the ball is in the air on one side of the cut, or changes its holder in the part that is missing -> FAIL
          the clock jumps BACK (a repeat) and the shot does not say so (`again`) -> WARN;  a cut in the three frames round a release or a catch -> WARN;  the next play begins while the ball of the last one is in the air -> WARN
ball      moves more than a real pass can between two film frames (teleport) -> FAIL;  is held but not in a hand (`HAND`) -> FAIL
release / catch   the ball, the passer at the release or the receiver at the catch is outside the picture -> FAIL: nobody can understand a pass he does not see begin and end
feet      a planted foot travels more than 4 cm while it carries (only seconds that the film shows) -> WARN
speed     a stretch of slow or fast motion that begins or ends inside a shot -> WARN
Every finding carries the second of the FILM. Import `judge(edit, anim_dir)` from another tool; exit code 1 = at least one FAIL."""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..', '..')]
from gev2.anim import Anim  # noqa: E402
from gev2.pieces.tactical import axes  # noqa: E402
from gev2.pieces.tactical21 import play_at  # noqa: E402

GAP, FAST, HAND = 0.12, 19.0, 0.42           # s of play; m/s (a hard pass is 15); m from the nearest palm
AIR = ('pass', 'shot', 'board')


class Shot:
    def __init__(self, s, t0, anim_dir, cache):
        self.s, self.t0, self.n = s, t0, max(1, round(s['duration'] * s.get('fps', 30)))
        self.name = os.path.basename(s['anim']).replace('.anim.json', '')
        if self.name not in cache:
            A = Anim.load(os.path.join(anim_dir, self.name + '.anim.json'))
            cache[self.name] = (A, {i: A.joints(i) for i in A.players})
        self.A, self.J = cache[self.name]
        self.t = [play_at(s['time'], i / 30) for i in range(self.n + 1)]

    def f(self, t):
        return min(self.A.n - 1, max(0, int(round(t * self.A.fps))))

    def state(self, t):
        return self.A.ball.state(self.f(t)) if callable(self.A.ball.state) else self.A.ball.state[self.f(t)]

    def holder(self, t):
        return self.A.ball.holder(self.f(t)) if callable(self.A.ball.holder) else self.A.ball.holder[self.f(t)]

    def ball(self, t):
        x = max(0.0, min(self.A.n - 1.0, t * self.A.fps))
        a = int(x)
        b = min(self.A.n - 1, a + 1)
        return self.A.ball.pos[a] * (1 - x + a) + self.A.ball.pos[b] * (x - a)

    def see(self, i, P):
        """place of world points in the picture: x, y in 0..1 (0, 0 = top left)"""
        k = self.s['camera'][min(i, len(self.s['camera']) - 1)]['rig'] if len(self.s['camera']) > self.n * 0.9 else None
        if not k or k.get('type') != 'orbit':
            return None
        f, u, r = axes(k['yaw'], k['pitch'])
        pos, T = np.array(k['target']) - f * k['dist'], math.tan(math.radians(k['fov']) / 2)
        q = np.atleast_2d(P) - pos
        d = np.maximum(q @ f, 1e-3)
        return np.stack([0.5 + (q @ r) / d / T / (9 / 16) / 2, 0.5 - (q @ u) / d / T / 2], -1)


def judge(edit, anim_dir):
    out, cache, shots, t = [], {}, [], 0.0
    say = lambda lv, code, at, text: out.append({'level': lv, 'code': code, 't': round(at, 2), 'text': text})  # noqa: E731
    over = {c['after']: c['frames'] / 30 for c in edit.get('cuts', []) if c.get('frames')}
    for i, s in enumerate(edit['shots']):
        if 'anim' in s:
            shots.append(Shot(s, t, anim_dir, cache))
        t += s['duration'] - over.get(i, 0.0)
    for a, b in zip(shots, shots[1:]):
        if a.t0 + a.s['duration'] > b.t0 + 0.05 or b.t0 - a.t0 - a.s['duration'] > 0.05:
            continue                                                                             # the two overlap (transition) or a card stands between them
        x, y, at = a.t[a.n - 1], b.t[0], b.t0
        sx, sy = a.state(x), b.state(y)
        if a.name != b.name:
            if sx in AIR:
                say('WARN', 'cut', at, f'{a.name} ends while the ball is in the air ({sx}); {b.name} begins')
            continue
        d = y - x
        if d < -GAP:
            if not b.s.get('again'):
                say('WARN', 'cut', at, f'the play goes back {-d:.2f} s and the shot does not say that it is a repeat')
        elif d > GAP:
            mid = [a.state(v) for v in np.arange(x, y, 1 / 60)]
            if sx in AIR or sy in AIR or a.holder(x) != b.holder(y) or any(m in AIR for m in mid):
                say('FAIL', 'cut', at, f'{d:.2f} s of the play are missing and the ball changes hands in them: {a.holder(x) or sx} ({x:.2f} s) -> {b.holder(y) or sy} ({y:.2f} s)')
            else:
                say('WARN', 'cut', at, f'{d:.2f} s of the play are missing (same holder)')
        else:
            near = {v: a.state(v) in AIR for v in np.arange(x - 0.1, y + 0.1, 1 / 60)}
            if len(set(near.values())) > 1:
                say('WARN', 'cut', at, 'the cut falls on the release or the catch of the ball')
    for q in shots:
        v = np.diff(q.t) * 30
        moving = v[v > 0.02]
        if len(moving) and (moving.min() < 0.93 or moving.max() > 1.07):
            say('WARN', 'speed', q.t0, f'{q.s["cam"].get("beat", q.name)}: the play runs at {moving.min():.2f} to {moving.max():.2f} of its speed')
        last = q.state(q.t[0])
        for i in range(1, q.n):
            t0, t1, at = q.t[i - 1], q.t[i], q.t0 + i / 30
            if t1 - t0 < 1e-4:
                continue
            fr = range(q.f(t0), q.f(t1))
            sp = max([float(np.linalg.norm(q.A.ball.pos[min(f + 1, q.A.n - 1)] - q.A.ball.pos[f])) * q.A.fps for f in fr] or [0])
            if sp > FAST:
                say('FAIL', 'teleport', at, f'the ball moves at {sp:.0f} m/s ({q.name} {t1:.2f} s)')
            st, h = q.state(t1), q.holder(t1)
            if st == 'controlled' and h in q.J:
                p = q.ball(t1)
                g = min(float(np.linalg.norm(p - q.J[h][k][q.f(t1)])) for k in ('palmL', 'palmR'))
                if g > HAND:
                    say('FAIL', 'hand', at, f'{h} holds the ball {g:.2f} m away from his palms')
            gone, there = st == 'pass' and last != 'pass', st != 'pass' and last == 'pass'
            if gone or there:
                who = h or q.holder(t1 + (0.05 if there else -0.05)) or q.holder(t1 + (0.15 if there else -0.15))
                pts = [q.ball(t1)] + ([q.J[who][k][q.f(t1)] for k in ('head', 'pelvis')] if who in q.J else [])
                xy = q.see(i, np.array(pts))
                if xy is not None and ((xy < 0.0).any() or (xy > 1.0).any()):
                    say('FAIL', 'catch' if there else 'release', at, f'{who or "the ball"} is not in the picture when the ball {"arrives" if there else "leaves"}')
            last = st
        for w in q.A.players:
            if q.s.get('players', {}).get(w, {}).get('hide'):
                continue
            for e in 'LR':
                toe, heel = q.J[w]['toe' + e], q.J[w]['heel' + e]
                lt, lh = np.percentile(toe[:, 2], 5) + 0.012, np.percentile(heel[:, 2], 5) + 0.012      # flat on the floor for THIS foot and shoe
                run = None
                for i in range(q.n):
                    k = q.f(q.t[i])
                    down = toe[k][2] < lt and heel[k][2] < lh
                    c = np.array([toe[k][:2], heel[k][:2]])
                    if down and run is None:
                        run = c
                    if not down:
                        run = None
                    elif float(np.linalg.norm(c - run, axis=1).min()) > 0.04:                    # a turn on the ball of the foot is not a slide: toe AND heel have to travel
                        xy = q.see(i, np.array([toe[k]]))
                        if xy is None or ((xy > 0) & (xy < 1)).all():
                            say('WARN', 'feet', q.t0 + i / 30, f'{w}: planted foot {e} travels more than 4 cm ({q.name} {q.t[i]:.2f} s)')
                        run = c
    return sorted(out, key=lambda f: (f['level'] != 'FAIL', f['t']))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('edit'), ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')), ap.add_argument('--json')
    a = ap.parse_args()
    F = judge(json.load(open(a.edit)), a.anim)
    for f in F:
        print(f"{f['level']}  {f['t']:6.2f} s  {f['code']:9s} {f['text']}")
    n = sum(f['level'] == 'FAIL' for f in F)
    print(f'continuity: {n} FAIL, {len(F) - n} WARN')
    if a.json:
        json.dump(F, open(a.json, 'w'), indent=1)
    sys.exit(1 if n else 0)


if __name__ == '__main__':
    main()
