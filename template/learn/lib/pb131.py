#!/usr/bin/env python3
"""E2A LEARN - OFFENCE KIT vs the 1-3-1 THREE-QUARTER COURT PRESS (reusable, 2026-12-10, pilot E2AL-049 "Breaking the
1-3-1 Three-Quarter Court Press"; defensive reference = E2AL-045 "The 1-3-1 Three-Quarter Court Press", kit
learn/lib/press131.py, imported and never copied).

Same pattern as pb122.py (E2AL-026) and pb221.py (E2AL-011): the defenders always run ONE rule set (press131 states with
settled spots, side +1 = ball on the right, side -1 mirrors and swaps X2 <-> X4); a lesson's defensive choice is a named
state or a logged override (learnMeta.press). Offence side = pressbreak.PBPlay (E2AL-006: stance shuffle, sprint cap,
keep_safety, pbMeta for validate_pb.py). validate_press131.py (E2AL-045) runs on every E2AL-049 play.

Numbering = E2AL-045 / zone131 (one 1-3-1 language): X1 FRONT · X2 LEFT wing · X3 MIDDLE · X4 RIGHT wing · X5 SAFETY.
Offence (E2AL-006 numbering kept): O4 inbounder (steps in as the trailer / back support), O1 right receiver, O2 left
receiver (both high and wide), O3 the middle (behind the front defender, in front of the middle line), O5 deep (occupies
the safety).

The 1-3-1 3/4 press seen by the offence:
  three lines   front (X1, pick-up at the far free-throw line), middle line (X2 X3 X4 across the court near half court),
                safety (X5, frontcourt).
  two SEAMS     in the middle line, between each wing and the middle defender (SEAM_R / SEAM_L): the receiving spots
                behind the front defender, in front of the middle line, never straight behind a defender.
  the trap      sideline, before half court (ball |sx| >= 4.8, 14.6-19 m): X1 from behind + the ball-side wing from the
                front; the centre line (FIBA 30), the 8 s (FIBA 28) and the 5 s closely guarded (FIBA 27) help them.
Reusable helpers: setup131pb(...), first_catch131(...), seam(P, t, side), escape windows (WINDOWS), drib(...), face(...).
"""
import math

from playkit import r3, R4, catmull, arclen
from pressbreak import PBPlay, S
from press131 import Press131Play, press131_spots, trap_spots131, ROLE131, LINES131  # noqa: F401  (E2AL-045 rule set)

# offence alignment vs the 1-3-1 3/4 chosen by E2AL-049 (the lesson's own spacing): receivers high and wide (the inbound is
# allowed: catch high, off the sideline, never the corner); O3 behind the front defender, in front of the middle line;
# O5 deep in the frontcourt, on the side away from the first catch, holding the safety
OFF_SET131PB = {'O4': (1.35, 28.75), 'O1': (4.6, 24.8), 'O2': (-4.6, 24.8), 'O3': (-0.4, 19.6), 'O5': (-2.6, 10.2)}
SAFE = (1.2, 25.6)                      # inbounder after stepping in: the trailer / back support
SPOTS131 = {
    'INB': OFF_SET131PB['O4'], 'SAFE_R': SAFE, 'SAFE_L': (-SAFE[0], SAFE[1]),
    'REC_R': OFF_SET131PB['O1'], 'REC_L': OFF_SET131PB['O2'], 'MID': OFF_SET131PB['O3'], 'DEEP': OFF_SET131PB['O5'],
    'CATCH_R': (4.6, 24.4), 'CATCH_L': (-4.6, 24.4),       # first catch: high, wide, off the sideline
    'SEAM_R': (2.7, 19.4), 'SEAM_L': (-2.7, 19.4),         # between a wing and the middle defender, behind X1
    'UPLINE_R': (6.3, 12.6), 'UPLINE_L': (-6.3, 12.6),     # up the sideline, past the trap (frontcourt side)
    'LANE_R': (5.4, 7.4), 'LANE_L': (-5.4, 7.4),           # wide frontcourt lanes
}
ALIGN131 = {
    'balanced': {'O4': 'INB', 'O1': 'REC_R', 'O2': 'REC_L', 'O3': 'MID', 'O5': 'DEEP'},
    # mistake: nobody in the middle, everybody outside the press
    'outside': {'O4': 'INB', 'O1': (5.0, 25.0), 'O2': (-5.2, 24.6), 'O3': (-6.2, 18.6), 'O5': (6.0, 10.4)},
    # mistake: O3 straight behind the middle defender (no passing lane)
    'hidden': {'O4': 'INB', 'O1': 'REC_R', 'O2': 'REC_L', 'O3': (0.3, 15.2), 'O5': 'DEEP'},
}
# escape windows around a trapped ball handler on the right sideline (ball ~ (6.1, 16.6)): short outlet BEHIND (pass back,
# conceded by the press), the MIDDLE (behind X1, in front of X3), UP THE SIDELINE (past the trap, beyond X4)
WINDOWS_R = {'behind': (4.2, 20.4), 'middle': (2.0, 18.6), 'line': (6.4, 12.4)}


def S4(p):
    return SPOTS131[p] if isinstance(p, str) and p in SPOTS131 else S(p)


def mirror(p):
    return (-p[0], p[1])


def windows(side=1):
    return dict(WINDOWS_R) if side > 0 else {k: mirror(v) for k, v in WINDOWS_R.items()}


def seam(P, t, side=1):
    """centre of the ball-side seam of the middle line at t: between the wing and X3, 2.2 m above (behind X1 side) the
    middle line"""
    wing = 'X4' if side > 0 else 'X2'
    a, b = P.pos(wing, t), P.pos('X3', t)
    return (r3((a[0] + b[0]) / 2), r3(max(a[1], b[1]) + 2.2))


def drib(p, pid, t0, t1, pts, kind='run', mark=None):
    """dribble with the library's realistic pace (<= 1.4 m per bounce, ballhandling_audit SHORT)"""
    s0 = max(t0, p.m[pid].t + 0.02)
    L = arclen(catmull([p.m[pid].pos] + [tuple(q) for q in pts]))[-1]
    dur = max(t1 - t0, 1.875 * L / 6.2, (L / 1.25 + 0.6) / 2)
    return p.dribble(pid, r3(s0), r3(s0 + dur), pts, kind, mark=mark)


def face(p, pid, t, dt=0.5, to='rim'):
    p.act(pid, {'type': 'face', 'face': to, 'from': r3(t), 'to': r3(t + dt)})


def _clamped(t, y):
    """port of src/tactical/play.ts clamped(): C2 cubic spline second derivatives, y'(t0) = y'(tn) = 0"""
    n = len(t)
    if n < 2:
        return [0.0]
    h = [t[i + 1] - t[i] for i in range(n - 1)]
    a, b, c, d = [0.0] * n, [0.0] * n, [0.0] * n, [0.0] * n
    b[0], c[0], d[0] = 2 * h[0], h[0], 6 * ((y[1] - y[0]) / h[0])
    for i in range(1, n - 1):
        a[i], b[i], c[i] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        d[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    a[n - 1], b[n - 1], d[n - 1] = h[n - 2], 2 * h[n - 2], 6 * (0 - (y[n - 1] - y[n - 2]) / h[n - 2])
    for i in range(1, n):
        w = a[i] / b[i - 1]
        b[i] -= w * c[i - 1]
        d[i] -= w * d[i - 1]
    M = [0.0] * n
    M[n - 1] = d[n - 1] / b[n - 1]
    for i in range(n - 2, -1, -1):
        M[i] = (d[i] - c[i] * M[i + 1]) / b[i]
    return M


def engine_at(wp):
    """the position function the renderer uses (play.ts posAt: clamped spline per moving run, stops split runs)"""
    same = lambda p, q: abs(p[1] - q[1]) < 1e-6 and abs(p[2] - q[2]) < 1e-6
    runs, cur = [], [wp[0]]
    for k in wp[1:]:
        if same(k, cur[-1]):
            if len(cur) >= 2:
                runs.append(cur)
            cur = [k]
        else:
            cur.append(k)
    if len(cur) >= 2:
        runs.append(cur)
    R = []
    for r in runs:
        T = [k[0] for k in r]
        X = [[k[1] for k in r], [k[2] for k in r]]
        R.append((T, X, [_clamped(T, X[0]), _clamped(T, X[1])]))

    def at(t):
        if t <= wp[0][0]:
            return (wp[0][1], wp[0][2])
        if t >= wp[-1][0]:
            return (wp[-1][1], wp[-1][2])
        for T, X, M in R:
            if T[0] <= t <= T[-1]:
                i = 0
                while i < len(T) - 2 and t > T[i + 1]:
                    i += 1
                h = T[i + 1] - T[i]
                A, B = (T[i + 1] - t) / h, (t - T[i]) / h
                return tuple(A * X[k][i] + B * X[k][i + 1] + ((A ** 3 - A) * M[k][i] + (B ** 3 - B) * M[k][i + 1]) * h * h / 6
                             for k in (0, 1))
        prev = [k for k in wp if k[0] <= t][-1]
        return (prev[1], prev[2])
    return at


class PB131Play(PBPlay, Press131Play):
    """PBPlay (E2AL-006 offence kit) whose defenders run the 1-3-1 3/4 press rules (press131, E2AL-045).
    MRO: PBPlay -> Press131Play -> PressPlay: move() keeps the sprint cap, finish() adds the stance shuffle and keep_safety,
    press131 / trap131p / trap_mark / zone131 come from E2AL-045 unchanged."""

    def __init__(self, pid, title, concept='e2a-learn-pressbreak-131'):
        super().__init__(pid, title, concept=concept)
        self.safety = 'X5'
        self.alive_merge = True     # pressbreak.alive: a run of standing keys = one pause
        self.retreat_face = True    # playkit._actions: a defender sprinting back to his basket turns and runs
        self.safety_from = 0.0

    def press131(self, t_rel, state, side=1, over=None, only=None, kinds=None, react=None, vmax=None, spots=None, min_move=0.35):
        """E2AL-045 press131 unchanged, except: a defender whose settled spot is < min_move m away keeps his spot (no
        0.2 m 'adjust' steps): the pause is then animated by the stance shuffle (pressbreak.alive), which keeps every
        defender visibly active (validate_pb 'defence active')."""
        sp = dict(spots) if spots else press131_spots(state, side)
        sp.update(over or {})
        sp = {x: v for x, v in sp.items() if math.hypot(v[0] - self.m[x].pos[0], v[1] - self.m[x].pos[1]) >= min_move}
        return Press131Play.press131(self, t_rel, state, side, only=only, kinds=kinds, react=react, vmax=vmax, spots=sp)

    def finish(self, end=None, tail=1.2):
        E = super(PBPlay, self).finish(end, tail)
        if self.safety:
            self.keep_safety(pid=self.safety, t0=self.safety_from)
        self.alive()
        self.safety_sway(self.safety or 'X5')
        return E

    def safety_sway(self, pid='X5', amp=0.3, per=2.4, step=0.04):
        """the deep safety shades side to side (amp m, period per s; slow enough that a 0.04 s polyline stays < 22 m/s2) wherever his own track moves < 0.3 m inside a
        1.5 s window while the ball is live in the backcourt: a reading safety is never a statue (validate_pb
        'defence active'). Applied with a smooth envelope; elsewhere the track is unchanged."""
        mv = self.m[pid]
        tend = max(self.END, mv.wp[-1][0])
        n = int(tend / step) + 1
        ts = [round(i * step, 4) for i in range(n)]
        at = engine_at(mv.wp)
        P = [at(t) for t in ts]
        live, lazy = [], []
        alive_ = True
        stop = min([self.marks[k] for k in ('long', 'broken', 'beat') if k in self.marks] + [tend])
        t_in = self.marks.get('inbound_c', self.marks.get('catch', 0.0))
        for t in ts:
            h = self.holder_at(t)
            if t > stop or (h and h.startswith('O') and self.pos(h, t)[1] < 14.0):
                alive_ = False
            live.append(alive_ and t >= t_in)
        w = int(1.5 / step)
        for i in range(n):
            j = min(n - 1, i + w)
            m = max(math.hypot(P[k][0] - P[i][0], P[k][1] - P[i][1]) for k in range(i, j + 1))
            lazy.append(live[i] and m < 0.3)
        env = [0.0] * n
        for i in range(n):
            if lazy[i]:
                for k in range(max(0, i - 10), min(n, i + w + 11)):
                    if live[k]:
                        env[k] = 1.0
        for _ in range(30):
            env = [(env[max(0, i - 1)] + env[i] + env[min(n - 1, i + 1)]) / 3 for i in range(n)]
        sm = lambda u: u * u * (3 - 2 * u)
        env = [e * sm(max(0.0, min(1.0, (t - t_in) / 0.6))) * sm(max(0.0, min(1.0, (tend - 0.5 - t) / 1.0)))
               for e, t in zip(env, ts)]
        env = [e if e >= 1e-3 else 0.0 for e in env]
        if max(env) < 1e-3:
            return
        # inside the sway window the base track is low-passed (gaussian, ~0.15 s) so the 0.04 s keys carry no corner
        S = P
        for _ in range(28):
            S = [[(S[max(0, i - 1)][k] + 2 * S[i][k] + S[min(n - 1, i + 1)][k]) / 4 for k in (0, 1)] for i in range(n)]
        E = lambda t: env[min(n - 1, max(0, int(round(t / step))))]
        keep = [list(k) for k in mv.wp if E(k[0]) == 0.0]
        add = []
        for i, (t, e) in enumerate(zip(ts, env)):
            if e > 0.0:
                b = min(1.0, 3 * e)
                x = P[i][0] + (S[i][0] - P[i][0]) * b + e * amp * math.sin(2 * math.pi * (t - t_in) / per)
                y = P[i][1] + (S[i][1] - P[i][1]) * b
                add.append([R4(t), R4(x), R4(y)])
        mv.wp = sorted(keep + add, key=lambda k: k[0])

    def to_dict(self):
        d = super().to_dict()
        d['press'] = {'type': '1-3-1 three-quarter', 'side': 'offence', 'safety': self.safety}
        for p in d['players']:
            if p['id'] in ROLE131:
                p['role'] = ROLE131[p['id']]
        d['concept'] = 'e2a-learn-pressbreak-131'
        return d


def setup131pb(pid, title, side=1, off=None, deff=None, ball='O4', align='balanced'):
    """balanced alignment vs the 1-3-1 3/4 SET; side -1 = thrower-in on the left (numbering kept)"""
    p = PB131Play(pid, title)
    o = {k: S4(v) for k, v in ALIGN131[align].items()}
    if side < 0:
        o['O4'] = (-o['O4'][0], o['O4'][1])
    o.update({k: S4(v) for k, v in (off or {}).items()})
    dd = press131_spots('SET', 1)
    dd.update(deff or {})
    deepest = min(o.values(), key=lambda q: q[1])
    if not (deff and 'X5' in deff):          # the safety starts 1.6 m deeper than the deepest attacker (E2AL-045 SET)
        sx, sy = dd['X5']
        dd['X5'] = (sx, r3(min(sy, deepest[1] - 1.6)))
    p.start(o, dd, ball=ball)
    return p


def first_catch131(p, t0=0.15, spot='CATCH_R', rec='O1', side=1, react=None, over=None, step='SAFE_R'):
    """receiver steps to the catch spot (the 3/4 press allows it), throw-in, catch facing the court; the press goes PICKUP"""
    arr = p.move(rec, t0, [S4(spot)], 'jog', tag='to the catch')
    rel = r3(max(0.9, arr - 0.45))
    st = S4(step)
    c = p.inbound('O4', rec, rel, style='chest', step_in=(st if side > 0 else mirror(st)) if step else None)
    p.press131(rel, 'PICKUP', side, react=react, over=over)
    face(p, rec, c + 0.05)
    p.mark('catch', c)
    return rel, c
