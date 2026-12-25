#!/usr/bin/env python3
"""E2A LEARN 033 - HOW TO ATTACK A BOX-AND-ONE DEFENSE: every play of the lesson (game speed; the edit remaps time).

Offense view of E2AL-032. The defence is the shared hybrid kit learn/lib/boxone.py (BoxPlay: ONE box rotation table +
the chaser via stagger.chase(), bump/show/stunt = logged temporary help, never a switch) - not re-invented here.
Coach frame: sx metres right of the basket line seen from half court, y metres from the baseline.
  O2 = TARGET scorer . X1 = CHASER on O2 . X2 top-left . X3 top-right . X4 low-left . X5 low-right

  python3 learn/episodes/E2AL-033/plays.py   -> template/tactical/plays/e2al33-*.json (+ plays-index.json)
"""
import copy, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, R4, SPOTS, RIM  # noqa: E402
from boxone import BoxPlay, box_spots, deny_spot, dist, mix  # noqa: E402
from spacing import front  # noqa: E402

ALL = {}
# V2 (13 Dec 2026, owner QA C-033-1 / SYS-1): the high post and the elbows sit ON / just above the free-throw line
# (FIBA restricted area: |x| <= 2.45, y <= 5.80, lines included). Episode-local copy: playkit.SPOTS is untouched.
S = dict(SPOTS, HIGH_POST=(0.0, 6.05), R_ELBOW=(2.75, 6.0), L_ELBOW=(-2.75, 6.0),
         R_CORNER=(6.95, 1.25), L_CORNER=(-6.95, 1.25))   # gev2 remake: corners 0.35 m behind the corner line (playkit 6.85 read as on the line)
TOP = (0.0, 8.9)


def reg(p, chapter=None, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'chapter': chapter, **meta}
    p.write()
    return p


def pass_box(p, a, b, t, key, onball=None, style='chest', over=None, react=None, mark=None, **kw):
    """pass + the box reacts while the ball is in the air"""
    past = kw.pop('past', None)
    c = p.pass_(a, b, t, style=style, mark=mark, **kw)
    t0 = p.ball[-1]['t0']
    if past:   # the pass goes past the hands of the passer's own (closing / digging) defender in its first 0.45 s
        p.ball[-1]['overTrap'] = list(past)
    if key is not None:
        p.box(t0, key, catch=c, onball=onball, over=over, react=react)
    return c


def triple(p, pid, c, dur=1.3):
    p.act(pid, {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + dur)})


def shoot(p, pid, c, wait=0.55, make=True, claim=1.2, says='', three=None, mark='shot', late=True):
    """catch-and-shoot. late=True: a closeout is arriving (the shot is flagged 'contested' for test-play: in this lesson
    no defender is passive, the shot beats a LATE closeout; the claim min is the real gap at the release)."""
    triple(p, pid, c)
    t = p.shot(pid, r3(c + wait), make=make, three=three, mark=mark)
    if late:
        p.ball[-1]['contested'] = True
    if claim:
        p.claim(type='open', player=pid, at=mark, min=claim, says=says)
    return t


def contest(p, x, t_shot, at, kind='closeout'):
    """a late closeout: x arrives at `at` around the release (hand up)"""
    e = p.lmove(x, max(p.m[x].t + 0.02, t_shot - 0.9), [at], kind, tag='late closeout')
    return e


def arrive(p, pid, t_end, pts, kind, tag, t_min=0.0):
    """V2 (13 Dec 2026): a move that ARRIVES at t_end (the V1 arrival = voice / edit anchor) from a new start point: the
    natural duration is measured on a scratch copy and the move starts that much earlier"""
    q = copy.deepcopy(p)
    t0 = max(t_min, q.m[pid].t + 0.02)
    d = q.lmove(pid, t0, pts, kind, tag=tag) - t0
    return p.lmove(pid, max(t_min, t_end - d), pts, kind, tag=tag)


def toward(a, b, d):
    L = dist(a, b) or 1
    return (r3(a[0] + (b[0] - a[0]) / L * d), r3(a[1] + (b[1] - a[1]) / L * d))


# =================================================================================================== CH1 RECOGNISE
REC = {'O1': TOP, 'O2': S['R_WING'], 'O3': S['L_WING'], 'O4': S['HIGH_POST'], 'O5': S['R_SHORT']}


def recog(pid, title):
    """the identification test: O2 cuts through the lane from the right wing to the left corner. ONLY his man follows
    him all the way (X1); the four box defenders stay on their spots (a man defence would follow every cutter)."""
    p = BoxPlay(pid, title, REC, key='TOP')
    p.mark('cut', 1.0)
    end = p.cut('O2', 1.0, [(3.6, 5.2), (1.4, 3.3), (-1.6, 2.0), (-4.6, 1.05), S['L_CORNER']], 'jog', name='through', tag='cuts through the lane')
    p.mark('through', end)
    p.hold_to(end - 0.4)
    # V2: the far top (X3) drops to the FT line on his side, below the high post (O4 now stands above the line)
    c = pass_box(p, 'O1', 'O3', end - 0.4, 'L_WING', onball='X2', mark='p_wing', over={'X3': (0.55, 5.45)})
    p.hold_to(c + 1.4)
    p.chase('X1', 'O2', 0.0, c + 1.4, [(0.0, 'deny'), (1.15, 'trail'), (end - 0.3, 'deny')], avoid=['X4', 'X5', 'X3'])
    return reg(p, chapter=1)


# =================================================================================================== CH2 GAPS
GAPS = {'O1': TOP, 'O2': S['R_WING'], 'O3': S['L_CORNER'], 'O4': (-0.2, 6.1), 'O5': S['R_SHORT']}


def gaps(pid, title):
    """the 4 v 4: O1 in the top gap, O4 in the high post (middle of the box), O5 in the short corner behind X5, O3 in the
    corner. Ball reversal: top -> left slot (dribble) -> corner -> slot -> high post. Every pass moves the box."""
    p = BoxPlay(pid, title, GAPS, key='TOP')
    p.dribble('O1', 1.2, 2.6, [S['L_SLOT']], 'jog', mark='dr')
    p.box(1.3, 'L_SLOT', onball='X2')
    c = pass_box(p, 'O1', 'O3', 2.95, 'L_CORNER', onball='X4', mark='p_corner', over={'X4': (-5.75, 0.95)})
    p.lmove('O1', c - 0.3, [(-0.6, 8.85)], 'jog', tag='relocates to the top')
    c = pass_box(p, 'O3', 'O1', c + 1.15, 'TOP', style='overhead', mark='p_back', past=['X4'], react={'X2': 0.4})
    p.lmove('O4', c - 0.9, [(0.0, 6.05)], 'adjust', tag='holds the gap')
    c = pass_box(p, 'O1', 'O4', c + 1.0, 'HIGH_POST', mark='p_hp', fl=0.4)   # V2: shorter pass (high post above the line)
    triple(p, 'O4', c, 1.4)
    p.hold_to(c + 1.5)
    m = p.marks
    p.chase('X1', 'O2', 0.0, c + 1.5, [(0.0, 'deny'), (m['p_corner'] + 0.2, 'straight'), (m['p_back'] + 0.3, 'deny'), (m['p_hp'], 'deny')])
    return reg(p, chapter=2)



# =================================================================================================== CH3 DECOY
DW = {'O1': TOP, 'O2': S['R_WING'], 'O3': S['R_CORNER'], 'O4': S['L_ELBOW'], 'O5': S['R_SHORT']}


def decoy_weak(pid, title):
    """O2 relocates from the right wing to the weak-side wing through the box; X1 has to go with him. O3 lifts into the
    wing he emptied; the ball side is 3 attackers + the high post against the box, no chaser to help."""
    p = BoxPlay(pid, title, DW, key='TOP')
    p.mark('clear', 0.8)
    end = p.cut('O2', 0.8, [(3.4, 5.6), (1.0, 4.3), (-1.6, 4.0), (-3.7, 4.7), S['L_WING']], 'jog', name='relocate', tag='relocates weak side')
    p.mark('cleared', end)
    lift = p.lmove('O3', 1.6, [(6.3, 3.6), (5.25, 6.6)], 'jog', tag='lifts to the wing')
    c = pass_box(p, 'O1', 'O3', max(end - 0.6, lift - 0.5), 'R_WING', onball='X3', mark='p_wing')
    # O4 flashes into the high post gap the wing pass opens (X2 sinks to the free-throw line: O4 stays above him)
    p.lmove('O4', c - 0.4, [(-0.9, 6.25)], 'jog', tag='fills the gap')
    c = pass_box(p, 'O3', 'O5', c + 1.15, 'R_SHORT', onball='X5', mark='p_short', style='bounce', over={'X5': (3.6, 1.75)}, react={'X5': 0.4})
    t = shoot(p, 'O5', c, wait=0.6, claim=None)
    p.lmove('X5', c + 0.05, [(3.85, 1.45)], 'shuffle', tag='contests')
    m = p.marks
    p.chase('X1', 'O2', 0.0, t + 1.0, [(0.0, 'deny'), (0.9, 'trail'), (end - 0.2, 'straight')], avoid=['X2', 'X3', 'X4', 'X5', 'O4'])
    return reg(p, chapter=3)


DB = {'O1': TOP, 'O2': S['L_CORNER'], 'O3': S['L_WING'], 'O4': S['HIGH_POST'], 'O5': S['R_WING']}


def decoy_base(pid, title):
    """O2 runs the baseline from the left corner to the right corner, under the box; X1 follows through the low
    defenders' space. The ball goes the other way: the left side now has room. O3 -> O4 in the high post."""
    p = BoxPlay(pid, title, DB, key='TOP')
    p.mark('run', 0.9)
    end = p.cut('O2', 0.9, [(-4.6, 0.75), (-1.6, 0.55), (1.6, 0.55), (4.6, 0.75), S['R_CORNER']], 'jog', name='baseline', tag='runs the baseline')
    p.mark('ran', end)
    c = pass_box(p, 'O1', 'O3', 2.2, 'L_WING', onball='X2', mark='p_wing', over={'X2': (-4.35, 6.0), 'X3': (0.45, 5.45)})
    p.lmove('O4', c - 0.5, [(-0.3, 6.05)], 'adjust', tag='slides into the gap')
    c = pass_box(p, 'O3', 'O4', max(c + 1.2, end - 0.3), 'HIGH_POST', mark='p_hp', past=['X2'], react={'X2': 0.3, 'X3': 0.3})
    t = shoot(p, 'O4', c, wait=0.5, claim=1.0, says='high post: the box pinches late')
    m = p.marks
    p.chase('X1', 'O2', 0.0, t + 1.0, [(0.0, 'deny'), (1.0, 'trail'), (end - 0.2, 'straight')], avoid=['X4', 'X5'])
    return reg(p, chapter=3)


# =================================================================================================== CH4 SCORER SCREENS
SC = {'O1': TOP, 'O2': (3.6, 3.6), 'O3': S['R_CORNER'], 'O4': S['L_ELBOW'], 'O5': S['L_SHORT']}
SCR_SPOT = (3.05, 6.35)


def scr_setup(p):
    """O2 walks up and sets a legal screen on X3 (the top-right box defender) for O3 lifting from the corner to the wing"""
    ev = p.set_at('O2', 1.75, 30.0, SCR_SPOT, 'jog', target='X3', label='scorer screens')
    p.mark('set', 1.75)
    up = p.lmove('O3', 1.9, [(6.4, 3.8), (5.2, 6.75)], 'cut', tag='lifts off the screen')
    p.mark('lift', 1.9)
    p.lmove('X3', 1.95, [(2.4, 6.85)], 'shuffle', tag='steps toward the wing: meets the screen')
    ev['contact'] = r3(p.m['X3'].t)
    p.mark('hit', p.m['X3'].t)
    return up


def scr_help(pid, title):
    """outcome 1: the chaser leaves O2 to help on the cutter (jumps at O3) - O2 pops back to the slot: open"""
    p = BoxPlay(pid, title, SC, key='TOP')
    up = scr_setup(p)
    p.m['X3'].hold(up + 0.2)
    pop = p.lmove('O2', up - 0.1, [(3.7, 7.25), (3.35, 8.5)], 'cut', tag='pops open')
    p.mark('pop', up - 0.1)
    c = pass_box(p, 'O1', 'O2', pop - 0.5, None, mark='p_pop', fl=0.45)
    t = shoot(p, 'O2', c, wait=0.45, claim=1.1, says='the chaser helped: the scorer pops open', three=True)
    p.lmove('X3', c + 0.1, [(1.75, 7.0)], 'shuffle', tag='recovers to his spot')
    p.chase('X1', 'O2', 0.0, t + 1.0, [(0.0, 'straight'), (1.0, ('help', (3.3, 5.1))), (2.0, ('help', (4.5, 6.0))), (c - 0.2, 'trail')], avoid=['X5', 'O3'], lag=0.3, k=22.0, amax=7.5)
    return reg(p, chapter=4)


def scr_stay(pid, title, game=False):
    """outcome 2: the chaser stays attached to O2 (top-locks the pop); X3 is hit by the screen and has to take the cutter
    alone - late: O3 catches at the wing with space"""
    p = BoxPlay(pid, title, SC, key='TOP')
    up = scr_setup(p)
    p.m['X3'].hold(up - 0.3)
    c = pass_box(p, 'O1', 'O3', up - 0.6, None, mark='p_wing')
    p.lmove('X3', c - 0.45, [(2.45, 6.0), (3.55, 5.65), (4.3, 6.3)], 'run', tag='around the screen: late closeout')
    t = shoot(p, 'O3', c, wait=0.5, claim=1.0, says='screened: the closeout is late', three=True)
    p.box(c - 0.6, 'R_WING', only=['X2', 'X4', 'X5'])
    p.chase('X1', 'O2', 0.0, t + 1.0, [(0.0, 'straight'), (1.0, ('help', (3.0, 4.7)))], avoid=['X5'], lag=0.3, k=22.0, amax=7.5)
    return reg(p, chapter=10 if game else 4)


def scr_swap(pid, title):
    """outcome 3 (a variation the defence may try, not the 032 rule): X3 and X1 start to EXCHANGE - X3 steps out to O2,
    X1 starts toward the cutter. Before the exchange is complete O2 slips to the rim: bounce pass, layup; X5 is late."""
    p = BoxPlay(pid, title, SC, key='TOP')
    p.set_at('O2', 1.55, 1.95, SCR_SPOT, 'jog', target='X3', label='slip', hit=False)
    p.mark('set', 1.55)
    p.lmove('O3', 1.7, [(6.4, 3.8), (5.2, 6.75)], 'cut', tag='lifts')
    p.lmove('X3', 1.7, [(2.7, 7.15)], 'shuffle', tag='steps out to take the screener')
    p.breaks(1.7, 4.4, 'exchange variation: chaser and X3 trade for a moment')
    slip = p.lmove('O2', 2.0, [(2.2, 4.6), (1.0, 2.8)], 'cut', tag='slips to the rim')
    p.mark('slip', 2.0)
    fin = (0.35, 1.6)
    tc = p.catch_on_run('O2', 2.2, fin, 2.35)
    c = p.lead_pass('O1', 'O2', tc, style='bounce', mark='p_slip')
    p.layup('O2', c, finish=fin)
    p.lmove('X5', c + 0.35, [(1.35, 2.25)], 'shuffle', tag='helps late')
    p.chase('X1', 'O2', 0.0, c + 1.2, [(0.0, 'straight'), (1.75, ('help', (3.85, 5.85))), (2.5, 'trail')], avoid=['X3', 'X5'], lag=0.3, k=22.0, amax=7.5)
    p.claim(type='open', player='O2', at='p_slip_c', min=0.85, says='slip before the exchange is complete')
    return reg(p, chapter=4)


# =================================================================================================== CH5 HIGH POST
HP = {'O1': S['R_SLOT'], 'O2': S['L_CORNER'], 'O3': S['L_WING'], 'O4': (-2.85, 3.6), 'O5': S['R_SHORT']}
FLASH_HP = [(-1.6, 5.1), (0.0, 6.05)]     # V2: from outside the lane (low post, |x| >= 2.6) to the high post above the FT line


def hp_base(p):
    """O4 flashes from the low post to the high post; O1 (right slot) hits him: the tops pinch in, the lows hold"""
    p.box(0.0, 'R_SLOT')
    fl = arrive(p, 'O4', 1.704, FLASH_HP, 'cut', 'flashes to the high post')   # V1 arrival 1.704 s kept
    p.mark('flash', 0.6)   # V1 mark kept (edit anchor); the run itself may start a little earlier
    c = pass_box(p, 'O1', 'O4', fl - 0.45, 'HIGH_POST', mark='p_hp')
    triple(p, 'O4', c, 0.9)
    return c


def hp_shot(pid, title):
    """read 1: nobody steps up (the tops pinch from behind, the lows stay home): face up, open shot"""
    p = BoxPlay(pid, title, HP, key='R_SLOT')
    c = hp_base(p)
    t = shoot(p, 'O4', c, wait=0.6, claim=1.0, says='nobody steps up: high-post jumper')
    p.chase('X1', 'O2', 0.0, t + 1.0, [(0.0, 'straight')])
    return reg(p, chapter=5)


def hp_short(pid, title, game=False):
    """read 2: the ball-side low defender (X5) steps up to the high post - hit the short corner behind him"""
    p = BoxPlay(pid, title, HP, key='R_SLOT')
    c = hp_base(p)
    p.lmove('X5', c + 0.05, [(0.95, 4.2)], 'run', tag='steps up')
    p.lmove('X4', c + 0.25, [(0.4, 2.2)], 'shuffle', tag='covers the rim')
    c2 = pass_box(p, 'O4', 'O5', c + 0.85, None, style='bounce', mark='p_short')
    t = shoot(p, 'O5', c2, wait=0.55, claim=1.4, says='the low defender stepped up: short corner')
    p.lmove('X5', c2 - 0.3, [(3.35, 1.85)], 'closeout', tag='recovers late')
    p.chase('X1', 'O2', 0.0, t + 1.0, [(0.0, 'straight')])
    return reg(p, chapter=10 if game else 5)


def hp_highlow(pid, title):
    """read 3: X5 steps up AND the other low defender (X4) slides over to the short corner: the rim is empty - O3
    dives from the weak wing behind him, high-low bounce pass, layup"""
    p = BoxPlay(pid, title, HP, key='R_SLOT')
    c = hp_base(p)
    p.lmove('X5', c + 0.05, [(0.95, 4.2)], 'run', tag='steps up')
    p.lmove('X4', c + 0.2, [(3.2, 1.65)], 'run', tag='slides over to the short corner')
    dv = p.cut('O3', c + 0.15, [(-3.9, 4.6), (-2.0, 2.4), (-0.9, 1.75)], 'cut', name='dive', tag='dives behind')
    p.mark('dive', c + 0.15)
    fin = (-0.3, 1.5)
    tc = p.catch_on_run('O3', c + 0.6, fin, 2.3)
    c2 = p.lead_pass('O4', 'O3', tc, style='bounce', mark='p_hl')
    p.layup('O3', c2, finish=fin)
    p.lmove('X5', c2 - 0.55, [(0.75, 2.75)], 'run', tag='drops back: late')
    p.claim(type='open', player='O3', at='p_hl_c', min=0.9, says='high-low: the rim was empty')
    p.chase('X1', 'O2', 0.0, c2 + 1.5, [(0.0, 'straight')])
    return reg(p, chapter=5)


def hp_kick(pid, title):
    """read 4: the top defender on the weak side (X2) sinks onto the high post - kick out to the weak-side shooter"""
    p = BoxPlay(pid, title, HP, key='R_SLOT')
    c = hp_base(p)
    p.lmove('X2', c + 0.05, [(-0.6, 4.4)], 'run', tag='sinks on the high post')
    c2 = pass_box(p, 'O4', 'O3', c + 0.85, None, mark='p_kick', past=['X2'])
    t = shoot(p, 'O3', c2, wait=0.55, claim=1.4, says='the top defender sank: weak-side shooter', three=True)
    p.lmove('X2', c2 - 0.35, [(-3.95, 6.35)], 'closeout', tag='closes out late')
    p.chase('X1', 'O2', 0.0, t + 1.0, [(0.0, 'straight')])
    return reg(p, chapter=5)


# =================================================================================================== CH6 OVERLOAD
OV = {'O1': TOP, 'O2': S['R_CORNER'], 'O3': S['R_WING'], 'O4': (-1.5, 6.0), 'O5': S['R_SHORT']}


def overload(pid, title):
    """wing (O3), corner (O2 + his chaser), short corner (O5), high post (O4): X5 cannot guard the short corner and help
    on the corner; the chaser is busy with O2. Wing -> short corner, X5 late, shot."""
    p = BoxPlay(pid, title, OV, key='TOP')
    c = pass_box(p, 'O1', 'O3', 1.0, 'R_WING', onball='X3', mark='p_wing', over={'X3': (4.2, 6.35)})
    c2 = pass_box(p, 'O3', 'O5', c + 1.3, 'R_SHORT', onball='X5', mark='p_short', style='bounce', past=['X3'],
                  over={'X5': (3.3, 1.85)}, react={'X5': 0.3})
    t = shoot(p, 'O5', c2, wait=0.5, claim=1.0, says='the low defender had to choose: short corner')
    p.chase('X1', 'O2', 0.0, t + 1.0, [(0.0, 'deny')], avoid=['X5', 'O5'])
    return reg(p, chapter=6)


def overload_rev(pid, title, game=False):
    """the box shifts and takes the overload away (X5 sits on the short corner, X4 slides, X2 sinks): don't force it -
    back to the top, O4 pops out to the weak-side slot, catch, open shot"""
    p = BoxPlay(pid, title, OV, key='TOP')
    c = pass_box(p, 'O1', 'O3', 1.0, 'R_WING', onball='X3', mark='p_wing', over={'X5': (3.45, 1.7), 'X4': (1.0, 2.3)})
    p.mark('taken', c + 0.4)
    c = pass_box(p, 'O3', 'O1', c + 1.25, 'TOP', mark='p_back', react={'X2': 0.35})
    p.lmove('O4', c - 0.9, [(-2.0, 6.2), (-4.7, 7.4)], 'cut', tag='pops to the weak side')
    c2 = pass_box(p, 'O1', 'O4', c + 1.0, 'L_WING', onball='X2', mark='p_rev', react={'X2': 0.3})
    t = shoot(p, 'O4', c2, wait=0.5, claim=1.0, says='reversal: the weak side is short', three=True)
    p.chase('X1', 'O2', 0.0, t + 1.0, [(0.0, 'deny'), (p.marks['p_back'], 'straight')], avoid=['X5', 'O5'])
    return reg(p, chapter=10 if game else 6)



# =================================================================================================== CH7 FREEING THE SCORER
ST_S1, ST_S2 = (-3.3, 2.55), (-4.05, 5.55)
ST_ROUTE = [(-4.95, 1.25), (-4.4, 2.0), (-4.3, 3.0), (-4.55, 4.35), (-4.95, 5.45), (-5.1, 6.6), (-5.05, 7.45)]
STG = {'O1': TOP, 'O2': (-5.75, 0.95), 'O3': S['R_WING'], 'O4': (-2.95, 4.6), 'O5': (-2.8, 1.4)}


def stagger(pid, title, T=0.0, end_pass=True):
    """O5 and O4 set a stagger for O2 (left short corner -> left wing). X1 fights OVER both screens (contacts from the
    physics). X2, whose area the wing is, bumps one step into O2's path and recovers. O2 catches with X1 arriving:
    not a clean look - he does not force it, swings it back. T = time offset (complete possession)."""
    p = BoxPlay(pid, title, STG, key='TOP') if T == 0 else pid
    p.set_at('O5', T + 1.3, 30.0, ST_S1, 'walk', target='X1', label='screen1')
    p.set_at('O4', T + 1.8, 30.0, ST_S2, 'walk', target='X1', label='screen2')
    go = T + 1.9
    p.mark('go', go)
    end = p.cut('O2', go, ST_ROUTE, 'cut', name='stagger', tag='comes off the stagger')
    p.bump('X2', go + 0.75, (-3.2, 6.6), (-2.55, 6.7), hold=0.25, what='bump')
    p.mark('bump', go + 0.75)
    fl = 0.25 + dist(p.pos('O1', end), ST_ROUTE[-1]) / 11.0
    rel = r3(end - fl + 0.1)
    p.hold_to(rel)
    c = p.pass_('O1', 'O2', rel, style='chest', mark='p_stag')
    p.box(rel, 'L_WING', only=['X4', 'X5', 'X3'], over={'X4': (-2.3, 3.15)})
    p.chase('X1', 'O2', T + 0.0, c + 1.6, [(T + 0.0, 'deny'), (go, 'hip'), (c - 0.35, ('help', front(ST_ROUTE[-1], 1.05)))],
            screens=['O5', 'O4'], side='over', avoid=['X4', 'X2', 'X5'], lag=0.16)
    triple(p, 'O2', c, 0.9)
    if end_pass:
        c2 = pass_box(p, 'O2', 'O1', c + 1.0, 'TOP', mark='p_swing', past=['X1'])
        p.hold_to(c2 + 0.8)
    p.claim(type='open', player='O2', at='p_stag_c', min=0.8, says='the scorer gets a touch: chaser arriving')
    return p if T else reg(p, chapter=7)


BD = {'O1': S['R_SLOT'], 'O2': S['L_WING'], 'O3': S['R_WING'], 'O4': S['R_CORNER'], 'O5': (-3.55, 0.65)}


def backdoor(pid, title):
    """X1 overplays the denial (top side). O2 steps up, plants and goes backdoor; bounce pass. X4 (low left) rotates
    over to stop him - O2 dumps it to O5 under the rim (X4 left him)."""
    p = BoxPlay(pid, title, BD, key='TOP')
    up = p.walk('O2', 0.5, [(-4.8, 7.6)], tag='steps up')
    tp = p.plant('O2', up, 0.12)
    p.mark('plant', tp)
    end = p.cut('O2', tp, [(-3.7, 5.4), (-3.0, 4.2)], 'cut', name='backdoor', tag='backdoor')
    tc = r3(end - 0.12)
    c = p.lead_pass('O1', 'O2', tc, style='bounce', mark='p_bd')
    p.lmove('X4', c - 0.35, [(-1.85, 2.45)], 'run', tag='rotates over')
    p.hold_to(c + 0.35)
    p.m['O2'].hold(c + 0.55)
    c2 = p.pass_('O2', 'O5', c + 0.4, style='bounce', fl=0.45, mark='p_dump')
    p.lmove('O5', c2 - 0.6, [(-2.6, 0.95)], 'adjust', tag='seals')
    p.layup('O5', c2, finish=(-0.6, 1.25))
    p.lmove('X5', c2 - 0.2, [(0.6, 1.95)], 'run', tag='helps late')
    p.claim(type='open', player='O5', at='p_dump_c', min=0.9, says='the low defender helped: dump-off')
    p.chase('X1', 'O2', 0.0, c2 + 0.5, [(0.0, ('lock', (-1.0, 8.6))), (tp + 0.15, 'trail')], avoid=['X2', 'X4'], lag=0.26)
    return reg(p, chapter=7)


SCH = {'O1': S['R_SLOT'], 'O2': S['R_SHORT'], 'O3': S['L_WING'], 'O4': (3.7, 2.6), 'O5': S['L_SHORT']}


def scr_chaser(pid, title):
    """O4 sets a pin-down ON THE CHASER. X1 is hit; the zone has to decide who takes O2 at the wing: X3 steps out
    (temporary help) - O4 opens into the elbow gap X3 left. Wing -> elbow, shot; X2 closes late."""
    p = BoxPlay(pid, title, SCH, key='R_SLOT')
    p.set_at('O4', 1.3, 30.0, (3.85, 3.3), 'adjust', target='X1', label='screens the chaser')
    go = 1.35
    p.mark('go', go)
    end = p.cut('O2', go, [(5.05, 1.9), (5.1, 3.6), (5.15, 5.4), S['R_WING']], 'cut', name='pin-down', tag='comes off the pin-down')
    rel = r3(end - 0.65)
    p.hold_to(rel)
    c = p.pass_('O1', 'O2', rel, style='chest', mark='p_wing', fl=0.45)
    e1, e2 = p.bump('X3', c - 0.5, (3.7, 6.6), (2.7, 6.8), hold=0.2, kind='run', back_kind='run', what='takes the scorer for a moment')
    p.box(rel, 'R_WING', only=['X2', 'X4', 'X5'], over={'X2': (0.35, 6.2)})
    p.chase('X1', 'O2', 0.0, c + 2.2, [(0.0, 'deny'), (go, 'hip'), (c, ('help', front(S['R_WING'], 1.0)))], screens=['O4'], side='over',
            avoid=['X5', 'X3'], lag=0.18, bump=0.2, amax=8.0)
    pop = p.lmove('O4', c - 0.2, [(2.7, 4.0), (1.3, 4.35)], 'cut', tag='opens into the gap')
    c2 = pass_box(p, 'O2', 'O4', c + 1.0, None, mark='p_elbow', past=['X3'])
    t = shoot(p, 'O4', c2, wait=0.5, claim=1.1, says='the zone helped on the scorer: the screener is open')
    p.lmove('X2', c2 - 0.2, [(0.55, 5.2)], 'closeout', tag='closes late')
    p.lmove('X5', c2 - 0.1, [(1.75, 3.35)], 'shuffle', tag='steps up late')
    return reg(p, chapter=7)


RL = {'O1': TOP, 'O2': S['R_WING'], 'O3': S['L_WING'], 'O4': S['L_CORNER'], 'O5': S['L_BLOCK']}


def relocate(pid, title):
    """O1 drives the right gap; the box collapses (X3 stunts, X5 steps up) and X1 sinks a step to help. O2 relocates
    from the wing to the corner, behind the collapse: kick-out, X1 recovers late."""
    p = BoxPlay(pid, title, RL, key='TOP')
    d = p.drive('O1', 0.8, [(0.2, 7.6), (0.5, 5.6)], kind='run', mark='drive')
    p.stunt('X3', 1.0, (1.3, 6.5), 'TOP', hold=0.35)
    p.lmove('X2', 1.1, [(-0.55, 6.25)], 'shuffle', tag='pinches the gap')
    p.lmove('X5', 1.45, [(1.55, 4.1)], 'run', tag='steps up on the drive')
    rl = p.lmove('O2', 1.3, [(6.0, 4.3), (6.95, 1.5)], 'cut', tag='relocates behind the help')  # gev2 remake: 0.35 m behind the corner line (was 6.8)
    p.mark('reloc', 1.3)
    p.hold_to(d + 0.45)
    c = p.pass_('O1', 'O2', d + 0.45, style='chest', mark='p_kick')
    t = shoot(p, 'O2', c, wait=0.5, claim=0.9, says='relocation: the chaser helped, the scorer moved', three=True)
    p.lmove('X5', c - 0.1, [(5.95, 1.95)], 'closeout', tag='closes out late')
    p.lmove('X2', c, [(-1.75, 7.0)], 'shuffle', tag='back to his spot')
    p.chase('X1', 'O2', 0.0, t + 1.0, [(0.0, 'deny'), (1.0, ('help', (3.9, 6.7))), (2.45, 'trail')], avoid=['X3', 'X5'], lag=0.5)
    return reg(p, chapter=7)


# =================================================================================================== CH8 SECONDARY CREATORS
CD = {'O1': TOP, 'O2': S['L_CORNER'], 'O3': S['R_CORNER'], 'O4': S['L_WING'], 'O5': S['R_SHORT']}


def creator_drive(pid, title):
    """O1 drives the gap between the two top defenders, draws both (X2 + X3 converge), X5 steps up: kick to the right
    corner, X5 closes out late. The chaser is glued to O2 and cannot help."""
    p = BoxPlay(pid, title, CD, key='TOP')
    d = p.drive('O1', 0.9, [(0.3, 7.4), (0.45, 5.6)], kind='run', mark='drive')
    p.lmove('X2', 1.1, [(-0.65, 6.1)], 'run', tag='draws: closes the gap')
    p.lmove('X3', 1.1, [(1.25, 6.0)], 'run', tag='draws: closes the gap')
    p.lmove('X5', 1.55, [(1.85, 3.8)], 'run', tag='steps up')
    p.hold_to(d + 0.45)
    c = p.pass_('O1', 'O3', d + 0.45, style='chest', mark='p_kick')
    t = shoot(p, 'O3', c, wait=0.5, claim=1.4, says='drew two: corner open', three=True)
    p.lmove('X5', c - 0.55, [(5.9, 1.7)], 'closeout', tag='closes out late')
    p.lmove('X3', c, [(2.9, 5.1)], 'shuffle', tag='rotates')
    p.lmove('X2', c, [(-0.4, 3.3)], 'shuffle', tag='rotates')
    p.chase('X1', 'O2', 0.0, t + 1.0, [(0.0, 'deny')], avoid=['X4'])
    return reg(p, chapter=8)


CE = {'O1': S['R_SLOT'], 'O2': S['L_WING'], 'O3': S['R_CORNER'], 'O4': (2.85, 4.75), 'O5': (-3.7, 0.7)}


def creator_elbow(pid, title):
    """O4 flashes to the right elbow and catches; X5 steps up to him. O5 cuts along the baseline behind X5's back: the
    big hits the cutter, bounce pass, layup. X4 helps late."""
    p = BoxPlay(pid, title, CE, key='R_SLOT')
    fl = arrive(p, 'O4', 1.353, [(2.35, 6.05)], 'cut', 'flashes to the elbow')   # V2: above the FT line; V1 arrival kept
    c = pass_box(p, 'O1', 'O4', fl - 0.35, 'HIGH_POST', mark='p_elbow', over={'X3': (3.25, 6.6), 'X2': (0.9, 6.0)}, fl=0.36, past=['X3'])
    triple(p, 'O4', c, 0.8)
    p.lmove('X5', c + 0.05, [(2.1, 4.35)], 'run', tag='steps up to the elbow')
    cut_ = p.cut('O5', c + 0.1, [(-2.4, 0.7), (-0.8, 0.75), (0.4, 0.95), (1.1, 1.25)], 'jog', name='baseline', tag='baseline cut')
    p.mark('bcut', c + 0.1)
    fin = (0.55, 1.45)
    tc = p.catch_on_run('O5', c + 0.4, fin, 2.0)
    c2 = p.lead_pass('O4', 'O5', tc, style='bounce', mark='p_base')
    p.layup('O5', c2, finish=fin)
    p.lmove('X4', c2 - 0.45, [(-0.35, 2.05)], 'run', tag='helps late')
    p.claim(type='open', player='O5', at='p_base_c', min=0.9, says='baseline cutter behind the step-up')
    p.chase('X1', 'O2', 0.0, c2 + 1.4, [(0.0, 'straight')])
    return reg(p, chapter=8)



# =================================================================================================== CH9 MISTAKES
MF = {'O1': TOP, 'O2': S['R_WING'], 'O3': S['L_CORNER'], 'O4': (-0.2, 6.1), 'O5': S['R_SHORT']}


def m_force(pid, title):
    """MISTAKE 1: forcing the pass to the denied scorer. X1 is in the lane: he jumps it and intercepts."""
    p = BoxPlay(pid, title, MF, key='TOP')
    p.chase('X1', 'O2', 0.0, 1.35, [(0.0, 'deny')])
    rel = 1.55
    p.hold_to(rel)
    ip = (3.45, 7.55)
    p.lmove('X1', 1.4, [ip], 'run', tag='jumps the lane')
    c = p.pass_('O1', 'X1', rel, style='chest', fl=0.5, mark='p_force')
    p.ball[-1]['intercept'] = True
    p.mark('steal', c)
    p.hold_to(c + 0.5)
    p.dribble('X1', c + 0.5, c + 1.3, [(3.2, 9.6)], 'jog', mark='break')
    p.lmove('O2', c - 0.1, [(4.4, 7.9)], 'adjust', tag='too late')
    return reg(p, chapter=9, end=c + 1.5)


MS = {'O1': TOP, 'O2': S['L_WING'], 'O3': S['R_WING'], 'O4': S['R_CORNER'], 'O5': S['L_CORNER']}


def m_stand(pid, title):
    """MISTAKE 2: four players standing and watching: O1 dribbles at the top, nobody moves; one pass, a contested shot"""
    p = BoxPlay(pid, title, MS, key='TOP')
    p.dribble_to(3.2)
    c = pass_box(p, 'O1', 'O3', 3.25, 'R_WING', onball='X3', mark='p_wing')
    triple(p, 'O3', c, 1.4)
    p.hold_to(c + 1.3)
    p.miss('O3', r3(c + 1.3), three=True)
    p.ball[-1]['contested'] = True
    p.act('X3', {'type': 'contest', 'from': r3(c + 1.1), 'to': r3(c + 2.0)})
    p.chase('X1', 'O2', 0.0, c + 3.0, [(0.0, 'deny'), (c - 0.6, 'straight')])
    return reg(p, chapter=9, end=c + 3.0)


def m_nohp(pid, title):
    """MISTAKE 3: nobody in the high post: the ball goes around the outside, the box stays compact, contested shot"""
    p = BoxPlay(pid, title, MS, key='TOP')
    c = pass_box(p, 'O1', 'O3', 0.9, 'R_WING', onball='X3', mark='p_1')
    c = pass_box(p, 'O3', 'O1', c + 1.1, 'TOP', mark='p_2')
    c = pass_box(p, 'O1', 'O2', c + 1.1, 'L_WING', onball='X2', mark='p_3') if False else c
    p.hold_to(c + 0.9)
    p.miss('O1', r3(c + 0.9), three=True)
    p.ball[-1]['contested'] = True
    p.lmove('X2', c - 0.1, [(-0.55, 7.75)], 'closeout', tag='contests')
    p.act('X2', {'type': 'contest', 'from': r3(c + 0.6), 'to': r3(c + 1.6)})
    p.chase('X1', 'O2', 0.0, c + 2.6, [(0.0, 'deny')])
    return reg(p, chapter=9, end=c + 2.6)


MD = {'O1': TOP, 'O2': S['R_CORNER'], 'O3': S['L_WING'], 'O4': S['R_WING'], 'O5': S['L_CORNER']}


def m_dribble(pid, title):
    """MISTAKE 4: too much dribbling: O1 goes side to side, the box shifts every time; he drives into the pinch and has
    to pick it up - the zone recovered"""
    p = BoxPlay(pid, title, MD, key='TOP')
    e = p.dribble('O1', 0.6, 2.0, [S['R_SLOT']], 'jog')
    p.box(0.7, 'R_SLOT', onball='X3')
    e = p.dribble('O1', e + 0.05, e + 2.2, [(0.0, 8.95), S['L_SLOT']], 'jog')
    p.box(e - 1.4, 'L_SLOT', onball='X2')
    e = p.dribble('O1', e + 0.05, e + 1.2, [(-0.9, 7.6), (-0.35, 6.75)], 'run')
    p.lmove('X2', e - 0.9, [(-0.9, 6.1)], 'shuffle', tag='pinches')
    p.lmove('X3', e - 0.9, [(0.55, 6.2)], 'shuffle', tag='pinches')
    p.hold_to(e + 1.4)
    p.mark('stuck', e)
    p.chase('X1', 'O2', 0.0, e + 1.4, [(0.0, 'deny')])
    return reg(p, chapter=9, end=e + 1.8)


MC = {'O1': TOP, 'O2': S['R_WING'], 'O3': S['L_WING'], 'O4': (-2.85, 4.1), 'O5': (2.9, 1.15)}


def m_crowd(pid, title):
    """MISTAKE 5: three players inside: O4 and O5 in the lane, O3 cuts in too. O1 drives into a crowd: no room, a
    forced floater over two defenders"""
    p = BoxPlay(pid, title, MC, key='TOP')
    # V2 (owner 13 Dec: taught mistakes trim the stay, no 3-second violation shown): the bigs step in from the blocks
    p.lmove('O4', 0.6, [(-0.75, 3.0)], 'adjust', tag='steps into the lane')
    p.lmove('O5', 0.7, [(1.0, 2.35)], 'adjust', tag='steps into the lane')
    p.lmove('O3', 0.5, [(-3.0, 5.4), (-1.7, 4.5)], 'jog', tag='cuts into the lane')
    d = p.drive('O1', 1.2, [(0.15, 7.4), (0.3, 5.0)], kind='run', mark='drive')
    p.lmove('X2', 1.5, [(-0.75, 5.6)], 'shuffle', tag='pinches')
    p.lmove('X3', 1.5, [(1.05, 5.7)], 'shuffle', tag='pinches')
    p.hold_to(d + 0.35)
    p.miss('O1', r3(d + 0.35))
    p.ball[-1]['contested'] = True
    p.act('X2', {'type': 'contest', 'from': r3(d + 0.2), 'to': r3(d + 1.1)})
    p.chase('X1', 'O2', 0.0, d + 2.0, [(0.0, 'deny'), (1.3, 'straight')])
    return reg(p, chapter=9, end=d + 2.0)


def m_rush(pid, title):
    """MISTAKE 6: one pass, a rushed contested three before the box has had to move"""
    p = BoxPlay(pid, title, MS, key='TOP')
    c = pass_box(p, 'O1', 'O3', 0.9, 'R_WING', onball='X3', mark='p_wing')
    triple(p, 'O3', c, 0.5)
    p.miss('O3', r3(c + 0.35), three=True)
    p.ball[-1]['contested'] = True
    p.act('X3', {'type': 'contest', 'from': r3(c + 0.1), 'to': r3(c + 1.1)})
    p.chase('X1', 'O2', 0.0, c + 2.6, [(0.0, 'deny')])
    return reg(p, chapter=9, end=c + 2.6)


# =================================================================================================== CH10 GAMES
G1 = {'O1': S['R_SLOT'], 'O2': S['R_WING'], 'O3': S['L_WING'], 'O4': (-2.9, 2.3), 'O5': S['R_SHORT']}   # V2: O4 waits on the block, outside the lane


def game1(pid, title):
    """POSSESSION 1 (decoy + high post): O2 clears through the lane to the left corner, X1 follows; O4 flashes to the
    high post and catches; X5 steps up; short corner, shot."""
    p = BoxPlay(pid, title, G1, key='R_SLOT')
    end = p.cut('O2', 0.7, [(3.6, 5.3), (1.4, 4.7), (-1.2, 4.7), (-3.6, 3.4), (-5.5, 1.6), S['L_CORNER']], 'jog', name='clear', tag='clears to the weak side')
    p.mark('clear', 0.7)
    fl = arrive(p, 'O4', 9.189, FLASH_HP, 'cut', 'flashes to the high post')   # V1 arrival kept
    p.lmove('O3', 1.4, [(-5.3, 7.6)], 'adjust', tag='spaces')
    p.dribble_to(fl - 0.9)
    c = pass_box(p, 'O1', 'O4', fl - 0.45, 'HIGH_POST', mark='p_hp')
    triple(p, 'O4', c, 0.9)
    p.lmove('X5', c + 0.05, [(0.95, 4.2)], 'run', tag='steps up')
    p.lmove('X4', c + 0.25, [(0.4, 2.2)], 'shuffle', tag='covers the rim')
    c2 = pass_box(p, 'O4', 'O5', c + 0.85, None, style='bounce', mark='p_short')
    t = shoot(p, 'O5', c2, wait=0.55, claim=1.4, says='possession 1: the low defender stepped up')
    p.lmove('X5', c2 - 0.3, [(3.35, 1.85)], 'closeout', tag='recovers late')
    p.chase('X1', 'O2', 0.0, t + 1.0, [(0.0, 'deny'), (0.8, 'trail'), (end - 0.3, 'straight')], avoid=['X4', 'X5', 'X3', 'X2'])
    return reg(p, chapter=10)


G2 = dict(SC)
G2['O1'] = S['L_SLOT']


def game2(pid, title):
    """POSSESSION 2 (the scorer screens): O1 brings it to the top; O2 screens the top defender X3 for O3 lifting to the
    wing; X1 stays attached, X3's bump is late: catch and shoot"""
    p = BoxPlay(pid, title, G2, key='L_SLOT')
    T = 1.3
    p.dribble('O1', 0.4, 1.3, [(0.6, 8.9)], 'jog')
    p.box(0.5, 'TOP')
    ev = p.set_at('O2', T + 1.75, 30.0, SCR_SPOT, 'jog', target='X3', label='scorer screens')
    up = p.lmove('O3', T + 1.9, [(6.4, 3.8), (5.2, 6.75)], 'cut', tag='lifts off the screen')
    p.mark('lift', T + 1.9)
    p.lmove('X3', T + 1.95, [(2.4, 6.85)], 'shuffle', tag='meets the screen')
    ev['contact'] = r3(p.m['X3'].t)
    p.m['X3'].hold(up)
    c = pass_box(p, 'O1', 'O3', up - 0.6, None, mark='p_wing')
    p.lmove('X3', c - 0.3, [(2.45, 6.0), (3.55, 5.65), (4.3, 6.3)], 'run', tag='around the screen: late closeout')
    t = shoot(p, 'O3', c, wait=0.5, claim=1.0, says='possession 2: the bump is late', three=True)
    p.box(c - 0.6, 'R_WING', only=['X2', 'X4', 'X5'])
    p.chase('X1', 'O2', 0.0, t + 1.0, [(0.0, 'straight'), (T + 1.0, ('help', (3.0, 4.7)))], avoid=['X5'], lag=0.3, k=22.0, amax=7.5)
    return reg(p, chapter=10)


def game3(pid, title):
    """POSSESSION 3 (patience): reversal (top -> wing -> top), a drive that collapses the box and a kick back to the wing,
    the ball comes back to the top; meanwhile the stagger for O2: X1 is caught on the screens, catch and shoot."""
    p = BoxPlay(pid, title, STG, key='TOP')
    c = pass_box(p, 'O1', 'O3', 0.7, 'R_WING', onball='X3', mark='p_1')
    c = pass_box(p, 'O3', 'O1', c + 1.1, 'TOP', mark='p_2')
    d = p.drive('O1', c + 0.45, [(0.4, 7.6), (0.7, 6.3)], kind='run', mark='drive')
    p.stunt('X3', c + 0.6, (1.25, 6.75), 'TOP', hold=0.3)
    p.lmove('X2', c + 0.6, [(-0.75, 6.65)], 'shuffle', tag='pinches')
    p.hold_to(d + 0.4)
    c = pass_box(p, 'O1', 'O3', d + 0.4, 'R_WING', onball='X3', mark='p_3', past=['X3'])
    p.lmove('O1', c - 0.2, [(-0.2, 8.85)], 'jog', tag='back to the top')
    c = pass_box(p, 'O3', 'O1', c + 1.0, 'TOP', mark='p_4')
    T = c - 1.85
    p.chase('X1', 'O2', 0.0, T, [(0.0, 'straight')], avoid=['X4'])
    stagger(p, 'g3', T=T, end_pass=False)
    cc = p.marks['p_stag_c']
    t = shoot(p, 'O2', cc, wait=0.5, claim=1.2, says='possession 3: the chaser is caught on a screen', three=True)
    return reg(p, chapter=10)


if __name__ == '__main__':
    only = sys.argv[1:]
    for f, pid, title in [
        (recog, 'recog', 'Recognise it: only his man follows'),
        (gaps, 'gaps', 'Stand in the gaps and reverse the ball'),
        (decoy_weak, 'decoy-weak', 'Decoy: the scorer relocates weak side'),
        (decoy_base, 'decoy-base', 'Decoy: baseline run, corner to corner'),
        (scr_help, 'scr-help', 'Scorer screens: the chaser helps, the scorer pops'),
        (scr_stay, 'scr-stay', 'Scorer screens: the chaser stays, the cutter is open'),
        (scr_swap, 'scr-swap', 'Scorer screens: exchange, the scorer slips'),
        (hp_shot, 'hp-shot', 'High post: nobody steps up'),
        (hp_short, 'hp-short', 'High post: low steps up, short corner'),
        (hp_highlow, 'hp-highlow', 'High post: the other low slides, high-low'),
        (hp_kick, 'hp-kick', 'High post: top sinks, kick out'),
        (overload, 'overload', 'Strong-side overload'),
        (overload_rev, 'overload-rev', 'Overload taken away: reverse the ball'),
        (stagger, 'stagger', 'Freeing the scorer: stagger screens'),
        (backdoor, 'backdoor', 'Freeing the scorer: backdoor'),
        (scr_chaser, 'scr-chaser', 'Freeing the scorer: screen the chaser'),
        (relocate, 'relocate', 'Freeing the scorer: relocate after help'),
        (creator_drive, 'creator-drive', 'Secondary creator: drive and kick'),
        (creator_elbow, 'creator-elbow', 'Secondary creator: elbow to baseline cutter'),
        (m_force, 'm-force', 'Mistake: forcing the pass to the scorer'),
        (m_stand, 'm-stand', 'Mistake: four players standing'),
        (m_nohp, 'm-nohp', 'Mistake: nobody in the high post'),
        (m_dribble, 'm-dribble', 'Mistake: too much dribbling'),
        (m_crowd, 'm-crowd', 'Mistake: three players inside'),
        (m_rush, 'm-rush', 'Mistake: rushed contested shot'),
        (game1, 'game1', 'Possession 1: decoy, high post, short corner'),
        (game2, 'game2', 'Possession 2: the scorer screens'),
        (game3, 'game3', 'Possession 3: patience, then the scorer'),
    ]:
        if only and pid not in only:
            continue
        f('e2al33-' + pid, title)
    idx = os.path.join(HERE, 'plays-index.json')
    old = json.load(open(idx)) if (only and os.path.exists(idx)) else {}
    old.update(ALL)
    json.dump(old, open(idx, 'w'), indent=1)
    print(len(ALL), 'plays')
