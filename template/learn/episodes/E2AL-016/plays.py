#!/usr/bin/env python3
"""E2A LEARN 016 - CLOSEOUTS AND DEFENSIVE FOOTWORK: every play of the lesson (game speed; the edit remaps time).

Individual defence on top of the team-help system: learn/lib/closeout.py (one continuous closeout speed profile, arrival
spot by distance + shade, contain = slide in front of a dribbler, upright = the teaching error) and learn/lib/helpkit.py
(FIVE_OUT alignment, gap / help-side spots, baseline / middle drive help, rotate up). Coach frame (sx right, y up from the
baseline, rim (0, 1.575)). Attacker profiles: shooter (O3 left wing), non-shooter (O3), quick driver (O2 right wing),
triple threat (O1 top). Right-handed attackers: O2's strong hand drives the middle, so "take away his strong hand" and
"force baseline" are the same closeout on the right side.

  python3 learn/episodes/E2AL-016/plays.py   -> template/tactical/plays/e2al16-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, ball_rules, flight  # noqa: E402
from helpkit import OFF5, spots, setup, drive_baseline, drive_middle, trap_box, sink_fill, toward, chase, smooth_tracks  # noqa: E402
import closeout as co  # noqa: E402

ALL = {}
PLAYS = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays')
TOP_RIGHT = (2.7, 8.45)      # O1 relocates to the right slot when the ball is driven on the right side


def reg(p, end=None, **meta):
    p.finish(end=end)
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'calls': getattr(p, 'calls', []),
                  'closeouts': getattr(p, 'closeouts', []), **meta}
    d = p.to_dict()
    d['learnMeta']['closeouts'] = getattr(p, 'closeouts', [])
    d['learnMeta']['lesson'] = 'closeouts-footwork'
    if getattr(p, 'still', None):            # jab: the body glides over planted feet (engine opt-in v33still)
        d['v33still'] = p.still
    keep = [e['player'] for e in d['ball'] if e['type'] == 'layup']
    # closeout / contain tracks are already smooth, continuous profiles: the light smoothing would round the chop phase
    keep += [c['x'] for c in getattr(p, 'closeouts', [])]
    smooth_tracks(d, keep=keep)
    ball_rules(d)                            # 2026-12-09 owner review: shared ball-handling rules (playkit)
    for who, t_in, hand, cross in getattr(p, 'hands', []):   # explicit protecting hand / crossovers
        for e in d['ball']:
            if e['type'] == 'hold' and e.get('dribble') and e['player'] == who and e['from'] - 0.6 <= t_in <= e['to']:
                e['handSet'] = True
                if hand == -1:
                    e['hand'] = -1
                else:
                    e.pop('hand', None)
                e['cross'] = [r3(c) for c in cross]
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


def place(p, pos):
    for k, v in pos.items():
        p.m[k].wp = [[0.0, v[0], v[1]]]
        p.m[k].pos = v


# ================================================================================================ the skip-pass closeout
FL_SKIP = 1.0      # s, wing-to-wing skip (~10 m): apex <= 3.4 m (SYS-2)
FL_KICK = 1.05     # s, baseline kick-out to the far corner (apex ~3.0 m); the long closeout starts on the wind-up


def skip(pid, title, side='L', style='ctrl', dist=1.0, shade=15.0, late=0.0, via=None, overrun=0.0, teach=None):
    """ball on one wing, skip pass to the other wing; the help-side defender of the receiver closes out.
    side 'L': O2 -> O3, X3 closes out (shooter side). side 'R': O3 -> O2, X2 closes out (driver side)."""
    key0, key1, a, b, x = ('R_WING', 'L_WING', 'O2', 'O3', 'X3') if side == 'L' else ('L_WING', 'R_WING', 'O3', 'O2', 'X2')
    p = setup(pid, title, ball=a, key=key0)
    s0 = spots(key0)
    xa = 'X' + a[1]
    s0[xa] = (s0[xa][0], s0[xa][1] - (0.25 if side == 'L' else 0.5))      # the passer's defender a step lower: the skip leaves over his top hand
    place(p, s0)
    p.ball_key = key1
    # V2 (audit C-016-1 / SYS-2): the v33 ball is ballistic, so the apex comes from the flight time, not from `arc`.
    # The V1 skip flew 1.50 s (apex 4.35 m). Now it flies FL_SKIP (apex ~2.9 m) and leaves LATER, so the catch, the
    # defender's run (still starting at 1.28 + late = on the passer's wind-up, as taught) and everything after the catch
    # keep their V1 times: same closeout, same validator windows, same edit anchors.
    pa, pb = p.m[a].pos, p.m[b].pos
    t_catch = r3(0.9 + flight('overhead', math.hypot(pa[0] - pb[0], pa[1] - pb[1])))
    t_rel = r3(t_catch - FL_SKIP)
    p.hold_to(t_rel)
    c = p.pass_(a, b, t_rel, style='overhead', fl=r3(t_catch - t_rel), mark='skip')
    p.shift(r3(t_rel - 0.15), key1, skip=(x,))
    if via is None and overrun == 0 and dist < 1.9:
        # approach under the skip pass (baseline side of its line) until the ball has passed, then up to the spot
        ox = OFF5[b][0]
        via = (ox - math.copysign(1.75, ox), 5.2)
    arr = co.closeout(p, x, b, 1.28 + late, dist=dist, shade=shade, style=style, via=via, overrun=overrun, teach=teach)
    p.mark('catch', c)
    p.mark('arrive', arr)
    return p, c, arr


def ctrl_swing(pid='e2al16-ctrl', title='E2AL-016 controlled closeout: sprint, chop, arm\'s length, the ball moves on'):
    p, c, arr = skip(pid, title, 'L', 'ctrl', dist=1.0, shade=10)
    t = r3(max(c, arr) + 1.25)
    c2 = p.pass_('O3', 'O1', t, mark='swing')
    p.shift(t, 'TOP', skip=('X3',), onball='X1')
    p.move('X3', t + 0.12, [spots('TOP')['X3']], 'shuffle', tag='jump to the ball')
    p.mark('swing_c', c2)
    return reg(p, end=c2 + 1.3)


def late(pid='e2al16-late', title='E2AL-016 too slow: the closeout starts late, open three'):
    p, c, arr = skip(pid, title, 'L', 'ctrl', dist=1.0, shade=18, late=0.95, teach='late')
    p.shot('O3', r3(c + 0.35), three=True)
    p.claim(type='open', player='O3', at='shot', min=1.6, says='late closeout: open three')
    return reg(p)


def shooter(pid='e2al16-shooter', title='E2AL-016 excellent shooter: tight closeout, high hand; he drives, the defender slides'):
    p, c, arr = skip(pid, title, 'L', 'shooter', dist=0.85, shade=12)
    t = r3(max(c, arr) + 0.75)
    p.mark('drive', t)
    end = p.dribble('O3', t, t + 1.35, [(-5.75, 5.6), (-5.95, 4.75)], 'walk', mark='dribble')
    co.contain(p, 'X3', 'O3', t + 0.12, end + 0.35, dist=0.95, shade=8, lag=0.16)
    t2 = r3(end + 0.55)
    p.act('X3', {'type': 'closeout', 'face': 'O3', 'from': r3(end + 0.05), 'to': r3(t2 + 0.3)})
    p.move('O1', t - 0.2, [(-1.4, 8.75)], 'jog', tag='relocates: passing angle')
    p.move('X1', t - 0.05, [(-0.55, 7.75)], 'shuffle')
    c2 = p.pass_('O3', 'O1', t2, mark='out')
    p.move('X1', c2 + 0.05, [(-0.95, 7.85)], 'adjust')
    return reg(p, end=c2 + 1.2)


def nonshooter(pid='e2al16-nonshooter', title='E2AL-016 non-shooter: short closeout, protect the lane; he takes the shot you want'):
    p, c, arr = skip(pid, title, 'L', 'short', dist=2.1, shade=0)
    t = r3(max(c, arr) + 1.0)
    p.mark('shoot', t)
    rim = p.miss('O3', t, hit=0.14, three=True)
    p.move('X5', t + 0.25, [(0.85, 2.2)], 'adjust', tag='boxes out, rebounds')
    p.act('X5', {'type': 'boxout', 'face': 'rim', 'from': r3(t + 0.3), 'to': r3(rim + 0.5)})
    p.move('X3', t + 0.1, [(-3.9, 5.3)], 'jog', tag='after the shot: finds his man')
    p.rebound('X5', r3(rim + 0.8))
    p.ball[-1]['to'] = [-0.58, 2.25, 2.75]    # catch in front of his chest pocket (engine frame), no snap into the chin
    for a_ in p.extra_act['X5']:                 # chin the ball facing the outlet (face 'ball' = himself once he holds it)
        if a_['type'] == 'chin':
            a_['face'] = 'rim'
    return reg(p, end=rim + 1.6)


def driver(pid='e2al16-driver', title='E2AL-016 quick driver: stop earlier, take away the strong hand, slide, he picks up'):
    p, c, arr = skip(pid, title, 'R', 'short', dist=1.6, shade=28)
    t = r3(max(c, arr) + 0.45)
    p.mark('drive', t)
    end = p.dribble('O2', t, t + 2.6, [(5.85, 5.35), (5.75, 4.05), (5.2, 3.25)], 'jog', mark='dribble')
    co.contain(p, 'X2', 'O2', t + 0.1, end + 0.3, dist=1.05, shade=10, lag=0.2)
    p.act('X2', {'type': 'closeout', 'face': 'O2', 'from': r3(end + 0.05), 'to': r3(end + 1.4)})
    p.mark('pickup', end)
    p.move('O1', t + 0.3, [TOP_RIGHT], 'jog', tag='relocates')
    p.move('X1', t + 0.4, [(1.45, 7.55)], 'shuffle')
    t2 = r3(end + 0.9)
    c2 = p.pass_('O2', 'O1', t2, mark='out')
    p.move('X1', c2 + 0.05, [co.closeout_spot(TOP_RIGHT, 1.2, -60)], 'adjust')
    p.move('X2', c2 + 0.05, [(4.15, 4.75)], 'shuffle', tag='jump to the ball')
    return reg(p, end=c2 + 1.2)


def triple(pid='e2al16-triple', title='E2AL-016 triple threat: balanced closeout at arm\'s length, no bite on the jab'):
    s = spots('L_WING')
    s['X1'] = (-1.75, 6.95)
    p = setup(pid, title, ball='O3', key='L_WING')
    place(p, s)
    p.ball_key = 'TOP'
    p.hold_to(0.8)
    c = p.pass_('O3', 'O1', 0.8, mark='pass')
    p.shift(0.8, 'TOP', skip=('X1',))
    arr = co.closeout(p, 'X1', 'O1', 0.82, dist=1.0, shade=0, style='ctrl', hold=0.4)
    p.mark('arrive', arr)
    j = r3(max(c, arr) + 0.5)
    # jab: a short step with the non-pivot foot toward the defender's right, ball held (pivot foot planted), and back
    p.move('O1', j, [(0.19, 8.78)], 'adjust', tag='jab')
    p.move('O1', j + 0.6, [(0.0, 8.9)], 'adjust', tag='back to triple threat')
    p.still = {'O1': [[r3(j - 0.02), r3(j + 1.2)]]}
    p.mark('jab', j)
    p.move('X1', j + 0.14, [(0.18, 7.75)], 'adjust', tag='retreat step: no bite')
    p.move('X1', j + 0.75, [(0.05, 7.92)], 'adjust', tag='back to arm\'s length')
    t2 = r3(j + 1.6)
    c2 = p.pass_('O1', 'O2', t2, mark='swing')
    p.shift(t2, 'R_WING', onball='X2')
    return reg(p, end=c2 + 1.3)


# ================================================================================================ stance + footwork (top)
def stance(pid='e2al16-stance', title='E2AL-016 defensive stance on the ball: low, wide, hands active; contains the drive', bad=False):
    p = setup(pid, title, ball='O1', key='TOP')
    s = spots('TOP')
    s['X1'] = (0.0, 7.85)
    place(p, s)
    p.hold_to(2.6)
    j = 2.6
    p.move('O1', j, [(-0.19, 8.78)], 'adjust', tag='jab')
    p.move('O1', j + 0.6, [(0.0, 8.9)], 'adjust')
    p.still = {'O1': [[r3(j - 0.02), r3(j + 1.2)]]}
    p.mark('jab', j)
    t = r3(j + 1.3)
    p.mark('drive', t)
    if bad:
        co.upright(p, 'X1', 0.0, t + 0.9)
        end = p.dribble('O1', t, t + 1.4, [(1.15, 8.0), (1.55, 6.6), (1.25, 5.35)], 'run', mark='dribble')
        co.follow(p, 'X1', 'O1', t + 0.4, end + 0.4, gap=1.7, side=0.5)
        p.move('X2', t + 0.5, [(3.2, 5.5)], 'shuffle', tag='helps late')
        rel = r3(end + 0.55)
        p.shot('O1', rel, three=False)
        p.claim(type='open', player='O1', at='shot', min=1.2, says='upright stance: beaten by one step, open pull-up')
        return reg(p)
    end = p.dribble('O1', t, t + 1.5, [(0.95, 8.55), (1.75, 7.95)], 'walk', mark='dribble')
    co.contain(p, 'X1', 'O1', t + 0.1, end + 0.3, dist=1.05, shade=0, lag=0.18)
    p.act('X1', {'type': 'closeout', 'face': 'O1', 'from': r3(end + 0.05), 'to': r3(end + 1.0)})
    t2 = r3(end + 0.6)
    c2 = p.pass_('O1', 'O2', t2, mark='swing')
    p.shift(t2, 'R_WING', onball='X2')
    return reg(p, end=c2 + 1.2)


def footwork(pid='e2al16-footwork', title='E2AL-016 footwork: slide against a controlled dribble, turn and run when he explodes, slide again'):
    p = setup(pid, title, ball='O1', key='TOP')
    s = spots('TOP')
    s['X1'] = (0.0, 7.85)
    place(p, s)
    p.hold_to(0.8)
    # 1 controlled dribble to the right: X1 slides
    e1 = p.dribble('O1', 0.8, 2.6, [(1.0, 8.85), (2.1, 8.6)], 'walk', mark='slide')
    co.contain(p, 'X1', 'O1', 0.9, e1, dist=1.0, shade=0, lag=0.2)
    # 2 he explodes back to the left (crossover): X1 turns his hips and runs to cut him off
    e2 = p.dribble('O1', e1, e1 + 1.15, [(1.0, 8.2), (-0.8, 7.75), (-1.85, 7.65)], 'run', mark='explode')
    co.contain(p, 'X1', 'O1', e1 + 0.12, e2 + 0.1, dist=1.0, shade=0, lag=0.2, blend=0.2)
    p.mark('run', e1 + 0.15)
    # 3 controlled again: X1 sits down and slides
    e3 = p.dribble('O1', e2, e2 + 1.5, [(-2.4, 8.2), (-2.75, 8.65)], 'walk', mark='slide2')
    co.contain(p, 'X1', 'O1', e2 + 0.12, e3 + 0.3, dist=1.0, shade=0, lag=0.2, blend=0.3)
    p.move('X3', 2.9, [(-3.95, 6.5)], 'shuffle', tag='gap')
    t2 = r3(e3 + 0.55)
    c2 = p.pass_('O1', 'O3', t2, fl=0.45, mark='swing')
    p.move('X3', t2 + 0.05, [co.closeout_spot(OFF5['O3'], 1.1, 15)], 'shuffle')
    p.move('X1', t2 + 0.15, [(-1.6, 7.55)], 'shuffle', tag='jump to the ball')
    return reg(p, end=c2 + 1.2)


# ================================================================================================ direction (right wing)
def influence(pid='e2al16-influence', title='E2AL-016 closeout from the middle side: forced baseline into the low man'):
    p, c, arr = skip(pid, title, 'R', 'ctrl', dist=1.2, shade=35)
    t = r3(max(c, arr) + 0.5)
    p.mark('drive', t)
    end = p.dribble('O2', t, t + 1.55, [(5.95, 5.3), (5.75, 3.95), (5.0, 3.05)], 'jog', mark='dribble')
    co.contain(p, 'X2', 'O2', t + 0.1, end + 0.3, dist=1.0, shade=30, lag=0.22)
    lm = trap_box(p, t + 0.55, 'X4', at=(3.55, 2.35))
    p.guard('X4', 'O2', t + 1.1)
    p.move('X3', t + 0.65, [(-1.0, 2.75)], 'shuffle', tag='sinks: new low man')
    p.mark('lowman', t + 0.55)
    p.mark('pickup', end)
    p.act('X2', {'type': 'closeout', 'face': 'O2', 'from': r3(end + 0.05), 'to': r3(end + 1.2)})
    p.move('O1', t + 0.3, [TOP_RIGHT], 'jog', tag='relocates')
    p.move('X1', t + 0.45, [(1.45, 7.55)], 'shuffle')
    t2 = r3(end + 0.85)
    c2 = p.pass_('O2', 'O1', t2, mark='out')
    p.move('X1', c2 + 0.05, [co.closeout_spot(TOP_RIGHT, 1.2, -60)], 'adjust')
    p.move('X4', t2 + 0.1, [(-0.95, 2.55)], 'run', tag='back to the low-man spot')
    p.move('X3', t2 + 0.2, [(-1.45, 5.05)], 'shuffle', tag='back to help side')
    p.move('X2', c2 + 0.05, [(4.1, 4.85)], 'shuffle')
    return reg(p, end=c2 + 1.2)


# ================================================================================================ help and recover / long rotation
def help_recover(pid='e2al16-help', title='E2AL-016 help on the middle drive, recover with a short closeout'):
    p = setup(pid, title)
    p.hold_to(0.8)
    end = drive_middle(p)
    p.move('X1', 1.0, [(2.4, 5.55)], 'run', tag='helps with his feet: stops the ball')
    p.mark('help', 1.0)
    p.call(1.0, 'X1', 'HELP!')
    p.move('X4', 1.2, [(-0.6, 2.45)], 'shuffle', tag='low man holds the rim')
    p.move('X3', 1.25, [(-0.95, 4.65)], 'shuffle', tag='weak side sinks')
    p.move('X5', 1.3, [(5.25, 2.55)], 'adjust', tag='stays home')
    t = r3(end + 0.2)
    c = p.pass_('O2', 'O1', t, mark='kick')
    p.move('X2', t - 0.05, [(3.6, 4.3), (2.35, 3.8)], 'shuffle', tag='recovers to his man')
    arr = co.closeout(p, 'X1', 'O1', t - 0.05, dist=1.0, shade=0, style='ctrl', hold=1.0, teach='recover')
    p.mark('recover', t)
    p.mark('arrive', arr)
    p.move('X3', c + 0.1, [(-3.75, 6.05)], 'shuffle', tag='back to the gap')
    p.move('X4', c + 0.15, [(-2.75, 2.75)], 'shuffle')
    p.move('X5', c + 0.15, [(2.75, 2.75)], 'shuffle')
    t2 = r3(max(c, arr) + 1.1)
    c2 = p.pass_('O1', 'O3', t2, mark='swing')
    co.closeout(p, 'X3', 'O3', t2 + 0.3, dist=1.0, shade=-10, style='ctrl', hold=0.8)
    p.move('X1', t2 + 0.15, [(-1.25, 7.45)], 'shuffle', tag='jump to the ball')
    return reg(p, end=c2 + 1.4)


def long_rot(pid='e2al16-long', title='E2AL-016 long rotation: baseline drive, low man, kick to the far corner, long closeout'):
    p = setup(pid, title)
    p.hold_to(0.8)
    end = p.dribble('O2', 0.8, 3.1, [(5.6, 5.3), (5.15, 3.55), (3.95, 2.5), (2.95, 2.15)], 'run', mark='drive')
    chase(p, 'X2', 'O2', 1.0, end + 0.5, gap=0.7, lag=0.3, side=0.0)
    trap_box(p, 1.35)
    p.guard('X4', 'O2', 1.4)
    sink_fill(p, 1.5, sink=('X3', (-1.25, 2.7)))
    p.move('X5', 1.3, [(5.95, 2.0)], 'adjust', tag='stays home')
    t = r3(end + 0.2)
    c = p.pass_('O2', 'O4', t, style='overhead', fl=FL_KICK, mark='kick')
    p.call(t, 'X3', 'GOT CORNER!')
    arr = co.closeout(p, 'X3', 'O4', t - 0.1, dist=1.35, shade=12, style='long', hold=1.2)   # V2: leaves on the wind-up
    p.mark('arrive', arr)
    p.move('X1', t + 0.2, [(-4.35, 6.2)], 'run', tag='rotate up: takes the wing')
    p.call(t + 0.25, 'X1', 'GOT WING!')
    p.move('X2', t + 0.2, [(0.1, 7.95)], 'sprint', vmax=5.6, tag='beaten defender sprints to the top')
    for x, o, dt in (('X3', 'O4', 0.3), ('X1', 'O3', 0.3), ('X2', 'O1', 1.1)):
        p.guard(x, o, t + dt)
    p.move('X4', c + 0.3, [(0.9, 2.3)], 'shuffle', tag='help behind the closeout')
    t2 = r3(max(c, arr) + 1.0)
    c2 = p.pass_('O4', 'O3', t2, mark='swing')
    p.move('X3', t2 + 0.15, [(-4.6, 3.1)], 'shuffle', tag='jump to the ball')
    p.move('X1', max(t2 + 0.1, p.m['X1'].t + 0.02), [(-4.55, 5.85)], 'adjust', tag='on the ball')
    return reg(p, end=c2 + 1.3)


# ================================================================================================ the five mistakes
def m_overrun(pid='e2al16-m-overrun', title='E2AL-016 mistake: overrunning the shooter, he drives right past'):
    p, c, arr = skip(pid, title, 'L', 'fly', dist=0.95, shade=-45, overrun=1.3, late=0.25)
    t = r3(c + 0.32)
    p.mark('drive', t)
    end = p.dribble('O3', t, t + 1.25, [(-4.55, 5.7), (-3.35, 4.35), (-2.45, 3.85)], 'run', mark='dribble')
    co.follow(p, 'X3', 'O3', arr + 0.55, end + 0.5, gap=3.1, side=0.4)
    p.move('X4', t + 1.1, [(-3.9, 2.55)], 'run', tag='must help: too late')
    rel = r3(end + 0.5)
    p.shot('O3', rel, three=False)
    p.claim(type='open', player='O3', at='shot', min=1.2, says='overrun: the shooter drives by, pull-up')
    return reg(p)


def m_nobal(pid='e2al16-m-nobal', title='E2AL-016 mistake: closeout without balance, one jab beats him'):
    p, c, arr = skip(pid, title, 'L', 'nobal', dist=0.95, shade=10, late=0.25)
    j = r3(max(c, arr - 0.1) + 0.15)
    p.move('O3', j, [(-5.07, 6.72)], 'adjust', tag='jab middle')
    p.still = {'O3': [[r3(j - 0.02), r3(j + 0.58)]]}
    p.mark('jab', j)
    p.move('X3', j + 0.1, [(-3.75, 6.7)], 'adjust', tag='bites: no balance')
    t = r3(j + 0.6)
    p.mark('drive', t)
    end = p.dribble('O3', t, t + 2.5, [(-5.7, 5.4), (-5.35, 3.65), (-3.6, 2.35), (-2.2, 1.85)], 'run', mark='dribble')
    co.follow(p, 'X3', 'O3', t + 0.3, end + 0.4, gap=1.2, side=0.4)
    p.layup('O3', end, finish=(-0.75, 1.4))
    p.claim(type='open', player='O3', at='gather', min=0.9, says='no balance: one jab and a baseline drive')
    return reg(p)


def m_straight(pid='e2al16-m-straight', title='E2AL-016 mistake: square closeout, straight-line drive to the rim'):
    p, c, arr = skip(pid, title, 'R', 'nobal', dist=0.85, shade=0, late=0.25)
    t = r3(max(c, arr) + 0.2)
    p.mark('drive', t)
    end = p.dribble('O2', t, t + 2.3, [(5.35, 5.75), (4.6, 4.7), (3.2, 3.55), (1.5, 2.55)], 'run', mark='dribble')
    co.follow(p, 'X2', 'O2', t + 0.3, end + 0.4, gap=1.2, side=0.45)
    p.layup('O2', end, finish=(0.75, 1.4))
    p.claim(type='open', player='O2', at='gather', min=0.9, says='straight line to the rim')
    return reg(p)


def m_angle(pid='e2al16-m-angle', title='E2AL-016 mistake: closeout from the baseline side, the middle is open'):
    p, c, arr = skip(pid, title, 'R', 'ctrl', dist=1.1, shade=-35, via=(3.9, 4.6), late=-0.3)
    t = r3(max(c, arr) + 0.3)
    p.mark('drive', t)
    end = p.dribble('O2', t, t + 1.35, [(4.3, 6.75), (2.95, 6.05), (1.6, 5.05)], 'run', mark='dribble')
    co.follow(p, 'X2', 'O2', t + 0.2, end + 0.4, gap=1.1, side=0.5)
    p.move('X1', t + 0.95, [(0.2, 6.2)], 'run', tag='helps late')
    rel = r3(end + 0.5)
    p.shot('O2', rel, three=False)
    p.claim(type='open', player='O2', at='shot', min=1.1, says='bad angle: the middle drive is open')
    return reg(p)


# ================================================================================================ one full possession
def possession(pid='e2al16-pos', title='E2AL-016 full possession: closeout, help and recover, closeout, baseline drive, long rotation'):
    p = setup(pid, title, ball='O1', key='TOP')
    p.hold_to(0.9)
    # 1 top -> right wing: X2 closes out from the gap (short)
    c1 = p.pass_('O1', 'O2', 0.9, mark='p1')
    p.shift(0.9, 'R_WING', skip=('X2',))
    a1 = co.closeout(p, 'X2', 'O2', 0.98, dist=1.05, shade=0, style='ctrl', hold=0.6)
    # 2 middle drive, X1 helps with his feet, kick-out, X1 recovers
    t = r3(max(c1, a1) + 0.55)
    p.mark('drive1', t)
    end = p.dribble('O2', t, t + 1.9, [(4.45, 7.3), (3.5, 6.6), (2.95, 5.45), (2.65, 4.6)], 'run', mark='d1')
    co.follow(p, 'X2', 'O2', t + 0.25, end + 0.5, gap=0.8, side=0.85)
    p.move('X1', t + 0.2, [(2.4, 5.55)], 'run', tag='helps')
    p.call(t + 0.2, 'X1', 'HELP!')
    p.move('X4', t + 0.4, [(-0.6, 2.45)], 'shuffle')
    p.move('X3', t + 0.45, [(-0.95, 4.65)], 'shuffle')
    k = r3(end + 0.2)
    c2 = p.pass_('O2', 'O1', k, mark='kick1')
    a2 = co.closeout(p, 'X1', 'O1', k - 0.05, dist=1.0, shade=0, style='ctrl', hold=0.5, teach='recover')
    p.mark('recover', k)
    p.move('X3', c2 + 0.1, [(-3.75, 6.05)], 'shuffle', tag='back to the gap')
    p.move('X4', c2 + 0.15, [(-2.75, 2.75)], 'shuffle')
    p.move('X5', c2 + 0.15, [(2.75, 2.75)], 'shuffle')
    e_o2 = p.move('O2', c2 + 0.2, [(3.75, 5.6), (5.25, 6.55)], 'jog', tag='spaces back out')
    co.contain(p, 'X2', 'O2', max(c2 + 0.3, p.m['X2'].t + 0.02), e_o2 + 0.3, dist=1.4, shade=0, lag=0.35, blend=1.0)
    # 3 swing to the left wing: X3 closes out from the gap
    s = r3(max(c2, a2) + 0.9)
    c3 = p.pass_('O1', 'O3', s, mark='p3')
    p.shift(s, 'L_WING', skip=('X3',))
    a3 = co.closeout(p, 'X3', 'O3', s + 0.06, dist=1.05, shade=22, style='ctrl', hold=0.4)
    # 4 baseline drive on the left: the low man (X5) meets it, the weak side sinks, kick to the far corner, long rotation
    d = r3(max(c3, a3) + 0.45)
    p.mark('drive2', d)
    end2 = p.dribble('O3', d, d + 2.3, [(-5.6, 5.3), (-5.15, 3.55), (-3.95, 2.5), (-2.95, 2.15)], 'run', mark='d2')
    co.follow(p, 'X3', 'O3', d + 0.2, end2 + 0.5, gap=0.8, side=0.0)
    trap_box(p, d + 0.25, 'X5', at=(-2.0, 2.85))
    p.guard('X5', 'O3', d + 1.0)
    p.move('X2', d + 0.4, [(1.25, 2.7)], 'shuffle', tag='sinks')
    p.move('X1', d + 0.45, [(-0.35, 5.5)], 'run', tag='fills')
    p.move('X4', d + 0.5, [(-5.95, 2.0)], 'adjust', tag='stays home')
    k2 = r3(end2 + 0.2)
    c4 = p.pass_('O3', 'O5', k2, style='overhead', fl=FL_KICK, mark='kick2')
    p.call(k2, 'X2', 'GOT CORNER!')
    a4 = co.closeout(p, 'X2', 'O5', k2 - 0.1, dist=1.35, shade=12, style='long', hold=1.0)   # V2: leaves on the wind-up
    p.move('X1', k2 + 0.2, [(4.35, 6.2)], 'run', tag='rotate up: takes the wing')
    p.call(k2 + 0.25, 'X1', 'GOT WING!')
    p.move('X3', k2 + 0.2, [(-0.1, 7.95)], 'sprint', vmax=5.6, tag='beaten defender sprints to the top')
    for x, o, dt in (('X2', 'O5', 0.3), ('X1', 'O2', 0.9), ('X3', 'O1', 0.9)):
        p.guard(x, o, k2 + dt)
    # 5 the corner swings to the wing: X1 controlled closeout. No open shot, no straight drive.
    s2 = r3(max(c4, a4) + 1.0)
    c5 = p.pass_('O5', 'O2', s2, mark='p5')
    p.move('X2', s2 + 0.15, [(4.6, 3.1)], 'shuffle', tag='jump to the ball')
    co.closeout(p, 'X1', 'O2', max(s2 + 0.05, p.m['X1'].t + 0.02), dist=1.0, shade=20, style='ctrl', hold=0.8)
    p.move('X5', s2 + 0.3, [(-0.95, 2.55)], 'run', tag='back to the low-man spot')
    p.mark('end_pos', c5 + 1.0)
    return reg(p, end=c5 + 1.4)


if __name__ == '__main__':
    ctrl_swing(); late(); shooter(); nonshooter(); driver(); triple()
    stance(); stance('e2al16-m-upright', 'E2AL-016 mistake: upright stance, one step beats him', bad=True)
    footwork(); influence(); help_recover(); long_rot()
    m_overrun(); m_nobal(); m_straight(); m_angle()
    possession()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print(len(ALL), 'plays')
