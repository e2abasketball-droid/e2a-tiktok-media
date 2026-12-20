#!/usr/bin/env python3
"""E2A Research Lab, experiment D: rule-based OFFENSIVE decision simulator.

Given one frame of a canonical play (engine dump, scripts/dump-play-frames.mts), the ball holder's options are enumerated
(SHOOT, DRIVE, PASS to each teammate) and scored with a transparent expected-points PROXY built on the Visual Intelligence
geometry (template/src/lab/vi/analytics.ts, re-implemented here in Python with the SAME named thresholds):
  - shot window  = nearest defender distance + closing speed after TH.shotLook  -> open / tight / contested
  - passing lane = defender distance to the lane + kinematic reach before the ball passes (reachIn) -> available /
                   threatened / interceptable / closed
  - driving lane = clearance of the rim / left / right lanes (spacing().drivingLanes) and the help on the rim line
  - a PASS is valued at the receiver's best option (shot or drive) at the projected CATCH (constant-velocity projection)
The value table (VALUE / CONTEST / LANE) is a coaching HEURISTIC, not make probabilities and not live-verified stats.

  python3 tools/lab/research/decision_sim.py                     # run the built-in coached cases (exit 1 on a miss)
  python3 tools/lab/research/decision_sim.py --play horns-rp-a-help --t 7.4
"""
import argparse, json, math, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEMPLATE = os.path.join(REPO, 'template')
RIM = (0.0, 1.575)
THREE_R, CORNER_X, CORNER_Y = 6.75, 6.6, 2.99

# same names / values as template/src/lab/vi/analytics.ts TH
TH = dict(passSpeed=8.5, defReact=0.25, defAccel=6.0, defVmax=6.5, defReach=0.9, laneSkipStart=0.12, laneSkipEnd=0.9,
          laneClosed=0.7, laneThreat=1.6, denyM=0.8, shotOpen=1.8, shotOpenAfter=1.2, shotTight=1.0, shotLook=0.5,
          driveOpen=1.2, driveAngle=25)
# heuristic value table (points per attempt proxy) - REVIEW_REQUIRED by a coach
VALUE = {'rim': 0.62, 'short': 0.45, 'mid': 0.40, 'three': 0.36}
CONTEST = {'open': 1.0, 'tight': 0.72, 'contested': 0.42}
LANE = {'available': 1.0, 'threatened': 0.75, 'interceptable': 0.25, 'closed': 0.05}
MODEL = 5                 # 0 = first version (literal VI port), 1 = "v1": three documented fixes (default until Wave F),
                          # 2 = v1 + on-ball CONTAIN rule ("v1c": tested 6/10, rejected; kept for the record)
                          # 3 = "v2": v1 + pass types + help-recovery model + inbounder rule (see v2 block below)
                          # 5 = "v3" (DEFAULT since Wave F): v2 + drive-and-kick + behind-the-shooter. It became the
                          #     default because it is >= v1 on EVERY set: original 7 vs 7/10, held-out 6 vs 4/12,
                          #     held-out set 2 7 vs 6/16 (see compare(); rule fixed before v3 was scored)
MODEL_NAMES = {'v0': 0, 'v1': 1, 'v1c': 2, 'v2': 3, 'v2a': 4,   # v2a = v2 without the lead pass (4)
               'v3': 5, 'v3dk': 6, 'v3bh': 7}   # v3 = v2 + drive-and-kick + behind-the-shooter; ablations 6 / 7
ONBALL_SKIP_M = 1.5       # v1: a defender within 1.5 m of the passer is on-ball pressure, not a lane blocker
                          #     (passes go by him with a pivot / fake; VI only skips the first 12 % of the lane)
READ_DELAY = 0.15         # v1: extra time a defender needs to read the pass before he starts the closeout
RIM_PROTECT_M = 2.0       # v1: defenders this close to the rim (other than the lane blocker) count as help on a drive
CONTAIN_M = 1.5           # v1: on-ball defender in front of the holder within this distance contains the drive
PASS_COST = 0.96          # a pass costs a little time / risk even when the lane is free
DRIVE_HELP = 0.8          # value multiplier per extra defender sitting on the drive line (help at the rim)

# coached cases: (play, t, expected option id, why). 'not:shoot' = anything but a shot.
CASES = [
    ('horns-rp-a-help', 7.40, 'pass:O4', 'X4 tags the roller: kick out to the pop (RTD-001)'),
    ('horns-rp-b-stay', 7.40, 'pass:O5', 'X4 stays home: hit the roller (RTD-002)'),
    ('spain-d-drop', 2.30, 'shoot', 'drop coverage concedes the pull-up (RTD-003)'),
    ('chicago-v3-under-three', 2.88, 'shoot', 'defender goes under: catch and shoot the three'),
    ('chicago-v3-trail-drive', 3.00, 'drive', 'defender trails: attack the rim'),
    ('obs-b-noswitch', 8.54, 'pass:O3', 'no switch: the cutter O3 is open'),
    ('obs-a-switch', 11.31, 'pass:O4', 'switch: feed the mismatch O4'),
    ('lab-lm-wrong', 2.85, 'pass:O3', 'split defender guessed the corner: the wing is open'),
    ('lab-lm-wrong', 4.30, 'shoot', 'O3 caught it open: shoot the three'),
    ('lab-lm-right', 4.10, 'not:shoot', 'split defender closed out on the catch: covered, no shot'),
]

# HELD-OUT cases (Wave C, 2026-12-20): other plays, fixed BEFORE v2 was scored. Same protocol as CASES: decision time =
# the play's own mark of the deciding pass/shot minus 0.1 s. (play, mark, expected, source of the coached answer).
# The answer is quoted from the play file itself (template/tactical/plays/<id>.json: title / notes / claims).
HELDOUT = [
    ('blindpig-b-kick', 'kick', 'pass:O3', 'notes: "O4 does not force the bounce pass: overhead kick-out to O3 in the right corner"'),
    ('blindpig-a-layup', 'pass', 'pass:O2', 'notes: "O4 chins it, head first, bounce pass into space; O2 finishes in stride"'),
    ('ddrag-a-pop', 'pass', 'pass:O4', 'title: "help takes the roll, the pop is open"; notes: "O1 hits O4 for three"'),
    ('ddrag-b-roll', 'pass', 'pass:O5', 'title: "X4 stays with the pop, hit the roll"; notes: "O1 bounces it to O5 rolling"'),
    ('ddtr-a-roll', 'pass', 'pass:O5', 'title: "X3 stays home, roll pass in stride, left-hand layup"'),
    ('ddtr-b-skip', 'pass', 'pass:O3', 'title: "X3 tags the roll, skip to the corner, three"'),
    ('chicago-b-backdoor', 'pass', 'pass:O2', 'title: "he jumps the hand-off, backdoor"; notes: "the bounce pass beats the help"'),
    ('blob-a-rim', 'pass', 'pass:O5', 'title: "X4 stays home, O2 screens for O5, O3 -> O5, layup"'),
    ('blob-b-three', 'pass', 'pass:O2', 'title: "X4 protects the rim ... O3 -> O2, three"'),
    ('chicago-a-take', 'pullup', 'shoot', 'title: "he trails, take it tight"; notes: "the pull-up in the paint is open"'),
    ('chicago-v2-b-under', 'release', 'shoot', 'title: "X2 goes under - catch off the hand-off, three"'),
    ('chicago-v2-a-trail', 'pullup', 'shoot', 'title: "X2 trails - turn the corner, one dribble, pull-up"'),
]

# HELD-OUT SET 2 (Wave F, 2026-12-20): FROZEN and committed BEFORE v3 was written or scored. Selection rule, fixed first:
# every half-court E2A Learn "read N" family in template/tactical/plays/e2al*.json whose reads end in a ball-holder
# decision (shot / drive / pass to a named team-mate): E2AL-001 ch4, E2AL-003, E2AL-008 ch4 + ch7, E2AL-034 r1-r3.
# Excluded by the rule: e2al34-r4 ("pivot and move it on" = a reset, not a scoring read) and the full-court press
# families (e2al6 / e2al11: no half-court shot value). One case per decision named in the title (e2al8-c4-r1 names two).
# Protocol as HELDOUT: t = the play's own mark of the deciding pass / shot / drive minus 0.1 s. 'keep' = the holder keeps
# it (shoot or drive), used where the title says "attack the space" (dribble attack / pull-up, no rim drive implied).
HELDOUT2 = [
    ('e2al-c4-r1', 'shot', 'shoot', 'title: "high post catch, nobody steps up, shot"'),
    ('e2al-c4-r2', 'p_sc', 'pass:O5', 'title: "middle defender steps up, five cuts behind him"'),
    ('e2al-c4-r3', 'p_out', 'pass:O2', 'title: "top defenders collapse, kick out for the open three"'),
    ('e2al3-r1', 'p_roll', 'pass:O5', 'title: "X2 stays home, nobody takes the roll -> pass to the roller"'),
    ('e2al3-r2', 'p_pop', 'pass:O2', 'title: "X2 leaves to stop the roll -> O2 pops for the three"'),
    ('e2al3-r3', 'read', 'keep', 'title: "X5 escapes to the roll, X2 home -> O1 attacks the space, pull-up"'),
    ('e2al34-r1', 'shot', 'shoot', 'title: "the defense stays deep, short jumper"'),
    ('e2al34-r2', 'p_dump', 'pass:O4', 'title: "the low man steps up, dump-off"'),
    ('e2al34-r3', 'p_kick', 'pass:O3', 'title: "the weak side collapses, kick-out"'),
    ('e2al8-c4-r1', 'drive', 'drive', 'title: "low defender closes out, baseline drive, inside pass" (the drive)'),
    ('e2al8-c4-r1', 'p_in', 'pass:O5', 'title: "low defender closes out, baseline drive, inside pass" (the pass)'),
    ('e2al8-c4-r2', 'p_extra', 'pass:O2', 'title: "wing defender rotates down, extra pass, reversal"'),
    ('e2al8-c4-r3', 'shot', 'shoot', 'title: "nobody arrives in time, corner three"'),
    ('e2al8-c7-r1', 'p_base', 'pass:O3', 'title: "low defender steps up, baseline behind him"'),
    ('e2al8-c7-r2', 'p_kick', 'pass:O2', 'title: "wing sinks to dig, find the shooter"'),
    ('e2al8-c7-r3', 'attack', 'keep', 'title: "nobody comes, attack the space"'),
]


def dump(pid, hz=30):
    path = os.path.join(TEMPLATE, 'tactical', 'plays', f'{pid}.json')
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, 'd.json')
        subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', path, out, str(hz)],
                       cwd=TEMPLATE, check=True, capture_output=True)
        d = json.load(open(out))
    return json.load(open(path)), d['frames']


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def seg(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]; L2 = vx * vx + vy * vy
    u = 0 if L2 < 1e-12 else max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2))
    c = (a[0] + u * vx, a[1] + u * vy)
    return dist(p, c), u, c


def reach_in(t, v0):
    if t <= 0:
        return 0.0
    v = min(TH['defVmax'], max(0.0, v0)); tA = (TH['defVmax'] - v) / TH['defAccel']
    if t <= tA:
        return v * t + 0.5 * TH['defAccel'] * t * t
    return v * tA + 0.5 * TH['defAccel'] * tA * tA + TH['defVmax'] * (t - tA)


def closing(pos, vel, p):
    dx, dy = p[0] - pos[0], p[1] - pos[1]; L = math.hypot(dx, dy)
    return 0.0 if L < 1e-6 else (vel[0] * dx + vel[1] * dy) / L


def matchups(play, f0):
    out = {p['id']: p['guards'] for p in play['players'] if p['team'] == 'X' and p.get('guards')}
    D = [p['id'] for p in play['players'] if p['team'] == 'X' and p['id'] not in out]
    O = [p['id'] for p in play['players'] if p['team'] == 'O' and p['id'] not in out.values()]
    pairs = sorted((dist(f0['P'][d], f0['P'][o]), d, o) for d in D for o in O); ud, uo = set(), set()
    for _, d, o in pairs:
        if d not in ud and o not in uo:
            out[d] = o; ud.add(d); uo.add(o)
    return out


class State:
    def __init__(self, play, frame):
        self.pos = {k: (v[0], v[1]) for k, v in frame['P'].items()}
        self.vel = {k: (v[2], v[3]) for k, v in frame['P'].items()}
        team = {p['id']: p['team'] for p in play['players']}
        self.off = [k for k in self.pos if team[k] == 'O']; self.deff = [k for k in self.pos if team[k] == 'X']
        self.holder = frame.get('h'); self.t = frame['t']

    def project(self, dt, def_momentum=0.4):
        """constant-velocity offence; defenders keep their momentum for at most def_momentum s."""
        s = State.__new__(State); s.__dict__.update(self.__dict__)
        s.pos = {k: (p[0] + self.vel[k][0] * dt, p[1] + self.vel[k][1] * dt) if k in self.off else
                 (p[0] + self.vel[k][0] * min(dt, def_momentum), p[1] + self.vel[k][1] * min(dt, def_momentum))
                 for k, p in self.pos.items()}
        return s


def shot_zone(p):
    d = dist(p, RIM)
    if d >= THREE_R or (abs(p[0]) >= CORNER_X and p[1] <= CORNER_Y):
        return 'three', 3
    if d < 2.0:
        return 'rim', 2
    return ('short', 2) if d < 4.0 else ('mid', 2)


BEHIND = False            # v3 (b): set by options() for MODEL 5 / 7


def behind_weight(q, dpos):
    """0 when the defender is level with or in front of the shooter (towards the rim), up to 1 when he is directly
    BEHIND him: w = max(0, -cos(theta)), theta = angle between shooter->rim and shooter->defender."""
    rx, ry = RIM[0] - q[0], RIM[1] - q[1]; dx, dy = dpos[0] - q[0], dpos[1] - q[1]
    L = math.hypot(rx, ry) * math.hypot(dx, dy)
    return 0.0 if L < 1e-9 else max(0.0, -(rx * dx + ry * dy) / L)


def shot_window(s, who):
    q = s.pos[who]
    if BEHIND:
        return shot_window_v3(s, who)
    n = min(s.deff, key=lambda d: dist(s.pos[d], q)); dn = dist(s.pos[n], q)
    vc = closing(s.pos[n], s.vel[n], q)
    dAfter = max(0.0, dn - reach_in(TH['shotLook'] - (0 if vc > 1 else TH['defReact']), max(0.0, vc)) * (1 if vc > 0.3 else 0))
    st = 'open' if dn >= TH['shotOpen'] and dAfter >= TH['shotOpenAfter'] else \
        'contested' if dn < TH['shotTight'] or dAfter < TH['shotTight'] * 0.7 else 'tight'
    return {'nearest': n, 'd': round(dn, 2), 'closing': round(vc, 2), 'dAfter': round(dAfter, 2), 'status': st}


def shoot_value(s, who):
    zone, pts = shot_zone(s.pos[who]); w = shot_window(s, who)
    return pts * VALUE[zone] * CONTEST[w['status']], {'zone': zone, **w}


def drive_value(s, who):
    if MODEL == 0:
        return drive_value_v0(s, who)
    hp = s.pos[who]
    if dist(hp, RIM) < 2.0:
        return 0.0, {'note': 'already at the rim (shoot)'}
    # v1: a drive ENDS at the rim: three finishing targets around the rim (middle, and 1.4 m either side), the lane is the
    # straight path to the target; every other defender within RIM_PROTECT_M of the rim or of the path is help
    best = None
    for name, off in (('rim', 0.0), ('left', -1.4), ('right', 1.4)):
        to = (RIM[0] + off, RIM[1] + 0.6)
        cl, by = 99.0, None
        for d in s.deff:
            dd, u, _ = seg(s.pos[d], hp, to)
            if u > 0.05 and dd < cl:
                cl, by = dd, d
        if best is None or cl > best[1]:
            best = (name, cl, by, to)
    name, cl, by, to = best
    helpers = [d for d in s.deff if d != by and (dist(s.pos[d], RIM) < RIM_PROTECT_M or
                                               (seg(s.pos[d], hp, to)[0] < 1.6 and seg(s.pos[d], hp, to)[1] > 0.3))]
    q = 'open' if cl >= TH['driveOpen'] else 'tight' if cl >= 0.7 else 'contested'
    # v1: CONTAIN. The nearest defender within CONTAIN_M of the holder and on the rim side of him (in front) costs one
    # level: open -> tight -> contested (the lane clearance above ignores the first 5 % of the path, i.e. him)
    n = min(s.deff, key=lambda d: dist(s.pos[d], hp)); rx, ry = RIM[0] - hp[0], RIM[1] - hp[1]
    contain = dist(s.pos[n], hp) < CONTAIN_M and ((s.pos[n][0] - hp[0]) * rx + (s.pos[n][1] - hp[1]) * ry) > 0
    if contain and MODEL >= 2:
        q = {'open': 'tight', 'tight': 'contested', 'contested': 'contested'}[q]
    v = 2 * VALUE['rim'] * 0.9 * CONTEST[q] * (DRIVE_HELP ** len(helpers))
    return v, {'lane': name, 'clearance': round(cl, 2), 'by': by, 'helpers': helpers, 'status': q,
               'contain': n if contain else None}


def drive_value_v0(s, who):
    hp = s.pos[who]; L = min(dist(hp, RIM), 6.0); base = math.atan2(RIM[1] - hp[1], RIM[0] - hp[0]); best = None
    for name, da in (('rim', 0), ('left', TH['driveAngle']), ('right', -TH['driveAngle'])):
        a = base + math.radians(da)
        to = RIM if name == 'rim' else (hp[0] + math.cos(a) * L, hp[1] + math.sin(a) * L)
        cl, by = 99.0, None
        for d in s.deff:
            dd, u, _ = seg(s.pos[d], hp, to)
            if u > 0.08 and dd < cl:
                cl, by = dd, d
        if best is None or cl > best[1]:
            best = (name, cl, by)
    name, cl, by = best
    # help on the rim line: defenders (not the lane blocker) within 1.6 m of the holder->rim segment, past 30 %
    helpers = [d for d in s.deff if d != by and seg(s.pos[d], hp, RIM)[0] < 1.6 and seg(s.pos[d], hp, RIM)[1] > 0.3]
    if dist(hp, RIM) < 2.0:
        return 0.0, {'note': 'already at the rim (shoot)'}
    q = 'open' if cl >= TH['driveOpen'] else 'tight' if cl >= 0.7 else 'contested'
    v = 2 * VALUE['rim'] * 0.9 * CONTEST[q] * (DRIVE_HELP ** len(helpers))
    return v, {'lane': name, 'clearance': round(cl, 2), 'by': by, 'helpers': helpers, 'status': q}


def lane_status(s, passer, recv):
    a, b = s.pos[passer], s.pos[recv]; L = dist(a, b); rank = list(LANE); status, by = 'available', None
    for d in s.deff:
        dd, u, c = seg(s.pos[d], a, b)
        skip = max(TH['laneSkipStart'], ONBALL_SKIP_M / max(L, 1e-6)) if MODEL >= 1 else TH['laneSkipStart']
        if skip < u < TH['laneSkipEnd']:
            if dd < TH['laneClosed']:
                st = 'closed'
            else:
                vc = closing(s.pos[d], s.vel[d], c); tb = u * L / TH['passSpeed']
                tau = tb - (0 if vc > 1 else TH['defReact'])
                st = 'interceptable' if reach_in(tau, vc) >= dd - TH['defReach'] else \
                    'threatened' if dd < TH['laneThreat'] else 'available'
        elif u >= TH['laneSkipEnd'] and dd < TH['denyM'] and dist(s.pos[d], b) < 1.2:
            st = 'threatened'
        else:
            continue
        if rank.index(st) > rank.index(status):
            status, by = st, d
    return status, by, L


def closeout_during_flight(sc, r, tc):
    """v1: the ball in the air is defence time. The defender nearest to the catch point runs at the receiver for
    (tc - defReact - READ_DELAY) s (kinematic reachIn from standstill), stopping at TH.shotTight*0.8 m; his closing speed
    at the catch is then his run speed, so the shot window at the catch sees a closeout in progress."""
    q = sc.pos[r]; n = min(sc.deff, key=lambda d: dist(sc.pos[d], q)); d0 = dist(sc.pos[n], q)
    run = min(reach_in(tc - TH['defReact'] - READ_DELAY, 0.0), max(0.0, d0 - TH['shotTight'] * 0.8))
    if run <= 0:
        return sc
    ux, uy = (q[0] - sc.pos[n][0]) / d0, (q[1] - sc.pos[n][1]) / d0
    t_run = max(1e-3, tc - TH['defReact'] - READ_DELAY); v = min(TH['defVmax'], TH['defAccel'] * t_run)
    sc.pos = dict(sc.pos); sc.vel = dict(sc.vel)
    sc.pos[n] = (sc.pos[n][0] + ux * run, sc.pos[n][1] + uy * run); sc.vel[n] = (ux * v, uy * v)
    return sc


# ------------------------------------------------------------------------------------------------------------------
# v2 (MODEL 3, 2026-12-20, Wave C). Three additions, each written down BEFORE scoring the held-out set:
#  (1) PASS TYPES. chest (TH.passSpeed), bounce and overhead. Bounce / overhead are only considered when a defender sits
#      within NEAR_PASSER_M of the passer AND within NEAR_PASSER_M of the passing line (the v1 failure: kick-outs
#      "closed" by a helper standing in front of the driver). A bounce goes under the hands of a defender up to
#      BOUNCE_CLEAR_M along the line; an overhead goes over a defender between OVERHEAD_CLEAR_MIN and OVERHEAD_CLEAR_M
#      along the line. Both are slower than a chest pass, so the ball spends longer in the air = more recovery time.
#      A pass longer than SKIP_PASS_M is a SKIP: no flat chest pass, thrown overhead at SKIP speed (longest flight).
#  (2) HELP RECOVERY. During the flight every defender may run at the catch point (reaction TH.defReact + READ_DELAY,
#      accel / top speed capped at the QC physical limits, tools/lab/qc/limits.py); the defender who gets CLOSEST
#      contests (not merely the nearest one at the release). For a drive, any defender who can reach the finishing spot
#      (minus his reach) before the driver gets there counts as help (replaces the static "within 2 m of the rim").
#  (3) INBOUNDER. A holder out of bounds can only pass (no shot, no drive).
#  (4) LEAD PASS (found while reading the first v2 misses, a structural bug shared with v1, not a tuned constant): the
#      lane and the flight time go to the CATCH POINT (receiver position + velocity x flight time, solved iteratively),
#      not to where a cutter / roller stands at the release. v1 judged roll passes against the roller's own trailing
#      defender. Reported as a separate step (v2a = 1-3 only, v2 = 1-4) so the effect of each step is visible.
# Values remain heuristic expected-points PROXIES, not probabilities. REVIEW_REQUIRED by a coach.
# ------------------------------------------------------------------------------------------------------------------
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'qc'))
try:
    from limits import LIMITS as _QC_LIMITS  # tools/lab/qc/limits.py
except Exception:  # pragma: no cover - the QC package is part of the repo; fallback keeps the module importable
    _QC_LIMITS = {'acc_warn': 8.0, 'speed_warn': 8.0}
# a recovering defender never exceeds the QC "realistic" bounds (acc_warn / speed_warn) nor the VI defender model
REC_ACCEL = min(TH['defAccel'], _QC_LIMITS['acc_warn'])
REC_VMAX = min(TH['defVmax'], _QC_LIMITS['speed_warn'])
NEAR_PASSER_M = 2.0       # a defender this close to the passer and to the line forces a bounce / overhead pass
BOUNCE_CLEAR_M = 1.5      # bounce: defenders up to 1.5 m along the line are beaten under the hands ...
OVERHEAD_CLEAR_MIN, OVERHEAD_CLEAR_M = 0.8, 2.2   # overhead: over a defender a step away (not one in your face)
ON_LINE_M = 0.3           # ... unless he stands right ON the line (< 0.3 m): he deflects any pass type
SKIP_PASS_M = 9.0         # longer passes are skip passes (cross-court, overhead arc)
PASS_TYPES = {            # speed = average ball speed m/s (heuristic); cost = small execution risk multiplier
    'chest': {'speed': TH['passSpeed'], 'cost': 1.00},
    'bounce': {'speed': 6.5, 'cost': 0.97},
    'overhead': {'speed': 7.5, 'cost': 0.98},
    'skip': {'speed': 7.0, 'cost': 0.97},
}
DRIVE_SPEED = 5.0         # m/s average driver speed to the finishing spot (dribble drive), + DRIVE_GATHER s
DRIVE_GATHER = 0.25
CONTEST_STOP = TH['shotTight'] * 0.8   # a closeout stops at 0.8 m (no foul)


def reach_rec(t, v0):
    """reach_in with the capped recovery limits (REC_ACCEL / REC_VMAX)."""
    if t <= 0:
        return 0.0
    v = min(REC_VMAX, max(0.0, v0)); tA = (REC_VMAX - v) / REC_ACCEL
    if t <= tA:
        return v * t + 0.5 * REC_ACCEL * t * t
    return v * tA + 0.5 * REC_ACCEL * tA * tA + REC_VMAX * (t - tA)


def time_to_cover(dist_m, v0):
    """smallest t with reach_rec(t, v0) >= dist_m (closed form of the piecewise kinematics)."""
    if dist_m <= 0:
        return 0.0
    v = min(REC_VMAX, max(0.0, v0)); tA = (REC_VMAX - v) / REC_ACCEL; dA = v * tA + 0.5 * REC_ACCEL * tA * tA
    if dist_m <= dA:
        return (-v + math.sqrt(v * v + 2 * REC_ACCEL * dist_m)) / REC_ACCEL
    return tA + (dist_m - dA) / REC_VMAX


def inbounds(p):
    return -7.5 <= p[0] <= 7.5 and p[1] >= 0.0


LEAD_PASS = True          # (4) on in v2; False reproduces "v2a"
CHEST_ONBALL_SKIP = True  # keep v1's on-ball skip for the chest pass (see lane_status_typed)


def catch_point(s, passer, recv, speed):
    """where the ball meets a receiver moving at constant velocity (lead pass); 6 fixed-point iterations."""
    a, b, v = s.pos[passer], s.pos[recv], s.vel[recv]
    if not LEAD_PASS:
        return b, dist(a, b) / speed
    tc = dist(a, b) / speed
    for _ in range(6):
        c = clamp_court((b[0] + v[0] * tc, b[1] + v[1] * tc)); tc = dist(a, c) / speed
    return clamp_court((b[0] + v[0] * tc, b[1] + v[1] * tc)), tc


def clamp_court(p, m=0.3):
    """a receiver does not run through the endline / sideline: keep a projected point 0.3 m inside the court."""
    return (max(-7.5 + m, min(7.5 - m, p[0])), max(m, min(14.0 - m, p[1])))


def near_passer_defenders(s, passer, recv, b=None):
    a = s.pos[passer]; b = s.pos[recv] if b is None else b; out = []
    for d in s.deff:
        dd, u, _ = seg(s.pos[d], a, b)
        if dist(s.pos[d], a) <= NEAR_PASSER_M and dd <= NEAR_PASSER_M and u > 0:
            out.append(d)
    return out


def lane_status_typed(s, passer, recv, ptype, b=None):
    """v1 lane status with a pass type: the type's speed sets the ball time along the lane; bounce / overhead skip the
    near-passer defenders they beat (unless one is ON the line). b = catch point (default: receiver position)."""
    a = s.pos[passer]; b = s.pos[recv] if b is None else b; L = dist(a, b); rank = list(LANE); status, by = 'available', None
    speed = PASS_TYPES[ptype]['speed']; cleared = []
    for d in s.deff:
        dd, u, c = seg(s.pos[d], a, b); along = u * L
        near = u > 0 and dist(s.pos[d], a) <= NEAR_PASSER_M     # only a defender in front of the passer is beaten
        if near and ptype == 'bounce' and along <= BOUNCE_CLEAR_M and dd >= ON_LINE_M:
            cleared.append(d); continue
        if near and ptype in ('overhead', 'skip') and OVERHEAD_CLEAR_MIN <= along <= OVERHEAD_CLEAR_M and dd >= ON_LINE_M:
            cleared.append(d); continue
        # v1's 1.5 m on-ball skip was a stand-in for bounce / overhead passes; with explicit types (CHEST_ONBALL_SKIP
        # False) a chest pass only skips the VI start of the lane and the typed passes deal with the near defender
        skip = max(TH['laneSkipStart'], (ONBALL_SKIP_M if CHEST_ONBALL_SKIP else 0.0) / max(L, 1e-6))
        if skip < u < TH['laneSkipEnd']:
            if dd < TH['laneClosed']:
                st = 'closed'
            else:
                vc = closing(s.pos[d], s.vel[d], c); tb = along / speed
                tau = tb - (0 if vc > 1 else TH['defReact'])
                st = 'interceptable' if reach_in(tau, vc) >= dd - TH['defReach'] else \
                    'threatened' if dd < TH['laneThreat'] else 'available'
        elif u >= TH['laneSkipEnd'] and dd < TH['denyM'] and dist(s.pos[d], b) < 1.2:
            st = 'threatened'
        else:
            continue
        if rank.index(st) > rank.index(status):
            status, by = st, d
    return status, by, L, cleared


def recover_during_flight(sc, r, tc):
    """v2 help recovery: every defender runs at the catch point for (tc - defReact - READ_DELAY) s from his current
    closing speed (capped accel / speed); the one who ends CLOSEST is the contesting defender (moved, with his run
    speed as velocity so the shot window sees the closeout in progress). Returns (state, info)."""
    q = sc.pos[r]; t_run = tc - TH['defReact'] - READ_DELAY; best = None
    for d in sorted(sc.deff):
        d0 = dist(sc.pos[d], q); v0 = max(0.0, closing(sc.pos[d], sc.vel[d], q))
        run = min(reach_rec(t_run, v0), max(0.0, d0 - CONTEST_STOP)) if t_run > 0 else 0.0
        left = d0 - run
        if best is None or left < best[1] - 1e-9:
            best = (d, left, d0, run, v0)
    d, left, d0, run, v0 = best
    info = {'recovering': d, 'from_m': round(d0, 2), 'to_m': round(left, 2), 'run_m': round(run, 2)}
    if run <= 0:
        return sc, info
    ux, uy = (q[0] - sc.pos[d][0]) / d0, (q[1] - sc.pos[d][1]) / d0
    v = min(REC_VMAX, v0 + REC_ACCEL * max(t_run, 1e-3))
    sc.pos = dict(sc.pos); sc.vel = dict(sc.vel)
    sc.pos[d] = (sc.pos[d][0] + ux * run, sc.pos[d][1] + uy * run); sc.vel[d] = (ux * v, uy * v)
    return sc, info


def drive_value_v2(s, who):
    hp = s.pos[who]
    if not inbounds(hp):
        return 0.0, {'note': 'out of bounds (inbounder): no drive'}
    if dist(hp, RIM) < 2.0:
        return 0.0, {'note': 'already at the rim (shoot)'}
    best = None
    for name, off in (('rim', 0.0), ('left', -1.4), ('right', 1.4)):
        to = (RIM[0] + off, RIM[1] + 0.6)
        cl, by = 99.0, None
        for d in s.deff:
            dd, u, _ = seg(s.pos[d], hp, to)
            if u > 0.05 and dd < cl:
                cl, by = dd, d
        if best is None or cl > best[1]:
            best = (name, cl, by, to)
    name, cl, by, to = best
    t_drive = dist(hp, to) / DRIVE_SPEED + DRIVE_GATHER
    helpers = []
    for d in sorted(s.deff):
        if d == by and cl < TH['driveOpen']:    # a lane blocker is already priced in the lane status
            continue
        need = max(0.0, dist(s.pos[d], to) - TH['defReach'])
        t_h = TH['defReact'] + time_to_cover(need, max(0.0, closing(s.pos[d], s.vel[d], to)))
        # the holder's own trailing defender (behind him, farther from the spot) is chasing, not helping
        if t_h <= t_drive and dist(s.pos[d], to) < dist(hp, to) + 0.5:
            helpers.append((d, round(t_h, 2)))
    q = 'open' if cl >= TH['driveOpen'] else 'tight' if cl >= 0.7 else 'contested'
    v = 2 * VALUE['rim'] * 0.9 * CONTEST[q] * (DRIVE_HELP ** len(helpers))
    return v, {'lane': name, 'clearance': round(cl, 2), 'by': by, 'status': q, 'drive_s': round(t_drive, 2),
               'helpers': [h[0] for h in helpers], 'help_arrival_s': dict(helpers)}


def shoot_value_v2(s, who):
    if not inbounds(s.pos[who]):
        return 0.0, {'note': 'out of bounds (inbounder): no shot'}
    return shoot_value(s, who)


def pass_types_for(s, passer, recv):
    c, _ = catch_point(s, passer, recv, TH['passSpeed']); L = dist(s.pos[passer], c)
    if L >= SKIP_PASS_M:
        return ['skip'], []
    near = near_passer_defenders(s, passer, recv, c)
    return (['chest', 'bounce', 'overhead'] if near else ['chest']), near


# ------------------------------------------------------------------------------------------------------------------
# v3 (MODEL 5, Wave F, 2026-12-20) = v2 + two terms. Constants were written down BEFORE v3 was scored on any set, and the
# held-out set 2 (HELDOUT2) was frozen and committed before this block existed. Nothing below was tuned afterwards.
#  (a) DRIVE-AND-KICK. A drive that pulls help is not only a finish: the FIRST helper to arrive (v2 help model) leaves a
#      man. The drive is worth max(finish, kick), kick = the v2 pass value from the kick point to the helper's man x
#      DK_COST. Kick point = where the driver is when the helper arrives (DRIVE_SPEED x arrival, never closer than
#      DK_STOP_M to the finishing spot); the helper is placed between the driver and the spot at defReach (he committed);
#      everybody else is projected to that moment (v2 projection). Helper's man = his 'guards' in the play file, else the
#      team-mate he is the nearest defender to (else the team-mate nearest to him). One level only: a receiver's own drive
#      is valued with v2 (no recursive kick).
#  (b) BEHIND THE SHOOTER. A defender behind the shooter relative to the basket must run around him to contest: his
#      distance counts as d x (1 + BEHIND_GAIN x w), w = behind_weight (0 level/in front, 1 directly behind). The
#      contesting defender is the one with the smallest effective distance; the closing-speed rule is unchanged.
# ------------------------------------------------------------------------------------------------------------------
DK_COST = 0.92            # two actions (drive + pass on the move): about one extra PASS_COST step plus charge risk
DK_STOP_M = 1.5           # the kick happens at least 1.5 m before the finishing spot
BEHIND_GAIN = 1.0         # directly behind = counts as twice as far away


def shot_window_v3(s, who):
    q = s.pos[who]

    def eff(d):
        return dist(s.pos[d], q) * (1.0 + BEHIND_GAIN * behind_weight(q, s.pos[d]))
    n = min(s.deff, key=eff); dn = eff(n); w = behind_weight(q, s.pos[n])
    vc = closing(s.pos[n], s.vel[n], q)
    dAfter = max(0.0, dn - reach_in(TH['shotLook'] - (0 if vc > 1 else TH['defReact']), max(0.0, vc)) * (1 if vc > 0.3 else 0))
    st = 'open' if dn >= TH['shotOpen'] and dAfter >= TH['shotOpenAfter'] else \
        'contested' if dn < TH['shotTight'] or dAfter < TH['shotTight'] * 0.7 else 'tight'
    return {'nearest': n, 'd': round(dist(s.pos[n], q), 2), 'd_eff': round(dn, 2), 'behind': round(w, 2),
            'closing': round(vc, 2), 'dAfter': round(dAfter, 2), 'status': st}


def helper_man(play, s, helper, holder):
    g = {p['id']: p.get('guards') for p in play['players']}.get(helper)
    if g and g in s.off and g != holder:
        return g
    mates = [o for o in s.off if o != holder]
    mine = [o for o in mates if min(s.deff, key=lambda d: dist(s.pos[d], s.pos[o])) == helper]
    return min(mine or mates, key=lambda o: dist(s.pos[o], s.pos[helper]))


def pass_option_v2(s, h, r):
    """the v2 value of a pass h -> r (best pass type): (value, why)."""
    types, near = pass_types_for(s, h, r); cand = []
    for pt in types:
        c, tc = catch_point(s, h, r, PASS_TYPES[pt]['speed'])
        st, by, L, cleared = lane_status_typed(s, h, r, pt, c)
        sc = s.project(tc)
        if LEAD_PASS:
            sc.pos = dict(sc.pos); sc.pos[r] = c
        sc, rec = recover_during_flight(sc, r, tc)
        sv, sw = shoot_value_v2(sc, r); dv, dw = drive_value_v2(sc, r)
        val = max(sv, dv) * LANE[st] * PASS_COST * PASS_TYPES[pt]['cost']
        cand.append((val, pt, {'type': pt, 'lane': st, 'by': by, 'cleared': cleared, 'near_passer': near,
                               'catch_in_s': round(tc, 2), 'recovery': rec,
                               'receiver_best': 'shoot' if sv >= dv else 'drive',
                               'receiver_shot': sw, 'receiver_drive': dw}))
    val, pt, why = max(cand, key=lambda c: (c[0], -list(PASS_TYPES).index(c[1])))
    why['alternatives'] = {c[1]: round(c[0], 3) for c in cand}
    return val, why


def drive_value_v3(play, s, who, kick=True):
    v, why = drive_value_v2(s, who)
    why = dict(why); why['finish'] = round(v, 3); why['best'] = 'finish'
    if not kick or 'note' in why or not why['helpers']:
        return v, why
    helper = why['helpers'][0]; t_h = why['help_arrival_s'][helper]
    lane = {'rim': 0.0, 'left': -1.4, 'right': 1.4}[why['lane']]; to = (RIM[0] + lane, RIM[1] + 0.6)
    hp = s.pos[who]; L = dist(hp, to); ux, uy = (to[0] - hp[0]) / L, (to[1] - hp[1]) / L
    along = min(DRIVE_SPEED * t_h, max(0.0, L - DK_STOP_M)); kp = (hp[0] + ux * along, hp[1] + uy * along)
    man = helper_man(play, s, helper, who)
    sk = s.project(t_h); sk.pos = dict(sk.pos); sk.vel = dict(sk.vel)
    sk.pos[who] = kp; sk.vel[who] = (ux * DRIVE_SPEED, uy * DRIVE_SPEED)
    sk.pos[helper] = (kp[0] + ux * TH['defReach'], kp[1] + uy * TH['defReach']); sk.vel[helper] = (0.0, 0.0)
    pv, pw = pass_option_v2(sk, who, man); kv = pv * DK_COST
    why['kick'] = {'helper': helper, 'to': man, 'at_s': t_h, 'kick_point': (round(kp[0], 2), round(kp[1], 2)),
                   'value': round(kv, 3), 'pass': {k: pw[k] for k in ('type', 'lane', 'receiver_best')},
                   'receiver_shot': pw['receiver_shot']}
    if kv > v:
        why['best'] = 'kick'
        return kv, why
    return v, why


def explain(o):
    w = o['why']
    if o['id'] == 'shoot':
        if 'note' in w:
            return f"SHOOT: {w['note']}."
        bh = f" (behind the shooter {w['behind']}, counts as {w['d_eff']} m)" if w.get('behind') else ''
        return (f"SHOOT ({w['zone']}): nearest {w['nearest']} {w['d']} m{bh}, closing {w['closing']} m/s -> "
                f"{w['dAfter']} m after the shot look = {w['status']}.")
    if o['id'] == 'drive':
        if 'note' in w:
            return f"DRIVE: {w['note']}."
        hl = ', '.join(f"{d} ({w['help_arrival_s'][d]} s)" for d in w['helpers']) or 'none'
        k = w.get('kick')
        kk = (f" Kick: {k['helper']} helps, kick to {k['to']} ({k['pass']['type']}, lane {k['pass']['lane']}) = {k['value']}"
              f" vs finish {w['finish']} -> {w['best']}." if k else '')
        return (f"DRIVE ({w['lane']} lane, {w['drive_s']} s): clearance {w['clearance']} m ({w['by']}) = {w['status']}; "
                f"help that arrives first: {hl}.{kk}")
    r = o['id'].split(':')[1]; rs = w['receiver_shot']; rd = w['receiver_drive']
    clr = f", beats {'/'.join(w['cleared'])} near the passer" if w.get('cleared') else ''
    rec = w['recovery']
    best = f"shoot {rs.get('zone')} ({rs.get('status')})" if w['receiver_best'] == 'shoot' else \
        f"drive ({rd.get('status')}, {len(rd.get('helpers', []))} help)"
    return (f"PASS to {r} ({w['type']}{clr}): lane {w['lane']}{' by ' + w['by'] if w['by'] else ''}, ball {w['catch_in_s']} s"
            f" in the air; {rec['recovering']} recovers {rec['from_m']} -> {rec['to_m']} m; {r} then: {best}.")


def options_v2(play, frame, kick=False):
    s = State(play, frame); h = s.holder
    if not h or h not in s.off:
        return None
    out = []
    v, why = shoot_value_v2(s, h); out.append({'id': 'shoot', 'value': v, 'why': why})
    v, why = drive_value_v3(play, s, h, kick) if kick else drive_value_v2(s, h)
    out.append({'id': 'drive', 'value': v, 'why': why})
    for r in sorted(s.off):
        if r == h:
            continue
        val, why = pass_option_v2(s, h, r)
        out.append({'id': f'pass:{r}', 'value': val, 'why': why})
    for o in out:
        o['value'] = round(o['value'], 3); o['explain'] = explain(o)
    return sorted(out, key=lambda o: (-o['value'], o['id']))


def options(play, frame):
    global LEAD_PASS, BEHIND
    BEHIND = MODEL in (5, 7)
    if MODEL >= 3:
        LEAD_PASS = MODEL != 4
        return options_v2(play, frame, kick=MODEL in (5, 6))
    s = State(play, frame); h = s.holder
    if not h or h not in s.off:
        return None
    out = []
    v, why = shoot_value(s, h); out.append({'id': 'shoot', 'value': v, 'why': why})
    v, why = drive_value(s, h); out.append({'id': 'drive', 'value': v, 'why': why})
    for r in s.off:
        if r == h:
            continue
        st, by, L = lane_status(s, h, r)
        tc = L / TH['passSpeed']; sc = s.project(tc)
        if MODEL >= 1:
            sc = closeout_during_flight(sc, r, tc)
        sv, sw = shoot_value(sc, r); dv, dw = drive_value(sc, r)
        recv = max(sv, dv)
        out.append({'id': f'pass:{r}', 'value': recv * LANE[st] * PASS_COST,
                    'why': {'lane': st, 'by': by, 'catch_in_s': round(tc, 2), 'receiver_best': 'shoot' if sv >= dv else 'drive',
                            'receiver_shot': sw, 'receiver_drive': dw}})
    for o in out:
        o['value'] = round(o['value'], 3)
    return sorted(out, key=lambda o: -o['value'])


def frame_at(frames, t):
    return min(frames, key=lambda f: abs(f['t'] - t))


def check(expected, top):
    if expected == 'not:shoot':
        return top != 'shoot'
    if expected == 'keep':
        return top in ('shoot', 'drive')
    return top == expected


_CACHE = {}


def cached_dump(pid):
    if pid not in _CACHE:
        _CACHE[pid] = dump(pid)
    return _CACHE[pid]


def heldout_cases(which=None):
    """HELDOUT (or HELDOUT2) resolved to (play, t, expected, source) with t = mark - 0.1 s."""
    out = []
    for pid, mark, exp, src in (HELDOUT if which is None else which):
        play, _ = cached_dump(pid)
        out.append((pid, round(float(play['marks'][mark]) - 0.1, 3), exp, src))
    return out


def run_cases(verbose=True, cases=None):
    rows, ok = [], 0
    cases = CASES if cases is None else cases
    for pid, t, exp, why in cases:
        play, frames = cached_dump(pid); fr = frame_at(frames, t); opts = options(play, fr)
        top = opts[0]['id'] if opts else None; hit = bool(opts) and check(exp, top); ok += hit
        margin = round(opts[0]['value'] - opts[1]['value'], 3) if opts and len(opts) > 1 else None
        rows.append({'play': pid, 't': fr['t'], 'holder': fr.get('h'), 'expected': exp, 'top': top, 'hit': hit,
                     'margin': margin, 'ranking': [(o['id'], o['value']) for o in opts or []], 'why_coached': why,
                     'top_why': opts[0]['why'] if opts else None,
                     'explain': [o.get('explain') for o in (opts or [])[:3]]})
        if verbose:
            print(f"{'PASS' if hit else 'MISS'} {pid:24s} t={fr['t']:.2f} holder={fr.get('h')} expected={exp:10s} top={top:8s}"
                  f" margin={margin}  " + ' '.join(f"{o['id']}={o['value']}" for o in (opts or [])[:4]))
    if verbose:
        print(f'{ok}/{len(cases)} coached answers matched')
    return ok, rows


COMPARE_MODELS = ('v1', 'v2a', 'v2', 'v3dk', 'v3bh', 'v3')


def compare(verbose=True, models=COMPARE_MODELS):
    """v1 / v2 / v3 (+ ablations) on the original 10, the Wave C held-out and the Wave F held-out set 2, separately."""
    global MODEL
    keep, res = MODEL, {}
    sets = (('original', CASES), ('heldout', heldout_cases()), ('heldout2', heldout_cases(HELDOUT2)))
    try:
        for name in models:
            MODEL = MODEL_NAMES[name]
            for setname, cs in sets:
                if verbose:
                    print(f'== {name} on {setname}')
                ok, rows = run_cases(verbose, cs)
                res[f'{name}/{setname}'] = {'ok': ok, 'n': len(cs), 'rows': rows}
    finally:
        MODEL = keep
    if verbose:
        for k, v in res.items():
            print(f"{k:16s} {v['ok']}/{v['n']}")
    return res


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--play'); ap.add_argument('--t', type=float)
    ap.add_argument('--json'); ap.add_argument('--model', default='v3', help='v0 | v1 | v1c | v2 | v2a | v3 (default) | v3dk | v3bh (or 0..7)')
    ap.add_argument('--heldout', action='store_true', help='run the held-out cases instead of the original 10')
    ap.add_argument('--heldout2', action='store_true', help='run the Wave F held-out set 2 (e2al lesson reads)')
    ap.add_argument('--compare', action='store_true', help='all models on original, held-out and held-out set 2')
    ap.add_argument('--explain', action='store_true', help='with --play: print the explain-why lines only')
    a = ap.parse_args()
    global MODEL
    MODEL = MODEL_NAMES[a.model] if a.model in MODEL_NAMES else int(a.model)
    if a.compare:
        res = compare()
        if a.json:
            json.dump(res, open(a.json, 'w'), indent=1)
        return 0
    if a.play:
        play, frames = dump(a.play); opts = options(play, frame_at(frames, a.t))
        if a.explain:
            print('\n'.join(f"{o['value']:.3f}  {o.get('explain') or o['id']}" for o in opts or []))
        else:
            print(json.dumps(opts, indent=1))
        return 0
    cases = heldout_cases() if a.heldout else heldout_cases(HELDOUT2) if a.heldout2 else CASES
    ok, rows = run_cases(cases=cases)
    if a.json:
        json.dump({'cases': rows, 'value_table': VALUE, 'contest': CONTEST, 'lane': LANE, 'TH': TH}, open(a.json, 'w'), indent=1)
    return 0 if ok == len(cases) else 1


if __name__ == '__main__':
    sys.exit(main())
