#!/usr/bin/env python3
"""E2A LEARN 053 - THE 2-3 MATCHUP ZONE DEFENSE: every play of the lesson (game speed; the edit remaps time to the voice).

The advanced, practical continuation of E2AL-024: the SAME E2A 2-3 matchup family (learn/lib/matchup.py, rule-simulated
defenders), written as one explicit rulebook (RULES.md in this folder). Coach frame (playkit): sx metres right of the
basket line seen from half court, y from the baseline, rim (0, 1.575).

THE E2A 2-3 MATCHUP RULES (RULES.md has the full text):
  R1 match the top      even front: X1 / X2 one guard each. Odd front: X1 the point, X2 the first wing right, X3 steps
                        up to the left wing.
  R2 back line          inside out: the nearest back-line defender takes the post, the others take the corners
                        (vs 4-out 1-in: X4 the post, X3 / X5 the wings on their side).
  R3 ball / gap / sink  on the ball pressure (between ball and rim); one pass away on the line; two passes away in the paint.
  R4 cutters            follow to the lane line, "YOURS!" / "GOT HIM!", hand him to the area he enters, go back and pick
                        up the filler. Baseline runner: the back line follows him across, the far back-line defender
                        takes him. High-post flash: NO hand-off, his defender goes with him (ball side).
  R5 screens            off-ball: switch by area, called before the screen arrives: the screener's defender takes the
                        cutter, the screened defender takes the screener (no chasing). Ball screen: over the top, the
                        screener's defender shows and recovers (no switch).
  R6 rim + high post    always owned. High-post catch: tight, guards drop into the lanes, back line pinches; high-low: the
                        low post's defender on the high side, the weak side sinks behind (lob).
  R7 talk               every match, exchange and screen is called.
  recovery              drive: the nearest back-line defender stops the ball, everyone rotates one spot, recover and
                        re-match on the kick-out. Rebound: box out the man you have.

Plays reused from E2AL-024 (same functions, re-generated here as e2al53-*): form, twog, rules, cut (zone / good /
double), screen, bscreen, hp, reb. New: alignments (m5out, m4o1i, m3o2i), basecut, flash, pin, bline, hilo, pen, ovl,
stag, formbad, chase, rebwrong, games g1 / g2 / g3.

  python3 learn/episodes/E2AL-053/plays.py   -> template/tactical/plays/e2al53-*.json (+ plays-index.json)
"""
import importlib.util, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, RIM  # noqa: E402
from matchup import MUPlay, SET122, AREA, ZONE23  # noqa: E402

# E2AL-024's play functions (read only: we only rebind its `new`, so the same functions write e2al53-* plays)
_spec = importlib.util.spec_from_file_location('p24', os.path.join(HERE, '..', 'E2AL-024', 'plays.py'))
p24 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p24)
reg, tw, lerp_path, ALL = p24.reg, p24.tw, p24.lerp_path, p24.ALL
SET = dict(SET122)


def _start_for(off, pairs, ball):
    st = {}
    for x, o in pairs.items():
        P = off[o]
        b = off[ball]
        vx, vy = RIM[0] - P[0], RIM[1] - P[1]
        L = math.hypot(vx, vy) or 1.0
        if o == ball:
            st[x] = (P[0] + vx / L * 0.95, P[1] + vy / L * 0.95)
        else:
            st[x] = (P[0] + vx / L * 1.4 + (b[0] - P[0]) * 0.15, P[1] + vy / L * 1.4 + (b[1] - P[1]) * 0.15)
    return st


TOP_FLOOR = 4.6
NO_FLOOR = {'twog', 'ovl', 'hilo-good', 'hilo-bad', 'reb-good', 'rebwrong', 'chase', 'cut-double', 'cut-zone', 'formbad',
            'pen-bad', 'stag-bad', 'pin-nocall'}


def new(pid, title, ball='O1', off=None, defence='matchup', start=None, pairs=None):
    p = MUPlay('e2al53-' + pid, 'E2AL-053 ' + title, defence=defence)
    p.secure_catch = 0.3
    p.avoid = 0.85
    p.paint_sink = True
    p.min_off_default = True
    p.onball_gap = 1.1
    p.avoid_team = 1.1
    off = off or SET
    pairs = pairs or {x: 'O' + x[1] for x in AREA}
    st = start or _start_for(off, pairs, ball)
    p.start(off, st, ball=ball)
    p.pairs0 = pairs
    # V3 (owner review 20 Dec, chapter 10 + every cut / rotation): the top defenders go with a cutter while he crosses
    # their area, hand him off, and come straight back up: never below the top area's floor (matchup.py top_floor,
    # opt-in). Not in the plays where a top defender is a back-line or weak-side rim defender by design (two guards,
    # overload), the deliberate mistakes, the rebounds and the high-low (forced, its own coverage).
    if pid not in NO_FLOOR:
        p.top_floor = {x: TOP_FLOOR for x in ('X1', 'X2', 'X3')}
    return p


p24.new = new          # 024's functions now build e2al53-* plays with these (identical) settings


def settle_start(p):
    """defenders start ON their rule position (no kick on the first frame)"""
    for x in AREA:
        q = p._clear(x, p.rule_pos(x, 0.0), 0.0, {}, 0, r_off=1.3)
        mv = p.m[x]
        mv.wp = [[0.0, round(q[0], 4), round(q[1], 4)]]
        mv.pos = q


def first_t(p, o, cond, after=0.0):
    return next(w[0] for w in p.m[o].wp if w[0] >= after and cond(w[1], w[2]))


# ============================================================================== CH3 alignments
FIVE_OUT = {'O1': (0.0, 8.9), 'O2': (5.0, 6.9), 'O3': (-5.0, 6.9), 'O4': (-6.85, 1.3), 'O5': (6.85, 1.3)}


def m5out():
    """five-out: X1 point, X2 right wing, X3 left wing, X4 / X5 the corners. O1 -> O2: X4 (weak corner, two passes away)
    sinks to the rim; skip O2 -> O4: X4 closes out short, under control."""
    p = new('m5out', 'five-out: the corners belong to the back line', off=FIVE_OUT)
    p.match(0.0)
    c = p.pass_('O1', 'O2', 0.9, mark='p_wing')
    p.mark('sink', r3(c + 1.3))
    tk = r3(c + 2.6)
    c2 = p.pass_('O2', 'O4', tk, style='overhead', mark='p_skip')
    # the closeout comes from the rim, the skip comes from above: he arrives under control on the HIGH side of the
    # corner, off the line of the pass (from the corner it was the pass's own line)
    q0 = p.rule_pos('X4', tk + 0.1)
    p.force('X4', r3(tk + 0.1), r3(c2 + 1.0), lerp_path([(tk + 0.1, q0), (c2 - 0.1, (-4.5, 1.8)), (c2 + 0.9, (-5.6, 1.75))]))
    p.call(r3(tk + 0.1), 'X4', 'BALL!')
    c3 = p.pass_('O4', 'O3', r3(c2 + 1.4), mark='p_up')
    return reg(p, end=c3 + 1.6)


# V2 (C-053-1, three seconds): the post sits on the block, outside the restricted area
FOUR_ONE = {'O1': (-2.45, 8.4), 'O2': (2.45, 8.4), 'O3': (-5.8, 4.8), 'O4': (5.8, 4.8), 'O5': (-2.75, 2.6)}


def m4o1i():
    """four-out one-in (two guards, two wings, a post in the middle): X1 / X2 the guards, X4 the post, X3 / X5 the
    wings on their side."""
    pairs = {'X1': 'O1', 'X2': 'O2', 'X3': 'O3', 'X4': 'O5', 'X5': 'O4'}
    p = new('m4o1i', 'four-out one-in: X4 the post, X3 / X5 the wings', off=FOUR_ONE, pairs=pairs)
    p.match(0.0, pairs)
    c = p.pass_('O1', 'O3', 0.9, mark='p_left')
    c2 = p.pass_('O3', 'O1', r3(c + 1.5), mark='p_back')
    c3 = p.pass_('O1', 'O2', r3(c2 + 1.1), mark='p_guard')
    c4 = p.pass_('O2', 'O4', r3(c3 + 1.1), mark='p_right')
    return reg(p, end=c4 + 1.6)


# V2 (C-053-1): one post on each outside block (V1 +-2.15 = inside the lane for the whole play)
THREE_TWO = {'O1': (0.0, 8.9), 'O2': (5.0, 6.6), 'O3': (-5.0, 6.6), 'O4': (-2.75, 2.0), 'O5': (2.75, 2.0)}


def m3o2i():
    """three-out two-in: X1 / X2 / X3 the perimeter (X3 steps up), X4 and X5 one post each (inside out)."""
    p = new('m3o2i', 'three-out two-in: one post each', off=THREE_TWO)
    p.match(0.0)
    c = p.pass_('O1', 'O2', 0.9, mark='p_wing')
    c2 = p.pass_('O2', 'O1', r3(c + 1.6), mark='p_back')
    c3 = p.pass_('O1', 'O3', r3(c2 + 1.1), mark='p_left')
    return reg(p, end=c3 + 1.6)


# ============================================================================== CH4 cutters
def basecut():
    """baseline runner: O4 runs from the left corner under the basket to the right corner. The back line owns the baseline:
    X4 follows him across, hands him to X5 at the far lane line (YOURS! / GOT HIM!) and takes the post O5 (inside out)."""
    p = new('basecut', 'baseline cut: the back line follows, the far side takes him')
    p.match(0.0)
    c = p.pass_('O1', 'O2', 0.8, mark='p_wing')
    t = r3(c + 0.3)
    p.move('O4', t, [(-5.2, 0.95), (-2.2, 0.85), (0.0, 0.8), (2.2, 0.8), (4.9, 0.95), (6.75, 1.35)], 'cut', vmax=4.2, tag='baseline run')
    p.mark('run', t)
    # O5 makes room: up the lane line to the short post / mid post (still a post)
    p.move('O5', r3(t + 0.2), [(3.2, 3.0)], 'jog', tag='post steps up')
    tl = first_t(p, 'O4', lambda x, y: x > 2.45, t)
    p.mark('lane', tl)
    p.handoff(tl, 'O4', 'X4', 'X5', back_to='O5', t_pick=r3(tl + 0.15))
    p.call(r3(tl + 0.15), 'X5', 'GOT HIM!')
    c2 = p.pass_('O2', 'O1', r3(max(c + 1.6, p.m['O4'].t + 0.4)), mark='p_back')
    c3 = p.pass_('O1', 'O3', r3(c2 + 1.1), mark='p_left')
    return reg(p, end=c3 + 1.5)


def flash():
    """high-post flash from the weak side: ball on the right wing, O3 flashes from the left wing to the ball-side elbow.
    No hand-off at the high post: X3 goes with him, ball side; X4 (two passes away) holds the rim."""
    p = new('flash', 'high-post flash: his defender goes with him')
    p.match(0.0)
    c = p.pass_('O1', 'O2', 0.8, mark='p_wing')
    tf = r3(c + 0.9)
    p.move('O3', tf, [(-2.7, 6.45), (0.75, 6.1)], 'cut', vmax=4.0, tag='flash')   # V2: high post on the line (3 s)
    tar = p.m['O3'].t
    p.mark('flash', tf)
    p.mark('arrive', tar)
    a3, t03 = p.rule_pos('X3', tf - 0.05), tf - 0.05

    def f3(t):   # V2: eased in from his spot (the shorter flash path made the V1 snap 12.7 m/s2)
        u = min(1.0, max(0.0, (t - t03) / 0.5))
        u = u * u * (3 - 2 * u)
        h = tw(p.m['O3'].at(min(t + 0.18, tar)), p.m['O2'].at(t), 0.8)
        return (a3[0] + (h[0] - a3[0]) * u, a3[1] + (h[1] - a3[1]) * u)
    p.force('X3', r3(tf - 0.05), r3(tar + 1.8), f3)
    p.call(r3(tf + 0.15), 'X3', 'FLASH!')
    p.call(r3(tf + 0.45), 'X4', 'RIM!')
    p.hold_to(r3(tar + 1.4))
    c2 = p.pass_('O2', 'O1', r3(tar + 1.4), mark='p_back')
    p.move('O3', r3(c2 + 0.2), [(-2.6, 6.4), (-5.0, 6.9)], 'jog', tag='back out')
    return reg(p, end=c2 + 1.8)


# ============================================================================== CH5 screens
def pin(mode='good'):
    """pin-down on the left: O3 (wing) screens down on X4, O4 comes up from the corner to the wing.
    good: switch by area, called early: X3 (the screener's defender) takes the cutter, X4 stays with the screener.
    nocall: X4 chases into the screen and is stuck, X3 stays on the screener: O4 open at the wing (three)."""
    p = new('pin-' + mode, f'pin-down, switch by area ({mode})')
    p.match(0.0)
    scr = (-5.55, 3.15)
    p.move('O3', 0.5, [(-5.6, 5.2), scr], 'jog', tag='screen down')
    tset = p.m['O3'].t
    p.hold_until('O3', r3(tset + 1.7))
    p.mark('screen', tset)
    tg = r3(tset + 0.1)
    p.move('O4', tg, [(-6.5, 2.0), (-6.45, 3.4), (-5.9, 5.3), (-5.05, 6.85)], 'cut', vmax=4.4, tag='off the pin-down')
    tar = p.m['O4'].t
    p.mark('arrive', tar)
    hit = r3(tg + 0.45)
    if mode == 'good':
        p.call(r3(tset - 0.5), 'X3', 'SWITCH!')
        p.call(r3(tset - 0.3), 'X4', 'SWITCH!')
        p.assign(r3(tset - 0.15), 'X3', 'O4')
        p.assign(r3(tset - 0.15), 'X4', 'O3')
        p.screen('O3', 'X4', tset, r3(tset + 1.7), contact=None, kind='away', hit=False, label='pin')
        p.mark('switch', r3(tset - 0.15))
        p.tune['X3'] = {'a1': 0.1, 'b1': 1.05, 't0': r3(tset - 0.15)}
    else:
        p.screen('O3', 'X4', tset, r3(tset + 1.7), contact=hit, kind='away', label='pin')
        st = p.m['O3'].at(tset)
        stuck = (st[0] - 0.3, st[1] - 0.8)
        p.force('X4', r3(tset - 0.6), r3(hit + 3.6), lerp_path([(tset - 0.6, p.rule_pos('X4', tset - 0.6)), (hit, stuck), (hit + 1.7, stuck), (hit + 3.6, (-4.7, 4.3))]))
        p.assign(r3(hit + 3.6), 'X4', 'O4')
        p.mark('stuck', hit)
    c = p.pass_('O1', 'O4', r3(tar + (0.55 if mode == 'good' else 0.25)), mark='p_wing')
    if mode == 'good':
        c2 = p.pass_('O4', 'O1', r3(c + 1.4), mark='p_back')
        return reg(p, end=c2 + 1.5)
    p.claim(type='open', player='O4', at='p_wing_c', min=2.0, says='no call: the cutter comes off free')
    p.shot('O4', r3(c + 0.5), three=True)
    return reg(p, mistake=True)


def bline():
    """baseline screen: ball on the right wing; O5 steps down into the lane and screens X4, O4 runs the baseline from the
    left corner to the right corner. X5 calls the switch early and picks him up; X4 stays home on the screener."""
    p = new('bline', 'baseline screen: X5 switches, X4 stays home')
    p.match(0.0)
    c = p.pass_('O1', 'O2', 0.8, mark='p_wing')
    scr = (1.45, 1.65)   # V2 (C-053-1): screen nearer the lane line, less time in the restricted area
    p.move('O5', r3(c + 0.1), [(2.3, 1.75), scr], 'jog', tag='baseline screen')
    tset = p.m['O5'].t
    p.hold_until('O5', r3(tset + 1.4))
    tg = r3(tset - 0.25)
    p.move('O4', tg, [(-5.0, 0.95), (-2.0, 0.85), (0.6, 0.72), (2.6, 0.8), (5.0, 1.0), (6.75, 1.35)], 'cut', vmax=4.4, tag='baseline run')
    p.mark('screen', tset)
    tx = first_t(p, 'O4', lambda x, y: x > -0.2, tg)
    # V3 (owner review 20 Dec, 2:56): X5 reads the cut EARLY. As soon as the screener steps down and the runner starts,
    # he calls the switch and goes along the baseline AHEAD of the runner to the corner, on the ball side (between the
    # corner and the passer): he is there before the runner and before the pass, not reacting to the ball in the air.
    p.call(r3(tset - 0.6), 'X5', 'SWITCH!')
    p.call(r3(tset - 0.4), 'X4', 'SWITCH!')
    ta = r3(tg + 0.1)
    x5a = (2.35, 2.75)                  # where he stands before the switch (beside the screener, ball side)
    p.assign(ta, 'X5', 'O4')
    p.assign(ta, 'X4', 'O5')
    tarr = first_t(p, 'O4', lambda x, y: x > 5.6, tg)
    # low along the baseline, under the re-posting screener's path, then up to the ball side of the corner
    p.force('X5', ta, r3(tarr + 0.9), lerp_path([(ta, x5a), (ta + 0.95, (3.3, 1.3)), (ta + 2.05, (5.0, 1.65)), (tarr - 0.5, (5.55, 2.2)), (tarr + 0.9, (5.85, 2.35))]))
    p.no_avoid = {'X5': (ta, r3(tarr + 0.9))}
    p.call(r3(tarr - 0.6), 'X5', 'GOT HIM!')
    p.screen('O5', 'X4', tset, r3(tset + 1.4), contact=None, kind='away', hit=False, label='bscr')
    p.mark('switch', r3(ta))
    p.mark('read', r3(ta))
    p.mark('corner', r3(tarr - 0.5))
    p.move('O5', r3(tset + 1.45), [(2.95, 2.4)], 'run', tag='post re-posts')   # V2: on the block, outside (3 s)
    c2 = p.pass_('O2', 'O4', r3(max(c + 1.2, p.m['O4'].t + 0.2)), mark='p_corner')
    c3 = p.pass_('O4', 'O2', r3(c2 + 1.3), mark='p_back')
    return reg(p, end=c3 + 1.5)


# ============================================================================== CH6 high post / high-low
def hilo(mode='good'):
    """three-out two-in, ball on the left wing. O5 flashes from the right block to the high post (X5 goes with him);
    O3 -> O5. good: X5 tight, X1 / X3 drop into the lanes, X4 fights to the high side of O4 (sealing on the left block),
    X2 (weak side) sinks behind him: no lob, O5 kicks it back out. bad: X2 stays out with O2: lob to O4, layup."""
    p = new('hilo-' + mode, f'high post catch, high-low ({mode})', off=THREE_TWO, ball='O1')
    p.match(0.0)
    c = p.pass_('O1', 'O3', 0.8, mark='p_left')
    tf = r3(c + 0.35)
    p.move('O5', tf, [(1.9, 3.6), (0.45, 6.3)], 'cut', vmax=4.2, tag='flash')   # V2: high post on the line (3 s)
    tar = p.m['O5'].t
    p.mark('flash', tf)
    p.force('X5', r3(tf - 0.05), r3(tar + 0.3), lambda t: tw(p.m['O5'].at(min(t + 0.2, tar)), p.m['O3'].at(t), 0.75))
    p.call(r3(tf + 0.15), 'X5', 'FLASH!')
    tp = r3(tar + 0.15)
    c2 = p.pass_('O3', 'O5', tp, mark='p_hp')
    p.mark('catch', c2)
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(c2 + 0.25), 'to': r3(c2 + 1.0)})
    # O4 seals: steps up the lane line to the mid block, his defender on the high side (between him and the high post)
    p.move('O4', r3(c2 - 0.2), [(-2.72, 2.7)], 'jog', tag='seal')   # V2: seals on the block, outside (3 s)
    p.no_avoid = {'X4': (c2 - 0.3, 99)}
    hs = lambda t: tw(p.m['O4'].at(t), p.m['O5'].at(t), 0.78)
    a4, t04 = p.rule_pos('X4', c2 - 0.3), c2 - 0.3

    def f4(t):
        u = min(1.0, max(0.0, (t - t04) / 0.8))
        u = u * u * (3 - 2 * u)
        h = hs(t)
        return (a4[0] + (h[0] - a4[0]) * u, a4[1] + (h[1] - a4[1]) * u)
    tl = r3(c2 + 1.05)
    p.force('X4', r3(t04), 99 if mode == 'good' else r3(tl - 0.25), f4)
    if mode != 'good':
        sealed = f4(tl - 0.25)
        p.force('X4', r3(tl - 0.25), 99, sealed)
    p.call(r3(c2 + 0.1), 'X4', 'HIGH SIDE!')
    # X1 drops into the lane (the passing lane back to the top, a hand on the high post)
    p.force('X1', r3(c2 + 0.05), 99, lerp_path([(c2 + 0.05, p.rule_pos('X1', c2)), (c2 + 0.8, (-0.9, 7.25))]))
    # V3 (owner review 20 Dec, 3:30 / mistake #3): the weak side does NOT fall behind the post (that left O2 alone for
    # an open three). X2 stays home, on the line to his shooter; X4 closes the passing line on the high side; X3, the
    # top defender on X4's side, drops into the gap between O3 and O4, ready to hit O4 on the catch (and back to O3).
    p.force('X2', r3(c2 + 0.0), 99, lerp_path([(c2, p.rule_pos('X2', c2)), (c2 + 0.8, (3.9, 6.0))]))
    if mode == 'good':
        p.force('X3', r3(c2 + 0.05), r3(c2 + 2.1), lerp_path([(c2 + 0.05, p.rule_pos('X3', c2)), (c2 + 0.85, (-3.75, 4.55))]))
        p.call(r3(c2 + 0.3), 'X3', 'READY!')
        p.call(r3(c2 + 0.45), 'X2', 'GOT TWO!')
        p.mark('drop', r3(c2 + 0.5))
        p.mark('sink', r3(c2 + 1.0))     # (kept name: the moment the three jobs are set)
        p.mark('set', r3(c2 + 1.0))
        p.hold_to(r3(c2 + 2.1))
        c3 = p.pass_('O5', 'O2', r3(c2 + 2.1), mark='p_out')
        p.force('X3', r3(c2 + 2.1), 99, lerp_path([(c2 + 2.1, (-3.75, 4.55)), (c2 + 3.0, (-4.1, 5.6))]))   # back toward O3
        p.call(r3(c2 + 2.2), 'X2', 'BALL!')
        return reg(p, end=c3 + 1.6)
    # bad: X4 is sealed on the low side and X3 stays out on O3: nobody is ready, the pass inside is easy
    p.force('X3', r3(c2 + 0.05), 99, lerp_path([(c2 + 0.05, p.rule_pos('X3', c2)), (c2 + 0.8, (-4.35, 6.1))]))
    p.mark('drop', r3(c2 + 0.5))
    p.move('O4', r3(tl - 0.4), [(-0.6, 1.8)], 'jog', tag='spin to the rim')
    c3 = p.pass_('O5', 'O4', tl, style='overhead', fl=0.62, arc=3.0, mark='p_lob')
    p.claim(type='open', player='O4', at='p_lob_c', min=1.0, says='post sealed, nobody ready to help: easy pass inside')
    p.layup('O4', c3, finish=(-0.45, 1.5))
    return reg(p, mistake=True)


# ============================================================================== CH7 penetration, recovery (and game 3)
def pen(mode='good', game=False):
    """O1 -> O2 (right wing); O2 drives middle. X5 (nearest back-line defender) steps up and stops the ball; X4 rotates
    to the post O5, X3 sinks to the left block (covers the corner and the rim), X1 sinks to the nail. Kick-out to O1.
    good: recover and re-match on the kick-out (X5 -> O5, X4 -> O4, X3 -> O3, X2 -> O2); swing O1 -> O3 (matched).
    bad: nobody restores the balance: O1 skips to O4 in the left corner, open three."""
    pid = 'g3' if game else 'pen-' + mode
    p = new(pid, 'game 3: penetration and reversal' if game else f'penetration and recovery ({mode})')
    p.match(0.0)
    c = p.pass_('O1', 'O2', 0.8, mark='p_wing')
    td = r3(c + 1.0)
    p.mark('drive', td)
    end = p.dribble('O2', td, r3(td + 1.25), [(3.9, 5.8), (2.75, 4.75)], kind='run', mark='drive')
    if game:   # (the longer sim puts X2 on his right hip for the first step) left hand, crossover when X2 trails left
        p.ball[-1].update(hand=-1, handSet=True, cross=[r3(td + 0.3)])
    stop = (2.15, 3.95)
    p.no_avoid = {'X5': (td + 0.2, end + 1.6)}
    p.force('X2', r3(td + 0.15), r3(end + 0.7), lambda t: (lambda o: (o[0] + 0.55, o[1] + 0.7))(p.m['O2'].at(max(td, t - 0.12))))
    p.force('X5', r3(td + 0.2), r3(end + 0.6), lerp_path([(td + 0.2, p.m['X5'].at(td)), (end - 0.1, stop), (end + 0.6, stop)]))
    p.call(r3(td + 0.25), 'X5', 'BALL!')
    p.mark('help', r3(end - 0.1))
    # rotate one spot toward the ball
    tr_ = r3(td + 0.35)
    p.assign(tr_, 'X4', 'O5')
    p.force('X4', tr_, r3(end + 1.15 if mode == 'good' else 99), lerp_path([(tr_, p.rule_pos('X4', tr_)), (tr_ + 0.9, (1.7, 2.25))]))   # rim side of the post
    p.call(r3(tr_ + 0.1), 'X4', 'GOT THE POST!')
    p.assign(tr_, 'X3', (-2.3, 2.6), 'spot')
    p.force('X1', r3(td + 0.25), r3(end + 0.65), lerp_path([(td + 0.25, p.rule_pos('X1', td + 0.25)), (end, (0.15, 5.55)), (end + 0.65, (0.05, 5.6))]))
    p.mark('rotate', r3(end))
    # O1 backfills to the left slot; O2 kicks it out
    p.move('O1', r3(td + 0.2), [(-1.2, 8.5)], 'jog', tag='backfill')
    tk = r3(end + 0.55)
    c2 = p.pass_('O2', 'O1', tk, mark='p_kick')
    p.move('O2', r3(tk + 0.2), [(4.8, 6.6)], 'jog', tag='back out to the wing')
    p.mark('kick', tk)
    if mode == 'good':
        tr2 = r3(tk + 0.05)
        p.assign(tr2, 'X5', 'O5'); p.assign(tr2, 'X3', 'O3'); p.assign(tr2, 'X2', 'O2')
        p.assign(r3(tk + 0.6), 'X4', 'O4')     # after X5 has bumped back onto the post
        p.call(r3(tk + 0.1), 'X4', 'GOT FOUR!')
        p.call(r3(tk + 0.3), 'X3', 'GOT THREE!')
        p.mark('recover', tr2)
        c3 = p.pass_('O1', 'O3', r3(c2 + 1.3), mark='p_rev')
        p.mark('rematch', r3(c3 + 0.9))
        if not game:
            return reg(p, end=c3 + 1.8, amax=6.5)
        # game: O3 attacks his closeout, X3 keeps him in front, X4 steps over: pull-up contested, X-team rebounds
        c4 = p.pass_('O3', 'O1', r3(c3 + 1.3), mark='p_back')
        c5 = p.pass_('O1', 'O2', r3(c4 + 1.1), mark='p_wing2')
        rel = r3(c5 + 1.0)
        hit = p.miss('O2', rel, hit=0.18, hitLat=-0.1, three=True)
        p.mark('contest', r3(rel - 0.2))
        for x in ('X1', 'X2', 'X3', 'X4', 'X5'):
            o = p.asg[x][-1][2] if p.asg[x][-1][1] == 'man' else 'O' + x[1]
            p.act(x, {'type': 'boxout', 'from': r3(rel + 0.55), 'to': r3(hit + 0.5), 'face': 'rim'})
        cat = r3(hit + 0.62)
        spot = tw(p.m['O5'].at(hit), RIM, 0.92)
        p.no_avoid = {'X5': (hit - 0.4, 99)}
        p.force('X5', r3(rel + 0.3), 99, lerp_path([(rel + 0.3, p.rule_pos('X5', rel + 0.3)), (hit, spot), (cat, (spot[0] - 0.25, spot[1] - 0.3))]))
        p.rebound('X5', cat)
        return reg(p, end=cat + 1.5, amax=6.5)
    # bad: nobody restores the balance
    p.tune['X3'] = {'no_sink': True}
    tsk = r3(c2 + 1.1)
    c3 = p.pass_('O1', 'O4', tsk, style='overhead', mark='p_skip')
    p.claim(type='open', player='O4', at='p_skip_c', min=2.5, says='no recovery: the skip is open')
    p.shot('O4', r3(c3 + 0.5), three=True)
    return reg(p, mistake=True, amax=6.5)


# ============================================================================== CH8 counters
OVL = {'O1': (2.0, 8.6), 'O2': (6.0, 5.3), 'O3': (6.85, 1.3), 'O5': (2.9, 2.0), 'O4': (-5.2, 6.6)}


def ovl():
    """overload: four on the right, one on the left. Odd front: X1 the point (slides over), X2 the right wing, X3 the
    lone left wing; back line inside out: X5 the post, X4 the right corner. X3 holds the weak side, in the paint.
    Skip O2 -> O4: X3 closes out short, everyone moves on the air."""
    pairs = {'X1': 'O1', 'X2': 'O2', 'X3': 'O4', 'X4': 'O3', 'X5': 'O5'}
    p = new('ovl', 'overload and the skip pass', off=OVL, pairs=pairs)
    p.match(0.0, pairs)
    p.tune['X4'] = {'no_sink': True}    # the corner is ball side: X4 stays with him (his sink spot is X5's post)
    settle_start(p)
    c = p.pass_('O1', 'O2', 0.9, mark='p_wing')
    c2 = p.pass_('O2', 'O3', r3(c + 1.2), mark='p_corner')
    p.mark('sink', r3(c2 + 0.7))
    c3 = p.pass_('O3', 'O2', r3(c2 + 1.3), mark='p_back')
    tk = r3(c3 + 1.05)
    p.tune['X3'] = {'onball': 1.6}
    c4 = p.pass_('O2', 'O4', tk, style='overhead', mark='p_skip')
    p.call(r3(tk + 0.1), 'X3', 'BALL!')
    p.call(r3(tk + 0.25), 'X1', 'HELP!')
    return reg(p, end=c4 + 1.9)


def trail(p, x, o, ball, t0):
    """the back-line defender who took a cutter: he waits in the lane (between the cutter and the rim) while the cutter
    comes down, then goes with him along the baseline on his high / ball side (0.55 m toward the ball, 0.95 m up), until
    the cutter has arrived; then the rules take over (sink: two passes away)"""
    t1 = r3(p.m[o].t + 0.25)
    a0 = p.rule_pos(x, t0)
    tt = first_t(p, o, lambda X, Y: Y < 1.5, t0)
    sx = 0.55 if p.m[ball].at(tt)[0] > p.m[o].at(tt)[0] else -0.55
    wait = (math.copysign(1.55, p.m[o].at(t1)[0]), 2.35)

    def f(t):
        if t < tt:
            u = min(1.0, max(0.0, (t - t0) / 0.5))
            u = u * u * (3 - 2 * u)
            return (a0[0] + (wait[0] - a0[0]) * u, a0[1] + (wait[1] - a0[1]) * u)
        q = p.m[o].at(t + 0.15)
        g = (q[0] + sx, q[1] + 0.95)
        u = min(1.0, (t - tt) / 0.35)
        return (wait[0] + (g[0] - wait[0]) * u, wait[1] + (g[1] - wait[1]) * u)
    p.force(x, t0, t1, f)
    na = getattr(p, 'no_avoid', {})
    na[x] = (t0, t1)
    p.no_avoid = na


def cutfill(n=2, pid='g1', title='game 1: continuous cutting'):
    """five-out cut and fill (give-and-go). Each cut: the passer cuts right away, his defender JUMPS TO THE BALL (the cut
    goes behind him), follows to the lane line and hands him to the back line (YOURS! / GOT HIM!), then goes back and
    picks up the player who fills. Cut 1: O1 -> O2, O1 cuts to the left corner, O3 fills the top, O4 lifts to the left
    wing. Cut 2: O2 -> O3, O2 cuts to the right corner, O5 lifts to the right wing."""
    p = new(pid, title, off=FIVE_OUT)
    p.match(0.0)
    # ---- cut 1
    c = p.pass_('O1', 'O2', 0.8, mark='p1')
    tc = r3(c - 0.15)
    p.move('O1', tc, [(-0.4, 7.4), (-0.35, 4.6), (-0.3, 2.9), (-0.85, 1.35), (-2.3, 0.85), (-4.6, 1.0), (-6.6, 1.25)], 'cut', vmax=4.2, tag='give and go')
    p.force('X1', r3(0.85), r3(c + 0.55), lerp_path([(0.85, p.rule_pos('X1', 0.85)), (c + 0.45, (1.25, 7.55))]))
    p.call(r3(c), 'X1', 'JUMP!')
    tl = first_t(p, 'O1', lambda x, y: y < 5.8, tc)
    p.mark('lane1', tl)
    p.move('O4', r3(tl + 0.2), [(-6.3, 3.4), (-5.0, 6.8)], 'jog', tag='lift')
    p.move('O3', r3(tl + 0.0), [(-3.2, 8.0), (-0.3, 8.9)], 'jog', tag='fill the top')
    tlift = r3(tl + 0.45)       # O4 starts to lift and O3 heads to the top: X3 takes O4, X1 (coming back) takes O3
    p.handoff(r3(tl + 0.2), 'O1', 'X1', 'X4', back_to='O3', t_pick=tlift)
    p.call(r3(tl + 0.35), 'X4', 'GOT HIM!')
    trail(p, 'X4', 'O1', 'O2', r3(tl + 0.2))
    p.assign(tlift, 'X3', 'O4')
    p.call(r3(tlift + 0.1), 'X3', 'GOT FOUR!')
    p.mark('fill1', p.m['O3'].t)
    if n == 1:
        c2 = p.pass_('O2', 'O3', r3(max(c + 1.6, p.m['O3'].t + 0.3)), mark='p2')
        return reg(p, end=c2 + 1.6)
    # ---- cut 2
    t2 = r3(max(c + 1.8, p.m['O3'].t + 0.35))
    c2 = p.pass_('O2', 'O3', t2, mark='p2')
    tc2 = r3(c2 - 0.1)
    p.move('O2', tc2, [(4.0, 6.0), (1.4, 4.5), (0.35, 2.9), (0.85, 1.35), (2.3, 0.85), (4.6, 1.0), (6.6, 1.3)], 'cut', vmax=4.2, tag='give and go 2')
    p.force('X2', r3(t2 + 0.05), r3(c2 + 0.55), lerp_path([(t2 + 0.05, p.rule_pos('X2', t2 + 0.05)), (c2 + 0.45, (1.3, 7.35))]))
    p.call(r3(c2), 'X2', 'JUMP!')
    tl2 = first_t(p, 'O2', lambda x, y: x < 2.45, tc2)
    p.mark('lane2', tl2)
    p.move('O5', r3(tl2 + 0.15), [(6.35, 3.4), (5.0, 6.8)], 'jog', tag='lift')
    p.handoff(r3(tl2 + 0.25), 'O2', 'X2', 'X5', back_to='O5', t_pick=r3(tl2 + 1.0))
    p.call(r3(tl2 + 0.4), 'X5', 'GOT HIM!')
    trail(p, 'X5', 'O2', 'O3', r3(tl2 + 0.25))
    p.mark('fill2', p.m['O5'].t)
    c3 = p.pass_('O3', 'O5', r3(max(c2 + 1.4, p.m['O5'].t + 0.9)), mark='p3')
    c4 = p.pass_('O5', 'O3', r3(c3 + 1.3), mark='p4')
    return reg(p, end=c4 + 1.6)


def stag(mode='good'):
    """consecutive (stagger) screens on the left for O4 (left corner): screen 1 by O3 (stepped down to the block side)
    on X4, screen 2 by O1 (stepped to the left elbow) on X3. good: each screen its own call and its own switch by area:
    X3 takes O4 off screen 1, X4 the screener O3; X1 takes O4 off screen 2, X3 the screener O1. O2 -> O4 at the top-left:
    covered. bad: no call on screen 2: X3 chases into it and is stuck, X1 stays on O1: O4 open (three)."""
    p = new('stag-' + mode, f'consecutive screens ({mode})')
    p.match(0.0)
    c = p.pass_('O1', 'O2', 0.7, mark='p_wing')
    s1 = (-4.75, 2.9)
    s2 = (-3.0, 5.15)
    p.move('O3', r3(c - 0.2), [(-5.2, 4.8), s1], 'jog', tag='screen 1')
    p.move('O1', r3(c + 0.1), [(-1.6, 7.6), s2], 'jog', tag='screen 2')
    t1s = p.m['O3'].t
    t2s = p.m['O1'].t
    p.hold_until('O3', r3(t1s + 1.8))
    p.hold_until('O1', r3(t2s + 2.0))
    tg = r3(max(t1s, t2s - 0.9) + 0.1)
    p.move('O4', tg, [(-6.1, 1.9), (-5.6, 3.4), (-5.0, 4.3), (-4.45, 5.7), (-3.5, 7.0), (-2.5, 8.0)], 'cut', vmax=4.3, tag='off the stagger')
    tar = p.m['O4'].t
    t_off1 = first_t(p, 'O4', lambda x, y: y > 3.2, tg)
    t_off2 = first_t(p, 'O4', lambda x, y: y > 5.6, tg)
    p.mark('screen1', t_off1)
    p.mark('screen2', t_off2)
    p.mark('arrive', tar)
    # screen 1: called and switched (both versions)
    p.call(r3(t_off1 - 0.7), 'X3', 'SWITCH!')
    p.assign(r3(t_off1 - 0.35), 'X3', 'O4')
    p.assign(r3(t_off1 - 0.35), 'X4', 'O3')
    p.screen('O3', 'X4', t1s, r3(t1s + 1.8), contact=None, kind='away', hit=False, label='s1')
    if mode == 'good':
        p.call(r3(t_off2 - 0.75), 'X1', 'SWITCH!')
        p.assign(r3(t_off2 - 0.35), 'X1', 'O4')
        p.assign(r3(t_off2 - 0.35), 'X3', 'O1')
        p.screen('O1', 'X3', t2s, r3(t2s + 2.0), contact=None, kind='away', hit=False, label='s2')
    else:
        hit = r3(t_off2 + 0.25)     # he trails the cutter by a step and runs into the screen
        p.screen('O1', 'X3', t2s, r3(t2s + 2.0), contact=hit, kind='away', label='s2')
        st = p.m['O1'].at(t2s)
        stuck = (st[0] - 0.55, st[1] - 0.65)
        p.force('X3', r3(t_off1 - 0.6), r3(hit + 3.2), lerp_path([(t_off1 - 0.6, p.rule_pos('X3', t_off1 - 0.6)), (hit - 0.3, (st[0] - 0.75, st[1] - 1.3)), (hit, stuck), (hit + 1.8, stuck), (hit + 3.2, (-2.7, 6.4))]))
        p.no_avoid = {'X3': (r3(hit - 0.45), r3(hit + 1.3))}
        p.mark('stuck', hit)
    tp = r3(tar + 0.2)
    c2 = p.pass_('O2', 'O4', tp, style='overhead' if mode == 'good' else 'chest', mark='p_top')
    if mode == 'good':
        c3 = p.pass_('O4', 'O2', r3(c2 + 1.4), mark='p_back')
        return reg(p, end=c3 + 1.5)
    p.claim(type='open', player='O4', at='p_top_c', min=2.0, says='missed call on screen 2: open shooter')
    p.shot('O4', r3(c2 + 0.5), three=True)
    return reg(p, mistake=True)


# ============================================================================== CH9 mistakes
def formbad():
    """unclear assignments: vs the 1-2-2 X4 and X5 both take the post O5, nobody takes the left corner: O1 -> O3 -> O4,
    corner three."""
    off = dict(SET)
    off['O1'] = (0.0, 11.2)
    p = new('formbad', 'unclear assignments: two on the post', off=off, start=dict(ZONE23))
    p.zone_all(0.0)
    p.dribble('O1', 0.3, 2.0, [(0.0, 8.9)], kind='jog', mark='arrive')
    tm = 1.5
    p.match(tm, {'X1': 'O1', 'X2': 'O2', 'X3': 'O3', 'X4': 'O5', 'X5': 'O5'})
    p.tune['X4'] = {'min_off': 1.2}
    p.mark('match', tm)
    p.call(tm + 0.3, 'X4', 'POST!')
    p.call(tm + 0.5, 'X5', 'POST!')
    p.hold_to(3.4)
    c = p.pass_('O1', 'O3', 3.4, mark='p_wing')
    c2 = p.pass_('O3', 'O4', r3(c + 1.1), mark='p_corner')
    p.claim(type='open', player='O4', at='p_corner_c', min=3.0, says='two on the post, nobody on the corner')
    p.shot('O4', r3(c2 + 0.5), three=True)
    return reg(p, mistake=True)


def chase():
    """excessive chasing: O3 cuts through to the right corner and X3 follows him ALL the way (man-to-man); X4 stays home
    low; O4 lifts to the empty left wing: O1 -> O4, open three."""
    p = new('chase', 'excessive chasing: his area is empty', ball='O3')
    p.match(0.0)
    c = p.pass_('O3', 'O1', 0.9, mark='p_entry')
    p.move('O3', 0.92, p24.CUT_PATH, 'cut', vmax=4.0, tag='basket cut')
    tl = first_t(p, 'O3', lambda x, y: x > -2.45)
    p.mark('lane', tl)
    p.move('O5', r3(0.9 + 0.5), [(2.85, 3.6), (2.0, 5.35)], 'jog', tag='post steps up')
    tpb = first_t(p, 'O3', lambda x, y: y > 0 and x > 3.4)
    p.move('O5', r3(tpb + 0.1), [(2.75, 2.6)], 'jog', tag='back to the block')
    p.move('O4', r3(tl - 0.3), [(-6.0, 3.6), (-5.0, 6.9)], 'jog', tag='lift / fill')
    tf = p.m['O4'].t
    p.assign(r3(tl - 0.2), 'X4', (-3.3, 2.2), 'spot')     # stays home, low
    p.tune['X3'] = {'no_sink': True, 'a2': 0.15, 'b2': 0.7}
    p.mark('fill', tf)
    c2 = p.pass_('O1', 'O4', r3(tf + 0.45), mark='p_open')
    p.claim(type='open', player='O4', at='p_open_c', min=3.0, says='he chased all the way: his area is empty')
    p.shot('O4', r3(c2 + 0.6), three=True)
    return reg(p, mistake=True)


def rebwrong():
    """wrong rebounding assignments: O2 misses from the right wing; X4 AND X5 box out O5, nobody takes O4 crashing from
    the left corner: offensive rebound and put-back."""
    p = new('rebwrong', 'wrong rebounding assignments', ball='O1')
    p.match(0.0)
    c = p.pass_('O1', 'O2', 0.7, mark='p_wing')
    rel = r3(c + 1.0)
    hit = p.miss('O2', rel, hit=0.25, hitLat=0.35, three=True)
    crash = {'O5': [(1.6, 2.65)], 'O3': [(-2.9, 4.9)], 'O1': [(0.2, 6.9)]}
    for o, pts in crash.items():
        p.move(o, r3(rel + 0.25), pts, 'run', tag='crash')
    p.move('O4', r3(rel + 0.3), [(-3.6, 1.7), (-1.0, 1.55)], 'run', tag='crash, nobody boxes him')
    p.avoid, p.avoid_team = 0.72, 0.8
    tgt = {'X1': 'O1', 'X2': 'O2', 'X3': 'O3', 'X5': 'O5'}
    for x, o in tgt.items():
        q0 = p.rule_pos(x, rel + 0.2)
        def f(t, o_=o, q0=q0, t0=rel + 0.2):
            u = min(1.0, max(0.0, (t - t0) / 0.85)); u = u * u * (3 - 2 * u)
            b = tw(p.m[o_].at(t), RIM, 0.92)
            return (q0[0] + (b[0] - q0[0]) * u, q0[1] + (b[1] - q0[1]) * u)
        p.force(x, r3(rel + 0.2), r3(hit + 1.6), f)
        p.act(x, {'type': 'boxout', 'from': r3(rel + 0.55), 'to': r3(hit + 0.55), 'face': 'rim'})
    # X4 leaves O4 and goes to box out O5 too (next to X5, on the other side of him)
    q4 = p.rule_pos('X4', rel + 0.2)
    p.force('X4', r3(rel + 0.2), 99, lerp_path([(rel + 0.2, q4), (hit, (0.6, 3.25))]))
    p.act('X4', {'type': 'boxout', 'from': r3(rel + 0.75), 'to': r3(hit + 0.55), 'face': 'rim'})
    p.call(r3(rel + 0.3), 'X4', 'GOT FIVE!')
    p.call(r3(rel + 0.45), 'X5', 'GOT FIVE!')
    p.mark('boxout', r3(rel + 0.55))
    cat = r3(max(hit + 0.62, p.m['O4'].t - 0.05))
    p.rebound('O4', cat)
    p.claim(type='open', player='O4', at='reb', min=1.0, says='two on one: offensive rebound')
    p.shot('O4', r3(cat + 0.9), three=False, mark='putback')
    return reg(p, mistake=True)


# ============================================================================== V2 local copies of two E2AL-024 plays
# (C-053-1, three seconds). E2AL-024's file stays read-only; these are its twog() / hp('good') with the post outside the
# restricted area. Same rules, same assignments, same calls.
def twog():
    """two guards: X1 / X2 take the guards, the back line stays a two-three (X3 left, X4 middle post, X5 right)."""
    # V2: the post on the left block outside the lane (V1 (-0.9, 4.3): 7.9 s in the restricted area)
    off = {'O1': (-2.45, 8.4), 'O2': (2.45, 8.4), 'O3': (-5.9, 3.0), 'O4': (5.9, 3.0), 'O5': (-2.8, 3.5)}
    st = {'X1': (-1.9, 7.1), 'X2': (1.9, 7.1), 'X3': (-3.9, 2.4), 'X4': (-1.7, 2.9), 'X5': (3.6, 2.7)}
    p = new('twog', 'two guards: the 2-3 stays a 2-3', off=off, start=st)
    p.paint_sink = False
    p.tune['X4'] = {'min_off': 1.0}
    p.match(0.0, {'X1': 'O1', 'X2': 'O2', 'X3': 'O3', 'X4': 'O5', 'X5': 'O4'})
    c = p.pass_('O1', 'O2', 1.4, mark='p_guard')
    c2 = p.pass_('O2', 'O4', r3(c + 1.3), mark='p_wing')
    c3 = p.pass_('O4', 'O2', r3(c2 + 1.4), mark='p_back')
    return reg(p, end=c3 + 1.4)


def hp_good():
    """ball to the right wing; O5 flashes from the block to the high post: X5 goes with him (ball side, hand in the
    lane), X4 steps into the paint (rim); O2 has nothing and swings it back."""
    p = new('hp-good', 'high post flash (good)', ball='O1')
    p.match(0.0)
    c = p.pass_('O1', 'O2', 0.7, mark='p_wing')
    tf = r3(c + 0.6)
    # V2: the flash ends on the free-throw line (V1 (0.55, 5.45): 5.1 s in the restricted area)
    p.move('O5', tf, [(2.5, 3.8), (0.55, 6.1)], 'cut', vmax=4.4, tag='flash')
    tar = p.m['O5'].t
    p.mark('flash', tf)
    p.mark('arrive', tar)
    rim = (-0.55, 2.5)
    p.tune['X5'] = {'a1': 0.32, 'b1': 0.45}
    p.force('X5', r3(tf - 0.1), r3(tar + 0.4), lambda t: tw(p.m['O5'].at(min(t + 0.2, tar)), p.m['O2'].at(t), 0.75))
    p.force('X4', r3(tf + 0.15), 99, lerp_path([(tf + 0.15, p.rule_pos('X4', tf + 0.15)), (tar + 0.3, rim)]))
    p.call(r3(tf + 0.2), 'X5', 'FLASH!')
    p.call(r3(tf + 0.4), 'X4', 'I GOT THE RIM!')
    p.hold_to(r3(tar + 1.4)) if p.holder == 'O2' else None
    c2 = p.pass_('O2', 'O1', r3(tar + 1.4), mark='p_back')
    return reg(p, end=c2 + 1.8)


# ============================================================================== CH10 game 2: pin-down, then a ball screen
def g2():
    """pin-down on the left switched by area (X3 takes O4, X4 the screener O3); O1 -> O4 -> O1; ball screen by O5 for
    O1: X1 over the top, X5 shows and recovers; O1 -> O2 at the right wing, contested; X-team keeps the matchups."""
    p = new('g2', 'game 2: pin-down then ball screen')
    p.match(0.0)
    scr = (-5.55, 3.15)
    p.move('O3', 0.5, [(-5.6, 5.2), scr], 'jog', tag='screen down')
    tset = p.m['O3'].t
    p.hold_until('O3', r3(tset + 1.7))
    tg = r3(tset + 0.1)
    p.move('O4', tg, [(-6.5, 2.0), (-6.45, 3.4), (-5.9, 5.3), (-5.05, 6.85)], 'cut', vmax=4.4, tag='off the pin-down')
    tar = p.m['O4'].t
    p.mark('pin', tset)
    p.call(r3(tset - 0.5), 'X3', 'SWITCH!')
    p.call(r3(tset - 0.3), 'X4', 'SWITCH!')
    p.assign(r3(tset - 0.15), 'X3', 'O4')
    p.assign(r3(tset - 0.15), 'X4', 'O3')
    p.screen('O3', 'X4', tset, r3(tset + 1.7), contact=None, kind='away', hit=False, label='pinscr')
    p.mark('switch', r3(tset - 0.15))
    p.tune['X3'] = {'a1': 0.1, 'b1': 1.05, 't0': r3(tset - 0.15)}
    c = p.pass_('O1', 'O4', r3(tar + 0.55), mark='p_wing')
    p.move('O3', r3(tset + 1.75), [(-4.6, 2.2)], 'jog', tag='screener to the block')
    c2 = p.pass_('O4', 'O1', r3(c + 1.4), mark='p_back')
    # ball screen at the top (from the right block)
    bs = (1.05, 7.9)
    p.move('O5', r3(c2 - 1.2), [(2.6, 4.6), bs], 'run', tag='to screen')
    ts = p.m['O5'].t
    p.hold_until('O5', r3(ts + 0.95))
    p.hold_to(r3(ts - 0.4))
    hit = r3(ts + 0.35)
    end = p.dribble('O1', r3(ts - 0.35), r3(ts + 1.55), [(0.5, 9.3), (1.7, 9.15), (3.1, 7.7)], kind='jog', mark='use')
    p.screen('O5', 'X1', ts, r3(ts + 0.95), contact=hit, kind='ball', label='bscreen')
    p.move('O5', r3(ts + 1.0), [(1.9, 5.6), (2.35, 3.4)], 'run', tag='roll')
    p.move('O5', r3(p.m['O5'].t + 0.7), [(3.05, 2.9)], 'jog', tag='clears the lane')   # V2 (C-053-1): three seconds
    x1a = p.rule_pos('X1', ts - 0.1)
    p.force('X1', r3(ts - 0.05), r3(end + 0.2), lerp_path([(ts - 0.05, x1a), (hit + 0.2, (0.7, 9.0)), (end - 0.2, (2.55, 8.65)), (end + 0.2, (2.8, 8.4))]))
    show = (1.95, 7.35)
    p.force('X5', r3(ts - 0.9), r3(ts + 1.6), lerp_path([(ts - 0.9, p.rule_pos('X5', ts - 0.9)), (ts + 0.2, show), (ts + 0.7, show), (ts + 1.6, (2.3, 5.4))]))
    p.call(r3(ts - 0.3), 'X5', 'SCREEN LEFT!')
    p.mark('show', r3(ts + 0.2))
    p.mark('recover', r3(ts + 0.8))
    p.move('O2', r3(ts + 0.3), [(5.9, 4.3)], 'jog', tag='lift')
    c3 = p.pass_('O1', 'O2', r3(end + 0.15), mark='p_wing2')
    c4 = p.pass_('O2', 'O1', r3(c3 + 1.4), mark='p_reset')
    return reg(p, end=c4 + 1.5)


if __name__ == '__main__':
    # reused 024 functions (identical rules), as e2al53-*
    p24.form(); twog(); p24.rules(); p24.bscreen()   # V2: local twog (3 s)
    for m in ('good', 'double', 'zone'):
        p24.cut(m)
    p24.screen('good'); hp_good(); p24.reb('good')   # V2: local hp good (3 s)
    # new
    m5out(); m4o1i(); m3o2i()
    basecut(); flash()
    pin('good'); pin('nocall'); bline()
    hilo('good'); hilo('bad')
    pen('good'); pen('bad'); pen('good', game=True)
    ovl(); cutfill(1, 'quick', 'quick cut: jump to the ball'); stag('good'); stag('bad')
    formbad(); chase(); rebwrong()
    cutfill(2); g2()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    # V3 (owner review 20 Dec: legs at 2:51, 2:56, 5:28, 5:58): every play gets the opt-in engine flag v33legs
    # (E2AL-006 V4: braking cadence + reach guarantee, defender footwork pieces, no planted foot behind the hips)
    T_ = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
    for k in ALL:
        f = os.path.join(T_, 'tactical', 'plays', f'{k}.json')
        q = json.load(open(f))
        q['v33legs'] = True
        json.dump(q, open(f, 'w'), indent=1)
    print(len(ALL), 'plays')
