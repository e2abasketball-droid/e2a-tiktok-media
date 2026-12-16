#!/usr/bin/env python3
"""E2A DEFENSIVE ASSIGNMENT CONTROLLER + SCREEN EXIT DETECTOR + SHARED POSSESSION STATE (reusable, 2026-12-15,
pilot THE VEER ACTION V2: "X5 must decide at the screen exit: SWITCH or STAY").

Why: in Veer V1 the screener's defender X5 sat 1.6 m below the screen (drop) for ~1 s and then drifted between O1 and
O5 (1.4-2.0 m from the midpoint for 1.5 s): his coordinates had no stated responsibility. Here every defender carries an
explicit assignment timeline and a tactical STATE, written into the play, so validators (tools/switch_validate.py), the
edit (graphics: who guards whom, when the switch happens) and the event map read the same truth.

API (works on any playkit Play / HelpPlay / HammerPlay):
    A = Assign(p)                                   # initial: X1->O1 ON_BALL, Xn->On OFF_BALL
    A.set(t, 'X5', 'O1', 'SWITCH_COMMIT', cover='switch', partner='X1')
    A.set(t, 'X1', 'O5', 'SWITCH_RECOVERY', cover='switch', partner='X5')
    A.write(d)                                      # d['defAssign'] = {X: [{t, guards, state, cover, partner}]}
    t_exit = screen_exit(p, 'O1', 'O5', 'X1', t0, t1)   # BALL_SCREEN_EXIT_FRAME from the real tracks
    S = shared_state(p, t, A)                       # VEER_SHARED_DECISION_STATE (transforms, velocities, ball, assignments)
States: ON_BALL OFF_BALL SCREEN_NAVIGATION SWITCH_COMMIT SWITCH_RECOVERY STAY_ATTACHED HELP RECOVER CONTEST REBOUND
(guards = the attacker the defender is responsible for; HELP / CONTEST keep the responsibility but allow the body to be
elsewhere for a purpose).
"""
import math

from playkit import OFF, DEF, RIM, r3

STATES = ('ON_BALL', 'OFF_BALL', 'SCREEN_NAVIGATION', 'SWITCH_COMMIT', 'SWITCH_RECOVERY', 'STAY_ATTACHED', 'HELP', 'RECOVER',
          'CONTEST', 'REBOUND',
          # 2026-12-16 Twirl V2 defensive state machine (additive): DENY, TRACK_CUTTER, HELP_PREPARATION, COMMITTED_HELP
          # (= a HELP with a partner attacker), RECOVERY (= RECOVER after a committed help), CLOSEOUT, BOX_OUT
          'DENY', 'TRACK_CUTTER', 'HELP_PREPARATION', 'COMMITTED_HELP', 'RECOVERY', 'CLOSEOUT', 'BOX_OUT')


class Assign:
    def __init__(self, p, man=None, ball='O1'):
        self.p = p
        man = man or {x: x.replace('X', 'O') for x in DEF}
        self.log = {x: [{'t': 0.0, 'guards': o, 'state': 'ON_BALL' if o == ball else 'OFF_BALL', 'cover': None, 'partner': None}]
                    for x, o in man.items()}

    def set(self, t, x, guards=None, state=None, cover=None, partner=None, note=None):
        assert state is None or state in STATES, state
        last = self.log[x][-1]
        e = {'t': r3(t), 'guards': guards or last['guards'], 'state': state or last['state'], 'cover': cover if cover is not None else last['cover'],
             'partner': partner}
        if note:
            e['note'] = note
        assert e['t'] >= last['t'] - 1e-6, (x, t, last['t'])
        if e['guards'] != last['guards'] and hasattr(self.p, 'guard'):
            self.p.guard(x, e['guards'], e['t'])          # helpkit guard log: validate_man's "defence active" follows the switch
        self.log[x].append(e)
        return e

    def at(self, x, t):
        cur = self.log[x][0]
        for e in self.log[x]:
            if e['t'] <= t + 1e-9:
                cur = e
        return cur

    def write(self, d):
        d['defAssign'] = self.log
        return d


def _vel(mv, t, h=0.05):
    a, b = mv.at(max(0.0, t - h)), mv.at(t + h)
    return ((b[0] - a[0]) / (2 * h), (b[1] - a[1]) / (2 * h))


def screen_exit(p, handler, screener, defender, t0, t1, past=0.35, dt=0.02):
    """BALL_SCREEN_EXIT_FRAME: first time in [t0, t1] where the handler has gone `past` metres beyond the screener's body
    along his own direction of travel AND the screener stands between the handler and his defender (the defender is behind
    the screen). Measured on the real tracks (not a typed timestamp). Returns (t, info) or (None, info)."""
    t = t0
    while t <= t1 + 1e-9:
        h, s, x = p.m[handler].at(t), p.m[screener].at(t), p.m[defender].at(t)
        v = _vel(p.m[handler], t)
        sp = math.hypot(*v)
        if sp > 0.5:
            u = (v[0] / sp, v[1] / sp)
            ahead = (h[0] - s[0]) * u[0] + (h[1] - s[1]) * u[1]
            behind = (s[0] - x[0]) * u[0] + (s[1] - x[1]) * u[1]
            if ahead >= past and behind > -0.15:
                return r3(t), {'handler': [r3(h[0]), r3(h[1])], 'screener': [r3(s[0]), r3(s[1])], 'defender': [r3(x[0]), r3(x[1])],
                               'speed': r3(sp), 'ahead_m': r3(ahead), 'defender_behind_m': r3(behind),
                               'sep_handler_defender_m': r3(math.dist(h, x))}
        t += dt
    return None, {}


def shared_state(p, t, A=None, extra=None):
    """the possession at time t (coach frame): transforms, velocities, travel headings, ball, assignments. Foot contacts and
    pose are computed by the engine (motion33) from the same tracks: identical tracks -> identical feet."""
    out = {'t': r3(t), 'frame': 'coach (x right of the basket line seen from half court, y from the baseline, rim (0, 1.575))',
           'players': {}, 'ball': {'holder': None}}
    for k in OFF + DEF:
        mv = p.m[k]
        pos, v = mv.at(t), _vel(mv, t)
        sp = math.hypot(*v)
        out['players'][k] = {'pos': [r3(pos[0]), r3(pos[1])], 'vel': [r3(v[0]), r3(v[1])], 'speed': r3(sp),
                             'travel_deg': r3(math.degrees(math.atan2(v[1], v[0]))) if sp > 0.2 else None}
        if A and k in A.log:
            e = A.at(k, t)
            out['players'][k].update({'guards': e['guards'], 'state': e['state']})
    for e in p.ball:
        if e['type'] == 'hold' and e['from'] <= t <= e['to']:
            out['ball'] = {'holder': e['player'], 'dribble': bool(e.get('dribble'))}
    if extra:
        out.update(extra)
    return out


def facing_rim_side(p, x, o, t, d=0.9):
    """the spot d metres from attacker o toward the rim (a defender's basic position on his man)"""
    a = p.m[o].at(t)
    dx, dy = RIM[0] - a[0], RIM[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    return (a[0] + dx / L * d, a[1] + dy / L * d)
