#!/usr/bin/env python3
"""E2A BASKETBALL - ONE SCREEN. TWO WAYS TO SCORE. V002 (owner Master Prompt V002, 20 Dec 2026): the V001 play at a NATURAL
tempo (O3 holds before the first pass, unhurried cut and lift, 4 walks to the screen and is set on 'Now watch four'), read A
with a real shooting window (X3 trails 2 m behind and only closes out as the ball leaves), read B with 4 holding the screen
until X4 has committed, then diving (extra pass later). V001 plays untouched (plays_osts.py).

V001 notes:

Tactical reference: owner WhatsApp video 2026-12-20 01.31.59 (third-party 2D diagram, 9.3 s; mechanics only, nothing of its
look is reused). Frame-by-frame reading (diagram: basket on the LEFT of the screen, so screen-top = coach +sx):
  0.0-2.1  3 top with the ball, 2 right wing, 1 left wing, 5 right block, 4 left block; X1 sags low
  2.1-3.9  pass 3 -> 2 (right wing); 3 cuts through the lane to the LEFT baseline (weak side)
  3.9-5.1  1 lifts from the left wing to the top; 3 arrives at the left short corner beside 4
  5.1-7.4  pass 2 -> 1 at the top; 4 sets an off-ball screen on X3 (screen mark from 5.6 s)
  6.6-8.0  3 comes off the screen to the LEFT WING outside the arc; pass 1 -> 3
  8.0-9.1  X4 steps out to 3 (two defenders on 3), 4 dives to the rim, 3 -> 4, layup
Read B = the reference. Read A (catch and shoot when X3 trails and X4 stays home) is the owner's addition, built from the
SAME setup: identical tracks up to the 1 -> 3 pass release (FORK), different defence after it.

Coach frame (learn/lib/playkit.py): sx = metres right of the basket line seen from half court, y = metres from the baseline,
rim (0, 1.575). Attack O1-O5, defence X1-X5 (Xn guards On). Same legal ball rules as THE POINT GUARD V002 (reg2).
  python3 tactical/episodes/osts/v2/plays_osts2.py  -> tactical/plays/osts2-a.json, osts2-b.json + v2/plays-index2.json
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pointguard', 'v2'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pointguard'))
import plays_pg2 as PG2  # noqa: E402
import plays_pg as V1  # noqa: E402
from plays_pg import PGPlay, flow  # noqa: E402
from playkit import r3  # noqa: E402

OFF = {'O3': (0.2, 8.9), 'O2': (5.3, 6.8), 'O1': (-5.3, 7.0), 'O4': (-3.3, 2.95), 'O5': (2.9, 2.55)}
DEFS = {'X3': (0.15, 7.75), 'X2': (4.45, 6.05), 'X1': (-4.05, 6.3), 'X4': (-2.62, 2.65), 'X5': (2.25, 2.05)}
SCREEN = (-4.25, 2.05)        # 4's off-ball screen, on X3's chase line, off 3's exit path (3 passes ~0.8 m from his shoulder)
CORNER = (-4.3, 0.9)          # 3's cut ends at the left short corner (weak side)
WING = (-6.35, 4.3)           # 3's catch spot: low left wing, 6.9 m from the rim = a three (feet 0.15 m behind the arc)
TOP1 = (-1.3, 8.9)            # 1 lifts to the top
ROLES = {'O1': 'Lifts to the top (passer)', 'O2': 'Right wing', 'O3': 'Cutter / shooter (protagonist)', 'O4': 'Off-ball screener',
         'O5': 'Right block (weak side)', 'X1': 'Guards 1', 'X2': 'Guards 2', 'X3': 'Guards 3 (screened)',
         'X4': 'Guards 4 (the screener)', 'X5': 'Guards 5'}
KIT = 'iqfull'
ALL = PG2.ALL


def shared(pid, title):
    """identical in both reads up to the 1 -> 3 pass release (mark FORK)"""
    p = PGPlay(pid, title)
    p.start(dict(OFF), dict(DEFS), ball='O3')
    p.act('O3', {'from': 0.0, 'to': 0.95, 'type': 'face', 'face': 'O2'})
    p.act('X3', {'from': 0.0, 'to': 1.05, 'type': 'stance', 'face': 'O3', 'width': 1.05, 'dip': 0.12})
    c32 = p.pass_('O3', 'O2', 1.0, style='chest', mark='p32', min_hold=0.3)
    p.act('O2', {'from': r3(c32 - 1.1), 'to': r3(c32 + 0.1), 'type': 'catchReady', 'face': 'O3'})
    p.move('O2', r3(c32 - 0.45), [(5.12, 6.98)], 'adjust', tag='steps to meet the pass')   # V002: catch on a step (pivot = landing foot)
    # V002: no turn after the catch (the long hold would cost a second step): 2 keeps facing the top, where 1 arrives
    # 3 cuts after the ball leaves his hands: down the lane to the weak-side (left) short corner, away from X4
    e3, _ = flow(p, 'O3', 1.45, [(-0.75, 7.1), (-1.05, 5.2), (-1.2, 3.55), (-2.0, 1.55), (-3.3, 0.95), CORNER], v0=0.0, vmax=3.8, v_end=0.0,
                 acc=4.2, dec=3.4, hold_ball=False)
    p.mark('CUT', 1.45)
    p.mark('CUT_END', e3)
    # X3 jumps to the ball, then follows the cutter on the ball side of him (between 3 and the ball / rim)
    flow(p, 'X3', 1.52, [(0.9, 7.05), (0.45, 4.85), (0.05, 3.6), (-0.85, 2.85), (-1.85, 2.05), (-3.15, 1.85)], v0=0.0, vmax=3.3, v_end=0.0,
         acc=4.4, dec=3.6, hold_ball=False)
    # 2 catches, X2 closes the gap; X1 sags in help while the ball is on the other side
    p.move('X2', 1.25, [(4.65, 6.3)], 'shuffle', tag='ball on his man: pressure')
    p.move('X1', 1.6, [(-3.3, 6.2)], 'adjust', tag='help side, sinks')
    # 1 LIFTS to the top to receive (reference 3.9-5.1 s); X1 follows him up
    e1, _ = flow(p, 'O1', 3.2, [(-4.4, 7.95), (-2.6, 8.75), TOP1], v0=0.0, vmax=3.1, v_end=0.0, acc=3.8, dec=3.4, hold_ball=False)
    p.mark('LIFT', 3.2)
    flow(p, 'X1', 3.55, [(-3.0, 7.0), (-1.75, 7.75), (-1.0, 7.85)], v0=0.0, vmax=3.2, v_end=0.0, acc=4.0, dec=3.6, hold_ball=False)
    # 5 spaces to the right short corner (empties the paint for the read), X5 goes with him
    p.move('X4', 3.0, [(-2.45, 2.95)], 'adjust', tag='opens up: sees ball and man')
    p.move('O5', 2.7, [(4.4, 1.6), (5.6, 1.1)], 'jog', tag='spaces to the right short corner')
    p.move('X5', 2.9, [(3.6, 1.55), (4.25, 1.55)], 'shuffle', tag='with his man, one foot toward the paint')
    c21 = p.pass_('O2', 'O1', r3(max(e1 + 0.05, float(os.environ.get('OS2_P21', '4.6')))), style='chest', mark='p21', min_hold=1.0)
    p.act('O1', {'from': r3(e1 - 0.35), 'to': r3(c21 + 0.1), 'type': 'catchReady', 'face': 'O2'})
    p.mark('LIFT_CATCH', c21)
    p.move('X2', r3(p.marks['p21'] + 0.15), [(3.6, 5.7)], 'shuffle', tag='ball reversed: sinks to the help')
    p.move('O2', r3(p.marks['p21'] + 0.4), [(5.55, 6.4)], 'adjust', tag='spaced on the wing')
    # 4 steps out to the screen spot and is SET (stationary) before 3 comes off it; X4 shades inside / high
    e4 = p.move('O4', float(os.environ.get('OS2_T4', '7.0')), [SCREEN], 'adjust', tag='sets the off-ball screen')
    t_set = r3(e4 + 0.15)
    p.mark('SCREEN_SET', t_set)
    p.move('X4', r3(float(os.environ.get('OS2_T4', '7.0')) + 0.1), [(-3.35, 2.8)], 'adjust', tag='with the screener, inside and high')
    # 3 sells the baseline (plant), then comes off the screen to the low wing; X3 trails him into the screen
    t_go = r3(max(e3 + 0.12, t_set + float(os.environ.get('OS2_GO', '0.55'))))
    p.act('O3', {'from': r3(e3 - 0.1), 'to': r3(t_go + 0.1), 'type': 'face', 'face': 'O1'})
    e_w, _ = flow(p, 'O3', t_go, [(-4.85, 1.45), (-5.45, 2.4), (-6.1, 3.45), WING], v0=0.0, vmax=4.4, v_end=0.0, acc=6.0,
                  dec=4.4, hold_ball=False)
    p.mark('USE_SCREEN', t_go)
    p.mark('WING', e_w)
    e_x, _ = flow(p, 'X3', r3(t_go + 0.03), [(-3.72, 1.38)], v0=0.0, vmax=3.4, v_end=0.0, acc=7.0, dec=7.0, hold_ball=False)
    t_hit = r3(e_x)
    return p, {'t_set': t_set, 't_go': t_go, 'e_w': e_w, 't_hit': t_hit, 'c21': c21}


def pass13(p, T):
    """1 finds 3 coming off the screen (FORK = release)"""
    rel = r3(max(T['c21'] + 1.0, T['e_w'] - 0.55))
    c = p.pass_('O1', 'O3', rel, style='chest', mark='p13', min_hold=1.0)
    p.mark('FORK', rel)
    p.act('O1', {'from': r3(T['c21'] + 0.1), 'to': rel, 'type': 'face', 'face': 'O3'})
    p.act('O3', {'from': r3(c - 0.4), 'to': r3(c + 0.12), 'type': 'catchReady', 'face': 'O1'})
    return rel, c


def read_a():
    p, T = shared('osts2-a', 'Read A: X3 trails over the screen, X4 stays with the screener -> catch and shoot')
    rel, c = pass13(p, T)
    p.screen('O4', 'X3', T['t_set'], r3(rel + 0.5), contact=T['t_hit'], label='offscreen')
    # X3 gets off the screen on the baseline side (behind 4) and chases: late
    e_tr, _ = flow(p, 'X3', r3(T['t_hit'] + 0.45), [(-4.35, 1.05), (-5.0, 1.75), (-5.4, 2.4)], v0=0.0, vmax=3.9, v_end=0.0, acc=5.5,
         dec=5.0, hold_ball=False)
    p.mark('X3_TRAILS', r3(T['t_hit'] + 0.45))
    # X4 stays home with the screener (protects the inside): no help on 3
    p.move('X4', r3(rel + 0.1), [(-3.25, 2.4)], 'adjust', tag='stays with the screener')
    p.act('X4', {'from': r3(rel + 0.1), 'to': r3(rel + 2.4), 'type': 'stance', 'face': 'O4', 'width': 1.0})
    p.act('O3', {'from': r3(c + 0.12), 'to': r3(c + 0.5), 'type': 'face', 'face': 'rim'})
    sh = p.shot('O3', r3(c + 0.55), three=True, make=True)
    # late closeout: X3 only starts to close as the ball leaves 3's hands (arrives after the release)
    flow(p, 'X3', r3(max(e_tr + 0.02, p.marks['shot'] - 0.15)), [(-5.85, 3.3)], v0=0.0, vmax=3.0, v_end=0.0, acc=6.0, dec=6.0, hold_ball=False)
    p.act('X3', {'from': r3(p.marks['shot'] + 0.15), 'to': r3(p.marks['shot'] + 0.9), 'type': 'contest', 'face': 'O3'})
    p.move('O4', r3(rel + 0.6), [(-4.1, 2.75)], 'adjust', tag='stays available, out of the shooter\'s space')
    p.move('X1', r3(rel + 0.2), [(-1.6, 7.55)], 'adjust', tag='with his man')
    p.move('X5', r3(rel + 0.3), [(3.55, 1.7)], 'adjust', tag='weak side, one foot in the paint')
    p.claim(type='open', player='O3', at='shot', min=1.4, says='X3 trails over the screen and X4 stays home: open catch-and-shoot three')
    return PG2.reg2(p, branch='READ_A_SHOOT', end=r3(sh + 1.2), keep=('O3',), kit=KIT, roles=ROLES,
                    taught=[{'x': 'X3', 't0': 0.0, 't1': 30.0, 'why': 'screened: trails the shooter'},
                            {'x': 'X4', 't0': 0.0, 't1': 30.0, 'why': 'stays with the screener'}])


def read_b():
    p, T = shared('osts2-b', 'Read B: X3 and X4 both commit to 3 -> 4 cuts to the rim, extra pass, layup')
    rel, c = pass13(p, T)
    # 4 holds the screen until 3 has used it, then cuts to the rim when X4 leaves him
    t_dive = r3(c + float(os.environ.get('OS_TD', '0.55')))
    p.screen('O4', 'X3', T['t_set'], t_dive, contact=T['t_hit'], label='offscreen')
    flow(p, 'X3', r3(T['t_hit'] + 0.3), [(-4.35, 1.05), (-5.3, 2.05), (-6.45, 3.2)], v0=0.0, vmax=5.0, v_end=0.0, acc=6.5,
         dec=6.0, hold_ball=False)
    # X4 reads the pass and jumps out to 3 (high side): both defenders on the shooter
    e_x4, _ = flow(p, 'X4', r3(rel + 0.08), [(-4.3, 3.7), (-5.5, 4.95)], v0=0.0, vmax=4.8, v_end=0.0, acc=6.5, dec=6.0, hold_ball=False)
    p.mark('BOTH_COMMIT', r3(rel + 0.1))
    p.guard('X4', 'O3', r3(rel + 0.3))
    p.act('X4', {'from': r3(e_x4 - 0.05), 'to': r3(e_x4 + 1.4), 'type': 'contest', 'face': 'O3'})
    p.act('X3', {'from': r3(c + 0.1), 'to': r3(c + 1.4), 'type': 'contest', 'face': 'O3'})
    p.act('O3', {'from': r3(c + 0.12), 'to': r3(c + 0.6), 'type': 'face', 'face': 'O4'})
    fin = (-0.7, 1.4)
    RV, RE, R = (float(os.environ.get(k, d)) for k, d in (('OS_RV', '2.4'), ('OS_RE', '1.8'), ('OS_R', '3.4')))
    e4, v4 = flow(p, 'O4', t_dive, [(-3.4, 1.9), (-2.3, 1.75), (-1.4, 1.6)], v0=0.0, vmax=RV, v_end=RE, acc=6.0, dec=4.0, hold_ball=False, over=0.3)
    p.mark('DIVE', t_dive)
    import math
    tc = next(w[0] for w in p.m['O4'].wp if w[0] > t_dive and math.hypot(w[1] - fin[0], w[2] - fin[1]) <= R)
    tc = r3(max(tc, c + float(os.environ.get('OS2_TC', '1.3'))))
    c4 = p.lead_pass('O3', 'O4', tc, style='bounce', mark='p34', min_hold=0.4)
    p.mark('EXTRA_PASS', p.marks['p34'])
    p.secure_catch = 1
    p.layup('O4', c4, finish=fin, v_gather=float(os.environ.get('OS_VG', '1.8')))
    p.act('O4', {'type': 'face', 'face': 'rim', 'from': r3(c4 + 0.05), 'to': r3(p.marks['layup'])})
    # X5 sees it late from the weak side
    p.move('X5', r3(c4 - 0.1), [(2.3, 1.75), (1.05, 1.7)], 'run', tag='weak-side help: too late')
    p.move('X1', r3(rel + 0.2), [(-1.6, 7.55)], 'adjust', tag='with his man')
    p.claim(type='open', player='O4', at='p34_c', min=1.5, says='X3 and X4 both on 3: the screener is open to the rim')
    return PG2.reg2(p, branch='READ_B_PASS', keep=('O4',), kit=KIT, roles=ROLES,
                    taught=[{'x': 'X4', 't0': 0.0, 't1': 30.0, 'why': 'leaves the screener: jumps out to 3'},
                            {'x': 'X3', 't0': 0.0, 't1': 30.0, 'why': 'screened: chases 3'},
                            {'x': 'X5', 't0': 0.0, 't1': 30.0, 'why': 'weak-side help, late'}])


if __name__ == '__main__':
    read_a()
    read_b()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index2.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items()})
