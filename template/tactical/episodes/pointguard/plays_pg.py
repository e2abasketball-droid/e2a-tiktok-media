#!/usr/bin/env python3
"""E2A BASKETBALL - MASTER YOUR POSITION · EP01 THE POINT GUARD (owner brief 18 Dec 2026 11:38Z). Teaching plays.

Coach frame (learn/lib/playkit.py): sx = metres to the RIGHT of the basket line seen from half court, y = metres from the
baseline, rim (0, 1.575). Attack 1-5, defence X1-X5 (Xn guards On). Number 1 = protagonist (the point guard).

PICK-AND-ROLL FAMILY (one possession, identical start in every read so the edit can compare them from the same framing):
  alignment (owner §9): 1 top with the ball . 2 right corner . 3 left corner . 4 left 45 . 5 high post, ready to screen
  PNR_SHARED: 1 brings the ball over half court with his head up (SCAN), slows down at the top (ORGANIZE) and threatens
  left; 5 steps up and is SET (legal, stationary) on X1's right side before contact; 1 comes back right off 5's shoulder,
  X1 runs into the screen and goes over the top (trailing).
  pg-drop    X5 stays back in a drop protecting the paint (with the roller): 1 attacks the space -> balanced pull-up
  pg-show    X5 steps up to the level of the screen to contain 1: 5 rolls behind him -> pocket bounce pass, catch, layup
  pg-help    X5 steps up again; X3 leaves the WEAK-SIDE corner to tag the roller: 1 skips it to 3 in the corner -> three
             (4 holds his 45-degree spacing for an extra pass)
  pg-under   X1 goes UNDER the screen (concedes the shot) and X5 drops: 1 rises for a pull-up three (BE A THREAT)
  pg-lead    X1 and X5 both jump the ball (they respect the shot): 1 hits 5 on the short roll -> 4 v 3: X4 steps in, 5 finds
             4 on the wing, X3 flies out from the corner, 4 makes the extra pass to 3 -> corner three (MAKE EVERYONE BETTER)
OTHER SITUATIONS
  pg-break     (full court) outlet to 1, 3-on-2 with 2 and 3 filling the wings, 1 draws the top defender -> layup by 3
  pg-iso       1 vs X1 at the top: left hand, crossover to the right hand, hesitation (change of pace), pull-up jumper
  pg-protect   tight pressure by X1 on the right side: 1 shields the ball with his body, retreat dribble, safe outlet to 4
  pg-transdef  (full court, our team in DEFENCE = X ids in our kit) turnover: X1 sprints back first and stops the ball,
               the other four sprint back to the paint (nobody keeps running the other way)
  pg-onball    (our team in DEFENCE) X1 contains the ball handler (lateral slides, cuts off the drive, keeps his distance),
               calls the ball screen ("SCREEN LEFT!"), X5 answers and shows, X1 goes over: coordinated
  python3 tactical/episodes/pointguard/plays_pg.py -> tactical/plays/pg-*.json + pointguard/plays-index.json
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'learn', 'lib'))
from playkit import r3  # noqa: E402
from helpkit import smooth_tracks, toward  # noqa: E402
from fullcourt import FCPlay  # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', 'veer'))
from plays_veer_v2 import flow  # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', 'miami'))
from plays_miami import MiamiPlay  # noqa: E402

PLAYS = os.path.join(HERE, '..', '..', 'plays')
ALL = {}

# ------------------------------------------------------------------------------------------ pick-and-roll family
OFF = {'O1': (0.55, 13.3), 'O2': (6.85, 1.3), 'O3': (-6.85, 1.3), 'O4': (-5.15, 6.85), 'O5': (0.75, 5.35)}
DEFS = {'X1': (0.5, 12.2), 'X2': (5.75, 2.05), 'X3': (-5.3, 2.5), 'X4': (-4.05, 6.15), 'X5': (0.55, 4.4)}
TOPP = (-0.95, 9.4)           # where 1 slows down and organizes (left of the top: the screen sends him right)
S = (-0.2, 8.8)               # 5's ball screen: on X1's right side (1 goes right, over 5's shoulder)
ROLES = {'O1': 'Point guard (protagonist)', 'O2': 'Right corner', 'O3': 'Left corner (weak side)', 'O4': 'Left 45 (spacing)', 'O5': 'Big (ball screen)',
         'X1': 'Guards 1', 'X2': 'Guards 2', 'X3': 'Guards 3 (weak-side corner)', 'X4': 'Guards 4', 'X5': 'Guards 5 (the big)'}
KIT = 'iqfull'


class PGPlay(MiamiPlay):
    def to_dict(self):
        d = super().to_dict()
        for p in d['players']:
            p['role'] = ROLES_NOW.get(p['id'], p['role'])
        d['source'] = 'E2A original teaching play (tactical/episodes/pointguard/plays_pg.py on learn/lib helpkit/playkit); FIBA rules.'
        return d


class FCPG(MiamiPlay, FCPlay):
    """MiamiPlay helpers (screens, lead passes, calls, guard log) on the FIBA full court"""
    def to_dict(self):
        d = super().to_dict()
        for p in d['players']:
            p['role'] = ROLES_NOW.get(p['id'], p['role'])
        d['court'] = 'full'
        d['source'] = 'E2A original teaching play (tactical/episodes/pointguard/plays_pg.py on learn/lib fullcourt/playkit); FIBA full court.'
        return d


ROLES_NOW = dict(ROLES)


def reg(p, end=None, taught=(), branch=None, keep=(), kit=KIT, roles=None):
    global ROLES_NOW
    ROLES_NOW = roles or ROLES
    p.finish(end=end)
    d = p.to_dict()
    d['learnMeta']['taught'] = list(taught)
    # chained flows of the ball handler leave zero-length 'hold' pieces (rounding): drop them and merge contiguous dribbles
    B = []
    for e in d['ball']:
        if e['type'] == 'hold' and e['to'] - e['from'] < 0.005:
            continue
        if B and e['type'] == 'hold' and B[-1]['type'] == 'hold' and B[-1]['player'] == e['player'] and \
                bool(B[-1].get('dribble')) == bool(e.get('dribble')) and abs(B[-1]['to'] - e['from']) < 0.005:
            B[-1]['to'] = e['to']
            continue
        B.append(e)
    d['ball'] = B
    smooth_tracks(d, keep=keep)
    d['v33pivotRate'] = True
    d['v33faceUp'] = True
    d['v33legs'] = True
    d['kitSet'] = kit
    d['pgRoles'] = ROLES_NOW
    if branch:
        d['branch'] = branch
    ALL[p.pid] = {'title': p.title, 'duration': d.get('duration', p.END), 'marks': p.marks, 'calls': p.calls, 'screens': p.screens,
                  'court': d.get('court', 'half')}
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


def pnr_shared(pid, title):
    """1 brings the ball up (scan), organizes at the top, threatens left; 5 sets the ball screen. Returns (p, t_set)."""
    p = PGPlay(pid, title)
    p.start(dict(OFF), dict(DEFS), ball='O1')
    # SCAN: over half court with his head up, decelerating into the top (one continuous run, no stop-and-go)
    e1, v1 = flow(p, 'O1', 0.0, [(0.1, 11.6), (-0.6, 10.1), TOPP], v0=2.2, vmax=2.6, v_end=0.7, acc=3.0, dec=2.2)
    p.mark('SCAN', 0.0)
    p.mark('TOP', e1)
    # ORGANIZE: slow, ball alive, a small step left (threatens left before using the screen)
    e2, _ = flow(p, 'O1', e1, [(-1.35, 9.55)], v0=v1, vmax=0.9, v_end=0.0, acc=2.0, dec=2.0)
    p.mark('ORGANIZE', e1)
    p.mark('THREAT_LEFT', r3(e2 - 0.3))
    # X1 picks him up and backs into his stance, between 1 and the rim
    flow(p, 'X1', 0.1, [(0.0, 10.8), (-0.85, 8.5), (-1.15, 8.6)], v0=1.8, vmax=2.4, v_end=0.0, acc=3.0, dec=2.6, hold_ball=False)
    p.act('X1', {'from': r3(e1 - 0.2), 'to': r3(e2 + 0.6), 'type': 'stance', 'face': 'O1', 'width': 1.05, 'dip': 0.12})
    # off the ball: small purposeful adjustments (no statues)
    p.move('O4', 0.5, [(-5.35, 7.25)], 'adjust', tag='lifts to keep the 45 spacing')
    p.move('X4', 0.8, [(-3.95, 6.35)], 'adjust', tag='one pass away, half a step to the ball')
    p.move('O2', 1.2, [(6.8, 1.2)], 'adjust', tag='corner, ready')
    p.move('O3', 1.0, [(-6.85, 1.15)], 'adjust', tag='weak-side corner, ready')
    p.move('X3', 1.3, [(-4.95, 2.65)], 'adjust', tag='weak side: sinks toward the paint (help position)')
    p.move('X2', 1.3, [(5.55, 2.2)], 'adjust', tag='strong side, closer to his man')
    # 5 steps up from the high post and is SET before 1 comes back right (legal, stationary)
    e5, _ = flow(p, 'O5', 1.0, [(0.55, 6.7), (0.05, 8.1), S], v0=0.0, vmax=3.2, v_end=0.0, acc=4.5, dec=4.2, hold_ball=False)
    t_set = r3(e5 + 0.05)
    p.mark('SCREEN_SET', t_set)
    flow(p, 'X5', 1.15, [(0.35, 5.6), (0.15, 6.75)], v0=0.0, vmax=2.6, v_end=0.0, acc=4.0, dec=4.0, hold_ball=False)
    if t_set > e2 + 0.02:     # keeps his dribble ALIVE in place until the screen is set (no pick-up: no double dribble)
        p.ball.append({'type': 'hold', 'player': 'O1', 'from': r3(p.tb), 'to': t_set, 'dribble': True})
        p.dribbles.append(('O1', r3(p.tb), t_set))
        p.tb = t_set
        p.m['O1'].hold(t_set)
    return p, max(e2, t_set)


def over_the_top(p, t0):
    """1 comes back right over 5's shoulder; X1 runs into the screen (contact) and goes over the top: trailing.
    Returns (t_corner, v_corner, t_hit)."""
    t_c, v = flow(p, 'O1', t0, [(-0.75, 9.85), (0.35, 9.85), (1.35, 9.25)], v0=0.0, vmax=3.9, v_end=3.4, acc=6.0, dec=4.5)
    p.mark('USE_SCREEN', t0)
    p.mark('TURN_CORNER', t_c)
    e, _ = flow(p, 'X1', r3(t0 + 0.12), [(-0.85, 8.85)], v0=0.0, vmax=2.6, v_end=0.0, acc=6.0, dec=7.0, hold_ball=False)
    t_hit = r3(e)
    p.screen('O5', 'X1', p.marks['SCREEN_SET'], r3(t_hit + 0.35), contact=t_hit, label='ballscreen')
    flow(p, 'X1', r3(t_hit + 0.3), [(-0.75, 9.55), (0.25, 10.2), (1.2, 9.9)], v0=0.0, vmax=4.6, v_end=3.0, acc=6.0, dec=5.0, hold_ball=False)
    p.mark('X1_TRAILS', r3(t_hit + 0.3))
    return t_c, v, t_hit


def drop():
    p, t0 = pnr_shared('pg-drop', 'PnR read A: the big stays back in a drop -> attack the space, balanced pull-up')
    t_c, v, t_hit = over_the_top(p, t0)
    # X5 in a drop: retreats with the roller, protects the paint
    p.move('X5', r3(t0 + 0.2), [(0.75, 5.7)], 'shuffle', tag='drop: protects the paint')
    t_roll = r3(t_hit + 0.4)
    flow(p, 'O5', t_roll, [(0.0, 7.6), (-0.2, 5.4), (-0.45, 3.7)], v0=0.0, vmax=4.2, v_end=0.0, acc=6.0, dec=4.0, hold_ball=False)
    p.mark('ROLL', t_roll)
    p.move('X5', r3(t_roll + 0.2), [(0.65, 4.6)], 'shuffle', tag='stays between the roller and the rim')
    # 1 attacks the open space downhill, then a two-foot stop and a pull-up jumper (inside the arc, ~5.6 m)
    e, _ = flow(p, 'O1', t_c, [(2.05, 8.35), (2.35, 7.35)], v0=v, vmax=3.8, v_end=0.0, acc=5.0, dec=5.5)
    p.mark('SPACE', t_c)
    p.act('O1', {'from': r3(e - 0.12), 'to': r3(e + 0.1), 'type': 'gather', 'face': 'rim'})
    p.shot('O1', r3(e + 0.12), make=True, three=False)
    flow(p, 'X1', r3(p.m['X1'].t), [(2.0, 8.55)], v0=3.0, vmax=3.6, v_end=0.0, acc=5.0, dec=6.0, hold_ball=False)
    p.move('X2', r3(t_c + 0.3), [(5.45, 2.4)], 'adjust', tag='stays home')
    p.move('X3', r3(t_c + 0.3), [(-4.6, 2.75)], 'adjust', tag='weak side: in the gap')
    p.claim(type='open', player='O1', at='shot', min=1.3, says='the big stays back: the space between the screen and the drop is open')
    return reg(p, branch='BIG_DROPS', keep=('O1',),
               taught=[{'x': 'X1', 't0': 0.0, 't1': 30.0, 'why': 'screened: trails over the top'},
                       {'x': 'X5', 't0': 0.0, 't1': 30.0, 'why': 'drop coverage: stays back with the roller'}])


def step_up(pid, title, roll_stop=False):
    p, t0 = pnr_shared(pid, title)
    t_c, v, t_hit = over_the_top(p, t0)
    # X5 steps up to the level of the screen and meets 1 at the turn (contain)
    e_up, _ = flow(p, 'X5', r3(t0 + 0.05), [(0.7, 7.95), (1.3, 8.2)], v0=0.0, vmax=3.4, v_end=0.0, acc=6.0, dec=6.0, hold_ball=False)
    p.mark('BIG_STEPS_UP', r3(t0 + 0.05))
    p.act('X5', {'from': r3(e_up - 0.05), 'to': r3(e_up + 1.1), 'type': 'stance', 'face': 'O1', 'width': 1.1, 'dip': 0.1})
    p.guard('X5', 'O1', e_up)
    # 1 slows on the turn, keeps the dribble alive, eyes on the roller
    e_slow, _ = flow(p, 'O1', t_c, [(2.25, 8.95), (2.6, 8.55)], v0=v, vmax=2.6, v_end=0.0, acc=4.0, dec=4.5)
    t_roll = r3(t_hit + 0.35)
    if roll_stop:
        flow(p, 'O5', t_roll, [(0.15, 7.55), (0.45, 5.6), (0.55, 4.45)], v0=0.0, vmax=4.4, v_end=0.0, acc=6.0, dec=4.5, hold_ball=False)
    else:
        flow(p, 'O5', t_roll, [(0.15, 7.55), (0.5, 5.5), (0.6, 3.6), (0.5, 2.4)], v0=0.0, vmax=4.0, v_end=2.6, acc=6.0, dec=4.0, hold_ball=False, over=0.3)
    p.mark('ROLL', t_roll)
    # X1 over the top and back in front of 1
    e_x1, _ = flow(p, 'X1', r3(p.m['X1'].t), [(2.15, 9.45), (2.2, 9.25)], v0=3.0, vmax=3.2, v_end=0.0, acc=5.0, dec=5.0, hold_ball=False)
    p.act('X1', {'from': r3(e_x1), 'to': r3(e_x1 + 1.2), 'type': 'stance', 'face': 'O1', 'width': 1.0})
    p.guard('X1', 'O1', e_x1)
    return p, e_slow, t_roll, e_up


def show():
    p, e_slow, t_roll, e_up = step_up('pg-show', 'PnR read B: the big steps up -> pocket pass to the roller')
    fin = (0.45, 1.45)
    tc = next(w[0] for w in p.m['O5'].wp if w[0] > t_roll and math.hypot(w[1] - fin[0], w[2] - fin[1]) <= 2.6)
    c = p.lead_pass('O1', 'O5', tc, style='bounce', mark='pocket')
    p.mark('POCKET_PASS', p.marks['pocket'])
    p.secure_catch = 0
    p.layup('O5', c, finish=fin, v_gather=2.6)
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.05), 'to': r3(p.marks['layup'])})
    p.move('X3', r3(t_roll + 0.4), [(-5.2, 2.5)], 'adjust', tag='stays home on the corner shooter')
    p.move('X2', r3(t_roll + 0.4), [(5.6, 2.15)], 'adjust', tag='stays home')
    p.move('X5', r3(p.marks['pocket'] + 0.15), [(1.0, 5.4)], 'run', tag='turns and chases the roller: too late')
    p.claim(type='open', player='O5', at='pocket_c', min=1.5, says='the big stepped up: the roller is open behind him')
    return reg(p, branch='BIG_STEPS_UP', keep=('O5',),
               taught=[{'x': 'X5', 't0': 0.0, 't1': 30.0, 'why': 'steps up to contain the ball: leaves the roller'},
                       {'x': 'X1', 't0': 0.0, 't1': 30.0, 'why': 'screened: trails over the top'}])


def help_():
    p, e_slow, t_roll, e_up = step_up('pg-help', 'PnR read C: weak-side help on the roller -> find the open shooter', roll_stop=True)
    t_tag = r3(t_roll + 0.3)
    e_tag, _ = flow(p, 'X3', t_tag, [(-3.4, 3.2), (-0.65, 4.0)], v0=0.0, vmax=5.0, v_end=0.0, acc=7.0, dec=7.0, hold_ball=False)
    p.mark('WEAK_SIDE_HELP', t_tag)
    p.call(r3(t_tag + 0.1), 'X3', 'BALL!')
    p.guard('X3', 'O5', r3(t_tag + 0.4))
    p.act('X3', {'from': r3(e_tag - 0.05), 'to': r3(e_tag + 0.6), 'type': 'stance', 'face': 'O5', 'width': 1.1})
    # 4 holds his 45 spacing (ready for the extra pass), X4 sinks half a step toward the lane
    p.move('O4', r3(t_tag), [(-5.5, 7.0)], 'adjust', tag='holds the 45: extra-pass option')
    p.move('X4', r3(t_tag + 0.2), [(-3.55, 5.75)], 'adjust', tag='sinks half a step (gap)')
    rel = r3(max(e_tag + 0.05, e_slow + 0.3))
    c = p.pass_('O1', 'O3', rel, style='overhead', arc=3.4, mark='skip')
    p.mark('SKIP_PASS', rel)
    p.mark('CORNER_CATCH', c)
    p.move('X3', r3(rel + 0.22), [toward((-0.65, 4.0), (-6.85, 1.15), 4.6)], 'sprint', vmax=5.4, tag='closeout: too late')
    p.guard('X3', 'O3', r3(rel + 0.22))
    p.act('O3', {'from': r3(c - 0.3), 'to': r3(c + 0.5), 'type': 'catchReady', 'face': 'O1'})
    p.shot('O3', r3(c + 0.5), three=True, make=True)
    p.move('X2', r3(t_roll + 0.4), [(5.6, 2.15)], 'adjust', tag='stays home')
    p.move('X5', r3(rel + 0.2), [(0.85, 6.1)], 'run', tag='recovers toward the paint')
    p.claim(type='open', player='O3', at='shot', min=2.5, says='the weak-side corner defender helped on the roller: open corner three')
    return reg(p, branch='HELP_COMMITS',
               taught=[{'x': 'X3', 't0': r3(t_tag), 't1': 30.0, 'why': 'helps on the roller from the weak-side corner'},
                       {'x': 'X5', 't0': 0.0, 't1': 30.0, 'why': 'steps up to contain the ball'},
                       {'x': 'X1', 't0': 0.0, 't1': 30.0, 'why': 'screened: trails over the top'}])


def under():
    p, t0 = pnr_shared('pg-under', 'Be a threat: X1 goes under the screen -> pull-up three')
    # 1 comes over the screen and stops behind the arc
    t_c, v = flow(p, 'O1', t0, [(-0.75, 9.85), (0.1, 10.0), (0.55, 9.75)], v0=0.0, vmax=3.4, v_end=0.0, acc=6.0, dec=5.5)
    p.mark('USE_SCREEN', t0)
    p.screen('O5', 'X1', p.marks['SCREEN_SET'], r3(t0 + 0.95), contact=None, hit=False, label='ballscreen')
    # X1 goes UNDER (between the screener and the rim) and is late
    flow(p, 'X1', r3(t0 + 0.15), [(-0.75, 8.0), (0.1, 7.75), (0.7, 8.35)], v0=0.0, vmax=3.4, v_end=0.0, acc=5.0, dec=5.0, hold_ball=False)
    p.mark('UNDER', r3(t0 + 0.15))
    p.move('X5', r3(t0 + 0.2), [(0.55, 6.05)], 'shuffle', tag='drop')
    p.move('O5', r3(t0 + 1.0), [(0.25, 7.6)], 'jog', tag='short roll / space')
    p.act('O1', {'from': r3(t_c - 0.12), 'to': r3(t_c + 0.1), 'type': 'gather', 'face': 'rim'})
    p.shot('O1', r3(t_c + 0.14), make=True, three=True)
    p.claim(type='open', player='O1', at='shot', min=1.4, says='X1 went under the screen: the pull-up three is open')
    return reg(p, branch='UNDER_THREE', keep=('O1',),
               taught=[{'x': 'X1', 't0': 0.0, 't1': 30.0, 'why': 'goes under the screen (concedes the shot)'},
                       {'x': 'X5', 't0': 0.0, 't1': 30.0, 'why': 'drop'}])


def lead():
    p, t0 = pnr_shared('pg-lead', 'Make everyone better: two on the ball -> short roll -> 4 v 3 -> extra pass -> corner three')
    t_c, v, t_hit = over_the_top(p, t0)
    # X5 jumps out high: two defenders on the ball (they respect the shot)
    e_up, _ = flow(p, 'X5', r3(t0 + 0.0), [(0.85, 8.3), (1.75, 8.75)], v0=0.0, vmax=3.8, v_end=0.0, acc=6.5, dec=6.0, hold_ball=False)
    p.mark('TWO_ON_BALL', e_up)
    p.act('O1', {'from': r3(t_c - 0.35), 'to': r3(t_c + 0.9), 'type': 'face', 'face': 'rim'})
    p.act('X5', {'from': r3(e_up - 0.05), 'to': r3(e_up + 1.0), 'type': 'blitz', 'face': 'O1'})
    e_slow, _ = flow(p, 'O1', t_c, [(1.95, 9.55), (2.35, 9.65)], v0=v, vmax=2.4, v_end=0.0, acc=4.0, dec=4.5)
    e_x1, _ = flow(p, 'X1', r3(p.m['X1'].t), [(2.3, 10.45)], v0=3.0, vmax=3.4, v_end=0.0, acc=5.0, dec=5.5, hold_ball=False)
    p.act('X1', {'from': r3(e_x1), 'to': r3(e_x1 + 0.9), 'type': 'blitz', 'face': 'O1'})
    # 5 short roll into the space behind the two defenders
    t_roll = r3(t_hit + 0.35)
    e_r, _ = flow(p, 'O5', t_roll, [(0.15, 7.6), (0.15, 6.35)], v0=0.0, vmax=3.6, v_end=0.0, acc=6.0, dec=5.0, hold_ball=False)
    p.mark('SHORT_ROLL', t_roll)
    c1 = p.pass_('O1', 'O5', r3(max(e_slow + 0.1, e_r - 0.2)), style='chest', mark='p1')
    p.mark('FIRST_ADVANTAGE', p.marks['p1'])
    # 4 v 3: X4 steps in from the 45 to stop 5 at the free-throw line
    e4, _ = flow(p, 'X4', r3(p.marks['p1'] + 0.15), [(-2.4, 5.9), (-1.05, 5.95)], v0=0.0, vmax=4.6, v_end=0.0, acc=6.5, dec=6.5, hold_ball=False)
    p.guard('X4', 'O5', e4)
    p.act('O5', {'from': r3(c1 - 0.25), 'to': r3(c1 + 0.1), 'type': 'catchReady', 'face': 'O1'})
    p.act('O5', {'from': r3(c1 + 0.12), 'to': r3(c1 + 0.55), 'type': 'face', 'face': 'O4'})   # catches and faces up
    c2 = p.pass_('O5', 'O4', r3(c1 + 0.55), style='chest', mark='p2')
    # X3 flies out of the corner to 4
    t_x3 = r3(p.marks['p2'] + 0.12)
    flow(p, 'X3', t_x3, [(-4.6, 4.2), (-4.9, 6.1)], v0=0.0, vmax=5.4, v_end=0.0, acc=7.0, dec=6.0, hold_ball=False)
    p.guard('X3', 'O4', r3(t_x3 + 0.6))
    p.act('O4', {'from': r3(c2 - 0.3), 'to': r3(c2 + 0.3), 'type': 'catchReady', 'face': 'O5'})
    c3 = p.pass_('O4', 'O3', r3(c2 + 0.42), style='chest', mark='p3', min_hold=0.4)
    p.mark('EXTRA_PASS', p.marks['p3'])
    p.act('O3', {'from': r3(c3 - 0.3), 'to': r3(c3 + 0.5), 'type': 'catchReady', 'face': 'O4'})
    p.move('X3', r3(p.marks['p3'] + 0.2), [(-5.95, 2.4)], 'sprint', vmax=5.0, tag='late recovery')
    p.guard('X3', 'O3', r3(p.marks['p3'] + 0.2))
    p.move('X4', r3(p.marks['p2'] + 0.3), [(-3.0, 5.4)], 'run', tag='rotates')
    p.move('X5', r3(c1 + 0.1), [(0.9, 6.9)], 'run', tag='recovers to the paint')
    p.move('X1', r3(c1 + 0.2), [(1.3, 9.2)], 'jog', tag='back to the ball side')
    p.move('O1', r3(c1 + 0.3), [(2.6, 9.4)], 'adjust', tag='spaces, reads')
    sh = p.shot('O3', r3(c3 + 0.48), three=True, make=True)
    for o, dl in (('O3', 0.5), ('O1', 0.7), ('O4', 0.75), ('O5', 0.9)):
        p.act(o, {'from': r3(sh + dl - 0.2), 'to': r3(sh + dl + 1.1), 'type': 'celebrate'})
    p.mark('CELEBRATE', r3(sh + 0.3))
    p.claim(type='open', player='O3', at='shot', min=2.0, says='two on the ball, X4 stepped in, X3 flew out: the corner is open after the extra pass')
    return reg(p, branch='MAKE_EVERYONE_BETTER', end=r3(sh + 2.0),
               taught=[{'x': 'X1', 't0': 0.0, 't1': 30.0, 'why': 'blitz with X5'}, {'x': 'X5', 't0': 0.0, 't1': 30.0, 'why': 'blitz'},
                       {'x': 'X4', 't0': 0.0, 't1': 30.0, 'why': 'steps in on the short roll'},
                       {'x': 'X3', 't0': 0.0, 't1': 30.0, 'why': 'flies out to the wing, late to the corner'}])


# ------------------------------------------------------------------------------------------ transition 3-on-2 (full court)
def brk():
    off = {'O1': (-2.6, 19.6), 'O2': (5.4, 18.3), 'O3': (-5.6, 17.9), 'O4': (-3.6, 24.2), 'O5': (2.2, 24.8)}
    dfs = {'X1': (-0.6, 11.4), 'X2': (0.4, 6.4), 'X3': (-3.4, 21.6), 'X4': (2.5, 22.6), 'X5': (0.5, 25.4)}
    p = FCPG('pg-break', 'Push when you have numbers: outlet to 1, 3-on-2, draw the top defender, layup')
    p.start(off, dfs, ball='O4')
    c0 = p.pass_('O4', 'O1', 0.15, style='chest', mark='outlet')
    p.mark('OUTLET', 0.15)
    p.act('O1', {'from': 0.0, 'to': r3(c0 + 0.1), 'type': 'catchReady', 'face': 'O4'})
    # 1 pushes up the middle (live dribble), wings sprint wide, then cut to the rim
    e1, v1 = flow(p, 'O1', r3(c0 + 0.1), [(-1.6, 17.2), (-0.4, 13.0), (0.0, 9.6), (-0.1, 8.6)], v0=0.0, vmax=5.6, v_end=1.2, acc=4.5, dec=4.6)
    p.mark('PUSH', r3(c0 + 0.1))
    flow(p, 'O2', 1.5, [(5.6, 14.5), (5.2, 8.0), (3.9, 4.6), (2.4, 2.7)], v0=1.0, vmax=6.0, v_end=1.5, acc=4.5, dec=4.0, hold_ball=False)
    t3, _ = flow(p, 'O3', 1.8, [(-5.8, 14.0), (-5.25, 8.0), (-4.0, 5.0), (-2.9, 3.6)], v0=1.0, vmax=5.6, v_end=2.6, acc=4.5, dec=3.0, hold_ball=False, over=0.2)
    # tandem defence: X1 (top) stops the ball at the free-throw line extended; X2 (bottom) takes the first pass side
    flow(p, 'X1', 0.4, [(-0.4, 10.0), (-0.15, 7.6)], v0=0.0, vmax=3.0, v_end=0.0, acc=4.0, dec=4.0, hold_ball=False)
    p.guard('X1', 'O1', 0.4)
    p.act('X1', {'from': r3(e1 - 0.6), 'to': r3(e1 + 1.0), 'type': 'stance', 'face': 'O1', 'width': 1.1})
    flow(p, 'X2', 1.4, [(0.9, 4.6), (1.6, 3.2)], v0=0.0, vmax=2.6, v_end=0.0, acc=4.0, dec=4.0, hold_ball=False)
    p.guard('X2', 'O2', 1.4)
    # trailers: everybody runs back
    p.move('O4', r3(c0 + 0.3), [(-3.0, 15.0), (-2.6, 11.0)], 'run', tag='trails the break')
    p.move('O5', 0.5, [(1.5, 18.0), (0.8, 13.2)], 'run', tag='trails the break')
    p.move('X3', 0.9, [(-2.6, 17.0), (-1.6, 12.6)], 'run', tag='sprints back (a real 3 v 2: trails ~4 m behind the ball)')
    p.move('X4', 0.9, [(3.2, 17.5), (2.4, 13.4)], 'run', tag='sprints back (trails)')
    p.move('X5', 1.0, [(-0.7, 20.0), (-0.9, 15.6)], 'run', tag='sprints back (trails)')
    # 1 draws X1, then the pass to the open wing (3) on the left: X2 is committed to 2's side
    tc = next(w[0] for w in p.m['O3'].wp if w[2] <= 4.3)
    c = p.lead_pass('O1', 'O3', tc, style='chest', mark='kick')
    p.mark('DRAW_AND_KICK', p.marks['kick'])
    p.secure_catch = 0
    p.layup('O3', c, finish=(-0.7, 1.45), v_gather=2.6)
    p.move('X2', r3(p.marks['kick'] + 0.2), [(0.25, 2.4)], 'run', tag='slides over: too late')
    p.claim(type='open', player='O3', at='kick_c', min=1.6, says='3 on 2: X1 stops the ball, X2 takes 2, 3 is open')
    return reg(p, branch='PUSH', keep=('O3',), roles={**ROLES, 'O2': 'Right wing (fills the lane)', 'O3': 'Left wing (fills the lane)', 'O4': 'Rebounder (outlet)',
                                                       'O5': 'Trailer', 'X1': 'Top defender (tandem)', 'X2': 'Bottom defender (tandem)'},
               taught=[{'x': k, 't0': 0.0, 't1': 30.0, 'why': 'transition'} for k in ('X1', 'X2', 'X3', 'X4', 'X5')])


# ------------------------------------------------------------------------------------------ skills: 1 v X1 at the top
def iso():
    off = {'O1': (0.3, 9.9), 'O2': (6.85, 1.3), 'O3': (-6.85, 1.3), 'O4': (-5.15, 6.9), 'O5': (5.15, 6.9)}
    dfs = {'X1': (0.35, 8.85), 'X2': (5.75, 2.05), 'X3': (-5.2, 2.4), 'X4': (-3.9, 5.9), 'X5': (3.95, 5.9)}
    p = PGPlay('pg-iso', 'Skills: both hands, change of pace (hesitation), pull-up')
    p.start(off, dfs, ball='O1')
    # LEFT HAND: attacks left (X1 on his right shoulder)
    e1, v1 = flow(p, 'O1', 0.0, [(-0.8, 9.7), (-1.7, 9.3)], v0=1.2, vmax=3.2, v_end=0.4, acc=4.0, dec=5.0)
    p.mark('LEFT_HAND', 0.0)
    flow(p, 'X1', 0.12, [(-0.65, 8.7), (-1.5, 8.35)], v0=1.0, vmax=3.0, v_end=0.0, acc=4.5, dec=5.0, hold_ball=False)
    # CROSSOVER to the right hand: change of direction
    e2, v2 = flow(p, 'O1', e1, [(-1.15, 9.15), (0.0, 9.05)], v0=v1, vmax=3.6, v_end=1.0, acc=5.5, dec=4.0)
    p.mark('CROSSOVER', e1)
    flow(p, 'X1', r3(e1 + 0.18), [(-0.6, 8.1), (0.3, 8.05)], v0=0.0, vmax=3.2, v_end=0.4, acc=5.0, dec=5.0, hold_ball=False)
    # HESITATION: nearly stops (X1 stops and rises), then bursts past his right hip
    e3, v3 = flow(p, 'O1', e2, [(0.35, 8.95)], v0=v2, vmax=1.0, v_end=0.4, acc=3.0, dec=6.0)
    p.mark('HESITATION', e2)
    flow(p, 'X1', r3(p.m['X1'].t), [(0.55, 8.0)], v0=0.4, vmax=0.8, v_end=0.0, acc=3.0, dec=4.0, hold_ball=False)
    p.act('X1', {'from': r3(e2 - 0.1), 'to': r3(e3 + 0.25), 'type': 'stance', 'face': 'O1', 'width': 0.95, 'dip': 0.0})
    e4, v4 = flow(p, 'O1', e3, [(1.3, 8.35), (1.9, 7.2), (2.0, 6.55)], v0=v3, vmax=5.0, v_end=0.0, acc=7.5, dec=6.5)
    p.mark('BURST', e3)
    flow(p, 'X1', r3(max(e3 + 0.22, p.m['X1'].t)), [(1.2, 7.8), (1.3, 7.75)], v0=0.0, vmax=4.4, v_end=0.0, acc=6.0, dec=6.0, hold_ball=False)
    p.act('O1', {'from': r3(e4 - 0.12), 'to': r3(e4 + 0.1), 'type': 'gather', 'face': 'rim'})
    p.shot('O1', r3(e4 + 0.12), make=True, three=False)
    p.mark('PULL_UP', r3(e4 + 0.12))
    p.move('X5', r3(e3 + 0.3), [(3.0, 5.2)], 'shuffle', tag='helps half a step, stays with 5')
    p.move('X4', r3(e3 + 0.3), [(-3.4, 5.4)], 'adjust', tag='gap')
    p.move('O4', 0.6, [(-5.4, 7.3)], 'adjust', tag='spacing')
    p.move('O5', 0.8, [(5.4, 7.2)], 'adjust', tag='spacing')
    p.claim(type='open', player='O1', at='PULL_UP', min=1.0, says='the hesitation froze X1: balanced pull-up')
    return reg(p, branch='SKILLS', keep=('O1', 'X1'),
               taught=[{'x': 'X1', 't0': 0.0, 't1': 30.0, 'why': 'on-ball defender beaten by the change of pace'}],
               roles={**ROLES, 'O5': 'Right 45 (spacing)'})


def protect():
    off = {'O1': (4.7, 9.0), 'O2': (6.85, 1.3), 'O3': (-6.85, 1.3), 'O4': (-4.6, 7.8), 'O5': (2.6, 3.4)}
    dfs = {'X1': (4.25, 8.25), 'X2': (5.8, 2.1), 'X3': (-5.2, 2.4), 'X4': (-3.5, 6.9), 'X5': (1.9, 2.9)}
    p = PGPlay('pg-protect', 'Skills: ball security under real pressure, safe outlet')
    p.start(off, dfs, ball='O1')
    # X1 crowds him (pressure, hands active), 1 turns his shoulder into him and retreats with the far hand
    flow(p, 'X1', 0.0, [(4.4, 8.5), (4.3, 9.1), (4.0, 9.65)], v0=0.6, vmax=1.9, v_end=0.0, acc=4.0, dec=4.0, hold_ball=False)
    p.act('X1', {'from': 0.0, 'to': 2.2, 'type': 'stance', 'face': 'O1', 'width': 1.1, 'dip': 0.05})
    e1, _ = flow(p, 'O1', 0.1, [(5.0, 9.6), (4.7, 10.55)], v0=0.0, vmax=1.9, v_end=0.0, acc=4.0, dec=4.0)
    p.mark('PRESSURE', 0.0)
    p.mark('RETREAT', 0.1)
    # 4 comes to the top as the safe outlet; X4 trails him
    e4, _ = flow(p, 'O4', 0.3, [(-2.6, 8.9), (-0.6, 9.75)], v0=0.0, vmax=3.6, v_end=0.0, acc=5.0, dec=5.0, hold_ball=False)
    flow(p, 'X4', 0.55, [(-2.2, 8.0), (-0.55, 8.75)], v0=0.0, vmax=3.4, v_end=0.0, acc=5.0, dec=5.0, hold_ball=False)
    c = p.pass_('O1', 'O4', r3(max(e1, e4) + 0.1), style='chest', mark='outlet')
    p.mark('SAFE_OUTLET', p.marks['outlet'])
    p.act('O4', {'from': r3(c - 0.3), 'to': r3(c + 0.4), 'type': 'catchReady', 'face': 'O1'})
    p.move('O5', 0.8, [(2.3, 4.6)], 'adjust', tag='flashes as a second option')
    p.claim(type='open', player='O4', at='outlet_c', min=1.0, says='safe outlet away from the pressure')
    return reg(p, branch='BALL_SECURITY', taught=[{'x': 'X1', 't0': 0.0, 't1': 30.0, 'why': 'ball pressure'}],
               roles={**ROLES, 'O5': 'Big (low post)', 'O4': 'Left wing (outlet)'})


# ------------------------------------------------------------------------------------------ our team on DEFENCE (X ids, our kit)
DROLES = {'X1': 'Our point guard (protagonist, defence)', 'X2': 'Our 2', 'X3': 'Our 3', 'X4': 'Our 4', 'X5': 'Our big',
          'O1': 'Opponent ball handler', 'O2': 'Opponent', 'O3': 'Opponent', 'O4': 'Opponent', 'O5': 'Opponent big'}


def transdef():
    off = {'O1': (2.6, 19.3), 'O2': (5.0, 21.5), 'O3': (-4.4, 21.0), 'O4': (-1.4, 23.6), 'O5': (1.8, 24.7)}
    dfs = {'X1': (0.9, 18.4), 'X2': (5.6, 23.4), 'X3': (-5.2, 23.9), 'X4': (-2.6, 21.8), 'X5': (0.6, 25.6)}
    p = FCPG('pg-transdef', 'Defense: turnover -> 1 sprints back first, stops the ball, team organized in transition')
    p.start(off, dfs, ball='O1')
    p.mark('TURNOVER', 0.0)
    # the opponent pushes immediately
    e1, v1 = flow(p, 'O1', 0.2, [(2.0, 16.0), (1.2, 12.4), (0.6, 10.9)], v0=0.5, vmax=5.2, v_end=0.0, acc=4.0, dec=4.2)
    # X1 reacts FIRST: sprints back ahead of the ball, turns and stops it at the top
    e_x1, _ = flow(p, 'X1', 0.12, [(0.6, 15.0), (0.4, 11.4), (0.45, 9.85)], v0=0.0, vmax=6.6, v_end=0.0, acc=7.0, dec=6.0, hold_ball=False)
    p.mark('SPRINT_BACK', 0.12)
    p.act('X1', {'from': r3(e_x1 - 0.25), 'to': r3(e_x1 + 1.5), 'type': 'stance', 'face': 'O1', 'width': 1.1, 'dip': 0.1})
    p.guard('X1', 'O1', e_x1)
    p.mark('STOP_THE_BALL', e_x1)
    p.call(r3(e_x1 - 0.4), 'X1', 'BALL! GET BACK!')
    # the other four sprint back to the paint / their men (nobody keeps running the other way)
    for x, pts, t0 in (('X5', [(-0.9, 16.0), (-0.6, 4.0)], 0.3), ('X4', [(-2.2, 15.0), (-2.4, 6.0)], 0.25),
                       ('X2', [(4.4, 15.5), (3.4, 6.2)], 0.3), ('X3', [(-4.2, 15.5), (-3.4, 5.4)], 0.35)):
        p.move(x, t0, pts, 'run', vmax=6.0, tag='sprints back')
    for o, pts, t0 in (('O2', [(5.4, 14.0), (5.6, 8.4)], 0.3), ('O3', [(-5.0, 14.0), (-5.2, 7.6)], 0.35),
                       ('O4', [(-1.6, 15.0), (-2.2, 9.0)], 0.5), ('O5', [(1.8, 17.0), (1.4, 12.0)], 0.6)):
        p.move(o, t0, pts, 'run', tag='fills the break')
    p.hold_to(r3(e1 + 0.3))
    c = p.pass_('O1', 'O2', r3(e1 + 0.5), style='chest', mark='reverse')
    p.mark('BALL_STOPPED', r3(e1 + 0.5))
    p.move('X1', r3(p.marks['reverse'] + 0.2), [(1.6, 9.6)], 'shuffle', tag='jumps to the ball')
    p.move('X2', r3(p.marks['reverse'] + 0.1), [(4.8, 7.6)], 'closeout', tag='closes out')
    return reg(p, branch='TRANSITION_DEFENSE', kit=KIT + 'Swap', roles=DROLES,
               taught=[{'x': k, 't0': 0.0, 't1': 30.0, 'why': 'transition defence'} for k in ('X1', 'X2', 'X3', 'X4', 'X5')])


def onball():
    off = {'O1': (0.1, 9.6), 'O2': (5.3, 6.9), 'O3': (-6.85, 1.3), 'O4': (-5.2, 6.8), 'O5': (-1.6, 3.4)}
    dfs = {'X1': (0.1, 8.45), 'X2': (4.4, 6.3), 'X3': (-5.2, 2.6), 'X4': (-4.0, 6.0), 'X5': (-1.0, 2.8)}
    p = PGPlay('pg-onball', 'Defense: contain the ball, communicate the screen, team reacts together')
    p.start(off, dfs, ball='O1')
    # the ball handler probes right: X1 slides and cuts it off (balanced, keeps ~1 m)
    e1, v1 = flow(p, 'O1', 0.2, [(0.9, 9.5), (2.0, 8.85)], v0=0.0, vmax=3.4, v_end=0.0, acc=5.0, dec=5.0)
    p.mark('DRIVE_RIGHT', 0.2)
    flow(p, 'X1', 0.32, [(0.85, 8.2), (1.85, 7.85)], v0=0.0, vmax=3.4, v_end=0.0, acc=5.5, dec=5.5, hold_ball=False)
    p.act('X1', {'from': 0.0, 'to': 4.2, 'type': 'stance', 'face': 'O1', 'width': 1.15, 'dip': 0.12})
    p.mark('CONTAIN', r3(e1))
    p.act('O1', {'from': 0.2, 'to': 3.3, 'type': 'face', 'face': 'rim'})   # retreat dribble: chest to the rim
    # he retreats left; X1 gives a step back, still in front
    e2, _ = flow(p, 'O1', r3(e1 + 0.1), [(1.1, 9.5), (0.2, 9.8)], v0=0.0, vmax=1.9, v_end=0.0, acc=4.0, dec=4.0)
    flow(p, 'X1', r3(e1 + 0.25), [(0.95, 8.6), (0.25, 8.75)], v0=0.0, vmax=2.6, v_end=0.0, acc=4.5, dec=4.5, hold_ball=False)
    # the big comes up to screen on X1's left: X1 CALLS it, X5 answers and shows at the level, X1 goes over
    e5, _ = flow(p, 'O5', 0.9, [(-1.2, 5.6), (-0.6, 8.0), (-0.45, 8.75)], v0=0.0, vmax=3.4, v_end=0.0, acc=4.5, dec=4.2, hold_ball=False)
    p.mark('SCREEN_COMING', 0.9)
    p.call(r3(e5 - 1.1), 'X1', 'SCREEN LEFT!')
    p.act('X1', {'from': r3(e5 - 1.1), 'to': r3(e5 - 0.45), 'type': 'call'})
    p.mark('COMMUNICATE', r3(e5 - 1.1))
    e_s, _ = flow(p, 'X5', r3(e5 - 0.9), [(-1.0, 5.4), (-1.0, 7.9)], v0=0.0, vmax=3.4, v_end=0.0, acc=5.0, dec=5.0, hold_ball=False)
    p.call(r3(e5 - 0.7), 'X5', 'I GOT YOU!')
    p.act('X5', {'from': r3(e_s - 0.05), 'to': r3(e_s + 1.2), 'type': 'stance', 'face': 'O1', 'width': 1.1})
    t_set = r3(e5 + 0.05)
    t_use = r3(max(t_set + 0.1, e2 + 0.05))
    e3, _ = flow(p, 'O1', t_use, [(-0.6, 9.85), (-1.15, 9.7)], v0=0.0, vmax=3.2, v_end=0.0, acc=5.0, dec=5.5)
    e_x1, _ = flow(p, 'X1', r3(t_use + 0.15), [(0.25, 9.95), (-0.65, 10.75), (-2.15, 9.9), (-1.85, 8.85)], v0=0.0, vmax=4.2, v_end=0.0, acc=6.0, dec=6.0, hold_ball=False)
    p.screen('O5', 'X1', t_set, r3(e3), contact=r3(t_use + 0.15), hit=True, label='ballscreen')
    p.mark('OVER_THE_TOP', r3(t_use + 0.15))
    p.move('X5', r3(e3 - 0.2), [(-1.2, 7.3), (-1.0, 5.2)], 'run', tag='recovers to the big')
    p.move('O5', r3(e3), [(-0.8, 6.8)], 'jog', tag='rolls')
    p.move('X4', r3(t_use), [(-3.6, 5.6)], 'adjust', tag='gap')
    p.move('X3', r3(t_use), [(-4.6, 2.9)], 'adjust', tag='help side')
    p.move('X2', 1.0, [(4.6, 6.55)], 'adjust', tag='one pass away')
    p.hold_to(r3(e3 + 0.2))
    c = p.pass_('O1', 'O4', r3(e3 + 0.35), style='chest', mark='swing')
    p.move('X4', r3(p.marks['swing'] + 0.1), [(-4.6, 6.4)], 'closeout', tag='closeout')
    return reg(p, branch='ON_BALL_DEFENSE', kit=KIT + 'Swap', roles=DROLES,
               taught=[{'x': 'X1', 't0': 0.0, 't1': 30.0, 'why': 'on-ball defence'}, {'x': 'X5', 't0': 0.0, 't1': 30.0, 'why': 'shows on the screen'}])


if __name__ == '__main__':
    for f in (drop, show, help_, under, lead, brk, iso, protect, transdef, onball):
        f()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items()})
