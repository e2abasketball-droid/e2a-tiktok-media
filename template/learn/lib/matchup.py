#!/usr/bin/env python3
"""E2A LEARN - MATCH-UP ZONE system (reusable, 2026-12-09, pilot E2AL-023 How to Attack a Matchup Zone).

ONE variant, written once, used by every play of a match-up lesson: the 2-3 MATCH-UP that mirrors the offensive set.

  match the set   from a 2-3 base the defence copies the offence's shape: vs a 1-2-2 one defender on the point (X1),
                  one on each wing (X2 right, X3 left: X3 is the 2-3's left forward stepping up), the back line X4 (left
                  corner / block) and X5 (right block / post)
  on the ball     pressure, like man-to-man: 1 m in front of the ball, between the ball and the rim
  off the ball    sink into the gaps, like a zone: off the man toward the ball, sagged toward the rim (two passes away =
                  deeper, in the lane)
  cutters         a perimeter defender FOLLOWS his cutter to the lane line, then HANDS him to the back-line defender of
                  that side ("YOURS!") and RETURNS to his area to pick up whoever fills it (exchange)
  baseline runner the back-line defender follows him across the lane, the other back-line defender picks him up on his side
  identification  follows all the way = man-to-man; never follows = zone; follows, then lets go = match-up

Defenders are SIMULATED BY RULE from the scripted offence: each defender has an assignment timeline (an attacker, or an
area spot while he returns) and a rule position (on ball / off ball / area); a pursuit filter (reaction, max speed,
max acceleration) moves him there, so late recoveries and long handoffs come from the rules, not from hand-made paths.
Overrides (`force`) cover screens (a screened defender stuck behind the screen) and deliberate mistakes.

Coach frame (playkit): sx metres right of the basket line, y from the baseline, rim (0, 1.575). Writes playkit plays
(same motion and ball rules), validated with validate_man.py (+ learn/tools/matchup_audit.py for the match-up rules).
"""
import math
from playkit import r3, RIM, OFF, DEF, R4
from mankit import MPlay

# the 1-2-2 set used in every example (O4 left corner, O5 right block) and the matched defence
SET122 = {'O1': (0.0, 8.9), 'O2': (5.0, 6.9), 'O3': (-5.0, 6.9), 'O4': (-6.85, 1.3), 'O5': (3.05, 1.95)}
LANE_X, FT_Y = 2.45, 5.8
AREA = {   # where each match-up defender lives (area anchor, used while he returns after a handoff)
    'X1': (0.0, 7.6), 'X2': (3.9, 6.2), 'X3': (-3.9, 6.2), 'X4': (-3.3, 2.2), 'X5': (2.6, 2.1)}
# traditional 2-3 zone anchors (shape never changes; only shifts with the ball). Same IDs: X1/X2 up, X3 low left,
# X4 low middle, X5 low right
ZONE23 = {'X1': (-1.9, 7.1), 'X2': (1.9, 7.1), 'X3': (-3.1, 2.7), 'X4': (0.0, 2.3), 'X5': (3.1, 2.7)}

NAMES = {'O1': 'Point', 'O2': 'Right wing', 'O3': 'Left wing', 'O4': 'Left corner', 'O5': 'Post (right block)'}
DNAMES = {'X1': 'Point defender', 'X2': 'Right-wing defender', 'X3': 'Left-wing defender', 'X4': 'Back line, left',
          'X5': 'Back line, right (post)'}


def _u(a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(vx, vy) or 1.0
    return vx / L, vy / L, L


def in_lane(p):
    return abs(p[0]) <= LANE_X and p[1] <= FT_Y


class MUPlay(MPlay):
    """mankit play + match-up assignments simulated by rule"""

    def __init__(self, pid, title, defence='matchup'):
        super().__init__(pid, title, concept='e2a-learn-matchup')
        self.defence = defence           # 'matchup' | 'man' | 'zone' (comparison plays)
        self.asg = {x: [] for x in DEF}  # [(t, kind, target)] kind 'man' (attacker id) | 'spot' (point) | 'zone' (anchor)
        self.forces = {x: [] for x in DEF}
        self.hard = {}
        self.exchanges = []
        self.calls = []
        self.react = {x: 0.16 for x in DEF}
        self.vmax = {x: 5.4 for x in DEF}
        self.tune = {}
        self.paint_sink = False           # opt-in: two passes away = in the lane (E2AL-024)
        self.avoid = 0.0                  # opt-in body avoidance in simulate() (E2AL-024 uses 0.7 m)

    # ------------------------------------------------------------------ offence helpers (lenient start like helpkit)
    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        t0 = max(t0, self.m[pid].t + 0.02) if t0 < self.m[pid].t else t0
        return super().move(pid, t0, pts, kind, dur, vmax, tag)

    def call(self, t, x, text):
        self.calls.append({'t': r3(t), 'player': x, 'text': text})

    # ------------------------------------------------------------------ assignments
    def match(self, t=0.0, pairs=None):
        """everyone guards the attacker in his area (default Xn -> On)"""
        for x in DEF:
            o = (pairs or {}).get(x, 'O' + x[1])
            self.assign(t, x, o)

    def assign(self, t, x, target, kind=None):
        k = kind or ('man' if isinstance(target, str) else 'spot')
        self.asg[x].append((t, k, target))
        if k == 'man':
            self.guard(x, target, t)

    def zone_all(self, t=0.0):
        for x in DEF:
            self.asg[x].append((t, 'zone', ZONE23[x]))

    def handoff(self, t, o, x_from, x_to, back_to=None, t_pick=None, call='YOURS!'):
        """x_from has followed cutter o to the lane line: at t he lets him go, x_to takes him; x_from returns to his area
        (back_to = a point, or an attacker id he picks up at t_pick)"""
        self.assign(t, x_to, o)
        self.assign(t, x_from, AREA[x_from] if back_to is None or not isinstance(back_to, str) else AREA[x_from], 'spot')
        if isinstance(back_to, tuple):
            self.asg[x_from][-1] = (t, 'spot', back_to)
        if isinstance(back_to, str):
            self.assign(t_pick if t_pick else t + 0.8, x_from, back_to)
        self.exchanges.append({'t': r3(t), 'cutter': o, 'from': x_from, 'to': x_to, 'returns': back_to if isinstance(back_to, str) else 'area'})
        if call:
            self.call(t - 0.1, x_from, call)
        self.marks.setdefault('handoff', r3(t))
        return t

    def force(self, x, t0, t1, pt, hard=False):
        """override: between t0 and t1 x wants to be at pt (screened, a deliberate mistake...). hard=True (opt-in):
        the point is not pushed off nearby attackers (a defender stopped on a screener's chest)"""
        self.forces[x].append((t0, t1, pt))
        if hard:
            self.hard.setdefault(x, []).append((t0, t1))

    # ------------------------------------------------------------------ simulation
    def _ball(self, t):
        """(ball point, holder or receiver) at t; during a pass: the receiver once the pass is in the air (defenders read
        the release)"""
        for e in self.ball:
            if e['type'] == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6:
                return self.m[e['player']].at(t), e['player']
            if e['type'] == 'pass' and e['t0'] - 1e-6 <= t <= e['t1'] + 1e-6:
                return self.m[e['to']].at(e['t1']), e['to']
            if e['type'] in ('shot', 'layup') and e['t0'] - 1e-6 <= t:
                return RIM, None
            if e['type'] == 'reb' and e['t0'] - 1e-6 <= t <= e['t1'] + 1e-6:
                return self.m[e['player']].at(t), e['player']
        last = self.ball[-1] if self.ball else None
        if last and last['type'] == 'hold':
            return self.m[last['player']].at(t), last['player']
        return RIM, None

    def _current(self, x, t):
        cur = None
        for a in self.asg[x]:
            if a[0] <= t + 1e-9:
                cur = a
        return cur

    def rule_pos(self, x, t):
        for t0, t1, pt in self.forces[x]:
            if t0 <= t <= t1:
                return pt(t) if callable(pt) else pt
        tr = max(0.0, t - self.react[x])
        B, bh = self._ball(tr)
        a = self._current(x, t)
        if a is None:
            return self.m[x].at(0)
        _, kind, tgt = a
        if kind == 'zone':                                   # traditional zone: anchor shifted toward the ball
            A = tgt
            sx, sy = 0.36 * (B[0] - A[0]), 0.22 * (B[1] - A[1])
            P = (A[0] + max(-2.2, min(2.2, sx)), A[1] + max(-1.2, min(1.4, sy)))
            if x in ('X1', 'X2') and bh is not None and abs(B[0]) < 1.6 and B[1] > 7.0:   # 2-3 vs one guard: split the point
                return (B[0] + (-1.4 if x == 'X1' else 1.4), B[1] - 1.55)
            if bh is not None and math.hypot(B[0] - A[0], B[1] - A[1]) < 3.6 and self._nearest_zone(B, tr) == x:
                ux, uy, L = _u(B, RIM)
                return (B[0] + ux * 1.05, B[1] + uy * 1.05)
            return P
        if kind == 'spot':
            ux, uy, L = _u(tgt, B)
            k = min(1.0, 0.18 * L)
            return (tgt[0] + ux * k, tgt[1] + uy * k)
        tu0 = self.tune.get(x, {})
        lead = tu0.get('lead', 0.0) if tu0.get('t0', 0.0) <= t else 0.0
        M = self.m[tgt].at(tr + lead)                      # 'lead': the receiving defender reads where the cutter goes
        if bh == tgt:                                        # on the ball: pressure, between the ball and the rim
            ux, uy, L = _u(M, RIM)
            d = self.tune.get(x, {}).get('onball', getattr(self, 'onball_gap', 0.95)) if L > 2.2 else 0.7
            if L > 2.2 and any(e['type'] == 'pass' and e['to'] == tgt and e['t0'] - 1e-6 <= t <= e['t1'] + 0.05 for e in self.ball):
                d = max(d, 1.35)                             # closing out while the ball is in the air: arrives under control, out of the pass's line
            return (M[0] + ux * d, M[1] + uy * d)
        ux, uy, Lb = _u(M, B)                                # off the ball: off the man toward the ball, sagged
        rx, ry, Lr = _u(M, RIM)
        tu = self.tune.get(x, {})
        if tu.get('t0', 0.0) > t:
            tu = {}
        if Lb < 7.0:
            a_, b_ = tu.get('a1', 0.2), tu.get('b1', 0.85)
        else:
            a_, b_ = tu.get('a2', 0.3), tu.get('b2', 1.5)
        M2 = self.m[tgt].at(tr + 0.2)
        if Lr < 3.2 and math.hypot(M2[0] - M[0], M2[1] - M[1]) < 0.3:   # a (standing) post: side / 3/4 front, not deep
            a_, b_ = 0.16, 0.35
        sh = min(Lb * a_, tu.get('shift', 2.0 if Lb >= 7.0 else 1.4))   # toward the ball: capped (a cutter's defender
        P = (M[0] + ux * sh + rx * b_, M[1] + uy * sh + ry * b_)        # stays on his man's line, it does not jump away)
        dx, dy = P[0] - M[0], P[1] - M[1]
        L = math.hypot(dx, dy)
        cap = tu.get('cap', 3.0)
        if L > cap:
            P = (M[0] + dx / L * cap, M[1] + dy / L * cap)
        # (E2AL-024, additive) the ball pull and the rim pull can cancel (man above the ball line, e.g. at the elbow
        # with the ball on the wing): the defender then stood ON his man (0.4 m, body overlap). Off the ball he keeps
        # at least min_off metres (opt-in: self.min_off_default or tune 'min_off'), along the same direction (rim side when the two cancel completely).
        mo = tu.get('min_off', 0.0 if (Lr < 3.2 or not getattr(self, 'min_off_default', False)) else 1.0)
        if mo and L < mo:
            ex, ey = (dx / L, dy / L) if L > 0.15 else ((rx + ux) / (math.hypot(rx + ux, ry + uy) or 1), (ry + uy) / (math.hypot(rx + ux, ry + uy) or 1))
            P = (M[0] + ex * mo, M[1] + ey * mo)
        if self.paint_sink and not tu.get('no_sink'):
            # (E2AL-024, opt-in) TWO PASSES AWAY = IN THE PAINT: the weak side sinks into the lane (|x| <= 1.9 m) and
            # protects the rim; a weak-side corner / low defender becomes the rim protector. Blended in smoothly between
            # 6 and 8 m from the ball (and away from the rim area) so the target never jumps.
            sm = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1.0, max(0.0, u)))
            w = sm((Lb - 6.0) / 2.0) * sm((Lr - 2.7) / 1.0)
            if w > 0:
                S = (max(-1.9, min(1.9, M[0] * 0.35)), max(2.2, min(5.0, M[1] * 0.55 + 1.2)))
                P = (P[0] + (S[0] - P[0]) * w, P[1] + (S[1] - P[1]) * w)
        # (E2AL-053 V3, opt-in self.top_floor = {defender: y}) TOP DEFENDERS STAY UP: a top-line defender (X1-X3) goes
        # with his man while he crosses his area, but never below his area's floor: once the cutter goes deeper he is the
        # back line's man (hand-off) and the top defender is already back up, at the elbow / free-throw-line level.
        fy = (getattr(self, 'top_floor', None) or {}).get(x)
        if fy is not None:
            P = (P[0], max(fy, P[1]))
        return (P[0], max(0.75, P[1]))

    def _clear(self, x, D, t, done, i, r_off=1.05, r_def=1.15):
        """keep the rule position off every body: attackers (r_off, looking 0.15 s ahead) and the defenders already
        simulated (r_def)"""
        bodies = [(self.m[o].at(t + la), r_off) for o in OFF for la in (0.0, 0.2, 0.4)] + [((w[min(i, len(w) - 1)][1], w[min(i, len(w) - 1)][2]), r_def) for w in done.values()]
        for _ in range(3):
            for b, r in bodies:
                dx, dy = D[0] - b[0], D[1] - b[1]
                L = math.hypot(dx, dy)
                if L < r:
                    if L < 1e-6:
                        dx, dy, L = RIM[0] - b[0], RIM[1] - b[1], math.hypot(RIM[0] - b[0], RIM[1] - b[1]) or 1
                    D = (b[0] + dx / L * r, b[1] + dy / L * r)
        return D

    def _nearest_zone(self, B, t):
        return min(DEF, key=lambda x: math.hypot(ZONE23[x][0] - B[0], ZONE23[x][1] - B[1]))

    def simulate(self, END=None, dt=0.02, amax=9.0, tau=0.22, settle=0.0):
        """pursuit filter over the whole play: every defender moves toward his rule position with a reaction delay
        (in rule_pos), a speed cap and an acceleration cap. Writes the defenders' tracks (coach frame) and run
        segments (for the 'no stance while running' action rule)."""
        END = END or self.END
        n = int(math.ceil(END / dt))
        done = {}
        for x in DEF:
            p = self.rule_pos(x, 0.0)
            v = (0.0, 0.0)
            wp = [[0.0, R4(p[0]), R4(p[1])]]
            runs, run0 = [], None
            for i in range(1, n + 1):
                t = min(END, i * dt)
                if i == n - 1 and END - t < 0.012:
                    continue
                D = self.rule_pos(x, min(t, END - settle) if settle else t)   # (E2AL-024) settle: targets frozen at the end -> at rest
                na = getattr(self, 'no_avoid', {})      # (E2AL-024) no_avoid {x: (t0, t1)}: scripted contact with ATTACKERS
                av = self.avoid                         # (box-out seal, help stop); teammates are still avoided
                offs = () if (x in na and na[x][0] <= t <= na[x][1]) else OFF
                if av:
                    # (E2AL-024, opt-in self.avoid) steer around bodies: the target is pushed away from any body inside the
                    # margin (smooth, through the same speed / acceleration caps; the hard push below is only a fallback)
                    for q, rr in [(self.m[o].at(t), self.avoid) for o in offs] + [((w[min(i, len(w) - 1)][1], w[min(i, len(w) - 1)][2]), getattr(self, 'avoid_team', self.avoid + 0.15)) for w in done.values()]:
                        ex, ey = p[0] - q[0], p[1] - q[1]
                        dd = math.hypot(ex, ey)
                        m_ = rr + 0.35
                        if 1e-6 < dd < m_:
                            k = (m_ - dd) * 2.2
                            D = (D[0] + ex / dd * k, D[1] + ey / dd * k)
                elif not any(a <= t <= b for a, b in self.hard.get(x, ())):
                    D = self._clear(x, D, t, done, i)
                vd = ((D[0] - p[0]) / tau, (D[1] - p[1]) / tau)
                if not settle and t > END - 1.0:              # the clip ends: everyone settles (no stop on the last frame)
                    f = max(0.0, (END - 0.4 - t) / 0.6)
                    vd = (vd[0] * f, vd[1] * f)
                sp = math.hypot(*vd)
                vm = self.vmax[x]
                if sp > vm:
                    vd = (vd[0] / sp * vm, vd[1] / sp * vm)
                # bodies never pass through each other: repulsion (velocity) from anyone closer than 1.15 m, looking
                # 0.2 s ahead; the acceleration cap below keeps it smooth
                for b in [self.m[o].at(t + 0.2) for o in OFF] + [(w[min(i + 10, len(w) - 1)][1], w[min(i + 10, len(w) - 1)][2]) for w in done.values()]:
                    dx, dy = p[0] + v[0] * 0.2 - b[0], p[1] + v[1] * 0.2 - b[1]
                    L = math.hypot(dx, dy)
                    if 1e-6 < L < 0.98:
                        k = 10.0 * (0.98 - L) / 0.98
                        vd = (vd[0] + dx / L * k, vd[1] + dy / L * k)
                dv = (vd[0] - v[0], vd[1] - v[1])
                a = math.hypot(*dv) / dt
                if a > amax:
                    dv = (dv[0] / a * amax, dv[1] / a * amax)
                v = (v[0] + dv[0], v[1] + dv[1])
                p = (p[0] + v[0] * dt, p[1] + v[1] * dt)
                if av:
                    # (E2AL-024, opt-in) bodies never pass through each other: a defender is pushed out radially from
                    # any attacker and any already-simulated defender closer than `avoid` metres (he goes around)
                    for q, rr in [(self.m[o].at(t), self.avoid) for o in offs] + [((w[min(i, len(w) - 1)][1], w[min(i, len(w) - 1)][2]), getattr(self, "avoid_team", self.avoid + 0.15)) for w in done.values()]:
                        ex, ey = p[0] - q[0], p[1] - q[1]
                        dd = math.hypot(ex, ey)
                        if dd < rr - 0.1:
                            rr = rr - 0.1
                            if dd < 1e-6:
                                ex, ey, dd = 0.0, -1.0, 1.0
                            p = (q[0] + ex / dd * rr, q[1] + ey / dd * rr)
                else:
                    for b in [self.m[o].at(t) for o in OFF] + [(w[min(i, len(w) - 1)][1], w[min(i, len(w) - 1)][2]) for w in done.values()]:
                        dx, dy = p[0] - b[0], p[1] - b[1]
                        L = math.hypot(dx, dy)
                        if 1e-6 < L < 0.86:
                            k = min(0.86 - L, 2.5 * dt)
                            p = (p[0] + dx / L * k, p[1] + dy / L * k)
                q = (max(-7.0, min(7.0, p[0])), max(0.5, p[1]))
                if q != p:                                    # on the line: that velocity component is gone (no bounce)
                    v = (0.0 if q[0] != p[0] else v[0], 0.0 if q[1] != p[1] else v[1])
                p = q
                wp.append([R4(t), R4(p[0]), R4(p[1])])
                spd = math.hypot(*v)
                if spd > 3.0 and run0 is None:
                    run0 = t
                elif spd < 2.4 and run0 is not None:
                    if t - run0 > 0.3:
                        runs.append((run0, t))
                    run0 = None
            if run0 is not None and END - run0 > 0.3:
                runs.append((run0, END))
            mv = self.m[x]
            mv.wp, mv.pos, mv.t = wp, p, END
            done[x] = wp
            mv.moves = [{'kind': 'run', 't0': r3(a), 't1': r3(b), 'L': 0, 'peak': 0, 'tag': 'rule'} for a, b in runs]
        return END

    # ------------------------------------------------------------------ output
    def to_dict(self):
        d = super().to_dict()
        for p in d['players']:
            if p['team'] == 'O':
                p['role'] = self.roles.get(p['id'], NAMES[p['id']])
            else:
                p['role'] = self.roles.get(p['id'], DNAMES[p['id']])
        d['source'] = 'E2A Learn original teaching play (learn/lib/matchup.py on playkit/mankit); 2-3 match-up zone (mirrors the set, cutters handed off at the lane line), FIBA half court.'
        d['learnMeta']['matchup'] = {'defence': self.defence, 'assign': {x: [[r3(a[0]), a[1], a[2] if isinstance(a[2], str) else [r3(a[2][0]), r3(a[2][1])]] for a in v] for x, v in self.asg.items()},
                                     'exchanges': self.exchanges, 'forces': {x: [[r3(a), r3(b)] for a, b, _ in v] for x, v in self.forces.items() if v}}
        d['learnMeta']['calls'] = self.calls
        spots = []
        for x, v in self.asg.items():
            v = sorted(v, key=lambda a: a[0])
            for j, a in enumerate(v):
                if a[1] == 'spot':
                    t1 = v[j + 1][0] if j + 1 < len(v) else self.END
                    spots.append({'x': x, 't0': r3(a[0]), 't1': r3(t1), 'at': [r3(-a[2][0]), r3(a[2][1])]})
        d['learnMeta']['areaSpots'] = spots      # engine frame; validate_man: a defender returning to his area
        if self.defence == 'zone':
            d['learnMeta']['man'], d['learnMeta']['guardLog'] = {}, []
        d['notes'] = ['Generated by learn/lib/matchup.py (2-3 match-up, rule-simulated defence).'] + self.notes
        return d
