"""E2A Graphics Engine V2 / tactics: REACTIVE DEFENCE.

Given the attackers' tracks and the ball, five defenders are simulated at 50 Hz. Nobody is moved to a preset spot: every step each
defender looks at the attackers and the ball AS THEY WERE `reaction` seconds ago (0.12-0.25 s, per player, deterministic), turns
his role and the coverage into a spot that depends on them, and runs there inside human limits (feasible.py: start 7 m/s^2 fading
with speed, braking <= 7, turning <= 7.5, slides <= 3.6 m/s, sprints <= 6.3 m/s), going AROUND bodies, never through them.
"Beaten", "late help", "hit by the screen" are therefore results of the physics, not of the script.

Coverage dictionary (scenario spec, key "coverage"):
  scheme        'man' (default) | 'zone23' | 'zone212' | 'zone131'
  free          (zone131, opt-in) reactions from the moment the ball comes off a screen past the screener with nobody within 1.35 m (mark `free`):
                  {'drop': {'X5': 2.7}, 'wait': {'X3': 'O4'}, 'stay': {'X4': 'O5'}}
                `drop` man backs up between ball and rim to that many metres from the hoop, then steps up (late, mark `recover.X5`) when the handler stops;
                `wait` man shows one hard step at the ball ({'on': 'O4', 'step': 0.7, 'dur': 0.35, 'gap': 2.4}) and sinks back toward that attacker;
                `stay` man side-fronts that attacker on the ball side. Without `free` the nearest man of the zone simply takes the ball
  gap131        [1.25, 1.0]   (zone131) metres the 1-3-1 ball man stays in front of the ball, far from (> 7.1 m) / near the hoop
  shade131      {'X1': 0.4}   (zone131, default) metres the ball man shades the ball's middle shoulder above the free-throw line: the point forces the ball
                              to the side. Closeouts brake with braking.closeout (3.1)
  slide131      (zone131, opt-in, Zone Busters 13 "Slide": the runner leaves the baseline, the weak-side post slides behind the zone)
                  {'runner': {'X4': {'wait': 0.3, 'shade': 0.7, 'gap': 1.0, 'brake': 3.6, 'recover': 0.25}}, 'high': {'X5': 'O5'},
                   'weak': {'X2': {'watch': 'O1', 'share': 0.45, 'late': 0.2}}}
                `runner` closes out on a corner ball only once it is CAUGHT there: while it flies he takes one adjustment step of `shade` m toward it,
                  then he waits `wait` s more than his reaction (the man behind him) and sprints out (mark `X4.go` = his first step). When the ball leaves
                  the corner past him he needs `recover` s to stop and turn, then runs back at the ball and the rim (mark `X4.recover`; after the shot he
                  keeps recovering to the rim);
                `high` middle man stays with that attacker while he is high (free-throw line, elbows): between him and the rim, shaded to the ball,
                  instead of dropping to the ball-side post; a team mate whose spot falls on that attacker keeps his top side. A pass to the rim makes
                  him turn (0.2 s) and collapse late from where he stands;
                `weak` wing keeps the skip pass in mind: with the ball low on the other side he stays `share` of the way from his rim spot to the split
                  between `watch` and the rim, and rotates to the rim only when an attacker slides under the basket to the ball side (seen `late` s
                  after his reaction; mark `X2.help`). Reactions are logged (sprints out to / recovers to / helps on)
  out           'X3' | 'X5'   (zone212) who of the second line leaves his area when the ball comes off the screens free (default: nobody, they stay home)
  stay          ['X5']        (zone23) from the catch in the lane on, these men never step up to the ball and hold their spot (high-post read: the middle man stays low)
  collapse      {'X3': 'O4'}  (zone23) from the catch in the lane on, this man leaves his area for this attacker under the rim (the corner is left open)
  late          {'X1': 0.3}   (zone23) extra seconds, counted from the catch in the lane, before this man reacts to it
  highpost      {'step': 'X5', 'shade': -0.6}   (zone23) ball (or pass) at the free-throw line: only `step` steps up (his spot moved `shade` m sideways), the others keep the
                              HIGH spots instead of shrinking to the rim
  pin           {'X2': 0.9}   seconds a well set screen holds this defender once his chest is on it (default: 0.45 s of slow fighting through)
  one_pass      'gap' (default) | 'deny'              defenders one pass away
  ball_screen   'drop' | 'switch' | 'hedge' | 'show' | 'blitz' | 'ice'       (what the screener's defender does)
  on_ball       'over' (default) | 'under' | 'ice'    (how the ball defender takes the screen)
  off_screen    'trail' (default) | 'under' | 'switch'
  help          'auto' (default) | 'X4' | 'none'      who helps when the first line is beaten
  hug           {'X3': 0.4}   0 = full help position, 1 = attached to his shooter (scouting report)
  delay         {'X3': 0.1}   extra reaction seconds of one defender (attention on the shooter, blind side); in zone212 they count from the decision on
  shade         {'X2': 0.25}  metres the ball defender shades (+ = toward the middle, - = toward the sideline)
  closeout      {'X4': 1.9}   metres from the shooter where this defender ends his close-out (default 1.1). A man who is LATE stops
                              short with a hand up: he never runs into the space where the shooter has to land
  reaction      0.18          base reaction (s)
  braking       {'help': 5.6, 'closeout': 5.4}   m/s^2 of the stop (defaults 3.7 and 3.1: long, soft stops). Higher = he RUNS until the last
                              metre and stops on two feet
  meet          0.2           the helper picks one spot on the line of the drive where he is set this many seconds before the ball comes and
                              stops there with two feet (default: he keeps walking with the ball)
  rotate        'x-out'       after a kick to the helper's man: next man to the ball, helper to the other shooter, the rest stay (default: the
                              five solve the match-ups by distance)
  recover       {'X4': 0.2}   extra seconds before a defender who has just helped runs out to the next shooter (he has to turn round)
  trail         {'X5': 1.7}   a man hit by a blind screen turns late and stays this far behind the cutter he lost: he does not contest
  hip           [1.05, 0.75]  metres beside and behind the driver at which the beaten defender chases once the help has the front (0.80, 0.60)
  tag_gap       1.25          the low man who tags a roller stops this far from him, on the side he comes from (default: in front of the rim)
  rim           {'X5': {'at': 'feed.release', 'watch': 'O3', 'gap': 1.2, 'speed': 4.4}}   opt-in (short roll V002): from `at` (resolved by scenario.py) the
                              man leaves his roller to the tagger and rotates to the rim on the cutter's line: a spot `gap` m from the hoop toward `watch` (never closer than `stop`, 1.1 m, to him),
                              running at most `speed` m/s, braking on two feet; then he contests the finish (after_shot). `hold` s first he sits in his drop (no closeout on the roller)
  flyby         {'X2': {'at': 'fake.start', 'dur': 0.55, 'past': 1.7, 'land': 0.6}}   opt-in: the closing defender BITES on the shot fake: from `at`
                              (seconds or a mark, resolved by scenario.py) for `dur` s he sprints through the shooter's spot and ends `past` m beyond
                              it and `side` m (0.8) to his baseline side (around the body, never through it), then needs `land` s to stop and turn before he can chase again
"""
import cmath
import itertools
import math

from geo import (DT, HOOP, F, clamp, cross, dot, in_corner, is_three, seg, side, smooth, time_for, unit)

V_SLIDE, V_BACK, V_RUN, V_SPRINT = 3.6, 3.2, 4.6, 6.3
A_LAT, A_BRAKE, A_TOT = 7.0, 6.5, 8.2
R_BODY = 0.64                                  # closest a defender lets his centre come to another body (m)
BLIND = ('back', 'hammer')                     # screens set where he does not look: he only learns about them at the contact
CONTACT = 0.80                                 # centres closer than this = body contact with a screen


class Ctx:
    """what everybody can see: attackers' tracks sampled at DT, ball owner, flights, screens (built by scenario.py)"""

    def __init__(self, dur, tracks, ball, screens=()):
        self.dur, self.n = dur, int(round(dur / DT)) + 1
        self.t = [k * DT for k in range(self.n)]
        self.P, self.V = {}, {}
        for o, wp in tracks.items():
            E = F.EngineTrack(wp)
            p = [complex(*E.pos(t)) for t in self.t]
            self.P[o] = p
            self.V[o] = [(p[min(k + 1, self.n - 1)] - p[max(k - 1, 0)]) / (DT * (min(k + 1, self.n - 1) - max(k - 1, 0))) for k in range(self.n)]
        self.ball, self.screens = ball, list(screens)
        self.owner, self.flight, self.live = [None] * self.n, [None] * self.n, [False] * self.n
        self.shot_k = None
        for e in ball:
            if e['type'] == 'hold':
                for k in range(self.k(e['from']), self.k(e['to']) + 1):
                    self.owner[k] = e['player']
                    self.live[k] = bool(e.get('dribble'))
            elif e['type'] == 'pass':
                for k in range(self.k(e['t0']), self.k(e['t1'])):
                    self.owner[k], self.flight[k] = e['to'], e
            elif e['type'] in ('shot', 'layup'):
                self.shot_k = self.k(e['t0'])
                self.shooter = e['player']
                for k in range(self.k(e['t0']), self.n):
                    self.owner[k] = None

    def k(self, t):
        return max(0, min(self.n - 1, int(round(t / DT))))


# ---------------------------------------------------------------- coaching geometry (pure functions of positions)
def guard_spot(H, gap=None, shade=0.0):
    """on the ball: between the ball and the basket. The gap grows with the distance to the basket (respect the drive)."""
    d = abs(HOOP - H)
    if gap is None:
        gap = 0.95 + 0.25 * smooth(d, 6.0, 9.0)
    aim = HOOP + 1j * 1.3 * smooth(-H.imag, -1.9, -0.9)      # ball level with the board: protect the front of the rim, not the back of the board
    u = unit(aim - H)
    s = u * gap
    if shade:
        mid = 1 if H.real < 0 else -1                        # x direction of the middle of the floor
        n = u * 1j if (u * 1j).real * mid > 0 else -u * 1j
        s += n * shade
    return H + s


def shell_spot(M, B, one_pass='gap', hug=0.0, drive=0.0):
    """off the ball: ball - you - man triangle. The farther the man is from the ball, the more the defender helps
    (one pass away: gap about 1.8 m off; two passes away: one foot in the paint; opposite corner: rim line = low man)."""
    d = abs(M - B)
    a, b = 0.20, clamp(0.12 + 0.05 * (d - 5.8), 0.07, 0.50)
    b = min(0.56, b + 0.045 * clamp(drive - 0.8, 0.0, 3.5))    # the ball attacks the basket: everybody sinks a step
    near = abs(M - HOOP)
    if near < 4.2:                                            # a man near the rim is guarded tight, ball side and goal side
        k = smooth(4.2 - near, 0.0, 1.6)
        a, b = a * (1 - 0.35 * k), b * (1 - 0.45 * k)
    if one_pass == 'deny' and d < 7.0:
        w = 1 - smooth(d, 6.0, 7.0)
        p = M + unit(B - M) * 1.15 + unit(HOOP - M) * 0.45
        q = M + (B - M) * a + (HOOP - M) * b
        T = q + (p - q) * w
    else:
        T = M + (B - M) * a + (HOOP - M) * b
    if hug:
        T += (M + unit(HOOP - M) * 0.95 + unit(B - M) * 0.45 - T) * hug
    if abs(T - M) < 0.95:
        T = M + unit(T - M) * 0.95
    return T


def split_spot(M1, M2, B):
    """guard two: between the two open attackers, pulled toward the ball so both passes can be reached"""
    m = (M1 + M2) / 2
    T = m + (B - m) * 0.24
    r = abs(M2 - HOOP)
    if r < 5.0:                                       # the helper left a big near the rim: take away the dump-off first
        k = 1 - smooth(r, 3.6, 5.0)
        T += (M2 + unit(unit(HOOP - M2) + unit(B - M2) * 0.6) * 0.98 - T) * 0.85 * k
    return T


def closeout_spot(C, gap=1.1):
    return C + unit(HOOP - C) * gap


# settled 2-3 zone spots by ball location: E2A Learn table (learn/lib/playkit.py ZONE_R, coach standard, engine x = -sx), interpolated
_Z = {'TOP': ((0.0, 8.75), {'X1': (1.65, 7.05), 'X2': (-1.65, 7.05), 'X3': (3.25, 2.55), 'X4': (-3.25, 2.55), 'X5': (0.0, 2.75)}),
      'SLOT': ((-2.3, 8.55), {'X1': (0.6, 6.6), 'X2': (-1.95, 7.35), 'X3': (2.9, 2.45), 'X4': (-3.35, 2.6), 'X5': (-0.6, 2.7)}),
      'WING': ((-5.05, 7.0), {'X1': (-0.55, 6.3), 'X2': (-4.15, 6.1), 'X3': (1.25, 2.3), 'X4': (-4.15, 2.75), 'X5': (-1.95, 2.25)}),
      'CORNER': ((-6.85, 1.25), {'X1': (-0.3, 5.45), 'X2': (-3.15, 5.0), 'X3': (0.6, 2.15), 'X4': (-6.0, 1.65), 'X5': (-2.35, 1.85)}),
      'SHORT': ((-4.25, 0.95), {'X1': (-0.15, 5.5), 'X2': (-3.0, 5.3), 'X3': (0.8, 2.1), 'X4': (-4.9, 1.75), 'X5': (-3.2, 1.45)}),
      'GAP': ((-3.6, 3.2), {'X1': (-0.9, 5.35), 'X2': (-3.3, 5.0), 'X3': (0.95, 2.3), 'X4': (-5.1, 2.3), 'X5': (-2.6, 2.75)}),   # ball in the mid-post gap: engine addition
      'HIGH': ((0.0, 5.25), {'X1': (0.9, 6.45), 'X2': (-0.9, 6.45), 'X3': (2.6, 2.5), 'X4': (-2.6, 2.5), 'X5': (0.0, 3.05)})}
_MIR = {'X1': 'X2', 'X2': 'X1', 'X3': 'X4', 'X4': 'X3', 'X5': 'X5'}


def _mirrored(table, mir=None):
    mir = mir or _MIR
    out = []
    for b, s in table.values():
        out.append((complex(*b), {i: complex(*p) for i, p in s.items()}))
        if abs(b[0]) > 0.1:
            out.append((complex(-b[0], b[1]), {mir[i]: complex(-p[0], p[1]) for i, p in s.items()}))
    return out


ZONE_KEYS = _mirrored(_Z)


# settled 2-1-2 spots: two on top (X1 right half of the engine floor, X2 left), X5 in the middle, two low. Small slides: the zone keeps its shape and
# sinks to the rim when the ball gets there
_Z212 = {'SLOT': ((4.2, 9.4), {'X1': (2.50, 7.00), 'X2': (-1.55, 6.65), 'X3': (-3.60, 2.30), 'X4': (3.50, 2.30), 'X5': (0.0, 4.20)}),
         'TOP': ((0.0, 9.0), {'X1': (1.75, 7.0), 'X2': (-1.75, 7.0), 'X3': (-3.55, 2.35), 'X4': (3.55, 2.35), 'X5': (0.0, 4.35)}),
         'WING': ((-4.6, 7.2), {'X1': (0.30, 6.60), 'X2': (-3.70, 6.15), 'X3': (-3.95, 2.60), 'X4': (2.25, 2.45), 'X5': (-0.60, 4.20)}),
         'RIM': ((-1.6, 2.0), {'X1': (0.90, 4.90), 'X2': (-1.60, 5.10), 'X3': (-2.70, 3.10), 'X4': (0.95, 2.35), 'X5': (-0.55, 2.95)}),
         'FRONT': ((0.0, 3.0), {'X1': (1.50, 5.20), 'X2': (-1.50, 5.20), 'X3': (-1.70, 2.45), 'X4': (1.70, 2.45), 'X5': (-0.10, 4.00)})}
KEYS_212 = _mirrored(_Z212)


# settled 1-3-1 spots (scheme 'zone131', opt-in, E2A Zone Busters 13-17): E2A Learn 013 table (template/learn/lib/zone131.py on claude/project-thread-jhhicm,
# coach frame, engine x = -sx) renumbered as the briefs call the men: X1 point, X2 LEFT wing (+x), X3 RIGHT wing (-x), X5 middle, X4 the baseline runner.
# One change: with the ball at a slot the ball-side wing waits one step INSIDE the slot-to-wing passing lane (Learn: in it), so the pass can be made and he
# closes out on the catch. Keys are written for the ball on the right (-x) and mirrored (X2 <-> X3)
_Z131 = {'TOP': ((0.0, 8.9), {'X1': (0.0, 7.65), 'X2': (4.1, 6.1), 'X3': (-4.1, 6.1), 'X5': (0.0, 5.35), 'X4': (0.0, 2.45)}),
         'SLOT': ((-2.6, 8.4), {'X1': (-1.75, 7.45), 'X2': (3.3, 5.75), 'X3': (-3.95, 5.25), 'X5': (-0.7, 5.3), 'X4': (-0.9, 2.35)}),
         'WING': ((-5.3, 6.2), {'X1': (-2.4, 7.75), 'X2': (1.35, 3.6), 'X3': (-4.3, 6.25), 'X5': (-1.65, 5.15), 'X4': (-3.75, 2.15)}),
         'CORNER': ((-6.85, 1.3), {'X1': (-2.05, 5.85), 'X2': (0.45, 2.45), 'X3': (-4.85, 4.05), 'X5': (-2.6, 2.75), 'X4': (-6.0, 1.6)}),
         'SHORT': ((-4.3, 1.0), {'X1': (-2.5, 5.7), 'X2': (0.5, 2.4), 'X3': (-4.9, 3.65), 'X5': (-2.05, 2.75), 'X4': (-3.55, 1.45)}),
         'HIGH': ((0.0, 5.6), {'X1': (0.0, 6.45), 'X2': (2.75, 5.4), 'X3': (-2.75, 5.4), 'X5': (0.0, 4.3), 'X4': (0.0, 2.35)})}
_MIR131 = {'X1': 'X1', 'X2': 'X3', 'X3': 'X2', 'X4': 'X4', 'X5': 'X5'}
KEYS_131 = _mirrored(_Z131, _MIR131)
ZONE_TABLES = {'zone23': ZONE_KEYS, 'zone212': KEYS_212, 'zone131': KEYS_131}


def zone_spot(d, B, keys=ZONE_KEYS):
    """zone: the five slide as one unit with the ball (inverse-distance blend of the settled spots)"""
    w = [(1 / (0.04 + abs(B - b) ** 3), s[d]) for b, s in keys]
    tot = sum(a for a, _ in w)
    return sum(a * p for a, p in w) / tot


# ---------------------------------------------------------------- body dynamics
def detour(P, T, obstacles):
    """straight line to T, or the tangent around the nearest body in the way. obstacles: [(centre, radius, side)], side +1 passes
    with the body on the right hand, -1 on the left hand, 0 the shorter way."""
    best = None
    for C, R, sd in obstacles:
        w = C - P
        dist = abs(w)
        dd, u, q = seg(C, P, T)
        if dd >= R or dist < 1e-6 or (u <= 0.0 and dist > R):
            continue
        if best is None or dist < best[0]:
            best = (dist, C, R, sd)
    if best is None:
        return T, False
    dist, C, R, sd = best
    w = C - P
    if abs(T - C) < R:                                # the spot itself is taken: stop at the edge of the body
        T = C + unit(T - C if abs(T - C) > 1e-6 else P - C) * R
        if seg(C, P, T)[0] >= R * 0.98:
            return T, True
    if dist <= R:                                     # touching: slide along the body, pushing slightly off it
        n = -w / dist
        tl, tr = n * 1j, -n * 1j
        tg = (tl if dot(tl, T - P) > dot(tr, T - P) else tr) if not sd else (tr if sd > 0 else tl)
        return P + (tg + n * clamp((R - dist) * 6, 0.05, 1.2)) * 0.6, True
    phi = math.asin(min(1.0, R / dist))
    L = math.sqrt(max(0.04, dist * dist - R * R))
    cl, cr = unit(w) * cmath.exp(1j * phi), unit(w) * cmath.exp(-1j * phi)
    if sd:
        d = cl if sd > 0 else cr
    else:
        d = cl if dot(cl, unit(T - P)) >= dot(cr, unit(T - P)) else cr
    return P + d * L, True


def step(P, V, T, VT, vcap, brake, bodies):
    """one 0.02 s step toward T (moving with VT): arrive at rest with a braking law, inside the human acceleration circle"""
    aim, blocked = detour(P, T, [b[:3] for b in bodies if len(b) < 4 or b[3]])
    d = abs(T - P) if not blocked else abs(aim - P) + abs(T - aim)
    Vd = unit(aim - P) * min(vcap, math.sqrt(2 * brake * max(0.0, d))) + VT * (0.0 if blocked else 1.0)
    if abs(Vd) > vcap:
        Vd = unit(Vd) * vcap
    for n, room in ((1j, P.imag - 0.42), (1 + 0j, P.real + 7.2), (-1 + 0j, 7.2 - P.real)):      # the lines: nobody defends from outside
        vin, ok = -dot(Vd, n), math.sqrt(2 * 4.5 * max(0.0, room))
        if vin > ok:
            Vd += n * (vin - ok)
    for b in bodies:                                  # never into another body: no closing speed inside the contact radius
        C, R = b[0], b[1]
        w = P - C
        gap = abs(w) - R
        if gap < 2.4:
            n = unit(w) if abs(w) > 1e-6 else 1 + 0j
            vb = clamp(dot(b[4], n), 0.0, 3.5) if len(b) > 4 else 0.0        # a body that comes at him: he gives way
            vin, ok = vb * (1 - smooth(gap, 0.0, 0.7)) - dot(Vd, n), math.sqrt(2 * 5.0 * max(0.0, gap - 0.02))
            if vin > ok:                              # closing speed he can still brake before the contact
                Vd += n * (vin - ok)
            if gap < 0.0:
                Vd += n * min(2.6, -gap * 9.0)
    a = (Vd - V) / 0.11
    s = abs(V)
    if s > 0.35:
        h = V / s
        at, an = clamp(dot(h, a), -A_BRAKE, F.a_start(s)), clamp(cross(h, a), -A_LAT, A_LAT)
        m = math.hypot(at, an)
        if m > A_TOT:
            at, an = at * A_TOT / m, an * A_TOT / m
        a = h * complex(at, an)
    elif abs(a) > F.LIMITS['a0']:
        a = unit(a) * F.LIMITS['a0']
    V2 = V + a * DT
    return P + (V + V2) / 2 * DT, V2


# ---------------------------------------------------------------- the defence
class Defence:
    def __init__(self, ctx, players, cov, start=None):
        self.c, self.cov = ctx, cov
        self.fly = {}
        self.ids = [p['id'] for p in players if p['team'] == 'X']
        self.man = {p['id']: p.get('guards') for p in players if p['team'] == 'X'}
        self.home = dict(self.man)
        base = float(cov.get('reaction', 0.18))
        extra = cov.get('delay', {})
        after = cov.get('scheme') == 'zone212'          # in this scheme the extra seconds count from the decision on: until then every read of the play is the same play
        self.react = {d: clamp(base + 0.01 * ((i * 3) % 5 - 2), 0.12, 0.25) + (0.0 if after else extra.get(d, 0.0)) for i, d in enumerate(self.ids)}
        self.rk = {d: int(round(v / DT)) for d, v in self.react.items()}
        self.late = {d: v for d, v in extra.items() if after and d in self.react}
        self.marks, self.log = {}, []                   # log: reaction events {who, what, stim, t, delay}
        self.helper = self.tagger = None
        self.help_k = self.tag_k = None
        self.beat_k = None
        self.broken = False
        self.pend = {}                                  # defender -> (k from which his new man counts, man, stimulus time)
        self.done_pass = set()
        self.beat_n = 0
        self.pos, self.vel, self.mode, self.moving = {}, {}, {d: [] for d in self.ids}, {d: False for d in self.ids}
        self.start = start or {}
        self.contact, self.stopping = {}, {}
        self.stand = {}
        self.zonal = cov.get('scheme') in ('zone23', 'zone212', 'zone131')
        self.bx131, self.from131 = {}, {}               # zone131: ball man as each defender last saw it (hysteresis); where a `wait` man started his show step
        self.s131 = {'kc': {}, 'on': {}, 'kr': {}, 'from': {}, 'help': {}}     # zone131 slide131: corner catch / man / release steps of the runner, his step start, weak help step
        self.free_k = self.from_ = None                 # zone212: step at which the ball came off the screens with nobody on it; spot the man who steps out left
        self.rim_k = None                               # zone212: step at which the ball gets to the rim
        self.lane_k = None                              # zone23 high-post reads: step at which the ball is caught in the lane
        self.meet, self.lost_k = None, {}               # spot of a helper who stops the drive; defender -> step at which a blind screen hit him

    # ---- perception
    def see(self, o, k, d):
        """attacker o as defender d sees him at step k: his state one reaction ago, extrapolated along his velocity (that is why
        a change of direction beats a defender)"""
        kd = max(0, k - self.rk[d])
        lead = min(k, self.rk[d]) * DT
        return self.c.P[o][kd] + self.c.V[o][kd] * lead * 0.85, self.c.V[o][kd]

    def seen_owner(self, k, d):
        return self.c.owner[max(0, k - self.rk[d])]

    def spots0(self):
        """legal starting spots at t = 0 (written by the scenario or taken from the same rules)"""
        B0 = self.c.P[self.c.owner[0]][0]
        for d in self.ids:
            if d in self.start:
                self.pos[d] = complex(*self.start[d])
            elif self.zonal:
                self.pos[d] = zone_spot(d, B0, ZONE_TABLES[self.cov['scheme']])
            elif self.man[d] == self.c.owner[0]:
                self.pos[d] = guard_spot(B0, shade=self.cov.get('shade', {}).get(d, 0.0))
            else:
                M0 = self.c.P[self.man[d]][0]
                strong = in_corner(M0) and side(M0) == side(B0, 0.3)
                self.pos[d] = shell_spot(M0, B0, self.cov.get('one_pass', 'gap'), self.cov.get('hug', {}).get(d, 0.45 if strong else 0.0))
            self.vel[d] = 0j

    # ---- events every defender will read with his own delay
    def on_ball(self, k, owner):
        ds = [d for d in self.ids if self.man[d] == owner]
        return min(ds, key=lambda d: abs(self.pos[d] - self.c.P[owner][k])) if ds else None

    def events(self, k):
        c = self.c
        own = c.owner[k]
        # a pass leaves the hand: who takes whom now?
        e = c.flight[k]
        if e is not None and id(e) not in self.done_pass:
            self.done_pass.add(id(e))
            self.reassign(k, e)
        if own is None or c.flight[k] is not None:
            self.beat_n = 0
            return
        H, VH = c.P[own][k], c.V[own][k]
        b = self.on_ball(k, own)
        if self.free_k is not None:                     # what he sees stands still while he is late: the lag grows one step per step, never at once
            for x in self.late:
                self.rk[x] = min(self.rk[x] + 1, int(round(self.react[x] / DT)))
        if self.free_k is None and self.cov.get('scheme') == 'zone212':
            s = max((s for s in c.screens if s['for'] == own), key=lambda s: s['use'], default=None)
            if s and k >= c.k(s['use']) and min(abs(self.pos[d] - H) for d in self.ids) > 1.35:
                self.free_k = k
                self.marks['free'] = c.t[k]
                for x, v in self.late.items():
                    self.react[x] += v
                d = self.cov.get('out')
                if d:
                    self.marks['out'] = c.t[k] + self.react[d]
                    self.log.append({'who': d, 'what': 'steps out to ' + own, 'stimulus': 'ball comes off the screens free', 'stim': round(c.t[k], 2), 'delay': round(self.react[d], 2)})
        if self.free_k is None and self.cov.get('scheme') == 'zone131':     # 1-3-1: the ball comes off a ball screen, past the screener, nobody on it
            s = max((s for s in c.screens if s['for'] == own and s['kind'] == 'ball'), key=lambda s: s['use'], default=None)
            if s and k >= c.k(s['use']) and dot(H - s['spot'], unit(s['exit_dir'])) > 0.2 and min(abs(self.pos[d] - H) for d in self.ids) > 1.35:
                self.free_k = k
                self.marks['free'] = c.t[k]
                fr = self.cov.get('free', {})
                for d in fr.get('drop', {}):
                    self.log.append({'who': d, 'what': 'drops to the paint', 'stimulus': 'ball comes off the screen free', 'stim': round(c.t[k], 2), 'delay': round(self.react[d], 2)})
                for d, w in fr.get('wait', {}).items():
                    on = w if isinstance(w, str) else w['on']
                    self.log.append({'who': d, 'what': 'shows, then stays toward ' + on, 'stimulus': 'ball comes off the screen free', 'stim': round(c.t[k], 2), 'delay': round(self.react[d], 2)})
                for d, o in fr.get('stay', {}).items():
                    self.log.append({'who': d, 'what': 'fronts ' + o, 'stimulus': 'ball comes off the screen free', 'stim': round(c.t[k], 2), 'delay': round(self.react[d], 2)})
        if b and self.beat_k is None and not self.zonal:
            u = unit(HOOP - H)
            rel = self.pos[b] - H
            front, lat = dot(rel, u), abs(cross(rel, u))
            if dot(VH, u) > 1.6 and 1.4 < abs(H - HOOP) < 8.6 and (front < 0.35 or lat > max(0.75, 0.62 * front)):
                self.beat_n += 1
            else:
                self.beat_n = 0
            if self.beat_n >= 3:
                self.beat_k = k
                self.marks['beat'] = c.t[k]
                self.marks['beat.' + own] = c.t[k]
                if self.big_on(k) is None and not (self.tagger and own == self.tag_on):
                    self.pick_helper(k, own, b)
        if self.beat_k is not None and self.helper is None and not (self.tagger and own == self.tag_on) and b and self.big_on(k) is None and self.cov.get('help') != 'none' and abs(H - HOOP) < 7.5:
            self.pick_helper(k, own, b)
        # a roller / cutter free behind the defence: the low man tags him
        if self.tagger is None and not self.zonal and self.cov.get('tag', 'auto') != 'none':
            for s in c.screens:
                r = s['who']
                if s.get('exit') not in ('roll', 'slip') or k < c.k(s['end']) or own == r:
                    continue
                Pr, Vr = c.P[r][k], c.V[r][k]
                g = min(self.ids, key=lambda d: abs(self.pos[d] - Pr) if d not in (b,) else 99)
                u = unit(HOOP - Pr)
                covered = any(dot(self.pos[d] - Pr, u) > 0.2 and abs(self.pos[d] - Pr) < 1.6 for d in self.ids if d != b)
                if dot(Vr, u) > 1.5 and abs(Pr - HOOP) < 6.6 and not covered:
                    self.pick_tagger(k, r, own, b, g)
                    break

    def big_on(self, k):
        """the screener's defender while his ball-screen coverage is alive (he is the help in a pick and roll)"""
        for s in self.c.screens:
            if s['kind'] == 'ball' and self.c.k(s['start']) <= k:
                big = next((d for d in self.ids if self.home[d] == s['who']), None)
                own = self.c.owner[k]
                if own == s['for'] and big:
                    return big
        return None

    def free_helpers(self, own, b):
        out = []
        for d in self.ids:
            if d == b or self.man[d] == own or self.man[d] is None:
                continue
            if self.cov.get('hug', {}).get(d, 0) >= 0.9 and self.cov.get('help') != d:
                continue                                              # scouting report: he never leaves this shooter
            out.append(d)
        return out

    def pick_helper(self, k, own, b):
        if self.helper is not None or self.cov.get('help') == 'none':
            return
        c, H, V = self.c, self.c.P[own][k], self.c.V[own][k]
        vd = max(3.0, abs(V))
        cand = []
        weak = [d for d in self.free_helpers(own, b) if side(c.P[self.man[d]][k], 0.8) != side(H, 0.3)]
        lowman = min(weak, key=lambda d: abs(self.pos[d] - HOOP)) if weak else None
        for d in self.free_helpers(own, b):
            M = c.P[self.man[d]][k]
            if in_corner(M) and side(M) == side(H, 0.3) and self.cov.get('help') != d:
                continue                                              # the strong corner never leaves his shooter
            m = None
            for i in range(1, 12):                                    # earliest point of the drive line he reaches before the ball
                q = H + (HOOP - H) * (i / 12)
                if abs(q - HOOP) < NO_HELP_R:
                    break
                td = max(0.0, abs(q - H) - 1.0) / vd
                th = self.react[d] + time_for(max(0.0, abs(q - self.pos[d]) - 0.1), max(0.0, dot(self.vel[d], unit(q - self.pos[d]))))
                if m is None or td - th > m:
                    m = td - th
            m = -9 if m is None else m
            low = abs(self.pos[d] - HOOP)
            score = m - 0.05 * low - (0.5 if abs(M - H) < 4.5 and is_three(M) else 0.0)
            if self.cov.get('help') == d:
                score += 99
            cand.append((score, d))
        if cand:
            cand.sort(reverse=True)
            d = cand[0][1]
            if any(x == lowman and sc > cand[0][0] - 0.45 for sc, x in cand):
                d = lowman                                            # the low man owns the rim: he goes, unless another is clearly earlier
            self.helper, self.help_k = d, k + self.rk[d]
            self.broken = True
            self.marks['help'] = c.t[k] + self.react[d]
            self.marks['help.' + d] = self.marks['help']
            self.log.append({'who': d, 'what': 'helps on ' + own, 'stimulus': 'ball beats ' + b, 'stim': round(c.t[k], 2), 'delay': round(self.react[d], 2)})

    def pick_tagger(self, k, r, own, b, g):
        c, P, V = self.c, self.c.P[r][k], self.c.V[r][k]
        best = None
        big = next((d for d in self.ids if self.home[d] == r), None)
        for d in self.ids:
            if d in (b, big) or self.man[d] in (own, None) or d == self.helper or (self.cov.get('tag') in self.ids and d != self.cov['tag']):
                continue
            q = P + (HOOP - P) * 0.62
            s = self.react[d] + time_for(abs(q - self.pos[d]))
            M = c.P[self.man[d]][k]
            if in_corner(M) and side(M) == side(c.P[own][k], 0.8):
                s += 0.6                                              # the ball-side corner stays home
            if best is None or s < best[0]:
                best = (s, d)
        if best:
            self.tagger, self.tag_k, self.tag_on = best[1], k + self.rk[best[1]], r
            self.broken = True
            self.marks['tag'] = c.t[k] + self.react[best[1]]
            self.marks['tag.' + best[1]] = self.marks['tag']
            self.log.append({'who': best[1], 'what': 'tags ' + r, 'stimulus': r + ' is free behind the defence', 'stim': round(c.t[k], 2), 'delay': round(self.react[best[1]], 2)})

    def reassign(self, k, e):
        """on the flight of a pass: if somebody has left his man, the five solve the match-ups again (shortest arrival first, the
        ball first) = closeout, X-out or rotation come out of the distances"""
        c = self.c
        if self.cov.get('scheme') == 'zone131':                        # 1-3-1: the new ball man closes out during the flight, the old one shifts with the ball
            rcv, C = e['to'], c.P[e['to']][c.k(e['t1'])]
            self.marks['pass.' + rcv] = e['t0']
            old, new = self.ball_man131(c.P[e['from']][c.k(e['t0'])]), self.ball_man131(C)
            st = {'stimulus': f"pass {e['from']}->{rcv}", 'stim': round(e['t0'], 2)}
            sl = self.cov.get('slide131', {})                          # slide131 (opt-in): its own roles log what they really do
            if new and new in sl.get('runner', {}):
                self.log.append({'who': new, 'what': 'shades toward ' + rcv, **st, 'delay': round(self.react[new], 2)})
            elif new and new in sl.get('high', {}) and abs(C - HOOP) < 2.8:
                self.log.append({'who': new, 'what': 'collapses late on ' + rcv, **st, 'delay': round(self.react[new], 2)})
            elif new:
                self.log.append({'who': new, 'what': 'closes out to ' + rcv, **st, 'delay': round(self.react[new], 2)})
            if old and old != new and not (old in sl.get('runner', {}) and abs(C - HOOP) < 2.8):
                self.log.append({'who': old, 'what': 'shifts with the ball', **st, 'delay': round(self.react[old], 2)})
            return
        if self.zonal:
            return
        rcv, C = e['to'], c.P[e['to']][c.k(e['t1'])]
        self.marks['pass.' + rcv] = e['t0']
        for d, f in self.cov.get('rim', {}).items():                  # short roll V002: the rim man takes the cutter, the tagger keeps the roller
            if f.get('watch') == rcv and e['t0'] >= f['at'] - 1e-6 and self.man[d] != rcv:
                t = self.tagger if self.tagger and self.tagger != d else None
                for x, o in ((d, rcv),) + (((t, e['from']),) if t else ()):
                    self.pend[x] = (k + self.rk[x], o)
                    self.log.append({'who': x, 'what': ('rotates to ' if x == d else 'stays on ') + o, 'from': self.man[x],
                                     'stimulus': f"pass {e['from']}->{rcv}", 'stim': round(e['t0'], 2), 'delay': round(self.react[x], 2)})
                if t:
                    self.tagger = None
                return
        if not self.broken:
            d = self.on_ball(k, rcv)
            if d:
                self.log.append({'who': d, 'what': 'closes out to ' + rcv, 'stimulus': f"pass {e['from']}->{rcv}", 'stim': round(e['t0'], 2), 'delay': round(self.react[d], 2)})
            return
        offs = list(c.P)
        if self.cov.get('rotate') == 'x-out':                         # by the rule: next man to the ball, helper to his man, the rest stay
            return self.x_out(k, e, rcv, C)
        cost = {}
        for d in self.ids:
            for o in offs:
                if o == rcv:
                    T = closeout_spot(C)
                    v = time_for(abs(T - self.pos[d]), max(0.0, dot(self.vel[d], unit(T - self.pos[d]))))
                    w = 2.6 * v + (0.8 * max(0.0, v - (e['t1'] - e['t0']) - 0.3))
                else:
                    T = shell_spot(c.P[o][k], C, self.cov.get('one_pass', 'gap'))
                    w = time_for(abs(T - self.pos[d]), max(0.0, dot(self.vel[d], unit(T - self.pos[d]))))
                if d == self.helper and o == e['from']:
                    w += 0.7                                          # X-out: the helper never runs back the way he came, he takes the next open man
                if self.man[d] != o and self.cov.get('hug', {}).get(d, 0) >= 0.9:
                    w += 2.5                                          # scouting report: he never leaves this shooter
                cost[d, o] = w + (0.0 if self.man[d] == o else 0.12)
        best = min(itertools.permutations(offs), key=lambda pr: sum(cost[d, o] for d, o in zip(self.ids, pr)))
        for d, o in zip(self.ids, best):
            if d in self.lost_k and o == self.man[d]:
                self.log.append({'who': d, 'what': 'was screened and trails ' + o, 'from': o, 'stimulus': f"pass {e['from']}->{rcv}", 'stim': round(e['t0'], 2), 'delay': round(self.react[d], 2)})
                continue
            if o != self.man[d] or o == rcv:
                self.pend[d] = (k + self.rk[d] + (int(round(self.cov.get('recover', {}).get(d, 0.0) / DT)) if d == self.helper else 0), o)
                self.log.append({'who': d, 'what': ('closes out to ' if o == rcv else 'rotates to ') + o, 'from': self.man[d],
                                 'stimulus': f"pass {e['from']}->{rcv}", 'stim': round(e['t0'], 2), 'delay': round(self.react[d], 2)})
        self.helper = None
        if self.tagger and rcv != self.tag_on:                        # the tagger stays with the roller when the pass goes to him
            self.tagger = None
        self.beat_k = None
        self.beat_n = 0
        if all(self.home[d] == o for d, o in zip(self.ids, best)):
            self.broken = False

    def x_out(self, k, e, rcv, C):
        """kick to the man the helper left: the defender who was guarding two runs at the ball, the helper takes the other shooter. Any other
        pass: everybody keeps the man he already has"""
        now = {d: self.pend[d][1] if d in self.pend else self.man[d] for d in self.ids}
        h = self.helper
        if h and now[h] == rcv:
            split = min((d for d in self.ids if d != h and now[d] != e['from'] and side(self.c.P[now[d]][k]) == side(C)), key=lambda d: abs(self.pos[d] - C), default=None)
            if split:
                now[split], now[h] = rcv, now[split]
        for d, o in now.items():
            if o == rcv or o != self.man[d]:
                late = self.cov.get('recover', {}).get(d, 0.0) if d == h else 0.0
                if late:
                    self.stand[d] = k + self.rk[d] + int(round(late / DT))
                self.pend[d] = (max(self.pend[d][0] if d in self.pend else 0, k + self.rk[d] + int(round(late / DT))), o)
                self.log.append({'who': d, 'what': ('closes out to ' if o == rcv else 'rotates to ') + o, 'from': self.man[d], 'stimulus': f"pass {e['from']}->{rcv}",
                                 'stim': round(e['t0'], 2), 'delay': round(self.react[d] + late, 2)})
        self.helper = None
        self.beat_k, self.beat_n = None, 0

    # ---- what defender d wants at step k -> (target, its velocity, speed cap, braking, mode, dead band)
    def decide(self, d, k):
        c, cov = self.c, self.cov
        own = self.seen_owner(k, d)
        if d in self.pend and k >= self.pend[d][0]:
            self.man[d] = self.pend.pop(d)[1]
        if c.shot_k is not None and k >= c.shot_k + self.rk[d]:
            return self.after_shot(d, k)
        if own is None:
            own = next((c.owner[j] for j in range(k, -1, -1) if c.owner[j]), None)
        kd = max(0, k - self.rk[d])
        fl = c.flight[kd]
        B, VB = self.see(own, k, d)
        if fl is not None:                                             # ball in the air: he runs to where it lands
            B, VB = c.P[own][c.k(fl['t1'])], 0j
        man = self.man[d]
        if cov.get('scheme') == 'zone23':
            return self.zone(d, k, own, B, VB, fl)
        if cov.get('scheme') == 'zone212':
            return self.zone212(d, k, own, B, VB, fl)
        if cov.get('scheme') == 'zone131':
            return self.zone131(d, k, own, B, VB, fl)
        M, VM = self.see(man, k, d)
        if d in self.lost_k and (fl is not None or man == own or k >= self.lost_k[d] + int(round(0.45 / DT))):
            return self.trail(d, k, M, VM)
        if k < self.stand.get(d, 0):                                   # he has just stopped the ball: two feet on the floor, the pass goes over him, he turns
            return self.pos[d], 0j, 1.0, 5.0, 'help', 0.10
        rim = cov.get('rim', {}).get(d)
        if rim and isinstance(rim.get('at'), (int, float)) and rim['at'] + self.react[d] <= k * DT < rim['at'] + self.react[d] + rim.get('hold', 0.0):
            return self.pos[d] + unit(HOOP - self.pos[d]) * 0.35, 0j, 0.9, 5.0, 'drop', 0.15   # he sits in his drop, giving ground to the rim, reading roller and cutter
        if rim and isinstance(rim.get('at'), (int, float)) and k * DT >= rim['at'] + self.react[d]:
            W, _ = self.see(rim['watch'], k, d)                       # where he sees the cutter: the spot between him and the rim
            T = HOOP + unit(W - HOOP) * clamp(min(abs(W - HOOP) * 0.6, abs(W - HOOP) - rim.get('stop', 1.1)), 0.0, rim.get('gap', 1.2))
            return T, 0j, rim.get('speed', 4.4), self.cov.get('braking', {}).get('help', 4.5), 'rotate', 0.10
        if man == own:
            return self.ball_defender(d, k, own, B, VB, fl)
        s = self.my_screen(d, k)
        if s:
            r = self.screen_big(d, k, s, own, B, VB)
            if r:
                return r
        if d == self.helper and k >= self.help_k:
            return self.help(d, k, own, B, VB)
        if d == self.tagger and k >= self.tag_k:
            R, VR = self.see(self.tag_on, k, d)
            T = R + unit(HOOP - R) * min(1.0, max(0.75, abs(HOOP - R) * 0.45))
            if abs(R - HOOP) < 1.7:
                T = HOOP + unit(R - HOOP) * 0.75
            if 'tag_gap' in cov:                                       # late: he never gets in front, he arrives from his side
                T = R + unit(self.pos[d] - R) * cov['tag_gap']
            return T, VR * 0.6, V_SPRINT, 4.5, 'tag', 0.06
        lead = self.helper if self.helper and k >= self.help_k + 3 else self.tagger if self.tagger and k >= self.tag_k + 3 else None
        if lead and lead != d and fl is None:                        # help the helper: the next defender guards two
            hm = self.man[lead]
            if hm and hm != own and side(c.P[hm][k]) == side(c.P[man][k]) != 0 and self.next_man(d, lead, k):
                kb = min([kd] + [c.k(x['start']) for x in c.screens if x['on'] == d and x['who'] == hm and x['kind'] in BLIND])
                T = split_spot(M, c.P[hm][kb], B)                     # (he watches the ball: he does not see the screener's last steps)
                return T, 0j, V_RUN, 5.0, 'split', 0.12
        strong = in_corner(M) and side(M) == side(B, 0.3)          # the strong corner never sinks away from his shooter
        T = shell_spot(M, B, cov.get('one_pass', 'gap'), cov.get('hug', {}).get(d, 0.45 if strong else 0.0),
                       0.0 if strong or not c.live[kd] else dot(VB, unit(HOOP - B)))
        # stunt: one pass away from a live drive that comes into his gap: one hard step at the ball, then back to the man
        if cov.get('stunt', True) and c.live[kd] and abs(VB) > 2.5 and abs(M - B) < 6.5 and is_three(M):
            u = unit(HOOP - B)
            dd, uu, q = seg(self.pos[d], B, B + u * min(4.0, abs(HOOP - B)))
            if dd < 2.3 and 0.05 < uu < 0.95:
                T += unit(q - T) * min(0.55, abs(q - T) * 0.4)
                return T, VM * 0.5, V_SLIDE, 5.0, 'stunt', 0.15
        moving_man = abs(VM) > 2.2
        if c.live[kd] and abs(VB) > 0.8 and abs(VM) < 1.5 and abs(B - HOOP) < 9.0 and cov.get('hug', {}).get(d, 0.0) < 0.5:      # the ball is coming: the help never gives ground back
            n = unit(B - self.pos[d])
            T -= n * min(0.0, dot(T - self.pos[d], n))
        return T, VM * 0.55 + VB * 0.18, V_SPRINT if moving_man else V_RUN, 5.0, 'shell' if not moving_man else 'follow', 0.30

    def next_man(self, d, lead, k):
        """of the weak-side defenders left, the one nearest to the helper's man splits the two shooters"""
        c = self.c
        own = c.owner[k]
        hm = c.P[self.man[lead]][k]
        cand = [x for x in self.ids if x != lead and self.man[x] not in (own, None) and side(c.P[self.man[x]][k]) == side(hm)]
        return bool(cand) and d == min(cand, key=lambda x: abs(self.pos[x] - hm))

    def my_screen(self, d, k):
        """ball screen set by the man of d (he must take his coverage)"""
        for s in self.c.screens:
            if s['kind'] == 'ball' and self.home[d] == s['who'] and k >= self.c.k(s['start']) + self.rk[d]:
                return s
        return None

    def screen_big(self, d, k, s, own, B, VB):
        c, how = self.c, self.cov.get('ball_screen', 'drop')
        kd = max(0, k - self.rk[d])
        if own != s['for'] or self.man[d] != s['who'] or c.flight[kd] is not None:
            return None
        C = s['spot']
        ku = c.k(s['use'])
        toward = unit(s['exit_dir'])
        R, VR = self.see(s['who'], k, d)
        if kd < ku:                                                    # the call: into coverage while the screen arrives
            if how in ('drop', 'ice'):
                T = C + unit(HOOP - C) * (2.3 if how == 'drop' else 2.0) + toward * (0.45 if how == 'drop' else 1.0)
            elif how == 'switch':
                T = C + unit(HOOP - C) * 0.95 + toward * 0.25
            else:
                T = C + unit(HOOP - C) * 0.55 + toward * 0.80
            return T, 0j, V_RUN, 5.0, how, 0.25
        dt = (kd - ku) * DT
        dr = abs(HOOP - B)
        if how in ('drop', 'ice'):
            gap = clamp(0.36 * dr, 1.25, 2.5)
            T = B + unit(HOOP - B) * gap
            ahead = dot(R - B, unit(HOOP - B))                         # the roller must never get behind him: the closer he is, the more he goes with him
            if kd * DT > s['end'] and abs(R - HOOP) < 7.6:
                T += (R + unit(HOOP - R) * 1.25 - T) * 0.70 * smooth(ahead, gap - 2.0, gap + 0.2)
            return T, VB * 0.75, V_RUN, 4.5, 'drop', 0.15
        if how in ('hedge', 'show') and dt < 0.75:
            T = B + unit(VB if abs(VB) > 1 else toward) * 1.05
            return T, VB * 0.6, V_RUN + 0.6, 5.0, 'hedge', 0.08
        if how == 'blitz':
            T = B + unit(toward + unit(HOOP - B) * 0.45) * 0.95
            return T, VB * 0.8, V_SPRINT, 5.0, 'blitz', 0.08
        if how in ('hedge', 'show'):
            return R + unit(HOOP - R) * 0.95 + unit(B - R) * 0.25, VR * 0.8, V_SPRINT, 5.0, 'recover', 0.12
        return None

    def ball_defender(self, d, k, own, B, VB, fl):
        c, cov = self.c, self.cov
        fb = cov.get('flyby', {}).get(d)
        if fb and isinstance(fb.get('at'), (int, float)) and fl is None:
            t, t0 = k * DT, float(fb['at'])
            t1, t2 = t0 + fb.get('dur', 0.55), t0 + fb.get('dur', 0.55) + fb.get('land', 0.6)
            if t0 <= t < t1:                                          # he bites: full sprint through the spot, no brake before it
                if d not in self.fly:                                 # beside the shooter (baseline side, away from his dribble), then on past him
                    u = unit(B - self.pos[d])
                    n = u * 1j if (u * 1j).imag < 0 else u * -1j
                    self.fly[d] = B + u * fb.get('past', 1.7) + n * fb.get('side', 0.8)
                return self.fly[d], 0j, V_SPRINT, 2.2, 'closeout', 0.05
            if t1 <= t < t2:                                          # in the air / landing past the shooter: he stops and turns
                return self.pos[d], 0j, 1.0, 6.5, 'recover', 0.10
        stop, brk = cov.get('closeout', {}).get(d, 1.1), cov.get('braking', {}).get('closeout', 3.1)
        if fl is not None or (k - self.rk[d] < 1 and False):
            T = closeout_spot(B, stop)
            return T, 0j, V_SPRINT, brk, 'closeout', 0.05
        far = abs(self.pos[d] - guard_spot(B))
        since = next((k * DT - e['t1'] for e in reversed(c.ball) if e['type'] == 'pass' and e['to'] == own and e['t1'] <= k * DT), 9)
        u = unit(HOOP - B)
        rel = self.pos[d] - B
        front = dot(rel, u)
        if since < 1.2 and far > 0.45 and abs(VB) < 1.5 and front > 0.2:              # still running at the catcher
            return closeout_spot(B, stop), 0j, V_SPRINT, brk, 'closeout', 0.05
        helped = (self.helper and k >= (self.help_k or 0) + 6) or (self.tagger and self.tagger != d and own == self.tag_on and k >= self.tag_k + 6)
        if front < 0.2 and dot(VB, u) > 1.0 and not helped:           # beaten: turn, run, get back between the ball and the rim
            T = B + VB * 0.22 + u * 0.95
            return T, VB * 0.9, V_SPRINT, 5.0, 'chase', 0.05
        if helped and front < 0.75:                                   # the help has the front: stay on the hip where he is, take away the pull-back
            dv = unit(VB) if abs(VB) > 1.2 else u
            sd, back = cov.get('hip', (0.80, 0.60))
            T = B + dv * 1j * (1 if cross(dv, rel) > 0 else -1) * sd - dv * back
            return T, VB * 0.6, V_RUN, 4.5, 'recover', 0.12
        sh = cov.get('shade', {}).get(d, 0.0)
        s = next((x for x in c.screens if x['kind'] == 'ball' and x['on'] == d and c.k(x['set']) - 12 <= k <= c.k(x['use']) + 10), None)
        if s and cov.get('on_ball') == 'ice':
            n = unit(B - complex(0, B.imag)) * -1                     # get on the high side, send the ball to the sideline
            T = B + unit(unit(HOOP - B) * 0.55 + n * 0.8) * 1.0
            return T, VB * 0.9, V_SLIDE, 5.5, 'ice', 0.12
        s = next((x for x in c.screens if x['kind'] == 'ball' and x['on'] == d and x.get('shoulder') is not None and c.k(x['use']) <= kd_(k, self.rk[d]) <= c.k(x['use']) + 90), None)
        if s and cov.get('on_ball', 'over') == 'over' and dot(self.pos[d] - s['spot'], unit(s['exit_dir'])) < 0.35:
            T = s['spot'] + unit(s['shoulder'] - s['spot']) * 0.74 + unit(s['exit_dir']) * 0.55     # over the top: chase his hip, behind the screener's back
            return T, VB * 0.35, V_SLIDE, 5.5, 'over', 0.05
        T = guard_spot(B, None if abs(VB) < 3.0 else 0.95, sh)
        return T, VB * 0.92, V_SLIDE if front > 0.45 else V_SPRINT, 5.5, 'on-ball', 0.20

    def help(self, d, k, own, B, VB):
        """stop the ball: straight at it, between ball and basket, chest to the ball, about 1 m away, slowing down all the way"""
        P = self.pos[d]
        aim = HOOP + 1j * 2.2 * smooth(-B.imag, -1.9, -0.9)
        u = unit(aim - B)
        vd = max(0.0, dot(VB, u))
        brk = self.cov.get('braking', {}).get('help', 3.7)
        if 'meet' in self.cov:
            return self.meet_drive(d, k, B, VB, aim, brk)
        gap = 1.08
        for _ in range(4):                                            # meet the drive where he can be set 1 m in front of it
            q = B + u * gap
            gap = 1.08 + 0.5 * vd * clamp(time_for(max(0.0, abs(q - P))) - 0.10, 0.0, 0.9)   # step UP: he expects the ball to slow down
        room = max(1.08, abs(aim - B) - 1.15)
        T = B + u * min(gap, room)
        near = abs(P - T)
        if near < 0.35 and 'help.set' not in self.marks:
            self.marks['help.set'] = self.c.t[k]
        return T, (VB * 0.35 if near > 2.2 else 0j), V_SPRINT, brk, 'help', 0.06      # the last steps are slow: he waits for the ball, he does not jump at it

    def meet_drive(self, d, k, B, VB, aim, brk):
        """run to ONE spot on the line of the drive, the nearest to the ball where he can stand on two feet before it comes, and wait there"""
        P = self.pos[d]
        v = max(2.0, abs(VB))
        dv = unit(unit(VB) + unit(aim - B) * 0.9) if abs(VB) > 1.0 else unit(aim - B)       # where the drive is going: his run, pulled to the basket
        end = abs(VB) ** 2 / (2 * 4.5)                                 # a driver who sees a wall needs this much floor to stop
        best = B + unit(aim - B) * 1.08
        for i in range(1, 80 if abs(VB) > 1.0 else 1):
            s = 0.05 * i                                               # metres the ball still runs before it meets him
            q = B + dv * s
            if abs(q - HOOP) < 2.48:                                   # never inside the no-charge semicircle (1.25 m)
                break
            best = q + unit(aim - q) * 1.08
            if s >= end and s / v >= time_for(abs(best - P), max(0.0, dot(self.vel[d], unit(best - P)))) + 0.30 + self.cov['meet']:
                break
        if self.meet is None or abs(best - self.meet) > (0.30 if abs(P - self.meet) < 0.5 else 0.12):      # set = small steps only when the ball really goes elsewhere
            self.meet = best
        T = self.meet
        if abs(B - T) < 0.95:                                          # the ball reached him: chest to chest, one metre
            T = B + unit(T - B) * 0.95
        if abs(P - T) < 0.30 and 'help.set' not in self.marks:
            self.marks['help.set'] = self.c.t[k]
        return T, 0j, V_SPRINT, brk, 'help', 0.08

    def zone(self, d, k, own, B, VB, fl):
        c = self.c
        cov = self.cov
        if self.lane_k is None and fl is None and (cov.get('stay') or cov.get('collapse') or cov.get('late')):
            o = c.owner[k]                                            # the REAL ball (not the seen one): the moment it is caught in the lane
            if o and o[0] == 'O' and c.flight[k] is None and abs(c.P[o][k].real) < 2.7 and abs(c.P[o][k] - HOOP) < 4.6:
                self.lane_k = k
        kd = max(0, k - self.rk[d])
        T = zone_spot(d, B)
        # the ball defender of the zone: the nearest one whose area holds the ball. He closes out, the others slide.
        spots = {x: zone_spot(x, B) for x in self.ids}
        lane = abs(B.real) < 2.7 and abs(B - HOOP) < 4.6
        goal = lambda x: 1.3 if dot(self.pos[x] - B, unit(HOOP - B)) < 0 else 0.0           # behind the ball = he cannot stop it
        post = abs(B - HOOP) < 5.0 and abs(B.real) < 4.9 and not lane                       # posts and gaps on both sides belong to the middle man
        G = B + unit(HOOP - B)                                        # in the lane: whoever gets first between the ball and the rim steps up
        # high-post reads (opt-in, zone23 only): from the CATCH in the lane on, `stay` men never step up and hold their spot, a `collapse` man takes his attacker
        # under the rim, a `late` man waits that many seconds more. Before the catch every read of the play is one and the same play
        caught = lane and fl is None and self.lane_k is not None and k >= self.lane_k
        stay = set(cov.get('stay', ())) if caught else set()
        ids = [x for x in self.ids if x not in stay] or self.ids
        ball_x = min(ids, key=lambda x: (0.75 * abs(self.pos[x] - G) + goal(x) if lane else 0.0) + (0.25 if lane else 1.0) * abs(spots[x] - B)
                     - (2.2 if post and x == 'X5' else 0.0))
        hp = cov.get('highpost')
        high = hp and lane and abs(B - HOOP) > 3.2                    # the ball (or the pass) at the free-throw line: one man steps up, the others keep the HIGH spots
        if high:
            ball_x = None if hp.get('step', 'X5') in stay else hp.get('step', 'X5')
        if caught and k < self.lane_k + int(round(cov.get('late', {}).get(d, 0.0) / DT)):
            return self.pos[d], 0j, V_SLIDE, 5.0, 'zone', 0.28
        if caught and d in cov.get('collapse', {}):
            Q, VQ = self.see(cov['collapse'][d], k, d)
            return Q + unit(HOOP - Q) * 0.75, VQ * 0.6, V_SPRINT, 4.6, 'help', 0.06
        if d in stay:
            return T, VB * 0.25, V_RUN, 4.8, 'zone', 0.28
        flash = None
        for o in c.P:                                                 # a man standing inside his area pulls him one step (never out of it)
            if o == own:
                continue
            Q = c.P[o][kd]
            if dot(unit(Q - self.pos[d]), unit(B - self.pos[d])) < -0.17:     # behind his eyes (he watches the ball): the blind-side cut
                continue
            if abs(Q - T) < 1.7 and min(self.ids, key=lambda x: abs(spots[x] - Q)) == d:
                flash = Q
        if d == ball_x:
            gap = 1.05 if abs(B - HOOP) < 7.1 else 1.5
            T2 = B + unit(HOOP - B) * gap
            if high:
                T2 += hp.get('shade', 0.0)                            # he comes from his side: the pass by his other hip stays open
            if fl is not None:
                return T2, 0j, V_SPRINT, 3.6, 'closeout', 0.05
            far = abs(self.pos[d] - T2) > 0.6
            return T2, VB * 0.9, V_SPRINT if far else V_SLIDE, 3.8 if far else 5.0, 'closeout' if far else 'on-ball', 0.15
        if high:
            if flash is not None:
                T += (flash + unit(HOOP - flash) * 0.8 - T) * 0.40
        elif lane:                                                    # ball in the middle: everybody shrinks to the rim, nobody runs away from it
            T = HOOP + unit(self.pos[d] - HOOP) * clamp(abs(self.pos[d] - HOOP) * 0.7, 1.5, 4.2)
        elif flash is not None:
            T += (flash + unit(HOOP - flash) * 0.8 - T) * 0.40
        return T, VB * 0.25, V_RUN + 0.6, 4.8, 'zone', 0.28

    def zone212(self, d, k, own, B, VB, fl):
        """2-1-2: every man slides a little with the ball, the top man of its side takes it. Both top men get screened, so the ball is free on the wing: `out`
        says who of the second line goes to it, on his shortest way, under control. Nobody else leaves his area before the ball does"""
        cov, P = self.cov, self.pos[d]
        T = zone_spot(d, B, KEYS_212)
        if abs(B - HOOP) < 3.7:                                       # the ball is at the rim: the inside men come from where they stand, late, and stop a metre from him
            late, gap = cov.get('rim', (0.0, 1.2))                    # (seconds until they have turned to the ball behind them, metres they stay away)
            self.rim_k = k if self.rim_k is None else self.rim_k
            if abs(P - B) < 4.6 and d not in ('X1', 'X2') and k >= self.rim_k + round(late / DT):
                return B + unit(P - B) * gap, 0j, V_SPRINT, 4.2, 'help', 0.08
            return (P if late and d not in ('X1', 'X2') else T), 0j, V_RUN, 4.2, 'zone', 0.25
        if d == cov.get('out') and self.free_k is not None and k >= self.free_k + self.rk[d]:
            gap, w = cov.get('closeout', {}).get(d, 1.25), cov.get('straight', 0.6)
            if self.from_ is None:
                self.from_ = P                                        # he runs straight at the ball from where he stood
            T = B + unit(unit(HOOP - B) * (1 - w) + unit(self.from_ - B) * w) * gap
            if abs(P - T) < 0.35 and 'out.set' not in self.marks:
                self.marks['out.set'] = self.c.t[k]
            return T, VB * 0.35, V_SPRINT, cov.get('braking', {}).get('help', 4.2), 'help' if abs(P - B) > 2.4 else 'closeout', 0.06
        if d in ('X1', 'X2') and cov.get('out') and self.free_k is not None and k >= self.free_k + self.rk[d]:     # another man has the ball: they sink behind him
            s = -1 if B.real < 0 else 1
            T = complex(s * 1.55, 5.35) if (d == 'X2') == (s < 0) else complex(-s * 0.55, 6.0)
        return T, VB * 0.12, V_RUN if d in ('X1', 'X2') else 2.6, 4.2, 'zone', 0.22

    def ball_man131(self, B, skip=(), keep=None):
        """the man of the 1-3-1 who takes the ball at B: the baseline and the corners belong to the runner (X4), the lane and the high post to the
        middle (X5), the rest to the point or a wing, whoever's settled spot is nearest (a man behind the ball cannot stop it). keep = the ball man
        of the last step: he stays it unless another is clearly better (no flicker at the border of two areas)"""
        ids = [x for x in self.ids if x not in skip]
        if not ids:
            return None
        if B.imag < 3.1 and abs(B.real) > 1.9 and 'X4' in ids:
            return 'X4'
        if abs(B.real) < 2.2 and abs(B - HOOP) < 4.6 and 'X5' in ids:
            return 'X5'
        top = [x for x in ids if x in ('X1', 'X2', 'X3')] or ids
        sc = {x: abs(zone_spot(x, B, KEYS_131) - B) + 0.25 * abs(self.pos[x] - B) + (1.2 if dot(self.pos[x] - B, unit(HOOP - B)) < -0.3 else 0.0) for x in top}
        best = min(sc, key=sc.get)
        return keep if keep in sc and sc[keep] < sc[best] + 0.35 else best

    def zone131(self, d, k, own, B, VB, fl):
        """1-3-1 (opt-in): the five slide as one unit with the ball (settled spots KEYS_131), one man takes the ball (ball_man131), a man whose
        area holds a cutter takes one step at him. On a pass the new ball man closes out during the flight, the others slide. From the moment the
        ball comes off a ball screen free (mark `free`) the coverage's `free` reactions replace these rules for their men (each after his reaction)"""
        c, cov, P = self.c, self.cov, self.pos[d]
        if 'slide131' in cov:                                         # opt-in roles of the Slide read (runner, high post, weak wing) come first
            r = self.slide131(d, k, own, B, VB, fl)
            if r:
                return r
        fr = cov.get('free', {})
        T = zone_spot(d, B, KEYS_131)
        if abs(B - HOOP) < 2.6 and fl is None:                         # ball at the rim: everybody shrinks to it, nobody runs away from it
            return HOOP + unit(P - HOOP) * clamp(abs(P - HOOP) * 0.7, 1.3, 3.6), 0j, V_RUN, 4.8, 'zone', 0.25
        act = lambda x: self.free_k is not None and k >= self.free_k + self.rk[x]
        if act(d) and d in fr.get('drop', {}):                         # the middle protects the rim: he backs up between ball and basket...
            T = HOOP + unit(B - HOOP) * clamp(abs(B - HOOP) - 1.4, 1.2, fr['drop'][d])
            if ('recover.' + d) in self.marks or (abs(VB) < 1.3 and abs(B - HOOP) < 6.5 and fl is None):
                if ('recover.' + d) not in self.marks:                 # ...and steps up, late, hand up, when the handler stops in front of him
                    self.marks['recover.' + d] = c.t[k]
                    self.log.append({'who': d, 'what': 'steps up to ' + own, 'stimulus': own + ' stops', 'stim': round(c.t[k] - self.react[d], 2), 'delay': round(self.react[d], 2)})
                return B + unit(HOOP - B) * fr.get('contest', 1.15), 0j, V_SPRINT, 4.6, 'closeout', 0.06
            return T, VB * 0.3, V_RUN, 4.8, 'drop', 0.12
        if act(d) and d in fr.get('wait', {}):                         # the wing shows one hard step at the ball, then sinks back toward his shooter
            w = fr['wait'][d]
            w = {'on': w} if isinstance(w, str) else w
            P0 = self.from131.setdefault(d, P)
            if k * DT < (self.free_k + self.rk[d]) * DT + w.get('dur', 0.3):
                return P0 + unit(B - P0) * w.get('step', 0.6), 0j, V_SLIDE, 6.0, 'stunt', 0.05
            Q, VQ = self.see(w['on'], k, d)
            T = Q + unit(B - Q) * (w['gap'] if 'gap' in w else clamp(abs(B - Q) * 0.42, 1.8, 3.0))
            return T, VQ * 0.5, V_RUN, 4.8, 'zone', 0.15
        if act(d) and d in fr.get('stay', {}):                         # the runner keeps the post: side-front on the ball side, the lob over him still his
            Q, VQ = self.see(fr['stay'][d], k, d)
            T = Q + unit(unit(B - Q) * 0.8 + unit(HOOP - Q) * 0.6) * 0.72
            return T, VQ * 0.8, V_RUN, 5.0, 'front', 0.08
        skip = tuple(x for x in self.ids if act(x) and any(x in fr.get(r, {}) for r in ('drop', 'wait', 'stay')))
        bx = self.bx131[d] = self.ball_man131(B, skip, self.bx131.get(d))
        if d == bx:
            far, near = cov.get('gap131', (1.25, 1.0))
            u = unit(HOOP - B)
            T2 = B + u * (far if abs(B - HOOP) > 7.1 else near)
            if B.imag > 6.5 and abs(B.real) > 1.0:                     # the point forces the ball to the side: he shades its middle shoulder
                T2 -= math.copysign(cov.get('shade131', {}).get(d, 0.4 if d == 'X1' else 0.0), B.real)
            brk = cov.get('braking', {}).get('closeout', 3.1)
            if fl is not None:
                return T2, 0j, V_SPRINT, brk, 'closeout', 0.05
            if dot(P - B, u) < 0.2 and abs(P - B) > 0.9 and abs(VB) > 1.2:   # beaten (screened): he turns and runs, back between ball and rim
                return B + VB * 0.22 + u * 0.95, VB * 0.9, V_SPRINT, 5.0, 'chase', 0.05
            farp = abs(P - T2) > 0.6
            return T2, VB * 0.9, V_SPRINT if farp else V_SLIDE, brk if farp else 5.0, 'closeout' if farp else 'on-ball', 0.15
        kd = max(0, k - self.rk[d])
        spots = {x: zone_spot(x, B, KEYS_131) for x in self.ids}
        for o in c.P:                                                 # a man standing inside his area pulls him one step (never out of it)
            if o == own:
                continue
            Q = c.P[o][kd]
            if dot(unit(Q - P), unit(B - P)) < -0.17:                  # behind his eyes (he watches the ball): the blind-side cut
                continue
            if abs(Q - T) < 1.7 and min(self.ids, key=lambda x: abs(spots[x] - Q)) == d:
                T += (Q + unit(HOOP - Q) * 0.8 - T) * 0.40
                break
        return T, VB * 0.25, V_RUN + 0.6, 4.8, 'zone', 0.28

    def slide131(self, d, k, own, B, VB, fl):
        """zone131 + slide131 (opt-in): the three roles of the Slide read. Returns a decision, or None = the normal 1-3-1 rules"""
        c, sl, P, st = self.c, self.cov['slide131'], self.pos[d], self.s131
        low = lambda Q: Q.imag < 3.3 and abs(Q.real) > 4.6                       # corner or deep short corner: the runner's ball
        kd = max(0, k - self.rk[d])
        if d in sl.get('runner', {}):
            r = sl['runner'][d]
            if d not in st['kc']:                                     # the REAL catch in the corner: he sees it one reaction later, then waits
                o = c.owner[k]
                if o and o[0] == 'O' and c.flight[k] is None and low(c.P[o][k]):
                    st['kc'][d], st['on'][d] = k, o
                    self.marks[d + '.go'] = c.t[k] + self.react[d] + r.get('wait', 0.0)
                    self.log.append({'who': d, 'what': 'sprints out to ' + o, 'stimulus': 'catch in the corner', 'stim': round(c.t[k], 2),
                                     'delay': round(self.react[d] + r.get('wait', 0.0), 2)})
            on = st['on'].get(d)
            if on and d not in st['kr']:                              # the ball leaves the corner: release step of that pass
                e = c.flight[k]
                if e is not None and e['from'] == on:
                    st['kr'][d] = k
                    self.marks[d + '.recover'] = c.t[k] + self.react[d] + r.get('recover', 0.25)
                    self.log.append({'who': d, 'what': 'recovers to ' + e['to'], 'stimulus': f"pass {on}->{e['to']}", 'stim': round(c.t[k], 2),
                                     'delay': round(self.react[d] + r.get('recover', 0.25), 2)})
            if d in st['kr']:
                k1 = st['kr'][d] + self.rk[d]
                if k < k1:
                    pass                                              # he has not seen the pass yet: the closeout goes on (below)
                elif k < k1 + int(round(r.get('recover', 0.25) / DT)):
                    return P, 0j, 1.0, 6.5, 'closeout', 0.05          # stop and turn (chop steps): his run carries him on
                else:
                    e = next(x for x in c.ball if x['type'] == 'pass' and x['from'] == st['on'][d] and c.k(x['t0']) == st['kr'][d])
                    R = c.P[e['to']][min(c.n - 1, k)]
                    return R + unit(P - R) * 1.3, 0j, V_SPRINT, 4.5, 'recover', 0.10
            if d in st['kc']:
                kgo = st['kc'][d] + self.rk[d] + int(round(r.get('wait', 0.0) / DT))
                if k >= kgo:                                          # sprint out at the corner man, stop short of him with two feet
                    Q = c.P[st['on'][d]][kd]
                    gap = r.get('gap', self.cov.get('gap131', (1.25, 1.0))[1])
                    T = Q + unit(HOOP - Q) * gap                      # a sprint while far, the closeout (chop steps) in the last metre
                    return T, 0j, V_SPRINT, r.get('brake', 3.6), 'closeout' if abs(T - P) < 1.0 else 'recover', 0.05
            if (fl is not None and low(c.P[fl['to']][c.k(fl['t1'])])) or d in st['kc']:
                P0 = st['from'].setdefault(d, P)                      # one adjustment step to the ball side while the ball flies / he reads
                Cn = c.P[fl['to']][c.k(fl['t1'])] if fl is not None else c.P[st['on'][d]][kd]
                return P0 + unit(Cn - P0) * r.get('shade', 0.7), 0j, V_SLIDE, 5.0, 'zone', 0.10
        if d in sl.get('high', {}):
            A = sl['high'][d]
            Q, VQ = self.see(A, k, d)
            R = None
            if fl is not None and abs(c.P[fl['to']][c.k(fl['t1'])] - HOOP) < 2.8 and fl['to'] != A:
                R, t0 = fl['to'], fl['t0']
            elif fl is None and own and own != A and abs(B - HOOP) < 2.8:
                R, t0 = own, next((e['t0'] for e in reversed(c.ball) if e['type'] == 'pass' and e['to'] == own and e['t0'] <= k * DT), k * DT)
            if R is not None:                                         # a pass to the rim behind him: he turns, then collapses late
                if k * DT < t0 + self.react[d] + 0.2:
                    return P, 0j, 1.0, 6.0, 'zone', 0.05
                X = c.P[R][min(c.n - 1, k)]                           # second line: he arrives 1.9 m off the finisher, the weak wing has the first hand
                return X + unit(P - X) * 1.9, 0j, V_SPRINT, 4.5, 'help', 0.08
            if Q.imag > 4.4 and abs(Q.real) < 3.8 and own != A:
                T = Q + unit(unit(HOOP - Q) + unit(B - Q) * 0.35) * 1.0
                return T, VQ * 0.8, V_RUN, 5.0, 'deny', 0.12
        for x, A in sl.get('high', {}).items():                       # the point (or a wing) whose spot falls on the high man keeps his top side
            if d == x or own == A:
                continue
            bx = self.bx131[d] = self.ball_man131(B, (), self.bx131.get(d))
            if d == bx:
                break
            Q, _ = self.see(A, k, d)
            T = zone_spot(d, B, KEYS_131)
            if Q.imag > 4.4 and abs(Q.real) < 3.8 and abs(T - Q) < 2.2 and abs(B - HOOP) > 2.6:
                T = Q + unit(T - Q + unit(Q - HOOP) * 1.6) * 1.2            # above him, on the ball side of the top: no walk round his body
                return T, VB * 0.2, V_RUN, 4.8, 'zone', 0.22
            if Q.imag > 4.4 and abs(Q.real) < 3.8 and abs(B - HOOP) <= 2.6 and abs(P - Q) < 2.6:
                u = unit(T - P)                                           # ball at the rim: he sinks, but round the high man, not through him
                a = dot(Q - P, u)
                C = P + u * a
                if 0 < a < abs(T - P) and abs(C - Q) < 1.15:
                    return Q + (unit(C - Q) if abs(C - Q) > 1e-3 else u * 1j) * 1.25, 0j, V_RUN, 4.8, 'zone', 0.15
        if d in sl.get('weak', {}):
            w = sl['weak'][d]
            s = 1 if zone_spot(d, complex(0, 8.9), KEYS_131).real > 0 else -1      # his side of the floor
            lk = max(0, k - self.rk[d] - int(round(w.get('late', 0.0) / DT)))
            if d not in st['help'] and k < (c.shot_k if c.shot_k is not None else 10 ** 9):
                for o in c.P:
                    if o == c.owner[lk] and c.flight[lk] is None:
                        continue
                    Q, VQ = c.P[o][lk], c.V[o][lk]
                    if abs(Q - HOOP) < 3.2 and Q.imag < 2.6 and dot(VQ, complex(-s, 0)) > 1.6 and B.real * s < -1.0:
                        st['help'][d] = (k, o)
                        self.marks[d + '.help'] = c.t[k]
                        self.log.append({'who': d, 'what': 'helps on ' + o, 'stimulus': o + ' slides under the rim', 'stim': round(c.t[lk], 2),
                                         'delay': round(c.t[k] - c.t[lk], 2)})
                        break
            if d in st['help']:
                o = st['help'][d][1]
                Q, VQ = self.see(o, k, d)
                Qa = Q + VQ * 0.3
                return Qa + unit(P - Qa) * 1.0, 0j, V_SPRINT, 4.5, 'help', 0.06
            if B.real * s < -1.0 and B.imag < 4.6:
                Wp, _ = self.see(w['watch'], k, d)
                T = zone_spot(d, B, KEYS_131)
                sp = Wp + unit(HOOP - Wp) * min(2.6, abs(HOOP - Wp) * 0.45)
                return T + (sp - T) * w.get('share', 0.45), 0j, V_RUN, 4.8, 'zone', 0.20
        return None

    def after_shot_slide131(self, d, k):
        """slide131 after the shot: the runner keeps recovering to the rim, the late helpers arrive with a hand up a metre from the shooter"""
        sl, c, P = self.cov['slide131'], self.c, self.pos[d]
        S = c.P[c.shooter][min(c.n - 1, k)]
        if d in sl.get('runner', {}) and d in self.s131['kr'] and abs(P - HOOP) > 2.0:
            return HOOP + unit(P - HOOP) * 1.8, 0j, V_SPRINT, 4.5, 'recover', 0.15
        late = [x for x in list(sl.get('weak', {})) + list(sl.get('high', {})) if x in sl.get('high', {}) or x in self.s131['help']]
        if d in late and abs(P - S) < 3.8:
            if 'cont' not in self.s131:                                # ONE late helper contests (the nearest when the ball goes up),
                self.s131['cont'] = min(late, key=lambda x: abs(self.pos[x] - S))   # the other walls up behind him: no pile-up
            if d == self.s131['cont']:
                return S + unit(P - S) * 0.95, 0j, V_RUN, 5.5, 'contest', 0.15
            return S + unit(P - S) * max(1.9, min(abs(P - S), 3.0)), 0j, V_RUN, 5.0, 'boxout', 0.2
        return None

    def trail(self, d, k, M, VM):
        """hit by a screen he did not see: he was watching the ball, so he looks for his man late and stays behind him"""
        P, far = self.pos[d], self.cov['trail'][d]
        w = P - M
        T = M + unit(w) * far if abs(w) > far else P
        return T, VM * 0.3 if abs(w) > far else 0j, V_RUN, 4.5, 'late', 0.15

    def after_shot(self, d, k):
        c = self.c
        if d in self.lost_k:
            return self.pos[d], 0j, 1.5, 4.0, 'late', 0.3
        man = self.man[d]
        M = c.P[man][min(c.n - 1, k)] if man else c.P[c.shooter][k]
        P = self.pos[d]
        if self.cov.get('scheme') == 'zone131':
            if 'slide131' in self.cov:
                r = self.after_shot_slide131(d, k)
                if r:
                    return r
            S = c.P[c.shooter][min(c.n - 1, k)]
            if d in self.cov.get('free', {}).get('drop', {}) and abs(P - S) < 4.5:
                return S + unit(P - S) * 1.0, 0j, V_RUN, 5.5, 'contest', 0.2      # the late contest goes on: hand up, he stops a metre from the shooter
            if self.bx131.get(d) == d and abs(P - S) < 4.0:
                return S + unit(P - S) * 1.5, 0j, V_RUN, 5.0, 'contest', 0.2      # the screened ball man arrives late on his side of the shooter
        if self.cov.get('scheme') == 'zone212' and abs(P - c.P[c.shooter][k]) > 2.6 and abs(P - HOOP) < 4.2:       # the three inside men make the rebound triangle
            T = HOOP + unit(P - HOOP) * 1.9 if d != 'X5' else HOOP + complex(0.1 * P.real, 2.3)
            return (T if abs(T - P) < 1.5 else P + unit(T - P) * 1.5), 0j, 2.8, 4.0, 'boxout', 0.30
        if man == c.shooter or abs(P - c.P[c.shooter][k]) < 1.6:
            return P, 0j, 1.5, 4.0, 'contest', 0.3
        T = M + unit(HOOP - M) * 0.95                                  # find a body, then the rebound
        if abs(T - P) > 2.2:
            T = P + unit(T - P) * 1.2
        return T, 0j, 3.0, 4.0, 'boxout', 0.35

    # ---- run
    def bodies(self, d, k):
        """other bodies d has to go around: attackers 0.1 s ahead, team mates where they are; screens on d use the coverage side"""
        c, out = self.c, []
        for o in c.P:
            Q = c.P[o][min(c.n - 1, k + 5)] if abs(c.V[o][k]) < 6.5 else c.P[o][k]
            sd, seen = 0, True
            for s in c.screens:
                if s['who'] == o and s['on'] == d and s['kind'] in BLIND and s['id'] not in self.contact and c.k(s['start']) <= k <= c.k(s['end']):
                    seen = False
                if s['who'] == o and s['on'] == d and c.k(s['set']) - 5 <= k <= c.k(s['end']) + 10:
                    way = self.cov.get('on_ball' if s['kind'] == 'ball' else 'off_screen', 'over')
                    if way in ('over', 'trail', 'under') and s.get('user_side'):
                        sd = s['user_side'](self.pos[d]) * (1 if way in ('over', 'trail') else -1)
            r = R_BODY + (0.08 if o == self.man[d] or o == c.owner[k] else 0.0)
            out.append((Q, r if seen else 0.60, sd, seen, c.V[o][k]))
        for x in self.ids:
            if x != d:
                out.append((self.pos[x], R_BODY, 0, True, self.vel[x]))
        return out

    def run(self):
        c = self.c
        self.spots0()
        rec = {d: [self.pos[d]] for d in self.ids}
        for d in self.ids:
            self.mode[d].append('set')
        hit = {d: 0 for d in self.ids}
        switched = set()
        for k in range(c.n - 1):
            self.events(k)
            for s in c.screens:                                       # switches happen at the use of the screen
                way = self.cov.get('ball_screen' if s['kind'] == 'ball' else 'off_screen')
                if way == 'switch' and s['id'] not in switched and k >= c.k(s['use']):
                    switched.add(s['id'])
                    b = next((d for d in self.ids if self.man[d] == s['who']), None)
                    g = next((d for d in self.ids if self.man[d] == s['for']), None)
                    if b and g:
                        self.pend[b], self.pend[g] = (k + self.rk[b], s['for']), (k + self.rk[g], s['who'])
                        for x, o in ((b, s['for']), (g, s['who'])):
                            self.log.append({'who': x, 'what': 'switches to ' + o, 'stimulus': 'screen used', 'stim': round(c.t[k], 2), 'delay': round(self.react[x], 2)})
            want = {d: self.decide(d, k) for d in self.ids}
            for d in self.ids:
                T, VT, vcap, brake, mode, dead = want[d]
                P, V = self.pos[d], self.vel[d]
                T = complex(clamp(T.real, -7.1, 7.1), clamp(T.imag, 0.45, 13.0))
                if not self.moving[d]:
                    if (abs(T - P) <= dead and abs(VT) < 0.6) or (c.n - 1 - k) * DT < 0.55:
                        rec[d].append(P)
                        self.mode[d].append(mode)
                        continue
                    self.moving[d] = True
                bs = self.bodies(d, k)
                # hit by a screen: while his chest is on the screener he can only fight through at 1.7 m/s (0.45 s at most)
                for s in c.screens:
                    if s['on'] == d and c.k(s['set']) <= k <= c.k(s['end']):
                        Cs = c.P[s['who']][k]
                        if abs(Cs - P) < CONTACT and dot(T - P, Cs - P) > 0:
                            hit[d] += 1
                            if s['id'] not in self.contact:
                                self.contact[s['id']] = c.t[k]
                                self.marks['contact.' + s['id']] = c.t[k]
                                if s['kind'] in BLIND and d in self.cov.get('trail', {}):
                                    self.lost_k[d] = k
                            if hit[d] * DT < 0.45:
                                vcap = min(vcap, 1.7)
                        if s['id'] in self.contact and c.t[k] < self.contact[s['id']] + self.cov.get('pin', {}).get(d, 0.0):
                            vcap = min(vcap, 0.45)                    # a big man has him on his chest: he pushes and gets nowhere
                left = (c.n - 1 - k) * DT
                if left < 0.55:                                       # every run is over before the clip ends
                    self.stopping[d] = True
                if self.stopping.get(d):                              # the last steps of a stop: a clean, smooth end of the run
                    dec = max(4.0, abs(V) / max(0.04, left - 0.04) if left < 0.55 else 0.0)
                    for b in bs:                                      # somebody stands in his way: brake harder
                        w = b[0] - P
                        fwd, gap = dot(w, unit(V)), abs(w) - b[1]
                        if fwd > 0 and abs(cross(w, unit(V))) < b[1] and abs(V) > 0.1:
                            dec = max(dec, min(9.0, abs(V) ** 2 / (2 * max(0.05, gap - 0.03))))
                    V2 = V - unit(V) * min(abs(V), dec * DT)
                    P2 = P + (V + V2) / 2 * DT
                    if abs(V2) < 1e-6:
                        self.moving[d] = self.stopping[d] = False
                else:
                    P2, V2 = step(P, V, T, VT, vcap, brake, bs)
                    if abs(T - P2) < 0.09 and abs(V2) < 0.45 and abs(VT) < 0.6:
                        self.stopping[d] = True
                self.pos[d], self.vel[d] = P2, V2
                rec[d].append(P2)
                self.mode[d].append(mode)
        return rec


NO_HELP_R = 1.55
SOLID, SOLID_TO = 0.50, 0.545


def solid(rec, ctx, h=0.42):
    """Bodies are solid. The attackers' paths are written by the author; if one of them runs through a defender who cannot get away in
    time, the defender is bumped off the path (never more than needed, smooth over 2 x h s). Does nothing on a play without collisions.
    Returns [(defender, other, t, metres moved)]: more than about 0.2 m means the attacker's path has to be bent, not the defender."""
    out, n = [], ctx.n
    for _ in range(6):
        worst = None
        for d in rec:
            for o, Q in [*ctx.P.items(), *((x, rec[x]) for x in rec if x > d)]:
                for k in range(n):
                    g = abs(rec[d][k] - Q[min(k, len(Q) - 1)])
                    if g < SOLID and (worst is None or g < worst[0]):
                        worst = (g, d, o, k)
        if worst is None:
            break
        g, d, o, k = worst
        Q = ctx.P[o] if o in ctx.P else rec[o]
        w = rec[d][k] - Q[k]
        nrm = unit(w) if abs(w) > 0.02 else unit(1j * (Q[min(k + 3, n - 1)] - Q[max(0, k - 3)]) or 1j)
        for j in range(n):
            u = (j - k) * DT
            f = smooth(u, -h, 0.0) if u <= 0 else 1 - smooth(u, 0.0, 2 * h)
            if (n - 1 - k) * DT < 2 * h and u > 0:                  # too close to the end of the clip to come back: he stays there
                f = 1.0
            rec[d][j] += nrm * (SOLID_TO - g) * f
        out.append((d, o, round(k * DT, 2), round(SOLID_TO - g, 2)))
    return out


def kd_(k, r):
    return max(0, k - r)


def to_track(rec, dur):
    """simulated positions -> engine track: keys every 0.04 s while he moves, two equal keys while he stands"""
    n = len(rec)
    P = [complex(round(p.real, 4), round(p.imag, 4)) for p in rec]
    still = [k == 0 or P[k] == P[k - 1] for k in range(n)]
    out = [[0.0, P[0].real, P[0].imag]]
    k = 1

    def key(k):
        t = round(k * DT, 4)
        if len(out) > 1 and t - out[-1][0] < 0.03 and (out[-1][1], out[-1][2]) != (out[-2][1], out[-2][2]):
            out.pop()                                                 # no micro interval before a stop (the engine spline would spike)
        if out[-1][0] < t - 1e-9:
            out.append([t, P[k].real, P[k].imag])
    while k < n:
        if still[k]:
            j = k
            while j + 1 < n and still[j + 1]:
                j += 1
            if (j - k) * DT >= 0.06 or j == n - 1:
                key(k - 1)
                out.append([round(j * DT, 4), P[j].real, P[j].imag])
            k = j + 1
            continue
        t = round(k * DT, 4)
        if t - out[-1][0] >= 0.0399:
            out.append([t, P[k].real, P[k].imag])
        k += 1
    if out[-1][0] < dur - 1e-6:
        if dur - out[-1][0] < 0.02:
            out[-1][0] = round(dur, 4)
        else:
            out.append([round(dur, 4), P[-1].real, P[-1].imag])
    return out
