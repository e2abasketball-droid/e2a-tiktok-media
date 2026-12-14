#!/usr/bin/env python3
"""E2A LEARN 001 - HOW TO ATTACK A 2-3 ZONE DEFENSE: every play of the lesson (game speed; the edit remaps time to the voice).

Coach frame (learn/lib/playkit.py): sx = meters right of the basket line as seen from half court, y = meters from the
baseline. Zone numbering: X1 top-left, X2 top-right, X3 low-left, X4 low-right, X5 middle. Offence: 1 point guard,
2/3 wings, 4 forward (high post), 5 center (short corner / baseline).

  python3 learn/episodes/E2AL-001/plays.py        -> template/tactical/plays/e2al-*.json  (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import Play, SPOTS, zone_spots, r3  # noqa: E402

ALL = {}


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def mix(a, b, w):
    """spots between two zone pictures (w = share of b) - a lazy, half-done shift"""
    return {x: (a[x][0] + (b[x][0] - a[x][0]) * w, a[x][1] + (b[x][1] - a[x][1]) * w) for x in a}


LINEUP_5OUT = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': 'L_CORNER'}
# V4 (13 Dec 2026, audit F-016, FIBA 3 s): every high-post spot is ON or above the free-throw line (y >= 5.95)
HP = (0.0, 6.05)
LINEUP_131 = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': HP, 'O5': 'R_SHORT'}


# ------------------------------------------------------------------------------------------------ CHAPTER 1 (+2)
def c1_shift():
    """ball circulation: top -> wing -> corner -> wing -> top -> other wing -> other corner; the zone shifts on every pass"""
    p = Play('e2al-c1-shift', 'E2AL-001 ch1: the 2-3 zone shifts with every pass')
    p.start(LINEUP_5OUT, zone_spots('TOP'))
    c = p.pass_('O1', 'O2', 1.0, mark='p_wing'); p.zone(1.0, 'R_WING', catch=c, onball='X2')
    c = p.pass_('O2', 'O4', 3.4, mark='p_corner'); p.zone(3.4, 'R_CORNER', catch=c, onball='X4')
    c = p.pass_('O4', 'O2', 5.8, mark='p_back'); p.zone(5.8, 'R_WING', catch=c, onball='X2')
    c = p.pass_('O2', 'O1', 7.4, mark='p_top'); p.zone(7.4, 'TOP', catch=c)
    c = p.pass_('O1', 'O3', 8.8, mark='p_lwing'); p.zone(8.8, 'L_WING', catch=c, onball='X1')
    c = p.pass_('O3', 'O5', 10.6, mark='p_lcorner')
    # V4 F-004: X3 closes out 0.1 s later and stops 1.25 m short of the catcher, on the baseline side (the corner pass no longer brushes his hands)
    p.zone(10.6, {**zone_spots('L_CORNER'), 'X3': (-5.6, 1.35)}, catch=c, onball='X3', react={'X3': 0.26})
    return reg(p)


# ------------------------------------------------------------------------------------------------ CHAPTER 3
def c3_bad():
    """poor spacing: every attacker in front of a defender, two bigs in the paint; the zone barely moves"""
    p = Play('e2al-c3-bad', 'E2AL-001 ch3: ineffective spacing (attackers in front of defenders, crowded paint)')
    off = {'O1': (-1.9, 8.35), 'O2': (1.9, 8.35), 'O3': (4.75, 3.45), 'O4': (-2.75, 4.2), 'O5': (2.7, 3.2)}   # V4: crowded but outside the lane (3 s)
    p.start(off, zone_spots('TOP'))
    base = zone_spots('TOP')
    c = p.pass_('O1', 'O2', 1.4, mark='p1')
    p.zone(1.4, {**base, 'X2': (1.6, 7.25), 'X1': (-1.2, 7.0), 'X4': (3.5, 2.75)}, catch=c)
    c = p.pass_('O2', 'O3', 3.4, mark='p2', style='bounce')
    p.zone(3.4, {**base, 'X2': (1.6, 7.25), 'X1': (-1.2, 6.9), 'X4': (3.9, 2.95), 'X5': (0.5, 2.85)}, catch=c)
    c = p.pass_('O3', 'O2', 5.3, mark='p3', style='bounce')
    p.zone(5.3, {**base, 'X2': (1.25, 7.3), 'X1': (-1.2, 7.0), 'X4': (3.5, 2.75)}, catch=c)   # V4 F-005: X2 0.3 m off the bounce-pass lane
    return reg(p, end=7.2)


def c3_good():
    """1-3-1: one guard splits the top, wings in the gaps, high post, short corner; then everybody re-spaces on a pass"""
    p = Play('e2al-c3-good', 'E2AL-001 ch3: effective spacing (1-3-1 in the gaps) and re-spacing on the shift')
    p.start(LINEUP_131, zone_spots('TOP'))
    c = p.pass_('O1', 'O2', 2.0, mark='p1')
    p.zone(2.0, 'R_WING', catch=c, onball='X2')
    # the attackers re-space into the next gaps while the zone shifts
    p.move('O4', 2.35, [(1.35, 6.0)], 'jog')           # ball-side high post, behind the dropping top defender
    p.move('O1', 2.4, [(-2.6, 8.4)], 'jog')            # opposite slot: the reversal pass
    p.move('O3', 2.5, [(-5.9, 4.4)], 'jog')            # weak-side gap, behind the weak-side low defender's view
    p.mark('respace', 2.35)
    return reg(p, end=6.0)


# ------------------------------------------------------------------------------------------------ CHAPTER 4
C4_START = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': (-2.8, 5.9), 'O5': 'R_SHORT'}
C4_WING = {**zone_spots('R_WING'), 'X1': (-0.4, 6.2), 'X4': (4.45, 3.3)}


def c4_prefix(pid, title):
    p = Play(pid, title)
    p.start(C4_START, zone_spots('TOP'))
    c = p.pass_('O1', 'O2', 0.6, mark='p_wing')
    p.zone(0.6, C4_WING, catch=c, onball='X2')
    p.move('O4', 1.05, [(-1.0, 5.4), (0.4, 5.55), (1.0, 6.0)], 'cut', tag='flash')   # V4: flash under X1, catch on the line    # flash to the free-throw line
    p.mark('flash', 1.05)
    c = p.pass_('O2', 'O4', r3(p.m['O4'].t - 0.32), mark='p_hp', fl=0.646)   # V4: V3 flight kept (voice anchors)
    return p, c


def c4_reads():
    # READ 1: nobody steps up -> catch, square up, shoot
    p, c = c4_prefix('e2al-c4-r1', 'E2AL-001 ch4 read 1: high post catch, nobody steps up, shot')
    p.zone(c - 0.2, {'X1': (-0.95, 6.55), 'X5': (1.75, 2.45)}, only={'X1', 'X5'})
    p.shot('O4', r3(c + 0.62), three=False)
    p.claim(type='open', player='O4', at='shot', min=1.8, says='nobody steps up: open shot at the free-throw line')
    reg(p, read=1)
    # READ 2: the middle defender steps up -> five cuts behind him from the short corner -> layup
    p, c = c4_prefix('e2al-c4-r2', 'E2AL-001 ch4 read 2: middle defender steps up, five cuts behind him')
    p.zone(c - 0.25, {'X5': (0.65, 4.7)}, only={'X5'}, kinds={'X5': 'closeout'}, react={'X5': 0.0})
    p.mark('stepup', c - 0.25)
    p.move('O5', r3(c + 0.05), [(3.0, 1.15), (2.0, 1.7)], 'cut', tag='dive')
    t_hit = r3(c + 0.42)
    c2 = p.pass_('O4', 'O5', t_hit, style='bounce', lead=True, mark='p_sc', fl=0.585)
    p.zone(t_hit + 0.15, {'X3': (-0.6, 2.05), 'X4': (3.55, 2.4)}, only={'X3', 'X4'})
    p.layup('O5', c2, finish=(0.6, 1.4))
    p.claim(type='open', player='O5', at='p_sc_c', min=1.5, says='the space behind the middle defender')
    reg(p, read=2)
    # READ 3: the top defenders collapse -> pass back out -> open three
    p, c = c4_prefix('e2al-c4-r3', 'E2AL-001 ch4 read 3: top defenders collapse, kick out for the open three')
    p.zone(c - 0.2, {'X1': (0.2, 6.05), 'X2': (1.95, 4.7)}, only={'X1', 'X2'}, kinds={'X2': 'run'})
    p.mark('collapse', c - 0.2)
    t_out = r3(c + 0.55)
    c2 = p.pass_('O4', 'O2', t_out, mark='p_out', fl=0.646)
    p.zone(t_out + 0.12, {'X2': (3.7, 5.7)}, only={'X2'}, kinds={'X2': 'closeout'}, react={'X2': 0.2})
    p.shot('O2', r3(c2 + 0.55), three=True)
    p.claim(type='open', player='O2', at='p_out_c', min=2.0, says='the open shooter on the perimeter')
    reg(p, read=3)


# ------------------------------------------------------------------------------------------------ CHAPTER 5
def c5_bad():
    """the ball moves, nobody threatens: receivers far from the line, slow holds; the zone shifts without effort"""
    p = Play('e2al-c5-bad', 'E2AL-001 ch5: ball movement without a threat')
    off = {'O1': (0.0, 10.4), 'O2': (6.1, 8.75), 'O3': (-6.1, 8.75), 'O4': (6.9, 2.6), 'O5': (-6.9, 2.6)}
    p.start(off, zone_spots('TOP'))
    T, W, LW = zone_spots('TOP'), zone_spots('R_WING'), zone_spots('L_WING')
    c = p.pass_('O1', 'O2', 0.8, mark='p1'); p.zone(0.8, mix(T, W, 0.45), catch=c)
    c = p.pass_('O2', 'O1', 3.0, mark='p2'); p.zone(3.0, T, catch=c)
    c = p.pass_('O1', 'O3', 5.0, mark='p3'); p.zone(5.0, mix(T, LW, 0.45), catch=c)
    for o in ('O1', 'O2', 'O3'):
        p.act(o, {'type': 'face', 'from': 0.0, 'to': 7.5, 'face': 'ball'})
    return reg(p, end=7.5)


def c5_good():
    """the same passes with intent: catch on the line ready to shoot, quick ball, real closeouts"""
    p = Play('e2al-c5-good', 'E2AL-001 ch5: ball movement with intent (catch ready, closeouts)')
    p.start(LINEUP_5OUT, zone_spots('TOP'))
    c = p.pass_('O1', 'O2', 0.6, mark='p1'); p.zone(0.6, 'R_WING', catch=c, onball='X2')
    c = p.pass_('O2', 'O1', r3(c + 0.5), mark='p2'); p.zone(p.marks['p2'], 'TOP', catch=c)
    c = p.pass_('O1', 'O3', r3(c + 0.45), mark='p3'); p.zone(p.marks['p3'], 'L_WING', catch=c, onball='X1')
    return reg(p, end=c + 2.2)


def c5_skip():
    """quick reversal, then a skip pass over the top to the weak-side corner"""
    p = Play('e2al-c5-skip', 'E2AL-001 ch5: quick reversal + skip pass')
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': (-1.1, 6.0), 'O5': 'R_SHORT'}, zone_spots('R_WING'), ball='O2')
    c = p.pass_('O2', 'O1', 0.6, mark='p_rev1'); p.zone(0.6, 'TOP', catch=c)
    c = p.pass_('O1', 'O3', r3(c + 0.35), mark='p_rev2'); p.zone(p.marks['p_rev2'], {**zone_spots('L_WING'), 'X1': (-4.4, 5.7)}, catch=c, onball='X1')
    p.move('O2', r3(c - 0.2), [(6.0, 3.9), (6.85, 1.4)], 'jog', tag='drift')   # weak-side drift to the corner
    p.move('O5', r3(c - 0.1), [(2.6, 0.85), (-4.25, 0.95)], 'run', tag='baseline')
    t_skip = r3(max(c + 1.3, p.m['O2'].t - 0.2))
    c2 = p.pass_('O3', 'O2', t_skip, style='overhead', mark='p_skip', arc=3.4, z_cap=3.4)   # V4 F-001: apex <= 3.4 m
    end_skip = t_skip + 1.765 + 1.8                    # V3 play length kept (the edit's time remaps)
    p.zone(t_skip + 0.1, {'X4': (6.0, 1.8), 'X5': (1.5, 2.3), 'X3': (-3.6, 1.5)}, only={'X4', 'X5', 'X3'}, react={'X4': 0.5}, onball='X4')
    p.claim(type='open', player='O2', at='p_skip_c', min=1.4, says='the skip pass reaches the weak side first (late closeout)')
    return reg(p, end=end_skip)


def c5_overload():
    """overload: three attackers on the ball side (wing, corner, short corner) against two defenders"""
    p = Play('e2al-c5-overload', 'E2AL-001 ch5: strong-side overload (3 v 2)')
    p.start(LINEUP_131, zone_spots('TOP'))
    p.move('O3', 0.3, [(-5.2, 3.6), (-3.0, 0.62), (0.0, 0.55), (3.6, 0.5), (6.85, 1.25)], 'run', tag='cut through')
    p.zone(0.6, {'X3': (-2.9, 2.2), 'X5': (0.3, 2.55)}, only={'X3', 'X5'})
    p.move('O5', 2.6, [(3.2, 1.55)], 'jog')
    t = r3(p.m['O3'].t - 0.4)
    c = p.pass_('O1', 'O2', t, mark='p_wing')
    p.zone(t, {**zone_spots('R_WING'), 'X1': (-0.75, 6.4), 'X2': (3.9, 6.6), 'X4': (5.75, 2.05), 'X5': (1.15, 2.45)}, catch=c, onball='X2')
    p.mark('overload', c)
    t2 = r3(c + 0.75)
    c2 = p.pass_('O2', 'O5', t2, style='bounce', mark='p_sc')
    p.zone(t2 + 0.1, {'X5': (2.5, 1.95), 'X4': (4.2, 1.7)}, only={'X5', 'X4'}, react={'X5': 0.25, 'X4': 0.1})
    p.claim(type='open', player='O5', at='p_sc', min=1.5, says='two defenders cannot cover three')
    return reg(p, end=c2 + 1.6)


def c5_drive():
    """attacking a hard closeout: fake, drive the gap, two defenders stop the ball, the next pass is open"""
    p = Play('e2al-c5-drive', 'E2AL-001 ch5: attack the closeout, drive the gap, next pass')
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': HP, 'O5': 'L_SHORT'}, zone_spots('TOP'))
    c = p.pass_('O1', 'O3', 0.6, mark='p_wing')
    p.zone(0.6, {**zone_spots('L_WING'), 'X1': (-4.15, 6.3), 'X2': (0.4, 5.2)}, catch=c, onball='X1', kinds={'X1': 'sprint'})   # V4: X2 sits under the high post
    p.act('O3', {'type': 'face', 'from': c + 0.04, 'to': c + 0.42, 'face': 'rim'})
    p.mark('fake', c + 0.05)
    d0 = r3(c + 0.45)
    d1 = p.dribble('O3', d0, d0 + 1.0, [(-4.75, 5.75), (-3.75, 4.6)], mark='drive')
    p.move('O5', d0 + 0.3, [(-5.4, 1.1)], 'drift')
    p.zone(d0 + 0.15, {'X3': (-3.45, 3.6), 'X2': (-2.6, 5.75)}, only={'X3', 'X2'}, kinds={'X3': 'shuffle'})
    p.zone(d0 + 0.45, {'X1': (-4.75, 6.1)}, only={'X1'})
    p.mark('two', d0 + 0.6)
    c2 = p.pass_('O3', 'O5', r3(d1 + 0.05), style='bounce', mark='p_next')
    p.zone(d1 + 0.15, {'X5': (-2.3, 1.6)}, only={'X5'})
    p.claim(type='open', player='O5', at='p_next_c', min=1.4, says='two defenders on the ball: the next pass is open')
    return reg(p, end=c2 + 1.6)


# ------------------------------------------------------------------------------------------------ CHAPTER 6
C6_START = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': (-2.3, 6.0), 'O5': 'R_SHORT'}   # V4: elbow on the line


def c6(pid, title):
    p = Play(pid, title)
    p.start(C6_START, zone_spots('TOP'))
    return p, p.pass_('O1', 'O2', 0.5, mark='p_wing')


def c6_reads():
    W = zone_spots('R_WING')
    # A late closeout -> shoot
    p, c = c6('e2al-c6-a-shoot', 'E2AL-001 ch6 A: late closeout -> shoot')
    p.zone(0.5, {**W, 'X2': (3.2, 6.45)}, catch=c, react={'X2': 0.45}, kinds={'X2': 'shuffle'})
    p.shot('O2', r3(c + 0.5), three=True)
    p.claim(type='open', player='O2', at='shot', min=1.8, says='late closeout: shoot')
    reg(p, read='shoot')
    # B out-of-control closeout -> drive the gap -> two defenders -> kick to the top
    p, c = c6('e2al-c6-b-drive', 'E2AL-001 ch6 B: closeout out of control -> drive the gap')
    p.zone(0.5, {**W, 'X2': (4.35, 7.25)}, catch=c, onball='X2', kinds={'X2': 'sprint'}, react={'X2': 0.0})
    p.act('O2', {'type': 'face', 'from': c + 0.04, 'to': c + 0.38, 'face': 'rim'})
    d0 = r3(c + 0.4)
    d1 = p.dribble('O2', d0, d0 + 0.95, [(3.9, 5.75), (2.85, 5.05)], mark='drive')
    p.zone(d0 + 0.1, {'X1': (1.85, 5.25), 'X5': (2.4, 3.75)}, only={'X1', 'X5'})
    p.zone(d0 + 0.35, {'X2': (4.2, 6.4)}, only={'X2'})
    p.move('O1', 0.9, [(-1.2, 8.6)], 'jog')
    c2 = p.pass_('O2', 'O1', r3(d1 + 0.05), mark='p_kick')
    p.claim(type='open', player='O1', at='p_kick_c', min=2.0, says='the drive pulls two defenders')
    reg(p, read='drive')
    # C nobody on the high post -> hit the high post
    p, c = c6('e2al-c6-c-highpost', 'E2AL-001 ch6 C: top defender stays high, high post open')
    p.zone(0.5, {**W, 'X1': (-0.75, 7.25)}, catch=c, onball='X2')
    p.move('O4', 0.95, [(-0.8, 5.7), (0.75, 6.0)], 'cut', tag='flash')
    c2 = p.pass_('O2', 'O4', r3(p.m['O4'].t - 0.3), mark='p_hp', fl=0.674)
    p.claim(type='open', player='O4', at='p_hp_c', min=1.7, says='nobody on the high post')
    reg(p, read='highpost', end=c2 + 1.6)
    # D the low defender jumps out -> short corner
    p, c = c6('e2al-c6-d-short', 'E2AL-001 ch6 D: low defender jumps out to the wing, short corner open')
    p.zone(0.5, {**W, 'X4': (4.2, 6.15), 'X2': (2.6, 7.4), 'X5': (1.6, 2.55)}, catch=c, onball='X4', kinds={'X4': 'closeout'})
    c2 = p.pass_('O2', 'O5', r3(c + 0.6), style='bounce', mark='p_sc')
    p.zone(c + 0.7, {'X5': (2.85, 1.6)}, only={'X5'})
    p.claim(type='open', player='O5', at='p_sc_c', min=1.3, says='the short corner opens behind him')
    reg(p, read='short', end=c2 + 1.6)
    # E the whole zone overplays this side -> reverse the ball
    p, c = c6('e2al-c6-e-reverse', 'E2AL-001 ch6 E: zone overplays the ball side -> reverse')
    p.zone(0.5, {**W, 'X1': (1.55, 6.35), 'X3': (0.45, 2.45), 'X5': (2.45, 2.35)}, catch=c, onball='X2')
    c2 = p.pass_('O2', 'O1', r3(c + 0.4), mark='p_rev1')
    p.zone(p.marks['p_rev1'], {'X1': (0.4, 7.4), 'X2': (2.6, 7.2), 'X3': (-1.6, 2.4), 'X5': (1.0, 2.5)}, only={'X1', 'X2', 'X3', 'X5'})
    c3 = p.pass_('O1', 'O3', r3(c2 + 0.3), mark='p_rev2')
    p.zone(p.marks['p_rev2'], {'X1': (-3.4, 6.65), 'X3': (-3.6, 2.7)}, only={'X1', 'X3'}, onball='X1')
    p.claim(type='open', player='O3', at='p_rev2_c', min=1.8, says='the reversal beats the overplay')
    reg(p, read='reverse', end=c3 + 1.6)
    # F the weak side sinks -> skip
    p, c = c6('e2al-c6-f-skip', 'E2AL-001 ch6 F: weak side sinks into the paint -> skip pass')
    p.zone(0.5, {**W, 'X1': (-0.25, 7.95), 'X3': (-0.6, 2.75)}, catch=c, onball='X2')
    c2 = p.pass_('O2', 'O3', r3(c + 0.55), style='overhead', arc=3.4, mark='p_skip', z_cap=3.4)   # V4 F-001
    end_f = p.marks['p_skip'] + 1.46 + 1.6             # V3 play length kept
    p.zone(p.marks['p_skip'] + 0.1, {'X3': (-4.0, 4.5), 'X1': (-2.2, 7.2)}, only={'X3', 'X1'}, onball='X3')
    p.claim(type='open', player='O3', at='p_skip_c', min=2.0, says='skip to the open weak side')
    reg(p, read='skip', end=end_f)


# ------------------------------------------------------------------------------------------------ CHAPTER 7
def c7_full():
    """complete possession: entry, reversal (five runs the baseline), closeout attacked, high post, short corner finish"""
    p = Play('e2al-c7-full', 'E2AL-001 ch7: complete possession vs the 2-3 zone')
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': (0.35, 6.0), 'O5': 'R_SHORT'}, zone_spots('TOP'))
    c = p.pass_('O1', 'O2', 0.7, mark='p_entry'); p.zone(0.7, {**zone_spots('R_WING'), 'X1': (-0.2, 6.5)}, catch=c, onball='X2')   # V4: X1 beside the high post
    p.move('O4', 1.0, [(0.9, 6.0)], 'adjust')
    c = p.pass_('O2', 'O1', r3(c + 0.85), mark='p_rev1')
    p.zone(p.marks['p_rev1'], 'TOP', catch=c)
    p.move('O5', r3(p.marks['p_rev1'] - 0.1), [(2.2, 0.62), (-2.2, 0.62), (-4.25, 0.95)], 'run', tag='baseline')
    p.mark('baseline', p.marks['p_rev1'] - 0.1)
    p.move('O4', r3(p.marks['p_rev1'] + 0.2), [(-0.2, 6.05)], 'adjust')
    c = p.pass_('O1', 'O3', r3(c + 0.4), mark='p_rev2')
    p.zone(p.marks['p_rev2'], {**zone_spots('L_WING'), 'X1': (-4.15, 6.3), 'X2': (-0.85, 7.45)}, catch=c, onball='X1')   # V5 (owner 14 Dec): X2 stays on O1, the high post stays open
    p.move('O1', r3(c + 0.1), [(-1.4, 8.7)], 'drift')
    # three attacks the closeout: fake, drive the gap between X1 and X3
    p.act('O3', {'type': 'face', 'from': c + 0.04, 'to': c + 0.36, 'face': 'rim'})
    p.mark('fake', c + 0.05)
    d0 = r3(c + 0.4)
    d1 = p.dribble('O3', d0, d0 + 1.0, [(-4.75, 5.75), (-3.75, 4.6)], mark='drive')
    p.zone(d0 + 0.1, {'X3': (-3.45, 3.6), 'X2': (-1.45, 7.4)}, only={'X3', 'X2'}, kinds={'X3': 'shuffle'})   # V5: X2 shades but stays with O1
    p.zone(d0 + 0.45, {'X1': (-4.75, 6.1)}, only={'X1'})
    p.mark('two', d0 + 0.55)
    p.move('O4', r3(d0 + 0.2), [(-0.6, 6.0)], 'adjust')
    c = p.pass_('O3', 'O4', r3(d1 + 0.05), fl=0.45, mark='p_hp')
    p.zone(p.marks['p_hp'] - 0.05, {'X5': (-0.45, 4.7)}, only={'X5'}, kinds={'X5': 'closeout'}, react={'X5': 0.0})
    p.mark('stepup', p.marks['p_hp'])
    # five reads the step-up and cuts from the short corner into the space behind X5
    p.move('O5', r3(c + 0.05), [(-3.3, 1.2), (-2.35, 1.6)], 'cut', tag='dive')
    t5 = r3(c + 0.6)
    c5 = p.pass_('O4', 'O5', t5, style='bounce', lead=True, mark='p_sc', min_hold=0.6, fl=0.588)
    p.zone(t5 + 0.1, {'X4': (-0.15, 2.3), 'X3': (-3.6, 2.9)}, only={'X4', 'X3'}, react={'X4': 0.15})
    p.mark('late', t5 + 0.1)
    p.layup('O5', c5, finish=(-0.75, 1.35))
    p.move('O2', 3.0, [(5.6, 5.6)], 'drift')
    p.claim(type='open', player='O5', at='p_sc_c', min=1.5, says='five alone in the short corner')
    return reg(p)


if __name__ == '__main__':
    c1_shift(); c3_bad(); c3_good(); c4_reads(); c5_bad(); c5_good(); c5_skip(); c5_overload(); c5_drive(); c6_reads(); c7_full()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(f"{k:22s} {v['duration']:6.2f} s")
