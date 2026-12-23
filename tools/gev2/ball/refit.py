#!/usr/bin/env python3
"""BALL / refit: replaces the ball path of any `e2a.anim/v1` file by a physical one, synchronised with the hands, and closes
the hands on the ball with a small arm IK. Tactics do not change: same passer, receiver, shooter and event times; anything the
authored times make impossible is REPORTED (and, for shots only, retimed: the arrival at the ring has no tactical meaning).

  python3 tools/gev2/ball/refit.py --play P.json --anim in.anim.json --out out.anim.json [--report r.json] [--wrist 0.08]
      [--dribble-wrist 0.14] [--rhythm natural|authored|file] [--keep-arms]

How: possessions (hold / dribble events of one player, joined) are cut into CONTROL intervals (ball in the hands) and FREE
flights (dribble bounces, passes, shots, loose ball). Free flights are solved exactly (gravity, restitution, friction). Control
intervals follow the hands of the file and are bent only near their ends so that position AND velocity are continuous with
the flights: the ball speeds up with the hands before a release and is absorbed after a catch.
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')))      # tools/: these modules are the package gev2.ball (tools/lab has its own `common` and `states`)
from gev2.ball import dribble as D  # noqa: E402
from gev2.ball import passes as PS  # noqa: E402
from gev2.ball import shot as S  # noqa: E402
from gev2.ball import states as ST  # noqa: E402
from gev2.ball.common import (HOLD, R, RIM, RING_IN, UP, Anim, qrot, roll_hand, arm_ik, capsules, chest_frame, curl_fingers, depop, dot, fill, from_rotvec, hands, hermite,  # noqa: E402
                    lerp_at, norm, qconj, qmul, qnorm, Rig, rotvec, refresh_arm_morphs, rle, seg_dist, smooth, smooth_run)

ALPHA = 0.09       # share of V*T by which release / catch points move along the ball's way (balances the wind-up)
ZH = (0.96, 0.12, 0.02)       # height of the ball centre when it leaves the hand and when it is met, share of the pelvis height: free, less with a defender close, more on the run
PLACE = (0.27, 0.20)          # palm of a standing dribble from the shoulder of that arm: ahead, outside (m)
EASE = 0.8                    # share of the avoidable bend of the wrist that is taken out by turning the hand about the palm normal
WRIST = (28.0, 9.0)           # degrees: bend after the push, opening before the next touch
ELBOW = (0.80, 0.50, 0.28)    # the elbow of the dribbling arm points back, down and a little outside
FOLLOW, MEET = 0.34, 0.55      # share of the ball's speed that the dribbling hand keeps after the push, and has when it meets the ball again
CATCH = (0.26, 0.17)           # s, share: a ball that is caught is met that much further out and brought in within that time, never longer than half of the hold
GRIP = (0.44, 0.10, 0.72, -0.12)      # two hands on the ball: palms beside it (1), this much behind it, this much under it; the side share never falls under the third number, the share behind never under the fourth
LEAN = 7.0                    # degrees: the forearms point that much into the ball (the hand of the rig adds 14 to the bend of the wrist)
HOLD_ELBOW = ((0.95, 0.09, -0.25), (0.35, 0.55, 0.75))         # where the elbows point with the ball at the chest and with the ball over the head: down, outside, ahead
TOBALL = 0.25                  # the grip turns this much from the way the chest looks to the way the ball lies
EARLY, LATE = 0.18, -0.20      # share of the hold by which the ball is ahead of the file in the middle of its way before an overhead pass, behind it between the dribble and a shot
PUSH = 0.35                    # so much further behind the ball at the release of a pass
FOLLOWS = (0.24, 0.95)         # s, share of the arm: both arms follow a pass that long and that far
STRETCH = np.radians(18)       # largest turn of the collarbone towards a ball that the straight arm does not reach
SOFT = 0.5         # share of the closing speed left in the frame after a catch: 0.62 kg of ball against the hands and part of the forearms


def gsm(x, s):
    if s <= 0:
        return x
    k = int(np.ceil(3 * s))
    g = np.exp(-0.5 * (np.arange(-k, k + 1) / s) ** 2)
    g /= g.sum()
    p = np.pad(x, ((k, k), (0, 0)), mode='edge')
    return np.stack([np.convolve(p[:, i], g, 'valid') for i in range(x.shape[1])], 1)


def dilate(x, k):
    p = np.pad(x, k, mode='edge')
    return np.max(np.stack([p[i:i + len(x)] for i in range(2 * k + 1)]), 0)


def spells(x):
    """[(first, last + 1)] of the True runs of a mask"""
    d = np.diff(np.concatenate([[0], x.astype(int), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def closing(x, k):
    """fills the holes of a mask that are at most k frames long"""
    i = np.where(x)[0]
    y = x.copy()
    for a, b in zip(i[:-1], i[1:]):
        if 1 < b - a <= k + 1:
            y[a:b] = True
    return y


def distance(x):
    """frames to the nearest True"""
    i = np.where(x)[0]
    t = np.arange(len(x))
    j = np.clip(np.searchsorted(i, t), 0, len(i) - 1)
    return np.minimum(np.abs(t - i[j]), np.abs(t - i[np.maximum(j - 1, 0)])).astype(float)


def push_out(b, caps, parts=('trunk', 'head', 'thigh'), margin=0.012, idx=slice(None), passes=3, hand=0.045):
    """moves a ball track out of body capsules, smoothly in time (the push starts before and ends after the contact); trunk and head
    keep room for a hand between them and the ball"""
    b = b.copy()
    for _ in range(passes):
        worst = 0.0
        for name, a, c, rad in caps:
            if not name.startswith(tuple(parts)):
                continue
            a, c = a[idx], c[idx]
            ab = c - a
            u = np.clip(dot(b - a, ab) / np.maximum(dot(ab, ab), 1e-9), 0, 1)
            d = b - (a + ab * u[:, None])
            need = np.maximum(0, rad + R + margin + (hand if name in ('trunk', 'head') else 0) - np.linalg.norm(d, axis=1))
            if need.max() < 1e-4:
                continue
            worst = max(worst, float(need.max()))
            amp = np.maximum(gsm(dilate(need, 3)[:, None], 1.5)[:, 0], need)
            b = b + gsm(norm(d), 1.0) * amp[:, None]
        if worst < 1e-3:
            break
    return b


class Refit:
    def __init__(self, A, play, wrist=0.08, dribble_wrist=0.14, arms=True, rhythm='natural', hold_elbow=0.0, two=True):
        self.rhythm_mode = rhythm
        self.hold_elbow = float(hold_elbow)
        self.two = two
        self.A, self.play, self.fps, self.n = A, play, A.fps, A.n
        self.wrist, self.dw, self.arms = wrist, dribble_wrist, arms
        self.wide = {}                            # player -> larger palm limit where a dribble had to move off the legs
        self.b0 = A.ball.pos.copy()
        self.T = np.arange(self.n) / self.fps
        self.H, self.C, self.F = {}, {}, {}
        self.rep = {'play': A.play, 'engine': A.engine, 'notes': [], 'impossible': [], 'retimed': [], 'dribbles': [], 'passes': [], 'shots': []}
        self.team = {k: p.team for k, p in A.players.items()}
        self.base_cache = {}
        self.runs = {}
        self.live = {}                            # player -> [Dribble] of the natural rhythm: the arm is led through the whole dribble
        self.grips = []                           # (player, from, to, how it begins, how it ends, hand that has the ball first): the ball lies in his hands

    # ------------------------------------------------------------------ geometry of the file
    def hand(self, pid):
        if pid not in self.H:
            self.H[pid] = hands(self.A, pid)
        return self.H[pid]

    def caps(self, pid):
        if pid not in self.C:
            self.C[pid] = capsules(self.A, pid)
        return self.C[pid]

    def frame(self, pid):
        if pid not in self.F:
            self.F[pid] = chest_frame(self.A, pid)
        return self.F[pid]

    def track(self, pid, s):
        """where the ball centre is when the dribbling hand s is on top of it"""
        return self.hand(pid)[s].palm - self.grip(pid, s) * HOLD

    def grip(self, pid, s):
        """direction ball -> palm of a dribbling hand"""
        return D.palm_dir(self.frame(pid)[0], s, self.run_w(pid) if self.rhythm_mode != 'authored' else None)

    def run_w(self, pid):
        """0 = stands or walks, 1 = runs"""
        if pid not in self.runs:
            v = np.linalg.norm(np.gradient(gsm(self.A.players[pid].hips[:, :2], 0.10 * self.fps), axis=0), axis=1) * self.fps
            self.runs[pid] = smooth((v - 2.4) / 2.2)
        return self.runs[pid]

    def arm(self, pid):
        """{'L': (shoulder track, length shoulder to palm), 'R': ...}"""
        return {s: (h.sh, float(np.median(np.linalg.norm(h.el - h.sh, axis=1) + np.linalg.norm(h.wr - h.el, axis=1) + np.linalg.norm(h.palm - h.wr, axis=1)))) for s, h in self.hand(pid).items()}

    def reachable(self, pid, t, X, both=False):
        """ball centre X at time t, pulled back to where the nearer arm, almost straight, still has its palm on the ball (both: the further one, with a bent elbow)"""
        if both:
            S = [(lerp_at(S, t * self.fps), ln) for S, ln in self.arm(pid).values()]
            mid = 0.5 * (S[0][0] + S[1][0])
            for _ in range(3):
                over = max(float(np.linalg.norm(X - c)) - 0.90 * ln for c, ln in S)
                X = X - norm(X - mid) * max(0.0, over)
            return X
        d, over = min(((X - lerp_at(S, t * self.fps), ln) for S, ln in self.arm(pid).values()), key=lambda q: np.linalg.norm(q[0]) - q[1])
        return X - norm(d) * max(0.0, float(np.linalg.norm(d)) - over - 0.7 * HOLD)

    def held(self, pid, side):
        """ball-centre track while `pid` controls the ball: the file's own ball when it is in his hands, otherwise his hands"""
        key = (pid, side)
        if key in self.base_cache:
            return self.base_cache[key]
        h = self.hand(pid)
        gap = {s: np.linalg.norm(h[s].palm - self.b0, axis=1) - R for s in 'LR'}
        mid = 0.5 * (h['L'].palm + h['R'].palm)
        span = np.linalg.norm(h['L'].palm - h['R'].palm, axis=1)
        two = (span > 0.16) & (span < 0.40)
        alt = np.where(two[:, None], mid, self.track(pid, side) if side else h['R'].hold())
        g = np.minimum(gap['L'], gap['R'])
        w = smooth((0.075 - g) / 0.03)[:, None]
        near = np.where((gap['L'] < gap['R'])[:, None], h['L'].palm, h['R'].palm)
        own = self.b0 - norm(self.b0 - near) * np.clip(g - 0.012, 0, 0.075)[:, None]      # the file's ball, never ahead of the hand
        b = gsm(own * w + alt * (1 - w), 0.6)
        b = push_out(b, self.caps(pid))    # never inside the holder's own trunk, head or thighs
        for _ in range(3):                 # ... nor through the iron
            d = b - RIM
            q = RIM + norm(d * [1, 1, 0]) * (RING_IN + 0.009)
            need = np.maximum(0, R + 0.02 - np.linalg.norm(b - q, axis=1))
            if need.max() < 1e-3:
                break
            b = b + gsm(norm(b - q), 1.0) * np.maximum(gsm(dilate(need, 3)[:, None], 1.5)[:, 0], need)[:, None]
        if self.two:
            H = [q for q in self.play['ball'] if q['type'] == 'hold' and q['player'] == pid]
            for e in self.play['ball']:
                shot = e['type'] == 'shot' and e['player'] == pid
                if not shot and not (e['type'] == 'pass' and e['from'] == pid and e.get('style') == 'overhead'):
                    continue
                z = e['t0']
                q = next((q for q in H if abs(q['to'] - z) < 0.02 and not q.get('dribble')), None)
                if q is None or shot and not any(o.get('dribble') and abs(o['to'] - q['from']) < 0.02 for o in H):
                    continue
                a = max(z - 0.5, q['from'])
                k = np.where((self.T > a) & (self.T < z))[0]
                x = (self.T[k] - a) / (z - a)
                b = b.copy()
                b[k] = lerp_at(b, (a + (z - a) * (x + (LATE if shot else EARLY) * 16 * x**2 * (1 - x)**2)) * self.fps)
        self.base_cache[key] = b
        return b

    # ------------------------------------------------------------------ timeline
    def possessions(self):
        """joins the hold events of one player into possessions: {'player', 't0', 't1', 'windows': [(t0, t1)] dribbles}"""
        out = []
        for e in self.play['ball']:
            if e['type'] == 'hold':
                if e['to'] - e['from'] < 1e-4:
                    continue
                if not out or out[-1]['kind'] != 'hold' or out[-1].get('player') != e['player'] or abs(out[-1]['t1'] - e['from']) > 0.02:
                    out.append({'kind': 'hold', 'player': e['player'], 't0': e['from'], 't1': e['to'], 'windows': [], 'events': []})
                p = out[-1]
                p['t1'] = e['to']
                p['events'].append(e)
                if e.get('dribble'):
                    if p['windows'] and abs(p['windows'][-1][1] - e['from']) < 0.05:
                        p['windows'][-1] = (p['windows'][-1][0], e['to'])
                    else:
                        p['windows'].append((e['from'], e['to']))
            else:
                out.append({'kind': e['type'], 't0': e['t0'], 't1': e['t1'], 'ev': e, 'player': e.get('from') or e.get('player')})
        return out

    def rhythm(self, pid, w):
        """floor contacts of a dribble window: the file's own rhythm, completed where the ball rested in the hand"""
        f, t0, t1 = self.fps, *w
        fl = D.detect_floors(self.b0[:, 2], f, int(t0 * f), int(t1 * f))
        fl = [x for x in fl if t0 + 0.09 < x < t1 - 0.10]
        gaps = np.diff(fl)
        med = float(np.median(gaps)) if len(gaps) else 0.52
        src = 'file'
        if len(fl) < max(1, 0.8 * (t1 - t0) - 1) or med > 0.95:
            sp = float(np.linalg.norm(np.diff(self.A.players[pid].hips[int(t0 * f):int(t1 * f) + 1, :2], axis=0), axis=1).mean() * f)
            fl, src = D.plan_rhythm(t0, t1, 0.62 if sp < 1.5 else 0.52), 'planned'
        else:
            med = float(np.clip(med, 0.40, 0.70))
            full = []
            for a, b in zip(fl, fl[1:] + [None]):
                full.append(a)
                if b is not None and b - a > 1.45 * med and (b - a) / round((b - a) / med) >= 0.36:
                    k = int(round((b - a) / med))
                    full += [a + (b - a) * j / k for j in range(1, k)]
                    self.rep['notes'].append(f'{pid}: ball rested {b - a:.2f} s between floor contacts at {a:.2f} s: {k - 1} bounce(s) added')
            while full[0] - t0 > 0.45 + 1.2 * med:
                full.insert(0, full[0] - med)
            while t1 - full[-1] > 0.42 + 1.2 * med:
                full.append(full[-1] + med)
            fl = full
        if self.mode(pid, w) in ('authored', 'natural') and len(fl) > 1:
            # the last catch of the dribble falls on the authored end of the dribble (or 0.25 s before the pass / shot): no long
            # carry after an early pick-up, which is what turns into a travel on a drive
            ev = next((e for e in self.play['ball'] if e['type'] != 'hold' and e['t0'] >= t1 - 1e-6), None)
            rel, room = ev['t0'] if ev else 1e9, 0.25
            if ev and ev['type'] in ('shot', 'layup') and ev['player'] == pid and rel - t1 < 0.25:
                # shot straight out of the dribble: the last catch is the gather of the baked body (both hands on the file's ball),
                # so that the hands lift the ball and not the air
                far = np.max([np.linalg.norm(h.palm - self.b0, axis=1) - R for h in self.hand(pid).values()], axis=0)
                i = int(np.ceil(rel * f)) - 2
                while i > 0 and far[i] < 0.08:
                    i -= 1
                room = float(np.clip(rel - (i + 1) / f, 0.25, 0.55))
            last = min(t1, rel - room) - 0.19
            if last > fl[-1] + 0.05:
                k = max(1, int(round((last - fl[0]) / float(np.median(np.diff(fl))))))
                if (last - fl[0]) / k < 0.40 and k > 1:
                    k -= 1
                fl, src = list(np.linspace(fl[0], last, k + 1)), src + ' stretched to the authored end'
        return [float(x) for x in fl], src

    def mode(self, pid, w):
        m = self.rhythm_mode
        return m if isinstance(m, str) else m.get((pid, round(w[0], 2)), 'natural')

    def natural(self, pid, w):
        """a dribble with the rhythm and the heights of its situation instead of the metronome of the bake: (floors, sides, kinds, hand tracks, source).
        The first and the last contact and the changes of hands stay where the play has them"""
        f, n = self.fps, self.n
        old, src = self.rhythm(pid, w)
        hip = self.A.players[pid].hips
        v = np.linalg.norm(np.gradient(gsm(hip[:, :2], 0.10 * f), axis=0), axis=1) * f
        ev = [e for e in self.play['ball'] if e['type'] == 'hold' and e.get('dribble') and e['player'] == pid and e['to'] > w[0] and e['from'] < w[1]]
        cross = [c for e in ev for c in e.get('cross') or []]
        if not cross:
            sd = self.sides(pid, old, w)
            cross = [t for t, (a, b) in zip(old, sd) if a != b]
        first = self.sides(pid, old[:1], w)[0][0]
        if len(old) < 2:
            floors, idx = old, []
        else:
            floors, idx = D.plan_natural(old[0], old[-1], lambda t: float(np.interp(t, self.T, v)), cross, sum(ord(c) * (i + 3) for i, c in enumerate(self.A.play + pid)) + int(100 * w[0]))
        sides, s = [], first
        for k in range(len(floors)):
            o = {'L': 'R', 'R': 'L'}[s]
            sides.append((s, o if k in idx else s))
            s = sides[-1][1]
        # where the ball is let go and met again: beside the body as in the file, at the height of the situation, as low as his arm reaches
        fwd, rt = self.frame(pid)
        way = gsm(hip[:, :2], 0.10 * f)
        way = np.concatenate([np.gradient(way, axis=0), np.zeros((n, 1))], 1) * f
        run = self.run_w(pid)
        foes = [k for k in self.team if self.team[k] != self.team[pid]]
        near = np.min([np.linalg.norm((self.A.players[k].hips - hip)[:, :2], axis=1) for k in foes], axis=0) if foes else np.full(n, 9.0)
        k1 = np.argmin([np.linalg.norm((self.A.players[k].hips - hip)[:, :2], axis=1) for k in foes], axis=0) if foes else None
        foe = gsm(norm(np.stack([(self.A.players[foes[j]].hips[i] - hip[i]) * [1, 1, 0] for i, j in enumerate(k1)])), 6) if foes else np.zeros((n, 3))      # way to the nearest defender
        press = smooth((1.9 - gsm(near[:, None], 6)[:, 0]) / 0.8) * (1 - run)
        z = gsm(hip[:, 2:3], 0.25 * f)[:, 0] * (ZH[0] - ZH[1] * press + ZH[2] * run)
        for k in idx:
            z = z * (1 - 0.20 * smooth(1 - (np.abs(self.T - floors[k]) - 0.16) / 0.26))
        x = np.interp(self.T, floors, np.arange(len(floors))) if len(floors) > 1 else np.zeros(n)
        lead = 0.13 * run * np.cos(2 * np.pi * (x - np.floor(x))) * (self.T > floors[0]) * (self.T < floors[-1])         # met ahead of the body, let go beside it
        tr = {}
        for s, h in self.hand(pid).items():
            sg = 1 if s == 'R' else -1
            t = gsm(self.track(pid, s), 0.09 * f)
            # the ball lies in front of the shoulder and a hand beside it, not under the armpit: only then the elbow bends back and the wrist stays long. With his body
            # between ball and defender he keeps it back beside the hip
            far_side = smooth((-dot(foe, rt * sg) - 0.35) / 0.4) * press
            ahead, side = PLACE[0] * (1 - far_side) + 0.02 * far_side + 0.05 * run, PLACE[1] * (1 - far_side) + 0.30 * far_side
            own = gsm(h.sh, 0.09 * f) + fwd * ahead[:, None] + rt * (sg * side)[:, None] - self.grip(pid, s) * HOLD
            t = t * 0.2 + own * 0.8
            for k in idx:                                                                          # a change of hands goes through in front of the knees
                b = smooth(1 - (np.abs(self.T - floors[k]) - 0.14) / 0.24)[:, None]
                t = t * (1 - b) + (hip + fwd * 0.40 + rt * 0.29 * sg) * b
            t = t + norm(way * [1, 1, 0]) * lead[:, None]
            t[:, 2] = z
            L = 0.90 * self.arm(pid)[s][1]
            for _ in range(3):
                d = t + self.grip(pid, s) * HOLD - h.sh
                far = np.linalg.norm(d[:, :2], axis=1)
                t[:, :2] -= d[:, :2] * np.maximum(0, 1 - 0.80 * L / np.maximum(far, 1e-6))[:, None]
                low = h.sh[:, 2] - np.sqrt(np.maximum(0, L ** 2 - np.minimum(far, 0.80 * L) ** 2))
                t[:, 2] += np.maximum(0, low - (h.sh[:, 2] + d[:, 2]))
            tr[s] = gsm(t, 1.5)
        return floors, sides, ['crossover' if k in idx else 'dribble' for k in range(len(floors))], tr, src + ', natural'

    def sides(self, pid, floors, w):
        """dribbling hand per bounce = the palm nearest to the file's ball at the push and at the catch (hand / cross of the play win)"""
        h, f = self.hand(pid), self.fps
        ev = [e for e in self.play['ball'] if e['type'] == 'hold' and e.get('dribble') and e['player'] == pid]
        fwd, rt = self.frame(pid)
        hip = self.A.players[pid].hips

        def near(t):
            i = int(np.clip(round(t * f), 0, self.n - 1))
            e = next((e for e in ev if e['from'] - 1e-6 <= t <= e['to'] + 1e-6), None)
            if e is not None and e.get('hand'):
                s = e['hand'] * (-1) ** sum(1 for c in e.get('cross') or [] if c <= t)
                return 'R' if s > 0 else 'L'
            g = {s: np.linalg.norm((h[s].palm[i] - self.b0[i]) * [1, 1, 0.5]) for s in 'LR'}
            if abs(g['L'] - g['R']) < 0.06:
                return 'R' if dot(self.b0[i] - hip[i], rt[i]) > 0 else 'L'
            return min(g, key=g.get)
        out = [(near(max(w[0], t - 0.20)), near(min(w[1], t + 0.22))) for t in floors]
        for k in range(len(out) - 1):        # the hand that catches is the one that pushes next: a change of hands is a bounce
            if out[k][1] != out[k + 1][0]:
                out[k] = (out[k][0], out[k + 1][0])
        return out

    # ------------------------------------------------------------------ solve
    def base_at(self, base, t):
        p = lerp_at(base, np.asarray(t) * self.fps)
        return p

    def vel_at(self, base, t):
        h = 1.0 / self.fps
        return (lerp_at(base, (t + h) * self.fps) - lerp_at(base, (t - h) * self.fps)) / (2 * h)

    def solve(self):
        seg = self.possessions()
        fps = self.fps
        # 1. dribbles
        for p in seg:
            if p['kind'] != 'hold':
                continue
            p['bounces'] = []
            pid = p['player']
            for w in p['windows']:
                kinds, nat = None, self.mode(pid, w) == 'natural'
                if nat:
                    floors, sides, kinds, tr, src = self.natural(pid, w)
                else:
                    floors, src = self.rhythm(pid, w)
                    sides = self.sides(pid, floors, w)
                    tr = {s: self.track(pid, s) for s in 'LR'}
                rt = self.frame(pid)[1]
                i0, i1 = int(w[0] * fps), int(w[1] * fps) + 1
                hip = self.A.players[pid].hips
                near = [k for k in self.team if k == pid or np.linalg.norm((self.A.players[k].hips - hip)[i0:i1, :2], axis=1).min() < 1.4]
                legs = [c for k in near for c in self.caps(k) if c[0][:4] in ('thig', 'shin', 'foot')]
                mid = int(0.5 * (w[0] + w[1]) * fps)
                d = D.Dribble(tr, fps, w[0], w[1], floors, sides, legs, limit=0.08, leg_limit=self.dw, out={'R': rt[mid], 'L': -rt[mid]}, arm=self.arm(pid), kinds=kinds)
                if nat:
                    self.live.setdefault(pid, []).append(d)
                    r = np.random.default_rng(7 + sum(ord(c) for c in pid) + int(100 * w[0]))
                    for b in d.bounces:
                        b.nat, b.turns = True, r.uniform(*D.SPIN_PUSH)
                p['bounces'] += d.bounces
                p['win'] = w
                self.rep['dribbles'].append({'player': pid, 'window': [round(x, 3) for x in w], 'rhythm': src, 'bounces': d.report(), 'notes': d.notes})
        # 2. flights: release and catch points move a little along the ball's way so that hands and ball share the velocity
        for i, q in enumerate(seg):
            if q['kind'] == 'hold':
                continue
            prev = next((p for p in reversed(seg[:i]) if p['kind'] == 'hold'), None)
            nxt = seg[i + 1] if i + 1 < len(seg) and seg[i + 1]['kind'] == 'hold' else None
            if q['kind'] in ('shot', 'layup') and i + 1 < len(seg) and seg[i + 1]['kind'] == 'reb' and q['ev'].get('make') is False:
                q['reb'] = seg[i + 1]
            getattr(self, 'solve_' + ('pass' if q['kind'] == 'pass' else 'reb' if q['kind'] == 'reb' else 'shot'))(q, prev, nxt)
        self.seg = seg
        return seg

    def end_side(self, p, first=False):
        b = p.get('bounces') or []
        if not b:
            return None
        return b[0].s0 if first else b[-1].s1

    def release_base(self, prev, q):
        pid = q['player']
        side = self.end_side(prev) if prev is not None and prev['player'] == pid else None
        b = self.held(pid, side)
        if q['kind'] == 'pass':
            return b
        b, i = b.copy(), int(q['t0'] * self.fps + 1e-6)   # last frame in the hand: how the baked arm drops after a shot does not count
        if i < 1 or i + 1 >= self.n:
            return b
        palm = min((h.palm for h in self.hand(pid).values()), key=lambda x: np.linalg.norm(x[i] - self.b0[i]))
        if b[i + 1, 2] > b[i, 2] - 0.03 or palm[i + 1, 2] > palm[i, 2] - 0.02:
            return b
        for k in range(1, min(4, self.n - i)):
            b[i + k] = b[i] + 0.5 * (b[i] - b[i - 1]) * k
        return b

    def stroke(self, base, t, v, sign, tmax):
        """time window and shift of the hand stroke for a ball velocity v at the end of a control interval"""
        dv = v - self.vel_at(base, t)
        V = float(np.linalg.norm(dv))
        T = float(np.clip(0.080 / max(1e-6, 0.09 * V), 0.05, tmax))
        return T, dv * T * ALPHA * sign

    def catch(self, pid, base, t, v, nxt):
        """the ball is met further out and taken in: (time, shift of the catch point)"""
        if not self.two:
            return self.stroke(base, t, v, -1, 0.13)
        L = (nxt['bounces'][0].tp if nxt.get('bounces') else nxt['t1']) - t if nxt is not None and nxt['kind'] == 'hold' else 1.0
        T = float(np.clip(0.5 * L, 0.05, CATCH[0]))
        return T, -(v - self.vel_at(base, t)) * T * CATCH[1]

    def soft(self, base, t, v):
        """speed of ball and hands together right after a catch of a ball that arrives with v"""
        w = self.vel_at(base, t)
        return w + SOFT * (v - w)

    def solve_pass(self, q, prev, nxt):
        e = q['ev']
        a, b = self.release_base(prev, q), self.held(e['to'], self.end_side(nxt, True) if nxt and nxt['player'] == e['to'] else None)
        style = e.get('style') or 'chest'
        t0, t1 = e['t0'], min(e['t1'], (self.n - 1) / self.fps)
        q['style'] = style
        if style == 'handoff':
            q['pos'] = PS.handoff(lambda t: self.base_at(a, t), lambda t: self.base_at(b, t), t0, t1)
            q['handoff'] = True
            self.rep['passes'].append({'from': e['from'], 'to': e['to'], 'style': style, 't0': t0, 't1': t1})
            return
        P0, P1 = self.base_at(a, t0), self.base_at(b, t1)
        d0, d1 = np.zeros(3), np.zeros(3)
        for _ in range(5):
            f = PS.solve(style, P0 + d0, P1 + d1, t0, t1)
            q['T0'], d0 = self.stroke(a, t0, f.vel(t0), 1, 0.15)
            q['T1'], d1 = self.catch(e['to'], b, t1, self.soft(b, t1, f.vel(t1)), nxt)
            d0, d1 = self.reachable(e['from'], t0, P0 + d0, self.two) - P0, self.reachable(e['to'], t1, P1 + d1, self.two) - P1
        q.update(flight=f, pos=f.pos, base0=a, base1=b, v1=self.soft(b, t1, f.vel(t1)))
        kind = style if style != 'overhead' or f.speed * (t1 - t0) < 6.5 else 'skip'
        msgs, prop = PS.check(f, kind)
        opp = {k: self.caps(k) for k in self.team if self.team[k] != self.team[e['from']]}
        mates = {k: self.caps(k) for k in self.team if self.team[k] == self.team[e['from']] and k not in (e['from'], e['to'])}
        lane = PS.lane_margin(f, opp, self.fps)
        lm = PS.lane_margin(f, mates, self.fps)
        r = {'from': e['from'], 'to': e['to'], 'style': kind, 't0': t0, 't1': t1, 'distance': round(float(np.hypot(*(f.P1 - f.P0)[:2])), 2), 'speed': round(f.speed, 2), 'apex': round(PS.apex(f), 2),
             'release': [round(float(x), 3) for x in f.P0], 'catch': [round(float(x), 3) for x in f.P1], 'lane_gap_m': round(lane[0], 3), 'lane_nearest': f'{lane[1]} {lane[2]} at {lane[3]:.2f} s' if lane[1] else None,
             'mate_gap_m': round(lm[0], 3), 'mate_nearest': f'{lm[1]} {lm[2]} at {lm[3]:.2f} s' if lm[1] else None, 'proposed_t1': None if prop is None else round(prop, 3)}
        if f.tb is not None:
            r.update(bounce_at=round(f.share, 3), bounce_t=round(f.tb, 3), e=f.e)
        for lv, m in msgs:
            self.rep['impossible'].append({'t': t0, 'what': f"pass {e['from']}->{e['to']}", 'level': lv, 'why': m, 'proposed_t1': r['proposed_t1']})
        if lane[0] < 0.0:
            self.rep['impossible'].append({'t': round(lane[3], 3), 'what': f"pass {e['from']}->{e['to']}", 'level': 'ERROR', 'why': f'the straight physical path goes {-lane[0] * 100:.0f} cm through {lane[1]} ({lane[2]})'})
        self.rep['passes'].append(r)

    def solve_shot(self, q, prev, nxt):
        e = q['ev']
        a = self.release_base(prev, q)
        t0, t1 = e['t0'], e['t1']
        P0 = self.base_at(a, t0)
        make = e.get('make') is not False
        d0, best = np.zeros(3), None
        out = norm((P0 - RIM) * [1, 1, 0])
        for it in range(5):
            if q['kind'] == 'layup' and make:
                cands = []
                for k in ((0.0, 0.03, 0.06) if it < 2 else (best,)):
                    s = S.layup(P0 + d0 + out * k, t0, t1)
                    cands.append((s.t1 - t0 + 30 * max(0, -getattr(s, 'gap', 0)) + 2.0 * k, k, s))
                _, best, s = min(cands, key=lambda c: c[0])
            elif make:
                s = S.jump_shot(P0 + d0, t0, t1)
            elif q.get('reb'):               # the miss has to come off the iron into the rebounder's hands
                rb = q['reb']
                re, b = rb['ev'], self.held(rb['ev']['player'], None)
                H1 = self.base_at(b, re['t1']) + rb.get('d1', 0)
                s, C, vo, er, fr, cost = S.rim_rebound(P0 + d0, t0, t1, H1, re['t1'])
                f = PS.ballistic(C, H1, s.t1, re['t1'], 'reb')
                rb['v1'] = self.soft(b, re['t1'], f.vel(re['t1']))
                rb['T1'], rb['d1'] = self.stroke(b, re['t1'], rb['v1'], -1, 0.13)
                rb.update(flight=f, pos=f.pos, base1=b, t0=s.t1, rim=(s.t1, float(np.linalg.norm(s.vel(s.t1)))), impact={'restitution': round(er, 2), 'friction': round(fr, 2)})
            else:
                side = 1 if (e.get('side') or e.get('hitLat') or 1) > 0 else -1
                s = S.miss(P0 + d0, t0, t1, 'back', side)
            q['T0'], d0 = self.stroke(a, t0, s.vel(t0), 1, 0.18)
            d0 = self.reachable(e['player'], t0, P0 + d0) - P0
        end = (self.n - 1) / self.fps
        q.update(flight=s, pos=s.pos, base0=a, make=make)
        retime = s.t1 - t1
        if abs(retime) > 0.05:
            self.rep['retimed'].append({'event': f"{q['kind']} {e['player']}", 't1_authored': t1, 't1_used': round(s.t1, 3)})
        for m in s.notes:
            self.rep['impossible'].append({'t': t0, 'what': f"{q['kind']} {e['player']}", 'level': 'ERROR' if abs(retime) > 0.05 else 'WARN', 'why': m, 'proposed_t1': round(s.t1, 3)})
        q['t1'] = s.t1
        self.rep['shots'].append({'player': e['player'], 'kind': s.kind, 't0': t0, 't1': round(s.t1, 3), 'release_deg': round(s.release_deg, 1), 'entry_deg': round(s.entry_deg, 1), 'apex': round(s.apex, 2),
                                  'release': [round(float(x), 3) for x in s.P0], 'glass': None if s.tg is None else [round(float(x), 3) for x in s.Pg], 'make': make,
                                  'ring_gap': round(float(S._ok_ring(s)[0]), 3), **({'rebound': q['reb']['impact'] | {'player': q['reb']['ev']['player'], 't1': q['reb']['ev']['t1']}} if q.get('reb') else {})})
        if s.t1 < end and not q.get('reb'):
            bodies = [(f'{k} {c[0]}', c[1], c[2], c[3]) for k in self.team for c in self.caps(k)]
            if make:
                q['after'] = S.free_ball(s.pos(s.t1), s.vel(s.t1), s.t1, end + 0.02, bodies, self.fps, 'make')
            else:
                ts = s.t1 - 0.06
                q['after'] = S.free_ball(s.pos(ts), s.vel(ts), ts, (nxt['t0'] if nxt else end) + 0.02, None, self.fps)
                q['t1'] = ts
            q['contacts'] = [(round(float(t), 3), k, round(float(v), 2)) for t, k, v in q['after'][3]]

    def solve_reb(self, q, prev, nxt):
        """off the ring into the rebounder's hands: solved with its miss; without one, gravity from the last free position to his hands"""
        e = q['ev']
        if q.get('flight') is not None:
            return
        b = self.held(e['player'], None)
        sh = next((s for s in reversed(self.possessions()) if s['kind'] == 'shot' and s['t1'] <= e['t0'] + 1e-6), None)
        P0 = self.b0[int(np.clip(round(e['t0'] * self.fps), 0, self.n - 1))]
        d1 = np.zeros(3)
        for _ in range(4):
            f = PS.ballistic(P0, self.base_at(b, e['t1']) + d1, e['t0'], e['t1'], 'reb')
            q['v1'] = self.soft(b, e['t1'], f.vel(e['t1']))
            q['T1'], d1 = self.stroke(b, e['t1'], q['v1'], -1, 0.13)
        q.update(flight=f, pos=f.pos, base1=b, sh=sh)

    # ------------------------------------------------------------------ assemble the ball path
    def control(self, t, base, a, b, cycle=False, lean=0.6):
        """ball in the hands on [a.t, b.t]; a / b = None or (time, position, velocity, stroke time)"""
        if cycle and b[0] - a[0] < 0.36:
            p = hermite(a[1], a[2], b[1], b[2], b[0] - a[0], t - a[0])
            u = np.clip((t - a[0]) / (b[0] - a[0]), 0, 1)[:, None]
            return p + lean * 16 * u**2 * (1 - u) ** 2 * (self.base_at(base, t) - p)    # leans on the hand's own pumping
        p = self.base_at(base, t)
        L = (b[0] if b else 1e9) - (a[0] if a else -1e9)
        if a is not None:
            T = min(a[3], L * 0.5)
            p = p + np.where((t < a[0] + T)[:, None], hermite(a[1] - self.base_at(base, a[0]), a[2] - self.vel_at(base, a[0]), np.zeros(3), np.zeros(3), T, t - a[0]), 0.0)
        if b is not None:
            T = min(b[3], L * 0.5)
            p = p + np.where((t > b[0] - T)[:, None], hermite(np.zeros(3), np.zeros(3), b[1] - self.base_at(base, b[0]), b[2] - self.vel_at(base, b[0]), T, t - (b[0] - T)), 0.0)
        return p

    def build(self):
        seg = self.solve()
        n, t = self.n, self.T
        X = self.b0.copy()
        state, owner, touch = np.array(['none'] * n, object), np.array([None] * n, object), np.array([''] * n, object)
        flight = np.array([None] * n, object)
        om = np.zeros((n, 3))
        dirw = {}                                     # (player, side) -> weight of the 'hand on top' grip
        events = []

        def mark(m, st, ow=None, fl=None):
            state[m], owner[m], flight[m] = st, ow, fl
        for i, p in enumerate(seg):
            prv, nxt = seg[i - 1] if i else None, seg[i + 1] if i + 1 < len(seg) else None
            if p['kind'] == 'hold':
                pid = p['player']
                bs = p['bounces']
                t0 = prv['t1'] if prv is not None and 't1' in prv and prv['kind'] != 'hold' else p['t0']
                a = None
                if prv is not None and prv.get('flight') is not None and prv['kind'] in ('pass', 'reb'):
                    f = prv['flight']
                    a = (f.t1, f.P1, prv['v1'], prv['T1'])
                end = None
                if nxt is not None and nxt.get('flight') is not None and nxt['player'] == pid and nxt['kind'] != 'reb':
                    f = nxt['flight']
                    end = (f.t0, f.P0, f.vel(f.t0), nxt['T0'])
                lo = t0
                for k, b in enumerate(bs + [None]):
                    hi = b.tp if b is not None else (end[0] if end else p['t1'] if nxt is not None else 1e9)
                    m = (t >= lo - 1e-9) & (t < hi - 1e-9)
                    side = b.s0 if b is not None else (bs[-1].s1 if bs else None)
                    z = (b.tp, b.P, b.vel_push, 0.16) if b is not None else end
                    if m.any():
                        X[m] = push_out(self.control(t[m], self.held(pid, side), a, z, k > 0 and b is not None, 0.0 if getattr(b, 'nat', False) else 0.6), self.caps(pid), margin=0.004, idx=np.where(m)[0], hand=0.03)
                        mark(m, 'controlled', pid)
                        touch[m] = side if (k and b is not None) else 'auto' + (side or '')
                        if not (k and b is not None):
                            self.grips.append((pid, lo, min(hi, t[-1] + 1 / self.fps), 'gather' if k else 'catch' if a is not None else 'start', 'dribble' if b is not None else nxt['kind'] if nxt is not None else 'end', side))
                    if b is not None:
                        f = (t >= b.tp - 1e-9) & (t < b.tc - 1e-9)
                        X[f] = b.pos(t[f])
                        mark(f & (t < b.tf), 'dribble_down', pid)
                        mark(f & (t >= b.tf), 'dribble_up', pid)
                        touch[f] = ''
                        if getattr(b, 'nat', False):      # the hand leaves a moderate backspin, the floor takes as much of it as it takes from the speed (thin shell: 1.5 dv / R)
                            i0 = int(b.tp * self.fps)
                            w0 = -np.cross(UP, self.frame(pid)[0][min(n - 1, i0)]) * 2 * np.pi * b.turns * (1 - 0.4 * self.run_w(pid)[min(n - 1, i0)])
                            om[f & (t < b.tf)], om[f & (t >= b.tf)] = w0, w0 + 1.5 * np.cross(UP, b.v1 - b.v2) / R
                        else:
                            om[f & (t < b.tf)] = np.cross(UP, b.v1) / R * 0.7
                            om[f & (t >= b.tf)] = np.cross(UP, b.v2) / R
                        far = float(np.linalg.norm(b.C - self.base_at(self.held(pid, b.s1), b.tc))) if getattr(b, 'nat', False) and k == len(bs) - 1 else 0.0
                        a = (b.tc, b.C, b.vel_catch, 0.14 + float(np.clip(0.35 * (far - 0.35), 0, 0.12)))      # a gather that brings the ball across the body takes longer: no swipe
                        lo = b.tc
                        events.append({'k': 'bounce', 't': round(b.tf, 4), 'who': pid, 'p': [round(float(x), 3) for x in b.F]})
                # contact phases of the live dribble belong to dribble_up / dribble_down (split at the top of the ball)
                for k, (b, c) in enumerate(zip(bs, bs[1:])):
                    m = np.where((t >= b.tc - 1e-9) & (t < c.tp - 1e-9))[0]
                    if len(m):
                        top = m[np.argmax(X[m, 2])]
                        state[m[m <= top]], state[m[m > top]] = 'dribble_up', 'dribble_down'
                        if c.tp - b.tc > 0.55:       # rested in the hand: a carry, not a dribble
                            self.rep['notes'].append(f'{pid}: hand contact of {c.tp - b.tc:.2f} s inside a dribble at {b.tc:.2f} s')
                if bs:
                    m = np.where((t < bs[0].tp - 1e-9) & (t >= max(t0, bs[0].tp - 0.12)))[0]
                    if len(m):
                        top = m[np.argmax(X[m, 2])]
                        state[m[m >= top]] = 'dribble_down'
                if a is not None and prv is not None and prv.get('flight') is not None and prv['kind'] in ('pass', 'reb'):
                    m = (t >= prv['flight'].t1 - 1e-9) & (t < prv['flight'].t1 + 0.15) & (owner == pid) & (state == 'controlled')
                    state[m] = 'reception'
                for b in bs:                     # a dribble moved far off the legs takes the hand with it
                    far = float(np.linalg.norm(b.shift))
                    if far > self.dw - 0.03:
                        self.wide.setdefault(pid, np.zeros(n))
                        m = np.abs(t - 0.5 * (b.tp + b.tc)) < 0.5 * (b.tc - b.tp) + 0.25
                        self.wide[pid][m] = np.maximum(self.wide[pid][m], far + 0.07)
                for s in 'LR':
                    w = np.zeros(n)
                    for b in bs:
                        if b.s0 == s:
                            w = np.maximum(w, smooth((t - (b.tp - 0.16)) / 0.12) * (t <= b.tp + 1e-9))
                        if b.s1 == s:
                            w = np.maximum(w, smooth(1 - (t - b.tc - 0.04) / 0.16) * (t >= b.tc - 1e-9))
                    if bs and bs[0].s0 == s and self.two and prv is None and bs[0].tp - t0 <= 0.45:
                        w[(t >= t0 - 1e-9) & (t <= bs[0].tp + 1e-9)] = 1
                    for b, c in zip(bs, bs[1:]):
                        if b.s1 == s and c.s0 == s and c.tp - b.tc < 0.36:
                            w[(t >= b.tc - 1e-9) & (t <= c.tp + 1e-9)] = 1
                    dirw[(pid, s)] = np.maximum(dirw.get((pid, s), np.zeros(n)), w)
                continue
            t0 = p['t0']
            m = (t >= t0 - 1e-9) & (t < p['t1'] - 1e-9)
            if p.get('handoff'):
                X[m] = p['pos'](t[m])
                h = 0.5 * (t0 + p['t1'])
                mark(m & (t < h), 'controlled', p['player'], 'pass')
                mark(m & (t >= h), 'reception', p['ev']['to'], 'pass')
                touch[m] = 'auto'
                continue
            X[m] = p['pos'](t[m])
            mark(m, {'pass': 'pass', 'reb': 'rebound'}.get(p['kind'], 'shot'), None, 'pass' if p['kind'] == 'pass' else 'layup' if p['kind'] == 'layup' else 'shot')
            f = p['flight']
            events.append({'k': 'release', 't': round(t0, 4), 'who': p['player'], 'what': p['kind']})
            axis = norm(np.cross(UP, f.vel(t0) * [1, 1, 0]))
            if p['kind'] == 'pass':
                om[m] = axis * 2 * np.pi * PS.SPIN_HZ.get(p['style'], -2.0)
                if f.tb is not None:
                    om[m & (t >= f.tb)] = np.cross(UP, f.vb) / R * 0.85
                    events.append({'k': 'bounce', 't': round(f.tb, 4), 'who': None, 'p': [round(float(x), 3) for x in f.F]})
                events.append({'k': 'catch', 't': round(p['t1'], 4), 'who': p['ev']['to']})
            elif p['kind'] == 'reb':
                om[m] = axis * 2 * np.pi * 1.2         # the backspin of the shot is topspin for a ball that comes back
                events[-1] = {'k': 'rim', 't': round(t0, 4), 'v': round(p['rim'][1], 2) if p.get('rim') else None}
                events.append({'k': 'catch', 't': round(p['t1'], 4), 'who': p['ev']['player']})
                state[(np.abs(t - t0) < 0.75 / self.fps) & m] = 'rim'
            elif p['kind'] != 'reb':
                om[m] = axis * 2 * np.pi * S.SPIN_HZ['glass' if f.kind == 'glass' else 'layup' if p['kind'] == 'layup' else 'shot']
                if f.tg is not None:
                    om[m & (t >= f.tg)] *= 0.3
                    g = np.abs(t - f.tg) < 0.75 / self.fps
                    state[g & m] = 'board'
                    events.append({'k': 'board', 't': round(f.tg, 4)})
                if p.get('after') is not None:
                    ta, xa, va, ev = p['after']
                    lim = nxt['t0'] if nxt is not None else 1e9
                    m = (t >= p['t1'] - 1e-9) & (t < lim - 1e-9)
                    X[m] = np.stack([np.interp(t[m], ta, xa[:, c]) for c in range(3)], 1)
                    V = np.stack([np.interp(t[m], ta, va[:, c]) for c in range(3)], 1)
                    mark(m, 'dead' if p['make'] else 'none', None)
                    if p['make']:
                        events.append({'k': 'make', 't': round(p['t1'], 4), 'who': p['player'], 'v': [round(float(x), 2) for x in f.vel(p['t1'])]})
                    else:
                        fl = m.copy()
                        fl[m] = t[m] < (ev[0][0] if ev else 0)
                        mark(fl, 'shot', None, 'shot')
                    hz = np.where(X[m][:, 2] < R + 0.02, 1.0, 0.0)[:, None]
                    dec = np.exp(-2.0 * (t[m] - p['t1']))[:, None]
                    om[m] = axis * 2 * np.pi * S.SPIN_HZ['shot'] * 0.6 * dec * (1 - hz) + np.cross(UP, V) / R * np.maximum(hz, 1 - dec)
                    for tt, k, v in ev:
                        g = (np.abs(t - tt) < 0.75 / self.fps) & m
                        if k in ('rim', 'board') and not p['make']:
                            state[g] = k
                        events.append({'k': k if not k.startswith('body') else 'body', 't': round(float(tt), 4), 'v': round(float(v), 2)})
        self.X, self.state, self.owner, self.touch, self.flight, self.om, self.dirw, self.events = X, state, owner, touch, flight, om, dirw, events
        return X

    # ------------------------------------------------------------------ hands onto the ball
    def lead(self, pid, fwd):
        """natural dribble: where the palm goes while the ball is away ('path', 'fly' per side) and how strongly the arm is led ('w'). After the push the hand keeps a
        part of its speed (follow-through), it is back at the height of the next touch when the ball arrives and already moves up with it"""
        n, t = self.n, self.T
        hip = self.A.players[pid].hips
        vb = np.gradient(gsm(hip, 0.08 * self.fps), axis=0) * self.fps * [1, 1, 0]
        out = {'w': np.zeros(n), 'pole': np.zeros(n), 'path': {s: np.zeros((n, 3)) for s in 'LR'}, 'fly': {s: np.zeros(n, bool) for s in 'LR'}}
        for d in self.live[pid]:
            a, z = d.bounces[0].tp, d.bounces[-1].tc
            g = next((g for g in self.grips if self.two and g[0] == pid and g[3:5] == ('start', 'dribble') and abs(g[2] - a) < 0.02 and a - g[1] <= 0.45), None)
            if g:                                        # he starts with the ball beside him: the hand lies on it from the first frame
                a = g[1] - 1.0
            out['w'] = np.maximum(out['w'], smooth((t - a + 0.25) / 0.15) * smooth((z + 0.30 - t) / 0.20))
            out['pole'] = np.maximum(out['pole'], smooth((t - a + 0.25) / 0.15) * smooth((z + (0.25 if self.two else 0.05) - t) / 0.20))      # the elbow is back where the gather of the file wants it when the ball comes up for the last time
            for b in d.bounces:
                if b.s0 != b.s1:
                    continue
                m = (t >= b.tp - 1e-9) & (t < b.tc - 1e-9)
                g0, g1 = (lerp_at(self.grip(pid, b.s0), x * self.fps) * HOLD for x in (b.tp, b.tc))
                v0, v1 = lerp_at(vb, b.tp * self.fps), lerp_at(vb, b.tc * self.fps)
                out['path'][b.s0][m] = hermite(b.P + g0, v0 + (b.vel_push - v0) * FOLLOW, b.C + g1, v1 + (b.vel_catch - v1) * MEET, b.tc - b.tp, t[m] - b.tp)
                out['fly'][b.s0] |= m
        return out

    def off_body(self, pid, u, on):
        """grip direction u (ball -> palm) turned until the back of the hand is out of the player's own trunk and head"""
        for _ in range(4):
            for name, a, b, rad in self.caps(pid):
                if name in ('trunk', 'head'):
                    p = self.X + u * (HOLD + 0.03)
                    g, q = seg_dist(p, a, b)
                    u = norm(p + norm(p - q) * (np.maximum(0, rad + 0.05 - g) * on)[:, None] - self.X)
        return u

    def keep_out(self, pid, s, raw, held):
        """moves a free forearm / hand out of the own trunk and head where the correction left it deeper than the file had it"""
        A, n = self.A, self.n
        caps = [c for c in self.caps(pid) if c[0] in ('trunk', 'head')]

        def gap(h):
            best, way = np.full(n, 9.0), np.zeros((n, 3))
            for p, r, f in ((0.5 * (h.el + h.wr), 0.045, 1.6), (0.2 * h.el + 0.8 * h.wr, 0.04, 1.2), (0.5 * (h.wr + h.tip), 0.03, 1.0), (h.tip, 0.02, 1.0)):
                for name, a, b, rad in caps:
                    d, q = seg_dist(p, a, b)
                    g = d - rad - r
                    m = g < best
                    best, way = np.where(m, g, best), np.where(m[:, None], norm(p - q) * f, way)
            return best, way
        g0 = np.minimum(gap(raw)[0], 0.0)
        for _ in range(3):
            h = hands(A, pid)[s]
            g, way = gap(h)
            need = np.maximum(0, g0 - g) * ~held
            if need.max() < 0.004:
                return
            amp = np.maximum(gsm(dilate(need, 3)[:, None], 1.5)[:, 0], need) * ~held
            if self.two and held.any():
                amp = amp * smooth(distance(held) / 8)                      # no jump into the grip or out of it; what is left the elbow does (motion/clearance.py)
            arm_ik(A, pid, s, h.palm + gsm(way, 1.5) * amp[:, None], h.n, (amp > 1e-4).astype(float), cw=np.zeros(n))

    def stretch(self, pid, s, gap, to):
        """an arm that is straight and still short of the ball: the shoulder goes with it, up to STRETCH, in and out within a quarter of a second"""
        p, I = self.A.players[pid], Rig.get(self.A.players[pid].rig).index
        P = Rig.get(p.rig).fk(p.q, p.hips, p.sc)
        c, u = P[:, I[f'clavicle.{s}']], P[:, I[f'upperarm.{s}']]
        need = np.where(gap > 0.004, 1.5 * gap + 0.006, 0)
        amp = np.maximum(gsm(dilate(need, 5)[:, None], 2.5)[:, 0], need)
        b = u - c
        way = norm(to - u)
        way = norm(gsm(norm(way - norm(b) * dot(way, norm(b))[:, None]), 2))
        turn = np.minimum(amp / np.maximum(np.linalg.norm(b, axis=1), 1e-6), STRETCH)
        j = I[f'clavicle.{s}']
        k = turn > 1e-4
        if not k.any():
            return False
        p.q[k, j] = qnorm(qmul(from_rotvec(norm(np.cross(norm(b), way)) * turn[:, None])[k], p.q[k, j]))
        self.rep.setdefault('shoulder_goes_with_it_deg', {})[f'{pid}.{s}'] = round(float(np.degrees(turn.max())), 1)
        return True

    def settle(self, pid, s, on, n_to):
        """a ball that is held: the elbow swings about the line shoulder - wrist to where the forearm lies in the plane of the palm (least bend of the
        wrist), outside of the own trunk and under the shoulder. Palm and ball do not move."""
        if not on.any():
            return
        A, n = self.A, self.n
        h, ang = hands(A, pid)[s], np.radians(np.arange(-70, 71, 10))
        nt, line, caps = norm(n_to), norm(h.wr - h.sh), [c for c in self.caps(pid) if c[0] in ('trunk', 'head')]
        out, up = self.frame(pid)[1] * (1 if s == 'R' else -1), self.X[:, 2] - h.sh[:, 2]
        rad, cost, el = next(c[3] for c in self.caps(pid) if c[0] == 'forearm' + s), np.zeros((n, len(ang))), []
        for j, a in enumerate(ang):
            e = h.sh + qrot(from_rotvec(line * a), h.el - h.sh)
            bend = np.degrees(np.arcsin(np.clip(dot(norm(h.wr - e), nt), -1, 1))) + 14.0        # the hand of the rig leans 14 deg away from its palm
            cost[:, j] = (bend / 25.0)**2 + 0.25 * a * a + 30 * np.maximum(0, e[:, 2] - h.sh[:, 2] + 0.06)**2 + (np.maximum(0, -0.09 - dot(e - h.sh, out)) / 0.05)**2
            for part, c0, c1, r in caps:
                for u in ((0.0, 0.5) if part == 'trunk' else (0.0,)):
                    cost[:, j] += (np.maximum(0, r + rad + 0.01 - seg_dist(e + (h.wr - e) * u, c0, c1)[0]) / 0.02)**2
            el.append(e)
        k = np.exp(-2.0 * (cost - cost.min(1, keepdims=True)))
        turn = (k * ang).sum(1) / k.sum(1)
        i, t = np.where(on)[0], np.arange(n)
        j = np.clip(np.searchsorted(i, t), 0, len(i) - 1)
        a = gsm(turn[np.where(np.abs(t - i[j]) <= np.abs(t - i[np.maximum(j - 1, 0)]), i[j], i[np.maximum(j - 1, 0)])][:, None], 5.0)[:, 0]
        e = h.sh + qrot(from_rotvec(line * a[:, None]), h.el - h.sh)
        way = smooth(1 - distance(on) / (0.30 * self.fps)) * gsm(1 - smooth((up - 0.25) / 0.20)[:, None], 3.0)[:, 0] * self.hold_elbow      # over the head a bent wrist is right
        arm_ik(A, pid, s, h.palm, n_to, way, cw=way, pole_to=norm(e - h.sh), pole_w=way, ease=EASE)

    def clear_fingers(self, pid, s, held):
        """fingers of a hand on the ball that would go through the own face or chest turn about the palm normal (palm and ball do not
        move): smallest turn that clears them, one direction per spell, smooth in time"""
        A, n = self.A, self.n
        h = hands(A, pid)[s]
        caps = [c for c in self.caps(pid) if c[0] in ('trunk', 'head')]
        rad = next(c[3] for c in self.caps(pid) if c[0] == 'hand' + s)
        ang = np.radians(np.arange(-70, 71, 10))
        gap, bend = np.full((n, len(ang)), 9.0), np.zeros((n, len(ang)))
        for j, a in enumerate(ang):
            t = from_rotvec(h.n * a)
            w, f = h.palm + qrot(t, h.wr - h.palm), h.palm + qrot(t, h.tip - h.palm)
            bend[:, j] = np.arccos(np.clip(dot(norm(f - w), norm(w - h.el)), -1, 1))
            for u in np.linspace(0, 1, 6):
                for _, c0, c1, r in caps:
                    gap[:, j] = np.minimum(gap[:, j], seg_dist(w + (f - w) * u, c0, c1)[0] - r - rad)
        mid = len(ang) // 2
        need = held & (gap[:, mid] < 0.0)
        if not need.any():
            return 0.0
        cost = 100 * np.maximum(0, 0.012 - gap) + 0.5 * ang**2 + 3 * np.maximum(0, bend - np.maximum(1.0, bend[:, mid:mid + 1]))**2
        turn = np.zeros(n)
        for a, z in spells(dilate(need, 5)):
            best = min(((cost[a:z][:, m].min(1).sum(), ang[m][cost[a:z][:, m].argmin(1)]) for m in (ang >= 0, ang <= 0)), key=lambda q: q[0])
            turn[a:z] = best[1]
        up, dn = (gsm(dilate(np.maximum(0, x), 6)[:, None], 2.5)[:, 0] for x in (turn, -turn))      # full turn while it is needed
        turn = up - dn
        turn[np.abs(turn) < np.radians(0.5)] = 0
        roll_hand(A, pid, s, turn)
        return float(np.degrees(np.abs(turn).max()))

    def two_hands(self, pid, h):
        """the ball in both hands, for every hold of this player: which hands are on it, the grip (ball -> palm), where the elbows point, and the ways of the hands before and after.
        The palms lie beside the ball and a little behind it, turned until the forearms run along the hands; the second hand of a gather has time to arrive; before a catch both hands
        wait where the ball will come; after a pass both arms follow it. {'pole_w': (n,), 'w', 'on', 'off', 'path', 'go': per side, 'u', 'pole', 'n': (n, 3) per side}"""
        n, t, X, f = self.n, self.T, self.X, self.fps
        spells_ = [g for g in self.grips if g[0] == pid and g[2] - g[1] > (0.45 if g[3:5] == ('start', 'dribble') else 0.05)]
        if not spells_:
            return None
        fwd, _ = self.frame(pid)
        mid = 0.5 * (h['L'].sh + h['R'].sh)
        b = norm(gsm(norm(fwd * (1 - TOBALL) + norm((X - mid) * [1, 1, 0]) * TOBALL), 4))                       # the way from the body to the ball
        rt = np.stack([b[:, 1], -b[:, 0], np.zeros(n)], 1)
        high = gsm(smooth((X[:, 2] - mid[:, 2] + 0.02) / 0.30)[:, None], 3)
        o = {'pole_w': np.zeros(n), 'u': {}, 'pole': {}, 'n': {}, 'w': {s: np.zeros(n) for s in 'LR'}, **{k: {s: np.zeros(n, bool) for s in 'LR'} for k in ('on', 'off', 'go')}, 'path': {s: np.zeros((n, 3)) for s in 'LR'}}
        size = {}
        for s, sg in (('L', -1.0), ('R', 1.0)):
            g, out = h[s], rt * sg
            size[s] = [float(np.linalg.norm(x[0])) for x in (g.el - g.sh, g.wr - g.el)] + [float(dot(g.palm - g.wr, g.ax)[0])]
            l1, l2, lp = size[s]
            p0, p1 = (-UP * k[0] + out * k[1] + b * k[2] for k in HOLD_ELBOW)
            o['pole'][s] = pole = norm(p0 * (1 - high) + p1 * high)
            u = norm(out - b * GRIP[0] - UP * GRIP[1])
            for _ in range(5):
                ax = b
                for _ in range(3):                                           # two bones to the wrist of this grip
                    W = X + u * HOLD - ax * lp
                    d = W - g.sh
                    L = np.clip(np.linalg.norm(d, axis=1), abs(l1 - l2) + 0.02, (l1 + l2) * 0.995)
                    e = norm(d)
                    a = (l1**2 - l2**2 + L**2) / (2 * L)
                    E = g.sh + e * a[:, None] + norm(pole - e * dot(pole, e)[:, None]) * np.sqrt(np.maximum(0, l1**2 - a**2))[:, None]
                    fo = norm(W - E)
                    ax = norm(fo - u * dot(fo, u)[:, None])
                u = norm(u - fo * (dot(fo, u) + np.sin(np.radians(LEAN)))[:, None])
                u = norm(u - b * np.maximum(0, dot(u, b) + GRIP[3])[:, None])               # never in front of the ball
                c = np.maximum(dot(u, out), GRIP[2])
                r = u - out * dot(u, out)[:, None]
                u = out * c[:, None] + norm(r) * np.sqrt(np.maximum(0, 1 - c**2))[:, None]
            u = norm(gsm(u, 5))
            for g in spells_:                                                # for the push of a pass the palms come behind the ball
                if g[4] == 'pass':
                    u = norm(u - b * (PUSH * smooth((t - g[2] + 0.17) / 0.15) * (t < g[2] + 0.1))[:, None])
            o['u'][s] = u
            o['n'][s] = -o['u'][s]
        for _, a, z, kin, kout, first in spells_:
            i0, i1 = int(np.ceil(a * f - 1e-6)), min(n, int(np.ceil(z * f - 1e-6)))
            if i1 - i0 < 4:
                continue
            k = np.arange(i0, i1)
            w = np.ones(len(k))
            if kout in ('shot', 'layup'):                                    # the shot has its own hands
                w = smooth((z - t[k] - 0.10) / 0.30)
            elif kout == 'dribble':
                w = smooth((z - t[k] - 0.04) / 0.16)
            rise = smooth((t[k] - a) / 0.20) if kin == 'gather' else 1.0      # the hand of the dribble turns from the top of the ball to its side, the other one takes it as it will hold it
            for s in 'LR':
                o['w'][s][k] = np.maximum(o['w'][s][k], w * (rise if s == first else 1.0))
            w = w * rise
            o['pole_w'] = np.maximum(o['pole_w'], np.where((t >= a) & (t < z), np.interp(t, t[k], w), 0))
            for s in 'LR':
                tgt = X + o['u'][s] * HOLD
                start = i0
                if kin == 'gather' and s != first:                           # the other hand sets out before the ball is up and arrives without a jerk
                    lead = 9
                    calm = np.linalg.norm(np.gradient(X - mid, axis=0), axis=1) * f          # it joins a ball that is not shooting up any more
                    start = next((j for j in range(i0 + 5, i0 + 15) if calm[min(j, n - 1)] < 4.0 and 1.5 * f * np.linalg.norm(h[s].palm[max(0, i0 - lead)] - tgt[min(j, n - 1)]) / (j - i0 + lead) < 4.2), i0 + 15)
                    start = min(start, i1 - 1)
                    q0, q = max(0, i0 - lead), np.arange(max(0, i0 - lead), start)
                    v0, v1 = h[s].palm[q0] - h[s].palm[max(0, q0 - 1)], tgt[min(start + 1, n - 1)] - tgt[start]
                    x = ((q - q0) / max(1, start - q0))[:, None]
                    o['path'][s][q] = hermite(h[s].palm[q0], v0, tgt[start], v1 * 0.8, start - q0, q - q0) + o['u'][s][start] * (0.05 * 16 * x**2 * (1 - x)**2)      # opens round the ball
                    o['go'][s][q], o['off'][s][i0:start] = True, True
                if kin == 'catch':                                           # both hands wait for it where it will come
                    q = np.arange(max(0, i0 - int(0.36 * f)), i0)
                    m = smooth(1 - ((i0 - q) / f - 0.09) / 0.26)
                    x = np.clip((i0 - q) / 9.0, 0, 1)                         # they reach for it and already come back with it when it arrives
                    give = 0.6 * np.linalg.norm(X[min(i0 + 1, n - 1)] - X[i0]) * 9.0 * x * (1 - x)**2
                    way = norm(X[i0 - 1] - X[i0])
                    hold = X[i0] + o['u'][s][i0] * HOLD + (h[s].sh[q] - h[s].sh[i0]) * [1, 1, 0]
                    o['path'][s][q] = h[s].palm[q] * (1 - m)[:, None] + (hold + way * give[:, None] + rt[q] * ((0.045 * smooth((i0 - q) / 9.0)) * (1 if s == 'R' else -1))[:, None]) * m[:, None]
                    o['go'][s][q] = True
                    o['pole_w'][q] = np.maximum(o['pole_w'][q], m)
                    for c in ('u', 'n', 'pole'):
                        o[c][s][q] = o[c][s][i0]
                if kout == 'dribble' and s != first:
                    o['off'][s][max(i0, i1 - 6):i1] = True
                else:
                    o['on'][s][max(start, i0):i1] = w[max(start, i0) - i0:] > (0.02 if kout not in ('shot', 'layup') else 0.55)
            if kout == 'pass' and i1 < n - 2:
                v = (X[i1] - X[i1 - 1]) * f
                way, q = norm(v), np.arange(i1, min(n, i1 + int(round(FOLLOWS[0] * f))))
                for s, sg in (('L', -1.0), ('R', 1.0)):
                    P0 = X[i1 - 1] + o['u'][s][i1 - 1] * HOLD
                    aim = P0 + way * 0.6 + rt[i1] * sg * 0.03
                    S = h[s].sh[q]
                    F = S + norm(aim - h[s].sh[i1]) * (sum(size[s]) * FOLLOWS[1])
                    D = np.linalg.norm(F[0] - P0)
                    T = float(np.clip(3 * D / max(1.0, 0.8 * np.linalg.norm(v)), 0.08, 0.18))
                    x = np.clip((q - i1 + 1) / f / T, 0, 1)[:, None]
                    o['path'][s][q] = P0 + (F - P0) * (1 - (1 - x)**3)
                    o['go'][s][q] = True
                    e = smooth((q - i1 + 1) / 6.0)[:, None]
                    o['n'][s][q] = norm(-o['u'][s][i1 - 1] * (1 - e) + norm(way * 0.45 - UP * 0.70 + rt[q] * sg * 0.45) * e)
                    o['pole'][s][q] = norm(o['pole'][s][i1 - 1] * (1 - e) + norm(rt[q] * sg * 0.75 - UP * 0.65) * e)
                o['pole_w'][q] = 1.0
                j = np.arange(q[-1] + 1, min(n, q[-1] + 1 + 15))
                o['pole_w'][j] = np.maximum(o['pole_w'][j], smooth(1 - (j - q[-1]) / 15.0))
                for s in 'LR':
                    o['pole'][s][j] = o['pole'][s][q[-1]]
                    o['n'][s][j] = o['n'][s][q[-1]]
        o['pole_w'] = gsm(o['pole_w'][:, None], 1.5)[:, 0]
        return o

    def fit_arms(self):
        n, X = self.n, self.X
        A = self.A
        stat = {'palm_move_max': 0.0, 'wrist_move_max': 0.0, 'over_limit_frames': 0, 'out_of_reach_frames': 0}
        contact_all = {s: np.zeros(n, bool) for s in 'LR'}
        for pid in sorted({o for o in self.owner if o}):
            own = self.owner == pid
            h = dict(self.hand(pid))
            fwd = self.frame(pid)[0]
            ctl = own & (self.touch != '')
            near = {s: np.linalg.norm(h[s].palm - X, axis=1) - R for s in 'LR'}
            best = np.where(near['L'] < near['R'], 'L', 'R')
            led = self.lead(pid, fwd) if self.live.get(pid) else None
            two = self.two_hands(pid, h) if self.two and self.rhythm_mode != 'authored' else None
            for s in 'LR':
                desig = np.array([(tc == s) or tc == 'auto' + s for tc in self.touch])
                auto = np.array([tc.startswith('auto') for tc in self.touch])
                on = ctl & (np.where(auto, near[s] < 0.085, False) | (desig & ~auto) | (auto & (best == s) & (near[s] < 0.30)) | (desig & auto & (near[s] < 0.16)))
                # no contact flicker: close holes and drop blips shorter than 5 frames
                on = _debounce(on, 5) & ctl
                if two is not None:
                    on = (on | two['on'][s]) & ~two['off'][s] & ctl
                if not on.any():
                    continue
                k = depop(A, pid, s, ~on)        # jumps of the baked arm while it does not hold the ball
                if k:
                    self.rep.setdefault('arm_jumps_spread', {})[f'{pid}.{s}'] = k
                    h[s] = hands(A, pid)[s]
                w = self.dirw.get((pid, s), np.zeros(n))[:, None]
                u0 = norm(h[s].palm - X)
                u = norm(u0 * (1 - w) + self.grip(pid, s) * w)
                if two is not None:
                    g = two['w'][s][:, None]
                    u = norm(u * (1 - g) + two['u'][s] * g)
                u = self.off_body(pid, u, on)
                for a, z in spells(on):          # the grip does not skid around the ball from frame to frame
                    if z - a > 4:
                        u[a:z] = norm(smooth_run(u[a:z], 3.0))
                for a, z in spells(on):          # a catch starts with the palm beside or ahead of the arriving ball, not well behind it
                    if a and self.owner[a - 1] is None:
                        way, k = norm(X[a] - X[a - 1]), np.arange(a, min(z, a + 12))
                        u[k] = norm(u[k] + way * (np.maximum(0, -0.3 - dot(u[k], way)) * smooth(1 - (k - a) / 12))[:, None])
                u = self.off_body(pid, u, on)
                tgt = X + u * HOLD
                d = np.where(on[:, None], tgt - h[s].palm, 0)
                L = np.linalg.norm(d, axis=1)
                lim = np.where(w[:, 0] > 0.3, np.maximum(self.dw, self.wide.get(pid, 0)), np.maximum(self.wrist, 0.0) * 1.25)
                if led is not None:
                    lim = np.maximum(lim, 0.80 * led['w'])
                if two is not None:
                    lim = np.maximum(lim, np.where(two['w'][s] > 0, 0.60, 0))
                over = on & (L > lim)
                for i in np.where(over)[0]:
                    self.rep.setdefault('over', []).append([round(i / self.fps, 3), pid, s, self.state[i], round(float(L[i]), 3), round(float(w[i, 0]), 2)])
                stat['over_limit_frames'] += int(over.sum())
                d = d * np.minimum(1, lim / np.maximum(L, 1e-9))[:, None]
                stat['palm_move_max'] = max(stat['palm_move_max'], float(np.linalg.norm(d, axis=1).max()))
                go = two['go'][s] & ~on if two is not None else np.zeros(n, bool)
                if go.any():
                    d[go] = two['path'][s][go] - h[s].palm[go]
                d = fill(d, on | go, self.fps, give=0.7)
                if led is not None:                             # between two touches the hand goes on: it follows the ball down, waits and comes up to meet it
                    m = led['fly'][s] & ~go
                    d[m] = led['path'][s][m] - h[s].palm[m]
                # the palm faces the ball: during the contact, in the short flights of a dribble and 0.2 s around both
                near_on = closing(on | go, int(0.42 * self.fps))
                far = distance(near_on)
                cw = smooth(1 - far / (0.20 * self.fps))
                n_to = np.where(on[:, None], -u, X - (h[s].palm + d))
                po = {}
                if two is not None:                             # the hands that wait for a pass or follow one face where they work, not a ball that is far away
                    m = go | (~on & (two['pole_w'] > 0))
                    n_to[m] = two['n'][s][m]
                if led is not None:
                    rt, busy = self.frame(pid)[1], (on & (w[:, 0] > 0.3)) | led['fly'][s]
                    po = dict(pole_to=-fwd * ELBOW[0] - UP * ELBOW[1] + rt * (ELBOW[2] * (1 if s == 'R' else -1)), pole_w=smooth(1 - distance(busy) / (0.25 * self.fps)) * led['pole'] if busy.any() else np.zeros(n))
                if two is not None:
                    g = two['pole_w'][:, None]
                    po = dict(pole_to=norm(po['pole_to']) * (1 - g) + two['pole'][s] * g if po else two['pole'][s], pole_w=np.maximum(po['pole_w'], g[:, 0]) if po else g[:, 0])
                r = arm_ik(A, pid, s, h[s].palm + d, n_to, (np.abs(d).sum(1) > 1e-5).astype(float), cw=cw, ease=0.0 if self.rhythm_mode == 'authored' else EASE, **po)
                if self.two and (r['gap'][on] > 0.004).any() and self.stretch(pid, s, r['gap'] * on, h[s].palm + d):
                    r = arm_ik(A, pid, s, h[s].palm + d, n_to, (np.abs(d).sum(1) > 1e-5).astype(float), cw=cw, ease=0.0 if self.rhythm_mode == 'authored' else EASE, **po)
                if self.hold_elbow:
                    self.settle(pid, s, on & (w[:, 0] < 0.3), n_to)
                stat['wrist_move_max'] = max(stat['wrist_move_max'], float(r['disp'].max()))
                far = on & (r['gap'] > 0.02)                     # the arm is already straight: the body has to come down / closer
                stat['out_of_reach_frames'] += int(far.sum())
                for i in np.where(far)[0]:
                    self.rep.setdefault('reach', []).append([round(i / self.fps, 3), pid, s, self.state[i], round(float(r['gap'][i]), 3)])
                wc = gsm(on.astype(float)[:, None], 1.5)[:, 0]
                curl_fingers(A, pid, s, X, np.where(wc > 0.02, wc, 0))
                contact_all[s] |= on
            refresh_arm_morphs(A, pid)
        # a hand that waits for the ball or has just let it go stays outside it (opens around the ball)
        opened = 0.0
        for pid in sorted({o for o in self.owner if o}):
            h = hands(A, pid)
            for s in 'LR':
                v = h[s].palm - X
                L = np.linalg.norm(v, axis=1)
                need = np.maximum(0, HOLD - 0.001 - L) * (L < 0.4)
                if need.max() < 0.003:
                    continue
                amp = np.maximum(gsm(dilate(need, 3)[:, None], 1.3)[:, 0], need)
                amp[contact_all[s] & (self.owner == pid) & (need < 0.003)] = 0
                opened = max(opened, float(need.max()))
                arm_ik(A, pid, s, h[s].palm + norm(v) * amp[:, None], h[s].n, (amp > 1e-4).astype(float), cw=np.zeros(n))
            for s in 'LR':                      # nor does the ball cross the forearm of a hand that is not holding it
                free = ~(contact_all[s] & (self.owner == pid))
                late = smooth((distance(~free) - 1) / 6) if self.two and (~free).any() else 1.0              # a hand that arrives or leaves is beside the ball by itself
                for _ in range(2):
                    need, way = np.zeros(n), np.zeros((n, 3))
                    for name, a, b, rad in capsules(A, pid):
                        if name in ('forearm' + s, 'hand' + s):
                            g, q = seg_dist(X, a, b)
                            x = np.maximum(0, rad + R + 0.005 - g) * free * (late if name[0] == 'h' else 1.0)
                            m = x > need
                            need, way = np.where(m, x, need), np.where(m[:, None], norm(q - X), way)
                    if need.max() < 0.01:
                        break
                    amp = np.maximum(gsm(dilate(need, 3)[:, None], 1.5)[:, 0], need) * free
                    arm_ik(A, pid, s, hands(A, pid)[s].palm + norm(gsm(way, 1.5)) * amp[:, None] * 1.4, h[s].n, (amp > 1e-4).astype(float), cw=np.zeros(n))
            refresh_arm_morphs(A, pid)
        for pid in sorted({o for o in self.owner if o}):
            for s in 'LR':
                held = contact_all[s] & (self.owner == pid)
                h0 = hands(A, pid)[s]
                if depop(A, pid, s, ~held, lim=7.0):         # whatever jump is left: spread, palm back on the ball
                    arm_ik(A, pid, s, h0.palm, h0.n, held.astype(float), cw=np.zeros(n))
                self.keep_out(pid, s, self.hand(pid)[s], held)
                a = max(self.clear_fingers(pid, s, held), self.clear_fingers(pid, s, held))
                if a:
                    self.rep.setdefault('fingers_turned_deg', {})[f'{pid}.{s}'] = round(a, 1)
            self.wrists(pid)
            refresh_arm_morphs(A, pid)
        stat['palm_opened_max'] = opened
        self.H.clear(); self.C.clear()
        self.contact = np.array([('L' if a else '') + ('R' if b else '') for a, b in zip(contact_all['L'], contact_all['R'])], object)
        self.rep['arms'] = {k: round(v, 3) if isinstance(v, float) else v for k, v in stat.items()}

    def wrists(self, pid):
        """the wrist of a dribbling hand goes with the push (it bends 30 degrees after the ball has left), comes back while the ball is away and opens a little to receive it.
        On the ball the grip decides, so the palm never leaves it"""
        q, I, t = self.A.players[pid].q, Rig.get(self.A.players[pid].rig).index, self.T
        for d in self.live.get(pid, []):
            for b, c in zip(d.bounces, d.bounces[1:] + [None]):
                T = b.tc - b.tp
                a = np.radians(WRIST[0]) * smooth((t - b.tp + 0.012) / 0.075) * smooth(1 - (t - b.tp - 0.085) / max(0.08, T - 0.16))
                o = -np.radians(WRIST[1]) * smooth((t - b.tc + 0.13) / 0.07) * smooth((b.tc - t) / 0.05)
                for s, w in ((b.s0, a), (b.s1, o)):
                    k = np.where(np.abs(w) > 1e-4)[0]
                    if not len(k):
                        continue
                    h = hands(self.A, pid)[s]
                    turn = from_rotvec(norm(np.cross(h.ax, h.n))[k] * w[k][:, None])
                    for nm in ('hand', 'fingers1', 'fingers2', 'thumb'):
                        j = I[f'{nm}.{s}']
                        q[k, j] = qnorm(qmul(turn, q[k, j]))

    def clear_others(self):
        """hands and forearms of the players who do not have the ball stay off it: a defender's hand comes close, never through it"""
        A, X, moved = self.A, self.X, {}
        for pid in A.players:
            near = np.linalg.norm(A.players[pid].hips[:, :2] - X[:, :2], axis=1) < 1.25
            mine = self.owner == pid
            away = smooth((distance(mine) - 1) / 5) if mine.any() else np.ones(self.n)              # the hands that have just let it go or are about to catch it are where they belong
            free = near & (away > 0.5)
            if not free.any():
                continue
            for s in 'LR':
                for _ in range(3):
                    need, way = np.zeros(self.n), np.zeros((self.n, 3))
                    for name, a, b, rad in capsules(A, pid):
                        if name in ('forearm' + s, 'hand' + s, 'upperarm' + s):
                            g, q = seg_dist(X, a, b)
                            x = np.maximum(0, rad + R + 0.012 - g) * free
                            m = x > need
                            need, way = np.where(m, x, need), np.where(m[:, None], norm(q - X), way)
                    if need.max() < 0.008:
                        break
                    moved[f'{pid}.{s}'] = max(moved.get(f'{pid}.{s}', 0.0), float(need.max()))
                    amp = np.maximum(gsm(dilate(need, 5)[:, None], 2.5)[:, 0], need) * away
                    h = hands(A, pid)[s]
                    arm_ik(A, pid, s, h.palm + norm(gsm(way, 2.5)) * amp[:, None] * 1.5, h.n, smooth(amp / 0.01), cw=np.zeros(self.n))
            refresh_arm_morphs(A, pid)
        if moved:
            self.rep['hands_off_the_ball'] = {k: round(v, 3) for k, v in moved.items()}

    def spin(self):
        """ball orientation: spin set by the release / the floor, carried by the holder's turning while held"""
        om = self.om.copy()
        ctl = self.touch != ''
        for pid in {o for o in self.owner if o}:
            f = self.frame(pid)[0] if pid in self.F else chest_frame(self.A, pid)[0]
            yaw = np.unwrap(np.arctan2(f[:, 1], f[:, 0]))
            m = ctl & (self.owner == pid)
            om[m] = UP * (np.gradient(yaw) * self.fps)[m][:, None]
            if self.live.get(pid):                     # in the hand of a live dribble the ball turns with that hand: no sliding under the palm
                q, I = self.A.players[pid].q, Rig.get(self.A.players[pid].rig).index
                w = {}
                for s in 'LR':
                    h = q[:, I[f'hand.{s}']]
                    w[s] = gsm(np.concatenate([rotvec(qmul(h[1:], qconj(h[:-1]))) * self.fps, np.zeros((1, 3))]), 0.8)
                    w[s] = w[s] * np.minimum(1, 8.0 / np.maximum(np.linalg.norm(w[s], axis=1), 1e-9))[:, None]
                for s in 'LR':
                    k = m & (self.contact == s)
                    om[k] = w[s][k]
        k = np.where(ctl)[0]
        sm = gsm(om, 1.5)
        om[k] = sm[k]
        q = np.zeros((self.n, 4))
        q[0] = [0, 0, 0, 1]
        st = from_rotvec(om / self.fps)
        for i in range(1, self.n):
            q[i] = qnorm(qmul(st[i - 1], q[i - 1]))
        return q

    def run(self):
        self.build()
        if self.arms:
            self.fit_arms()
            self.clear_others()
        else:
            self.contact = np.array([x.replace('auto', '') for x in self.touch], object)
        A = self.A
        b = A.ball
        b.pos = self.X
        b.spin = self.spin()
        b.holder_rle = rle(list(self.owner))
        b.flight_rle = rle(list(self.flight))
        b.state_rle = rle(list(self.state))
        A.engine = (A.engine or '') + '+ball2'
        net = next((e for e in self.events if e['k'] == 'make'), None)
        A.extra = {**(A.extra or {}), 'ball': {'version': 1, 'touch': rle(list(self.contact)), 'events': self.events, 'retimed': self.rep['retimed'],
                                               **({'net': {'t': net['t'], 'v': net['v']}} if net else {})}}
        bad = ST.check([ST.state_at(b.state_rle, f) for f in range(self.n)], list(self.owner))
        self.rep['state_errors'] = bad
        return A


def _debounce(x, k):
    x = x.copy()
    for val in (False, True):       # fill short holes first, then remove short blips
        i = 0
        while i < len(x):
            j = i
            while j < len(x) and x[j] == x[i]:
                j += 1
            if x[i] == val and j - i < k and i > 0 and j < len(x):
                x[i:j] = not val
            i = j
    return x


def refit(anim, play, **kw):
    """refit of a clip; a pick-up at the authored end of a dribble that turns out to be a travel (solved feet) is tried again with
    the pick-up of the baked motion. anim: path or Anim (copied by the caller). Returns the Refit (r.A, r.rep)"""
    from gev2.ball import validate as V
    r = Refit(Anim.load(anim), play, rhythm=kw.pop('rhythm', 'natural'), **kw)
    r.run()
    if r.rhythm_mode not in ('authored', 'natural'):
        return r

    def score(q):
        v = V.validate(q.A, play)
        return v['errors'], v
    n0, v = score(r)
    bad = {(d['player'], round(d['window'][0], 2)) for f in v['findings'] if f['code'] == 'TRAVEL' and f['level'] == 'ERROR'
           for d in r.rep['dribbles'] if d['player'] == f['who'] and d['window'][0] < f['t'] <= d['window'][1] + 0.05}
    if bad:
        r2 = Refit(Anim.load(anim), play, rhythm={k: 'file' for k in bad}, **kw)
        r2.run()
        if score(r2)[0] < n0:
            r2.rep['notes'].append('pick-up of the baked motion kept (the authored end of the dribble would be a travel): ' + ', '.join(f'{p} {t}' for p, t in sorted(bad)))
            return r2
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--play', required=True); ap.add_argument('--anim', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--one-grip', action='store_true', help='the clamp of V2 for a ball in both hands instead of the grip of `two_hands`')
    ap.add_argument('--report'); ap.add_argument('--wrist', type=float, default=0.08); ap.add_argument('--dribble-wrist', type=float, default=0.14)
    ap.add_argument('--rhythm', choices=['file', 'authored', 'natural'], default='natural'); ap.add_argument('--keep-arms', action='store_true')
    ap.add_argument('--hold-elbow', type=float, default=0.0, help='0..1, experimental: the elbows of a held ball swing to where the wrist bends least. Off: motion/clearance.py still pushes such arms off the trunk and the palms off the ball')
    a = ap.parse_args()
    play = json.load(open(a.play))
    r = refit(a.anim, play, wrist=a.wrist, dribble_wrist=a.dribble_wrist, arms=not a.keep_arms, rhythm=a.rhythm, hold_elbow=a.hold_elbow, two=not a.one_grip)
    A = r.A
    A.save(a.out)
    if a.report:
        json.dump(r.rep, open(a.report, 'w'), indent=1, default=float)
    print(f"refit {A.play}: arms {r.rep['arms'] if 'arms' in r.rep else 'kept'} | impossible {len(r.rep['impossible'])} | retimed {len(r.rep['retimed'])} | state errors {len(r.rep['state_errors'])} -> {a.out}")


if __name__ == '__main__':
    main()
