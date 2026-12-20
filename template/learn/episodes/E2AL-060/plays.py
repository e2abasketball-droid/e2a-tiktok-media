#!/usr/bin/env python3
"""E2A LEARN 060 - THE SCRAM SWITCH AND MISMATCH DEFENSE: every play of the lesson (game speed; the edit remaps time).

Built with the reusable exchange kit learn/lib/scramkit.py (scram switch, pre-switch, calls, legal post positions, an
exchange log read by validate_exchange.py and exchange_fx.py) on switchkit / stagger / offball / spacing / mankit / playkit,
so the ball rules, validate_man.py and the audits are the same as every Learn lesson. Coach frame: sx metres to the right
of the basket line seen from half court, y from the baseline, rim (0, 1.575).

SC layout (scramkit): after an earlier switch the small X1 is on the post O5 (right block) and the big X5 on the guard O1
(top); the ball starts at the right wing with the stretch forward O4 (X4 = the bigger teammate who scrams).

  python3 learn/episodes/E2AL-060/plays.py        -> template/tactical/plays/e2al60-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, PLAYS_DIR  # noqa: E402
from spacing import front  # noqa: E402
from switchkit import SWPlay, G  # noqa: E402
from scramkit import SCPlay, SC_OFF, SC_DEF, front_spot, three_quarter, closeout_spot, toward, RIM  # noqa: E402

ALL = {}
POST = SC_OFF['O5']          # V2: the low block outside the lane (2.75, 2.5)
BEHIND = toward(POST, RIM, 0.8)     # behind the post (rim side)
PRESS = (-1.25, 8.45)                      # X5 pressuring O1 at the top (his left hip: the passes to the right stay clear)


def reg(p, **meta):
    p.finish(**{k: meta.pop(k) for k in ('end', 'tail') if k in meta})
    sq = meta.pop('squareUp', None)
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'mirror': p.mirror, **meta}
    p.write()
    if sq is False:
        fn = os.path.join(PLAYS_DIR, p.pid + '.json')
        d = json.load(open(fn))
        d['squareUp'] = False
        json.dump(d, open(fn, 'w'), indent=1)
    return p


def triple(p, pid, c, dur=1.2):
    p.act(pid, {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + dur)})


def catch_shoot(p, a, b, t, style='chest', make=True, claim=1.2, says='', mark='p_shot', arc=None, contest=None, delay=0.55):
    p.hold_to(t)
    kw = {'arc': arc} if arc else {}
    c = p.pass_(a, b, t, style=style, mark=mark, **kw)
    triple(p, b, c)
    if contest:
        x, spot, t0 = contest
        p.lmove(x, t0, [spot], 'closeout', tag='closes out')
    if make is None:
        p.miss(b, r3(c + delay), hit=0.18, three=True)
        p.ball[-1]['contested'] = True
    else:
        p.shot(b, r3(c + delay), three=True, make=make)
    if claim:
        p.claim(type='open', player=b, at='shot', min=claim, says=says)
    return c


def seal(p, t0, t1, face='X1', pid='O5'):
    p.act(pid, {'type': 'seal', 'from': r3(t0), 'to': r3(t1), 'face': face})


# ============================================================================================ SCRAM (the lesson's core)
def scram(pid, title, mode='good', mirror=False):
    """SC layout. The ball starts at the right wing (entry angle: X1 three-quarter on the high side). O4 swings to O1 at
    the top = the ball moves AWAY from the mismatch. mode:
      good   X4 calls SCRAM as the pass leaves, runs to FRONT O5 (between ball and post); X1 waits until X4 is there, then
             sprints out to O4. X5 pressures the ball, X3 sinks as the low man behind the front (lob covered). O1 reverses
             to O2: the mismatch is gone.
      late   nobody exchanges while the ball is away; X4 calls only as O1 looks back to the wing: O1 passes to O4, X1 has
             already left, X4 is still on his way: O4 feeds O5 alone, layup.
      nocall X4 runs to O5 without a call; X1 does not know and stays: two on the post, O4 alone: O1 -> O4 three.
      early  X1 bolts out to O4 as soon as he sees X4 move (no handoff): O5 is alone for a moment: O1 -> O5, layup."""
    p = SCPlay(pid, title, mirror=mirror)
    seal(p, 0.0, 0.9)
    p.deny_post('X1', 'O5', 0.0, 0.85, mode='three', high=True)
    p.hold_to(0.85)
    p.mark('wing', 0.1)
    c = p.pass_('O4', 'O1', 0.85, style='chest', mark='p_away')
    p.mark('away', 0.85)
    p.lmove('X5', c + 0.05, [PRESS], 'adjust', tag='pressures the ball (forces him right, away from the post)')
    VI, VS = [(2.65, 4.95)], [(3.65, 4.0)]      # the initiator comes in from the top, the small defender leaves behind him
    if mode == 'good':
        ev = p.scram('X4', 'X1', post='O5', out='O4', t_call=r3(c - 0.35), via_init=VI, via_small=VS, post_spot=(2.2, 3.45),
                     handoff=2.6, ball_at=(-0.6, 9.35))
        p.lmove('X3', 1.0, [(-1.55, 2.75)], 'shuffle', tag='low man: behind the front')
        p.lmove('X2', 1.1, [(-3.55, 6.15)], 'adjust', tag='splits the lanes')
        t = r3(max(ev['t_small_arrive'], c + 1.6) + 0.35)
        p.hold_to(t)
        c2 = p.pass_('O1', 'O2', t, style='chest', mark='p_reverse')
        p.lmove('X2', t + 0.05, [front((-5.1, 7.0), 1.1)], 'closeout', tag='on the ball')
        p.lmove('X3', t + 0.15, [(-3.6, 2.6)], 'shuffle', tag='back toward his man')
        p.lmove('X4', ev['t_arrive'] + 0.1, [three_quarter(POST, (-5.1, 7.0), True, 0.8)], 'adjust', tag='reads the reversal')
        p.mark('gone', c2)
        return reg(p, end=c2 + 1.4)
    if mode == 'late':
        # nobody moves while the ball is away; the call comes as O1 looks back to the wing: X1 bolts, X4 takes two
        # steps toward the post and is pulled back by the pass to his own man: the post is alone
        t_call = r3(c + 1.0)
        p.lmove('X3', 1.0, [(-2.4, 2.8)], 'shuffle', tag='low man')
        p.call('X4', t_call, face='X1')
        p.lmove('X4', t_call + 0.1, [(3.4, 5.9)], 'jog', tag='late scram: caught between')
        p.lmove('X1', t_call + 0.25, [(3.6, 4.3), (4.4, 5.6), (4.55, 7.2)], 'run', tag='late scram: sprints out')
        t = r3(t_call + 0.25)
        p.hold_to(t)
        c2 = p.pass_('O1', 'O4', t, style='chest', mark='p_wing')
        p.mark('between', c2)
        p.exchanges.append({'kind': 'scram', 'init': 'X4', 'small': 'X1', 'post': 'O5', 'out': 'O4', 't_call': t_call, 'called': True,
                            't_go': r3(t_call + 0.1), 't_arrive': r3(c2 + 2.6), 't_small_go': r3(t_call + 0.25),
                            't_small_arrive': r3(p.m['X1'].t), 'expect': {'post protected': False, 'no entry during': False}})
        p.guard('X1', 'O4', p.m['X1'].t)
        p.mark('scram', t_call + 0.1)
        p.mark('late', t_call)
        t3 = r3(max(c2 + 0.6, p.m['X1'].t + 0.1))
        p.hold_to(t3)
        c3 = p.pass_('O4', 'O5', t3, style='bounce', mark='p_entry')
        p.layup('O5', c3, finish=(1.1, 1.35))
        p.claim(type='open', player='O5', at='p_entry_c', min=0.9, says='late scram: the post is alone')
        return reg(p)
    if mode == 'nocall':
        p.lmove('X4', 1.2, [(2.65, 4.95), (2.25, 3.4)], 'run', tag='runs to the post, no call')
        p.lmove('X3', 1.0, [(-2.4, 2.8)], 'shuffle', tag='low man')
        p.exchanges.append({'kind': 'scram', 'init': 'X4', 'small': 'X1', 'post': 'O5', 'out': 'O4', 't_call': None, 'called': False,
                            't_go': 1.2, 't_arrive': r3(p.m['X4'].t), 't_small_go': r3(p.m['X4'].t), 't_small_arrive': r3(p.m['X4'].t + 0.9),
                            'expect': {'communication': False, 'out recovered': False}})
        p.mark('scram', 1.2)
        p.lmove('X1', 1.3, [(3.25, 3.1)], 'adjust', tag='stays: never heard a call')
        t = r3(p.m['X4'].t - 0.1)
        p.mark('both', t)
        c2 = catch_shoot(p, 'O1', 'O4', t, style='overhead', arc=3.0, says='two on the post, the wing is alone', mark='p_open',
                         contest=('X1', closeout_spot((5.3, 6.5), 2.2), r3(t + 0.55)))
        return reg(p)
    # early: X1 leaves on X4's first step, X4 has 3.8 m to go
    ev = p.scram('X4', 'X1', post='O5', out='O4', t_call=r3(c - 0.35), via_init=[(3.4, 6.2), (2.3, 4.6)], small_go=r3(c - 0.2), init_kind='jog',
                 delay=0.6, post_spot=(2.2, 3.45), via_small=[(3.4, 3.4), (4.4, 4.5)], ball_at=(-0.6, 9.35),
                 expect={'post protected': False, 'no entry during': False})
    p.lmove('X3', 1.05, [(-2.6, 2.8)], 'shuffle', tag='low man: too far')
    p.mark('alone', 1.6)
    tc = r3(c + 0.6)
    p.hold_to(tc)
    c2 = p.pass_('O1', 'O5', tc, style='overhead', arc=3.0, mark='p_entry')
    p.layup('O5', c2, finish=(1.05, 1.4))
    p.claim(type='open', player='O5', at='p_entry_c', min=0.9, says='both attackers open: the post is alone')
    return reg(p)


# ============================================================================================ CH1: WHERE MISMATCHES COME FROM
def pnr(pid, title, game=False):
    """HIGH ball screen and a clean switch (switchkit): X5 takes the ball, X1 stays attached to the roller, O5 rolls to
    the LEFT block and seals the small X1 = the mismatch. game=True (possession 1): the ball is already away (O1 at the
    right slot), so X4 (left wing, the bigger teammate) calls SCRAM, fronts O5, X1 sprints out to O4; O1 swings to O2 in
    the right corner, X2 closes out: contested shot, miss."""
    off = {'O1': (-0.35, 9.55), 'O2': (6.7, 1.35), 'O3': (-6.7, 1.35), 'O4': (-5.05, 7.05), 'O5': (2.35, 5.6)}
    de = {'X1': (-0.3, 8.6), 'X2': (5.15, 2.35), 'X3': (-4.75, 2.45), 'X4': (-3.75, 6.55), 'X5': (1.75, 4.85)}
    p = SCPlay(pid, title, off=off, de=de, sc=False, ball='O1', roles={'O4': 'Stretch forward (left wing)', 'O5': 'Screener / roller (the mismatch)'})
    end = p.pnr_switch(roll=[(0.0, 7.2), (-1.15, 4.9), (-2.2, 3.25), (-2.75, 2.55)],
                       x1=[(0.45, 6.9), (-0.3, 5.4), (-1.3, 4.35), (-2.5, 4.0), (-3.15, 3.4)], x1_t=G + 0.75, sink=False)
    p.lmove('X3', G + 0.6, [(-4.3, 2.65)], 'adjust', tag='low man')
    p.lmove('X2', G + 0.5, [(4.85, 2.55)], 'adjust', tag='help')
    t_seal = r3(p.m['O5'].t + 0.02)
    seal(p, t_seal, t_seal + (2.4 if game else 1.8))
    p.mark('seal', t_seal)
    if not game:
        p.dribble_to(t_seal + 1.2)
        p.mark('mismatch_post', t_seal + 0.3)
        return reg(p, end=t_seal + 1.6)
    t_call = r3(t_seal + 0.35)
    p.dribble_to(t_call + 1.0)
    ev = p.scram('X4', 'X1', post='O5', out='O4', t_call=t_call, via_init=[(-2.65, 4.95)], via_small=[(-3.65, 4.0)],
                 post_spot=(-2.2, 3.45), handoff=2.6, ball_at=(2.4, 10.0))
    p.lmove('X3', t_call + 0.1, [(-3.0, 1.75), (-1.55, 2.0)], 'shuffle', tag='low man: behind the front')
    t = r3(max(ev['t_small_arrive'] + 0.3, p.tb + 0.05))
    p.lmove('X5', t - 0.7, [(1.85, 9.05)], 'adjust', tag='stays in front, inside hip')
    p.dribble_to(t - 0.35)
    p.hold_to(t)
    c = p.pass_('O1', 'O2', t, style='overhead', arc=3.0, mark='p_corner')
    p.lmove('X2', t + 0.05, [closeout_spot((6.7, 1.35), 1.0)], 'closeout', tag='closes out')
    triple(p, 'O2', c)
    p.miss('O2', r3(c + 0.7), hit=0.2, three=True)
    p.ball[-1]['contested'] = True
    p.act('X2', {'type': 'contest', 'from': r3(c + 0.5), 'to': r3(c + 1.3), 'face': 'O2'})
    p.mark('contested', c + 0.7)
    return reg(p, tail=0.4)


OB_O1_END = (5.3, 6.4)
OB_X5_END = closeout_spot(OB_O1_END, 1.15)      # V3: on-ball spot, between O1 and the rim


def offball(pid, title):
    """off-ball down screen: O5 screens X1 for the guard O1 coming off to the right wing; X5 switches out onto O1, X1 is
    left on O5, who steps to the right block and seals = a mismatch away from the ball"""
    off = {'O1': (2.75, 1.25), 'O2': (-0.6, 9.35), 'O3': (-6.6, 1.35), 'O4': (-5.1, 7.0), 'O5': (3.0, 5.4)}
    de = {'X1': (2.25, 2.0), 'X2': (-0.55, 8.35), 'X3': (-4.3, 2.65), 'X4': (-3.95, 6.35), 'X5': (2.0, 4.6)}
    p = SCPlay(pid, title, off=off, de=de, sc=False, ball='O2', roles={'O1': 'Guard (comes off the screen)', 'O2': 'Passer (top)',
                                                                    'O5': 'Screener (the mismatch)'})
    sp = (2.75, 3.35)
    p.lmove('O5', 0.3, [sp], 'jog', tag='down screen')
    t_set = r3(p.m['O5'].t + 0.05)
    p.m['O5'].hold(t_set + 0.9)
    p.mark('set', t_set)
    p.lmove('O1', t_set - 0.15, [(3.45, 2.55), (3.85, 3.6), (4.6, 5.0), OB_O1_END], 'cut', tag='comes off the screen')
    hit = p.lmove('X1', t_set - 0.05, [(2.55, 2.55)], 'shuffle', tag='chases: hits the screen')
    p.screen('O5', 'X1', t_set, t_set + 0.9, contact=r3(hit - 0.05), kind='off-ball', label='screen')
    p.act('X5', {'type': 'call', 'from': r3(t_set - 0.3), 'to': r3(t_set + 0.4), 'face': 'X1'})
    # V3 (owner 20 Dec, 0:27): X5 anticipates the switch on the INSIDE of the cutter's route (never behind him, never
    # through him) and arrives between O1 and the rim as O1 reaches the wing (was (5.25, 7.5): behind O1, farther from the rim)
    p.lmove('X5', t_set + 0.25, [(2.55, 4.8), (3.35, 5.3), OB_X5_END], 'shuffle', dur=1.45, tag='switches out: inside the cut, rim side')
    p.guard('X5', 'O1', t_set + 0.3)
    p.guard('X1', 'O5', t_set + 0.3)
    p.switches.append({'t': r3(t_set + 0.3), 'pair': ['X1', 'X5'], 'kind': 'off-ball switch'})
    p.mark('switch', t_set + 0.3)
    p.lmove('O5', t_set + 0.95, [(2.4, 2.6)], 'jog', tag='steps to the block')
    p.lmove('X1', t_set + 1.0, [(2.8, 1.75)], 'shuffle', tag='small defender on the big (baseline side)')
    seal(p, t_set + 1.9, t_set + 3.3)
    p.mark('seal', t_set + 1.9)
    t = r3(p.m['O1'].t + 0.1)
    p.hold_to(t)
    c = p.pass_('O2', 'O1', t, style='chest', mark='p_wing')
    p.mark('mismatch_post', c)
    return reg(p, end=c + 1.3)


def trans(pid, title):
    """transition cross-match: the offense runs in; the first defender back (the small X1) picks up the nearest man, the
    rim-running O5; the trailing big X5 takes the ball handler at the top = small on big on the block"""
    off = {'O1': (-1.8, 12.8), 'O2': (-3.9, 12.7), 'O3': (-6.3, 10.9), 'O4': (3.6, 12.2), 'O5': (1.0, 12.9)}
    de = {'X1': (0.4, 10.6), 'X2': (-3.4, 10.3), 'X3': (-5.0, 9.4), 'X4': (2.8, 10.0), 'X5': (-0.9, 12.0)}
    p = SCPlay(pid, title, off=off, de=de, sc=False, ball='O1', roles={'O5': 'Rim runner (the mismatch)'})
    p.dribble('O1', 0.0, 2.6, [(-1.2, 11.2), (-0.6, 9.4)], 'jog')
    p.lmove('O5', 0.0, [(1.6, 8.0), (2.75, 4.0), POST], 'sprint', tag='rim run')
    p.lmove('X1', 0.1, [(2.9, 7.8), (3.95, 4.6), (3.45, 3.35)], 'sprint', tag='first back: picks up the nearest man')
    p.act('X1', {'type': 'call', 'from': 0.4, 'to': 1.0, 'face': 'X5'})
    p.lmove('X5', 0.2, [(-0.8, 10.6), (-1.35, 8.55)], 'run', tag='trails: takes the ball')
    p.lmove('O4', 0.1, [(4.9, 9.0), (5.3, 6.5)], 'run', tag='fills the right wing')
    p.lmove('X4', 0.2, [(4.1, 8.2), (4.55, 5.95)], 'run', tag='matches')
    p.lmove('O2', 0.1, [(-5.0, 9.4), (-5.1, 7.0)], 'run', tag='fills the left wing')
    p.lmove('X2', 0.25, [(-4.2, 8.4), (-3.95, 6.35)], 'run')
    p.lmove('O3', 0.1, [(-6.5, 6.0), (-6.6, 1.35)], 'run', tag='runs the corner')
    p.lmove('X3', 0.2, [(-5.2, 6.0), (-4.3, 2.65)], 'run')
    p.guard('X1', 'O5', 1.2)
    p.guard('X5', 'O1', 1.2)
    p.mark('cross', 1.2)
    seal(p, p.m['O5'].t + 0.05, p.m['O5'].t + 1.6)
    p.mark('mismatch_post', p.m['O5'].t + 0.1)
    p.dribble_to(3.6)
    return reg(p, end=4.4)


def rot(pid, title):
    """a rotation leaves the wrong defender on the wrong man: O4 drives baseline, X5 (on O5) steps over to stop him, the
    small X1 drops from the top onto O5 (rotation); O4 kicks out to O1, X5 recovers to him = cross-matched"""
    off = dict(SC_OFF)
    de = {'X1': (-0.55, 8.35), 'X2': (-3.95, 6.35), 'X3': (-4.3, 2.65), 'X4': (4.55, 5.95), 'X5': (1.6, 2.15)}
    p = SCPlay(pid, title, off=off, de=de, sc=False, ball='O4', roles={'O5': 'Post player'})
    end = p.drive('O4', 0.4, [(5.25, 4.6), (4.6, 2.9), (3.7, 2.15)], 2.3)
    p.follow('X4', 'O4', 0.4, end + 0.3, stance='trail', lag=0.3, vmax=4.8, amax=7.5)
    p.lmove('X5', 1.15, [(2.6, 1.55), (3.25, 1.5)], 'run', tag='helps: stops the drive')
    p.lmove('X1', 1.25, [(1.0, 5.6), (1.9, 4.65)], 'run', tag='rotates down onto the big')
    p.lmove('O5', 0.95, [(2.8, 4.6)], 'jog', tag='steps away from the help')
    p.lmove('X3', 1.4, [(-2.2, 2.7)], 'shuffle')
    p.mark('rotate', 1.25)
    t = r3(end + 0.15)
    p.hold_to(t)
    c = p.pass_('O4', 'O1', t, style='overhead', arc=3.3, mark='p_kick')
    p.lmove('X5', t + 0.05, [(1.6, 2.4), (0.6, 4.2), front((-0.6, 9.35), 1.5)], 'run', tag='recovers to the guard')
    p.guard('X1', 'O5', t)
    tg = next(w[0] for w in p.m['X5'].wp if w[0] > t and ((w[1] + 0.6) ** 2 + (w[2] - 9.35) ** 2) ** 0.5 < 6.0)
    p.guard('X5', 'O1', r3(tg))
    p.mark('mismatch_post', c + 0.4)
    return reg(p, end=c + 1.6)


# ============================================================================================ CH2: READING THE THREAT
def read(pid, title):
    """the threat grows: O5 starts at the right elbow (far from the rim: manageable), walks down and seals deep on the
    block; the ball at the wing has an entry angle (X1 three-quarter high side), the swing to the top takes it away"""
    off = dict(SC_OFF, O5=(3.1, 5.6))
    de = dict(SC_DEF, X1=(2.3, 5.3))
    p = SCPlay(pid, title, off=off, de=de)
    p.hold_to(0.6)
    p.mark('elbow', 0.2)
    p.lmove('O5', 1.3, [(2.7, 4.0), POST], 'walk', tag='walks down to the block')
    p.lmove('X1', 1.45, [(1.95, 4.3), (1.85, 3.45)], 'shuffle', tag='stays on his top side')
    p.lmove('X1', p.m['O5'].t + 0.1, [three_quarter(POST, (5.3, 6.5), True, 0.85)], 'adjust', tag='three-quarter, high side')
    t_deep = r3(p.m['O5'].t + 0.05)
    seal(p, t_deep, t_deep + 2.6)
    p.mark('deep', t_deep)
    p.mark('angle', t_deep + 0.4)
    t = r3(t_deep + 1.3)
    p.hold_to(t)
    c = p.pass_('O4', 'O1', t, style='chest', mark='p_top')
    p.lmove('X1', t + 0.1, [front_spot(POST, (-0.6, 9.35), 0.8)], 'adjust', tag='fronts: the angle from the top is gone')
    p.lmove('X5', c + 0.05, [PRESS], 'adjust', tag='pressures the ball')
    p.lmove('X3', t, [(-1.7, 2.75)], 'shuffle', tag='help behind')
    p.mark('top', c)
    p.hold_to(c + 1.4)
    return reg(p, end=c + 1.5)


# ============================================================================================ CH6: PROTECTING THE POST
def front_post(pid, title, help_=True):
    """ball at the right wing: X1 FRONTS O5 legally (between ball and post), X4 pressures the ball. help_=True: X3 is the
    low man behind the front, the lob is gone, O4 swings to O1. help_=False: X3 stays home on the corner, O4 lobs over the
    front: layup."""
    p = SCPlay(pid, title)
    seal(p, 0.0, 2.6)
    p.lmove('X1', 0.1, [front_spot(POST, (5.3, 6.5), 0.75 if help_ else 1.4)], 'adjust', tag='fronts the post (legal)')
    p.lmove('X4', 0.15, [front((5.3, 6.5), 0.95)], 'adjust', tag='ball pressure')
    p.mark('front', 0.6)
    if help_:
        p.lmove('X3', 0.3, [(-0.25, 2.2)], 'shuffle', tag='low man behind the front')
        p.mark('help', 0.9)
        t = 2.1
        p.hold_to(t)
        c = p.pass_('O4', 'O1', t, style='chest', mark='p_swing')
        p.lmove('X5', c + 0.05, [PRESS], 'adjust', tag='pressures the ball')
        p.lmove('X1', t + 0.1, [three_quarter(POST, (-0.6, 9.35), True, 0.8)], 'adjust', tag='follows the ball')
        p.lmove('X3', t + 0.2, [(-2.6, 2.7)], 'shuffle')
        p.mark('lobgone', 1.3)
        return reg(p, end=c + 1.2)
    p.lmove('X3', 0.3, [(-4.6, 2.3)], 'adjust', tag='stays home: no help behind')
    p.mark('nohelp', 0.9)
    p.lmove('O5', 1.0, [(1.75, 1.85)], 'adjust', tag='pins the front and steps to the rim')
    t = 1.6
    p.hold_to(t)
    c = p.pass_('O4', 'O5', t, style='overhead', arc=3.0, mark='p_lob')
    p.lmove('X1', t + 0.35, [(2.35, 2.6)], 'run', tag='turns and chases: too late')
    p.layup('O5', c, finish=(1.0, 1.4))
    p.claim(type='open', player='O5', at='p_lob_c', min=0.7, says='front without help: the lob')
    return reg(p)


def three4(pid, title):
    """three-quarter: ball at the right wing, X1 on the HIGH side of O5; O4 dribbles down toward the corner and X1 steps
    over IN FRONT to the low side; O4 comes back up, X1 steps back over: the entry is never there. Legal, no contact."""
    p = SCPlay(pid, title)
    seal(p, 0.0, 4.8)
    p.lmove('X1', 0.1, [three_quarter(POST, (5.3, 6.5), True, 0.8)], 'adjust', tag='three-quarter, high side')
    p.mark('high', 0.5)
    p.dribble('O4', 0.6, 1.9, [(5.75, 4.6), (5.95, 3.4)], 'jog', mark='down')
    p.follow('X4', 'O4', 0.6, 2.3, stance='onball', lag=0.25, vmax=4.5)
    p.lmove('X1', 1.05, [(3.3, 2.95), three_quarter(POST, (5.95, 3.4), False, 0.8)], 'shuffle', tag='steps over in front: low side')
    p.mark('stepover', 1.05)
    p.dribble('O4', 2.3, 3.6, [(5.7, 4.9), (5.3, 6.4)], 'jog', mark='up')
    p.follow('X4', 'O4', 2.35, 4.0, stance='onball', lag=0.25, vmax=4.5)
    p.lmove('X1', 2.75, [(3.35, 3.0), three_quarter(POST, (5.3, 6.4), True, 0.8)], 'shuffle', tag='steps back over: high side')
    p.lmove('X3', 0.3, [(-1.8, 2.7)], 'shuffle', tag='weak-side support')
    t = 4.05
    p.dribble_to(t - 0.4)
    p.hold_to(t)
    c = p.pass_('O4', 'O1', t, style='chest', mark='p_swing')
    p.lmove('X5', c + 0.05, [PRESS], 'adjust', tag='pressures the ball')
    p.mark('denied', 3.8)
    return reg(p, end=c + 1.1)


def duckin(pid, title):
    """controlled denial, the risk: ball at the top, X1 denies on the HIGH side with his body in the lane; O5 seals him
    there and ducks in under him: bounce pass, layup"""
    off = dict(SC_OFF, O5=(2.75, 4.2), O1=(-0.2, 9.2))
    de = dict(SC_DEF, X1=(2.15, 4.95), X5=(-1.15, 8.4))
    p = SCPlay(pid, title, off=off, de=de, ball='O1')
    p.mark('deny', 0.2)
    p.dribble_to(1.1)
    p.lmove('O5', 0.9, [(2.0, 3.55), (1.45, 2.95)], 'adjust', tag='seals him high and ducks in under him')
    seal(p, 1.2, 2.9)
    p.lmove('X1', 1.0, [(2.35, 4.55)], 'adjust', tag='stuck on the high side')
    p.mark('duck', 1.2)
    t = 1.75
    p.hold_to(t)
    c = p.pass_('O1', 'O5', t, style='bounce', mark='p_duck')
    p.layup('O5', c, finish=(0.85, 1.55))
    p.lmove('X1', c - 0.1, [(1.75, 3.6), (1.45, 2.55)], 'run', tag='chases: too late')
    p.claim(type='open', player='O5', at='p_duck_c', min=0.7, says='denial beaten by the duck in')
    p.lmove('X3', 1.2, [(-1.7, 2.75)], 'shuffle', tag='help: late')
    return reg(p)


def illegal(pid, title):
    """mistake: X1 behind O5 pushes him with two hands in the back (illegal contact) as the ball comes to the wing: foul"""
    p = SCPlay(pid, title, de=dict(SC_DEF, X1=BEHIND))
    seal(p, 0.0, 2.4)
    p.lmove('X1', 0.2, [toward(POST, RIM, 0.64)], 'adjust', tag='behind: two hands in the back')
    p.act('X1', {'type': 'bump', 'from': 0.9, 'to': 1.8})
    p.mark('push', 0.9)
    p.hold_to(1.9)
    p.mark('foul', 1.9)
    return reg(p, end=2.8)


# ============================================================================================ CH7: PRE-SWITCH
def pre(pid, title, mirror=False, game=False, rev=False):
    """the offence wants O5 to screen for O1 (a switch would put the small X1 on O5). BEFORE the screen, X4 (the forward,
    on O4 at the right slot) calls SWITCH and takes O1; X1 takes O4 (they cross high-low). The ball screen comes on X4:
    X5 switches onto the ball, X4 stays on the roller = big on big. game=True: O1 kicks to O4, X1 closes out, contested."""
    off = {'O1': (0.0, 9.6), 'O2': (6.55, 1.35), 'O3': (-6.55, 1.35), 'O4': (4.4, 8.0), 'O5': (-2.4, 3.0)}
    de = {'X1': (0.0, 8.6), 'X2': (5.2, 2.35), 'X3': (-4.7, 2.5), 'X4': (3.5, 7.35), 'X5': (-1.75, 3.45)}
    p = SCPlay(pid, title, off=off, de=de, sc=False, ball='O1', mirror=mirror,
               roles={'O4': 'Forward (right slot)', 'O5': 'Screener (the big)'})
    p.dribble('O1', 0.0, 1.0, [(0.05, 9.65)], 'walk')
    sp = (-0.95, 8.45)
    p.lmove('O5', 0.3, [(-2.2, 5.6), sp], 'jog', tag='comes to screen')
    t_set = r3(p.m['O5'].t + 0.05)
    p.lmove('X5', 0.45, [(-1.2, 5.3), (-0.8, 7.1)], 'jog', tag='with the screener')
    ev = p.pre_switch('X4', 'X1', 'O4', 'O1', 0.5, spot_a=(0.05, 8.6), spot_b=closeout_spot((4.4, 8.0), 1.5),
                      via_a=[(2.0, 8.95)], via_b=[(1.7, 7.45)], kind_a='run', kind_b='run', b_delay=-0.05)
    p.mark('pre', 0.5)
    t_set = max(t_set, r3(ev['t_arrive'] + 0.25))
    p.m['O5'].hold(t_set + 0.75)
    p.dribble_to(t_set + 0.2)
    p.screen('O5', 'X4', t_set, t_set + 0.75, contact=r3(t_set + 0.3), kind='ball', label='screen')
    end = p.dribble('O1', t_set + 0.2, t_set + 1.6, [(-1.4, 9.85), (-2.45, 9.95)], 'jog', mark='contained')
    p.lmove('X4', t_set + 0.25, [(-0.45, 8.85)], 'shuffle', tag='hits the screen, stays with the roller')
    p.lmove('X5', t_set + 0.1, [(-2.2, 8.95)], 'shuffle', tag='switches onto the ball')
    p.guard('X5', 'O1', t_set + 0.3)
    p.guard('X4', 'O5', t_set + 0.3)
    p.switches.append({'t': r3(t_set + 0.3), 'pair': ['X4', 'X5'], 'kind': 'ball-screen switch (big for big)'})
    p.mark('switch', t_set + 0.3)
    p.lmove('O5', t_set + 0.8, [(-0.5, 6.4), (-0.6, 3.6)], 'run', tag='rolls')
    p.roll('O5', t_set + 0.8, t_set + 2.0)
    p.lmove('X4', p.m['X4'].t + 0.05, [(0.25, 6.6), (0.15, 4.05)], 'run', tag='big on big')
    p.lmove('X3', t_set + 1.0, [(-2.6, 2.8)], 'shuffle')
    p.mark('bigbig', t_set + 1.6)
    if rev:
        return pre_reverse(p, end)
    if not game:
        p.dribble_to(end + 0.4)
        return reg(p, end=end + 1.2)
    t = r3(end + 0.35)
    p.dribble_to(t - 0.35)
    p.hold_to(t)
    c = p.pass_('O1', 'O4', t, style='overhead', arc=3.3, mark='p_kick')
    p.lmove('X1', c - 0.1, [closeout_spot((4.4, 8.0), 0.9)], 'closeout', tag='closes out')
    triple(p, 'O4', c)
    p.miss('O4', r3(c + 0.75), hit=0.2, three=True)
    p.ball[-1]['contested'] = True
    p.act('X1', {'type': 'contest', 'from': r3(c + 0.55), 'to': r3(c + 1.35), 'face': 'O4'})
    p.mark('contested', c + 0.75)
    return reg(p, tail=0.4)


def pre_reverse(p, end):
    """V3 (owner 20 Dec): the pre-switch removes the mismatch inside, but the ball-screen switch leaves the REVERSE one:
    the big X5 on the quick guard O1 at the top. The defense closes the lane: X5 gives a cushion and keeps the drive in
    front, the off-ball defenders sit in the gaps (X1 from the slot, X3 low on the weak side, X4 at the rim), X2 low man
    ready. O1 drives middle, meets the wall, kicks to O4: X1 has anticipated it, runs out under control, contested."""
    O1_0 = p.m['O1'].at(end)
    p.dribble_to(end + 0.3)
    t0 = r3(end + 0.35)
    p.mark('rev', t0)
    # O5 clears from the dunker spot to the short corner (no 3-sec), X4 stays with him between him and the rim
    p.lmove('O5', t0 - 0.2, [(-2.9, 2.35)], 'jog', tag='clears to the short corner')
    p.lmove('X4', t0 - 0.1, [(-1.95, 2.45)], 'shuffle', tag='with the roller, rim side')
    # the lane closes before the drive
    cush = toward(O1_0, RIM, 1.75)
    p.lmove('X5', t0, [cush], 'adjust', tag='gives a cushion: the drive must stay in front')
    p.mark('cushion', t0 + 0.2)
    p.lmove('X1', t0 + 0.1, [(2.85, 6.55)], 'shuffle', tag='sinks to the gap, still in closeout range')
    p.lmove('X2', t0 + 0.15, [(4.25, 2.6)], 'shuffle', tag='low man ready')
    p.lmove('X3', t0 + 0.15, [(-3.1, 3.7)], 'shuffle', tag='weak-side help in the gap')
    p.mark('close', t0 + 0.7)
    td = r3(t0 + 1.0)
    dend = p.drive('O1', td, [(-1.55, 8.75), (-0.75, 7.55), (-0.25, 6.75)], r3(td + 1.25))
    # X5 retreats AHEAD of the drive (slides on the rim side of every point of the dribble path): contained, never beaten
    p.lmove('X5', td - 0.05, [(-1.2, 7.1), toward((-0.25, 6.75), RIM, 1.15)], 'shuffle', dur=1.4,
            tag='controls the drive: slides, stays in front')
    p.mark('drive', td)
    p.lmove('X1', td + 0.35, [(1.45, 6.45)], 'shuffle', tag='steps into the gap: shows the wall')
    p.lmove('X4', td + 0.45, [(-0.9, 3.4)], 'shuffle', tag='protects the rim')
    p.lmove('X3', td + 0.45, [(-2.55, 4.4)], 'adjust', tag='one step to the ball, not off the shooter')
    p.mark('wall', dend)
    t = r3(dend + 0.25)
    p.dribble_to(t - 0.3)
    p.hold_to(t)
    c = p.pass_('O1', 'O4', t, style='chest', mark='p_kick')
    p.lmove('X1', t - 0.05, [closeout_spot((4.4, 8.0), 0.9)], 'closeout', tag='anticipated the kick: runs out under control')
    p.lmove('X5', t + 0.1, [toward(p.m['O1'].pos, RIM, 1.1)], 'adjust', tag='back in front of his man')
    p.lmove('X3', t + 0.2, [(-4.6, 2.6)], 'shuffle', tag='recovers toward the corner')
    p.lmove('X4', t + 0.25, [(-2.2, 2.3)], 'adjust', tag='back to the roller')
    triple(p, 'O4', c)
    p.miss('O4', r3(c + 0.8), hit=0.2, three=True)
    p.ball[-1]['contested'] = True
    p.act('X1', {'type': 'contest', 'from': r3(c + 0.6), 'to': r3(c + 1.4), 'face': 'O4'})
    p.mark('contested', c + 0.8)
    return reg(p, tail=0.5)


# ============================================================================================ CH8: STAY (manageable)
def stay(pid, title, overreact=False):
    """the big X5 on the guard O1 at the top, far from the rim: X5 gives a cushion, X4 sits in the gap. O1 drives right,
    X5 stays in front, X4 steps in: a wall, contested pull-up, miss. overreact=True (mistake): X2 leaves the left-wing
    shooter to double O1 at 9 m: O1 passes to O2, open three."""
    p = SCPlay(pid, title, ball='O1', de=dict(SC_DEF, X5=(-0.55, 7.85), X4=(3.6, 5.95)))
    p.dribble('O1', 0.0, 0.9, [(-0.55, 9.4)], 'walk')
    p.mark('cushion', 0.3)
    seal(p, 0.0, 2.0)
    if overreact:
        p.lmove('X2', 0.6, [(-2.4, 8.6), (-1.35, 9.15)], 'run', tag='doubles a manageable mismatch')
        p.lmove('X5', 0.7, [(-0.45, 8.5)], 'adjust', tag='steps up: double')
        p.mark('double', 0.9)
        t = 1.55
        p.dribble_to(t - 0.35)
        c = catch_shoot(p, 'O1', 'O2', t, style='overhead', arc=3.2, says='the double left the shooter', mark='p_open',
                        contest=('X2', closeout_spot((-5.1, 7.0), 2.0), r3(t + 0.5)))
        return reg(p)
    end = p.drive('O1', 1.0, [(0.4, 8.9), (1.5, 7.7), (2.0, 6.7)], 2.4)
    p.follow('X5', 'O1', 1.0, end + 0.3, stance='onball', lag=0.22, vmax=4.6, amax=7.0)
    p.lmove('X4', 1.5, [(2.8, 5.75)], 'shuffle', tag='the help in the gap')
    p.mark('wall', 2.0)
    rel = r3(end + 0.5)
    p.miss('O1', rel, hit=0.2)
    p.ball[-1]['contested'] = True
    p.act('X5', {'type': 'contest', 'from': r3(end + 0.3), 'to': r3(end + 1.1), 'face': 'O1'})
    p.mark('contested', rel)
    p.lmove('X1', rel - 0.6, [(3.55, 2.65), (3.45, 1.7), (2.7, 1.55), (1.9, 2.0)], 'shuffle', tag='boxes out (around the baseline side)')
    p.lmove('X4', rel, [(4.35, 5.4)], 'shuffle', tag='back to his man')
    return reg(p, tail=0.5)


# ============================================================================================ CH9: HELP AND DOUBLES
def dig(pid, title, mirror=False, game=False):
    """post entry from the wing (X1 behind on the rim side): on the catch X4 (the passer's defender) DIGS at the ball, X3
    gives controlled post help (a step toward the ball, then back). O5 kicks back out to O4, X4 recovers, contested.
    game=True (possession 3): O4 swings to O1, X5 closes out, contested jumper, miss."""
    p = SCPlay(pid, title, mirror=mirror, de=dict(SC_DEF, X1=BEHIND))
    p.act('X1', {'type': 'face', 'face': 'O4', 'from': 0.0, 'to': 1.2})
    seal(p, 0.0, 1.0)
    t = 0.95
    p.hold_to(t)
    c = p.pass_('O4', 'O5', t, style='bounce', mark='p_post')
    p.lmove('X4', c - 0.3, [(2.5, 4.35)], 'run', tag='digs at the ball (off the passing lane)')
    p.mark('dig', c - 0.3)
    p.lmove('X3', c - 0.15, [(-1.3, 2.7)], 'shuffle', tag='controlled help: a step')
    p.mark('help', c - 0.15)
    t2 = r3(c + 0.75)
    p.hold_to(t2)
    c2 = p.pass_('O5', 'O4', t2, style='chest', mark='p_out', min_hold=0.6)
    p.lmove('X4', t2 + 0.05, [closeout_spot((5.3, 6.5), 1.0)], 'closeout', tag='recovers')
    p.lmove('X3', t2 + 0.1, [(-3.9, 2.6)], 'shuffle', tag='...and back')
    p.mark('recover', t2 + 0.05)
    if not game:
        triple(p, 'O4', c2, 1.0)
        p.hold_to(c2 + 1.2, pid='O4') if False else None
        return reg(p, end=c2 + 1.3, squareUp=False if mirror else None)
    t3 = r3(c2 + 0.8)
    p.hold_to(t3)
    c3 = p.pass_('O4', 'O1', t3, style='overhead', arc=3.0, mark='p_swing')
    p.lmove('X5', c3 - 0.1, [toward((-0.6, 9.35), (-3.0, 7.2), 0.95)], 'closeout', tag='closes out (top-side hand up)')
    triple(p, 'O1', c3)
    p.miss('O1', r3(c3 + 0.7), hit=0.2, three=True)
    p.ball[-1]['contested'] = True
    p.act('X5', {'type': 'contest', 'from': r3(c3 + 0.5), 'to': r3(c3 + 1.3), 'face': 'O1'})
    p.mark('contested', c3 + 0.7)
    return reg(p, tail=0.4, squareUp=False if mirror else None)


CORNER_OFF = dict(SC_OFF, O2=(6.6, 1.35), O3=(-6.6, 1.35))
CORNER_DEF = dict(SC_DEF, X2=(5.35, 2.25), X3=(-3.6, 2.65), X1=BEHIND)


def double(pid, title, mode='good'):
    """O2 in the RIGHT corner. Entry O4 -> O5 (X1 behind). mode:
      good     on his FIRST DRIBBLE X2 doubles from the baseline; O5 kicks to O2 in the corner; X4 rotates down to O2,
               X1 sprints out to O4, X3 sinks to the paint: everyone matched, contested.
      wrong    the same double, but X4 AND X3 both run at O2: O2 swings to O4, open three.
      abandon  X2 leaves the corner shooter on the catch (no dribble, no need): kick to O2, open three."""
    p = SCPlay(pid, title, off=CORNER_OFF, de=CORNER_DEF)
    p.act('X1', {'type': 'face', 'face': 'O4', 'from': 0.0, 'to': 1.2})
    seal(p, 0.0, 1.0)
    t = 0.95
    p.hold_to(t)
    c = p.pass_('O4', 'O5', t, style='bounce', mark='p_post')
    if mode == 'abandon':
        p.lmove('X2', c - 0.2, [(3.6, 3.05)], 'run', tag='leaves the corner shooter')
        p.mark('abandon', c - 0.2)
        t2 = r3(c + 0.8)
        catch_shoot(p, 'O5', 'O2', t2, style='chest', says='he left a shooter', mark='p_corner',
                    contest=('X2', closeout_spot((6.6, 1.35), 1.9), r3(t2 + 0.45)))
        return reg(p)
    d1 = p.dribble('O5', r3(c + 0.55), r3(c + 1.05), [(2.68, 2.25)], 'walk')
    p.mark('dribble', c + 0.55)
    p.lmove('X2', c + 0.5, [(3.5, 1.8)], 'run', tag='doubles on the first dribble, from the baseline')
    p.lmove('X1', c + 0.4, [(1.85, 2.75), (2.05, 3.3)], 'adjust', tag='traps the top side')
    p.mark('double', c + 0.55)
    p.lmove('X3', c + 0.6, [(-0.9, 2.55)], 'shuffle', tag='sinks: protects the rim')
    t2 = r3(d1 + 0.45)
    p.hold_to(t2)
    c2 = p.pass_('O5', 'O2', t2, style='overhead', arc=2.7, mark='p_corner')
    if mode == 'good':
        p.lmove('X4', t2 - 0.25, [(5.6, 3.6), closeout_spot((6.6, 1.35), 1.0)], 'run', tag='rotates down: nearest threat')
        p.lmove('X1', t2 + 0.05, [(3.4, 4.4), closeout_spot((5.3, 6.5), 1.1)], 'run', tag='recovers out to the shooter')
        p.guard('X4', 'O2', c2)
        p.guard('X1', 'O4', c2 + 0.4)
        p.guard('X2', 'O5', c2)
        p.mark('rotate', t2 - 0.25)
        triple(p, 'O2', c2, 1.0)
        t3 = r3(c2 + 1.0)
        p.hold_to(t3)
        p.mark('matched', t3)
        return reg(p, end=t3 + 0.6)
    # wrong: both X4 and X3 run at the corner, the wing is open
    p.lmove('X4', t2 - 0.2, [(5.6, 3.6), closeout_spot((6.6, 1.35), 1.0)], 'run', tag='rotates down')
    p.lmove('X1', t2 + 0.05, [(3.3, 3.1), (5.0, 2.6)], 'run', tag='also runs at the corner (wrong)')
    p.mark('twoonone', c2 + 0.3)
    p.guard('X1', 'O2', c2 + 0.3)
    p.guard('X2', 'O5', c2)
    p.guard('X4', 'O2', c2)
    t3 = r3(c2 + 0.75)
    catch_shoot(p, 'O2', 'O4', t3, style='overhead', arc=3.0, says='two on one shooter: the wing is open', mark='p_wing',
                contest=('X1', (5.0, 4.0), r3(t3 + 0.45)))
    return reg(p)


# ============================================================================================ CH10: COUNTERS
def counter_seal(pid, title):
    """the scram is coming: X4 calls it and runs in from the top side; O5 steps up and seals him HIGH as he arrives; O1 ->
    O4 (X1 is still on his way, closing out high), O4's entry comes from the low side: layup"""
    p = SCPlay(pid, title)
    p.deny_post('X1', 'O5', 0.0, 0.85, mode='three', high=True)
    p.hold_to(0.85)
    c = p.pass_('O4', 'O1', 0.85, style='chest', mark='p_away')
    p.lmove('X5', c + 0.05, [PRESS], 'adjust', tag='pressures the ball')
    ev = p.scram('X4', 'X1', post='O5', out='O4', t_call=r3(c - 0.35), via_init=[(2.65, 4.95)], post_spot=(2.45, 3.6),
                 via_small=[(3.65, 4.0), (4.25, 6.45)], out_spot=(4.7, 7.8), handoff=2.6, ball_at=(-0.6, 9.35), expect={'legal post': True})
    ta = ev['t_arrive']
    p.lmove('O5', ta - 0.35, [(2.8, 2.95)], 'adjust', tag='steps up into him: seal')
    seal(p, ta - 0.1, ta + 2.4, face='X4')
    p.mark('seal', ta - 0.1)
    t = r3(max(c + 0.9, ev['t_small_arrive'] + 0.1))
    p.hold_to(t)
    c2 = p.pass_('O1', 'O4', t, style='chest', mark='p_wing')
    t3 = r3(c2 + 0.55)
    p.hold_to(t3)
    p.lmove('O5', t3 - 0.25, [(3.05, 2.7)], 'adjust', tag='meets the pass')
    c3 = p.pass_('O4', 'O5', t3, style='bounce', mark='p_entry')
    p.lmove('X4', c3 - 0.3, [(2.1, 3.6)], 'adjust', tag='pinned on the top side')
    p.layup('O5', c3, finish=(1.15, 1.3))
    p.claim(type='open', player='O5', at='p_entry_c', min=0.75, says='sealed as he arrived')
    p.lmove('X3', 1.0, [(-2.4, 2.8)], 'shuffle', tag='low man')
    return reg(p)


def backdoor(pid, title, good=False):
    """after a good scram (ball at the top) X1 sprints out and OVERPLAYS O4 on the high side: O4 cuts backdoor, O1 lead
    bounce pass, the low man X3 is late: layup. good=True: X1 runs out under control (a closeout, not an overplay) and the
    low man X3 is ready in the lane: O4 cuts, X3 steps in, no pass; O4 empties to the corner, O1 reverses to O2."""
    p = SCPlay(pid, title)
    seal(p, 0.0, 0.9)
    p.deny_post('X1', 'O5', 0.0, 0.85, mode='three', high=True)
    p.hold_to(0.85)
    c = p.pass_('O4', 'O1', 0.85, style='chest', mark='p_away')
    p.lmove('X5', c + 0.05, [PRESS], 'adjust', tag='pressures the ball')
    out = (4.65, 7.25) if not good else closeout_spot((5.3, 6.5), 1.3)
    ev = p.scram('X4', 'X1', post='O5', out='O4', t_call=r3(c - 0.35), via_init=[(2.65, 4.95)], via_small=[(3.65, 4.0)],
                 post_spot=(2.2, 3.45), out_spot=out, handoff=2.6, ball_at=(-0.6, 9.35), small_kind='run')
    p.lmove('X3', 1.0, [(-2.6, 2.8)] if not good else [(-1.0, 2.55)], 'shuffle', tag='low man' + (': ready' if good else ''))
    to = ev['t_small_arrive']
    p.mark('overplay' if not good else 'control', to)
    if not good:
        p.lmove('O5', ev['t_arrive'] + 0.2, [(3.15, 1.75), (3.7, 1.15)], 'jog', tag='empties to the short corner')
        p.lmove('X4', ev['t_arrive'] + 0.3, [(2.6, 2.3), (2.95, 1.95)], 'shuffle', tag='follows him')
        p.lmove('O4', to + 0.15, [(4.6, 5.0), (3.2, 3.7), (1.2, 2.4)], 'cut', tag='backdoor cut')
        p.mark('cut', to + 0.15)
        p.lmove('X1', to + 0.3, [(4.0, 5.4), (2.9, 4.0), (1.85, 2.75)], 'run', tag='trails the cut')
        fin = (0.85, 1.6)
        tc = p.catch_on_run('O4', to + 0.5, fin, 2.4)
        cc = p.lead_pass('O1', 'O4', tc, style='bounce', mark='p_back')
        p.layup('O4', cc, finish=fin)
        p.lmove('X3', cc - 0.4, [(-0.6, 2.3)], 'run', tag='low man: late')
        p.claim(type='open', player='O4', at='p_back_c', min=0.9, says='overplay: backdoor')
        return reg(p)
    p.lmove('O4', to + 0.15, [(5.05, 5.75)], 'cut', tag='fakes the backdoor')
    p.mark('cut', to + 0.15)
    p.lmove('X1', to + 0.25, [toward(closeout_spot((5.3, 6.5), 1.3), RIM, 0.35)], 'adjust', tag='does not bite: stays between')
    p.lmove('X3', to + 0.25, [(-0.3, 2.4)], 'shuffle', tag='low man: ready for the backdoor')
    p.mark('covered', to + 0.6)
    p.lmove('O4', p.m['O4'].t + 0.15, [(5.35, 6.6)], 'jog', tag='back out')
    p.lmove('X3', p.m['X3'].t + 0.5, [(-2.6, 2.75)], 'shuffle', tag='back')
    t = r3(to + 2.2)
    p.hold_to(t)
    c2 = p.pass_('O1', 'O2', t, style='chest', mark='p_reverse')
    p.lmove('X2', t + 0.05, [front((-5.1, 7.0), 1.1)], 'closeout', tag='on the ball')
    return reg(p, end=c2 + 1.1)


def extra(pid, title):
    """after the scram X1 closes out HARD and late on O4: O4 rips, one hard dribble middle, X5 has to help from the top;
    O1 relocates left: kick, open three"""
    p = SCPlay(pid, title)
    seal(p, 0.0, 0.9)
    p.deny_post('X1', 'O5', 0.0, 0.85, mode='three', high=True)
    p.hold_to(0.85)
    c = p.pass_('O4', 'O1', 0.85, style='chest', mark='p_away')
    p.lmove('X5', c + 0.05, [PRESS], 'adjust', tag='pressures the ball')
    ev = p.scram('X4', 'X1', post='O5', out='O4', t_call=r3(c - 0.35), via_init=[(2.65, 4.95)], via_small=[(3.15, 3.35), (4.3, 4.6)],
                 post_spot=(2.2, 3.45), handoff=2.25, ball_at=(-0.6, 9.35))
    p.lmove('X3', 1.0, [(-2.4, 2.8)], 'shuffle', tag='low man')
    t = r3(ev['t_small_go'] + 0.45)
    p.hold_to(t)
    c2 = p.pass_('O1', 'O4', t, style='chest', mark='p_wing')
    p.mark('late', t)
    end = p.drive('O4', r3(c2 + 0.35), [(4.4, 6.9), (3.3, 6.7)], r3(c2 + 1.4))
    p.follow('X1', 'O4', c2 + 0.35, end + 0.3, stance='trail', lag=0.3, vmax=5.0, amax=8.0)
    p.lmove('O1', c2 - 0.1, [(-2.1, 9.3), (-3.6, 8.7)], 'jog', tag='relocates')
    p.lmove('X5', c2 + 0.6, [(1.4, 7.5)], 'run', tag='helps on the drive')
    p.mark('help', c2 + 0.6)
    t3 = r3(end + 0.3)
    catch_shoot(p, 'O4', 'O1', t3, style='chest', says='the extra pass after a late closeout', mark='p_extra',
                contest=('X5', closeout_spot((-3.6, 8.7), 2.2), r3(t3 + 0.4)))
    return reg(p)


def rescreen(pid, title):
    """after the scram (X4 on O5, X1 on O4) the offence screens again: O4 comes down and screens X4; O5 steps out to the
    elbow side; X4 and X1 switch = the small X1 is back on O5. The low man X3 is ready; O5 seals deep anyway and scores
    over the small defender (the offence still wins)."""
    p = SCPlay(pid, title, ball='O1', de=dict(SC_DEF, X4=(1.75, 3.45), X1=(4.75, 7.1), X5=PRESS))
    p.guard('X4', 'O5', 0.0)
    p.guard('X1', 'O4', 0.0)
    p.exchanges.append({'kind': 'scram (before the play)', 'init': 'X4', 'small': 'X1', 'post': 'O5', 'out': 'O4', 't_call': None,
                        'called': True, 't_go': 0.0, 't_arrive': 0.0, 't_small_go': 0.0, 't_small_arrive': 0.0, 'expect': {},
                        'before': True})
    p.dribble('O1', 0.0, 2.6, [(-0.6, 9.4)], 'walk')
    sp = (2.85, 3.95)
    p.lmove('O4', 0.4, [(4.4, 5.2), sp], 'jog', tag='re-screen')
    t_set = r3(p.m['O4'].t + 0.05)
    p.m['O4'].hold(t_set + 0.8)
    p.lmove('X1', 0.6, [(4.3, 6.2), (3.75, 4.85)], 'shuffle', tag='with the screener')
    p.lmove('O5', t_set + 0.05, [(3.2, 3.05), (3.6, 2.4)], 'jog', tag='steps out off the screen')
    hit = p.lmove('X4', t_set + 0.1, [(2.35, 3.35)], 'shuffle', tag='hits the re-screen')
    p.screen('O4', 'X4', t_set, t_set + 0.8, contact=r3(hit - 0.05), kind='off-ball', label='rescreen')
    p.act('X1', {'type': 'call', 'from': r3(t_set - 0.2), 'to': r3(t_set + 0.5), 'face': 'X4'})
    p.guard('X1', 'O5', t_set + 0.4)
    p.guard('X4', 'O4', t_set + 0.4)
    p.switches.append({'t': r3(t_set + 0.4), 'pair': ['X1', 'X4'], 'kind': 're-screen switch'})
    p.mark('switchback', t_set + 0.4)
    p.lmove('X1', t_set + 0.3, [(3.45, 3.25)], 'shuffle', tag='back on the big')
    p.lmove('O4', t_set + 0.85, [(4.4, 5.3), (5.3, 6.5)], 'jog', tag='pops back out')
    p.lmove('X4', t_set + 0.9, [(4.35, 5.6)], 'shuffle', tag='takes the shooter')
    p.lmove('X3', t_set + 0.4, [(-0.9, 2.55)], 'shuffle', tag='low man: ready')
    p.lmove('O5', p.m['O5'].t + 0.3, [(2.5, 2.45)], 'adjust', tag='seals deep, the small defender on his baseline side')
    seal(p, p.m['O5'].t, p.m['O5'].t + 1.5)
    p.lmove('X1', max(p.m['X1'].t + 0.2, p.m['O5'].t - 0.2), [(3.5, 2.05)], 'adjust', tag='sealed on the baseline side')
    p.mark('deep', p.m['O5'].t)
    t = r3(p.m['O5'].t + 0.45)
    p.dribble_to(t - 0.35)
    p.hold_to(t)
    c = p.pass_('O1', 'O5', t, style='overhead', arc=3.2, mark='p_entry')
    p.lmove('X3', c - 0.25, [(-0.3, 2.3)], 'run', tag='low man: digs, too late')
    p.layup('O5', c, finish=(1.25, 1.45))
    return reg(p)


# ============================================================================================ build
def build(only=None):
    L = [(scram, 'e2al60-scram', 'E2AL-060 the scram switch: call, front, sprint out'),
         (lambda a, b: scram(a, b, 'late'), 'e2al60-scram-late', 'E2AL-060 late scram: the post is alone'),
         (lambda a, b: scram(a, b, 'nocall'), 'e2al60-nocall', 'E2AL-060 mistake: no communication, two on the post'),
         (lambda a, b: scram(a, b, 'early'), 'e2al60-early', 'E2AL-060 mistake: he leaves before help arrives'),
         (pnr, 'e2al60-pnr', 'E2AL-060 pick and roll switch: small defender on the roller'),
         (offball, 'e2al60-offball', 'E2AL-060 off-ball screen switch: mismatch away from the ball'),
         (trans, 'e2al60-trans', 'E2AL-060 transition cross-match'),
         (rot, 'e2al60-rot', 'E2AL-060 rotation: the wrong defender on the wrong man'),
         (read, 'e2al60-read', 'E2AL-060 reading the threat: elbow to block, wing to top'),
         (front_post, 'e2al60-front', 'E2AL-060 legal front with weak-side help'),
         (lambda a, b: front_post(a, b, help_=False), 'e2al60-front-lob', 'E2AL-060 front without help: the lob'),
         (three4, 'e2al60-three4', 'E2AL-060 three-quarter: step over as the ball moves'),
         (duckin, 'e2al60-duckin', 'E2AL-060 denial beaten by the duck in'),
         (illegal, 'e2al60-illegal', 'E2AL-060 mistake: two hands in the back'),
         (pre, 'e2al60-pre', 'E2AL-060 pre-switch before the ball screen'),
         (lambda a, b: pre(a, b, rev=True), 'e2al60-prerev', 'E2AL-060 pre-switch: the reverse mismatch (big on a guard), lane closed'),
         (stay, 'e2al60-stay', 'E2AL-060 manageable mismatch: cushion, help in the gap'),
         (lambda a, b: stay(a, b, overreact=True), 'e2al60-overreact', 'E2AL-060 mistake: double team far from the rim'),
         (dig, 'e2al60-dig', 'E2AL-060 dig from the passer, controlled post help'),
         (double, 'e2al60-double', 'E2AL-060 selective double on the first dribble, rotation'),
         (lambda a, b: double(a, b, 'wrong'), 'e2al60-wrongrot', 'E2AL-060 mistake: two defenders on one shooter'),
         (lambda a, b: double(a, b, 'abandon'), 'e2al60-abandon', 'E2AL-060 mistake: abandoning the corner shooter'),
         (counter_seal, 'e2al60-seal', 'E2AL-060 counter: seal the initiator as he arrives'),
         (backdoor, 'e2al60-backdoor', 'E2AL-060 counter: backdoor against the overplay'),
         (lambda a, b: backdoor(a, b, good=True), 'e2al60-backdoor-ok', 'E2AL-060 run out under control, low man ready'),
         (extra, 'e2al60-extra', 'E2AL-060 counter: late closeout, extra pass'),
         (rescreen, 'e2al60-rescreen', 'E2AL-060 counter: the re-screen recreates the mismatch'),
         (lambda a, b: pnr(a, b, game=True), 'e2al60-g1', 'E2AL-060 game 1: pick and roll switch, then a clean scram'),
         (lambda a, b: pre(a, b, mirror=True, game=True), 'e2al60-g2', 'E2AL-060 game 2: a pre-switch, no mismatch'),
         (lambda a, b: dig(a, b, mirror=True, game=True), 'e2al60-g3', 'E2AL-060 game 3: help without an exchange'),
         (lambda a, b: scram(a, b, 'late', mirror=True), 'e2al60-g4a', 'E2AL-060 game 4: late scram, the post scores'),
         (lambda a, b: scram(a, b, 'good', mirror=True), 'e2al60-g4b', 'E2AL-060 game 4 corrected: early call, right moment'),
         ]
    if os.path.exists(os.path.join(HERE, 'plays-index.json')):
        ALL.update(json.load(open(os.path.join(HERE, 'plays-index.json'))))
    for f, pid, title in L:
        if only and pid not in only:
            continue
        f(pid, title)
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return ALL


if __name__ == '__main__':
    b = build(sys.argv[1:] or None)
    print(len(b), 'plays:', ', '.join(f"{k} {v['duration']:.1f}s" for k, v in b.items()))
