#!/usr/bin/env python3
"""E2A LEARN - 1-2-1-1 DIAMOND PRESS SYSTEM (reusable, 2026-12-08, E2AL-005; E2AL-006 reuses it from the offense side).

ONE rule set, used by every play of both lessons (frame = fullcourt.py coach frame: offense inbounds from behind y = 28,
attacks the y = 0 basket; sx > 0 = the viewer's right when looking down the court the way the offense attacks):

  roles   D1 (X1) inbound defender · D2 (X2) right wing · D3 (X3) left wing · D4 (X4) middle interceptor · D5 (X5) safety
  SET     after a made basket. D1 in front of the inbounder, shaded to the middle (shows the corner, takes the middle);
          wings on the inside shoulder of the first receivers, a step up-court (the catch is allowed wide, never in the
          middle); D4 in the middle lane; D5 deep, deeper than the deepest attacker.
  CORNER  first catch in a deep corner = first trap: ball-side wing cuts off the sideline / up-court side, D1 closes the
          middle side (knee to knee, ~1 m from the ball, no contact). D4 slides ball side into the up-the-line lane,
          the weak-side wing rotates into the middle lane (the line ball -> middle), D5 stays deep and shades ball side.
  BACK    pass back to the inbounder (stepped in). V7 (owner, 28 Dec 2026): D1 steps out to the receiver up top (1.5 m,
          basket side); D2 and D3 each sit between his sideline and the middle, on the passing lane to the attacker of
          his side, ready for the next pass (nobody guards an empty area: back_spots()). V8 (29 Dec): D2/D3 stay open
          and low (never higher than 5 m below the ball), D4 denies the pass up the line, D5 deeper than the deepest. Then the diamond flips sides and the same CORNER rule applies there.
  SIDE    pass up the sideline: second trap near half court - the trapping wing chases from behind, D4 cuts the ball off
          in front; D1 rotates to the middle, the weak wing drops to the back weak-side lane, D5 deep ball side.
  MIDDLE  pass to the middle (the dangerous one): D4 stops the ball (contain, no lunge), everybody else sprints back
          below the ball, D5 protects the basket.
  SKIP    skip to the weak sideline: the weak wing closes out and contains (no trap until support arrives), D1 sprints
          across, D4 slides to the new ball-side lane, the trapping wing rotates to the middle, D5 shades over.
  LONG    long pass over the press: D5 stops the ball in front of the basket (no fly-by) and delays; the rest sprint
          back to the paint, then match up.
  BROKEN  ball past the trap and moving forward: press over. Basket first, ball second, most dangerous player third,
          talk, match up, recover into the half-court defense (man-to-man in E2AL-005).

side = +1 when the ball side is the right (sx > 0), -1 = mirrored (D2 <-> D3 swap roles).
Spots below are the SETTLED positions (coach frame); plays may override one spot (overrides are logged in learnMeta).
"""
import math
from playkit import r3, REACT
from fullcourt import FCPlay, hold_all

# typical offense vs the diamond (inbound from the right of the basket): O4 inbounds, O1 / O2 first receivers,
# O3 middle, O5 deep outlet in the frontcourt
OFF_SET = {'O4': (1.35, 28.75), 'O1': (3.6, 23.4), 'O2': (-3.6, 23.4), 'O3': (0.3, 18.3), 'O5': (-1.6, 11.6)}

PRESS_R = {
    'SET':    {'X1': (0.75, 27.3), 'X2': (2.9, 23.0), 'X3': (-2.9, 23.0), 'X4': (0.4, 19.4), 'X5': (0.0, 9.0)},
    'CORNER': {'X1': (4.7, 25.0), 'X2': (5.35, 24.3), 'X3': (1.6, 22.4), 'X4': (4.3, 20.4), 'X5': (2.0, 10.5)},
    'BACK':   {'X1': (0.85, 25.4), 'X2': (3.0, 23.0), 'X3': (-3.0, 23.4), 'X4': (0.0, 19.4), 'X5': (0.0, 9.5)},   # V7 (was D3 on the ball)
    'SIDE':   {'X1': (2.4, 17.4), 'X2': (5.0, 16.75), 'X3': (-2.8, 16.6), 'X4': (5.1, 15.2), 'X5': (2.5, 7.5)},
    'SIDE_FC': {'X1': (2.2, 14.6), 'X2': (5.0, 13.75), 'X3': (-2.0, 11.8), 'X4': (5.1, 12.2), 'X5': (2.4, 5.6)},
    'MIDDLE': {'X1': (2.4, 16.6), 'X2': (4.6, 15.8), 'X3': (-2.6, 17.2), 'X4': (0.9, 19.6), 'X5': (0.0, 6.0)},
    'SKIP':   {'X1': (-3.2, 23.1), 'X2': (0.5, 21.2), 'X3': (-4.95, 20.8), 'X4': (-3.8, 18.0), 'X5': (-2.0, 9.6)},
    'LONG':   {'X1': (0.5, 10.5), 'X2': (3.4, 9.4), 'X3': (-3.0, 7.4), 'X4': (-0.5, 4.4), 'X5': (2.0, 6.8)},
}
SWAP = {'X1': 'X1', 'X2': 'X3', 'X3': 'X2', 'X4': 'X4', 'X5': 'X5'}
# who does what, per state (ball side +1; for -1 swap X2/X3) - the five questions of Chapter 6
JOBS = {
    'SET':    {'ball': 'X1', 'middle': 'X4', 'nearest': 'X2', 'basket': 'X5', 'recover': ['X3']},
    'CORNER': {'ball': 'X1+X2 (trap)', 'middle': 'X3', 'nearest': 'X4', 'basket': 'X5', 'recover': []},
    'BACK':   {'ball': 'X1', 'middle': 'X4', 'nearest': 'X2', 'basket': 'X5', 'recover': ['X3']},   # V7 owner rule (side -1: X3 nearest)
    'SIDE':   {'ball': 'X2+X4 (trap)', 'middle': 'X1', 'nearest': 'X3', 'basket': 'X5', 'recover': []},
    'MIDDLE': {'ball': 'X4', 'middle': 'X4', 'nearest': 'X2', 'basket': 'X5', 'recover': ['X1', 'X2', 'X3']},
    'SKIP':   {'ball': 'X3', 'middle': 'X2', 'nearest': 'X4', 'basket': 'X5', 'recover': ['X1']},
    'LONG':   {'ball': 'X5', 'middle': 'X1', 'nearest': 'X4', 'basket': 'X4', 'recover': ['X1', 'X2', 'X3']},
}


def press_spots(state, side=1):
    """settled spots of the five defenders (coach frame) for a press state; side -1 mirrors and swaps D2/D3"""
    src = PRESS_R[state]
    if side > 0:
        return dict(src)
    return {SWAP[x]: (-p[0], p[1]) for x, p in src.items()}


def jobs(state, side=1):
    j = dict(JOBS[state])
    if side < 0:
        sw = lambda s: s.replace('X2', '#').replace('X3', 'X2').replace('#', 'X3') if isinstance(s, str) else [sw(v) for v in s]
        j = {k: sw(v) for k, v in j.items()}
    return j


def off_set(side=1):
    return dict(OFF_SET) if side > 0 else {k: (-p[0], p[1]) for k, p in OFF_SET.items()}


class PressPlay(FCPlay):
    """FCPlay + the diamond press reactions"""

    def __init__(self, pid, title, concept='e2a-learn-press'):
        super().__init__(pid, title, concept=concept)
        self.press_events = []

    def press(self, t_rel, state, side=1, over=None, only=None, kinds=None, react=None, onball=None, vmax=None):
        """the defenders react at t_rel (a pass release or a dribble) and settle on press_spots(state, side) (+ overrides).
        Long moves are sprints (no stance while running), short ones shuffle / adjust; trappers arrive with the catch."""
        spots = press_spots(state, side)
        spots.update(over or {})
        ends = {}
        for x in ['X1', 'X2', 'X3', 'X4', 'X5']:
            if (only is not None and x not in only) or x not in spots:
                continue
            tgt, cur = spots[x], self.m[x].pos
            L = math.hypot(tgt[0] - cur[0], tgt[1] - cur[1])
            if L < 0.12:
                continue
            k = (kinds or {}).get(x) or ('adjust' if L < 0.8 else 'shuffle' if L < 2.2 else 'sprint' if L > 6 else 'run')
            st = max(t_rel + (react or {}).get(x, REACT[x]), self.m[x].t + 0.02)
            vm = (vmax or {}).get(x) or (5.75 if k == 'sprint' else None)   # sprint capped: <= 12 m/s2 over 0.2 s
            ends[x] = self.m[x].go(st, [tgt], k, tag='press:' + state, vmax=vm)
        self.press_events.append({'t': r3(t_rel), 'state': state, 'side': side, 'over': {k: list(v) for k, v in (over or {}).items()},
                                  'ends': {k: r3(v) for k, v in ends.items()}})
        return ends

    def to_dict(self):
        d = super().to_dict()
        d['learnMeta']['press'] = self.press_events
        d['press'] = {'type': '1-2-1-1', 'side': 'defence'}
        # press = an area defence: test-play.mts checks that every defender owns an area (no man-to-man match-ups)
        d['zone'] = {'type': '1-2-1-1 diamond press', 'side': 'defence', 'areas': {
            'X1': 'inbounder, first trapper', 'X2': 'right wing, trap right', 'X3': 'left wing, trap left',
            'X4': 'middle lane, up-the-line pass', 'X5': 'safety, long pass and the basket'}}
        return d


def setup(pid, title, side=1, off=None, deff=None, ball='O4'):
    p = PressPlay(pid, title)
    o = off_set(side)
    o.update(off or {})
    dd = press_spots('SET', side)
    dd.update(deff or {})
    p.start(o, dd, ball=ball)
    return p


# ------------------------------------------------------------------------------------------------------------------
# V7 (owner review E2AL-005, 28 Dec 2026): ADAPTIVE ROTATIONS. "Even in an area defence, the defenders adapt to where the
# attackers really are: ball, basket, team-mates, offensive threats and passing lanes, never fixed coordinates only."
# Everything below is additive (opt-in): PRESS_R stays the default for plays that do not call it.
RIM_C = (0.0, 1.575)


def toward(a, b, d):
    """the point d metres from a toward b (coach frame)"""
    L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    return (a[0] + (b[0] - a[0]) * d / L, a[1] + (b[1] - a[1]) * d / L)


def ball_at(p, t):
    """where the ball is at t (holder's spot, or on the straight line of a pass in flight)"""
    for e in p.ball:
        if e['type'] == 'pass' and e['t0'] <= t <= e['t1']:
            a, b = p.pos(e['from'], e['t0']), p.pos(e['to'], e['t1'])
            f = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
            return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        if e['type'] == 'hold' and e['from'] <= t <= e['to']:
            return p.pos(e['player'], t)
    return p.pos(p.holder, t)


def lane_deny(att, ball, frac=0.38, dmax=2.2, sag=0.5):
    """a help-and-deny spot ON the passing lane ball -> attacker: frac of the lane (at most dmax m) off the attacker,
    toward the ball, then `sag` m toward the basket (sees ball and man, can still beat the catch)"""
    L = math.hypot(ball[0] - att[0], ball[1] - att[1])
    q = toward(att, ball, min(dmax, frac * L))
    return toward(q, RIM_C, sag)


def back_spots(ball, offense, side=1):
    """BACK (pass back to the inbounder / ball returns up top). Owner rule V7, refined V8 (29 Dec: "the three defenders
    who are not the point go up too far toward the ball; they must stay more open and lower, above all D4, who must
    cover the pass to the attacker #23"):
       D1  steps out to the receiver up top: 1.5 m off the ball, basket side
       D2 / D3  between his sideline and the middle, OPEN and LOW: half-way between a low gap spot (+-4.0, ball - 6.5)
                and the passing lane to the attacker of his side (lane_deny 30 %, max 1.6 m, 0.6 m sag); never higher
                than 5 m below the ball, |sx| kept 2.5-5.6 m
       D4  denies the pass UP THE LINE: the attacker below the ball (>= 4 m) nearest a sideline, the deepest excepted
           (D5's), on his lane (lane_deny 28 %, max 1.6 m, 0.4 m sag); with nobody there, the middle 6 m below the ball
       D5  2 m deeper than the deepest attacker, shaded half-way to his side (never deeper than y 4)
    offense = {id: (sx, y)} of the four attackers without the ball. Returns {X1..X5: (sx, y)}."""
    out = {'X1': toward(ball, RIM_C, 1.5)}
    for x, sgn in (('X2', 1), ('X3', -1)):
        base = (4.0 * sgn, ball[1] - 6.5)
        mine = [a for a in offense.values() if a[0] * sgn > 1.0 and ball[1] - 9.0 < a[1]]
        if mine:
            a = min(mine, key=lambda a: math.hypot(a[0] - ball[0], a[1] - ball[1]))
            q = lane_deny(a, ball, 0.30, 1.6, 0.6)
            q = ((q[0] + base[0]) / 2, (q[1] + base[1]) / 2)
        else:
            q = base
        q = (math.copysign(min(5.6, max(2.5, abs(q[0]))), sgn), min(q[1], ball[1] - 5.0))
        out[x] = q
    deep = min(offense.values(), key=lambda a: a[1])
    line = [a for a in offense.values() if a is not deep and a[1] < ball[1] - 4.0]
    out['X4'] = lane_deny(max(line, key=lambda a: abs(a[0])), ball, 0.28, 1.6, 0.4) if line else (0.0, ball[1] - 6.0)
    out['X5'] = (deep[0] * 0.5, max(4.0, deep[1] - 2.0))
    return {k: (round(v[0], 3), round(v[1], 3)) for k, v in out.items()}


def follow(p, x, target, t0, t1, vmax=5.6, amax=7.0, tau=0.32, settle=1.4, tag=None):
    """CONTINUOUS pursuit (owner V7: no stop-and-go): from t0 the defender x chases target(t) -> (sx, y), a spot computed
    from the attackers / ball at every instant (critically damped, speed <= vmax, acceleration <= amax), until t1; then
    he brakes onto target(t1) (at most `settle` s more). Keys every 0.04 s through Mover.raw. Returns the arrival time."""
    mv = p.m[x]
    t0 = max(t0, mv.t)
    mv.hold(t0)
    px_, py_ = mv.pos
    vx = vy = 0.0
    dt = 0.04
    keys, t = [], t0
    end = t1 + settle
    while t < end - 1e-9:
        t += dt
        tx, ty = target(min(t, t1))
        dvx, dvy = (tx - px_) / tau, (ty - py_) / tau
        sp = math.hypot(dvx, dvy)
        if sp > vmax:
            dvx, dvy = dvx * vmax / sp, dvy * vmax / sp
        ax, ay = (dvx - vx) / 0.22, (dvy - vy) / 0.22
        a = math.hypot(ax, ay)
        if a > amax:
            ax, ay = ax * amax / a, ay * amax / a
        vx, vy = vx + ax * dt, vy + ay * dt
        px_, py_ = px_ + vx * dt, py_ + vy * dt
        keys.append((r3(t), round(px_, 4), round(py_, 4)))
        if t >= t1 and math.hypot(vx, vy) < 0.08 and math.hypot(tx - px_, ty - py_) < 0.06:
            break
    mv.raw(keys)
    L = sum(math.hypot(b[1] - a[1], b[2] - a[2]) for a, b in zip(keys, keys[1:]))
    mv.moves.append({'kind': 'follow', 't0': r3(t0), 't1': r3(t), 'L': r3(L), 'peak': vmax, 'tag': tag or 'follow'})
    return t
