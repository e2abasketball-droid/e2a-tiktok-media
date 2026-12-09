#!/usr/bin/env python3
"""E2A LEARN - man-to-man / screening play kit (additive, 2026-12-08, pilot E2AL-003 Spain Pick and Roll).

Extends learn/lib/playkit.py (zone lessons) for MAN-TO-MAN actions: timed tracks, ball screens and back screens with a
recorded contact (screener stationary = legal), rolls, switches, hedges, help and recover. playkit.py is not changed.

Coach frame as in playkit (sx metres right of the basket line seen from half court, y from the baseline, rim (0, 1.575)).
Each defender Xn guards On by default (`man`), changed by p.guard() when the defence switches.

  P = MPlay('e2al3-r1', 'Read 1')
  P.start({'O1': (0, 9.0), ...}, {'X1': (0, 8.15), ...})
  P.timed('O5', [(0.30, (1.8, 6.8)), (0.94, (0.78, 8.06)), (1.40, (0.78, 8.06))])    # (t, (sx, y)); repeated point = stop
  P.screen('O5', 'X1', 0.94, 1.40, contact=1.22, kind='ball')
  P.dribble_to(2.55)                                     # live dribble by the holder until the pass
  c = P.pass_('O1', 'O5', 2.55, style='bounce', lead=True)
  P.layup('O5', c)
  P.write()
Validator: learn/lib/validate_man.py (generic checks of validate.py + screens, assignments, open claims).
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import Play, OFF, DEF, R4, r3, RIM  # noqa: E402

DT = 0.04


def _clamped(ts, vs):
    """clamped cubic spline (zero velocity at both ends, C2 inside) -> function f(t)"""
    n = len(ts) - 1
    if n == 1:
        a, b, ta, tb = vs[0], vs[1], ts[0], ts[1]
        return lambda t: a + (b - a) * (lambda u: 3 * u * u - 2 * u ** 3)(min(1.0, max(0.0, (t - ta) / (tb - ta))))
    h = [ts[i + 1] - ts[i] for i in range(n)]
    # tridiagonal system for the second derivatives M (clamped: S'(t0) = S'(tn) = 0)
    A = [[0.0] * (n + 1) for _ in range(n + 1)]
    r = [0.0] * (n + 1)
    A[0][0], A[0][1] = 2 * h[0], h[0]
    r[0] = 6 * ((vs[1] - vs[0]) / h[0])
    A[n][n - 1], A[n][n] = h[n - 1], 2 * h[n - 1]
    r[n] = 6 * (0 - (vs[n] - vs[n - 1]) / h[n - 1])
    for i in range(1, n):
        A[i][i - 1], A[i][i], A[i][i + 1] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        r[i] = 6 * ((vs[i + 1] - vs[i]) / h[i] - (vs[i] - vs[i - 1]) / h[i - 1])
    # Thomas algorithm
    c, d = [0.0] * (n + 1), [0.0] * (n + 1)
    for i in range(n + 1):
        lo = A[i][i - 1] if i > 0 else 0.0
        den = A[i][i] - lo * (c[i - 1] if i > 0 else 0.0)
        c[i] = (A[i][i + 1] / den) if i < n else 0.0
        d[i] = (r[i] - lo * (d[i - 1] if i > 0 else 0.0)) / den
    M = [0.0] * (n + 1)
    M[n] = d[n]
    for i in range(n - 1, -1, -1):
        M[i] = d[i] - c[i] * M[i + 1]

    def f(t):
        if t <= ts[0]:
            return vs[0]
        if t >= ts[n]:
            return vs[n]
        i = max(0, min(n - 1, next(k for k in range(n) if ts[k + 1] >= t)))
        a, b = ts[i + 1] - t, t - ts[i]
        return (M[i] * a ** 3 + M[i + 1] * b ** 3) / (6 * h[i]) + (vs[i] / h[i] - M[i] * h[i] / 6) * a + (vs[i + 1] / h[i] - M[i + 1] * h[i] / 6) * b
    return f


def _build(keys, dt=DT):
    """keys [(t, x, y)] -> dense [(t, x, y)]: stretches between stops (repeated points, the first and the last key) are
    clamped cubic splines in time (C2: no acceleration jumps inside a run, zero speed at every stop)"""
    out = [keys[0]]
    i, n = 0, len(keys)
    while i < n - 1:
        eq = lambda a, b: abs(a[1] - b[1]) < 1e-6 and abs(a[2] - b[2]) < 1e-6
        long_ = lambda a, b: b[0] - a[0] > 1.2       # a long, slow interval (drift) is its own eased segment
        j = i + 1
        if not eq(keys[i], keys[j]) and not long_(keys[i], keys[j]):
            while j < n - 1 and not eq(keys[j + 1], keys[j]) and not long_(keys[j], keys[j + 1]):
                j += 1
        seg = keys[i:j + 1]
        same = all(abs(k[1] - seg[0][1]) < 1e-6 and abs(k[2] - seg[0][2]) < 1e-6 for k in seg)
        ts = [k[0] for k in seg]
        fx = _clamped(ts, [k[1] for k in seg])
        fy = _clamped(ts, [k[2] for k in seg])
        m = max(1, int(round((ts[-1] - ts[0]) / dt)))
        for k in range(1, m + 1):
            t = ts[0] + (ts[-1] - ts[0]) * k / m
            out.append((t, seg[0][1], seg[0][2]) if same else (t, fx(t), fy(t)))
        i = j
    return out


class MPlay(Play):
    def __init__(self, pid, title, concept='e2a-learn-man'):
        super().__init__(pid, title, concept)
        self.screens = []
        self.man = {f'X{i}': f'O{i}' for i in range(1, 6)}
        self.guard_log = []
        self.roles = {}
        self.flags = {}

    def start(self, off, deff, ball='O1'):
        super().start(off, deff, ball)
        return self

    # ---------------------------------------------------------------- tracks
    def timed(self, pid, pts, t_from=None):
        """append timed points [(t, (sx, y))]; the whole track of pid is rebuilt from all its keys (one smooth curve
        across calls; a repeated point or a gap in time = a stop)"""
        mv = self.m[pid]
        if not hasattr(mv, 'keys'):
            mv.keys = [(mv.wp[0][0], mv.wp[0][1], mv.wp[0][2])]
            for w in mv.wp[1:]:
                mv.keys.append(tuple(w))
        last = mv.keys[-1]
        t0 = last[0] if t_from is None else t_from
        if pts and pts[0][0] > last[0] + 0.02 and t_from is None:
            pass
        for t, p in pts:
            assert t > mv.keys[-1][0] + 1e-6, (pid, 'times must increase', t, mv.keys[-1])
            mv.keys.append((t, p[0], p[1]))
        dense = _build(mv.keys)
        mv.wp = [[R4(t), R4(x), R4(y)] for t, x, y in dense]
        mv.pos, mv.t = (mv.keys[-1][1], mv.keys[-1][2]), mv.keys[-1][0]
        return mv.t

    def hold_until(self, pid, t):
        """explicit stop: the player stays where he is until t"""
        mv = self.m[pid]
        if not hasattr(mv, 'keys'):
            self.timed(pid, [])
        k = mv.keys[-1]
        if t > k[0] + 1e-6:
            self.timed(pid, [(t, (k[1], k[2]))])

    def stay(self, pid, t):
        self.m[pid].hold(t)

    # ---------------------------------------------------------------- ball
    def dribble_to(self, t, pid=None, hand=None):
        """the holder keeps a live dribble until t (moving or not); hand -1/+1 fixes the hand (auto rules leave it)"""
        pid = pid or self.holder
        assert pid == self.holder
        if t > self.tb + 1e-6:
            ev = {'type': 'hold', 'player': pid, 'from': r3(self.tb), 'to': r3(t), 'dribble': True}
            if hand in (1, -1):
                ev.update(hand=hand, handSet=True)
            elif hand == 'engine':  # keep the engine's classic (unhanded) dribble, no auto hand / crossover
                ev.update(handSet=True)
            self.ball.append(ev)
            self.dribbles.append((pid, r3(self.tb), r3(t)))
            self.tb = t

    def hold_to(self, t, pid=None):
        """the holder holds the ball (no dribble: picked up / triple threat) until t"""
        pid = pid or self.holder
        assert pid == self.holder
        if t > self.tb + 1e-6:
            self.ball.append({'type': 'hold', 'player': pid, 'from': r3(self.tb), 'to': r3(t)})
            self.tb = t

    # ---------------------------------------------------------------- screens and roles
    def screen(self, screener, target, t_set, t_off, contact=None, kind='ball', legal=True, hit=True, label=None):
        """screener is set (stationary when legal) from t_set to t_off on defender `target`; contact = time the defender
        meets the screen (bump), or None when the screen hits nobody (hit=False)."""
        ev = {'screener': screener, 'target': target, 't_set': r3(t_set), 't_off': r3(t_off), 'contact': r3(contact) if contact else None,
              'kind': kind, 'legal': legal, 'hit': hit}
        self.screens.append(ev)
        self.act(screener, {'type': 'screen', 'face': target, 'from': r3(t_set - 0.06), 'to': r3(t_off)})
        if contact and hit:
            self.act(target, {'type': 'bump', 'from': r3(contact - 0.04), 'to': r3(contact + 0.36)})
        key = label or (kind + 'screen')
        self.marks.setdefault(key, r3(t_set))
        if contact:
            self.marks.setdefault(key + '_hit', r3(contact))
        return ev

    def roll(self, pid, t0, t1, face='O1'):
        self.act(pid, {'type': 'roll', 'face': face, 'from': r3(t0), 'to': r3(t1)})

    def guard(self, x, o, t):
        """defender x now guards attacker o (switch / rotation) from t"""
        self.man[x] = o
        self.guard_log.append({'t': r3(t), 'x': x, 'o': o})

    def role(self, pid, text):
        self.roles[pid] = text

    # ---------------------------------------------------------------- output
    def _actions(self):
        acts = super()._actions()
        # man-to-man: a defender away from the ball faces the ball, the on-ball / closely guarding defender stays in stance
        return acts

    def to_dict(self):
        d = super().to_dict()
        d.pop('zone', None)
        if getattr(self, 'shot_ready', False):
            d['shotReady'] = True  # engine opt-in (2026-12-09): catch-and-shoot receivers catch facing the rim
            # V3.3 bodies take their facing from the actions: a catch-and-shoot receiver faces the RIM from 0.3 s before
            # the catch to the release (owner review E2AL-003 2:26: caught with his back to the rim, turned while shooting)
            ev = d['ball']
            for i, e in enumerate(ev):
                if e['type'] != 'pass':
                    continue
                j = i + 1
                while j < len(ev) and ev[j]['type'] == 'hold' and ev[j]['player'] == e['to'] and not ev[j].get('dribble'):
                    j += 1
                if j > i + 1 and j < len(ev) and ev[j]['type'] == 'shot' and ev[j]['player'] == e['to']:
                    d['actions'].setdefault(e['to'], []).append({'type': 'shotready', 'face': 'rim', 'from': r3(e['t1'] - 0.3), 'to': r3(ev[j]['t0'])})
        d['source'] = 'E2A Learn original teaching play (learn/lib/mankit.py); man-to-man, FIBA half court.'
        names = {'O1': 'Ball handler', 'O2': 'Back screener', 'O3': 'Ball-side corner', 'O4': 'Weak-side corner', 'O5': 'Screener / roller'}
        for p in d['players']:
            if p['team'] == 'O':
                p['role'] = self.roles.get(p['id'], names[p['id']])
            else:
                p['role'] = self.roles.get(p['id'], 'Guards ' + p['id'].replace('X', 'O'))
                p['guards'] = p['id'].replace('X', 'O')
        d['learnMeta']['screens'] = self.screens
        d['learnMeta']['guardLog'] = self.guard_log
        d['learnMeta']['man'] = {f'X{i}': f'O{i}' for i in range(1, 6)}
        d['notes'] = ['Generated by learn/lib/mankit.py (man-to-man).'] + self.notes
        d.update(self.flags)
        return d
