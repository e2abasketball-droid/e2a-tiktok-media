#!/usr/bin/env python3
"""E2A LEARN - HELP DEFENSE AND ROTATION SYSTEM (reusable, 2026-12-08, pilot E2AL-009 Help Defense & Defensive Rotations).

One coherent man-to-man help philosophy, written once and used by every play of a help / rotation lesson:

  on the ball          pressure, between the ball and the rim
  one pass away        GAP (default): off the man toward the ball, ready to stop a drive. DENY is the alternative philosophy.
  two passes away      HELP SIDE: one foot in the paint; the lowest weak-side defender is the LOW MAN (on the rim line)
  middle drive         the gap defender helps first (stunt or commit), the low man holds the rim, the weak side sinks;
                       on the kick-out the helper recovers to his own man (short closeout), nobody else rotates
  baseline drive       the low man meets the ball outside the restricted area ("trap the box"), the weak side sinks, the top
                       defender fills the middle; on the kick-out everyone ROTATES UP one player and the beaten defender
                       sprints to the open top; the ball-side corner defender never leaves his shooter
  X-out (alternative)  when two weak-side attackers are exposed: the high defender closes out down to the corner, the low man
                       runs out to the wing (paths cross), the top defender stays home, the beaten defender takes the driver
  closeouts            sprint, then chop the feet; high hand vs a shooter, space vs a driver; jump to the ball after a pass

Alignment FIVE_OUT (coach frame: sx metres right of the basket line seen from half court, y from the baseline, rim (0, 1.575)):
  O1 top, O2 right wing, O3 left wing, O4 left corner, O5 right corner; Xn guards On.
Defensive spots by ball location: spots('TOP' | 'R_WING' | 'L_WING' | 'R_CORNER' | 'L_CORNER', deny=False).
Plays are learn/lib/playkit.py plays (same motion rules) with man-to-man metadata (roles, guard log) so that
learn/lib/validate_man.py (generic checks + "defence active") validates them.
"""
import math
from playkit import Play, r3, RIM, DEF
from mankit import _build

OFF5 = {'O1': (0.0, 8.9), 'O2': (5.25, 6.55), 'O3': (-5.25, 6.55), 'O4': (-6.85, 1.3), 'O5': (6.85, 1.3)}

_R = {   # right side (ball on the right); left side mirrored
    'TOP':      {'X1': (-0.3, 7.98), 'X2': (3.75, 6.05), 'X3': (-3.75, 6.05), 'X4': (-2.75, 2.75), 'X5': (2.75, 2.75)},
    'R_WING':   {'X1': (1.25, 7.45), 'X2': (4.55, 5.95), 'X3': (-1.45, 5.05), 'X4': (-0.95, 2.55), 'X5': (5.7, 2.3)},
    'R_CORNER': {'X1': (0.9, 6.3), 'X2': (4.15, 4.95), 'X3': (-1.2, 4.6), 'X4': (-0.6, 2.25), 'X5': (5.85, 1.95)},
}
_DENY = {'TOP': {'X2': (4.35, 7.1), 'X3': (-4.35, 7.1)},
         'R_WING': {'X1': (1.05, 8.35), 'X5': (6.0, 2.35)}}
_MIR = {'X1': 'X1', 'X2': 'X3', 'X3': 'X2', 'X4': 'X5', 'X5': 'X4'}
# who is what, by ball location (labels for the edit)
ROLES = {
    'TOP': {'X1': 'On the ball', 'X2': 'One pass away', 'X3': 'One pass away', 'X4': 'Help side', 'X5': 'Help side'},
    'R_WING': {'X2': 'On the ball', 'X1': 'One pass away (gap)', 'X5': 'One pass away', 'X3': 'Help side', 'X4': 'Low man'},
    'L_WING': {'X3': 'On the ball', 'X1': 'One pass away (gap)', 'X4': 'One pass away', 'X2': 'Help side', 'X5': 'Low man'},
}


def spots(key, deny=False):
    if key in _R:
        d = dict(_R[key])
        if deny:
            d.update(_DENY.get(key, {}))
        return d
    if key.startswith('L_'):
        src = spots('R_' + key[2:], deny)
        return {_MIR[x]: (-p[0], p[1]) for x, p in src.items()}
    raise KeyError(key)


def toward(a, b, d):
    """the point d metres from a toward b"""
    vx, vy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(vx, vy) or 1
    return (r3(a[0] + vx / L * d), r3(a[1] + vy / L * d))


def between_rim(p, d=1.0):
    return toward(p, RIM, d)


class HelpPlay(Play):
    """playkit.Play for help / rotation lessons: lenient move starts, man assignments + guard log, role labels"""

    def __init__(self, pid, title, ball_key='R_WING'):
        super().__init__(pid, title, concept='e2a-learn-help')
        self.man = {f'X{i}': f'O{i}' for i in range(1, 6)}
        self.guard_log = []
        self.ball_key = ball_key
        self.calls = []          # [(t, defender, text)] defensive communication shown by the edit

    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        t0 = max(t0, self.m[pid].t + 0.02) if t0 < self.m[pid].t else t0
        return super().move(pid, t0, pts, kind, dur, vmax, tag)

    def hold_to(self, t):
        """the holder holds the ball (triple threat) until t"""
        self._hold_to(t)

    def guard(self, x, o, t):
        self.guard_log.append({'t': r3(t), 'x': x, 'o': o})

    def call(self, t, x, text):
        self.calls.append({'t': r3(t), 'player': x, 'text': text})

    def shift(self, t, key, deny=False, only=None, skip=(), onball=None, react=None):
        """the five defenders jump to their spots for a new ball location while the pass is in the air"""
        sp = spots(key, deny)
        sp = {k: v for k, v in sp.items() if (only is None or k in only) and k not in skip}
        return self.zone(t, sp, onball=onball, react=react)

    def to_dict(self):
        d = super().to_dict()
        d.pop('zone', None)
        names = {'O1': 'Top', 'O2': 'Right wing', 'O3': 'Left wing', 'O4': 'Left corner', 'O5': 'Right corner'}
        roles = ROLES.get(self.ball_key, {})
        for p in d['players']:
            if p['team'] == 'O':
                p['role'] = names[p['id']]
            else:
                p['role'] = roles.get(p['id'], 'Guards ' + p['id'].replace('X', 'O'))
                p['guards'] = p['id'].replace('X', 'O')
        d['source'] = 'E2A Learn original teaching play (learn/lib/helpkit.py on playkit.py); man-to-man help and rotations, FIBA half court.'
        d['learnMeta']['man'] = dict(self.man)
        d['learnMeta']['guardLog'] = self.guard_log
        d['learnMeta']['screens'] = []
        d['learnMeta']['calls'] = self.calls
        d['learnMeta']['help'] = {'alignment': 'five-out', 'ball': self.ball_key}
        d['notes'] = ['Generated by learn/lib/helpkit.py.'] + self.notes
        return d


def setup(pid, title, ball='O2', key='R_WING', off=None, deny=False):
    p = HelpPlay(pid, title, key)
    p.start(dict(off or OFF5), spots(key, deny), ball=ball)
    return p


# ------------------------------------------------------------------------------------------------ reusable actions
def chase(p, x, o, t0, t1, gap=0.7, side=0.55, step=0.1, blend=1.3, lag=0.3):
    """beaten defender: from where he stands at t0 he is pulled behind the attacker's hip (gap metres behind along the
    attacker's path, `side` metres toward the rim side) and trails him until t1; smooth (clamped splines between keys)"""
    mv = p.m[x]
    t0 = max(t0, mv.t + 0.02)
    mv.hold(t0)
    keys = [(t0, mv.pos[0], mv.pos[1])]
    n = max(2, int(round((t1 - t0) / step)))
    # one constant offset for the whole chase (direction of the attacker's whole run): the defender follows the attacker's
    # own path, on his hip, and never swings around him when the run bends or stops
    pa, pb = p.m[o].at(t0), p.m[o].at(t1)
    dx, dy = pb[0] - pa[0], pb[1] - pa[1]
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    rx, ry = RIM[0] - pb[0], RIM[1] - pb[1]
    if nx * rx + ny * ry < 0:
        nx, ny = -nx, -ny
    off = (-ux * gap + nx * side, -uy * gap + ny * side)
    b0 = p.m[o].at(t0 - lag)
    rel0 = (keys[0][1] - b0[0], keys[0][2] - b0[1])
    for i in range(1, n + 1):
        t = t0 + (t1 - t0) * i / n
        b = p.m[o].at(t - lag)                  # the attacker's own path, `lag` seconds late
        w = min(1.0, (t - t0) / blend)
        w = w * w * (3 - 2 * w)
        keys.append((t, b[0] + rel0[0] * (1 - w) + off[0] * w, b[1] + rel0[1] * (1 - w) + off[1] * w))
    dense = _build(keys)
    mv.raw([[r3(t), round(px, 4), round(py, 4)] for t, px, py in dense[1:]])
    mv.moves.append({'kind': 'run', 't0': r3(t0), 't1': r3(t1), 'L': 0, 'peak': 0, 'tag': 'beaten, chases'})
    return t1


def drive_baseline(p, t=0.8, holder='O2', path=((5.6, 5.3), (5.15, 3.55), (3.95, 2.5), (2.95, 2.15)), x='X2', gap=0.7, lag=0.3, side=0.0):
    """the right wing beats X2 to the baseline; X2 trails on the hip. Returns the pick-up time."""
    end = p.dribble(holder, t, t + 1.55, list(path), 'run', mark='drive')
    chase(p, x, holder, t + 0.2, end + 0.5, gap=gap, lag=lag, side=side)
    return end


def trap_box(p, t, x='X4', at=(2.0, 2.85)):
    """the low man meets the baseline drive outside the restricted area"""
    e = p.move(x, t, [at], 'run', tag='low man: trap the box')
    p.mark('lowman', t)
    p.call(t, x, 'BALL!')
    return e


def sink_fill(p, t, sink=('X3', (-1.75, 2.9)), fill=('X1', (0.35, 5.5))):
    p.move(sink[0], t, [sink[1]], 'run', tag='sink')
    p.move(fill[0], t + 0.05, [fill[1]], 'run', tag='fill')
    p.mark('sink', t)


def drive_middle(p, t=0.8, holder='O2', path=((4.7, 6.95), (3.85, 6.35), (3.1, 5.4), (2.65, 4.6)), gap=0.7, lag=0.3, side=0.85):
    end = p.dribble(holder, t, t + 1.2, list(path), 'run', mark='drive')
    chase(p, 'X2', holder, t + 0.25, end + 0.5, gap=gap, lag=lag, side=side)
    return end


def closeout(p, x, t, to, ctrl=True, chop=1.25):
    """controlled: sprint most of the way, then short chop steps (adjust) for the last ~chop metres; uncontrolled: one sprint
    past the spot"""
    a = p.m[x].pos
    if ctrl:
        mid = toward(to, a, chop)
        p.move(x, t, [mid], 'closeout', tag='closeout: sprint')
        e = p.move(x, p.m[x].t, [to], 'adjust', tag='closeout: chop steps')
    else:
        e = p.move(x, t, [to], 'sprint', vmax=5.6, tag='closeout: out of control')
    return e


def step_back(p, holder, t, to=(3.05, 2.65)):
    """after the pick-up the driver pivots away from the helper to open the kick-out angle"""
    return p.move(holder, t, [to], 'adjust', tag='pivot away')


def smooth_tracks(d, win=0.16, keep=()):
    """light zero-phase smoothing of every track (uniform 0.04 s resample, moving average twice) so that move-to-move
    transitions have no acceleration spikes; players in `keep` (layup shooters) are left untouched"""
    for pid, tr in d['tracks'].items():
        if pid in keep or len(tr) < 3:
            continue
        T = tr[-1][0]
        n = int(round(T / 0.04))
        def at(t):
            if t <= tr[0][0]:
                return tr[0][1], tr[0][2]
            for a, b in zip(tr, tr[1:]):
                if a[0] <= t <= b[0]:
                    f = (t - a[0]) / max(1e-9, b[0] - a[0])
                    return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
            return tr[-1][1], tr[-1][2]
        P = [at(min(T, i * 0.04)) for i in range(n + 1)] + [at(T)]
        k = max(1, int(round(win / 0.04 / 2)))
        for _ in range(2):
            Q = []
            for i in range(len(P)):
                lo, hi = max(0, i - k), min(len(P), i + k + 1)
                Q.append((sum(q[0] for q in P[lo:hi]) / (hi - lo), sum(q[1] for q in P[lo:hi]) / (hi - lo)))
            P = Q
        out = [[round(min(T, i * 0.04), 3), round(x, 4), round(y, 4)] for i, (x, y) in enumerate(P[:-1])]
        if out[-1][0] < T - 1e-6:
            out.append([round(T, 3), round(P[-1][0], 4), round(P[-1][1], 4)])
        d['tracks'][pid] = out
    return d
