#!/usr/bin/env python3
"""E2A LEARN - SCREENS AGAINST ZONES kit (2026-12-09, E2AL-029 "Screening Against Zone Defense"). Additive: works on top
of any zone Play class (playkit.Play = 2-3, zone32.Play32 = 3-2, zone131.Play131 = 1-3-1) without changing their rules.

A zone defender guards an AREA and moves on every pass to a known spot, so the screen is set on his PATH to the next
area (before the pass), not on the man. The kit only adds what a screen needs; the zone pictures stay the shared ones.

  ZS = zscreen_class(Play32)            # a 3-2 play that can screen
  p.set_screen('O5', 'X1', at=(1.25, 6.55), t_arrive=0.4, t_off=2.2, contact=1.45)   # walk in, set, stationary
  p.screened('X1', t, [(...), ...])     # the screened defender's path AROUND the screener (bump first, then late)
  p.roll / p.seal                       # the screener's next action into the open space

Recorded in play['learnMeta']['screens'] (screener, target, t_set, t_off, contact, legal, hit, purpose) and as engine
actions: 'screen' (screener, face = target; test-play checks he is stationary) and 'bump' (target at contact).
Checked by learn/lib/validate_zscreen.py: set before the pass it serves, stationary (legal), real contact distance,
screener faces the defender, the defender is delayed, the receiver is open at the release, nobody walks through anybody.
"""
import math
from playkit import r3, R4  # noqa: F401


# zone areas (owned floor area per defender) for 2-3 and 3-2 (1-3-1 already carries its own: zone131.AREAS131)
AREAS = {
    '2-3': {'X1': 'top left: left slot and left wing until the low man arrives', 'X2': 'top right: right slot and right wing until the low man arrives',
            'X3': 'low left: left block, left short corner and left corner', 'X4': 'low right: right block, right short corner and right corner',
            'X5': 'middle: the rim, the paint and the high post'},
    '3-2': {'X1': 'top: the ball at the top, the high post, the ball-side elbow', 'X2': 'left wing: left slot and left wing; weak side: free-throw line',
            'X3': 'right wing: right slot and right wing; weak side: free-throw line', 'X4': 'left low: left block, left corner; weak side: the rim',
            'X5': 'right low: right block, right corner; weak side: the rim'},
}


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    return dx / L, dy / L


def on_path(frm, to, d=0.8, side=0.0):
    """a screening spot d metres from `frm` along the defender's path frm -> to (side = metres to the left of the path)"""
    ux, uy = unit(frm, to)
    return (r3(frm[0] + ux * d - uy * side), r3(frm[1] + uy * d + ux * side))


def zscreen_class(Base):
    class ZS(Base):
        def _scr(self):
            if not hasattr(self, 'screens'):
                self.screens = []
            return self.screens

        def set_screen(self, screener, target, at, t_go, t_set, t_off, contact=None, legal=True, hit=True, purpose='', kind='jog',
                       label='screen'):
            """the screener moves to `at` (leaving at t_go), is SET (feet still) from t_set to t_off facing `target`;
            contact = when the defender meets the screen (bump) or None (the screen hits nobody)"""
            arr = self.move(screener, t_go, [at], kind, tag='to screen')
            if t_set is None:
                t_set = r3(arr + 0.12)
            assert arr <= t_set + 1e-6 or not legal, (self.pid, screener, 'not set in time', arr, t_set)
            self.m[screener].hold(t_off)
            ev = {'screener': screener, 'target': target, 't_set': r3(t_set), 't_off': r3(t_off), 'contact': r3(contact) if contact else None,
                  'at': [r3(at[0]), r3(at[1])], 'legal': legal, 'hit': hit, 'purpose': purpose, 'arrive': r3(arr)}
            self._scr().append(ev)
            self.act(screener, {'type': 'screen', 'face': target, 'from': r3(t_set), 'to': r3(t_off)})
            if contact and hit:
                self.act(target, {'type': 'bump', 'from': r3(contact - 0.04), 'to': r3(contact + 0.36)})
            self.marks.setdefault(label, r3(t_set))
            if contact:
                self.marks.setdefault(label + '_hit', r3(contact))
            self.marks.setdefault(label + '_off', r3(t_off))
            return ev

        def meet(self, ev, t0, pt, kind='adjust', label='screen'):
            """the screened defender starts to his next area at t0 and runs into the screen at pt: the contact time is
            his arrival (bump action + marks written here, so contact always = real body contact)"""
            x = ev['target']
            arr = self.move(x, max(t0, self.m[x].t + 0.01), [pt], kind, tag='into the screen')
            c = r3(arr - 0.05)
            ev['contact'] = c
            self.act(x, {'type': 'bump', 'from': r3(c - 0.04), 'to': r3(c + 0.36)})
            self.marks[label + '_hit'] = c
            return c

        def screened(self, x, t0, pts, kind='run', vmax=None, tag='around the screen'):
            """the screened defender: meets the screen, then goes AROUND it (explicit path, never through the screener)"""
            t0 = max(t0, self.m[x].t + 0.01)
            return self.move(x, t0, smooth([self.m[x].pos] + list(pts))[1:], kind, vmax=vmax, tag=tag)

        def to_dict(self):
            d = Base.to_dict(self)
            d.setdefault('learnMeta', {})['screens'] = list(getattr(self, 'screens', []))
            d['screens'] = []
            z = d.get('zone') or {}
            if z and not z.get('areas'):
                z['areas'] = dict(AREAS.get(z.get('type', '2-3'), {}))
            if getattr(self, 'x5_rotate_at', None) is not None:
                d['x5RotateAt'] = r3(self.x5_rotate_at)    # validate.py: 2-3 middle defender forced out by the screen
            d['notes'] = d['notes'] + ['Screens vs zone: learn/lib/zscreen.py (E2AL-029).']
            return d
    ZS.__name__ = 'ZS_' + Base.__name__
    return ZS


def around(start, screener, end, side, r=1.1, step=30):
    """smooth path for a screened defender: from `start` around the screener (circle of radius r, side +1 = counter-
    clockwise, -1 = clockwise, coach frame) and then on to `end`. Dense points = no corner = no acceleration spike."""
    a0 = math.atan2(start[1] - screener[1], start[0] - screener[0])
    # leave the circle where the tangent points to the end
    d = math.dist(screener, end)
    ae = math.atan2(end[1] - screener[1], end[0] - screener[0])
    a1 = ae - side * math.acos(min(1.0, r / max(r, d)))
    da = (a1 - a0) * side
    while da < 0:
        da += 2 * math.pi
    while da > 2 * math.pi:
        da -= 2 * math.pi
    n = max(2, int(math.degrees(da) / step))
    r0 = math.dist(start, screener)
    pts = []
    for i in range(1, n + 1):
        u = i / n
        a = a0 + side * da * u
        rr = r0 + (r - r0) * (1 - (1 - u) ** 2)
        pts.append((r3(screener[0] + rr * math.cos(a)), r3(screener[1] + rr * math.sin(a))))
    pts.append((r3(end[0]), r3(end[1])))
    return pts


def smooth(pts, it=4, step=0.3):
    """Chaikin corner cutting (endpoints kept) + even resampling every `step` m: a path without kinks, so the
    burst profile along it has no lateral acceleration spike where two straight pieces meet"""
    P = [tuple(p) for p in pts]
    for _ in range(it):
        Q = [P[0]]
        for a, b in zip(P, P[1:]):
            Q.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
            Q.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
        Q.append(P[-1])
        P = Q
    S = [0.0]
    for a, b in zip(P, P[1:]):
        S.append(S[-1] + math.dist(a, b))
    n = max(2, int(S[-1] / step))
    out, j = [], 0
    for i in range(n + 1):
        s = S[-1] * i / n
        while j < len(S) - 2 and S[j + 1] < s:
            j += 1
        f = (s - S[j]) / max(1e-9, S[j + 1] - S[j])
        out.append((r3(P[j][0] + (P[j + 1][0] - P[j][0]) * f), r3(P[j][1] + (P[j + 1][1] - P[j][1]) * f)))
    return out
