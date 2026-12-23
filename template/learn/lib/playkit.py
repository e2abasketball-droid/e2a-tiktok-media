#!/usr/bin/env python3
"""E2A LEARN - play kit (reusable, 2026-12-08, pilot E2AL-001).

Writes play JSON for the existing 3D engine (template/src/t3d, same schema as tactical/plays/*.json) from a short,
readable description: spots, passes, cuts, dribbles, shots, layups and ZONE REACTIONS. Every E2A Learn episode builds
its plays with this kit so the motion rules (speeds, reaction delays, closeouts, catch/shot timing) are the same in every
lesson, and the validator (validate.py) checks every play the same way.

Coordinates: authored in the COACH frame (what the viewer sees from behind the half-court line, basket at the top):
    sx = metres to the RIGHT of the basket centre line, y = metres from the baseline (rim centre at (0, 1.575)).
    The engine frame is x = -sx (engine +x = left of the screen when the camera yaw is 0), same y.
Players: offence O1..O5, defence X1..X5. Zone numbering (2-3): X1 top-left, X2 top-right, X3 low-left, X4 low-right,
X5 middle (coach frame).

Typical use (see learn/episodes/E2AL-001/plays.py):
    P = Play('e2al-c4-r1', 'High post read 1')
    P.start({'O1': 'TOP', ...}, zone_spots('TOP'))
    c = P.pass_('O1', 'O2', 0.6)                  # returns the catch time
    P.zone(0.6, 'R_WING', catch=c)                # all five defenders react to the pass
    P.move('O4', 0.7, [(1.3, 5.3)], 'cut')
    P.write()
"""
import json, math, os

R4 = lambda v: round(v, 4)
r3 = lambda v: round(v, 3)
RIM = (0.0, 1.575)
OFF = ['O1', 'O2', 'O3', 'O4', 'O5']
DEF = ['X1', 'X2', 'X3', 'X4', 'X5']
TEMPLATE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLAYS_DIR = os.path.join(TEMPLATE, 'tactical', 'plays')
G, JUMP_H = 9.81, 0.42
AIR_UP = math.sqrt(2 * JUMP_H / G)

# ------------------------------------------------------------------------------------------------ court spots (coach)
# FIBA half court: lane +-2.45, free-throw line y 5.8, three-point arc r 6.75 (corner lines sx +-6.6 up to y ~2.99).
SPOTS = {
    'TOP': (0.0, 8.75), 'TOP_DEEP': (0.0, 10.2),
    'R_SLOT': (2.3, 8.55), 'L_SLOT': (-2.3, 8.55),
    'R_WING': (5.05, 7.0), 'L_WING': (-5.05, 7.0),
    'R_WING_DEEP': (6.0, 8.3), 'L_WING_DEEP': (-6.0, 8.3),
    'R_CORNER': (6.85, 1.25), 'L_CORNER': (-6.85, 1.25),
    'R_SHORT': (4.25, 0.95), 'L_SHORT': (-4.25, 0.95),
    'HIGH_POST': (0.0, 5.25), 'R_ELBOW': (2.3, 5.6), 'L_ELBOW': (-2.3, 5.6),
    'R_BLOCK': (2.75, 2.25), 'L_BLOCK': (-2.75, 2.25),
}
# a defender standing "in front of" an attacker: 1 m towards the rim
def toward_rim(p, d=1.0):
    vx, vy = RIM[0] - p[0], RIM[1] - p[1]
    L = math.hypot(vx, vy) or 1
    return (r3(p[0] + vx / L * d), r3(p[1] + vy / L * d))


# ------------------------------------------------------------------------------------------------ 2-3 zone positions
# Settled spots by ball location (right side; the left side is mirrored). Coach-standard 2-3 rules:
#  ball top     : X1/X2 split the top attacker, X3/X4 low on the lane edges, X5 in front of the rim.
#  ball wing    : near top defender (X2) closes out, far top (X1) drops to the free-throw line, X5 ball-side block,
#                 ball-side low (X4) low wing / short corner, weak-side low (X3) in front of the rim.
#  ball corner  : X4 takes the corner, X5 fronts the ball-side post, X2 sinks to the elbow, X1 high post, X3 rim.
#  ball short c.: X4 plays the ball, X5 ball-side low post, X3 rim, X2 elbow, X1 middle.
#  ball high p. : (default) the top two pinch back, X5 holds the rim area. Reads override this explicitly.
ZONE_R = {
    'TOP':       {'X1': (-1.65, 7.05), 'X2': (1.65, 7.05), 'X3': (-3.25, 2.55), 'X4': (3.25, 2.55), 'X5': (0.0, 2.75)},
    'R_SLOT':    {'X1': (-0.6, 6.6), 'X2': (1.95, 7.35), 'X3': (-2.9, 2.45), 'X4': (3.35, 2.6), 'X5': (0.6, 2.7)},
    'R_WING':    {'X1': (0.55, 6.3), 'X2': (4.15, 6.1), 'X3': (-1.25, 2.3), 'X4': (4.15, 2.75), 'X5': (1.95, 2.25)},
    'R_CORNER':  {'X1': (0.3, 5.45), 'X2': (3.15, 5.0), 'X3': (-0.6, 2.15), 'X4': (6.0, 1.65), 'X5': (2.35, 1.85)},
    'R_SHORT':   {'X1': (0.15, 5.5), 'X2': (3.0, 5.3), 'X3': (-0.8, 2.1), 'X4': (3.55, 1.55), 'X5': (1.6, 2.35)},
    'HIGH_POST': {'X1': (-0.9, 6.45), 'X2': (0.9, 6.45), 'X3': (-2.6, 2.5), 'X4': (2.6, 2.5), 'X5': (0.0, 3.05)},
}
MIRROR = {'X1': 'X2', 'X2': 'X1', 'X3': 'X4', 'X4': 'X3', 'X5': 'X5'}


def zone_spots(key):
    """settled 2-3 spots (coach frame) for a ball location key: TOP, R_/L_ SLOT, WING, CORNER, SHORT, HIGH_POST"""
    if key in ZONE_R:
        return dict(ZONE_R[key])
    if key.startswith('L_') and ('R_' + key[2:]) in ZONE_R:
        src = ZONE_R['R_' + key[2:]]
        return {MIRROR[x]: (-p[0], p[1]) for x, p in src.items()}
    raise KeyError(key)


# ------------------------------------------------------------------------------------------------ motion primitives
def catmull(pts, n=40):
    if len(pts) == 2:
        return [(pts[0][0] + (pts[1][0] - pts[0][0]) * i / n, pts[0][1] + (pts[1][1] - pts[0][1]) * i / n) for i in range(n + 1)]
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for k in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[k - 1], P[k], P[k + 1], P[k + 2]
        for i in range(n if k < len(P) - 3 else n + 1):
            u = i / n
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in (0, 1)))
    return out


def arclen(path):
    S = [0.0]
    for a, b in zip(path, path[1:]):
        S.append(S[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return S


def at_s(path, S, s):
    if s <= 0:
        return path[0]
    for i in range(1, len(S)):
        if S[i] >= s:
            f = (s - S[i - 1]) / max(1e-9, S[i] - S[i - 1])
            return (path[i - 1][0] + (path[i][0] - path[i - 1][0]) * f, path[i - 1][1] + (path[i][1] - path[i - 1][1]) * f)
    return path[-1]


# kind -> (vmax m/s, ramp-up s, braking s) for bursts; min-jerk kinds are capped by peak speed
BURST = {'cut': (5.6, 0.88, 0.72), 'run': (5.0, 0.8, 0.75), 'closeout': (5.4, 0.78, 0.72), 'sprint': (6.0, 0.92, 0.75)}
MJ_PEAK = {'jog': 3.4, 'shuffle': 2.8, 'adjust': 2.4, 'walk': 1.6, 'drift': 2.0}


def burst_curve(kind, L, vmax=None):
    vm, tu, td = BURST[kind]
    vm = vmax or vm
    if L < vm * (tu + td) / 2:
        k = math.sqrt(2 * L / (vm * (tu + td)))
        vm, tu, td = vm * k, tu * k, td * k
    tc = max(0.0, (L - vm * (tu + td) / 2) / vm)
    Tm = tu + tc + td

    def s(t):
        if t <= tu:
            return vm / 2 * (t - tu / math.pi * math.sin(math.pi * t / tu))
        s1 = vm * tu / 2
        if t <= tu + tc:
            return s1 + vm * (t - tu)
        x = min(t - tu - tc, td)
        return s1 + vm * tc + vm / 2 * (x + td / math.pi * math.sin(math.pi * x / td))
    return Tm, s, vm


def mj(L, peak, dur=None):
    # minimum-jerk: peak speed 1.875 L/T, peak acceleration 5.77 L/T^2 (kept <= 8 m/s^2)
    Tm = dur if dur else max(0.55, 1.875 * L / peak, math.sqrt(5.77 * L / 8.0))
    return Tm, (lambda t: L * (lambda u: 10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5)(min(1.0, max(0.0, t / Tm)))), 1.875 * L / Tm


# ------------------------------------------------------------------------------------------------ opt-in: go_feasible
# Innovation Lab (Wave E, 2026-12-20, PROPOSAL): with E2A_GO_FEASIBLE=1 (or playkit.GO_FEASIBLE = True) every Mover.go is
# re-timed with tools/lab/motion/feasible.go_feasible (human start / braking / turn limits) and Play.write() writes the
# play under the NEW id '<id>-gf'. Default OFF: nothing below runs and the output is byte-identical.
GO_FEASIBLE = False


def go_feasible_on():
    return GO_FEASIBLE or os.environ.get('E2A_GO_FEASIBLE') == '1'


_GF = None


def _gf_mod():
    global _GF
    if _GF is None:
        import sys
        sys.path.insert(0, os.path.join(os.path.dirname(TEMPLATE), 'tools', 'lab', 'motion'))
        import feasible
        _GF = feasible
    return _GF


def _go_gf(mv, t0, pts, kind, dur, vmax, tag):
    """the playkit move (same path, same start) planned with feasible.go_feasible. The playkit profile's own duration Tm
    is kept when it is feasible under the design LIMITS; else QC_SAFE (least change that clears qc2) on the same times;
    else the arrival moves later to t0 + t_min (QC_SAFE). The start never moves (a reaction keeps its trigger, rule R2)."""
    F = _gf_mod()
    pts = [tuple(p) for p in pts]
    path = catmull([mv.pos] + pts)
    L = arclen(path)[-1]
    if L < 0.03:
        return t0
    if kind in BURST and not dur:
        Tm, _, _ = burst_curve(kind, L, vmax)
    else:
        Tm, _, _ = mj(L, MJ_PEAK.get(kind, 3.0), dur)
    choice = None
    for lim, name in ((F.LIMITS, 'design'), (F.QC_SAFE, 'qc_safe')):
        pl = F.plan_move(mv.pos, pts[-1], t0 + Tm, via=pts[:-1], t_start=t0, L=lim)
        if pl.feasible:
            choice = (t0 + Tm, lim, name, pl)
            break
    if choice is None:
        pl = F.plan_move(mv.pos, pts[-1], t0 + Tm, via=pts[:-1], t_start=t0, L=F.QC_SAFE)
        t1 = t0 + pl.t_min + 0.02
        choice = (t1, F.QC_SAFE, 'late', F.plan_move(mv.pos, pts[-1], t1, via=pts[:-1], t_start=t0, L=F.QC_SAFE))
    t1, lim, name, pl = choice
    if t0 > mv.t + 1e-6:          # standing key at the start, exactly like the default branch
        mv.wp.append([R4(t0), R4(mv.pos[0]), R4(mv.pos[1])])
        mv.t = t0
    F.go_feasible(mv, t1, pts, t_start=t0, L=lim)
    mv.t = t1
    mv.moves.append({'kind': kind, 't0': r3(t0), 't1': r3(t1), 'L': r3(L), 'peak': round(pl.stats['v_peak'], 2), 'tag': tag,
                     'gf': name, 'gf_tm': r3(Tm)})
    return t1


class Mover:
    def __init__(self, name, start):
        self.name = name
        self.wp = [[0.0, R4(start[0]), R4(start[1])]]
        self.pos = (start[0], start[1])
        self.t = 0.0
        self.moves = []

    def go(self, t0, pts, kind, dur=None, vmax=None, tag=None):
        assert t0 >= self.t - 1e-6, (self.name, 'move starts before the previous one ended', t0, self.t)
        t0 = max(t0, self.t)
        if go_feasible_on():
            return _go_gf(self, t0, pts, kind, dur, vmax, tag)
        if t0 > self.t + 1e-6:
            self.wp.append([R4(t0), R4(self.pos[0]), R4(self.pos[1])])
        path = catmull([self.pos] + [tuple(p) for p in pts])
        S = arclen(path)
        L = S[-1]
        if L < 0.03:
            return t0
        if kind in BURST and not dur:
            Tm, sf, vpk = burst_curve(kind, L, vmax)
        else:
            Tm, sf, vpk = mj(L, MJ_PEAK.get(kind, 3.0), dur)
        n = max(2, int(round(Tm / 0.04)))
        for i in range(1, n + 1):
            p = at_s(path, S, min(L, sf(Tm * i / n)))
            self.wp.append([R4(t0 + Tm * i / n), R4(p[0]), R4(p[1])])
        self.pos, self.t = tuple(pts[-1]), t0 + Tm
        self.moves.append({'kind': kind, 't0': r3(t0), 't1': r3(self.t), 'L': r3(L), 'peak': round(vpk, 2), 'tag': tag})
        return self.t

    def raw(self, keys):
        """append explicit [t, sx, y] keys (layup gather / takeoff / landing)"""
        for t, x, y in keys:
            assert t >= self.t - 1e-6, (self.name, t, self.t)
            self.wp.append([R4(t), R4(x), R4(y)])
            self.pos, self.t = (x, y), t

    def at(self, t):
        w = self.wp
        if t <= w[0][0]:
            return (w[0][1], w[0][2])
        for a, b in zip(w, w[1:]):
            if a[0] <= t <= b[0]:
                f = (t - a[0]) / max(1e-9, b[0] - a[0])
                return (a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f)
        return (w[-1][1], w[-1][2])

    def hold(self, t):
        if t > self.t + 1e-6:
            self.wp.append([R4(t), R4(self.pos[0]), R4(self.pos[1])])
            self.t = t


def flight(style, d):
    if style == 'overhead':
        return r3(0.45 + d / 10.0)
    if style == 'bounce':
        return r3(0.22 + d / 10.5)
    return r3(0.25 + d / 11.0)


def pass_cap(style, arc=None, full=False):
    """SYS-2 (13 Dec 2026, owner QA): authorised apex of a pass rendered by V3.3 (pure ballistic arc, apex = z_chord + g*T^2/8).
    Author arc if any (overhead, lob, inbound), capped at 3.4 m half court / 4.0 m full court; 2.4 m for chest/bounce."""
    top = 4.0 if full else 3.4
    if arc:
        return min(arc, top), 2.25 if style == 'overhead' else 1.30
    return (min(3.0, top), 2.25) if style == 'overhead' else (2.4, 1.30)


def pass_tmax(style, arc=None, full=False):
    """longest flight time whose ballistic apex stays under pass_cap() (the flight is never lengthened, only capped)"""
    z_cap, z_chord = pass_cap(style, arc, full)
    return math.sqrt(8.0 * max(0.05, z_cap - z_chord) / 9.81)


REACT = {'X1': 0.12, 'X2': 0.12, 'X3': 0.16, 'X4': 0.16, 'X5': 0.2}


class Play:
    """one play (game speed). Everything in coach frame; write() converts to the engine frame."""

    def __init__(self, pid, title, concept='e2a-learn'):
        self.pid, self.title, self.concept = pid, title, concept
        self.m = {}
        self.ball = []
        self.holder, self.tb = None, 0.0
        self.marks = {'start': 0.0}
        self.claims = []
        self.extra_act = {k: [] for k in OFF + DEF}
        self.zone_events = []
        self.shots = []
        self.dribbles = []
        self.notes = []

    # ---------------------------------------------------------------- setup
    def start(self, off, deff, ball='O1'):
        for k, v in off.items():
            self.m[k] = Mover(k, SPOTS[v] if isinstance(v, str) else v)
        for k, v in deff.items():
            self.m[k] = Mover(k, v)
        assert sorted(self.m) == sorted(OFF + DEF), sorted(self.m)
        self.holder = ball
        return self

    def pos(self, pid, t=None):
        return self.m[pid].at(self.m[pid].t if t is None else t)

    # ---------------------------------------------------------------- players
    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        pts = [SPOTS[p] if isinstance(p, str) else p for p in pts]
        return self.m[pid].go(t0, pts, kind, dur, vmax, tag)

    def zone(self, t_rel, key_or_spots, catch=None, onball=None, only=None, over=None, react=None, kinds=None):
        """the five zone defenders react to a pass released at t_rel: settle on zone_spots(key) (+ overrides).
        onball = the defender who closes out on the receiver (burst 'closeout' when the move is long)."""
        spots = zone_spots(key_or_spots) if isinstance(key_or_spots, str) else dict(key_or_spots)
        spots.update(over or {})
        ends = {}
        for x in DEF:
            if only is not None and x not in only:
                continue
            if x not in spots:
                continue
            tgt = spots[x]
            cur = self.m[x].pos
            L = math.hypot(tgt[0] - cur[0], tgt[1] - cur[1])
            if L < 0.12:
                continue
            k = (kinds or {}).get(x)
            if not k:
                if x == onball and L >= 2.2:
                    k = 'closeout'
                elif L < 0.8:
                    k = 'adjust'
                elif L < 2.4:
                    k = 'shuffle'
                else:
                    k = 'run'
            st = t_rel + (react or {}).get(x, REACT[x]) - (0.05 if x == onball else 0)
            st = max(st, self.m[x].t + 0.02)
            ends[x] = self.m[x].go(st, [tgt], k, tag='zone')
        self.zone_events.append({'t': r3(t_rel), 'key': key_or_spots if isinstance(key_or_spots, str) else 'custom', 'onball': onball,
                                 'catch': catch, 'ends': {k: r3(v) for k, v in ends.items()}})
        return ends

    # ---------------------------------------------------------------- ball
    def _hold_to(self, t, **kw):
        if t > self.tb + 1e-6:
            self.ball.append({'type': 'hold', 'player': self.holder, 'from': r3(self.tb), 'to': r3(t), **kw})
            self.tb = t

    def pass_(self, a, b, t0, style='chest', fl=None, lead=False, arc=None, mark=None, eyes=0.35, min_hold=1.0):
        assert a == self.holder, ('pass from a player without the ball', a, self.holder, t0)
        if self.ball and self.ball[-1]['type'] == 'pass':
            t0 = max(t0, self.tb + min_hold)  # catch -> re-direct: 1.0 s default (no ball whip when the pass turns ~180 deg)
        self._hold_to(t0)
        pa, pb = self.pos(a, t0), self.pos(b, t0 + (fl or 0.6))
        d = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
        fl = fl or flight(style, d)
        arc_v = (arc or (3.4 if d > 9 else 3.0)) if style == 'overhead' else arc
        fl = min(fl, pass_tmax(style, arc_v, any(c.__name__ == 'FCPlay' for c in type(self).__mro__)))
        t1 = r3(t0 + fl)
        ev = {'type': 'pass', 'from': a, 'to': b, 't0': r3(t0), 't1': t1, 'style': style, 'eyes': eyes}
        if style == 'overhead':
            ev['arc'] = arc_v
        if style in ('chest', 'bounce'):
            ev['ballistic'] = True
        if lead:
            ev['lead'] = True
        self.ball.append(ev)
        self.holder, self.tb = b, t1
        if mark:
            self.marks[mark] = r3(t0)
            self.marks[mark + '_c'] = t1
        return t1

    def dribble(self, pid, t0, t1, pts, kind='jog', mark=None):
        """live dribble from t0 (ball already in pid's hands) moving along pts, picked up at t1"""
        assert pid == self.holder
        self._hold_to(t0)
        P = [SPOTS[p] if isinstance(p, str) else p for p in pts]
        L = arclen(catmull([self.m[pid].pos] + P))[-1]
        end = self.m[pid].go(t0, P, kind, dur=max(t1 - t0, math.sqrt(5.77 * L / 10.0)), tag='dribble')
        self.ball.append({'type': 'hold', 'player': pid, 'from': r3(t0), 'to': r3(end), 'dribble': True})
        self.tb = end
        self.dribbles.append((pid, r3(t0), r3(end)))
        if mark:
            self.marks[mark] = r3(t0)
        return end

    def shot(self, pid, rel, make=True, three=None, mark='shot'):
        assert pid == self.holder
        self._hold_to(rel)
        p = self.pos(pid, rel)
        d = math.hypot(p[0] - RIM[0], p[1] - RIM[1])
        three = (d > 6.7) if three is None else three
        t1 = r3(rel + (1.07 if three else 0.92))
        ev = {'type': 'shot', 'player': pid, 't0': r3(rel), 't1': t1, 'make': make}
        ev['three'] = bool(three)
        self.ball.append(ev)
        self.holder, self.tb = None, t1
        self.shots.append((pid, r3(rel), t1))
        self.marks[mark] = r3(rel)
        self.marks[mark + '_in'] = t1
        return t1

    def layup(self, pid, t_catch, finish=None, mark='layup', v_gather=2.3):
        """from the catch: (approach with a live dribble when needed) -> gather step -> takeoff -> finish at the rim.
        The approach is a Hermite curve that starts at rest and reaches the gather with running speed (no pop)."""
        assert pid == self.holder
        mv = self.m[pid]
        v0 = 0.0
        vin = None
        if mv.t > t_catch + 1e-3:
            # caught on the move (lead pass to a cutter): cut the run at the catch and keep its speed into the approach
            a, b = mv.at(t_catch - 0.04), mv.at(t_catch)
            v0 = math.hypot(b[0] - a[0], b[1] - a[1]) / 0.04
            vin = ((b[0] - a[0]) / 0.04, (b[1] - a[1]) / 0.04)
            cut = 0.02 if getattr(self, 'secure_catch', 0) else 1e-6  # no sample 0.6 ms before the catch key (velocity spike)
            mv.wp = [w for w in mv.wp if w[0] < t_catch - cut] + [[R4(t_catch), R4(b[0]), R4(b[1])]]
            mv.pos, mv.t = b, t_catch
        c = self.pos(pid, t_catch)
        f = finish or (math.copysign(0.75, c[0]) if abs(c[0]) > 0.3 else 0.0, 1.35)
        vx, vy = f[0] - c[0], f[1] - c[1]
        L = math.hypot(vx, vy)
        ux, uy = vx / L, vy / L
        tk = (f[0] - ux * 0.55, f[1] - uy * 0.55)
        g = (tk[0] - ux * 0.72, tk[1] - uy * 0.72)
        La = math.hypot(g[0] - c[0], g[1] - c[1]) if L > 1.35 else 0.0
        self.m[pid].hold(t_catch)
        t = t_catch
        if La > 0.05:
            Ta = max(0.45, (2 * La) / (v_gather + v0) * 0.95, math.sqrt(6 * La / 8.0))
            if getattr(self, 'secure_catch', 0) and v0 > 1.0:
                # (2026-12-09, E2AL-003 V2, opt-in) a receiver caught ON THE RUN keeps running: the from-rest acceleration
                # bound made a 2.5 m/s roller slow down into a 1 s 'dribble' over 1.2 m (the ball left his hands)
                Ta = max(0.32, (2 * La) / (v_gather + v0))
            n = max(4, int(round(Ta / 0.04)))
            keys = []
            gx, gy = (g[0] - c[0]) / La, (g[1] - c[1]) / La
            for i in range(1, n + 1):
                u = i / n
                if getattr(self, 'secure_catch', 0) and vin is not None and v0 > 1.0:
                    # cubic Bezier whose start tangent is the run INTO the catch (the straight Hermite turned the runner's
                    # velocity on the catch frame: 25-28 m/s2 in test-play)
                    P1 = (c[0] + vin[0] * Ta / 3, c[1] + vin[1] * Ta / 3)
                    P2 = (g[0] - gx * v_gather * Ta / 3, g[1] - gy * v_gather * Ta / 3)
                    b0, b1, b2, b3 = (1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3
                    keys.append([r3(t + Ta * u), b0 * c[0] + b1 * P1[0] + b2 * P2[0] + b3 * g[0], b0 * c[1] + b1 * P1[1] + b2 * P2[1] + b3 * g[1]])
                    continue
                h10, h01, h11 = u ** 3 - 2 * u * u + u, -2 * u ** 3 + 3 * u * u, u ** 3 - u * u
                s = h10 * Ta * v0 + h01 * La + h11 * Ta * v_gather
                keys.append([r3(t + Ta * u), c[0] + ux * 0 + (g[0] - c[0]) * s / La, c[1] + (g[1] - c[1]) * s / La])
            self.m[pid].raw(keys)
            if Ta > 0.55:
                self._hold_to(t)
                self.ball.append({'type': 'hold', 'player': pid, 'from': r3(t), 'to': r3(t + Ta - 0.05), 'dribble': True})
                self.tb = r3(t + Ta - 0.05)
                self.dribbles.append((pid, r3(t), self.tb))
            t = r3(t + Ta)
        else:
            g = c
        GA = r3(t)
        TK = r3(GA + 0.34)
        REL = r3(TK + AIR_UP - 0.035)
        MAKE = r3(REL + 0.40)
        LAND = r3(TK + 2 * AIR_UP)
        self.m[pid].raw([[TK, *tk], [r3(TK + AIR_UP), f[0], f[1]], [LAND, f[0] + ux * 0.12, f[1] + uy * 0.12],
                         [r3(LAND + 0.5), f[0] + ux * 0.3 - uy * 0.0, f[1] + uy * 0.3]])
        self._hold_to(REL)
        self.ball.append({'type': 'layup', 'player': pid, 't0': REL, 't1': MAKE, 'make': True})
        self.holder, self.tb = None, MAKE
        self.shots.append((pid, REL, MAKE))
        self.marks[mark] = REL
        self.marks[mark + '_in'] = MAKE
        self.marks['gather'] = GA
        return MAKE

    # ---------------------------------------------------------------- missed shot + defensive rebound (E2AL-002, additive)
    def miss(self, pid, rel, hit=0.12, hitLat=0.0, side=None, three=None, mark='shot'):
        """missed jump shot: the ball meets the ring at t1 (hit = metres along the shot line from the rim centre, hitLat =
        sideways, + = engine +x). Returns the ring-contact time. Follow with rebound()."""
        assert pid == self.holder
        self._hold_to(rel)
        p = self.pos(pid, rel)
        d = math.hypot(p[0] - RIM[0], p[1] - RIM[1])
        three = (d > 6.7) if three is None else three
        t1 = r3(rel + (1.05 if three else 0.92))
        ev = {'type': 'shot', 'player': pid, 't0': r3(rel), 't1': t1, 'make': False, 'hit': hit, 'hitLat': hitLat, 'three': bool(three)}
        if side:
            ev['side'] = side
        self.ball.append(ev)
        self.holder, self.tb = None, t1
        self.shots.append((pid, r3(rel), t1))
        self.marks[mark] = r3(rel)
        self.marks['rim'] = t1
        return t1

    def rebound(self, pid, catch, H=0.42, mark='reb'):
        """the ball comes off the ring (end of the last missed shot) into pid's hands at `catch` (two-hand catch at the
        apex of a jump of H m; engine 'reb' event). pid then holds the ball (chin)."""
        assert self.holder is None and self.ball and self.ball[-1]['type'] == 'shot' and self.ball[-1].get('make') is False
        t0 = self.tb
        self.ball.append({'type': 'reb', 'player': pid, 't0': r3(t0), 't1': r3(catch), 'H': H})
        self.holder, self.tb = pid, r3(catch)
        self.marks[mark] = r3(catch)
        self.act(pid, {'type': 'chin', 'from': r3(catch), 'to': r3(catch + 0.9), 'face': 'ball'})
        return r3(catch)

    def boxout(self, x, o, t0, t1, dist=0.72, kind='shuffle'):
        """defender x finds attacker o at t0, steps between o and the rim (dist m in front of o) and seals until t1"""
        po = self.m[o].pos          # where the attacker's queued movement ends (move the attacker first)
        vx, vy = RIM[0] - po[0], RIM[1] - po[1]
        L = math.hypot(vx, vy) or 1
        tgt = (r3(po[0] + vx / L * dist), r3(po[1] + vy / L * dist))
        t0 = r3(max(t0, self.m[x].t + 0.01))
        end = self.move(x, t0, [tgt], kind, tag='boxout')
        self.act(x, {'type': 'face', 'from': r3(t0), 'to': r3(t0 + 0.3), 'face': o})
        self.act(x, {'type': 'boxout', 'from': r3(max(t0 + 0.3, end - 0.1)), 'to': r3(t1), 'face': 'rim'})
        return end

    def mark(self, k, t):
        self.marks[k] = r3(t)

    def claim(self, **c):
        self.claims.append(c)

    def act(self, pid, a):
        self.extra_act[pid].append(a)

    # ---------------------------------------------------------------- output
    def finish(self, end=None, tail=1.2):
        END = r3(max([end or 0, self.tb + tail] + [mv.t + 0.4 for mv in self.m.values()]))
        if self.holder:
            self._hold_to(END)
        for mv in self.m.values():
            mv.hold(END)
        self.END = END
        self.marks['end'] = END
        return END

    def _actions(self):
        END = self.END
        passes = [e for e in self.ball if e['type'] == 'pass']
        holds = [e for e in self.ball if e['type'] == 'hold']
        acts = {}
        for o in OFF:
            segs = []
            for p in passes:
                if p['to'] == o:
                    segs.append((p['t0'] - 0.3, p['t1'] + 0.04, {'type': 'catchReady', 'face': p['from']}, 2))
                if p['from'] == o:
                    segs.append((p['t0'] - 0.32, p['t0'] + 0.22, {'type': 'face', 'face': p['to']}, 3))
            for h in holds:
                if h['player'] == o and not h.get('dribble') and h['to'] - h['from'] > 1.0:
                    segs.append((h['from'] + 0.06, h['to'] - 0.34, {'type': 'face', 'face': 'rim'}, 1))
            for pid, a, b in self.shots:
                if pid == o:
                    segs.append((a - 0.25, b + 0.3, {'type': 'face', 'face': 'rim'}, 4))
            for a in self.extra_act[o]:
                segs.append((a['from'], a['to'], {k: v for k, v in a.items() if k not in ('from', 'to')}, 5))
            acts[o] = self._resolve(segs, END, {'type': 'face', 'face': 'ball'})
        for x in DEF:
            segs = []
            mv = self.m[x]
            for m in mv.moves:
                if m['kind'] == 'closeout':
                    segs.append((m['t0'] + 0.25, m['t1'], {'type': 'closeout', 'face': self._nearest_off(x, m['t1'])}, 3))
                elif m['kind'] in ('run', 'sprint', 'cut'):
                    # a running defender is not in a stance (rule: no stance while moving)
                    segs.append((m['t0'], m['t1'] + 0.1, {'type': 'face', 'face': 'ball'}, 2))
                    if getattr(self, 'retreat_face', False):
                        # (opt-in, 2026-12-09 E2AL-026 QC: a defender sprinting back to his basket while facing the ball
                        # rendered as a crouched backward slide / sitting pose) a long run towards the defended basket with
                        # the ball behind him: no look target, so the v33 engine turns him along the run (rig.ts: heading =
                        # velocity above 2.2 m/s); he turns back to the ball for the last 0.3 s
                        p0, p1 = mv.at(m['t0']), mv.at(m['t1'])
                        h = self.holder_at((m['t0'] + m['t1']) / 2) if hasattr(self, 'holder_at') else None
                        if h and p0[1] - p1[1] > 2.5 and math.hypot(p1[0] - p0[0], p1[1] - p0[1]) > 3.0 \
                                and self.m[h].at(m['t0'])[1] > p0[1] - 2.5 and m['t1'] - m['t0'] > 0.9:
                            segs.append((m['t0'] + 0.15, m['t1'] - 0.3, {'type': 'face'}, 3))   # no look target: the engine heads along the run
            for pid, a, b in self.shots:
                p = self.m[pid].at(a)
                d = math.hypot(*(lambda q: (q[0] - p[0], q[1] - p[1]))(mv.at(a)))
                if d < 2.4:
                    segs.append((a - 0.05, b, {'type': 'contest', 'face': pid}, 4))
            for a in self.extra_act[x]:
                segs.append((a['from'], a['to'], {k: v for k, v in a.items() if k not in ('from', 'to')}, 5))
            acts[x] = self._resolve(segs, END, {'type': 'stance', 'face': 'ball'})
        return acts

    def _nearest_off(self, x, t):
        p = self.m[x].at(t)
        return min(OFF, key=lambda o: math.hypot(self.m[o].at(t)[0] - p[0], self.m[o].at(t)[1] - p[1]))

    @staticmethod
    def _resolve(segs, END, default):
        """non-overlapping action list; higher priority wins where segments overlap; gaps filled with the default"""
        N = int(math.ceil(END / 0.02)) + 1
        own = [None] * N
        pr = [-1] * N
        for a, b, d, p in segs:
            i0, i1 = max(0, int(round(a / 0.02))), min(N, int(round(b / 0.02)))
            for i in range(i0, i1):
                if p > pr[i]:
                    own[i], pr[i] = d, p
        out, i = [], 0
        while i < N:
            d = own[i] or default
            j = i
            while j + 1 < N and (own[j + 1] or default) is d:
                j += 1
            t0, t1 = r3(i * 0.02), r3(min(END, (j + 1) * 0.02))
            if t1 - t0 >= 0.06 or not out:
                out.append({**d, 'from': t0, 'to': t1})
            else:
                out[-1]['to'] = t1
            i = j + 1
        # tiny gaps between actions: fill to keep the list contiguous
        for k in range(1, len(out)):
            out[k]['from'] = out[k - 1]['to']
        return out

    def to_dict(self):
        if not hasattr(self, 'END'):
            self.finish()
        acts = self._actions()
        eng = lambda a: {**a, 'face': a['face']} if 'face' in a else a
        players = [{'id': o, 'team': 'O', 'role': r} for o, r in zip(OFF, ['Point guard', 'Wing', 'Wing', 'Forward', 'Center'])] + \
                  [{'id': x, 'team': 'X', 'role': r} for x, r in zip(DEF, ['Top left', 'Top right', 'Low left', 'Low right', 'Middle'])]
        tracks = {k: [[t, R4(-x) + 0.0, y] for t, x, y in mv.wp] for k, mv in self.m.items()}
        return {'id': self.pid, 'title': self.title, 'duration': self.END, 'concept': self.concept,
                'source': 'E2A Learn original teaching play (learn/lib/playkit.py); coach-standard 2-3 zone rules, FIBA half court.',
                'turnSteps': True, 'turnStepsThr': 0.3, 'turnStepsAccel': 1.2, 'noCeiling': True, 'calmArms': True,
                'courtLook': {'matte': 1.0, 'logoFlip': True, 'paint': 'rgba(11,28,61,0.45)'},
                'squareUp': True, 'catchV2': 2, 'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True,
                'motionTune': {'capLeg': 0.93}, 'kitSet': 'iqfull', 'garment': 'straps', 'v33look': 2, 'v33arms2': True,
                'v33shotRecover': 'relaxed',
                'zone': {'type': '2-3', 'side': 'defence'}, 'players': players, 'tracks': tracks, 'ball': self.ball,
                'actions': {k: [eng(a) for a in v] for k, v in acts.items()}, 'claims': self.claims, 'screens': [],
                'marks': self.marks, 'coords': {'coach_to_engine': 'x = -sx, y = y', 'basket': [0, 1.575]},
                'learnMeta': {'zoneEvents': self.zone_events, 'moves': {k: v.moves for k, v in self.m.items()}, 'shots': self.shots,
                              'dribbles': self.dribbles},
                'notes': ['Generated by learn/lib/playkit.py.'] + self.notes}

    def write(self, out_dir=PLAYS_DIR):
        d = self.to_dict()
        if go_feasible_on() and not d['id'].endswith('-gf'):      # opt-in go_feasible output: NEW id only
            d['id'] = d['id'] + '-gf'
            d['notes'] = d['notes'] + ['go_feasible (Innovation Lab, PROPOSAL): moves re-timed with tools/lab/motion/feasible.py.']
        ball_rules(d, getattr(self, 'secure_catch', SECURE_CATCH))
        json.dump(d, open(os.path.join(out_dir, d['id'] + '.json'), 'w'), indent=1)
        return d


# ---------------------------------------------------------------- ball-handling rules (2026-12-09, owner review E2AL-001)
def _ppos(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2])
    return tr[-1][1], tr[-1][2]


def defender_side(play, pid, t):
    """(side, dist, defender) of the nearest defender relative to pid's heading at t, ENGINE frame.
    side +1 = on the handler's right, -1 = left. Heading = direction of travel, or the rim when standing."""
    tr = play['tracks'][pid]
    p = _ppos(tr, t)
    a, b = _ppos(tr, t - 0.15), _ppos(tr, t + 0.15)
    hx, hy = b[0] - a[0], b[1] - a[1]
    if math.hypot(hx, hy) < 0.05:
        hx, hy = -p[0], 1.575 - p[1]
    n = math.hypot(hx, hy) or 1
    hx, hy = hx / n, hy / n
    best = None
    for x, ttr in play['tracks'].items():
        if x.startswith('X'):
            q = _ppos(ttr, t)
            d = math.dist(p, q)
            if best is None or d < best[0]:
                best = (d, x, q)
    d, x, q = best
    rx, ry = q[0] - p[0], q[1] - p[1]
    return (1 if rx * hy - ry * hx > 0 else -1), d, x


def dribble_hand(play, h, near=4.0):
    """protecting hand for a dribble hold: the hand AWAY from the nearest defender (weighted 1/d over the dribble,
    defenders within `near` m). None = no defender close enough (keep the engine default, right hand)."""
    w = 0.0
    dur = h['to'] - h['from']
    for k in range(1, 12):
        side, d, _ = defender_side(play, h['player'], h['from'] + dur * k / 12)
        if d < near:
            w += side / max(0.6, d)
    if abs(w) < 1e-6:
        return None
    return -1 if w > 0 else 1


def auto_hands(play):
    """E2A rule: every dribble without an explicit hand gets the protecting hand (left when the defender is on the
    right). Only 'hand': -1 is written (right = engine default), so right-handed dribbles stay byte-identical."""
    for h in play['ball']:
        if h['type'] == 'hold' and h.get('dribble') and 'hand' not in h and not h.get('handSet'):
            if dribble_hand(play, h) == -1:
                h['hand'] = -1
    return play


def merge_dribbles(play, gap=0.35):
    """E2A rule (2026-12-09, owner review E2A Learn 004-012: 'cambios de mano poco naturales', pick-up + re-dribble):
    back-to-back dribbles of the same player (only a pause < `gap` s without a dribble between them) are ONE live
    dribble. A hand change between them becomes a crossover bounce ('cross' times, rendered by v33 for dribbleGuard
    plays and by play.ts dribbleSide), never a gather and a new dribble (= double dribble on screen)."""
    ev = play['ball']
    out = []
    for e in ev:
        if (e['type'] == 'hold' and e.get('dribble') and out):
            # previous dribble of the same player, optionally followed by one short non-dribble hold
            j = len(out) - 1
            if out[j]['type'] == 'hold' and not out[j].get('dribble') and out[j]['player'] == e['player'] and out[j]['to'] - out[j]['from'] < gap and j > 0:
                j -= 1
            a = out[j]
            if a['type'] == 'hold' and a.get('dribble') and a['player'] == e['player'] and e['from'] - a['to'] < gap:
                del out[j + 1:]
                h0 = a.get('hand', 1)
                cur = h0
                for c in a.get('cross', []):
                    cur = -cur
                h1 = e.get('hand', 1)
                cross = list(a.get('cross', []))
                if h1 != cur:
                    cross.append(round((a['to'] + e['from']) / 2, 3))
                cross += e.get('cross', [])
                a['to'] = e['to']
                if cross:
                    a['cross'] = cross
                continue
        out.append(e)
    play['ball'] = out
    return play


# ---------------------------------------------------------------- catch control (2026-12-09, owner review E2AL-003)
SECURE_CATCH = 0.3  # s the ball stays in both hands after a catch before the first bounce


def secure_catches(play, secure=SECURE_CATCH, min_dribble=0.55):  # 0.55 (was 0.3): room for one real bounce
    """E2A rule: nobody dribbles on the catch frame. A dribble hold that starts where a pass ends (the engine bounces the
    ball within 0.25 s of the contact, from a hand that is still turning: in V1 the ball left the receiver's hands and hit
    the floor behind him, E2AL-003 0:44 / 0:48 / 2:18 / 3:12) becomes CATCH (two hands, chest pocket) for `secure` s and
    then the dribble, which the engine starts from the pocket (pocket -> dribbling hand, in front of the trunk). A dribble
    too short to keep `min_dribble` s after the secure phase is held the whole time (the caller must make that legal:
    ballhandling_audit TRAVEL / LAYUP). Only holds whose start is a pass end are touched."""
    ends = {(e['to'], round(e['t1'], 3)) for e in play['ball'] if e['type'] == 'pass'}
    out = []
    for e in play['ball']:
        if e['type'] == 'hold' and e.get('dribble') and (e['player'], round(e['from'], 3)) in ends:
            cut = round(e['from'] + secure, 3)
            if e['to'] - cut >= min_dribble:
                out.append({'type': 'hold', 'player': e['player'], 'from': e['from'], 'to': cut, 'pocket': True, 'secure': True})
                out.append({**e, 'from': cut})
                continue
            out.append({k: v for k, v in e.items() if k not in ('dribble', 'hand', 'cross')} | {'pocket': True, 'secure': True})
            continue
        out.append(e)
    play['ball'] = out
    return play


def auto_cross(play, near=3.0, min_run=0.45, step=0.1):
    """(2026-12-09, E2AL-003 V2, opt-in) protecting hand WITH crossovers: when the nearest defender changes side during one
    dribble (a ball screen: the handler sells one way, the defender goes under/over, he comes off the other side), the
    dribble starts in the hand away from the defender and crosses over where the defender switches sides. Runs shorter
    than `min_run` s are ignored (a defender passing behind). Overwrites hand/cross of dribbles it decides on."""
    for h in play['ball']:
        if h['type'] != 'hold' or not h.get('dribble') or h.get('handSet'):
            continue
        ts = [h['from'] + k * step for k in range(int((h['to'] - h['from']) / step) + 1)]
        if h['to'] - ts[-1] > 0.02:
            ts.append(h['to'])   # (2026-12-09, E2AL-009 gap help) a helper arriving in the last bounces counts too
        sides = []
        for t in ts:
            s, d, _ = defender_side(play, h['player'], t)
            sides.append(s if d < near else 0)
        runs = []  # [side, t0, t1]
        for t, s in zip(ts, sides):
            if s == 0:
                continue
            if runs and runs[-1][0] == s:
                runs[-1][2] = t
            else:
                runs.append([s, t, t])
        runs = [r for r in runs if r[2] - r[1] >= min_run - 1e-6 or (r[2] >= h['to'] - 1e-6 and r[2] - r[1] >= min_run - step - 1e-6)] or runs[:1]
        merged = []
        for r in runs:
            if merged and merged[-1][0] == r[0]:
                merged[-1][2] = r[2]
            else:
                merged.append(r)
        if not merged:
            continue
        h['hand'] = -merged[0][0]
        cross = [round((a[2] + b[1]) / 2, 3) for a, b in zip(merged, merged[1:])]
        cross = [c for c in cross if h['from'] + 0.2 < c < h['to'] - 0.2]
        if cross:
            h['cross'] = cross
        else:
            h.pop('cross', None)
        if h['hand'] == 1 and not cross:
            h.pop('hand', None)
    return play


def ball_rules(play, secure=0.3):
    """the shared E2A ball-handling rules every Learn play gets when it is written (2026-12-09, owner reviews of
    E2AL-001/002/003, applied to 004-012): (1) secure_catches: nobody dribbles on the catch frame, (2) auto_hands +
    auto_cross: protecting hand, crossing over where the defender changes side, (3) merge_dribbles: back-to-back
    dribbles are ONE live dribble with crossover bounces (no pick-up + re-dribble), (4) v33 dribbleGuard.
    `secure` = 0 skips (1) and the crossover search (E2AL-001/002 behaviour)."""
    if secure:
        secure_catches(play, secure)
    auto_hands(play)
    if secure:
        no_catch_carry(play, secure)
        auto_hands(play)
        auto_cross(play)
    merge_dribbles(play)
    pullup_gather(play)
    no_carry(play)
    clear_lanes(play)
    play['dribbleGuard'] = True
    return play


def no_catch_carry(play, secure=SECURE_CATCH, gather=1.2, first=1.9, pickup=0.5, min_dribble=0.55):
    """(2026-12-09, E2AL-006 / 012 review) a ball caught on the move (pass or rebound) and then HELD may cover a legal
    gather only: `gather` m before a pass / shot / the end, `first` m before the first bounce. Longer carries become
    secure catch (`secure` s, two hands) + dribble: up to `pickup` s before the pass / shot that follows, to the end of the
    play when nothing follows, or (hold then dribble) the dribble simply starts after the secure phase. Rebounds count
    as catches. Holds that start the play (throw-ins, a set inbounder running the endline) are not touched."""
    ends = {(e['to'], round(e['t1'], 3)) for e in play['ball'] if e['type'] == 'pass'}
    ends |= {(e['player'], round(e['t1'], 3)) for e in play['ball'] if e['type'] == 'reb'}
    ev = play['ball']
    i = 0
    while i < len(ev):
        h = ev[i]
        if h['type'] == 'hold' and not h.get('dribble') and (h['player'], round(h['from'], 3)) in ends:
            tr = play['tracks'].get(h['player']) if isinstance(play['tracks'], dict) else None
            nx = ev[i + 1] if i + 1 < len(ev) else None
            if tr is not None:
                L = _plen(tr, h['from'], h['to'])
                cut = round(h['from'] + secure, 3)
                if nx is not None and nx['type'] == 'hold' and nx.get('dribble') and nx['player'] == h['player']:
                    if L > first and nx['from'] > cut + 1e-6:
                        h['to'] = cut
                        nx['from'] = cut
                        h['pocket'] = h['secure'] = True
                elif L > gather:
                    end = h['to'] if nx is None or nx['type'] == 'hold' else round(h['to'] - pickup, 3)
                    if end - cut >= min_dribble:
                        dr = {'type': 'hold', 'player': h['player'], 'from': cut, 'to': end, 'dribble': True}
                        rest = [{'type': 'hold', 'player': h['player'], 'from': end, 'to': h['to']}] if end < h['to'] - 1e-6 else []
                        ev[i:i + 1] = [{**h, 'to': cut, 'pocket': True, 'secure': True}, dr] + rest
                        i += 2 + len(rest)
                        continue
        i += 1
    return play


def pullup_gather(play, gather=0.5, min_dribble=0.4):
    """(2026-12-09, E2AL-004 drop pull-up) a shot or layup taken off the dribble needs a real pick-up: the dribble ends
    >= `gather` s before the release / take-off (two-hand gather, set, rise). With 0.12 s the v33 shot arms started inside
    the dribble and the handler ran the last bounces holding the ball. Only shortens dribbles that stay >= min_dribble."""
    ev = play['ball']
    for i, e in enumerate(ev[:-2]):
        h, nx = ev[i + 1], ev[i + 2]
        if e['type'] == 'hold' and e.get('dribble') and h['type'] == 'hold' and not h.get('dribble') and h['player'] == e['player'] \
                and nx['type'] == 'shot' and nx['player'] == e['player'] and nx['t0'] - e['to'] < gather - 1e-6:
            new = round(nx['t0'] - gather, 3)
            if new - e['from'] >= min_dribble:
                e['to'] = new
                h['from'] = new
                e['cross'] = [c for c in e.get('cross', []) if c < new - 0.2]
                if not e['cross']:
                    e.pop('cross')
    return play


def _plen(tr, t0, t1, dt=0.02):
    L, p, t = 0.0, _ppos(tr, t0), t0
    while t < t1 - 1e-9:
        t = min(t1, t + dt)
        q = _ppos(tr, t)
        L += math.dist(p, q)
        p = q
    return L


def no_carry(play, gather=1.9, pickup=0.5):
    """(2026-12-09, E2AL-005 / 010 steals: the defender dribbled 0.6 s and then ran 4 m holding the ball = travel) a
    held ball after a dribble may cover at most a legal gather (`gather` m). Otherwise the dribble goes on: to the end of
    the play when nothing follows, or until `pickup` s before the pass / shot / layup that follows."""
    ev = play['ball']
    i = 1
    while i < len(ev):
        d, h = ev[i - 1], ev[i]
        if d['type'] == 'hold' and d.get('dribble') and h['type'] == 'hold' and not h.get('dribble') and h['player'] == d['player']:
            tr = play['tracks'][h['player']]
            if _plen(tr, h['from'], h['to']) > gather:
                nx = ev[i + 1] if i + 1 < len(ev) else None
                if nx is None or nx['type'] == 'hold':
                    d['to'] = h['to']
                    del ev[i]
                    continue
                new = round(h['to'] - pickup, 3)
                if new > d['to']:
                    d['to'] = new
                    h['from'] = new
        i += 1
    return play


def _bump_track(tr, t0, t1, dx, dy):
    """add a smooth offset (0 -> (dx, dy) -> 0, smoothstep in and out) to a waypoint track between t0 and t1"""
    tm = 0.5 * (t0 + t1)
    for t in (t0, tm, t1):
        if not any(abs(w[0] - t) < 1e-4 for w in tr):
            p = _ppos(tr, t)
            tr.append([round(t, 4), round(p[0], 4), round(p[1], 4)])
    tr.sort(key=lambda w: w[0])
    for w in tr:
        if t0 < w[0] < t1:
            u = (w[0] - t0) / (t1 - t0)
            k = 1 - abs(2 * u - 1)
            k = k * k * k * (k * (6 * k - 15) + 10)      # smootherstep: zero velocity AND acceleration at the ends
            w[1] = round(w[1] + dx * k, 4)
            w[2] = round(w[2] + dy * k, 4)


def clear_lanes(play, clear=0.75, onball=1.7, max_nudge=0.6):
    """E2A rule (2026-12-09, owner reviews E2AL-002/003 + audit of 004-012: 'the ball goes through the defender'): a
    pass is only thrown into an open lane. For every pass, any player within `clear` m of the ball's ground path while
    the ball is below head height is fixed: (a) the passer's own on-ball defender (within `onball` m of the passer at
    the release) plays the passer's other shoulder: a smooth lateral step out of the lane (<= max_nudge m, around the
    release); (b) anybody else in the lane in the middle of the flight -> the pass becomes a lob over him (overhead, high
    arc), as a coach would teach ('pase bombeado'). Teammates / blockers right next to the receiver are left to the
    audit (ball_contact_audit.mts) and the play author."""
    tr = play['tracks']
    for e in play['ball']:
        if e['type'] != 'pass' or e.get('intercept') or e.get('style') == 'handoff':
            continue
        a = _ppos(tr[e['from']], e['t0'])
        b = _ppos(tr[e['to']], e['t1'])
        L = math.dist(a, b)
        if L < 1.0:
            continue
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        team = e['from'][0]
        lob = False
        for pid in list(tr):
            if pid in (e['from'], e['to']):
                continue
            worst = None
            for k in range(1, 20):
                u = k / 20
                t = e['t0'] + (e['t1'] - e['t0']) * u
                q = _ppos(tr[pid], t)
                bx, by = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
                dd = math.dist(q, (bx, by))
                if dd < clear and (worst is None or dd < worst[0]):
                    worst = (dd, u, t, q)
            if worst is None:
                continue
            dd, u, t, q = worst
            if u > 0.85:
                continue                                   # at the receiver: catch contact, author's call
            near_passer = math.dist(_ppos(tr[pid], e['t0']), a) < onball
            if pid[0] != team and ((near_passer and u < 0.45) or L < 5.0):
                # (short passes cannot be lobbed: the defender in the lane is stepped out of it instead)
                # (a) step the on-ball defender out of the lane, perpendicular, on the side he already leans to
                cx = (q[0] - a[0]) * uy - (q[1] - a[1]) * ux     # signed lateral offset
                sgn = 1 if cx >= 0 else -1
                need = min(max_nudge, clear - abs(cx) + 0.05)
                if need > 0:
                    # wide window (>= 1.1 s in, 1.2 s out): the step adds < 5 m/s2 (validators: <= 12 m/s2). Tried on the
                    # side he leans to, then the other, full then 3/4 size; kept only if no body overlap and no
                    # acceleration spike results, else the play is left as is for the audit / author
                    w0, w1 = max(0.0, min(e['t0'], t) - 1.1), max(e['t0'] + 1.2, t + 0.9)
                    base = [list(w) for w in tr[pid]]
                    for sg, kk in ((sgn, 1.0), (-sgn, 1.0), (sgn, 0.75), (-sgn, 0.75)):
                        n2 = need if sg == sgn else need + 2 * abs(cx)
                        if n2 * kk > max_nudge + 0.25:
                            continue
                        tr[pid] = [list(w) for w in base]
                        _bump_track(tr[pid], w0, w1, sg * uy * n2 * kk, -sg * ux * n2 * kk)
                        if _nudge_ok(play, pid, w0, w1, base):
                            break
                    else:
                        tr[pid] = base
                        # (2026-12-09, E2AL-006 / 011) no safe step (a trapper, a crowded spot): the pass goes OVER
                        # him instead of through his legs ('pase bombeado'), if the ball would really touch him
                        if e.get('style') != 'overhead' and u >= 0.1:
                            lob = True
            elif 0.15 <= u <= 0.85 and e.get('style') != 'overhead':
                lob = True
        if lob:
            e['style'] = 'overhead'
            e['arc'] = max(e.get('arc', 0), 3.4)
            e['lobbed'] = True                             # marker: clear_lanes turned it into a lob
            # SYS-2 (13 Dec 2026): a lob keeps the authorised apex, so its flight is capped (never lengthened); the catch
            # (receiver's hold) moves with t1
            full = play.get('court') == 'full'
            e['arc'] = min(e['arc'], 4.0 if full else 3.4)
            t1n = round(e['t0'] + min(e['t1'] - e['t0'], pass_tmax('overhead', e['arc'], full)), 3)
            if t1n < e['t1'] - 1e-6:
                for h in play['ball']:
                    if h['type'] == 'hold' and h['player'] == e['to'] and abs(h['from'] - e['t1']) < 1e-3:
                        h['from'] = t1n
                for k, v in (play.get('marks') or {}).items():
                    if k.endswith('_c') and abs(v - e['t1']) < 1e-3:
                        play['marks'][k] = t1n
                e['t1'] = t1n
    return play


def _acc_max(tr, t0, t1):
    best = 0.0
    t = t0
    while t <= t1:
        p0, p1, p2 = _ppos(tr, t - 0.1), _ppos(tr, t), _ppos(tr, t + 0.1)
        best = max(best, math.hypot(p0[0] - 2 * p1[0] + p2[0], p0[1] - 2 * p1[1] + p2[1]) / 0.01)
        t += 0.02
    return best


def _nudge_ok(play, pid, t0, t1, base, gap=0.62, acc=11.8):
    """a clear_lanes step is kept only if it creates no body overlap (validate.py: 0.62 m, same team 0.8 m), no
    acceleration spike above the original, and the player is not a trapper (press traps keep their geometry)"""
    for ev in (play.get('learnMeta') or {}).get('events', []):
        if ev.get('type') == 'trap' and pid in ev.get('by', []) and ev['t'] < t1 and ev.get('until', 999) > t0:
            return False
    tr = play['tracks']
    t = t0
    while t <= t1:
        p = _ppos(tr[pid], t)
        for q, qt in tr.items():
            g = (0.82 if q[0] == pid[0] else gap + 0.03)
            if q != pid and math.dist(p, _ppos(qt, t)) < g and math.dist(_ppos(base, t), _ppos(qt, t)) >= g - 1e-6:
                return False
        t += 0.02
    return _acc_max(tr[pid], t0, t1) <= max(acc, _acc_max(base, t0, t1) + 0.3)
