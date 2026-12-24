#!/usr/bin/env python3
"""BALL / PHYSICAL CONSISTENCY VALIDATOR for any `e2a.anim/v1` file (old or new engines): deterministic, same numbers for all.

  python3 tools/gev2/ball/validate.py x.anim.json [--play P.json] [--json out.json] [--quiet]      exit 1 when there is an ERROR

Verdicts ERROR / WARN / OK, every finding with time, player and number. Codes:
  GRAVITY       free flight (no hand, floor, iron, glass, net or body on the ball): vertical acceleration of the fitted arc must be
                -9.81 +-0.5 (WARN to 1.5), horizontal below 2.5 (air drag; WARN), above 6 ERROR; residual of the arc < 1 cm (WARN), 2.5 cm ERROR
  FROZEN        ball standing still in the air with no hand on it                    TELEPORT      impossible step or speed change
  PENETRATION   ball into floor / ring / board / bodies (2 cm slack bodies, 1 cm the rest)
  HAND_CONTACT  controlled ball away from the palm (> 3.5 cm WARN, > 7 cm ERROR, 3 frames or more)
  RELEASE CATCH palm to ball at the start / end of a flight (> 5 cm WARN, > 10 cm ERROR)   SNAP  speed jump at a release
  RHYTHM        dribble period 0.30-1.10 s, hand contact share      RESTITUTION   0.70-0.86 OK, 0.60-0.95 WARN, else ERROR
  BOUNCE_ON_AIR the ball turns up without a floor                   BOUNCE_HEIGHT a loose ball that bounces higher than before
  DOUBLE_DRIBBLE CARRY TRAVEL (tools/lab/ball/fiba_travel.py, solved feet)
  HOOP          a make crosses the ring plane from above, inside the iron, at a sane entry angle
  STATE         one state per frame, owner rules, legal transitions, entry conditions        EVENT  passer / receiver / times of the play
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')))      # tools/: these modules are the package gev2.ball (tools/lab has its own `common` and `states`)
from gev2.ball import states as ST  # noqa: E402
from gev2.ball.common import G, NET_L, R, RIM, ROOT, Anim, board_gap, capsules, hands, qconj, qmul, ring_gap, rotvec, seg_dist  # noqa: E402
from gev2.ball.dribble import detect_floors  # noqa: E402

sys.path.insert(0, os.path.join(ROOT, 'tools', 'lab', 'ball'))
import fiba_travel as FT  # noqa: E402

TOL = dict(g_ok=0.5, g_warn=1.5, h_ok=2.5, h_warn=6.0, res_ok=0.010, res_warn=0.025, hand=0.035, hand_err=0.07, touch=0.045, rel=0.05, rel_err=0.10, body=0.02, body_err=0.05, solid=0.010, solid_err=0.025,
           step=0.40, dv_free=8.0, dv_hand=13.0, snap=5.5, snap_err=9.0, sync=0.05)


def runs(m):
    d = np.diff(np.concatenate([[0], np.asarray(m, int), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


class Judge:
    def __init__(self, A, play=None):
        self.A, self.play, self.fps, self.n, self.X = A, play, A.fps, A.n, A.ball.pos
        self.out, self.m = [], {}
        self._h = {}
        self.G = {}
        self.dt = 1.0 / A.fps

    def H(self, pid):
        if pid not in self._h:
            self._h[pid] = hands(self.A, pid)
        return self._h[pid]

    def add(self, code, level, f, info, who=None, value=None, f1=None):
        r = {'code': code, 'level': level, 't': round(float(f) / self.fps, 3), 'info': info}
        if who:
            r['who'] = who
        if value is not None:
            r['value'] = round(float(value), 3)
        if f1 is not None:
            r['t1'] = round(float(f1) / self.fps, 3)
        self.out.append(r)

    # ------------------------------------------------------------------ contacts
    def contacts(self):
        A, X, n = self.A, self.X, self.n
        self.palm = {k: np.stack([np.linalg.norm(self.H(k)[s].palm - X, axis=1) - R for s in 'LR'], 1) for k in A.players}
        self.gap = {k: v.min(1) for k, v in self.palm.items()}
        self.body, self.touch = {}, np.zeros(n, bool)
        handcap = np.full(n, 9.0)
        self.other = np.full(n, 9.0)
        for k in A.players:
            caps = capsules(A, k)
            self.body[k] = {}
            for name, a, b, rad in caps:
                g = seg_dist(X, a, b)[0] - rad - R
                self.body[k][name] = g
                if name[:4] == 'hand':
                    handcap = np.minimum(handcap, g)
                else:
                    self.other = np.minimum(self.other, g)
        allgap = np.min([self.gap[k] for k in A.players], 0)
        self.touch = (allgap < TOL['touch']) | (handcap < 0.0)
        v = np.linalg.norm(np.gradient(X, axis=0), axis=1)
        # speed next to a bounce is averaged out by the gradient: use the larger one-sided step
        st = np.linalg.norm(np.diff(X, axis=0), axis=1)
        v = np.maximum(v, np.maximum(np.concatenate([[0], st]), np.concatenate([st, [0]])))
        self.floor = X[:, 2] - R < 0.55 * v + 0.012
        self.iron = ring_gap(X) < 0.5 * v + 0.01
        self.glass = board_gap(X) < 0.55 * v + 0.01
        d = X - RIM
        self.net = (np.hypot(d[:, 0], d[:, 1]) < 0.32) & (d[:, 2] < 0.03) & (d[:, 2] > -NET_L - 0.12)
        loose = np.isin(self.states, ('none', 'dead', 'rebound'))        # a fast loose ball touches a body between two frames
        self.hit = (self.other < 0.012) | (loose & (np.minimum(self.other, handcap) < np.minimum(0.55 * v, 0.10) + 0.012))
        self.free = ~(self.touch | self.floor | self.iron | self.glass | self.net | self.hit)

    # ------------------------------------------------------------------ physics of the free ball
    def gravity(self):
        X, fps = self.X, self.fps
        errs, allaz = [], []
        for a, b in runs(self.free):
            if b - a < 5:
                continue
            t = (np.arange(a, b) - 0.5 * (a + b - 1)) / fps
            M = np.stack([t * 0 + 1, t, 0.5 * t * t], 1)
            c, *_ = np.linalg.lstsq(M, X[a:b], rcond=None)
            res = np.linalg.norm(X[a:b] - M @ c, axis=1)
            az, ah = c[2, 2], float(np.hypot(*c[2, :2]))
            e = abs(az + G)
            errs.append((e, ah, res.max(), b - a))
            acc = (X[a + 2:b, 2] - 2 * X[a + 1:b - 1, 2] + X[a:b - 2, 2]) * fps * fps
            allaz.append(np.abs(acc + G))
            lv = 'ERROR' if e > TOL['g_warn'] or ah > TOL['h_warn'] or res.max() > TOL['res_warn'] else 'WARN' if e > TOL['g_ok'] or ah > TOL['h_ok'] or res.max() > TOL['res_ok'] else None
            if lv:
                self.add('GRAVITY', lv, a, f'free flight with a_z {az:.1f} m/s2, sideways {ah:.1f} m/s2, off its arc by {res.max() * 100:.1f} cm', value=az, f1=b - 1)
        z = np.concatenate(allaz) if allaz else np.zeros(0)
        self.m['gravity'] = {'free_frames': int(sum(e[3] for e in errs)), 'arcs': len(errs), 'mean_abs_err': round(float(z.mean()), 3) if len(z) else None, 'max_abs_err': round(float(z.max()), 3) if len(z) else None,
                             'max_sideways': round(max((e[1] for e in errs), default=0), 2), 'max_residual_cm': round(100 * max((e[2] for e in errs), default=0), 2)}
        sp = np.linalg.norm(np.gradient(X, axis=0), axis=1) * fps
        off = self.free & (sp < 0.06)
        for a, b in runs(off):
            if b - a >= 5:
                self.add('FROZEN', 'ERROR', a, f'ball stands still {X[a, 2]:.2f} m up with nobody on it for {(b - a) / fps:.2f} s', f1=b - 1)

    def teleport(self):
        X, fps = self.X, self.fps
        if not np.isfinite(X).all():
            f = int(np.where(~np.isfinite(X).all(1))[0][0])
            self.add('TELEPORT', 'ERROR', f, 'ball position is not a number')
            return
        st = np.linalg.norm(np.diff(X, axis=0), axis=1)
        for f in np.where(st > TOL['step'])[0]:
            self.add('TELEPORT', 'ERROR', f, f'ball moves {st[f]:.2f} m in one frame ({st[f] * fps:.0f} m/s)', value=st[f] * fps)
        dv = np.linalg.norm(X[2:] - 2 * X[1:-1] + X[:-2], axis=1) * fps
        solid = self.floor | self.iron | self.glass | self.net | self.hit
        for f in np.where(dv > TOL['dv_free'])[0] + 1:
            w = slice(max(0, f - 1), f + 2)
            if solid[w].any() or st[f - 1] > TOL['step'] or st[f] > TOL['step']:
                continue
            lim = TOL['dv_hand'] if self.touch[w].any() else TOL['dv_free']
            if dv[f - 1] > lim:
                self.add('TELEPORT', 'ERROR', f, f'speed changes by {dv[f - 1]:.1f} m/s in one frame', value=dv[f - 1])
        self.m['max_speed'] = round(float(st.max() * fps), 1)

    def penetration(self):
        X = self.X
        st, ow = self.states, self.owners
        tot = {}
        for name, g in (('floor', X[:, 2] - R), ('ring', ring_gap(X)), ('board', board_gap(X))):
            bad = g < -TOL['solid']
            tot[name] = {'frames': int(bad.sum()), 'depth_cm': round(float(max(0, -g.min()) * 100), 1)}
            for a, b in runs(bad):
                d = -g[a:b].min()
                self.add('PENETRATION', 'ERROR' if d > TOL['solid_err'] else 'WARN', a + int(np.argmin(g[a:b])), f'ball {d * 100:.1f} cm into the {name}', value=d, f1=b - 1)
        # bodies: arms of whoever is handling the ball are contacts, not penetrations
        handling = {k: np.zeros(self.n, bool) for k in self.A.players}
        w = int(round(0.16 * self.fps))
        for k in handling:
            for a, b in runs(np.array([o == k for o in ow])):
                handling[k][max(0, a - w):b + w] = True
        worst = {'frames': 0, 'depth_cm': 0.0}
        for k, caps in self.body.items():
            g = np.full(self.n, 9.0)
            part = np.array([''] * self.n, object)
            for name, x in caps.items():
                y = x.copy()
                if name[:4] in ('hand', 'fore'):
                    y[handling[k]] = 9.0
                if name[:5] == 'upper':
                    y[handling[k]] += 0.02
                m = y < g
                g, part = np.where(m, y, g), np.where(m, name, part)
            bad = g < -TOL['body']
            worst['frames'] += int(bad.sum())
            worst['depth_cm'] = max(worst['depth_cm'], round(float(max(0, -g.min()) * 100), 1))
            for a, b in runs(bad):
                if b - a < 2 and -g[a:b].min() < TOL['body_err']:
                    continue
                i = a + int(np.argmin(g[a:b]))
                self.add('PENETRATION', 'ERROR' if -g[i] > TOL['body_err'] else 'WARN', i, f'ball {-g[i] * 100:.1f} cm into {k} ({part[i]}) during {st[i]}', who=k, value=-g[i], f1=b - 1)
        tot['bodies'] = worst
        self.m['penetration'] = tot

    # ------------------------------------------------------------------ hands
    def arc_gap(self, k, a, b, end):
        """palm to ball surface where the flight [a, b) meets the hand of k: the free arc is extended (at most one frame) to the
        hand, so a ball that jumps from the palm to another line is caught even when the held frames are perfect"""
        X = self.X
        idx = np.arange(a, min(b, a + 5)) if end == 'rel' else np.arange(max(a, b - 5), b)
        if len(idx) < 4 or self.floor[idx].any():
            idx = idx[:2] if end == 'rel' else idx[-2:]
        t0 = idx[0] if end == 'rel' else idx[-1]
        t = (idx - t0) / self.fps
        g = 0.5 * np.array([0, 0, -G]) * (t ** 2)[:, None]
        M = np.stack([np.ones(len(t)), t], 1)
        c, *_ = np.linalg.lstsq(M, X[idx] - g, rcond=None)
        u = np.linspace(-1, 0, 9) if end == 'rel' else np.linspace(0, 1, 9)
        f = t0 + u
        if f[0] < 0 or f[-1] > self.n - 1:
            return None
        tt = u / self.fps
        arc = c[0] + c[1] * tt[:, None] + 0.5 * np.array([0, 0, -G]) * (tt ** 2)[:, None]
        i = np.floor(f).astype(int).clip(0, self.n - 2)
        w = (f - i)[:, None]
        return min(float((np.linalg.norm(self.H(k)[s].palm[i] * (1 - w) + self.H(k)[s].palm[i + 1] * w - arc, axis=1) - R).min()) for s in 'LR')

    def hand_contact(self):
        ow, st = self.owners, self.states
        ctl = np.isin(st, ('controlled', 'reception'))
        gaps = []
        for k in sorted({o for o in ow if o}):
            m = ctl & (ow == k)
            g = self.gap[k]
            gaps.append(g[m])
            for a, b in runs(m & (g > TOL['hand'])):
                if b - a < 3:
                    continue
                w = g[a:b].max()
                self.add('HAND_CONTACT', 'ERROR' if w > TOL['hand_err'] else 'WARN', a, f'{st[a]} ball up to {w * 100:.0f} cm from the palm for {(b - a) / self.fps:.2f} s', who=k, value=w, f1=b - 1)
        g = np.concatenate(gaps) if gaps else np.zeros(1)
        self.m['palm_gap_controlled'] = {'frames': len(g), 'median_cm': round(float(np.median(g) * 100), 1), 'p95_cm': round(float(np.percentile(g, 95) * 100), 1), 'max_cm': round(float(g.max() * 100), 1)}
        tl = ST.expand((((self.A.extra or {}).get('ball') or {}).get('touch')), self.n) if (self.A.extra or {}).get('ball') else None
        if tl is not None:
            dg = []
            for a, b in runs(np.array([bool(x) for x in tl]) & np.isin(st, ('dribble_down', 'dribble_up'))):
                k = ow[a]
                x = np.array([min(self.palm[k][f, 'LR'.index(c)] for c in tl[f]) if ow[f] == k else 0.012 for f in range(a, b)])
                dg.append(x)
                for u, w in runs(x > TOL['hand']):
                    if w - u >= 3:
                        self.add('HAND_CONTACT', 'ERROR' if x[u:w].max() > 1.6 * TOL['hand_err'] else 'WARN', a + u, f'dribbling hand up to {x[u:w].max() * 100:.0f} cm off the ball while pushing / receiving it', who=k, value=x[u:w].max(), f1=a + w - 1)
            if dg:
                x = np.concatenate(dg)
                self.m['palm_gap_dribble_contact'] = {'frames': len(x), 'median_cm': round(float(np.median(x) * 100), 1), 'p95_cm': round(float(np.percentile(x, 95) * 100), 1), 'max_cm': round(float(x.max() * 100), 1)}
        # releases and catches
        rel, cat, snaps = [], [], []
        X, fps = self.X, self.fps
        fl = np.isin(st, ('pass', 'shot'))
        for a, b in runs(fl):
            if a > 0 and ow[a - 1]:
                k = ow[a - 1]
                g = max(self.gap[k][max(0, a - 1):a + 1].min(), self.arc_gap(k, a, b, 'rel') or 0)
                rel.append(g)
                if g > TOL['rel']:
                    self.add('RELEASE', 'ERROR' if g > TOL['rel_err'] else 'WARN', a, f'{st[a]} leaves {g * 100:.0f} cm away from the palm', who=k, value=g)
                if a >= 3 and a + 2 < self.n:
                    s = max(float(np.linalg.norm(X[i + 1] - 2 * X[i] + X[i - 1] + np.array([0, 0, G / fps**2]))) * fps for i in (a - 1, a))
                    snaps.append(s)
                    if s > TOL['snap']:
                        self.add('SNAP', 'ERROR' if s > TOL['snap_err'] else 'WARN', a, f'{st[a]}: speed jumps by {s:.1f} m/s in one frame as it leaves the hand', who=k, value=s)
            if b < self.n and ow[b] and st[a] == 'pass':
                k = ow[b]
                g = max(self.gap[k][max(0, b - 1):b + 1].min(), self.arc_gap(k, a, b, 'catch') or 0)
                cat.append(g)
                if g > TOL['rel']:
                    self.add('CATCH', 'ERROR' if g > TOL['rel_err'] else 'WARN', b, f'pass ends {g * 100:.0f} cm away from the palm', who=k, value=g)
        self.m['release_cm'] = [round(float(g) * 100, 1) for g in rel]
        self.m['catch_cm'] = [round(float(g) * 100, 1) for g in cat]
        self.m['release_snap'] = [round(x, 1) for x in snaps]

    # ------------------------------------------------------------------ dribble and bounces
    def bounces(self):
        X, fps, st, ow = self.X, self.fps, self.states, self.owners
        z = X[:, 2]
        fl = [(t, int(round(t * fps))) for t in detect_floors(z, fps, 1, self.n - 2)]

        def speeds(t, i):
            """impact and rebound speed at the floor, from the gravity arcs on both sides"""
            i0 = int(np.floor(t * fps))
            ks = [k for k in (i0 - 1, i0 - 2) if k >= 0]
            up = [k for k in (i0 + 2, i0 + 3) if k < self.n]
            if not ks or not up:
                return None
            vd = np.mean([(z[k] - R) / (t - k / fps) + 0.5 * G * (t - k / fps) for k in ks])
            vu = np.mean([(z[k] - R) / (k / fps - t) + 0.5 * G * (k / fps - t) for k in up])
            return float(vd), float(vu)
        per, rest, share = [], [], []
        last = None
        for t, i in fl:
            s = speeds(t, i)
            dr = st[i] in ('dribble_down', 'dribble_up') or st[max(0, i - 1)] in ('dribble_down',)
            if s and s[0] > 1.2:
                e = s[1] / s[0]
                if dr or st[i] in ('pass', 'none', 'dead'):
                    if dr:
                        rest.append(e)
                    lv = None if 0.70 <= e <= 0.86 else 'WARN' if 0.60 <= e <= 0.95 else 'ERROR'
                    if lv:
                        self.add('RESTITUTION', lv, i, f'ball comes off the floor with {e * 100:.0f} % of its speed ({s[0]:.1f} -> {s[1]:.1f} m/s)', who=ow[i], value=e)
            if last is not None and (ow[last[1]:i + 1] != last[2]).any():      # somebody else had it (or it was loose): a new dribble
                last = None
            if dr and last is not None and ow[i]:
                p = t - last[0]
                g = self.palm[ow[i]][last[1]:i + 1]
                c = float((g.min(1) < TOL['touch']).mean())
                two = runs((g < TOL['touch']).all(1))
                two = max([b - a for a, b in two], default=0) / fps
                same = all(q in ('dribble_down', 'dribble_up') for q in st[last[1] + 1:i])
                if same:
                    per.append(p)
                    share.append(c)
                if same and not 0.30 <= p <= 1.10:
                    self.add('RHYTHM', 'WARN' if p <= 1.6 else 'ERROR', last[1], f'{p:.2f} s between floor contacts of a live dribble', who=ow[i], value=p, f1=i)
                if c < 0.12:
                    self.add('RHYTHM', 'ERROR', last[1], f'no hand on the ball between two bounces ({c * 100:.0f} % of the cycle)', who=ow[i], value=c, f1=i)
                rest_t = max([b - a for a, b in runs(g.min(1) < TOL['touch'])], default=0) / fps
                if two >= 0.12 or not same and rest_t > 0.25:
                    self.add('DOUBLE_DRIBBLE', 'ERROR', i, f'dribbles again after holding the ball ({"both hands on it for " + format(two, ".2f") if two >= 0.12 else "held " + format(rest_t, ".2f")} s)', who=ow[i], value=max(two, rest_t))
                elif rest_t > 0.55:
                    self.add('CARRY', 'WARN', last[1], f'ball rests {rest_t:.2f} s in the hand inside a live dribble', who=ow[i], value=rest_t, f1=i)
            if dr:
                last = (t, i, ow[i])
        # the ball must not turn up in the air
        for i in range(2, self.n - 2):
            if z[i] <= z[i - 1] and z[i] < z[i + 1] and z[i] > R + 0.10 and self.free[i - 1:i + 2].all() and (z[i - 2] - z[i] > 0.02) and (z[i + 2] - z[i] > 0.02):
                self.add('BOUNCE_ON_AIR', 'ERROR', i, f'ball turns up {z[i] - R:.2f} m above the floor with nothing under it', value=z[i] - R)
        # each dribble half needs its floor
        for a, b in runs(np.array([s in ('dribble_down', 'dribble_up') for s in st])):
            fr = [i for _, i in fl if a - 1 <= i <= b + 1]
            if not fr and b - a > 12:
                self.add('RHYTHM', 'ERROR', a, f'dribble of {(b - a) / fps:.2f} s that never touches the floor', who=ow[a], f1=b - 1)
        # a loose ball loses height
        loose = np.isin(st, ('none', 'dead')) & ~self.net
        fs = [i for _, i in fl if loose[i]]
        tops = [z[a:b].max() - R for a, b in zip(fs, fs[1:]) if loose[a:b].all() and not (self.other[a:b] < 0.012).any()]
        for a, b, i in zip(tops, tops[1:], fs[1:]):
            if b > a * 1.02 and b > 0.05:
                self.add('BOUNCE_HEIGHT', 'ERROR', i, f'loose ball bounces to {b:.2f} m after {a:.2f} m', value=b)
        self.m['dribble'] = {'bounces': len([1 for _, i in fl if st[i] in ('dribble_down', 'dribble_up') or st[max(0, i - 1)] == 'dribble_down']), 'period_s': [round(p, 2) for p in per],
                             'hz': round(1 / float(np.mean(per)), 2) if per else None, 'restitution': [round(e, 2) for e in rest], 'contact_share': [round(c, 2) for c in share]}

    def travel(self):
        st, ow, fps, A = self.states, self.owners, self.fps, self.A
        held = np.isin(st, ('controlled', 'reception'))
        res = []
        ids = sorted({o for o in ow if o})
        if not ids:
            return
        P = {}
        for k in ids:
            h = A.players[k].hips
            v = np.gradient(h[:, :2], axis=0) * fps
            P[k] = np.concatenate([h[:, :2], v, np.zeros((self.n, 2))], 1)
        frames = [{'t': f / fps, 'P': {k: P[k][f].tolist() for k in ids}, 'B': self.X[f].tolist()} for f in range(self.n)]
        for k in ids:
            feet = A.players[k].feet
            use = feet is not None and np.abs(feet).sum() > 0
            fi = None
            if use:
                # the anchor of an airborne foot is not defined by every engine: far from the solved toe, the toe counts
                J = A.joints(k)
                xy = feet[:, :, :2].astype(float).copy()
                for i, s in enumerate('LR'):
                    toe = J['toe' + s][:, :2]
                    off = np.linalg.norm(xy[:, i] - toe, axis=1) > 0.35
                    xy[off, i] = toe[off]
                fi = [(f / fps, [[*xy[f, i].tolist(), int(feet[f, i, 3] >= 0.5), float(feet[f, i, 3])] for i in (0, 1)]) for f in range(self.n)]
            for a, b in runs(held & (ow == k)):
                if b - a < 4:
                    continue
                pv = st[a - 1] if a else None
                nx = st[b] if b < self.n else None
                gk = 'start' if pv is None else 'pickup' if pv.startswith('dribble') else 'catch' if pv in ('pass', 'reception') else 'rebound' if pv in ('rebound', 'rim', 'board') else 'recovery'
                ek = 'end' if nx is None else 'dribble' if nx.startswith('dribble') else 'pass' if nx == 'pass' else self.shot_kind(b) if nx == 'shot' else 'layup' if nx == 'dead' and self.dunks(k, a, b) else 'end'
                r = FT.analyse(frames, k, a / fps, b / fps, ek, gk, fi)
                res.append({x: r[x] for x in ('player', 't_gather', 't_end', 'gather', 'end', 'mode', 'verdict', 'basis')} | {'steps': r.get('steps_feet', r.get('steps_est'))})
                if r['verdict'] == 'TRAVEL':
                    self.add('TRAVEL', 'ERROR' if r['basis'] in ('feet', 'bound') else 'WARN', a, '; '.join(r['reasons']) + f' [{r["basis"]}]', who=k, f1=b)
                elif r['verdict'] == 'WARN':
                    self.add('TRAVEL', 'WARN', a, '; '.join(r['reasons']) + f' [{r["basis"]}]', who=k, f1=b)
        self.m['held_segments'] = res

    def dunks(self, k, a, b):
        """the ball leaves these hands under the ring: a dunk of the play"""
        return any(e.get('dunk') and e.get('hands') == 2 and e['player'] == k and a / self.fps < e['t1'] <= b / self.fps + TOL['sync'] for e in (self.play or {}).get('ball', []))

    def dunk(self, e):
        """two-hand dunk: both hands on the ball until its centre is through the ring, then it is free"""
        fps, who = self.fps, e['player']
        k = int(np.ceil(e['t1'] * fps - 1e-6))
        z = self.X[:, 2] - RIM[2]
        if self.owners[k] != who or not z[k] < 0.02:
            self.add('EVENT', 'ERROR', k, f'dunk: the ball is out of the hands (or still over the ring) at {k / fps:.2f} s', who=who)
        end = next((f for f in range(k, self.n) if self.owners[f] != who), self.n)
        if end / fps - e['t1'] > TOL['sync'] + 1 / fps:
            self.add('EVENT', 'ERROR', end, f'dunk: he keeps the ball {end / fps - e["t1"]:.2f} s after the ring', who=who)
        g = self.palm[who][k - 6:k + 1].max()
        if g > TOL['hand']:
            self.add('HAND_CONTACT', 'ERROR' if g > TOL['hand_err'] else 'WARN', k, f'dunk: a hand is {g * 100:.0f} cm off the ball while it goes through the ring', who=who, value=g)
        self.m['dunk'] = {'through': round(k / fps, 3), 'free': round(end / fps, 3), 'palm_cm': round(float(g) * 100, 1), 'top': round(float(self.X[k - 12:k + 1, 2].max()), 3)}

    def shot_kind(self, f):
        return ST.state_at(self.A.ball.flight_rle, f) or 'shot'

    # ------------------------------------------------------------------ the basket
    def hoop(self):
        X, fps = self.X, self.fps
        ev = [(e['t0'], e['t1'], e.get('make') is not False, 'dunk' if e.get('dunk') and e.get('hands') == 2 else e['type'], e['player']) for e in (self.play or {}).get('ball', []) if e['type'] in ('shot', 'layup')]
        if not ev:
            fl = ST.expand(self.A.ball.flight_rle, self.n)
            ev = [(a / fps, (b - 1) / fps, None, fl[a], None) for a, b in runs(np.array([x in ('shot', 'layup') for x in fl]))]
        res = []
        for t0, t1, make, kind, who in ev:
            a, b, dunk = int(np.ceil(t0 * fps)), min(self.n - 1, int((t1 + 0.7) * fps)), kind == 'dunk'
            z = X[:, 2] - RIM[2]
            down = [f for f in range(a, b) if z[f] >= 0 > z[f + 1] and np.hypot(*(X[f] - RIM)[:2]) < 0.6]
            up = [f for f in range(a, b) if z[f] < 0 <= z[f + 1]]
            c = None
            for f in down:
                u = z[f] / (z[f] - z[f + 1])
                p = X[f] + (X[f + 1] - X[f]) * u
                rho = float(np.hypot(*(p - RIM)[:2]))
                g = 1 if dunk else max(1, min(f, 3))           # a dunk is pushed: no arc to average
                v = (X[f] - X[f - g]) * fps / g
                c = (f, rho, float(np.degrees(np.arctan2(-v[2] + G * (0.5 * g) / fps, np.hypot(v[0], v[1])))))
                if rho < 0.225:
                    break
            if make is None and (c is None or c[1] > 0.225):
                continue
            if make is False:
                if c is not None and c[1] < 0.10:
                    self.add('HOOP', 'ERROR', c[0], 'authored miss goes in', who=who, value=c[1])
                continue
            top = float(X[a:(c[0] if c else b) + 1, 2].max())
            if c is None or c[1] > 0.225:
                self.add('HOOP', 'ERROR', int(t1 * fps), f'{kind} made on paper, but the ball crosses the ring plane {"nowhere" if c is None else format(c[1], ".2f") + " m from its centre"}', who=who, value=None if c is None else c[1])
                res.append({'t': t1, 'in': False})
                continue
            f, rho, ang = c
            if top < RIM[2] + R:
                self.add('HOOP', 'ERROR', f, f'{kind} never rises above the iron: top of the flight {top:.2f} m, the ball needs {RIM[2] + R + 0.01:.2f} m', who=who, value=top)
            if rho > RIM_CLEAR:
                self.add('HOOP', 'WARN', f, f'{kind} crosses the ring {rho * 100:.0f} cm off centre (clean below {RIM_CLEAR * 100:.0f})', who=who, value=rho)
            if ang < 28:
                self.add('HOOP', 'ERROR', f, f'{kind} enters at {ang:.0f} deg (a ball needs about 30 to pass the front iron)', who=who, value=ang)
            elif ang < 34:
                self.add('HOOP', 'WARN', f, f'{kind} enters flat at {ang:.0f} deg', who=who, value=ang)
            v0 = (X[a + 1] - X[a]) * fps + np.array([0, 0, G * 0.5 / fps])
            res.append({'t': round(f / fps, 3), 'kind': kind, 'in': True, 'off_centre_cm': round(rho * 100, 1), 'entry_deg': round(ang, 1), 'release_deg': round(float(np.degrees(np.arctan2(v0[2], np.hypot(v0[0], v0[1])))), 1), 'apex': round(top, 2)})
            _ = up
        self.m['hoop'] = res

    # ------------------------------------------------------------------ structure
    def structure(self):
        for f, code, info in ST.check(self.states, self.owners):
            self.add('STATE', 'ERROR', f, f'{code}: {info}', who=self.owners[f])
        for f, code, info in ST.contact_context(self.A, self.states, self.owners, 0.06, self.H):
            self.add('STATE', 'WARN', f, f'{code}: {info}', who=self.owners[f])
        self.m['states'] = {s: int((self.states == s).sum()) for s in ST.STATES if (self.states == s).any()}
        self.m['labelled'] = bool(self.A.ball.state_rle)

    def events(self):
        if not self.play:
            return
        st, ow, fps = self.states, self.owners, self.fps
        ret = [e['event'] for e in ((self.A.extra or {}).get('ball') or {}).get('retimed', [])]
        for e in self.play['ball']:
            if e['type'] == 'hold':
                a, b = e['from'], e['to']
                if b - a < 0.12:
                    continue
                f = int(np.clip(round(0.5 * (a + b) * fps), 0, self.n - 1))
                if ow[f] != e['player']:
                    self.add('EVENT', 'ERROR', f, f"play says {e['player']} has the ball, the file says {ow[f]}", who=e['player'])
                continue
            if e['type'] == 'pass' and e.get('style') == 'handoff':
                continue
            if e.get('dunk') and e.get('hands') == 2:
                self.dunk(e)
                continue
            who, t0, t1 = e.get('from') or e['player'], e['t0'], e['t1']
            want = 'pass' if e['type'] == 'pass' else 'shot'
            mid = int(np.clip(round(0.5 * (t0 + min(t1, self.A.duration)) * fps), 0, self.n - 1))
            r = next(((a, b) for a, b in runs(np.isin(st, (want, 'board', 'rim') if want == 'shot' else (want,))) if a - 1 <= mid <= b), None)
            if e['type'] == 'reb':
                continue
            if r is None:
                self.add('EVENT', 'ERROR', mid, f'{e["type"]} by {who} at {t0:.2f} s is missing', who=who)
                continue
            a, b = r
            if a > 0 and ow[a - 1] != who:
                self.add('EVENT', 'ERROR', a, f'{e["type"]} released by {ow[a - 1]} instead of {who}', who=who)
            if e['type'] == 'pass' and b < self.n and ow[b] != e['to']:
                self.add('EVENT', 'ERROR', b, f"pass caught by {ow[b]} instead of {e['to']}", who=e['to'])
            if abs(a / fps - t0) > TOL['sync'] + 1 / fps:
                self.add('EVENT', 'ERROR', a, f'{e["type"]} leaves at {a / fps:.2f} s, authored {t0:.2f} s', who=who)
            if b < self.n and abs(b / fps - t1) > TOL['sync'] + 1 / fps:
                rt = f"{e['type']} {who}" in ret
                self.add('EVENT', 'WARN' if rt else 'ERROR', b, f'{e["type"]} arrives at {b / fps:.2f} s, authored {t1:.2f} s' + (' (retimed and reported by the refit)' if rt else ''), who=who)

    def spin(self):
        q = self.A.ball.spin
        if q is None:
            self.m['spin'] = None
            return
        w = rotvec(qmul(q[1:], qconj(q[:-1]))) * self.fps / (2 * np.pi)
        r = {}
        for a, b in runs(np.isin(self.states, ('shot', 'pass'))):
            if b - a > 5:
                s = float(np.median(np.linalg.norm(w[a + 1:b - 2], axis=1)))
                r.setdefault(self.states[a], []).append(round(s, 2))
                if self.states[a] == 'shot' and self.shot_kind(a) == 'shot' and not 1.2 <= s <= 3.2:
                    self.add('SPIN', 'WARN', a, f'jump shot turning at {s:.1f} Hz (real backspin 1.5-3)', value=s)
        self.m['spin'] = r

    def run(self):
        A = self.A
        if A.ball.state_rle:
            self.states, self.owners = ST.expand(A.ball.state_rle, self.n), ST.expand(A.ball.holder_rle, self.n)
        else:
            self.states, self.owners = ST.label(A, self.H)
        if not np.isfinite(self.X).all():
            self.teleport()
            return self.result()
        self.contacts()
        for f in (self.structure, self.gravity, self.teleport, self.penetration, self.hand_contact, self.bounces, self.travel, self.hoop, self.events, self.spin):
            f()
        return self.result()

    def result(self):
        self.out.sort(key=lambda e: (e['t'], e['code']))
        c = {lv: sum(1 for e in self.out if e['level'] == lv) for lv in ('ERROR', 'WARN')}
        codes = {}
        for e in self.out:
            codes.setdefault(e['code'], [0, 0])[0 if e['level'] == 'ERROR' else 1] += 1
        return {'schema': 'e2a.gev2.ball_validate/v1', 'play': self.A.play, 'engine': self.A.engine, 'verdict': 'ERROR' if c['ERROR'] else 'WARN' if c['WARN'] else 'OK', 'errors': c['ERROR'], 'warnings': c['WARN'],
                'codes': codes, 'findings': self.out, 'metrics': self.m}


RIM_CLEAR = 0.225 - R + 0.012


def validate(A, play=None):
    return Judge(A, play).run()


def main():
    ap = argparse.ArgumentParser(description='physical consistency validator for e2a.anim/v1')
    ap.add_argument('anim'); ap.add_argument('--play'); ap.add_argument('--json'); ap.add_argument('--quiet', action='store_true')
    a = ap.parse_args()
    r = validate(Anim.load(a.anim), json.load(open(a.play)) if a.play else None)
    if a.json:
        json.dump(r, open(a.json, 'w'), indent=1, default=float)
    print(f"{r['play']} [{r['engine']}]: {r['verdict']}  errors {r['errors']}  warnings {r['warnings']}  " + ' '.join(f'{k} {v[0]}/{v[1]}' for k, v in sorted(r['codes'].items())))
    if not a.quiet:
        for e in r['findings']:
            print(f"  {e['level']:5s} {e['t']:6.2f}{'-%.2f' % e['t1'] if 't1' in e else '':7s} {e['code']:14s} {e.get('who') or '':3s} {e['info']}")
        print(json.dumps(r['metrics'], default=float))
    sys.exit(1 if r['errors'] else 0)


if __name__ == '__main__':
    main()
