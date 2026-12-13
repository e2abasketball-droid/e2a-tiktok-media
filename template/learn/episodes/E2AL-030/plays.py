#!/usr/bin/env python3
"""E2A LEARN 030 - THE STAGGER SCREEN: every play of the lesson (game speed; the edit remaps time).

Built with the reusable stagger kit learn/lib/stagger.py (screeners are solid bodies for the defender: chase()) on
offball / spacing / mankit / playkit. Left-side stagger, ball at the top:
  O1 passer (top) . O2 shooter (starts in the left short corner) . O4 first screener (left lane line, low)
  O5 second screener (outside the left elbow, 3.8 m above O4) . O3 fifth player (weak-side = right corner)
Coach frame: sx metres to the right of the basket line seen from half court, y metres from the baseline.

  python3 learn/episodes/E2AL-030/plays.py        -> template/tactical/plays/e2al30-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, R4, pass_tmax  # noqa: E402
from spacing import man_spot, front  # noqa: E402
from stagger import STPlay, S1, S2, SHOOTER0, WING, CORNER, TOP, WEAK_C, dist  # noqa: E402

ALL = {}
BASE = (-4.8, 0.95)                     # the set-up step toward the baseline
O4_0, O5_0 = (-2.75, 3.3), (-3.05, 7.95)   # screeners walk into their screens from here
# V2 (13 Dec 2026, owner QA SYS-1 / C-030-1, FIBA art. 26): the first screen is set 0.15 m outside the lane line and O4
# starts outside it (V1: S1 (-2.6, 2.45) on the line, O4_0 (-1.75, 3.55) in the lane = O4 in the restricted area all play)
S1 = (-2.7, 2.45)
# the shooter's route: shoulder to shoulder past the OUTSIDE (sideline side) of both screeners
R_UP = [(-3.92, 1.72), (-3.48, 2.58), (-3.72, 4.25), (-4.32, 5.82)]
R_WING = R_UP + [(-4.5, 7.05), WING]


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def triple(p, pid, c, dur=1.3):
    p.act(pid, {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + dur)})


def setup(p, t1=1.9, t2=2.5, spot1=S1, spot2=S2, walk=True, off1=None, off2=None, x4=None, x5=None, step=None, kind1='walk', o4_0=None):
    """the screeners walk into their screens (set at t1 / t2) and stay set until off1 / off2; the shooter waits, takes a
    step to the baseline, plants: returns the go time. x4 / x5 = where the screeners' defenders end (their side of the
    screener)."""
    if walk:
        for o, pt in (('O4', o4_0 or O4_0), ('O5', O5_0), ('X4', (-1.0, 4.1)), ('X5', (-1.75, 7.7))):
            p.m[o].wp = [[0.0, R4(pt[0]), R4(pt[1])]]
            p.m[o].pos = pt
    p.set_at('O4', t1, off1 or 30.0, spot1, kind1, label='screen1')
    p.set_at('O5', t2, off2 or 30.0, spot2, 'walk', label='screen2')
    if walk:
        # their defenders end on the inside of the screeners, out of the shooter's lane
        p.lmove('X4', 1.75, [x4 or (-1.75, 3.15)], 'adjust', tag='guards the screener')
        p.lmove('X5', 0.9, [x5 or (-2.45, 5.6)], 'adjust', tag='guards the screener')
    p.mark('set1', t1)
    p.mark('set2', t2)
    t = step if step is not None else t1 + 0.15
    p.walk('O2', t, [BASE], tag='a step to the baseline')
    p.mark('step', t)
    go = p.plant('O2', p.m['O2'].t, 0.12)
    p.mark('go', go)
    # X1 shades the ball to his right: the lanes from the top to the stagger side stay open
    p.lmove('X1', r3(go - 0.6), [(0.55, 8.2)], 'shuffle', tag='shades the ball')
    return go


def tclose(p, pid, pt):
    """first time the track of pid is closest to pt"""
    w = p.m[pid].wp
    return w[min(range(len(w)), key=lambda i: dist(w[i][1:], pt))][0]


def catch_shoot(p, pid, spot, end, mark='p_wing', claim=1.4, says='', make=True, shoot=True):
    fl = 0.25 + dist(p.pos('O1', end), spot) / 11.0
    rel = r3(end - fl + 0.12)
    p.hold_to(rel)
    c = p.pass_('O1', pid, rel, style='chest', mark=mark)
    triple(p, pid, c)
    if shoot:
        p.shot(pid, r3(c + 0.55), three=True, make=make)
        if claim:
            p.claim(type='open', player=pid, at='shot', min=claim, says=says)
    return rel, c


CONTEST = (-4.2, 6.85)     # the trailing defender's contest spot: on the catch, out of the reset-pass lane
CHASE = dict(screens=['O4', 'O5'], side='over', avoid=['X4', 'X5'], lag=0.14)


# =================================================================================================== STRAIGHT CUT
def straight(pid, title):
    """X2 chases on the inside hip, is hit by the first screen, trails a step behind and is hit again by the second:
    O2 comes off straight to the wing, feet set before the ball, catch and shoot"""
    p = STPlay(pid, title)
    go = setup(p)
    end = p.cut('O2', go, R_WING, 'cut', name='straight', tag='off both screens, straight to the wing')
    p.mark('cut', go)
    p.mark('off1', tclose(p, 'O2', S1))
    p.mark('off2', tclose(p, 'O2', S2))
    fl = 0.25 + dist(TOP, WING) / 11.0
    rel = r3(end - fl + 0.12)
    p.chase('X2', 'O2', 0.0, end + 1.6, [(0.0, 'ihip'), (rel + fl - 0.3, ('help', front(WING, 1.95)))], **{**CHASE, 'bump': 0.5})
    rel, c = catch_shoot(p, 'O2', WING, end, says='straight cut: the defender trails a step behind')
    p.lmove('X1', rel + 0.3, [(-1.2, 8.3)], 'shuffle', tag='helps toward the wing')
    return reg(p)


# =================================================================================================== CURL (2nd screen)
# the curl wraps the second screener on a circle (R 1.3 m around O5): constant turn rate, no corner at the top
CURL2 = R_UP[:3] + [(round(S2[0] + 1.3 * math.cos(math.radians(a)), 3), round(S2[1] + 1.3 * math.sin(math.radians(a)), 3))
                    for a in (205, 175, 145, 115, 85, 55, 25)] + [(-1.75, 5.25), (-1.05, 3.55), (-0.55, 2.4)]


def curl2(pid, title):
    """X2 chases on his hip (over both screens). After the second screen O2 wraps tight around O5 toward the rim: the
    screener is between him and his man. Lead pass into the paint, catch on the run, two steps, layup."""
    p = STPlay(pid, title)
    go = setup(p, x4=(-1.5, 1.95), x5=(-2.0, 7.65))
    end = p.cut('O2', go, CURL2, 'run', name='curl', tag='curls the second screen')
    p.mark('cut', go)
    p.mark('off1', tclose(p, 'O2', S1))
    p.mark('curl', tclose(p, 'O2', (-3.55, 7.42)))
    p.catch_dist = 2.6
    fin = (-0.45, 1.45)
    tc = p.catch_on_run('O2', p.marks['curl'] + 0.3, fin, 2.3)
    c = p.lead_pass('O1', 'O2', tc, style='chest', mark='p_curl')
    p.layup('O2', c, finish=fin)
    p.chase('X2', 'O2', 0.0, c + 1.3, [(0.0, 'ihip'), (p.marks['curl'] - 0.1, 'hip'), (c + 0.5, ('help', (-0.7, 3.2)))],
            **{**CHASE, 'lag': 0.16, 'see': {'O4': 1.25}, 'bump': 0.12})
    p.lmove('X4', c - 0.1, [(-1.9, 1.5)], 'shuffle', tag='helps late')
    p.claim(type='open', player='O2', at='p_curl_c', min=0.9, says='curl: the screener between him and his man')
    return reg(p)


# =================================================================================================== CURL (1st screen)
CURL1 = [(round(S1[0] + 1.3 * math.cos(math.radians(a)), 3), round(S1[1] + 1.3 * math.sin(math.radians(a)), 3))
         for a in (205, 175, 145, 115, 85, 55)] + [(-1.2, 3.0), (-0.55, 2.3)]   # wraps O4 on a circle (R 1.3 m)


def curl1(pid, title):
    """X2 chases tight from the very first screen: O2 curls the first screen into the middle of the lane, catch on the
    run, finish; O5 is a decoy, X4 (low side) helps too late"""
    p = STPlay(pid, title)
    go = setup(p, x4=(-1.55, 1.85))
    end = p.cut('O2', go, CURL1, 'run', name='curl', tag='curls the first screen')
    p.mark('cut', go)
    p.mark('curl', tclose(p, 'O2', (-3.1, 3.55)))
    fin = (-0.3, 1.5)
    tc = p.catch_on_run('O2', p.marks['curl'] + 0.2, fin, 2.38)
    c = p.lead_pass('O1', 'O2', tc, style='chest', mark='p_curl')
    p.layup('O2', c, finish=fin)
    t_hit = p.marks['curl'] - 0.15
    p.chase('X2', 'O2', 0.0, t_hit, [(0.0, 'ihip')], **{**CHASE, 'lag': 0.14, 'see': {'O4': 1.3}})
    p.stop('X2', t_hit, 0.35)                                       # pinned on the screener
    p.m['X2'].hold(r3(c - 0.05))
    p.lmove('X2', c, [(-2.05, 1.3), (-1.5, 1.35)], 'run', tag='recovers under the screener: too late')
    p.lmove('X4', c - 0.45, [(-1.0, 0.55)], 'shuffle', tag='helps late')
    p.claim(type='open', player='O2', at='p_curl_c', min=0.9, says='curl the first screen: into the middle of the lane')
    return reg(p)


# =================================================================================================== FADE
FADE_UP = [(-3.92, 1.72), (-3.5, 2.55), (-3.72, 3.3)]
FADE_OUT = [(-4.75, 2.65), (-5.95, 1.8), CORNER]


def fade(pid, title, blind=False):
    """X2 anticipates and cuts UNDER the first screen (inside of O4) to beat O2 to the wing. O2 reads it after the first
    screen and fades to the corner; O4 re-sets (stationary) and seals X2's way back; skip pass over the top, long
    closeout, open three. blind=True: the mistake - O2 runs straight up anyway, into X2."""
    p = STPlay(pid, title, d0={'X2': (-3.65, 2.95)} if blind else None)
    go = setup(p, x4=(-0.85, 4.1), x5=(-2.25, 5.35))
    if blind:
        # X2 has already cheated high, over the first screen: he beats O2 to the spot between the screens
        p._screen_body('O4')['hit'] = False
        jump = p.lmove('X2', go - 0.1, [(-3.95, 4.05), (-4.1, 4.75)], 'run', tag='anticipates: beats him to the spot')
        end = p.cut('O2', go, R_UP[:3] + [(-3.95, 3.8)], 'jog', name='straight', tag='runs without reading')
        p.mark('cut', go)
        p.chase('X2', 'O2', jump, end + 1.6, [(jump, ('lock', (-3.4, 7.4)))], screens=[], avoid=['X4', 'X5', 'O5'], lag=0.14)
        p.mark('stuck', end)
        p.hold_to(end + 1.6)
        return reg(p, end=end + 2.0)
    up = p.cut('O2', go, FADE_UP, 'cut', name='up', tag='starts up the stagger')
    p.mark('cut', go)
    tp = p.plant('O2', up, 0.12)
    p.mark('read', up - 0.15)
    end = p.cut('O2', tp, FADE_OUT, 'cut', name='fade', tag='fades to the corner')
    p.mark('fade', tp)
    # O4 turns and re-sets (stationary) on X2's way back: the seal
    seal = (-3.0, 3.05)
    p.m['O4'].hold(tp - 0.05)
    s1 = p._screen_body('O4')
    s1['t_off'] = r3(tp - 0.05)
    p.set_at('O4', r3(tp + 0.42), 30.0, seal, 'adjust', label='seal')
    p.chase('X2', 'O2', 0.0, end + 1.8,
            [(0.0, 'ihip'), (go + 0.15, ('help', (-3.75, 4.75))), (tp + 0.35, 'hip'), (end - 0.1, ('help', front(CORNER, 1.4)))],
            screens=['O4', 'O5'], side={'O4': 'under', 'O5': 'under'}, avoid=['X4', 'X5'], lag=0.16)
    # V2 (SYS-2): the skip pass keeps the authorised 3.4 m apex, so its flight is ~0.97 s (V1 1.35 s = 4.2 m apex); the
    # release moves later so the ball still meets O2 when he arrives in the corner
    rel = r3(end - min(1.35, pass_tmax('overhead', 3.4)))
    p.hold_to(rel)
    c = p.pass_('O1', 'O2', rel, style='overhead', arc=3.4, mark='p_fade')
    triple(p, 'O2', c)
    p.shot('O2', r3(c + 0.55), three=True)
    p.claim(type='open', player='O2', at='shot', min=1.5, says='fade: long closeout')
    return reg(p)


# =================================================================================================== TOP LOCK -> BACKDOOR
def toplock(pid, title):
    """X2 locks the top side (between O2 and the screens). O2 does not run into him: a step up to sell, plant, backdoor
    along the baseline; the screeners are high, the paint is empty: bounce pass, layup"""
    p = STPlay(pid, title, d0={'X2': (-3.75, 2.2)})
    hi1 = (-2.75, 3.35)
    go = setup(p, spot1=hi1, x4=(-2.25, 4.35), step=1.6)
    sell = p.lmove('O2', go, [(-4.35, 1.75)], 'jog', tag='a step up: sells the stagger')
    p.mark('sell', go)
    tp = p.plant('O2', sell, 0.1)
    p.mark('plant', tp - 0.1)
    BD = [(-3.55, 1.05), (-2.35, 0.95), (-1.35, 1.25)]
    end = p.cut('O2', tp, BD, 'cut', name='backdoor', tag='backdoor along the baseline')
    p.mark('bd', tp)
    fin = (-0.45, 1.35)
    tc = p.catch_on_run('O2', tp + 0.2, fin, 2.5)
    c = p.lead_pass('O1', 'O2', tc, style='bounce', mark='p_bd')
    p.layup('O2', c, finish=fin)
    p.chase('X2', 'O2', 0.0, c + 1.3, [(0.0, ('lock', hi1)), (tp + 0.3, 'hip'), (c + 0.1, ('help', (-1.3, 2.25)))],
            screens=['O4'], side='over', avoid=['X4', 'X5'], lag=0.24)
    p.claim(type='open', player='O2', at='p_bd_c', min=0.9, says='top lock: backdoor, empty paint')
    return reg(p)


# =================================================================================================== SWITCH -> SLIP
def slip(pid, title, force=False):
    """X4 jumps out early to switch onto O2: before the contact O4 slips to the rim. X2 and X4 both go with O2: the
    switch is late, the slip is open (pass, layup). force=True: the mistake - O2 ignores the slip and forces a contested
    three over X4 (miss, defensive rebound)."""
    p = STPlay(pid, title)
    go = setup(p)
    end = p.cut('O2', go, R_WING, 'cut', name='straight', tag='comes off')
    p.mark('cut', go)
    t_sw = r3(go + 0.25)
    p.mark('switch', t_sw)
    # X4 jumps out into O2's path, then stays with him to the wing
    p.chase('X4', 'O2', t_sw, end + 1.4, [(t_sw, ('help', (-3.25, 3.45))), (go + 0.95, 'ihip'), (end - 0.15, ('help', front(WING, 0.95)))],
            screens=['O5'], side='over', avoid=['X5', 'X2'], lag=0.12)
    p.guard('X4', 'O2', t_sw)
    # O4 slips before the contact: his screen ends, hit=False
    t_slip = r3(t_sw + 0.25)
    s1 = p._screen_body('O4')
    s1['t_off'], s1['hit'], s1['target'] = t_slip, False, 'X2'
    p.mark('slip', t_slip)
    p.guard('X2', 'O4', end + 1.2 if force else t_slip + 0.6)
    if force:
        p.lmove('O4', t_slip, [(-2.05, 2.85), (-1.35, 2.2)], 'cut', tag='slips: wide open')
        p.chase('X2', 'O2', 0.0, t_slip + 0.8, [(0.0, 'ihip')], screens=['O5'], side='over', avoid=['X4', 'X5', 'O4'], lag=0.14)
        p.lmove('X2', t_slip + 0.85, [(-2.85, 3.9)], 'shuffle', tag='follows the cutter: loses the screener')
        rel, c = catch_shoot(p, 'O2', WING, end, shoot=False)
        p.lmove('X2', end + 0.35, [(-2.4, 2.6)], 'run', tag='too late on the slip')
        rim = p.miss('O2', r3(c + 0.5), hit=0.15)
        p.ball[-1]['contested'] = True             # the taught mistake: a contested three
        p.lmove('X5', c, [(0.35, 2.35)], 'run', tag='boxes the paint')
        p.act('X5', {'type': 'face', 'face': 'rim', 'from': r3(rim - 0.8), 'to': r3(rim + 0.55)})
        p.rebound('X5', r3(rim + 0.55))
        p.extra_act['X5'][-1]['face'] = 'rim'     # chin with his back to the rim area: no heading flip on the catch
        p.claim(type='open', player='O4', at='shot', min=1.6, says='the screener was wide open')
        return reg(p)
    fin = (-0.3, 1.4)
    rp = [(-2.15, 2.85), (-1.55, 2.6), (-1.05, 2.2)]
    p.lmove('O4', t_slip, rp, 'jog', tag='slips to the rim')
    tc = r3(t_slip + 1.25)
    c = p.lead_pass('O1', 'O4', tc, style='overhead', mark='p_slip')
    p.layup('O4', c, finish=fin)
    p.chase('X2', 'O2', 0.0, t_slip + 0.55, [(0.0, 'ihip')], screens=['O5'], side='over', avoid=['X4', 'X5', 'O4'], lag=0.14)
    p.lmove('X2', t_slip + 0.6, [(-1.95, 2.75)], 'run', tag='late to the slip')
    s2 = p._screen_body('O5')
    s2['t_off'] = r3(min(s2['t_off'], c + 0.25))
    p.lmove('O5', r3(c + 0.3), [(-2.3, 7.4), (-1.6, 7.75)], 'jog', tag='pops to the top')
    p.lmove('X5', r3(c + 0.45), [(-1.25, 6.75)], 'shuffle', tag='follows')
    p.claim(type='open', player='O4', at='p_slip_c', min=1.2, says='switch late: the slip is open')
    return reg(p)


# =================================================================================================== CLEAN SWITCH -> MISMATCH
def mismatch(pid, title):
    """X4 and X2 switch cleanly at the first screen: X4 goes with O2 to the wing, X2 (smaller) takes O4. O4 seals X2 on
    the block (X2 on his top side), O2 catches and feeds the post, O4 drop-steps to the baseline: layup"""
    p = STPlay(pid, title)
    go = setup(p)
    end = p.cut('O2', go, R_WING, 'cut', name='straight', tag='comes off')
    p.mark('cut', go)
    t_sw = r3(tclose(p, 'O2', S1) - 0.12)
    p.mark('switch', t_sw)
    p.chase('X4', 'O2', t_sw, end + 1.0, [(t_sw, 'ihip'), (end - 0.15, ('help', front(WING, 1.05)))], screens=['O5'], side='over',
            avoid=['X5', 'X2'], lag=0.12)
    p.guard('X4', 'O2', t_sw)
    p.guard('X2', 'O4', t_sw)
    s1 = p._screen_body('O4')
    s1['t_off'] = r3(t_sw + 0.6)
    # X2 is screened, then takes O4 on his high side; O4 steps toward the block and seals him
    p.chase('X2', 'O2', 0.0, t_sw + 0.5, [(0.0, 'ihip')], screens=['O4'], side='over', avoid=['X4'], lag=0.14)
    p.lmove('X2', t_sw + 0.55, [(-3.75, 2.3), (-3.4, 3.15), (-2.45, 2.95)], 'shuffle', tag='switches onto the screener (high side)')
    p.lmove('O4', t_sw + 1.25, [(-3.25, 2.0)], 'jog', tag='seals him on the block')
    p.act('O4', {'type': 'face', 'face': 'O2', 'from': r3(t_sw + 1.3), 'to': r3(end + 2.8)})
    p.mark('seal', t_sw + 1.25)
    rel, c = catch_shoot(p, 'O2', WING, end, shoot=False)
    # O5 pops to the elbow: the entry lane is clear
    s2 = p._screen_body('O5')
    s2['t_off'] = r3(min(s2['t_off'], c - 0.45))
    p.lmove('O5', r3(c - 0.4), [(-2.3, 7.4), (-1.6, 7.75)], 'jog', tag='pops: clears the lane')
    p.lmove('X5', r3(c - 0.2), [(-1.25, 6.75)], 'shuffle', tag='follows')
    t = r3(c + 0.9)
    p.hold_to(t)
    c2 = p.pass_('O2', 'O4', t, style='bounce', mark='p_post')
    fin = (-1.1, 1.2)
    p.layup('O4', c2, finish=fin)
    p.lmove('X2', c2 + 0.2, [(-1.6, 2.3)], 'run', tag='beaten')
    p.claim(type='open', player='O4', at='p_post_c', min=0.7, says='mismatch: seal and score')
    return reg(p)


# =================================================================================================== SECONDARY: PICK AND ROLL
def pnr(pid, title):
    """the straight cut, but X2 fights through and recovers: O2 catches, X2 closes out, no shot. O4 clears to the
    corner (X4 goes with him: the roll lane is empty). O5 follows the ball and sets a ball screen on X2's middle side;
    O2 drives middle, X5 (the help) steps up to the ball, O5 rolls behind him: bounce pass, layup"""
    p = STPlay(pid, title)
    go = setup(p, x5=(-2.15, 5.3))
    end = p.cut('O2', go, R_WING, 'cut', name='straight', tag='comes off')
    p.mark('cut', go)
    fl = 0.25 + dist(TOP, WING) / 11.0
    rel = r3(end - fl + 0.12)
    p.chase('X2', 'O2', 0.0, rel + fl - 0.15, [(0.0, 'ihip'), (go + 1.4, 'hip')], **{**CHASE, 'bump': 0.15})
    rel, c = catch_shoot(p, 'O2', WING, end, shoot=False)
    p.lmove('X2', c - 0.1, [front(WING, 0.95)], 'closeout', tag='recovers: no shot')
    p.mark('recover', c)
    # O4 clears to the corner, X4 goes with him: the paint is empty
    s1 = p._screen_body('O4')
    s1['t_off'] = r3(min(s1['t_off'], c - 0.05))
    p.lmove('O4', c, [(-4.6, 2.0), (-6.35, 1.6)], 'jog', tag='clears to the corner')
    p.lmove('X4', c + 0.15, [(-3.3, 2.75), (-5.25, 2.35)], 'jog', tag='goes with him')
    # the second screener follows the ball: ball screen on X2's middle side
    bs = (-3.4, 7.75)
    t_bs = r3(c + 1.1)
    s2 = p._screen_body('O5')
    s2['t_off'] = r3(min(s2['t_off'], c - 0.05))
    p.set_at('O5', t_bs, t_bs + 1.0, bs, 'jog', target='X2', label='ballscreen')
    p.lmove('X5', c + 0.2, [(-2.35, 6.2)], 'shuffle', tag='drops with the screener')
    p.mark('bs', t_bs)
    t_d = r3(t_bs + 0.3)
    p.hold_to(t_d)
    p.lmove('O1', r3(t_d - 0.3), [(1.6, 8.6), (3.7, 7.4)], 'jog', tag='relocates: opens the middle')
    p.lmove('X1', r3(t_d - 0.15), [(1.4, 7.7), (2.9, 6.8)], 'shuffle', tag='follows')
    DR = [(-4.25, 8.55), (-3.15, 8.8), (-2.2, 7.85), (-1.55, 6.75), (-1.2, 6.0)]
    dend = p.drive('O2', t_d, DR, t_d + 2.3)
    p.mark('drive', t_d)
    # X2 runs into the ball screen, then fights over the top: a step behind the drive
    hit = p.lmove('X2', r3(t_d - 0.05), [(-3.8, 7.3)], 'shuffle', tag='hits the ball screen')
    bsev = p._screen_body('O5', t_bs + 0.1)
    bsev['contact'], bsev['target'] = r3(hit - 0.05), 'X2'
    p.stagger['contacts'].append({'screener': 'O5', 'defender': 'X2', 't': r3(hit - 0.05), 'v': 1.5})
    p.lmove('X2', r3(hit + 0.1), [(-4.3, 8.15), (-4.05, 8.95), (-3.25, 9.3), (-2.45, 8.95), (-2.0, 8.0), (-1.85, 7.35)], 'run', tag='fights over the top: a step behind')
    t_roll = r3(t_bs + 0.95)
    p.lmove('O5', t_roll, [(-3.2, 6.55), (-2.95, 4.5), (-1.85, 2.9)], 'run', tag='rolls')
    p.roll('O5', t_roll, t_roll + 1.6)
    p.mark('roll', t_roll)
    p.lmove('X5', t_d + 0.6, [(-0.95, 4.95)], 'run', tag='the help steps up to the ball')
    p.mark('help', t_d + 0.6)
    fin = (-0.35, 1.45)
    tc = p.catch_on_run('O5', t_roll + 0.4, fin, 2.35)
    c2 = p.lead_pass('O2', 'O5', tc, style='bounce', mark='p_roll')
    p.layup('O5', c2, finish=fin)
    p.lmove('X4', c2 - 0.4, [(-3.2, 2.0)], 'run', tag='rotates late')
    p.lmove('X5', c2 + 0.1, [(-0.95, 2.85)], 'run', tag='turns to the roller')
    p.claim(type='open', player='O5', at='p_roll_c', min=1.0, says='the help steps up: the roller is open')
    return reg(p)


# =================================================================================================== MISTAKES
def m_close(pid, title):
    """screens too close together (1.5 m): X5 sits between both screeners and guards both; X2 trails, X5 steps out: the
    catch is contested, no shot (reset)"""
    p = STPlay(pid, title)
    close2 = (-3.3, 3.95)
    go = setup(p, spot2=close2, x5=(-2.35, 4.6))
    RC = [(-3.95, 1.75), (-3.72, 2.55), (-3.9, 3.35), (-4.3, 4.2), (-4.5, 5.6), (-4.55, 7.05), WING]
    end = p.cut('O2', go, RC, 'cut', name='straight', tag='off one big screen')
    p.mark('cut', go)
    p.chase('X2', 'O2', 0.0, end + 1.6, [(0.0, 'ihip'), (end - 0.2, ('help', CONTEST))], screens=['O4', 'O5'], side='over',
            avoid=['X4', 'X5'], lag=0.12)
    rel, c = catch_shoot(p, 'O2', WING, end, shoot=False)
    p.lmove('X5', go + 0.6, [(-3.0, 5.0)], 'shuffle', tag='one defender guards both screens')
    p.mark('both', go + 0.6)
    p.hold_to(c + 1.2)
    p.pass_('O2', 'O1', r3(c + 1.2), style='chest', mark='p_reset')
    p.claim(type='open', player='O2', at='p_wing_c', min=0.0, says='contested: no shot')
    return reg(p)


def m_angle(pid, title):
    """wrong screening angle: O4 stands off the defender's path (parallel to the cut); X2 slides past with no contact"""
    p = STPlay(pid, title)
    # V2 C-030-1: O4 jogs into the badly angled spot late (set 0.6 s before the go, V1 stood there 5.9 s) and steps out of
    # the lane once X2 has slid past: < 2.8 s in the restricted area. What is taught (no contact) does not change.
    go = setup(p, t1=2.4, step=2.05, spot1=(-1.85, 3.35), x4=(-1.05, 4.05), off1=3.8, kind1='jog', o4_0=(-3.05, 3.5))
    end = p.cut('O2', go, R_WING, 'cut', name='straight', tag='off the screens')
    p.mark('cut', go)
    p._screen_body('O4')['hit'] = False
    p.lmove('O4', 3.8, [(-2.85, 3.1)], 'run', tag='steps out of the lane')
    p.chase('X2', 'O2', 0.0, end + 1.6, [(0.0, 'ihip'), (end - 0.2, ('help', CONTEST))], screens=['O4', 'O5'], side='over',
            avoid=['X4', 'X5'], lag=0.16, see=1.2)
    p.mark('slide', tclose(p, 'O2', (-1.85, 3.35)))
    rel, c = catch_shoot(p, 'O2', WING, end, shoot=False)
    p.hold_to(c + 1.2)
    p.pass_('O2', 'O1', r3(c + 1.2), style='chest', mark='p_reset')
    return reg(p)


def m_moving(pid, title, tl=None):
    """moving screen: O5 steps into X2's path as he arrives (still moving at the contact): offensive foul, the ball is
    dead (O1 keeps it). Two passes: the first (O5 static) finds when X2 arrives, the second times O5's lunge."""
    p = STPlay(pid, title)
    go = setup(p)
    end = p.cut('O2', go, R_WING, 'cut', name='straight', tag='off the screens')
    p.mark('cut', go)
    s2 = p._screen_body('O5')
    if tl is None:
        p.chase('X2', 'O2', 0.0, end, [(0.0, 'ihip')], screens=['O4'], side='over', avoid=['X4', 'X5', 'O5'], lag=0.14)
        tl = next(t for t in (r3(go + k * 0.02) for k in range(300)) if dist(p.pos('X2', t), S2) < 2.3)
        return m_moving(pid, title, tl=r3(tl))
    # O5 lunges 0.6 m into the lane as X2 arrives: still moving at the contact
    s2['t_off'] = r3(tl - 0.02)
    p.m['O5'].hold(tl - 0.02)
    p.lmove('O5', tl, [(-3.45, 5.55)], 'shuffle', tag='MOVING SCREEN: steps into him')
    p.chase('X2', 'O2', 0.0, tl + 0.9, [(0.0, 'ihip')], screens=['O4'], side='over', avoid=['X4', 'X5', 'O5'], lag=0.14, bump=0.5)
    ct = min((r3(tl + k * 0.02) for k in range(40)), key=lambda t: dist(p.pos('X2', t), p.pos('O5', t)))
    p.screen('O5', 'X2', r3(tl), r3(tl + 0.8), contact=ct, kind='off-ball', legal=False, label='moving')
    p.mark('foul', ct)
    # the whistle: X2 is knocked off his line and stops
    mv = p.m['X2']
    mv.wp = [w for w in mv.wp if w[0] <= ct + 0.12]
    mv.pos, mv.t = (mv.wp[-1][1], mv.wp[-1][2]), mv.wp[-1][0]
    p.stop('X2', ct + 0.12, 0.45)
    p.m['X2'].hold(ct + 1.8)
    p.hold_to(ct + 2.0)
    return reg(p, end=ct + 2.2)


def m_early(pid, title):
    """poor timing: O2 leaves before the first screen is set (O4 still walking in): the screen is set after he has gone
    past, X2 is never hit and stays attached: contested catch, no shot"""
    p = STPlay(pid, title)
    go = setup(p, t1=3.2, t2=3.9, step=0.6, o4_0=(-2.7, 4.3))   # V2: starts above the route (V1 started in the lane)
    end = p.cut('O2', go, R_WING, 'cut', name='straight', tag='leaves too early')
    p.mark('cut', go)
    p._screen_body('O4')['hit'] = False
    p.chase('X2', 'O2', 0.0, end + 1.6, [(0.0, 'ihip'), (end - 0.2, ('help', CONTEST))], screens=['O4', 'O5'], side='over',
            avoid=['X4', 'X5', 'O4', 'O5'], lag=0.14)
    rel, c = catch_shoot(p, 'O2', WING, end, shoot=False)
    p.hold_to(c + 1.2)
    p.pass_('O2', 'O1', r3(c + 1.2), style='chest', mark='p_reset')
    return reg(p)


def build(only=None):
    L = [(straight, 'e2al30-straight', 'E2AL-030 straight cut: caught on the screens, catch and shoot'),
         (curl2, 'e2al30-curl2', 'E2AL-030 curl after the second screen'),
         (curl1, 'e2al30-curl1', 'E2AL-030 curl after the first screen'),
         (fade, 'e2al30-fade', 'E2AL-030 fade: he cuts under, fade to the corner'),
         (toplock, 'e2al30-toplock', 'E2AL-030 rejecting the screens: top lock, backdoor'),
         (slip, 'e2al30-slip', 'E2AL-030 switch: the first screener slips'),
         (mismatch, 'e2al30-mismatch', 'E2AL-030 clean switch: seal the mismatch'),
         (pnr, 'e2al30-pnr', 'E2AL-030 secondary action: pick and roll'),
         (m_close, 'e2al30-m-close', 'E2AL-030 mistake: screens too close together'),
         (m_angle, 'e2al30-m-angle', 'E2AL-030 mistake: wrong screening angle'),
         (m_moving, 'e2al30-m-moving', 'E2AL-030 mistake: moving screen'),
         (m_early, 'e2al30-m-early', 'E2AL-030 mistake: poor timing'),
         (lambda a, b: fade(a, b, blind=True), 'e2al30-m-blind', 'E2AL-030 mistake: running without reading'),
         (lambda a, b: slip(a, b, force=True), 'e2al30-m-force', 'E2AL-030 mistake: predetermining the shot')]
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
