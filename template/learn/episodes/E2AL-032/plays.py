#!/usr/bin/env python3
"""E2A LEARN 032 - THE BOX-AND-ONE DEFENSE: every play of the lesson (game speed; the edit remaps time).

Built with the reusable hybrid kit learn/lib/boxone.py (BoxPlay: box zone table + chaser via stagger.chase()).
Coach frame: sx metres to the right of the basket line seen from half court, y metres from the baseline.
  X1 = CHASER on the target O2 . X2 top-left . X3 top-right . X4 low-left . X5 low-right

  python3 learn/episodes/E2AL-032/plays.py   -> template/tactical/plays/e2al32-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, R4, SPOTS  # noqa: E402
from boxone import BoxPlay, box_spots, deny_spot, dist  # noqa: E402

ALL = {}
S = SPOTS


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def pass_box(p, a, b, t, key, onball=None, style='chest', over=None, react=None, mark=None, only=None, **kw):
    """pass + the box reacts while the ball is in the air"""
    c = p.pass_(a, b, t, style=style, mark=mark, **kw)
    t0 = p.ball[-1]['t0']
    p.box(t0, key, catch=c, onball=onball, over=over, react=react, only=only)
    return c


# =================================================================================================== SETS
# SET_A: target O2 on the right wing, O1 top, O3 left wing, O4 right corner, O5 left short corner
SET_A = {'O1': S['TOP'], 'O2': S['R_WING'], 'O3': S['L_WING'], 'O4': S['R_CORNER'], 'O5': S['L_SHORT']}
GAP_R = (3.0, 6.35)        # X3 shading the gap between the target on the right wing and the top (box R_WING override)


def shoot(p, pid, c, make=False, three=None, dt=0.55, claim=None, says='', contested=False, lat=0.25):
    p.act(pid, {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + dt)})
    rel = r3(c + dt)
    if make:
        t = p.shot(pid, rel, three=three)
    else:
        t = p.miss(pid, rel, hit=0.12, hitLat=lat, three=three)
    if contested:
        p.ball[-1]['contested'] = True
    if claim is not None:
        p.claim(type='open', player=pid, at='shot', min=claim, says=says)
    return rel, t


# =================================================================================================== CH3: DENY
def deny(pid, title):
    """O2 works to get open on the right wing (in, plant, out); X1 denies (hand in the lane); O1 swings it to the left
    wing instead, then back to the top: the target never catches"""
    p = BoxPlay(pid, title, SET_A, key='TOP')
    p.walk('O2', 0.5, [(4.3, 5.4)])
    go = p.plant('O2', p.m['O2'].t)
    p.mark('vcut', go)
    p.cut('O2', go, [(5.55, 7.6)], 'cut', name='v-cut')
    c = pass_box(p, 'O1', 'O3', r3(go + 0.55), 'L_WING', onball='X2', mark='p_left')
    p.walk('O2', c + 0.3, [(5.2, 6.4)])
    c2 = pass_box(p, 'O3', 'O1', c + 1.4, 'TOP', mark='p_top')
    p.walk('O2', c2 - 0.6, [(4.6, 5.6)])
    g2 = p.plant('O2', p.m['O2'].t)
    p.cut('O2', g2, [(5.35, 7.45)], 'cut', name='v-cut 2')
    p.mark('vcut2', g2)
    p.hold_to(p.m['O2'].t + 1.0)
    m = p.marks
    p.chase('X1', 'O2', 0.0, p.tb, [(0.0, 'deny'), (m['p_left_c'] - 0.2, 'straight'), (m['p_top'] - 0.1, 'deny')], lag=0.18)
    return reg(p, chapter=3)


# =================================================================================================== CH3: ATTACHED
SET_B = {'O1': S['TOP'], 'O2': S['R_WING'], 'O3': S['L_WING'], 'O4': S['R_CORNER'], 'O5': S['L_CORNER']}
BASE_CUT = [(5.4, 4.6), (4.35, 1.6), (2.4, 0.75), (0.0, 0.62), (-2.4, 0.75), (-4.2, 1.05)]


def attach(pid, title):
    """O2 runs the baseline from the right wing to the left short corner, under the box; X1 stays on his hip all the
    way; the ball goes to the left wing as he arrives and X1 is already denying"""
    p = BoxPlay(pid, title, SET_B, key='TOP')
    p.walk('O2', 0.4, [(5.3, 6.2)])
    go = p.plant('O2', p.m['O2'].t)
    p.mark('cut', go)
    end = p.lmove('O2', go, BASE_CUT, 'run', vmax=4.5, tag='baseline cut')
    p.cuts.append({'player': 'O2', 'kind': 'baseline cut', 't0': r3(go), 't1': r3(end)})
    p.mark('under', go + (end - go) * 0.5)
    c = pass_box(p, 'O1', 'O3', r3(end - 0.5), 'L_WING', onball='X2', mark='p_left')
    p.hold_to(c + 1.5)
    p.chase('X1', 'O2', 0.0, p.tb, [(0.0, 'deny'), (go + 0.15, 'hip'), (end + 0.3, 'deny')], lag=0.15, avoid=['X4', 'X5'], amax=8.0, vmax=4.85)
    return reg(p, chapter=3)


# =================================================================================================== CH3/8: CATCH, CONTEST, REBOUND
def contest(pid, title):
    """O2 beats the denial by a step and catches deep on the right wing; X1 is there (closes tight, high hands); X3
    shades the gap. Contested three, miss: the box boxes out the nearest attacker in its area, X1 boxes out O2, X5 rebounds."""
    p = BoxPlay(pid, title, SET_A, key='TOP')
    p.walk('O2', 0.4, [(4.4, 5.5)])
    go = p.plant('O2', p.m['O2'].t)
    p.mark('vcut', go)
    p.cut('O2', go, [(5.9, 8.2)], 'cut', name='v-cut')
    c = pass_box(p, 'O1', 'O2', r3(go + 0.75), 'R_WING', over={'X3': GAP_R}, mark='p_catch')
    rel, rim = shoot(p, 'O2', c, make=False, three=True, dt=0.6, contested=True)
    # crashers at the release
    p.lmove('O4', rel + 0.1, [(5.3, 2.3), (4.3, 2.0)], 'run', tag='crash')
    p.lmove('O5', rel + 0.1, [(-3.2, 1.6), (-2.5, 1.9)], 'run', tag='crash')
    p.lmove('O3', rel + 0.15, [(-3.6, 5.6), (-2.9, 4.6)], 'run', tag='crash')
    p.lmove('O1', rel + 0.3, [(0.6, 7.2)], 'jog', tag='crash')
    for o in ('O4', 'O5', 'O3'):
        p.act(o, {'type': 'crash', 'face': 'rim', 'from': r3(rel + 0.2), 'to': r3(rim + 0.5)})
    t0 = r3(rel + 0.12)
    p.mark('find', t0)
    p.zone_boxout('X5', 'O4', t0, r3(rim + 0.4))
    p.zone_boxout('X4', 'O5', t0, r3(rim + 0.4))
    p.zone_boxout('X2', 'O3', t0, r3(rim + 0.4))
    p.zone_boxout('X3', 'O1', r3(t0 + 0.2), r3(rim + 0.4))
    # X1: contest (auto, < 2.4 m) then box out the shooter
    p.chase('X1', 'O2', 0.0, rel + 0.25, [(0.0, 'deny'), (c - 0.35, 'onball')], lag=0.16)
    p.lmove('O2', rel + 0.45, [(5.0, 6.6)], 'jog', tag='follows his shot')
    p.boxout('X1', 'O2', rel + 0.3, r3(rim + 0.4), dist=0.75)
    p.box_meta['boxouts'].append({'x': 'X1', 'o': 'O2', 't0': r3(rel + 0.3)})
    catch = r3(rim + 0.85)
    p.lmove('X5', max(p.m['X5'].t + 0.01, rim + 0.05), [(3.1, 2.75)], 'adjust', tag='goes to the ball')
    p.rebound('X5', catch, H=0.42)
    return reg(p, chapter=3, end=catch + 1.4)


# =================================================================================================== CH3: GAMBLE (MISTAKE)
def gamble(pid, title):
    """MISTAKE: X1 jumps the passing lane for the steal; O2 plants and back-cuts along the baseline side, O1 (left slot)
    lobs it over the top to the short corner: free catch, short jumper before X5 closes out"""
    off = dict(SET_A)
    off['O1'] = (-1.0, 8.8)
    p = BoxPlay(pid, title, off, key='TOP')
    p.hold_to(0.9)
    p.mark('jump', 0.9)
    p.walk('O2', 0.55, [(5.25, 7.45)])
    bd = p.plant('O2', 1.25)
    p.mark('bd', bd)
    end = p.cut('O2', bd, [(5.55, 4.9), (4.9, 3.3), (4.3, 2.55)], 'cut', name='back cut (baseline side)')
    c = p.lead_pass('O1', 'O2', r3(end + 0.05), style='overhead', mark='p_bd')
    rel, t_in = shoot(p, 'O2', c, make=True, three=False, dt=0.5, contested=True)
    # X1 gambles: jumps to the lane toward the ball, then turns and chases too late
    p.lmove('X1', 0.85, [(3.0, 8.0)], 'run', tag='jumps the lane')
    p.chase('X1', 'O2', p.m['X1'].t, t_in + 0.4, [(0.0, 'trail'), (end + 0.1, ('help', (4.8, 3.5)))], lag=0.32, avoid=['X3', 'X5'])
    # X5 is late: he closes out only after the catch
    p.lmove('X5', c + 0.2, [(3.3, 2.3)], 'closeout', tag='late closeout')
    p.breaks(0.85, t_in + 0.8, 'taught mistake: the chaser gambles, back cut')
    p.claim(type='open', player='O2', at='p_bd_c', min=1.3, says='the gamble: back cut, free catch')
    return reg(p, chapter=3, mistake=True)


# =================================================================================================== ROTATIONS
# 1-3-1-ish perimeter set: O1 top, O3 right wing, O4 right corner, O5 left wing, target O2 in the left corner
ROT = {'O1': S['TOP'], 'O3': S['R_WING'], 'O4': S['R_CORNER'], 'O5': S['L_WING'], 'O2': S['L_CORNER']}


def rotations(pid, title):
    """top -> wing -> corner -> wing -> top -> other wing. The box follows the table; the chaser denies O2 (sags when
    the ball is two passes away)."""
    p = BoxPlay(pid, title, ROT, key='TOP')
    t = 1.2
    c = pass_box(p, 'O1', 'O3', t, 'R_WING', onball='X3', mark='p_wing')
    c = pass_box(p, 'O3', 'O4', c + 1.3, 'R_CORNER', onball='X5', mark='p_corner')
    c = pass_box(p, 'O4', 'O3', c + 1.3, 'R_WING', onball='X3', mark='p_back')
    c = pass_box(p, 'O3', 'O1', c + 1.2, 'TOP', mark='p_top')
    c = pass_box(p, 'O1', 'O5', c + 1.2, 'L_WING', onball='X2', mark='p_left')
    p.hold_to(c + 1.6)
    m = p.marks
    p.chase('X1', 'O2', 0.0, c + 1.6, [(0.0, 'deny'), (m['p_wing'] + 0.2, 'straight'), (m['p_top'] + 0.2, 'deny')])
    return reg(p, chapter=4)



def rot_hp(pid, title):
    """the ball goes into the high post: O4 flashes from the right short corner, both tops pinch, the lows hold the rim;
    the ball goes back out to the top and the box resets"""
    off = {'O1': S['TOP'], 'O3': S['R_WING'], 'O4': S['R_SHORT'], 'O5': S['L_WING'], 'O2': S['L_CORNER']}
    p = BoxPlay(pid, title, off, key='TOP')
    p.lmove('O4', 0.5, [(2.85, 4.2), (1.5, 5.8), (0.0, 6.05)], 'cut', tag='flash')  # V2 (SYS-1): catch above the FT line
    c = pass_box(p, 'O1', 'O4', r3(p.m['O4'].t - 0.55), 'HIGH_POST', mark='p_hp', fl=0.4)  # V2: shorter pass (high post on the FT line)
    p.lmove('O1', c + 0.2, [(-0.6, 9.1)], 'adjust', tag='relocates')
    c2 = pass_box(p, 'O4', 'O1', c + 1.6, 'TOP', mark='p_out', fl=0.45)
    p.lmove('O4', c2 + 0.3, [(3.0, 5.0), (4.25, 1.0)], 'jog', tag='back to the short corner')  # V2: around the lane
    p.hold_to(c2 + 1.6)
    p.chase('X1', 'O2', 0.0, p.tb, [(0.0, 'deny'), (0.6, 'straight'), (c2 - 0.1, 'deny')], lag=0.2)
    return reg(p, chapter=4)


# =================================================================================================== CH5: CATCH + DRIVE
def catch_drive(pid, title):
    """O2 catches on the right wing: X1 closes tight, X3 shades the gap without leaving his area. O2 drives middle: X3
    stunts from the gap, X5 steps up at the rim; O2 jump-stops and kicks out to the corner; X5 recovers and closes out, everybody recovers."""
    p = BoxPlay(pid, title, SET_A, key='TOP')
    p.walk('O2', 0.4, [(4.5, 5.6)])
    go = p.plant('O2', p.m['O2'].t)
    p.cut('O2', go, [(5.9, 8.2)], 'cut', name='v-cut')
    c = pass_box(p, 'O1', 'O2', r3(go + 0.75), 'R_WING', over={'X3': GAP_R}, mark='p_catch')
    t_dr = r3(c + 1.1)
    end = p.drive('O2', t_dr, [(5.05, 6.55), (3.85, 4.95)], t1=r3(t_dr + 1.55), kind='run')
    p.mark('drive', t_dr)
    p.mark('stop', end)
    p.stunt('X3', t_dr + 0.2, (3.5, 6.05), GAP_R, hold=0.3)
    p.lmove('X5', t_dr + 0.35, [(2.7, 3.35)], 'shuffle', tag='steps up at the rim')
    c2 = pass_box(p, 'O2', 'O4', r3(end + 0.35), 'R_CORNER', onball='X5', over={'X3': (2.45, 5.85)}, mark='p_kick')
    p.hold_to(c2 + 1.6)
    # beaten by a step on the V-cut (late reaction), then closes tight on the baseline side, trails the drive on the hip
    p.chase('X1', 'O2', 0.0, c - 0.45, [(0.0, 'deny')], lag=0.42, avoid=['X3', 'X5'])
    p.chase('X1', 'O2', c - 0.45, p.tb, [(0.0, ('lock', (6.6, 3.0))), (t_dr + 0.05, 'hip'), (p.marks['p_kick'] + 0.25, 'deny')], lag=0.26,
            avoid=['X3', 'X5'])
    return reg(p, chapter=5)


# =================================================================================================== CH5: POST
def post(pid, title):
    """O2 posts up on the right block: X1 plays behind him (rim side), X5 digs from the middle with his hands; the kick-out
    goes back out to the top and X5 recovers"""
    off = {'O1': S['TOP'], 'O4': S['R_WING'], 'O2': S['R_CORNER'], 'O3': S['L_WING'], 'O5': S['L_SHORT']}
    d0 = box_spots('R_WING')
    d0['X5'] = (2.05, 2.75)
    p = BoxPlay(pid, title, off, ball='O4', key='R_WING', d0={'X5': d0['X5']})
    p.walk('O2', 0.5, [(5.4, 1.6)])
    t = p.cut('O2', p.m['O2'].t + 0.05, [(3.15, 2.2)], 'jog', name='post up')
    p.mark('seal', t)
    c = p.pass_('O4', 'O2', r3(t + 0.3), style='bounce', mark='p_post')
    p.lmove('X5', r3(c - 0.35), [(2.3, 2.95)], 'adjust', tag='digs')
    p.act('X5', {'type': 'face', 'face': 'O2', 'from': r3(c - 0.2), 'to': r3(c + 1.3)})
    p.hold_to(c + 1.25)
    c2 = pass_box(p, 'O2', 'O1', r3(c + 1.25), 'TOP', over={'X5': (2.05, 2.75)}, mark='p_out')
    p.hold_to(c2 + 1.5)
    p.chase('X1', 'O2', 0.0, p.tb, [(0.0, 'straight'), (0.7, 'hip'), (t - 0.2, ('help', (2.4, 1.75))), (c2 + 0.3, 'deny')],
            lag=0.2, avoid=['X5'])
    return reg(p, chapter=5)


# =================================================================================================== CH6: OFF-BALL SCREEN
def offscreen(pid, title, sd=1, shot=False, bad=False):
    """pin-down for the target: O5 screens X1 near the block; X1 chases OVER the top and takes the hit; X3 (the zone
    defender of that area) bumps the cutter for one step and recovers to his spot; the catch on the wing is late and X1
    is there. sd=-1 mirrors to the left side. shot: contested three + box-out rebound (game possession). bad: MISTAKE,
    X3 switches onto the target and X1 stays with the screener: the box breaks."""
    M_ = lambda q: (sd * q[0], q[1])
    K = lambda k: k if k in ('TOP', 'HIGH_POST') else (('R_' if sd > 0 else 'L_') + k)
    top_near = 'X3' if sd > 0 else 'X2'
    low_near = 'X5' if sd > 0 else 'X4'
    off = {'O1': S['TOP'], 'O2': M_((4.6, 1.6)), 'O3': M_((-5.05, 7.0)), 'O4': M_((-4.25, 0.95)), 'O5': M_((2.3, 5.6))}
    p = BoxPlay(pid, title, off, key='TOP', c0={'X1': M_((4.0, 2.25))})
    scr = M_((4.35, 3.55))
    p.set_at('O5', 1.3, 30.0, scr, 'walk', target='X1', label='pindown')
    p.mark('set', 1.3)
    p.walk('O2', 1.0, [M_((4.95, 1.25))], tag='sets up')
    go = p.plant('O2', p.m['O2'].t)
    p.mark('go', go)
    end = p.cut('O2', go, [M_((5.15, 2.6)), M_((5.25, 4.4)), M_((5.15, 6.3)), M_((5.05, 7.05))], 'run', name='off the pin-down')
    t_by = min((w[0] for w in p.m['O2'].wp if w[0] > go and w[2] > 3.55), default=go + 0.6)
    p.mark('by', t_by)
    if not bad:
        p.bump(top_near, t_by - 0.35, M_((3.65, 6.05)), M_(GAP_R), hold=0.35, kind='run', back_kind='run')
    else:
        p.lmove(top_near, t_by + 0.1, [M_((4.4, 6.3))], 'run', tag='switches onto the target')
        p.guard('X1', 'O5', t_by + 0.2)
        p.guard(top_near, 'O2', t_by + 0.2)
    c = pass_box(p, 'O1', 'O2', r3(end + 0.45), K('WING'), only=[x for x in ('X2', 'X3', 'X4', 'X5') if not (bad and x == top_near)],
                 over={top_near: M_(GAP_R)}, mark='p_wing')
    if bad:
        # the screener rolls to the rim: X1 follows him (he traded his man), the box is broken
        p.lmove('O5', end + 0.2, [M_((3.4, 3.6)), M_((1.3, 3.05))], 'cut', tag='rolls')
        rel, t_in = shoot(p, 'O2', c, make=True, three=True, dt=0.6, contested=True)
        p.chase('X1', 'O2', 0.0, t_by + 0.2, [(0.0, 'deny'), (1.0, 'hip')], screens=['O5'], side='over', lag=0.2, avoid=[low_near])
        p.chase('X1', 'O5', t_by + 0.2, t_in + 0.5, [(0.0, 'trail')], lag=0.25, avoid=[low_near, 'O2'])
        p.chase(top_near, 'O2', p.m[top_near].t, t_in + 0.5, [(0.0, 'onball')], lag=0.22)
        p.breaks(t_by, 99.0, 'taught mistake: the chaser switches with a zone defender')
        return reg(p, chapter=6, mistake=True)
    if shot:
        rel, rim = shoot(p, 'O2', c, make=False, three=True, dt=0.65, contested=True, lat=0.25)
        p.chase('X1', 'O2', 0.0, rel + 0.2, [(0.0, 'deny'), (1.0, 'hip'), (c - 0.6, ('lock', M_((6.6, 3.0)))), (c + 0.1, 'onball')], screens=['O5'], side='over', lag=0.2,
                avoid=[top_near, low_near])
        p.lmove('O2', rel + 0.45, [M_((4.6, 6.2))], 'jog', tag='follows his shot')
        p.boxout('X1', 'O2', rel + 0.3, r3(rim + 0.4), dist=0.75)
        p.lmove('O5', rel + 0.1, [M_((2.6, 2.4))], 'run', tag='crash')
        p.zone_boxout(low_near, 'O5', rel + 0.15, r3(rim + 0.4))
        catch = r3(rim + 1.0)
        far_low = 'X4' if sd > 0 else 'X5'
        p.lmove(far_low, max(p.m[far_low].t + 0.01, rim - 0.6), [M_((-0.4, 2.3))], 'adjust', tag='to the ball')
        p.rebound(far_low, catch, H=0.42)
        return reg(p, chapter=10, end=catch + 1.3)
    c2 = pass_box(p, 'O2', 'O1', r3(c + 1.3), 'TOP', mark='p_back')
    p.hold_to(c2 + 1.3)
    p.chase('X1', 'O2', 0.0, p.tb, [(0.0, 'deny'), (1.0, 'hip'), (c - 0.6, ('lock', M_((6.6, 3.0)))), (c + 0.1, 'onball'), (c2 - 0.2, 'deny')], screens=['O5'], side='over',
            lag=0.2, avoid=[top_near, low_near])
    return reg(p, chapter=6)


# =================================================================================================== CH6: BALL SCREEN
def ballscreen(pid, title):
    """O2 has the ball at the right slot; O5 comes up from the right elbow and sets a ball screen on X1. X1 fights OVER
    the top; X3 (the screener's zone defender) shows one step in front of the ball and recovers; no switch. O2 picks up
    and swings it to the left wing, X1 denies again."""
    off = {'O2': S['R_SLOT'], 'O1': S['L_WING'], 'O3': S['R_CORNER'], 'O4': S['L_CORNER'], 'O5': S['R_ELBOW']}
    sp = box_spots('R_SLOT')
    p = BoxPlay(pid, title, off, ball='O2', key='R_SLOT', c0={'X1': (1.95, 7.6)}, d0={'X3': (2.9, 6.9)})
    scr = (1.2, 8.0)
    p.set_at('O5', 1.2, 2.9, scr, 'jog', target='X1', label='ballscreen')
    p.mark('set', 1.2)
    p.hold_to(1.25)
    t_dr = 1.3
    end = p.drive('O2', t_dr, [(1.75, 9.05), (0.45, 8.75), (-0.65, 8.0)], t1=r3(t_dr + 1.7), kind='jog', mark='use')
    t_by = min((w[0] for w in p.m['O2'].wp if w[0] > t_dr and w[1] < 1.2), default=t_dr + 0.8)
    p.mark('by', t_by)
    p.show('X3', t_by - 0.35, (0.75, 7.2), (1.75, 7.0), hold=0.1)
    p.lmove('O5', 3.0, [(2.4, 5.9)], 'jog', tag='pops back to the elbow')
    c = pass_box(p, 'O2', 'O1', r3(end + 0.45), 'L_WING', onball='X2', mark='p_left')
    p.walk('O2', c + 0.3, [(-1.6, 8.7)], tag='relocates')
    p.hold_to(c + 1.6)
    p.chase('X1', 'O2', 0.0, p.tb, [(0.0, 'onball'), (p.marks['p_left'] + 0.2, 'deny')], screens=['O5'], side='over', lag=0.2,
            avoid=['X3', 'X2'])
    reg(p, chapter=6)
    return p


# =================================================================================================== CH7: OVERLOAD
def overload(pid, title):
    """three attackers on the right side (slot, wing, corner) + a post on the block against two zone defenders: the
    ball goes to the corner, X5 has to wait for X4 to take the block, and the closeout is late"""
    off = {'O1': S['R_SLOT'], 'O3': S['R_WING'], 'O4': S['R_CORNER'], 'O5': (3.45, 1.65), 'O2': S['L_WING']}
    p = BoxPlay(pid, title, off, key='R_SLOT', d0={'X3': (1.95, 7.55)})
    c = pass_box(p, 'O1', 'O3', 0.8, 'R_WING', onball='X3', mark='p_wing', fl=0.36)
    c2 = pass_box(p, 'O3', 'O4', r3(c + 1.15), 'R_CORNER', onball='X5', react={'X5': 0.5}, mark='p_corner')
    rel, t_in = shoot(p, 'O4', c2, make=True, three=True, dt=0.45, contested=True)
    p.claim(type='open', player='O4', at='p_corner_c', min=1.8, says='overload: the corner catch is free')
    p.chase('X1', 'O2', 0.0, t_in + 0.6, [(0.0, 'straight')], lag=0.2)
    return reg(p, chapter=7)


# =================================================================================================== CH7: BASELINE RUNNER
def baseline(pid, title):
    """O4 runs the baseline behind the low defenders, left short corner to right short corner; X5 is watching the ball on
    the wing and closes out late"""
    off = {'O1': S['R_SLOT'], 'O3': S['R_WING'], 'O5': S['L_SLOT'], 'O2': S['L_WING'], 'O4': S['L_SHORT']}
    p = BoxPlay(pid, title, off, key='R_SLOT', d0={'X3': (1.95, 7.55)})
    c = pass_box(p, 'O1', 'O3', 0.8, 'R_WING', onball='X3', mark='p_wing', fl=0.36, over={'X3': (3.95, 6.6)})
    end = p.lmove('O4', c - 0.3, [(-2.4, 0.72), (0.0, 0.6), (2.4, 0.72), (4.55, 1.2)], 'run', vmax=4.6, tag='baseline run')
    p.mark('run', c - 0.3)
    c2 = pass_box(p, 'O3', 'O4', r3(end + 0.1), 'R_SHORT', style='bounce', onball='X5', react={'X5': 0.6}, mark='p_short')
    rel, t_in = shoot(p, 'O4', c2, make=True, three=False, dt=0.45, contested=True)
    p.claim(type='open', player='O4', at='p_short_c', min=1.6, says='baseline runner: free behind the low defenders')
    p.chase('X1', 'O2', 0.0, t_in + 0.6, [(0.0, 'straight')], lag=0.2)
    return reg(p, chapter=7)


# =================================================================================================== CH7: SECOND CREATOR
def creator(pid, title):
    """a strong second creator: O1 splits the two top defenders and pulls up at the free-throw line; the chaser is busy
    with O2, the lows hold the rim: four against four"""
    off = {'O1': (0.45, 8.95), 'O2': S['L_WING'], 'O3': S['R_WING'], 'O4': S['R_CORNER'], 'O5': S['L_SHORT']}
    p = BoxPlay(pid, title, off, key='TOP')
    p.hold_to(0.8)
    end = p.drive('O1', 0.8, [(0.35, 7.4), (0.05, 6.25)], t1=2.25, kind='run', mark='split')
    p.lmove('X3', 1.15, [(0.95, 6.55)], 'shuffle', tag='pinches late')
    p.lmove('X2', 1.25, [(-0.95, 6.6)], 'shuffle', tag='pinches late')
    p.lmove('X4', 1.6, [(-1.6, 2.95)], 'adjust', tag='holds the rim')
    p.lmove('X5', 1.6, [(1.6, 2.95)], 'adjust', tag='holds the rim')
    rel, t_in = shoot(p, 'O1', r3(end + 0.05), make=True, three=False, dt=0.5, contested=True)
    p.chase('X1', 'O2', 0.0, t_in + 0.6, [(0.0, 'deny'), (1.2, 'straight')], lag=0.2)
    return reg(p, chapter=7)


# =================================================================================================== CH7: REBOUNDING
def crash(pid, title):
    """MISTAKE: the shot goes up from the left wing, the low defenders watch the ball, nobody finds O4: he crashes from
    the right short corner into the gap, offensive rebound and put-back"""
    off = {'O1': S['TOP'], 'O3': S['L_WING'], 'O2': S['R_WING'], 'O4': S['R_SHORT'], 'O5': S['L_CORNER']}
    p = BoxPlay(pid, title, off, ball='O3', key='L_WING')
    rel, rim = shoot(p, 'O3', 0.0 + 0.45, make=False, three=True, dt=0.45, contested=True, lat=-0.3)
    for x in ('X2', 'X3', 'X4', 'X5'):
        p.act(x, {'type': 'face', 'face': 'ball', 'from': r3(rel), 'to': r3(rim + 0.5)})
    p.lmove('O4', rel + 0.25, [(2.9, 1.15), (1.45, 1.35)], 'run', tag='crashes the gap')
    p.act('O4', {'type': 'crash', 'face': 'rim', 'from': r3(rel + 0.3), 'to': r3(rim + 0.4)})
    catch = r3(rim + 0.6)
    p.rebound('O4', catch, H=0.45)
    shoot(p, 'O4', r3(catch + 0.2), make=True, three=False, dt=0.55, contested=True)
    p.chase('X1', 'O2', 0.0, rel + 0.2, [(0.0, 'straight')], lag=0.2)
    p.boxout('X1', 'O2', rel + 0.25, r3(rim + 0.4), dist=0.8)
    p.breaks(rel, catch + 2.0, 'taught weakness: nobody boxes out the crasher')
    p.claim(type='open', player='O4', at='reb', min=0.9, says='zone defenders have no man: the crasher finds the gap')
    return reg(p, chapter=7, mistake=True)


# =================================================================================================== CH10: POSSESSION 1
def game1(pid, title):
    """the target fights for the ball: a V-cut (denied), the ball goes left, a baseline cut to the left short corner
    (X1 on his hip, denied again); the offense settles for a contested three from the left wing; X5 rebounds"""
    p = BoxPlay(pid, title, SET_B, key='TOP')
    p.walk('O2', 0.5, [(4.3, 5.4)])
    go = p.plant('O2', p.m['O2'].t)
    p.mark('vcut', go)
    p.cut('O2', go, [(5.5, 7.55)], 'cut', name='v-cut')
    c = pass_box(p, 'O1', 'O3', r3(go + 0.6), 'L_WING', onball='X2', mark='p_left')
    g2 = r3(c + 0.4)
    end = p.lmove('O2', g2, BASE_CUT, 'run', vmax=4.5, tag='baseline cut')
    p.cuts.append({'player': 'O2', 'kind': 'baseline cut', 't0': g2, 't1': r3(end)})
    p.mark('cut', g2)
    p.hold_to(end + 0.7)
    rel, rim = shoot(p, 'O3', r3(end + 0.2), make=False, three=True, dt=0.5, contested=True, lat=-0.25)
    p.mark('tough', rel)
    p.lmove('X5', max(p.m['X5'].t + 0.01, rim - 0.6), [(0.45, 2.3)], 'adjust', tag='to the ball')
    p.rebound('X5', r3(rim + 1.0), H=0.42)
    p.chase('X1', 'O2', 0.0, rel + 0.3, [(0.0, 'deny'), (c - 0.2, 'straight'), (g2 + 0.15, 'hip'), (end + 0.3, 'deny')], lag=0.15,
            avoid=['X4', 'X5'], amax=8.0, vmax=4.85)
    p.boxout('X1', 'O2', rel + 0.35, r3(rim + 0.4), dist=0.8)
    return reg(p, chapter=10, end=rim + 2.3)


# =================================================================================================== CH10: POSSESSION 3
def game3(pid, title):
    """the offense finds the weakness: O2 cuts through the lane, the low defenders watch him; O5 flashes to the high post,
    the tops pinch, X5 has drifted to the middle: high-low pass to O4 in the short corner, layup"""
    off = {'O1': S['TOP'], 'O2': S['R_WING'], 'O3': S['L_CORNER'], 'O4': S['R_SHORT'], 'O5': (-3.4, 3.3)}
    p = BoxPlay(pid, title, off, key='TOP')
    p.walk('O2', 0.4, [(4.6, 5.7)])
    go = p.plant('O2', p.m['O2'].t)
    end = p.lmove('O2', go, [(3.4, 4.45), (1.2, 4.1), (-1.8, 3.95), (-4.3, 4.6), (-5.05, 6.6)], 'run', vmax=4.6, tag='cuts through')
    p.cuts.append({'player': 'O2', 'kind': 'cut through the lane', 't0': r3(go), 't1': r3(end)})
    p.mark('cut', go)
    for x, q in (('X5', (0.75, 2.85)), ('X4', (-1.4, 2.6))):
        p.lmove(x, go + 0.5, [q], 'adjust', tag='watches the target')
        p.act(x, {'type': 'face', 'face': 'O2', 'from': r3(go + 0.4), 'to': r3(end + 0.4)})
    t_fl = r3(go + 2.75)
    fend = p.lmove('O5', t_fl, [(-2.0, 5.15), (-0.2, 6.05)], 'cut', tag='flashes to the high post')  # V2 (SYS-1): above the FT line
    c = pass_box(p, 'O1', 'O5', r3(fend - 0.45), 'HIGH_POST', only=['X2', 'X3'], mark='p_hp', fl=0.4)  # V2: shorter pass
    p.lmove('O4', c - 0.2, [(3.2, 1.0)], 'jog', tag='slides along the baseline')
    tc = r3(c + 1.05)
    c2 = p.pass_('O5', 'O4', r3(tc - 0.6), style='bounce', mark='p_low')
    p.lmove('X5', c2 - 0.15, [(1.45, 2.4)], 'shuffle', tag='too late')
    p.layup('O4', c2, finish=(0.75, 1.35))
    p.chase('X1', 'O2', 0.0, p.marks['layup'] + 0.5, [(0.0, 'deny'), (go + 0.1, 'hip'), (end - 0.2, 'deny')], lag=0.18,
            avoid=['X4', 'X5', 'X2', 'O5'])
    p.breaks(go + 0.5, p.marks['layup'] + 1.0, 'taught weakness: the box watches the target')
    p.claim(type='open', player='O4', at='p_low_c', min=1.5, says='the box watched the target: short corner open')
    return reg(p, chapter=10, mistake=True)


if __name__ == '__main__':
    deny('e2al32-deny', 'The chaser denies: the target never catches')
    attach('e2al32-attach', 'Baseline cut: the chaser stays attached')
    contest('e2al32-contest', 'He catches: contest, box out, rebound')
    gamble('e2al32-gamble', 'MISTAKE: the chaser gambles, back cut')
    rotations('e2al32-rot', 'Box rotations: top, wing, corner, other side')
    rot_hp('e2al32-rothp', 'Box rotation: the high post')
    catch_drive('e2al32-drive', 'He catches and drives: stunt, step up, recover')
    post('e2al32-post', 'Post catch: X1 behind, X5 digs')
    offscreen('e2al32-offscreen', 'Off-ball screen: chase over, bump and recover')
    offscreen('e2al32-switch', 'MISTAKE: the chaser switches, the box breaks', bad=True)
    offscreen('e2al32-g2', 'Possession 2: a screen to free him', sd=-1, shot=True)
    ballscreen('e2al32-ballscreen', 'Ball screen: fight over, show and recover')
    overload('e2al32-overload', 'Weakness: the overload')
    baseline('e2al32-baseline', 'Weakness: the baseline runner')
    creator('e2al32-creator', 'Weakness: a strong second creator')
    crash('e2al32-crash', 'Weakness: rebounding, the crasher finds the gap')
    game1('e2al32-g1', 'Possession 1: the target never catches')
    game3('e2al32-g3', 'Possession 3: high post, short corner, layup')
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print(len(ALL), 'plays')
