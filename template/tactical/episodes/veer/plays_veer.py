#!/usr/bin/env python3
"""E2A BASKETBALL - THE VEER ACTION (Graphics Engine 2.0 production, owner brief 2026-12-15). One possession, two reads.

TACTICS (verified 15 Dec 2026 on Coach's Clipboard "Ram Screen and Veer Screen Actions"): "A Veer screen occurs after the
screener initially ball-screens [...] But instead of rolling or popping, he/she sets another screen. He/she 'veers' over to
screen for another teammate, often a pindown screen [...] Diagram 1 shows O5 setting a ball-screen for O1, but instead of
rolling or popping, Veer screens for O2 (your best shooter). O2 cuts to the wing for a pass and shot. This Veer action puts
pressure on the help defender: if O2's defender moves toward the lane to help on O1's drive, the Veer pin-down can free O2."
Variant built here (owner brief part V): the SAME player O5 sets both screens (ball screen for O1, then pin-down for O2).
Not a Spain PnR (no back screen on the roller's defender), not a pick-and-pop, not a ghost screen (the first screen is real,
X1 runs into it), not a handoff.

Coach frame (owner brief section 10): x = metres right of the basket centre line seen from half court (negative = left),
y = metres from the baseline, rim (0, 1.575), FIBA half court 15 x 14 m. Positions = centre of the player's feet.

STEM (SHARED_INITIAL_STATE -> BALL_SCREEN -> VEER_MOVEMENT -> DEFENSIVE_DECISION_POINT), identical in both plays:
  0.00-0.80  O1 controlled dribble (small set-up step), O5 walks up and sets the ball screen on X1's right hip, X5 follows.
  0.80-1.55  BALL SCREEN: O5 planted (legal, stationary), O1 changes pace and uses it to his right, X1 runs into O5 and
             chases over the top, X5 sits in a drop at the level of the free-throw line.
  1.55-2.35  THE VEER: O5 releases, turns and runs to the left block area (NOT to the rim); X5 leaves the drop and follows
             toward O5 (paint side); O1 turns the corner to (+1.4, 6.2) with X1 trailing -> the ball is coming downhill and the
             nearest help is X2.  O2 waits in the corner (small set-up step), O3 / O4 spaced, X3 / X4 adjust to the ball.
  FORK 2.35  DEFENSIVE_DECISION_POINT: X2 must decide (help on the drive or stay with the shooter).
  O5 plants the PIN-DOWN at about 2.95 on the line X2 needs to recover to the left wing (both branches, same spot).
BRANCH_A_HELP : X2 steps into the lane (help position, not all the way to O1) -> O1 jump-stops, reads -> O2 comes off the
                pin-down to the left wing, X2's recovery runs into O5 and has to go around -> O1's diagonal pass -> O2 catch
                behind the line -> three (X2 late closeout).  X5 sits in the paint under O5 (not in the passing lane).
BRANCH_B_STAY : X2 stays attached to O2 and trails him through the pin-down -> nobody stops the ball early -> O1 accelerates
                down the right lane; X4 stunts and returns to O4, X3 stays on the corner, X5 (recovering to O5) turns back
                and contests the layup late; X1 chases. Contested layup (made, not "free").
  python3 tactical/episodes/veer/plays_veer.py   -> tactical/plays/veer-{help,stay}.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'learn', 'lib'))
from playkit import r3  # noqa: E402
from helpkit import chase, smooth_tracks  # noqa: E402
from hammerkit import HammerPlay  # noqa: E402
from decisionkit import Decision  # noqa: E402

PLAYS = os.path.join(HERE, '..', '..', 'plays')
# owner brief sections 11-12 (feet centres, coach frame)
OFF = {'O1': (-2.2, 8.4), 'O2': (-6.85, 1.6), 'O3': (6.85, 1.6), 'O4': (6.2, 6.0), 'O5': (-0.8, 6.7)}
DEF = {'X1': (-1.9, 7.55), 'X2': (-5.9, 2.2), 'X3': (5.9, 2.3), 'X4': (5.3, 5.6), 'X5': (-0.3, 5.8)}
NUMS = {'O1': '1', 'O2': '2', 'O3': '3', 'O4': '4', 'O5': '5', 'X1': '11', 'X2': '12', 'X3': '13', 'X4': '14', 'X5': '15'}
ROLES = {'O1': 'Point guard (ball handler)', 'O2': 'Shooter (left corner)', 'O3': 'Corner wing (right corner)', 'O4': 'Spacing forward (right wing)',
         'O5': 'Big man: ball screen, then veer pin-down',
         'X1': 'Guards O1 (on the ball)', 'X2': 'Guards O2 (the decision maker)', 'X3': 'Guards O3', 'X4': 'Guards O4', 'X5': 'Guards O5 (the screener)'}
BALL_SCREEN = (-0.95, 7.85)     # brief: about (-0.9, 7.8); angle set on X1's right hip, chest to the sideline
PIN = (-4.85, 4.45)             # brief: x -4.7..-5.2, y 3.7..4.4; on X2's recovery line from the help spot to the left wing
WING_L = (-6.1, 5.75)           # O2 catch spot: 7.37 m from the rim (three-point line 6.75 m), feet behind the line
HELP_SPOT = (-3.2, 3.55)       # X2 help: edge of the lane, not all the way to O1
FORK_T = 2.35
INDEX = {}
EVENTS = {}


def drive_to(p, pid, t0, pts, vmax=5.3, acc=6.5, over=0.14):
    """live dribble at game speed: accelerates from the current (near-rest) speed and ARRIVES running (no stop before the
    gather, unlike Mover.go's minimum-jerk stop). The track continues `over` s past the last point so that layup() sees a
    catch on the move and keeps the speed into the two-step finish. Returns the arrival time."""
    import math
    from playkit import catmull, arclen, at_s, R4
    mv = p.m[pid]
    mv.hold(t0)
    p._hold_to(t0)
    path = catmull([mv.pos] + [tuple(q) for q in pts])
    S = arclen(path)
    L = S[-1]
    keys, t, s, v, dt = [], t0, 0.0, 0.4, 0.02
    while s < L:
        v = min(vmax, v + acc * dt)
        s = min(L, s + v * dt)
        t += dt
        q = at_s(path, S, s)
        keys.append([R4(t), R4(q[0]), R4(q[1])])
    t_end = t
    a, b = keys[-2][1:], keys[-1][1:]
    ux, uy = (b[0] - a[0]) / dt, (b[1] - a[1]) / dt
    keys.append([R4(t_end + over), R4(b[0] + ux * over), R4(b[1] + uy * over)])
    mv.raw(keys)
    p.ball.append({'type': 'hold', 'player': pid, 'from': r3(t0), 'to': r3(t_end), 'dribble': True})
    p.tb = r3(t_end)
    p.dribbles.append((pid, r3(t0), r3(t_end)))
    return r3(t_end)


def make(pid, title):
    p = HammerPlay(pid, title)
    p.secure_catch = 0.3
    p.concept = 'e2a-veer-action'
    p.start(dict(OFF), dict(DEF), ball='O1')
    for k, v in ROLES.items():
        p.role(k, v)
    return p


def ev(p, name, t, player, **kw):
    p.events.append({'type': name, 't': r3(t), 'player': player, **kw})
    p.mark(name.lower(), t)


def stem(p):
    # ---------------- PHASE 1 SETUP 0.00-0.80
    p.dribble('O1', 0.0, 0.78, [(-2.35, 8.55)], kind='adjust')                  # controlled dribble, small set-up step
    ev(p, 'BALL_SCREEN_APPROACH', 0.05, 'O5')
    e5 = p.move('O5', 0.05, [(-0.9, 7.3), BALL_SCREEN], 'jog', dur=0.72, tag='walks up and sets the ball screen on X1 (right hip)')
    p.move('X1', 0.3, [(-2.05, 7.7)], 'adjust', tag='on the ball, between O1 and the rim')
    p.move('X5', 0.3, [(-0.4, 6.3)], 'adjust', tag='DROP: steps up to the level of the free throw line, protects the paint, sees the screen')
    p.move('X2', 0.5, [(-5.7, 2.45)], 'adjust', tag='opens to see man and ball (recoverable help position)')
    p.move('O2', 0.4, [(-6.8, 1.55)], 'adjust', tag='holds the corner, knees bent, watches ball and screener')
    p.move('O3', 0.5, [(6.82, 1.5)], 'adjust', tag='holds the right corner, ready to catch')
    p.move('O4', 0.6, [(6.25, 6.15)], 'adjust', tag='holds the right wing')
    p.move('X3', 0.6, [(5.75, 2.45)], 'adjust', tag='guards the right corner, one step toward the ball')
    p.move('X4', 0.6, [(5.05, 5.65)], 'adjust', tag='guards the wing, gap position')
    # ---------------- PHASE 2 BALL SCREEN 0.80-1.55
    t_set = r3(e5 + 0.02)
    ev(p, 'BALL_SCREEN_FEET_PLANTED', t_set, 'O5', pos=BALL_SCREEN)
    t_go = 0.84
    ev(p, 'BALL_SCREEN_USED', t_go, 'O1')
    e1 = p.dribble('O1', t_go, 2.35, [(-1.75, 8.85), (-0.55, 8.8), (0.75, 7.7), (1.4, 6.2)], kind='run')
    # X1: tries to go over, runs into the screener at the contact, then chases over the top
    p.move('X1', 0.86, [(-1.75, 8.05)], 'shuffle', dur=0.36, tag='tries to fight over the screen')
    t_hit = r3(p.m['X1'].t)
    p.move('X1', t_hit + 0.28, [(-1.2, 8.75), (0.05, 8.55), (0.85, 7.5), (1.1, 6.95)], 'run', tag='fights OVER the top of the screen: trails the ball')
    p.screen('O5', 'X1', t_set, 1.5, contact=t_hit, kind='ball', label='ballscreen')
    # X5: drop coverage (sits at the free-throw line level, protects the paint)
    ev(p, 'BALL_SCREEN_RELEASE', 1.5, 'O5')
    # ---------------- PHASE 3 THE VEER 1.55-2.35
    ev(p, 'VEER_DIRECTION_CHANGE', 1.56, 'O5', expected_roll=[[-0.95, 7.85], [-0.6, 5.2], [-0.35, 2.6]])
    ev(p, 'PIN_DOWN_APPROACH', 1.6, 'O5')
    e_pin = p.move('O5', 1.56, [(-1.65, 7.15), (-3.35, 5.55), PIN], 'sprint', tag='VEER: no roll; turns and runs to set the pin-down for O2')
    p.move('X5', 1.6, [(-0.9, 6.0), (-2.75, 4.05)], 'run', tag='leaves the drop, follows O5 on the paint side')
    p.move('O4', 1.4, [(6.35, 6.9)], 'adjust', tag='lifts: keeps the drive lane open')
    p.move('X4', 1.5, [(4.6, 5.75)], 'adjust', tag='gap: sees the ball turn the corner')
    p.move('X3', 1.6, [(5.45, 2.4)], 'adjust', tag='ball-side corner: stays with O3')
    p.move('O2', 1.7, [(-6.7, 1.35)], 'adjust', tag='reads the veer: sets up his cut (step to the baseline)')
    p.move('X2', 1.75, [(-5.55, 2.55)], 'adjust', tag='reads the drive: must decide')
    fork = r3(e1)
    p.mark('decision', fork)
    ev(p, 'DEFENSIVE_DECISION_POINT', fork, 'X2')
    ev(p, 'PIN_DOWN_FEET_PLANTED', r3(e_pin + 0.02), 'O5', pos=PIN)
    p.pin_set = r3(e_pin + 0.02)
    return {'stem': 'O5 ball screen for O1 (X1 hit, X5 drop) -> O5 veers (no roll) to the left pin-down spot, X5 recovers, '
                    'O1 turns the corner with X1 trailing -> FORK: X2 helps on the drive or stays with the shooter'}


def o2_cut(p, t):
    ev(p, 'SHOOTER_CUT_START', t, 'O2')
    return p.move('O2', t, [(-6.62, 2.9), (-6.0, 4.45), WING_L], 'cut', tag='comes off the pin-down to the left wing')


def b_help(p, f, _):
    """A - HELP ON THE DRIVE: X2 steps into the lane; the pin-down catches his recovery; diagonal pass, open three"""
    ev(p, 'DEFENSIVE_HELP_START', r3(f + 0.04), 'X2')
    p.move('X2', f + 0.04, [(-4.4, 3.05), HELP_SPOT], 'run', tag='HELP: steps into the lane to stop the drive')
    p.call(f + 0.15, 'X2', 'HELP!')
    # O1 sees the help: slows the dribble, jump-stops, reads
    e1 = p.dribble('O1', r3(f + 0.02), 3.7, [(1.25, 5.35), (1.05, 4.95)], kind='adjust')     # slows, jump-stops: the help is there
    chase(p, 'X1', 'O1', p.m['X1'].t + 0.02, 3.5, gap=1.0, side=0.3, lag=0.45)
    p.move('X1', 3.52, [(1.85, 5.55)], 'adjust', tag='recovers to O1\'s right hand (top side)')
    p.move('X5', p.m['X5'].t + 0.05, [(-1.55, 3.1)], 'shuffle', tag='stops the drive: protects the rim (X2 helps, O5 is screening away from the ball)')
    p.move('X4', f + 0.3, [(4.35, 5.35)], 'adjust', tag='gap: sinks a step toward the drive')
    p.move('X3', f + 0.4, [(5.25, 2.3)], 'adjust', tag='sinks a step, stays with O3')
    p.screen('O5', 'X2', p.pin_set, 4.35, contact=None, kind='pin', label='pindown')
    t_cut = r3(p.pin_set + 0.05)
    e2 = o2_cut(p, t_cut)
    # X2 recovers to the shooter: his line to the wing runs into O5 -> he has to go around (over the top)
    t_rec = r3(max(t_cut + 0.3, p.m['X2'].t + 0.05))
    p.move('X2', t_rec, [(-4.0, 4.3)], 'run', tag='RECOVERS: straight line to the shooter...')
    t_hit = r3(p.m['X2'].t)
    p.screens[-1]['contact'] = t_hit
    p.act('X2', {'type': 'bump', 'from': r3(t_hit - 0.04), 'to': r3(t_hit + 0.32)})
    ev(p, 'PIN_DOWN_USED', t_hit, 'O2', screener='O5', defender='X2')
    p.move('X2', t_hit + 0.16, [(-4.15, 5.2), (-4.6, 5.5)], 'run', tag='...hits the screen, goes around the top of O5: late')
    # the pass: O1's diagonal pass to the wing once O2 is clear of the screen (lane checked by decision_validate)
    rel = r3(max(e2 - 0.2, t_hit + 0.2))
    c = p.pass_('O1', 'O2', rel, style='chest', fl=0.66, mark='pass')
    ev(p, 'PASS_RELEASE', rel, 'O1', to='O2')
    ev(p, 'PASS_CATCH', c, 'O2')
    p.move('X2', p.m['X2'].t + 0.02, [(-5.1, 5.5)], 'closeout', tag='late closeout, high hand')
    p.move('X1', p.m['X1'].t + 0.1, [(0.85, 6.15)], 'adjust', tag='jumps to the pass (top side)')
    p.move('X5', max(p.m['X5'].t + 0.02, rel + 0.15), [(-2.3, 2.9)], 'adjust', tag='turns to the shot, finds the screener for the box-out')
    p.move('X4', rel + 0.2, [(5.0, 5.3)], 'adjust', tag='back to O4')
    p.move('X3', rel + 0.2, [(5.45, 2.15)], 'adjust', tag='stays home on the corner')
    p.act('O2', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.2), 'to': r3(c + 0.5)})
    s_in = p.shot('O2', r3(c + 0.45), three=True)
    ev(p, 'SHOT_RELEASE', r3(c + 0.45), 'O2')
    ev(p, 'SHOT_FINISH', s_in, 'O2')
    p.move('O5', r3(c + 0.2), [(-3.6, 3.05)], 'jog', tag='releases the screen: crashes for the rebound')
    p.move('O3', r3(c + 0.6), [(6.3, 2.6)], 'adjust', tag='rebound position')
    p.move('O4', r3(c + 0.6), [(4.6, 8.4)], 'jog', tag='balance (safety)')
    p.claim(type='open', player='O2', at='shot', min=1.4, says='Help on the drive, and the shooter can come off the screen for an open three')
    return {'defence_t': r3(f + 0.04), 'reaction_t': t_cut, 'advantage_t': t_hit, 'opportunity_t': rel, 'end': r3(s_in + 1.1),
            'lanes': [{'src': 'O1', 'dst': 'O2', 't': rel, 'clear': 0.9}], 'corridors': [],
            'offence_shared_until': r3(f + 0.02)}


def b_stay(p, f, _):
    """B - STAY WITH THE SHOOTER: X2 trails O2 through the pin-down; nobody stops the ball early; contested layup"""
    p.move('X2', f + 0.05, [(-5.75, 2.2)], 'adjust', tag='STAYS HOME: attached to the shooter')
    p.call(f + 0.15, 'X2', 'STAY!')
    p.screen('O5', 'X2', p.pin_set, 4.0, contact=None, kind='pin', label='pindown')
    t_cut = r3(p.pin_set + 0.05)
    e2 = o2_cut(p, t_cut)
    chase(p, 'X2', 'O2', t_cut + 0.1, e2 + 0.4, gap=1.05, side=0.25, lag=0.22)     # trails him, outside of the screen
    # O1: no help arrives -> accelerates down the right lane (keeps the dribble), gathers, finishes; contested
    ev(p, 'DRIVE_START', f, 'O1')
    e1 = drive_to(p, 'O1', r3(f + 0.02), [(1.3, 5.2), (1.0, 4.2)], vmax=5.0)
    p.move('X1', r3(f + 0.12), [(1.3, 5.7), (1.15, 4.3), (0.85, 3.0)], 'run', tag='beaten by the screen: chases the drive from behind')
    p.move('X1', p.m['X1'].t + 0.02, [(0.7, 2.55)], 'adjust', tag='trails the finish')
    p.move('X4', f + 0.15, [(3.55, 4.75)], 'shuffle', tag='stunts at the drive (O4 is a shooter: cannot leave him)')
    p.move('X4', p.m['X4'].t + 0.05, [(4.75, 5.35)], 'shuffle', tag='back to O4')
    p.move('X3', f + 0.25, [(4.75, 2.35)], 'adjust', tag='ball-side corner: helps only with his body, stays with O3')
    p.move('X5', p.m['X5'].t + 0.02, [(-1.0, 2.35)], 'run', tag='turns back from O5: contests late at the rim')
    ev(p, 'DRIVE_GATHER', e1, 'O1')
    lay_in = p.layup('O1', e1, finish=(0.42, 1.3), v_gather=4.0)
    ev(p, 'LAYUP_RELEASE', p.marks['layup'], 'O1')
    p.act('X5', {'type': 'contest', 'face': 'O1', 'from': r3(p.marks['layup'] - 0.25), 'to': r3(lay_in + 0.2)})
    p.move('O5', r3(lay_in - 0.4), [(-3.4, 2.95)], 'jog', tag='releases the pin-down: crashes the weak side')
    p.move('O3', r3(lay_in - 0.3), [(5.9, 1.6)], 'adjust', tag='spaced in the corner')
    p.move('O4', r3(lay_in - 0.2), [(5.2, 8.3)], 'jog', tag='balance')
    p.claim(type='near', a='O1', b='X5', at='layup', max=1.6, says='Stay with the shooter, and the ball handler can attack the basket (X5 contests late)')
    return {'defence_t': r3(f + 0.05), 'reaction_t': r3(f + 0.1), 'advantage_t': r3(f + 0.3), 'opportunity_t': r3(e1), 'end': r3(lay_in + 1.0),
            'lanes': [], 'corridors': [{'player': 'O1', 't0': r3(f + 0.1), 't1': r3(e1 - 0.15), 'clear': 0.9, 'ignore': ['X1']}],
            'offence_shared_until': r3(f + 0.02)}


def post(d):
    smooth_tracks(d, keep=('O1', 'O2', 'X1'))
    for pl in d['players']:
        pl['num'] = NUMS[pl['id']]
    d['kitSet'] = 'veer'
    d['veerSource'] = "Coach's Clipboard 'Ram Screen and Veer Screen Actions' (consulted 2026-12-15); didactic reconstruction, not a game possession"


def build():
    D = Decision('veer', stem, 'decision', make, title='E2A The Veer Action')
    D.branch('help', '01 HELP', b_help, result='three_point_shot', defence='X2 leaves O2 to help on O1\'s drive', answer='O5 pins X2, O2 comes off to the wing, open three',
             advantage='separation O2-X2: X2\'s recovery path runs into O5', opportunity='catch-and-shoot three on the left wing')
    D.branch('stay', '02 STAY HOME', b_stay, result='drive_finish', defence='X2 stays attached to O2 through the pin-down', answer='O1 attacks the basket',
             advantage='no early help: driving lane down the right side (X5 is recovering from O5)', opportunity='layup, contested late by X5')
    plays = D.write(PLAYS, post=post)
    for pid, d in plays.items():
        INDEX[pid] = {'title': d['title'], 'duration': d['duration'], 'marks': d['marks'], 'decision': d['decision'], 'branch': d['branch'],
                      'events': d['learnMeta'].get('events', []), 'screens': d['learnMeta'].get('screens', [])}
    json.dump(INDEX, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return INDEX


if __name__ == '__main__':
    for k, v in build().items():
        print(k, v['duration'], {m: t for m, t in v['marks'].items()})
