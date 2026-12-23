#!/usr/bin/env python3
"""E2A BASKETBALL - THE VEER ACTION V2 (owner brief 15 Dec 2026 12:45Z): "X5 MUST MAKE A DECISION AT THE SCREEN EXIT".

V1 problem (measured on tactical/plays/veer-*.json): X5 sat in a drop 1.6 m below the ball screen from 0.3 to 1.8 s (1.6-
3.0 m from O1, never engaging the ball), then drifted between O1 and O5 (1.4-2.3 m from their midpoint) while the edit
made X2 the decision maker. V2 rebuilds the possession around ONE defender and ONE moment:

  BALL_SCREEN_EXIT_FRAME (detected on the tracks by defassign.screen_exit: O1 0.35 m past O5's body along his travel, X1
  still behind the screen) = the FORK = VEER_SHARED_DECISION_STATE. X5 prepares before it (up at the level of the screen,
  1.0-1.2 m off it, between the ball and the rim: both answers are physically possible) and COMMITS at it:
    switch  X5 -> O1 (steps up and sits in front of the ball), X1 -> O5 (brakes, reorients, chases the veer).
            O1 sees the switch: slows, two control dribbles, keeps the drive threat. O5 releases, plants, turns and veers to
            the pin-down for O2; X1 trails him. O2 comes off the pin-down; X2's chase hits O5 and goes around; X1 is a step
            late to show (he could switch again with better timing). O1's pass over the top, O2 catch-and-shoot three.
    stay    X5 stays with O5 (turns his hips to O5, rides him to the pin-down on the rim side). X1 still fights over the
            screen and chases O1 from behind. Nobody is in front of the ball: O1 turns the corner and attacks the right lane;
            X4 stunts and returns to the shooter O4, X3 holds the corner, X5 leaves the pin-down late and contests; X1
            trails the finish. Contested layup (made, not free). O5 still sets the pin-down, O2 still cuts (real threat).
Coach frame: x metres right of the basket line seen from half court, y from the baseline, rim (0, 1.575). Players:
O1 ball handler, O2 shooter (left corner), O3 right corner, O4 right wing, O5 screener (both screens); Xn guards On at t=0.
  python3 tactical/episodes/veer/plays_veer_v2.py -> tactical/plays/veer2-{switch,stay}.json + plays-index-v2.json
                                                     + veer2-shared-state.json (VEER_SHARED_DECISION_STATE)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'learn', 'lib'))
from playkit import r3, catmull, arclen, at_s, R4  # noqa: E402
from helpkit import chase, smooth_tracks  # noqa: E402
from hammerkit import HammerPlay  # noqa: E402
from decisionkit import Decision  # noqa: E402
from defassign import Assign, screen_exit, shared_state  # noqa: E402

PLAYS = os.path.join(HERE, '..', '..', 'plays')
OFF = {'O1': (-2.2, 8.4), 'O2': (-6.85, 1.6), 'O3': (6.85, 1.6), 'O4': (6.2, 6.0), 'O5': (-0.8, 6.7)}
DEF = {'X1': (-1.92, 7.55), 'X2': (-5.9, 2.2), 'X3': (5.9, 2.3), 'X4': (5.3, 5.6), 'X5': (-0.3, 5.8)}
NUMS = {'O1': '1', 'O2': '2', 'O3': '3', 'O4': '4', 'O5': '5', 'X1': '11', 'X2': '12', 'X3': '13', 'X4': '14', 'X5': '15'}
# body types (rig.ts setBodies: [height m, build]): guards lighter, wings long, bigs heavy (owner brief section 46)
BODIES = {'O1': [1.88, 0.9], 'O2': [1.96, 0.9], 'O3': [1.98, 0.93], 'O4': [2.03, 0.98], 'O5': [2.09, 1.08],
          'X1': [1.86, 0.91], 'X2': [1.97, 0.92], 'X3': [1.95, 0.94], 'X4': [2.04, 1.0], 'X5': [2.10, 1.1]}
ROLES = {'O1': 'Ball handler (reads X5)', 'O2': 'Shooter (left corner)', 'O3': 'Right corner (spacing)', 'O4': 'Right wing (spacing)',
         'O5': 'Screener: ball screen, then veer pin-down',
         'X1': 'Guards O1 (on the ball)', 'X2': 'Guards O2', 'X3': 'Guards O3', 'X4': 'Guards O4', 'X5': 'Guards O5 (THE DECISION MAKER)'}
BALL_SCREEN = (-0.95, 7.85)      # set on X1's right hip, chest to the sideline
X5_READY = (-0.5, 6.85)          # up at the level of the screen, 1.1 m off it, between ball and rim: switch AND stay possible
PIN = (-4.85, 4.45)              # pin-down spot on X2's line from the corner to the left wing
WING_L = (-6.15, 5.95)           # O2 catch spot: 7.6 m from the rim (three-point line 6.75 m)
EXIT_PT = (0.05, 8.62)          # where O1 is when he has cleared O5's body (checked by screen_exit)
INDEX = {}
STATE = {}


def ev(p, name, t, player, **kw):
    p.events.append({'type': name, 't': r3(t), 'player': player, **kw})
    p.mark(name.lower(), t)


def flow(p, pid, t0, pts, v0, vmax, v_end=0.0, acc=5.0, dec=5.5, dribble=True, hold_ball=True, over=0.0, lead=0.0):
    """velocity-continuous run along a Catmull path: starts at speed v0 (the speed he already has), accelerates (acc m/s2) to
    vmax and brakes (dec m/s2) to v_end exactly at the last point. No stop-and-go between two pieces of the same run."""
    mv = p.m[pid]
    if abs(t0 - mv.t) < 0.01:
        t0 = mv.t                         # continue exactly where the last piece ended (no zero-length key)
    mv.hold(t0)
    pts = [tuple(q) for q in pts]
    if lead > 0 and len(mv.wp) > 2:       # tangent continuity with the piece before (no kink -> no pelvis pop at the junction)
        b = mv.wp[-1]
        a = next((w for w in reversed(mv.wp) if math.hypot(w[1] - b[1], w[2] - b[2]) > 0.08), mv.wp[0])
        dx, dy = b[1] - a[1], b[2] - a[2]
        L0 = math.hypot(dx, dy)
        if L0 > 1e-4:
            pts = [(mv.pos[0] + dx / L0 * lead, mv.pos[1] + dy / L0 * lead)] + pts
    path = catmull([mv.pos] + pts)
    S = arclen(path)
    L = S[-1]
    keys, t, s, v, dt = [], t0, 0.0, v0, 0.02
    while s < L - 1e-4:
        v_brake = math.sqrt(max(0.0, v_end * v_end + 2 * dec * (L - s)))
        v = min(vmax if v < vmax else v - dec * dt, v + acc * dt, v_brake)
        v = max(v, 0.25)
        ds = min(v * dt, L - s)
        s += ds
        t += ds / v                      # the last step is a fraction of dt: no speed dip at the junction of two pieces
        q = at_s(path, S, s)
        keys.append([R4(t), R4(q[0]), R4(q[1])])
    if over > 0 and len(keys) > 1:      # keeps running past the last point (layup() then reads the arrival speed)
        a, b = keys[-2], keys[-1]
        h = max(1e-3, b[0] - a[0])
        keys.append([R4(t + over), R4(b[1] + (b[1] - a[1]) / h * over), R4(b[2] + (b[2] - a[2]) / h * over)])
    mv.raw(keys)
    mv.moves.append({'kind': 'run', 't0': r3(t0), 't1': r3(t), 'L': r3(L), 'peak': r3(vmax), 'tag': 'flow'})
    if hold_ball and pid == p.holder:
        p._hold_to(t0)
        p.ball.append({'type': 'hold', 'player': pid, 'from': r3(t0), 'to': r3(t), 'dribble': dribble})
        p.tb = r3(t)
        if dribble:
            p.dribbles.append((pid, r3(t0), r3(t)))
    return r3(t), v


def make(pid, title):
    p = HammerPlay(pid, title)
    p.secure_catch = 0.3
    p.concept = 'e2a-veer-action-v2'
    p.start(dict(OFF), dict(DEF), ball='O1')
    for k, v in ROLES.items():
        p.role(k, v)
    p.A = Assign(p)
    return p


def stem(p):
    A = p.A
    # ---- SETUP 0.00-0.80: O1 controlled dribble, O5 walks up, X5 steps up to the level of the screen
    p.dribble('O1', 0.0, 0.78, [(-2.35, 8.55)], kind='adjust')
    ev(p, 'BALL_SCREEN_APPROACH', 0.05, 'O5')
    e5 = p.move('O5', 0.05, [(-0.9, 7.3), BALL_SCREEN], 'jog', dur=0.72, tag='walks up, slows, sets the ball screen on X1 (right hip)')
    p.move('X1', 0.3, [(-2.05, 7.7)], 'adjust', tag='on the ball, sees the screen coming')
    p.move('X5', 0.25, [X5_READY], 'adjust', tag='steps up to the level of the screen (1.1 m off it): can switch or stay')
    A.set(0.25, 'X5', 'O5', 'OFF_BALL', cover='ready', note='prepares: at the level of the screen, between ball and rim')
    p.move('X2', 0.5, [(-5.75, 2.45)], 'adjust', tag='one step toward the ball, still attached to the shooter')
    p.move('O2', 0.4, [(-6.8, 1.55)], 'adjust', tag='holds the corner')
    p.move('O3', 0.5, [(6.82, 1.5)], 'adjust', tag='holds the right corner')
    p.move('O4', 0.6, [(6.25, 6.15)], 'adjust', tag='holds the right wing')
    p.move('X3', 0.6, [(5.75, 2.45)], 'adjust', tag='guards the corner, one step toward the ball')
    p.move('X4', 0.6, [(5.05, 5.65)], 'adjust', tag='guards the wing, gap position')
    t_set = r3(e5 + 0.02)
    ev(p, 'BALL_SCREEN_FEET_PLANTED', t_set, 'O5', pos=list(BALL_SCREEN))
    # ---- BALL SCREEN: O1 changes pace and comes off O5's right shoulder; X1 runs into the screen
    t_go = 0.86
    ev(p, 'BALL_SCREEN_USED', t_go, 'O1')
    t_ex, v_ex = flow(p, 'O1', t_go, [(-1.75, 8.86), (-1.0, 8.92), EXIT_PT], v0=0.4, vmax=4.2, v_end=4.2, acc=6.0)
    p.move('X1', 0.86, [(-1.72, 8.05)], 'shuffle', dur=0.44, tag='tries to fight over the screen')
    t_hit = r3(p.m['X1'].t)
    ev(p, 'BALL_SCREEN_CONTACT', t_hit, 'X1', screener='O5')
    A.set(t_hit, 'X1', 'O1', 'SCREEN_NAVIGATION', cover='over')
    p.move('X1', t_hit + 0.22, [(-1.45, 8.5)], 'shuffle', tag='bumped: slides over the top of O5, one step behind')
    # the exit is measured on the tracks, not typed
    T, info = screen_exit(p, 'O1', 'O5', 'X1', t_go, t_ex + 0.3)
    assert T is not None, 'no screen exit found'
    p.exit_info = info
    p.v_exit = v_ex
    p.t_flow_end = t_ex
    ev(p, 'BALL_SCREEN_EXIT_FRAME', T, 'O1', **info)
    p.mark('decision', T)
    ev(p, 'DEFENSIVE_DECISION', T, 'X5', question='switch onto the ball or stay with the screener')
    p.screen_t = (t_set, t_hit)
    return {'stem': 'O5 ball screen for O1; X1 bumped over the top; X5 up at the level of the screen -> FORK at the screen exit: '
                    'X5 switches onto the ball or stays with the screener'}


def o5_veer(p, T, x_follow=None):
    """O5: holds the screen until O1 is clear, releases, plants, turns the hips and sprints to the pin-down (same in both)"""
    t_rel = r3(T + 0.32)
    p.screen('O5', 'X1', p.screen_t[0], t_rel, contact=p.screen_t[1], kind='ball', label='ballscreen')
    ev(p, 'FIRST_SCREEN_RELEASE', t_rel, 'O5')
    ev(p, 'VEER_DIRECTION_CHANGE', r3(t_rel + 0.12), 'O5', expected_roll=[[-0.95, 7.85], [-0.6, 5.2], [-0.35, 2.6]])
    e = p.move('O5', t_rel, [(-1.55, 7.25), (-3.3, 5.6), PIN], 'sprint', vmax=5.6, tag='VEER: releases, plants, turns, sprints to the pin-down (no roll)')
    t_pin = r3(e + 0.02)
    ev(p, 'SECOND_SCREEN_FEET_PLANTED', t_pin, 'O5', pos=list(PIN))
    return t_rel, t_pin


def o2_cut(p, t):
    ev(p, 'SHOOTER_CUT', t, 'O2')
    return p.move('O2', t, [(-6.62, 2.95), (-6.05, 4.5), WING_L], 'cut', tag='comes off the pin-down to the left wing, shoulder to the screener')


def b_switch(p, T, _):
    """A - X5 SWITCHES ONTO THE BALL; X1 takes O5; the veer pin-down frees O2 for three"""
    A = p.A
    ev(p, 'X5_SWITCH_COMMIT', T, 'X5')
    A.set(T, 'X5', 'O1', 'SWITCH_COMMIT', cover='switch', partner='X1', note='steps up in front of the ball at the exit')
    p.call(T + 0.05, 'X5', 'SWITCH!')
    # X5 steps up in front of the ball: chest to O1, between O1 and the rim
    p.move('X5', r3(T + 0.04), [(0.35, 7.3), (1.05, 7.35)], 'shuffle', tag='SWITCH: steps up in front of the ball, chest to O1')
    A.set(r3(p.m['X5'].t), 'X5', 'O1', 'ON_BALL', cover='switch')
    # O1 reads the switch: brakes into control dribbles (keeps the drive threat), sees the veer
    e1, _v = flow(p, 'O1', p.t_flow_end, [(1.4, 8.22)], v0=p.v_exit, vmax=p.v_exit, v_end=0.0, dec=5.5, lead=0.45)
    ev(p, 'O1_READS_SWITCH', r3(T + 0.15), 'O1')
    e1 = p.dribble('O1', r3(e1 + 0.05), r3(e1 + 0.9), [(1.65, 8.02)], kind='adjust')   # two control dribbles, threat kept
    p.move('X5', r3(max(p.m['X5'].t + 0.02, e1 - 0.75)), [(1.75, 7.12)], 'shuffle', tag='mirrors O1, contains (lateral slide)')
    p.move('X4', r3(T + 0.7), [(4.7, 5.95)], 'adjust', tag='gap: one step toward the ball (O1 dribbles to his side)')
    p.move('X3', r3(T + 1.2), [(5.55, 2.55)], 'adjust', tag='sees ball and man, ready to help on a drive')
    p.move('X4', r3(T + 2.2), [(4.9, 5.8)], 'adjust', tag='gap, mirrors the ball')
    # X1: switch -> brakes, reorients and goes to find O5
    ev(p, 'X1_ASSIGNMENT_CHANGE', T, 'X1', new='O5')
    A.set(T, 'X1', 'O5', 'SWITCH_RECOVERY', cover='switch', partner='X5', note='brakes, reorients, finds the veer')
    t_rel, t_pin = o5_veer(p, T)
    p.move('X1', r3(max(t_rel + 0.15, p.m['X1'].t + 0.02)), [(-1.75, 8.0), (-2.2, 7.45), (-3.0, 6.45), (-3.8, 5.45)], 'run', vmax=4.9,
           tag='SWITCH: trails the veer on the top side, a step late')
    A.set(r3(t_pin), 'X1', 'O5', 'OFF_BALL', cover='switch', note='arrives a step late to show on the pin-down')
    # pin-down: X2 is attached to O2 (no help: the ball never came downhill)
    p.screen('O5', 'X2', t_pin, r3(t_pin + 1.55), contact=None, kind='pin', label='pindown')
    t_cut = r3(t_pin + 0.05)
    e2 = o2_cut(p, t_cut)
    p.move('X2', r3(t_cut + 0.08), [(-6.0, 3.1), (-5.42, 3.88)], 'run', tag='chases the shooter: his line runs into the screener')
    p.move('X1', r3(max(p.m['X1'].t + 0.02, t_cut + 0.25)), [(-4.2, 5.25)], 'shuffle', tag='shows on the cutter: one step late (no second switch)')
    t_hit = r3(p.m['X2'].t)
    p.screens[-1]['contact'] = t_hit
    p.act('X2', {'type': 'bump', 'from': r3(t_hit - 0.04), 'to': r3(t_hit + 0.3)})
    A.set(t_hit, 'X2', 'O2', 'SCREEN_NAVIGATION', cover='chase', note='hits the pin-down, goes around the top')
    ev(p, 'PIN_DOWN_CONTACT', t_hit, 'X2', screener='O5')
    p.move('X2', r3(t_hit + 0.16), [(-5.62, 4.35), (-5.62, 4.95)], 'run', tag='bounces off O5, goes around his outside shoulder: late')
    # the pass over the top once O2 is clear of the screen
    rel = r3(max(e2 - 0.25, t_hit + 0.2, p.tb + 0.05))
    c = p.pass_('O1', 'O2', rel, style='chest', fl=0.88, mark='pass')
    ev(p, 'PASS_RELEASE', rel, 'O1', to='O2')
    ev(p, 'PASS_CATCH', c, 'O2')
    A.set(r3(rel + 0.1), 'X5', 'O1', 'OFF_BALL', cover='switch')
    A.set(r3(c - 0.1), 'X2', 'O2', 'CONTEST', cover='chase')
    p.move('X2', r3(p.m['X2'].t + 0.02), [(-5.05, 5.15)], 'closeout', tag='late closeout, high hand')
    p.move('X5', r3(max(p.m['X5'].t + 0.02, rel + 0.15)), [(0.6, 6.4)], 'adjust', tag='drops to the paint as the ball leaves')
    p.move('X4', r3(rel + 0.2), [(5.0, 5.35)], 'adjust', tag='back to O4')
    p.move('X3', r3(rel + 0.2), [(5.45, 2.2)], 'adjust', tag='stays home on the corner')
    p.act('O2', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.2), 'to': r3(c + 0.5)})
    s_rel = r3(c + 0.45)
    s_in = p.shot('O2', s_rel, three=True)
    ev(p, 'SHOT_RELEASE', s_rel, 'O2')
    ev(p, 'SHOT_FINISH', s_in, 'O2')
    A.set(s_rel, 'X1', 'O5', 'REBOUND', note='finds O5 for the box-out')
    p.move('O5', r3(c + 0.3), [(-4.6, 4.2)], 'adjust', tag='releases the screen, turns to the rim for the rebound')
    p.move('X1', r3(max(p.m['X1'].t + 0.02, rel + 0.1)), [(-4.1, 4.55)], 'shuffle', tag='back to O5 as the ball flies')
    p.move('X1', r3(max(p.m['X1'].t + 0.02, c + 0.3)), [(-4.0, 3.55)], 'adjust', tag='gets inside O5 for the box-out')
    p.move('O3', r3(c + 0.6), [(6.3, 2.6)], 'adjust', tag='rebound position')
    p.move('O4', r3(c + 0.6), [(4.6, 8.4)], 'jog', tag='balance (safety)')
    p.claim(type='open', player='O2', at='shot', min=1.2, says='Switch: the veer pin-down frees the shooter')
    return {'defence_t': T, 'reaction_t': r3(T + 0.15), 'advantage_t': t_hit, 'opportunity_t': rel, 'end': r3(s_in + 1.1),
            'lanes': [{'src': 'O1', 'dst': 'O2', 't': rel, 'clear': 0.9}], 'corridors': [], 'offence_shared_until': p.t_flow_end}


def b_stay(p, T, _):
    """B - X5 STAYS WITH THE SCREENER; X1 is still behind the screen; O1 turns the corner and attacks the basket"""
    A = p.A
    ev(p, 'X5_STAY_COMMIT', T, 'X5')
    A.set(T, 'X5', 'O5', 'STAY_ATTACHED', cover='stay', note='turns his hips to O5 at the exit, rides the veer on the rim side')
    p.call(T + 0.05, 'X5', 'STAY!')
    p.move('X5', r3(T + 0.04), [(-0.8, 7.05)], 'shuffle', dur=0.28, tag='STAY: hips to the screener, rim side')
    t_rel, t_pin = o5_veer(p, T)
    p.move('X5', r3(max(t_rel + 0.02, p.m['X5'].t + 0.02)), [(-1.25, 6.45), (-2.85, 4.95), (-3.75, 4.1)], 'sprint', vmax=5.4,
           tag='rides O5 to the pin-down on the rim side (shoulder to shoulder, 0.9 m inside)')
    # X1 keeps O1: still behind the screen, chases from behind
    A.set(T, 'X1', 'O1', 'RECOVER', cover='over', note='still behind the screen, chases the ball')
    # O1: no switch, nobody in front -> turns the corner and attacks the right lane
    ev(p, 'DRIVE_ACCELERATION', r3(T + 0.1), 'O1')
    e1, v1 = flow(p, 'O1', p.t_flow_end, [(1.3, 7.0), (1.4, 5.3), (1.05, 4.15)], v0=p.v_exit, vmax=5.0, v_end=4.6, acc=4.5, over=0.14, lead=0.55)
    p.move('X1', r3(max(T + 0.05, p.m['X1'].t + 0.02)), [(-0.95, 8.8), (0.35, 8.45), (1.2, 7.2), (1.45, 5.7), (1.3, 4.5), (1.0, 3.05)], 'run',
           tag='fights over the top of O5 and chases the drive from behind', vmax=5.1)
    p.move('X1', r3(p.m['X1'].t + 0.02), [(0.75, 2.45)], 'adjust', tag='trails the finish, contests from behind')
    # weak/ball side
    p.move('X4', r3(T + 0.45), [(3.6, 4.85)], 'shuffle', tag='stunts at the drive (O4 is a shooter)')
    A.set(r3(T + 0.45), 'X4', 'O4', 'HELP', note='stunt and recover')
    p.move('X4', r3(p.m['X4'].t + 0.05), [(4.75, 5.4)], 'shuffle', tag='back to O4')
    A.set(r3(p.m['X4'].t), 'X4', 'O4', 'OFF_BALL')
    p.move('X3', r3(T + 0.6), [(5.0, 2.4)], 'adjust', tag='ball-side corner: one step in, stays with O3')
    # pin-down still set: O2 is a real threat, X2 trails him
    pin_scr = p.screen('O5', 'X2', t_pin, r3(t_pin + 1.2), contact=None, kind='pin', label='pindown')
    t_cut = r3(t_pin + 0.05)
    e2 = o2_cut(p, t_cut)
    chase(p, 'X2', 'O2', r3(t_cut + 0.1), r3(e2 + 0.35), gap=1.0, side=0.25, lag=0.22)
    A.set(r3(t_cut + 0.1), 'X2', 'O2', 'SCREEN_NAVIGATION', cover='trail')
    # X5 sees the ball go downhill: leaves the pin-down late and contests
    ev(p, 'DRIVE_GATHER', e1, 'O1')
    t_help = r3(max(p.m['X5'].t + 0.02, e1 - 0.75))
    A.set(t_help, 'X5', 'O5', 'HELP', cover='stay', note='late help from the pin-down')
    p.move('X5', t_help, [(-2.2, 3.55), (-1.15, 2.5)], 'run', tag='leaves O5 late: rotates to the rim')
    lay_in = p.layup('O1', e1, finish=(0.42, 1.3), v_gather=4.2)
    ev(p, 'LAYUP_RELEASE', p.marks['layup'], 'O1')
    ev(p, 'SHOT_FINISH', lay_in, 'O1')
    A.set(r3(max(t_help + 0.05, p.marks['layup'] - 0.25)), 'X5', 'O5', 'CONTEST', cover='stay')
    p.act('X5', {'type': 'contest', 'face': 'O1', 'from': r3(p.marks['layup'] - 0.25), 'to': r3(lay_in + 0.2)})
    A.set(r3(p.marks['layup'] - 0.2), 'X1', 'O1', 'CONTEST')
    pin_scr['t_off'] = r3(min(pin_scr['t_off'], lay_in - 0.4))
    for a in p.extra_act['O5']:
        if a['type'] == 'screen' and abs(a['from'] - (t_pin - 0.06)) < 1e-3:
            a['to'] = pin_scr['t_off']
    p.move('O5', r3(lay_in - 0.35), [(-3.5, 3.0)], 'jog', tag='releases the pin-down: crashes the weak side')
    p.move('O3', r3(lay_in - 0.3), [(5.9, 1.6)], 'adjust', tag='spaced in the corner')
    p.move('O4', r3(lay_in - 0.2), [(5.3, 8.2)], 'jog', tag='balance')
    p.claim(type='near', a='O1', b='X5', at='layup', max=1.8, says='Stay: X1 is still behind, the guard turns the corner (X5 contests late)')
    return {'defence_t': T, 'reaction_t': r3(T + 0.1), 'advantage_t': r3(T + 0.4), 'opportunity_t': r3(e1), 'end': r3(lay_in + 1.0),
            'lanes': [], 'corridors': [{'player': 'O1', 't0': r3(T + 0.3), 't1': r3(e1 - 0.15), 'clear': 0.9, 'ignore': ['X1']}],
            'offence_shared_until': p.t_flow_end}


PLAYS_BUILT = {}


def post(d):
    smooth_tracks(d, keep=('O1', 'O2', 'X1', 'X2', 'X5', 'O5'))
    for pl in d['players']:
        pl['num'] = NUMS[pl['id']]
    d['kitSet'] = 'veer'
    d['bodies'] = BODIES
    d['v33pivotRate'] = True
    d['veerSource'] = "Coach's Clipboard 'Ram Screen and Veer Screen Actions' (consulted 2026-12-15) + owner V2 brief; didactic reconstruction"


class D2(Decision):
    def build(self, post=None):
        out = {}
        for i, b in enumerate(self.branches):
            pid = f'{self.group}-{b["key"]}'
            p = self.make(pid, f'{self.title} | {b["label"]}')
            info = self.stem(p) or {}
            fork = p.marks[self.fork_mark]
            STATE[b['key']] = shared_state(p, fork, p.A, {'name': 'VEER_SHARED_DECISION_STATE', 'exit': p.exit_info})
            ev_ = b['fn'](p, fork, info) or {}
            p.finish(end=ev_.get('end'))
            d = p.to_dict()
            if post:
                post(d)
            from playkit import ball_rules
            ball_rules(d)
            p.A.write(d)
            d['branch'] = {'group': self.group, 'read': b['key'], 'index': i, 'label': b['label'], 'result': b['result'], 'fork': r3(fork),
                           'offenceSharedUntil': r3(ev_.get('offence_shared_until', fork)), 'defence': b['defence'], 'answer': b['answer']}
            d['decision'] = {'engine': 'E2A Basketball Decision Engine v1 + Defensive Assignment Controller (defassign.py)', 'group': self.group,
                             'fork': r3(fork), 'stem': info.get('stem', ''), 'events': {k: v for k, v in ev_.items() if k.endswith('_t')},
                             'lanes': ev_.get('lanes', []), 'corridors': ev_.get('corridors', []), 'frozenOk': ev_.get('frozen_ok', []),
                             'advantage': b['advantage'], 'opportunity': b['opportunity'], 'branches': [x['key'] for x in self.branches],
                             'decisionMaker': 'X5'}
            out[pid] = d
        return out


def build():
    D = D2('veer2', stem, 'decision', make, title='E2A The Veer Action V2')
    D.branch('switch', 'SWITCH', b_switch, result='three_point_shot', defence='X5 switches onto O1, X1 takes O5',
             answer='O5 veers to the pin-down, O2 comes off it for a catch-and-shoot three',
             advantage='switch reorganisation time: X1 a step late on O5, X2 runs into the pin-down', opportunity='open three on the left wing')
    D.branch('stay', 'STAY', b_stay, result='drive_finish', defence='X5 stays with O5 through the veer',
             answer='O1 turns the corner before X1 recovers', advantage='nobody in front of the ball: X1 still behind the screen',
             opportunity='layup, contested late by X5')
    plays = D.write(PLAYS, post=post)
    for pid, d in plays.items():
        INDEX[pid] = {'title': d['title'], 'duration': d['duration'], 'marks': d['marks'], 'decision': d['decision'], 'branch': d['branch'],
                      'events': d['learnMeta'].get('events', []), 'screens': d['learnMeta'].get('screens', [])}
    json.dump(INDEX, open(os.path.join(HERE, 'plays-index-v2.json'), 'w'), indent=1)
    json.dump(STATE, open(os.path.join(HERE, 'veer2-shared-state.json'), 'w'), indent=1)
    return INDEX


if __name__ == '__main__':
    for k, v in build().items():
        print(k, v['duration'], 'fork', v['branch']['fork'], {m: t for m, t in v['marks'].items()})
