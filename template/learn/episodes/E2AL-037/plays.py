#!/usr/bin/env python3
"""E2A LEARN 037 - THE ELEVATOR SCREEN: every play of the lesson (game speed; the edit remaps time).

Built with the reusable elevator kit learn/lib/elevator.py (doors that close LEGALLY: one short step, still before the
chaser arrives, time-and-distance >= 2 normal steps) on stagger.chase / offball / spacing / mankit / playkit.
Left-side elevator, ball at the right slot:
  O1 passer . O2 shooter (starts on the baseline block, outside the lane) . O4 inside door . O5 outside door . O3 weak-side corner
  python3 learn/episodes/E2AL-037/plays.py        -> template/tactical/plays/e2al37-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, R4  # noqa: E402
from spacing import front  # noqa: E402
from elevator import ELPlay, START, DOOR_IN, DOOR_OUT, GAP, SLOT, TOP_R, UNDER, WEAK_C, GAP_Y, dist  # noqa: E402

ALL = {}
O4_0, O5_0 = (-1.45, 7.75), (-4.7, 7.45)        # the screeners walk into the doors from here
# V2 (QA S-3SEC, FIBA art. 26): the shooter waits OUTSIDE the lane (elevator.START, left block) and steps in under the
# rim only for the sell, then sprints out through the doors: total time in the restricted area < 2.8 s in every play.
SELL = (0.0, 1.4)                               # the set-up step: under the rim, toward the other block
SELL_DT = 0.6                                   # the sell starts this long before the doors are set (as in V1: go ~2.6 s)
# the run: from the sell, up the left lane line, THROUGH the gap, out to the slot
R_UP = [(-0.75, 2.05), (-1.9, 3.15), (-2.65, 4.45), (-2.95, 5.6), (-3.0, GAP_Y), (-3.02, 7.35)]
R_SLOT = R_UP + [SLOT]


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def triple(p, pid, c, dur=1.3):
    p.act(pid, {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + dur)})


def tcross(p, pid, y):
    """first time pid's track reaches y (going up)"""
    for w in p.m[pid].wp:
        if w[2] >= y:
            return w[0]
    return p.m[pid].wp[-1][0]


def setup(p, t_in=1.5, walk=True, sell=SELL, sell_t=None, doors=(DOOR_IN, DOOR_OUT)):  # noqa: F811
    """screeners walk into the OPEN doors (set at t_in), shooter sells toward the other block, plants: returns go"""
    if walk:
        for o, pt in (('O4', O4_0), ('O5', O5_0)):
            p.m[o].wp = [[0.0, R4(pt[0]), R4(pt[1])]]
            p.m[o].pos = pt
        p.lmove('O4', max(0.0, t_in - 1.25), [doors[0]], 'walk', tag='walks into the door')
        p.lmove('O5', max(0.0, t_in - 1.25), [doors[1]], 'walk', tag='walks into the door')
    p.mark('doors_open', t_in)
    t = sell_t if sell_t is not None else t_in - SELL_DT
    if dist(p.pos('O2', t), sell) > 0.05:
        p.lmove('O2', t, [sell], 'jog', tag='sells the other side')
    else:                                       # no sell (decoy already under the rim / the no-set-up mistake)
        p.m['O2'].hold(max(p.m['O2'].t, t + SELL_DT))
    p.mark('sell', t)
    go = p.plant('O2', p.m['O2'].t, 0.14)
    p.mark('go', go)
    return go


CH = dict(avoid=['X4', 'X5'], lag=0.3, vmax=5.3)


def chase_doors(p, x, o, t_from, t_to, stances, around='O5', **kw):
    """the chaser: through the open gap behind his man, then the closed wall: round the end of `around`"""
    side = {'O5': 'under', 'O4': 'under'}
    a = dict(CH)
    a.update(kw)
    avoid = [q for q in a.pop('avoid') + ['O4', 'O5'] if q != around]
    return p.chase(x, o, t_from, t_to, stances, screens=[around], side={around: side[around]}, avoid=avoid, **a)


def catch_shoot(p, pid, spot, end, says='', shoot=True, make=True, claim=1.4, passer='O1', style='chest', fl=None):
    fl = fl or (0.25 + dist(p.pos(passer, end), spot) / 11.0)
    rel = r3(end - fl + 0.12)
    p.hold_to(rel)
    d_ = dist(p.pos(passer, rel), spot)
    c = p.pass_(passer, pid, rel, style=style, fl=r3(min(fl, d_ / 7.2)) if style == 'chest' else None, mark='p_slot')
    triple(p, pid, c)
    if shoot:
        p.shot(pid, r3(c + 0.55), three=True, make=make)
        if claim:
            p.claim(type='open', player=pid, at='shot', min=claim, says=says)
    return rel, c


# =================================================================================================== TRAIL -> OPEN SHOT
def trail(pid, title):
    """X2 trails through the gap; the doors close (legal: still, X2 >= 2 steps away); X2 goes round the outside door;
    O2 catch and shoot at the slot"""
    p = ELPlay(pid, title)
    go, end, tc = base(p)
    doors(p, tc)
    rel = r3(end - (0.25 + dist(TOP_R, SLOT) / 11.0) + 0.12)
    chase_doors(p, 'X2', 'O2', 0.0, end + 1.6, [(0.0, 'ihip'), (end - 0.1, ('help', front(SLOT, 1.9)))], bump=0.25)
    catch_shoot(p, 'O2', SLOT, end, says='the doors closed: the defender went round the wall')
    p.lmove('X1', rel + 0.3, [(-0.6, 8.3)], 'shuffle', tag='helps toward the slot')
    return reg(p)



def doors(p, tc, chaser='X2', hit_in=True):
    """legal closing at tc + the two door screens (still from the closing, until they move again)"""
    ts = p.close_doors(tc, chaser)
    # the screen is counted from the moment both feet are still (+0.14 s: the 0.16 s track smoothing settles)
    p.set_at('O4', r3(ts + 0.14), 30.0, label='door_in', target=chaser, hit=hit_in)
    p.set_at('O5', r3(ts + 0.14), 30.0, label='door_out', target=chaser)
    return ts


def base(p, **kw):
    go = setup(p, **kw)
    end = p.cut('O2', go, R_SLOT, 'sprint', name='elevator', tag='through the doors to the slot')
    p.mark('cut', go)
    tc = tcross(p, 'O2', GAP_Y + 0.45)
    p.mark('through', tc)
    return go, end, tc


def reset(p, c, who='O2', to='O1', dt=1.2):
    p.hold_to(r3(c + dt))
    d = dist(p.pos(who, c + dt), p.pos(to, c + dt))
    p.pass_(who, to, r3(c + dt), style='chest', fl=r3(min(0.25 + d / 11.0, d / 7.0)), mark='p_reset')


# =================================================================================================== ANTICIPATION -> BACKDOOR
X2_SELL = (-0.85, 2.15)                         # V2: X2 follows the sell under the rim, then anticipates
X2_OVER = [(-2.1, 1.75), (-3.45, 2.55), (-4.3, 4.45), (-4.7, 5.9), (-4.6, 7.25), (-3.6, 7.85)]


def anticip(pid, title, force=False, entry=None):
    """X2 reads the elevator: he does not follow through the gap, he runs round the OUTSIDE early to beat O2 to the exit.
    O2 reads it before the doors: plant, backdoor to the rim (the paint is empty, the screeners are high): lob lead
    pass, layup. force=True: the mistake - O2 runs through anyway and forces a contested three over X2 (miss)."""
    p = ELPlay(pid, title, d0={'X2': (-2.15, 2.0), 'X5': (-5.4, 5.0)})
    go = setup(p)
    p.lmove('X2', p.marks['sell'], [X2_SELL], 'shuffle', tag='follows the sell')
    p.mark('cut', go)
    t_x = r3(go + 0.12)
    tx = p.lmove('X2', t_x, X2_OVER, 'run', tag='anticipates: round the outside to the exit')
    p.mark('jump', t_x)
    p.act('X2', {'type': 'face', 'face': 'O2', 'from': r3(tx - 0.1), 'to': r3(tx + 3.0)})
    if force:
        end = p.cut('O2', go, R_SLOT, 'sprint', name='elevator', tag='runs through anyway')
        p.lmove('X2', tx + 0.05, [front(SLOT, 0.95)], 'closeout', tag='waits at the exit')
        rel, c = catch_shoot(p, 'O2', SLOT, end, shoot=False)
        rim = p.miss('O2', r3(c + 0.55), hit=0.15)
        p.ball[-1]['contested'] = True
        p.mark('contest', c)
        p.lmove('X4', c, [(-0.6, 3.6), (0.35, 2.35)], 'run', tag='boxes the paint')
        p.act('X4', {'type': 'face', 'face': 'rim', 'from': r3(rim - 0.8), 'to': r3(rim + 0.55)})
        p.rebound('X4', r3(rim + 0.55))
        p.extra_act['X4'][-1]['face'] = 'rim'
        return reg(p)
    up = p.cut('O2', go, R_UP[:3], 'sprint', name='up', tag='starts up to the doors')
    p.mark('read', r3(up - 0.35))
    tp = p.plant('O2', up, 0.12)
    p.mark('plant', tp - 0.12)
    BD = [(-2.2, 3.55), (-1.45, 2.65)]
    p.cut('O2', tp, BD, 'cut', name='backdoor', tag='backdoor to the rim')
    p.mark('bd', tp)
    fin = (-0.55, 1.6)
    tc = p.catch_on_run('O2', tp + 0.15, fin, 2.35)
    c = p.lead_pass('O1', 'O2', tc, style='chest', mark='p_bd')
    p.layup('O2', c, finish=fin)
    p.lmove('X2', tx + 0.1, [(-3.2, 6.2), (-2.4, 4.6)], 'run', tag='too late: the backdoor is gone')
    p.lmove('X4', r3(c - 0.35), [(-1.05, 3.9)], 'shuffle', tag='helps late')
    p.teach('X2', tp, 30.0, 'anticipated the exit: beaten by the backdoor')
    p.claim(type='open', player='O2', at='p_bd_c', min=1.0, says='anticipation: backdoor, empty paint')
    return reg(p)


# =================================================================================================== SWITCH -> INTERIOR
def switch(pid, title, entry=False):
    """X4 jumps out to switch onto O2 at the exit; X2, caught on the wall, goes round the inside door and takes O4 on the
    HIGH side. O4 turns, keeps him on his back and steps down to the block: lob over the top, finish (interior mismatch)"""
    p = ELPlay(pid, title)
    if entry:
        p.m['O1'].wp = [[0.0, 0.6, 12.4]]
        p.m['O1'].pos = (0.6, 12.4)
        p.m['X1'].wp = [[0.0, 0.6, 10.4]]
        p.m['X1'].pos = (0.6, 10.4)
        p.dribble('O1', 0.3, 2.4, [(1.0, 10.6), TOP_R], kind='jog')
        p.lmove('X1', 0.3, [(0.95, 9.3), (0.9, 8.0)], 'shuffle', tag='picks up the ball')
        p.mark('entry', 0.3)
    go, end, tc = base(p, t_in=2.6 if entry else 1.5)
    doors(p, tc, hit_in=True)
    t_sw = r3(tc - 0.35)
    p.mark('switch', t_sw)
    p.lmove('X4', t_sw, [(-1.45, 6.6), (-2.3, 7.45)], 'run', tag='switches out to the shooter')
    p.guard('X4', 'O2', t_sw)
    chase_doors(p, 'X2', 'O2', 0.0, end + 0.6, [(0.0, 'ihip')], around='O4', bump=0.3)
    hit = [c for c in p.stagger['contacts'] if c['defender'] == 'X2']
    th = r3((hit[0]['t'] if hit else end) + 0.3)
    mv = p.m['X2']
    mv.wp = [w for w in mv.wp if w[0] <= th]
    mv.pos, mv.t = (mv.wp[-1][1], mv.wp[-1][2]), mv.wp[-1][0]
    p.guard('X2', 'O4', th)
    hi = p.lmove('X2', th, [(-1.45, 7.05)], 'shuffle', tag='switches onto the screener (high side)')
    rel, c = catch_shoot(p, 'O2', SLOT, end, shoot=False)
    s1 = p._screen_body('O4')
    s1['t_off'] = r3(hi + 0.02)
    t_seal = r3(hi + 0.1)
    p.act('O4', {'type': 'face', 'face': 'O2', 'from': r3(hi - 0.3), 'to': r3(t_seal + 0.3)})
    p.lmove('O4', t_seal, [(-2.3, 5.4), (-1.9, 3.75)], 'jog', tag='keeps him on his back, steps down to the block')
    p.lmove('X2', r3(t_seal + 0.25), [(-1.25, 6.0), (-1.0, 4.65)], 'jog', tag='sealed: on his back')
    p.mark('seal', t_seal)
    s2 = p._screen_body('O5')
    s2['t_off'] = r3(min(s2['t_off'], c + 0.3))
    p.lmove('O5', r3(c + 0.35), [(-4.7, 6.2), (-5.9, 4.9)], 'jog', tag='spaces to the short wing: clears the lane')
    p.lmove('X5', r3(c + 0.5), [(-5.0, 4.75)], 'shuffle', tag='follows')
    fin = (-1.0, 1.75)
    tc2 = p.catch_on_run('O4', t_seal + 0.2, fin, 2.1)
    c2 = p.lead_pass('O2', 'O4', tc2, style='chest', mark='p_post')
    p.layup('O4', c2, finish=fin)
    p.claim(type='open', player='O4', at='p_post_c', min=0.7, says='switch: interior mismatch, seal and score')
    return reg(p)


# =================================================================================================== AGGRESSIVE HELP -> SLIP
def help_(pid, title):
    """X5 leaves his screener and jumps hard to the exit to help on the shooter (two on the ball). O5 slips to the rim
    out of the wall: bounce pass, layup"""
    p = ELPlay(pid, title)
    go, end, tc = base(p)
    doors(p, tc, hit_in=True)
    chase_doors(p, 'X2', 'O2', 0.0, end + 1.4, [(0.0, 'ihip'), (end - 0.1, ('help', (-4.4, 7.25)))], bump=0.25)
    t_h = r3(end - 0.9)
    p.lmove('X5', t_h, [(-4.75, 7.1), (-4.15, 8.3)], 'run', tag='helps hard toward the shooter')
    p.mark('help', t_h)
    p.teach('X5', t_h, 30.0, 'leaves the screener to help on the shooter')
    rel, c = catch_shoot(p, 'O2', SLOT, end, shoot=False)
    t_go = r3(max(c, next(w[0] for w in p.m['X2'].wp if w[0] > tc and w[1] < -4.15) + 0.05))
    s2 = p._screen_body('O5')
    s2['t_off'] = r3(t_go - 0.05)
    p.lmove('O5', t_go, [(-3.1, 5.5), (-2.5, 3.9), (-1.7, 2.7)], 'cut', tag='slips to the rim')
    p.mark('slip', t_go)
    fin = (-0.75, 1.6)
    tc2 = p.catch_on_run('O5', c + 0.4, fin, 2.3)
    c2 = p.lead_pass('O2', 'O5', tc2, style='bounce', mark='p_slip')
    p.layup('O5', c2, finish=fin)
    p.lmove('X4', r3(c2 - 0.5), [(-1.3, 3.3)], 'run', tag='rotates late')
    p.claim(type='open', player='O5', at='p_slip_c', min=1.0, says='the help left the screener: the slip is open')
    return reg(p)


# =================================================================================================== HELP FROM THE PASSER -> KICK BACK
def kick(pid, title):
    """X1 sinks off the passer toward the shooter at the catch: the extra pass back to O1, open three"""
    p = ELPlay(pid, title)
    go, end, tc = base(p)
    doors(p, tc)
    chase_doors(p, 'X2', 'O2', 0.0, end + 1.4, [(0.0, 'ihip'), (end - 0.1, ('help', front(SLOT, 1.6)))], bump=0.25)
    rel, c = catch_shoot(p, 'O2', SLOT, end, shoot=False)
    p.lmove('X1', r3(rel + 0.1), [(-1.75, 7.55)], 'run', tag='leaves the passer: helps toward the shooter')
    p.mark('help', r3(rel + 0.1))
    p.lmove('O1', r3(rel + 0.25), [(0.85, 9.25)], 'jog', tag='relocates: opens the angle')
    t = r3(c + 0.75)
    p.hold_to(t)
    c2 = p.pass_('O2', 'O1', t, style='chest', mark='p_kick')
    triple(p, 'O1', c2)
    p.lmove('X1', r3(c2 - 0.05), [front((0.85, 9.25), 1.9)], 'closeout', tag='closes out late')
    p.shot('O1', r3(c2 + 0.55), three=True)
    p.claim(type='open', player='O1', at='shot', min=1.4, says='help from the passer: the extra pass')
    return reg(p)


# =================================================================================================== CONTINUE: PICK AND ROLL
def pnr(pid, title):
    """X2 fights round and recovers: catch, no shot. O5 follows the ball, ball screen on X2's middle side; O2 drives
    middle, X4 steps up, O5 rolls behind him: bounce pass, layup"""
    p = ELPlay(pid, title)
    go, end, tc = base(p)
    doors(p, tc, hit_in=False)
    p._screen_body('O4')['wall'] = False
    chase_doors(p, 'X2', 'O2', 0.0, end + 1.3, [(0.0, 'ihip'), (end - 0.1, ('help', front(SLOT, 0.95)))], bump=0.2, vmax=5.7)
    rel, c = catch_shoot(p, 'O2', SLOT, end, shoot=False)
    p.mark('recover', c)
    s1, s2 = p._screen_body('O4'), p._screen_body('O5')
    s1['t_off'] = r3(min(s1['t_off'], c - 0.25))
    s2['t_off'] = r3(min(s2['t_off'], c + 0.55))
    p.lmove('O4', r3(c - 0.2), [(-3.0, 4.6), (-5.2, 2.6), (-6.4, 1.9)], 'jog', tag='clears to the corner')
    p.lmove('X4', r3(c + 0.15), [(-2.4, 4.1), (-4.6, 2.3), (-5.6, 2.0)], 'jog', tag='goes with him')
    bs = (-2.3, 7.95)
    t_bs = r3(c + 2.0)
    p.lmove('O5', r3(c + 0.6), [(-2.5, 6.95)], 'jog', tag='follows the ball')
    p.set_at('O5', t_bs, t_bs + 1.0, bs, 'jog', target='X2', label='ballscreen')
    p.lmove('X5', r3(c + 0.9), [(-3.6, 6.0), (-1.85, 6.45)], 'shuffle', tag='drops with the screener')
    p.mark('bs', t_bs)
    t_d = r3(t_bs + 0.3)
    p.hold_to(t_d)
    p.lmove('O1', r3(t_d - 0.3), [(3.0, 8.4), (4.6, 6.6)], 'jog', tag='relocates: opens the middle')
    p.lmove('X1', r3(t_d - 0.15), [(2.7, 7.6), (3.9, 6.0)], 'shuffle', tag='follows')
    DR = [(-2.45, 9.15), (-1.45, 9.0), (-0.75, 8.0), (-0.45, 6.9)]
    p.drive('O2', t_d, DR, t_d + 2.1)
    p.mark('drive', t_d)
    hit = p.lmove('X2', r3(t_d - 0.05), [(-2.95, 7.55)], 'shuffle', tag='hits the ball screen')
    bsev = p._screen_body('O5', t_bs + 0.1)
    bsev['contact'], bsev['target'] = r3(hit - 0.05), 'X2'
    p.stagger['contacts'].append({'screener': 'O5', 'defender': 'X2', 't': r3(hit - 0.05), 'v': 1.4})
    p.lmove('X2', r3(hit + 0.15), [(-2.45, 7.2), (-1.6, 7.35), (-1.05, 7.55)], 'run', tag='goes under the screen: a step behind')
    t_under = next(w[0] for w in p.m['X2'].wp if w[0] > hit and w[1] > -1.75)
    t_roll = r3(max(t_bs + 1.0, t_under))
    p.lmove('O5', t_roll, [(-2.35, 6.6), (-1.95, 4.6), (-1.35, 3.0)], 'run', tag='rolls')
    p.roll('O5', t_roll, t_roll + 1.6)
    p.mark('roll', t_roll)
    p.lmove('X5', r3(t_d + 0.6), [(-0.1, 5.9)], 'run', tag='steps up to the ball')
    p.teach('X5', t_d + 0.6, 30.0, 'the help steps up to the ball: the roller is behind him')
    fin = (-0.55, 1.6)
    tc2 = p.catch_on_run('O5', t_roll + 0.4, fin, 2.3)
    c2 = p.lead_pass('O2', 'O5', tc2, style='bounce', mark='p_roll')
    p.layup('O5', c2, finish=fin)
    p.lmove('X5', r3(c2 + 0.05), [(-0.5, 3.3)], 'run', tag='turns to the roller')
    p.claim(type='open', player='O5', at='p_roll_c', min=1.0, says='continue: pick and roll after the elevator')
    return reg(p)


# =================================================================================================== VARIATIONS
def var_decoy(pid, title):
    """decoy cut: the shooter starts in the LEFT corner, runs the baseline as if to the other side (decoy), plants under
    the rim and comes back up through the doors: open shot (game situation 1)"""
    p = ELPlay(pid, title, d0={'X2': (-5.9, 2.2)})
    p.m['O2'].wp = [[0.0, -6.55, 1.45]]
    p.m['O2'].pos = (-6.55, 1.45)
    # V2 (S-3SEC): the decoy stops under the rim (not on the far block) and comes straight back up: < 2.8 s in the lane
    T_DEC = 2.45                                # V2: faster decoy, started later (go stays ~5.0 s as in V1)
    p.lmove('O2', T_DEC, [(-4.2, 1.05), (-1.6, 1.0), (-0.3, 1.25)], 'run', tag='decoy: runs the baseline')
    p.mark('decoy', T_DEC)
    p.chase('X2', 'O2', T_DEC - 0.1, p.m['O2'].t + 0.2, [(T_DEC - 0.1, 'ihip')], screens=[], avoid=['X4', 'X5', 'O4', 'O5'], lag=0.25, vmax=6.2)
    p.stop('X2', p.m['X2'].t)
    go, end, tc = base(p, t_in=p.m['O2'].t, sell=(-0.3, 1.25), sell_t=p.m['O2'].t)
    doors(p, tc)
    chase_doors(p, 'X2', 'O2', p.m['X2'].t, end + 1.6, [(0.0, 'ihip'), (end - 0.1, ('help', front(SLOT, 1.9)))], bump=0.25)
    rel, c = catch_shoot(p, 'O2', SLOT, end, says='decoy cut, doors closed: open shot')
    p.lmove('X1', rel + 0.3, [(-0.6, 8.3)], 'shuffle', tag='helps toward the slot')
    return reg(p)


def var_horns(pid, title, read='anticip'):
    """horns start + ball movement: O1 at the top, both screeners at the elbows; O1 dribbles to the right slot while the
    screeners slide down to the doors. Then X2 anticipates and the shooter goes backdoor (game situation 2)"""
    entry = {}
    p = ELPlay(pid, title, d0={'X2': (-2.15, 2.0), 'X5': (-5.4, 5.0), 'X1': (0.0, 8.9), 'X4': (-1.4, 5.0)})
    for o, pt in (('O1', (0.0, 9.9)), ('O4', (-2.45, 5.85)), ('O5', (2.45, 5.85))):
        p.m[o].wp = [[0.0, pt[0], pt[1]]]
        p.m[o].pos = pt
    p.m['X5'].wp = [[0.0, 1.7, 5.2]]
    p.m['X5'].pos = (1.7, 5.2)
    p.mark('horns', 0.0)
    p.dribble('O1', 0.4, 1.9, [(0.7, 9.6), TOP_R], kind='jog')
    p.lmove('X1', 0.45, [(0.9, 8.0)], 'shuffle', tag='follows the ball')
    p.mark('ballmove', 0.4)
    p.lmove('O4', 0.5, [DOOR_IN], 'walk', tag='slides to the door')
    p.lmove('O5', 0.3, [(0.0, 7.4), (-2.9, 7.75), DOOR_OUT], 'jog', tag='crosses to the door')
    p.lmove('X4', 0.6, [(-1.55, 5.75)], 'shuffle', tag='follows')
    p.lmove('X5', 0.45, [(0.6, 4.3), (-2.5, 3.9), (-4.6, 4.5), (-5.4, 5.0)], 'jog', tag='follows')
    go = setup(p, t_in=p.m['O5'].t + 0.1, walk=False)
    p.lmove('X2', p.marks['sell'], [X2_SELL], 'shuffle', tag='follows the sell')
    p.mark('cut', go)
    t_x = r3(go + 0.12)
    tx = p.lmove('X2', t_x, X2_OVER, 'run', tag='anticipates: round the outside to the exit')
    p.mark('jump', t_x)
    p.act('X2', {'type': 'face', 'face': 'O2', 'from': r3(tx - 0.1), 'to': r3(tx + 3.0)})
    up = p.cut('O2', go, R_UP[:3], 'sprint', name='up', tag='starts up to the doors')
    p.mark('read', r3(up - 0.35))
    tp = p.plant('O2', up, 0.12)
    p.mark('plant', tp - 0.12)
    p.cut('O2', tp, [(-2.2, 3.55), (-1.45, 2.65)], 'cut', name='backdoor', tag='backdoor to the rim')
    p.mark('bd', tp)
    fin = (-0.55, 1.6)
    tc = p.catch_on_run('O2', tp + 0.15, fin, 2.35)
    c = p.lead_pass('O1', 'O2', tc, style='chest', mark='p_bd')
    p.layup('O2', c, finish=fin)
    p.lmove('X2', tx + 0.1, [(-3.2, 6.2), (-2.4, 4.6)], 'run', tag='too late')
    p.lmove('X4', r3(c - 0.35), [(-1.05, 3.9)], 'shuffle', tag='helps late')
    p.teach('X2', tp, 30.0, 'anticipated the exit: beaten by the backdoor')
    p.claim(type='open', player='O2', at='p_bd_c', min=1.0, says='horns entry, anticipation: backdoor')
    return reg(p)


# =================================================================================================== MISTAKES
def m_moving(pid, title):
    """the doors close INTO the defender: X2 is tight on his hip, the screeners step together as he arrives and are still
    moving at the contact: offensive foul (the whistle stops the play; he is knocked to a stop, <= 10.5 m/s2)"""
    p = ELPlay(pid, title, d0={'X4': (-1.2, 5.95)})
    go, end, tc = base(p)
    chase_doors(p, 'X2', 'O2', 0.0, end, [(0.0, 'ihip')], lag=0.1, vmax=5.4)
    mv = p.m['X2']
    W = mv.wp
    k = next(i for i, w in enumerate(W) if i > 1 and w[0] > go and
             (lambda v: w[2] + v * v / 21.0 >= GAP_Y - 0.62)(math.hypot(w[1] - W[i - 1][1], w[2] - W[i - 1][2]) / (w[0] - W[i - 1][0])))
    a, b = W[k - 1], W[k]
    dt = b[0] - a[0]
    vx, vy = (b[1] - a[1]) / dt, (b[2] - a[2]) / dt
    mv.wp = W[:k + 1]
    px, py, t = b[1], b[2], b[0]
    V = math.hypot(vx, vy)
    while V > 0.05:
        nv = max(0.0, V - 10.5 * 0.04)
        f_ = nv / V
        vx, vy, V = vx * f_, vy * f_, nv
        px, py, t = px + vx * 0.04, py + vy * 0.04, t + 0.04
        mv.wp.append([R4(t), R4(px), R4(py)])
    mv.pos, mv.t = (px, py), t
    mv.followed = False
    door = 'O5' if px < GAP[0] else 'O4'
    # the doors swing in: their step peaks as he arrives (moving at the contact)
    t_c = r3(t - 0.12)
    p.close_doors(r3(t_c - 0.17), 'X2', label='doors')
    p.screen(door, 'X2', r3(t_c - 0.17), r3(t_c + 0.9), contact=t_c, kind='off-ball', legal=False, label='moving')
    p.mark('foul', t_c)
    p.mark('door', 0 if door == 'O5' else 1)
    mv.hold(t_c + 1.9)
    p.hold_to(t_c + 2.0)
    p.m['O2'].hold(t_c + 2.0)
    return reg(p, end=t_c + 2.2)


def contested(p, end, style='chest'):
    rel, c = catch_shoot(p, 'O2', SLOT, end, shoot=False, style=style)
    reset(p, c)
    p.mark('contested', c)
    return c


def m_wide(pid, title):
    """doors too far apart (3.2 m): nothing closes the gap, X2 follows him straight through: contested catch"""
    p = ELPlay(pid, title)
    din, dout = (-1.4, GAP_Y), (-4.6, GAP_Y)
    go, end, tc = base(p, doors=(din, dout))
    p.chase('X2', 'O2', 0.0, end + 1.6, [(0.0, 'ihip'), (end - 0.2, ('help', front(SLOT, 1.0)))], screens=[], avoid=['X4', 'X5', 'O4', 'O5'],
            lag=0.16, vmax=5.9)
    p.mark('wide', go + 0.5)
    contested(p, end)
    return reg(p)


def m_early(pid, title):
    """poor shooter timing: he leaves before the screeners are in place (they are still walking in): no doors, X2 stays
    attached"""
    p = ELPlay(pid, title)
    go, end, tc = base(p, t_in=4.0, sell_t=0.5)
    p.chase('X2', 'O2', 0.0, end + 1.6, [(0.0, 'ihip'), (end - 0.2, ('help', front(SLOT, 1.0)))], screens=[], avoid=['X4', 'X5', 'O4', 'O5'],
            lag=0.16, vmax=5.9)
    p.mark('early', go)
    contested(p, end)
    return reg(p)


def m_speed(pid, title):
    """predictable speed: no set-up, one jogging speed all the way: X2 stays on his hip, there is no room to close the
    doors legally, so they stay open and X2 follows through: contested"""
    p = ELPlay(pid, title)
    go = setup(p, sell=START)                   # V2: no sell at all (the mistake), straight up from the block
    end = p.cut('O2', go, R_SLOT[1:], 'jog', name='elevator', tag='one speed, no set-up')
    p.mark('cut', go)
    p.chase('X2', 'O2', 0.0, end + 1.6, [(0.0, 'ihip'), (end - 0.2, ('help', front(SLOT, 1.45)))], screens=[], avoid=['X4', 'X5', 'O4', 'O5'],
            lag=0.14, vmax=5.9)
    p.mark('attached', tcross(p, 'O2', GAP_Y))
    p.mark('contested', end)
    p.hold_to(end + 1.6)
    return reg(p)


def m_late(pid, title):
    """late pass: the doors work, he is open at the exit, but the passer holds the ball: X2 is back"""
    p = ELPlay(pid, title)
    go, end, tc = base(p)
    doors(p, tc)
    chase_doors(p, 'X2', 'O2', 0.0, end + 2.4, [(0.0, 'ihip'), (end + 0.4, ('help', front(SLOT, 0.95)))], bump=0.25)
    triple(p, 'O2', end, 1.4)
    p.mark('open', end)
    late = r3(end + 1.1)
    p.hold_to(late)
    c = p.pass_('O1', 'O2', late, style='chest', mark='p_slot')
    p.mark('late', late)
    reset(p, c)
    return reg(p)


def m_crowd(pid, title):
    """congestion: the weak-side player drifts up to the left wing and the passer dribbles toward the slot; their
    defenders come with them: three defenders around the exit, contested catch"""
    p = ELPlay(pid, title)
    go, end, tc = base(p)
    doors(p, tc)
    chase_doors(p, 'X2', 'O2', 0.0, end + 1.6, [(0.0, 'ihip'), (end - 0.1, ('help', front(SLOT, 1.9)))], bump=0.25)
    p.lmove('O3', 0.6, [(4.6, 3.8), (1.4, 5.6), (-0.75, 7.35)], 'jog', tag='drifts into the action')
    p.follow('X3', 'O3', 0.6, r3(go + 1.4), stance='straight', lag=0.3, vmax=4.5)
    p.dribble('O1', go + 0.2, go + 1.5, [(0.0, 9.1)], kind='jog')
    p.lmove('X1', go + 0.3, [(-0.35, 8.25)], 'shuffle', tag='comes with the ball')
    p.mark('crowd', go + 0.6)
    p.lmove('X3', r3(end - 0.45), [(-1.2, 6.5), (-2.4, 7.4)], 'run', tag='one more defender at the exit')
    contested(p, end)
    return reg(p)


def build(only=None):
    L = [(trail, 'e2al37-trail', 'E2AL-037 trail: doors close, catch and shoot'),
         (anticip, 'e2al37-anticip', 'E2AL-037 anticipation: backdoor'),
         (switch, 'e2al37-switch', 'E2AL-037 switch: interior mismatch'),
         (help_, 'e2al37-help', 'E2AL-037 aggressive help: the screener slips'),
         (kick, 'e2al37-kick', 'E2AL-037 help from the passer: kick back'),
         (pnr, 'e2al37-pnr', 'E2AL-037 continue: pick and roll'),
         (var_decoy, 'e2al37-decoy', 'E2AL-037 variation: decoy cut (game 1)'),
         (var_horns, 'e2al37-horns', 'E2AL-037 variation: horns + ball movement (game 2)'),
         (lambda a, b: switch(a, b, entry=True), 'e2al37-game3', 'E2AL-037 game 3: dribble entry, switch, interior'),
         (m_moving, 'e2al37-m-moving', 'E2AL-037 mistake: illegal moving screen'),
         (m_wide, 'e2al37-m-wide', 'E2AL-037 mistake: screeners too far apart'),
         (m_early, 'e2al37-m-early', 'E2AL-037 mistake: poor shooter timing'),
         (m_speed, 'e2al37-m-speed', 'E2AL-037 mistake: predictable speed'),
         (m_late, 'e2al37-m-late', 'E2AL-037 mistake: late pass'),
         (m_crowd, 'e2al37-m-crowd', 'E2AL-037 mistake: offensive congestion'),
         (lambda a, b: anticip(a, b, force=True), 'e2al37-m-force', 'E2AL-037 mistake: forcing the contested shot')]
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
