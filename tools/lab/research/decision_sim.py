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
MODEL = 1                 # 0 = first version (literal VI port), 1 = three documented fixes (DEFAULT, best: 7/10),
                          # 2 = v1 + on-ball CONTAIN rule (tested: 6/10, rejected; kept for the record)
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


def shot_window(s, who):
    q = s.pos[who]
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


def options(play, frame):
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
    return top != 'shoot' if expected == 'not:shoot' else top == expected


def run_cases(verbose=True):
    cache, rows, ok = {}, [], 0
    for pid, t, exp, why in CASES:
        if pid not in cache:
            cache[pid] = dump(pid)
        play, frames = cache[pid]; fr = frame_at(frames, t); opts = options(play, fr)
        top = opts[0]['id'] if opts else None; hit = bool(opts) and check(exp, top); ok += hit
        margin = round(opts[0]['value'] - opts[1]['value'], 3) if opts and len(opts) > 1 else None
        rows.append({'play': pid, 't': fr['t'], 'holder': fr.get('h'), 'expected': exp, 'top': top, 'hit': hit,
                     'margin': margin, 'ranking': [(o['id'], o['value']) for o in opts or []], 'why_coached': why,
                     'top_why': opts[0]['why'] if opts else None})
        if verbose:
            print(f"{'PASS' if hit else 'MISS'} {pid:24s} t={fr['t']:.2f} holder={fr.get('h')} expected={exp:10s} top={top:8s}"
                  f" margin={margin}  " + ' '.join(f"{o['id']}={o['value']}" for o in (opts or [])[:4]))
    if verbose:
        print(f'{ok}/{len(CASES)} coached answers matched')
    return ok, rows


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--play'); ap.add_argument('--t', type=float)
    ap.add_argument('--json'); ap.add_argument('--model', type=int, default=1); a = ap.parse_args()
    global MODEL
    MODEL = a.model
    if a.play:
        play, frames = dump(a.play); print(json.dumps(options(play, frame_at(frames, a.t)), indent=1)); return 0
    ok, rows = run_cases()
    if a.json:
        json.dump({'cases': rows, 'value_table': VALUE, 'contest': CONTEST, 'lane': LANE, 'TH': TH}, open(a.json, 'w'), indent=1)
    return 0 if ok == len(CASES) else 1


if __name__ == '__main__':
    sys.exit(main())
