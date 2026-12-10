#!/usr/bin/env python3
"""E2A LEARN - IVERSON CUT KIT (reusable, 2026-12-10, pilot E2AL-041 The Iverson Cut).

A perimeter player cuts across the top of the floor, from one wing to the other, brushing two stationary off-ball
screens set at the elbows. Built on learn/lib/stagger.py (chase(): set screeners are solid bodies for the defender,
contact recorded, bump; commit_screens -> mankit screen events) -> offball -> spacing -> mankit -> playkit, so the shared
ball rules, validate_man.py and every audit apply unchanged.

Alignment (coach frame: sx m to the right of the basket line seen from half court, y from the baseline, rim (0, 1.575)):
  O1 ball handler high, above the arc (top, slightly right) . O2 cutter on the RIGHT wing . O3 spacing player in the
  RIGHT corner . O4 first screener at the RIGHT elbow . O5 second screener at the LEFT elbow (4.7 m apart).
  The cutting lane runs just ABOVE the screeners (y ~ 7.0, 0.95 m from each screener's centre: shoulder to shoulder);
  the catch is on the LEFT wing, outside the arc.

Defender reads (X2 on the cutter):
  trail   rim-side hip ('rimhip' stance in stagger.chase): the screeners stand on his line -> two contacts -> he is behind
  under   below both screeners (the shortcut): no contact, he arrives low -> the space is above him (catch and shoot)
  anticip over the top early to the receiving spot (top lock) -> plant, backdoor
  switch  the first screener's defender takes the cutter, X2 takes the screener -> seal / keep moving

Legality (FIBA Art. 33.7, the same law as learn/lib/elevator.py): a screener is STATIONARY (inside his cylinder, both feet
on the floor) from t_set; against a moving opponent he must be set early enough - the chasing defender is >= 2 normal
steps (1.6 m) from the screener when it is set. record_screen() keeps, for every off-ball screen, the cutter's closest
pass (shoulder-to-shoulder <= 1.25 m unless the lesson shows 'too far') and the time-and-distance at t_set;
learn/lib/validate_iverson.py checks them.
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import R4, r3, catmull, arclen, at_s  # noqa: E402
from spacing import front  # noqa: E402
from stagger import STPlay, dist  # noqa: E402

TOP = (0.6, 9.8)                    # ball handler: high, above the arc (arc top y 8.325)
WING_R = (5.55, 5.35)               # cutter start: right wing
CORNER_R = (6.65, 1.4)              # spacing player: right corner
ELBOW_R, ELBOW_L = (2.35, 6.05), (-2.35, 6.05)     # first / second screener (4.7 m apart)
CATCH = (-5.35, 7.05)               # the receiving spot: left wing, 7.6 m from the rim (outside the arc)
SELL = (5.4, 4.45)                  # the preparation step toward the baseline
# the cutting lane: up from the sell, over the top of both screeners (0.95 m above their centres), out to the catch
LANE = [(4.45, 5.65), (3.4, 6.7), (2.35, 7.0), (0.0, 7.18), (-2.35, 7.0), (-3.95, 7.0), CATCH]
TD_MIN = 1.6                        # 2 normal steps (FIBA time and distance against a moving opponent)
CLOSE_MAX = 1.25                    # shoulder to shoulder: the cutter's centre passes within 1.25 m of the screener's
IVERSON = {'name': 'Iverson cut (right to left)', 'ball': 'O1',
           'off': {'O1': TOP, 'O2': WING_R, 'O3': CORNER_R, 'O4': ELBOW_R, 'O5': ELBOW_L}}
ROLES = {'O1': 'Ball handler', 'O2': 'Cutter', 'O3': 'Spacing player (corner)', 'O4': 'First screener',
         'O5': 'Second screener'}
DEF0 = {'X1': (0.6, 8.95), 'X2': (4.53, 5.11), 'X3': (4.55, 2.55), 'X4': (1.75, 5.15), 'X5': (-1.75, 5.15)}


def profile_keys(p0, pts, t0, v0, v1, vmax=6.2, acc=6.5, dec=8.5, dt=0.04):
    """[t, x, y] keys along a smooth path from p0 through pts with a speed profile: from v0, accelerating (<= acc) to
    vmax, braking (<= dec) to v1 at the end (a defender who runs INTO a screen arrives with speed v1 and is stopped by it)"""
    path = catmull([tuple(p0)] + [tuple(q) for q in pts])
    S = arclen(path)
    L = S[-1]
    n = max(20, int(L / 0.02))
    ds = L / n
    v = [0.0] * (n + 1)
    v[0] = v0
    for i in range(1, n + 1):
        v[i] = min(vmax, math.sqrt(v[i - 1] ** 2 + 2 * acc * ds))
    v[n] = min(v[n], v1)
    for i in range(n - 1, -1, -1):
        v[i] = min(v[i], math.sqrt(v[i + 1] ** 2 + 2 * dec * ds))
    ts = [0.0]
    for i in range(1, n + 1):
        ts.append(ts[-1] + 2 * ds / max(0.05, v[i] + v[i - 1]))
    keys, k = [], 1
    T = ts[-1]
    t = dt
    while t < T:
        while ts[k] < t:
            k += 1
        f = (t - ts[k - 1]) / max(1e-9, ts[k] - ts[k - 1])
        q = at_s(path, S, (k - 1 + f) * ds)
        keys.append([R4(t0 + t), R4(q[0]), R4(q[1])])
        t += dt
    q = at_s(path, S, L)
    keys.append([R4(t0 + T), R4(q[0]), R4(q[1])])
    return keys


class IVPlay(STPlay):
    def __init__(self, pid, title, align=IVERSON, roles=None, d0=None):
        r = dict(ROLES)
        r.update(roles or {})
        d = dict(DEF0)
        d.update(d0 or {})
        super().__init__(pid, title, align, roles=r, d0=d)
        self.concept = 'e2a-learn-iverson'
        self.iverson = {'screens': [], 'td_min': TD_MIN, 'close_max': CLOSE_MAX}
        self.taught = []
        self.rimhip_off = 0.85      # the trailing defender's rim-side offset: the elbow screeners stand on his line

    def place(self, pid, pt):
        """move a player's START spot (before any movement is authored)"""
        mv = self.m[pid]
        mv.wp = [[0.0, R4(pt[0]), R4(pt[1])]]
        mv.pos = tuple(pt)

    def teach(self, x, t0, t1, why):
        """declare a defender the lesson shows beaten / helping off his man (validate_man: 'defence active' exemption)"""
        self.taught.append({'x': x, 't0': r3(t0), 't1': r3(t1), 'why': why})

    def screens_on(self, t_set=0.3, target='X2', hit=(True, True), wide=False, used=(True, True)):
        """both elbow screeners set (stationary) from t_set; the contacts are filled in by chase()"""
        e1 = self.set_at('O4', t_set, 60.0, target=target, label='screen1', hit=hit[0])
        e2 = self.set_at('O5', t_set, 60.0, target=target, label='screen2', hit=hit[1])
        # a defender who comes within 0.9 m of a set screener's centre is in body contact, even when he is already sliding
        # round him (stagger.chase 'force': no closing-speed condition)
        for e, u in zip((e1, e2), used):
            e['force'] = e['hit']
            e['used'] = u           # False: the cutter never runs past this screener (he reads and cuts away before it)
        self.iverson['wide'] = wide
        return e1, e2

    def sell_and_go(self, t0=0.5, sell=SELL, lane=LANE, kind='sprint', plant=0.14):
        """the preparation: a slow step toward the baseline, plant, change of speed into the lane. Returns (go, catch)"""
        self.walk('O2', t0, [sell], tag='prepares his defender: slow step to the baseline')
        self.mark('sell', t0)
        go = self.plant('O2', self.m['O2'].t, plant)
        self.mark('go', go)
        end = self.cut('O2', go, lane, kind, name='iverson', tag='across the top, shoulder to shoulder')
        self.mark('cut', go)
        for s, k in (('O4', 'past1'), ('O5', 'past2')):
            sp = self.pos(s, go)
            t_ = min((w[0] for w in self.m['O2'].wp if w[0] >= go), key=lambda tt: dist(self.m['O2'].at(tt), sp))
            self.mark(k, t_)
        self.mark('arrive', end)
        return go, end

    def chase_trail(self, t0, t1, stances=None, split=None, offs=(0.85, 1.15), **kw):
        """X2 trails on the rim-side hip: the screeners stand on his line (contact, bump), he goes round them over the top.
        Two legs (screen 1, then screen 2 from `split`, default 0.5 s after the cutter passes the first screener): after
        going over the first screen he drops back onto the rim-side line (offs[1]) - the line the second screener stands on."""
        a = dict(side='over', lag=0.12, vmax=6.9, amax=10.5, bump=0.32, avoid=['X4', 'X5'])
        a.update(kw)
        st = stances or [(0.0, 'rimhip')]
        split = split if split is not None else self.marks.get('past1', t0) + 0.95
        self.rimhip_off = offs[0]
        t = self.chase('X2', 'O2', t0, min(split, t1), st, screens=['O4'], **a)
        if t1 > split:
            self.rimhip_off = offs[1]
            t = self.chase('X2', 'O2', t, t1, st, screens=['O4', 'O5'], **a)
        return t

    def contact(self, s, x, t):
        """record the body contact of defender x on screener s's elbow screen at t (validate_man: 0.6-1.3 m)"""
        ev = self._screen_body(s, t)
        ev['contact'], ev['target'] = r3(t), x
        self.stagger['contacts'].append({'screener': s, 'defender': x, 't': r3(t), 'v': 0.0})

    def trail_bumps(self, x='X2', t_from=None, out=None, vmax=6.3, hits=(True, True)):
        """authored trailing defender (deterministic, used by the edit): he follows the sell, then runs on the rim-side line
        INTO the first screener (contact = he stops on the screener's shoulder), slides over the top, runs into the second
        screener (contact), over the top again, and comes out toward `out`. lose = how long after the cutter passes each
        screener the contact happens (the step he loses)."""
        go = self.marks['go']
        p1, p2 = self.marks['past1'], self.marks['past2']
        self.follow(x, 'O2', 0.0, (t_from or go + 0.22), stance='straight', lag=0.2)
        self.m[x].followed = False
        o4, o5 = self.pos('O4', p1), self.pos('O5', p2)
        # contact on the screener's upper-right shoulder (the side the cutter came from, on the defender's rim-side line)
        c1, c2 = (o4[0] + 0.6, o4[1] + 0.42), (o5[0] + 0.6, o5[1] + 0.42)
        mv = self.m[x]
        a, b = mv.wp[-2], mv.wp[-1]
        v0 = math.hypot(b[1] - a[1], b[2] - a[2]) / max(1e-6, b[0] - a[0])
        legs = [([c1], v0, 1.1, 'O4' if hits[0] else None), ([(o4[0] - 0.15, o4[1] + 0.9), (o4[0] - 1.3, o4[1] + 0.85), c2], 1.1, 1.1, 'O5' if hits[1] else None),
                ([(o5[0] - 0.15, o5[1] + 0.9), out or (o5[0] - 2.0, o5[1] + 1.15)], 1.1, 0.0, None)]
        for pts, va, vb, scr in legs:
            keys = profile_keys(mv.pos, pts, mv.t, va, vb, vmax=vmax)
            mv.raw(keys)
            if scr:
                self.contact(scr, x, mv.t)
        mv.moves.append({'kind': 'trail', 't0': r3(keys[0][0]), 't1': r3(mv.t), 'tag': 'trails: into both screens'})
        return self.m[x].t

    def record_screens(self):
        """cutter's closest pass and time-and-distance for every elbow screen (validate_iverson.py)"""
        rec = []
        for ev in self.stagger['screens']:
            if ev['screener'] not in ('O4', 'O5') or ev['label'] not in ('screen1', 'screen2'):
                continue
            sp = self.pos(ev['screener'], ev['t_set'] + 0.05)
            ts = [w[0] for w in self.m['O2'].wp if ev['t_set'] <= w[0] <= ev['t_off']]
            close = min((dist(self.m['O2'].at(t), sp) for t in ts), default=99.0)
            x = ev['target']
            td = dist(self.pos(x, ev['t_set']), sp)
            rec.append({'screener': ev['screener'], 'label': ev['label'], 't_set': ev['t_set'], 't_off': ev['t_off'],
                        'target': x, 'contact': ev['contact'], 'legal': ev['legal'], 'cutter_closest': round(close, 2),
                        'td_at_set': round(td, 2), 'used': ev.get('used', True)})
        self.iverson['screens'] = rec

    def to_dict(self):
        self.record_screens()
        d = super().to_dict()
        d['learnMeta']['iverson'] = self.iverson
        d['learnMeta']['taught'] = self.taught
        d['source'] = 'E2A Learn original teaching play (learn/lib/iverson.py on stagger/offball/spacing/mankit/playkit); man-to-man, FIBA half court.'
        d['notes'] = ['Generated by learn/lib/iverson.py (Iverson cut: two stationary elbow screens, cutter across the top).'] + d.get('notes', [])[1:]
        return d
