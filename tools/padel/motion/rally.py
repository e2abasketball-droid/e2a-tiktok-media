"""E2A Padel Studio · motion: the ball of a whole rally as ONE ball. Every leg is integrated (gravity, drag, turf, glass, net) from the exact
contact point of the leg before; contacts fall on animation frames; `physics(t)` gives the true position at any time (slow motion)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import ball as B  # noqa: E402
from court import BALL_R  # noqa: E402,F401

GRID = 60            # contacts fall on multiples of 1/60 s


class Rally:
    def __init__(self):
        self.legs, self.events, self.hits = [], [], {}

    def leg(self, t0, p0, v0, t_max):
        s, e = B.fly(p0, v0, t_max)
        ts, ps = np.array([x for x, _ in s]), np.array([p for _, p in s], float)
        for k in e:                                             # the exact moment and place of a contact lies between two steps: it belongs to the path
            if k['k'] in ('bounce', 'wall'):
                i = int(np.abs(ts - k['t']).argmin())
                if abs(ts[i] - k['t']) < 1e-6:
                    ps[i] = k['p']
                else:
                    i = np.searchsorted(ts, k['t'])
                    ts, ps = np.insert(ts, i, k['t']), np.insert(ps, i, k['p'], axis=0)
        return ts + t0, ps, [dict(k, t=float(k['t'] + t0)) for k in e]

    def on_grid(self, ts, ps, t):
        t = round(t * GRID) / GRID
        return t, np.array([np.interp(t, ts, ps[:, j]) for j in range(3)])

    def add(self, name, ts, ps, e, t0, t1):
        self.legs.append((ts, ps, t0, t1, name))
        for k in e:
            if k['t'] < t1 - 1e-6:
                k = dict(k, p=[float(x) for x in k['p']])
                if 'v' in k:
                    k['v'] = float(k['v'])
                self.events.append(k)
        self.events.sort(key=lambda k: k['t'])

    def pos(self, t):
        t = np.atleast_1d(np.asarray(t, float))
        out = np.full((len(t), 3), np.nan)
        for ts, ps, t0, t1, _ in self.legs:
            m = (t >= t0 - 1e-9) & (t <= t1 + 1e-9)
            for j in range(3):
                out[m, j] = np.interp(t[m], ts, ps[:, j])
        return out

    def vel_in(self, name):
        t, _ = self.hits[name]
        leg = [g for g in self.legs if abs(g[3] - t) < 1e-6][0]
        i = np.searchsorted(leg[0], t) - 1
        return (leg[1][i] - leg[1][i - 3]) / (leg[0][i] - leg[0][i - 3])

    def vel_out(self, name):
        t, _ = self.hits[name]
        leg = [g for g in self.legs if abs(g[2] - t) < 1e-6][0]
        return (leg[1][3] - leg[1][0]) / (leg[0][3] - leg[0][0])

    def impact(self, name, e=0.62, tangent=(0, 0, 0)):
        """what the racket must do for this exact change of velocity: normal of the struck face (direction of the impulse) and velocity of the face"""
        vi, vo = self.vel_in(name), self.vel_out(name)
        n = vo - vi
        n = n / np.linalg.norm(n)
        vn = (vo @ n + e * (vi @ n)) / (1 + e)
        t = np.asarray(tangent, float)
        return n, n * vn + (t - (t @ n) * n)
