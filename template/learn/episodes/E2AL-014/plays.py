#!/usr/bin/env python3
"""E2A LEARN 014 - HOW TO ATTACK A 1-3-1 ZONE: every play of the lesson (game speed; the edit remaps time).

The defence is E2AL-013's 1-3-1 (learn/lib/zone131.py, imported UNCHANGED; owner of the rules = the E2AL-013 lesson):
  X1 CHASER (top), X2 LEFT WING, X3 MIDDLE, X4 RIGHT WING, X5 BASELINE (coach frame, right side written, left mirrored).
  wing    : contain = ball-side wing closes out, X1 ball-side slot, X3 ball-side high post, X5 ball-side block (owns the
            corner), weak wing to the weak lane line. TRAP = X1 + ball-side wing, X2 the interceptor.
  corner  : X5 takes the corner, ball-side wing sinks (cuts the pass back), X3 drops to the ball-side post, X1 elbow,
            weak wing to the rim. TRAP = X5 + ball-side wing.
  high p. : X3 on the ball, X1 digs, wings pinch, X5 holds the rim.  Skip to the weak corner: X5 runs the baseline.
Every deviation the offence reads (a wing stepping up, a late chaser, the baseline defender stepping up, a flying
closeout) is written explicitly with `over=` / explicit moves; the base rule is never changed silently.

Offence (2-1-2 against the 1-3-1): O1 / O2 the two guards in the gaps beside the chaser, O5 the middle (high post),
O3 right baseline (corner / short corner), O4 left baseline (corner / short corner, the baseline runner).
  python3 learn/episodes/E2AL-014/plays.py   (from template/) -> tactical/plays/e2al14-*.json + plays-index.json
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from zone131 import Play131 as Play, zone131_spots as Z, mix, r3  # noqa: E402

ALL = {}


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    # V5 (owner 20 Dec, legs of D2/D4 at 1:15, 2:21, 5:05...): COMMON CAUSE = the zone shift of the wings (and the
    # baseline / middle slides) is a slow 1-1.5 m/s diagonal step-back; without v33legs the V3.3 engine compiles it as a
    # braking RUN (sparse steps, planted foot ~1 m behind the hips -> pelvis dragged down = falls/sinks; the run faces
    # along the path -> 130-180 deg twists). Every play of this lesson uses the shared kit, so the flag is set HERE for
    # all of them (engine opt-in from E2AL-006 V4: shuffle footwork facing the ball, reach guarantee, pivots).
    f = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays', p.pid + '.json')
    d = json.load(open(f))
    d['v33legs'] = True
    json.dump(d, open(f, 'w'), indent=1)
    return p


def mv(p, pid, t, pts, kind='run', tag=None, dur=None):
    """move that never starts before the mover's previous move ended"""
    return p.move(pid, r3(max(t, p.m[pid].t + 0.01)), pts, kind, tag=tag, dur=dur)


def face(p, pid, t0, t1, what='rim'):
    p.act(pid, {'type': 'face', 'from': r3(t0), 'to': r3(t1), 'face': what})


HP = (0.95, 4.3)                       # the gap behind the middle line (ball side): O5 FLASHES here, never waits here
# V3 (audit C-014-1, offensive 3 seconds): the middle man WAITS outside the restricted area, on the free-throw line
# extended (y >= 5.95) or in the short corner (|x| >= 2.6), flashes into the gap <= 1.5 s before the catch and leaves
# (or plays) before 2.8 s in the lane. Gate: learn/tools/three_sec.py e2al14- (whole play + every shot of the edit).
O5W = (1.25, 6.15)                     # waiting spot: right elbow, on the free-throw line (outside the lane)
O5WL = (-1.0, 6.15)                    # waiting spot: left elbow
BASE = {'O1': 'L_SLOT', 'O2': 'R_SLOT', 'O3': 'R_CORNER', 'O4': 'L_CORNER', 'O5': O5W}
# V3 (audit C-014-2, pass apex): an overhead pass is a flat pass over the top, apex <= 3.4 m in the half court
# (outlets out of a trap <= 3.2 m). The v33 ball flies a gravity arc set by the flight time: apex ~ 2.3 m + g T^2 / 8.
FL_SKIP, FL_OUT = 0.9, 0.8


# ------------------------------------------------------------------------------------------------ CH 2: the shape
def c2_shift():
    """the zone shifts with every pass; the baseline defender owns BOTH corners"""
    p = Play('e2al14-c2-shift', 'E2AL-014 ch2: the 1-3-1 shifts, the baseline defender covers both corners')
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'R_CORNER', 'O4': 'L_WING', 'O5': 'L_CORNER'}, Z('TOP'))
    c = p.pass_('O1', 'O2', 1.0, mark='p_wing'); p.zone(1.0, 'R_WING', catch=c, onball='X4')
    mv(p, 'O1', c, [(0.45, 10.0)], 'drift', tag='relocate')
    c = p.pass_('O2', 'O3', r3(c + 1.1), style='bounce', mark='p_corner'); p.zone(p.marks['p_corner'], 'R_CORNER', catch=c, onball='X5')
    c = p.pass_('O3', 'O2', r3(c + 1.2), mark='p_back'); p.zone(p.marks['p_back'], 'R_WING', catch=c, onball='X4')
    c = p.pass_('O2', 'O1', r3(c + 1.0), mark='p_top'); p.zone(p.marks['p_top'], 'TOP', catch=c, onball='X1')
    c = p.pass_('O1', 'O4', r3(c + 1.0), mark='p_lwing'); p.zone(p.marks['p_lwing'], 'L_WING', catch=c, onball='X2')
    c = p.pass_('O4', 'O5', r3(c + 1.1), style='bounce', mark='p_lcorner'); p.zone(p.marks['p_lcorner'], 'L_CORNER', catch=c, onball='X5')
    return reg(p, end=c + 2.4)


# ------------------------------------------------------------------------------------------------ CH 3: positioning
def c3_bad():
    """lined up IN FRONT of the defenders (1-3-1 against the 1-3-1): every pass meets a defender, nobody is stretched"""
    p = Play('e2al14-c3-bad', 'E2AL-014 ch3: attackers in front of the defenders')
    off = {'O1': (0.0, 9.1), 'O2': (4.6, 7.0), 'O4': (-4.6, 7.0), 'O5': (0.0, 6.45), 'O3': (2.75, 2.6)}
    p.start(off, Z('TOP'))
    c = p.pass_('O1', 'O2', 1.0, mark='p1')
    p.zone(1.0, {'X1': (1.0, 7.6), 'X4': (3.95, 6.2), 'X3': (0.5, 5.6), 'X5': (1.0, 2.3)}, catch=c, only={'X1', 'X4', 'X3', 'X5'})
    c = p.pass_('O2', 'O1', r3(c + 1.1), mark='p2')
    p.zone(p.marks['p2'], {'X1': (0.0, 7.85), 'X4': (4.1, 6.1), 'X3': (0.0, 5.45), 'X5': (0.4, 2.35)}, catch=c,
           only={'X1', 'X4', 'X3', 'X5'})
    c = p.pass_('O1', 'O4', r3(c + 1.1), mark='p3')
    p.zone(p.marks['p3'], {'X1': (-1.0, 7.6), 'X2': (-3.95, 6.2), 'X3': (-0.5, 5.6), 'X5': (-0.4, 2.35)}, catch=c,
           only={'X1', 'X2', 'X3', 'X5'})
    p.mark('static', 1.6)
    return reg(p, end=c + 1.8)


def c3_good():
    """2-1-2: guards in the gaps beside the chaser, the middle behind the middle line, both baseline spots filled"""
    p = Play('e2al14-c3-good', 'E2AL-014 ch3: two guards in the gaps, middle, two on the baseline')
    p.start(BASE, Z('L_SLOT'))
    mv(p, 'O5', 0.0, [HP], 'cut', tag='flash behind the middle line')
    p.mark('threats', 0.6)
    c = p.pass_('O1', 'O2', 1.3, mark='p1'); p.zone(1.3, 'R_SLOT', catch=c, onball='X1')
    c = p.pass_('O2', 'O3', r3(c + 1.1), mark='p_corner', style='bounce', fl=FL_SKIP)   # V3: lobbed by clear_lanes -> apex cap
    p.zone(p.marks['p_corner'], 'R_CORNER', catch=c, onball='X5')
    mv(p, 'O2', c + 0.1, [(4.3, 7.6)], 'drift', tag='space')
    mv(p, 'O5', 1.5, [(2.75, 4.45)], 'jog', tag='out of the lane: right lane line')
    p.mark('two_corners', r3(c + 0.6))
    return reg(p, end=c + 2.2)


# ------------------------------------------------------------------------------------------------ CH 4: two-guard front
def c4_prefix(pid, title, lift=False, flash=False):
    """O1 -> O2 across the top: the chaser is late, the right wing steps up to O2 (the variation the guards create)"""
    p = Play(pid, title)
    p.start(BASE, Z('L_SLOT'))
    if lift:
        mv(p, 'O3', 0.15, [(6.35, 3.6), (5.75, 5.65)], 'jog', tag='lift')
    c = p.pass_('O1', 'O2', 1.0, mark='p_guard')
    step = {'X4': (1.85, 7.7), 'X1': (0.3, 8.0), 'X3': (1.05, 5.25), 'X5': (1.6, 2.3), 'X2': (-1.9, 3.7)}
    p.zone(1.0, step, catch=c, onball='X4', kinds={'X4': 'closeout'}, react={'X4': 0.0})
    p.mark('stepup', r3(c + 0.2))
    if flash:
        mv(p, 'O5', 1.15, [(2.9, 5.35)], 'cut', tag='flash')
    return p, c


def c4_reads():
    # the gap behind the wing: O3 lifts to the wing, X4 has to recover a long way -> catch-and-shoot
    p, c = c4_prefix('e2al14-c4-wing', 'E2AL-014 ch4: wing steps up to the guard, the pass behind him to the wing', lift=True)
    face(p, 'O3', c + 0.6, c + 1.4)
    c2 = p.pass_('O2', 'O3', r3(c + 0.55), mark='p_wing', min_hold=0.55)
    p.zone(p.marks['p_wing'], {'X4': (4.1, 6.55), 'X1': (2.35, 7.7), 'X3': (1.7, 5.15), 'X5': (3.6, 2.2), 'X2': (-1.35, 3.6)}, catch=c2,
           onball='X4', only={'X4', 'X1', 'X3', 'X5', 'X2'}, react={'X4': 0.25})
    p.shot('O3', r3(c2 + 0.45), three=True)
    p.claim(type='open', player='O3', at='p_wing_c', min=1.6, says='the gap behind the wing who stepped up')
    reg(p, read='wing')
    # the high post: O5 flashes into the gap behind X4, catches, faces; X3 + X5 collapse -> kick to the corner
    p, c = c4_prefix('e2al14-c4-hp', 'E2AL-014 ch4: wing steps up, the high post flashes behind him', flash=True)
    c2 = p.pass_('O2', 'O5', r3(max(c + 0.55, p.m['O5'].t - 0.1)), style='bounce', mark='p_hp', min_hold=0.55)
    face(p, 'O5', c2 + 0.05, c2 + 0.7)
    p.zone(p.marks['p_hp'], {'X3': (2.2, 4.35), 'X5': (2.4, 3.05), 'X1': (1.6, 6.6)}, only={'X3', 'X5', 'X1'},
           react={'X3': 0.1, 'X5': 0.2, 'X1': 0.15})
    c3 = p.pass_('O5', 'O3', r3(c2 + 0.75), mark='p_kick', min_hold=0.7)
    p.zone(p.marks['p_kick'] + 0.1, {'X5': (5.1, 2.0), 'X2': (-0.45, 2.45)}, only={'X5', 'X2'}, kinds={'X5': 'closeout'})
    p.shot('O3', r3(c3 + 0.5), three=True)
    p.claim(type='open', player='O5', at='p_hp_c', min=1.3, says='the high post catches behind the wing')
    p.claim(type='open', player='O3', at='shot', min=1.5, says='the baseline defender stepped up: corner three')
    reg(p, read='hp')


# ------------------------------------------------------------------------------------------------ CH 5: corners
C5 = {'O1': 'L_SLOT', 'O2': 'R_WING', 'O3': 'R_CORNER', 'O4': 'L_SHORT', 'O5': (0.3, 6.2)}     # V3: O5 waits on the FT line


def c5_reads():
    # read 1: X5 takes the corner, X3 drops to the post -> the middle opens; X2 steps up -> O4 behind him
    p = Play('e2al14-c5-middle', 'E2AL-014 ch5: corner catch, baseline defender out, middle defender drops, high post')
    p.start(C5, Z('R_WING'), ball='O2')
    c = p.pass_('O2', 'O3', 0.8, style='bounce', mark='p_corner')
    p.zone(0.8, 'R_CORNER', catch=c, onball='X5')
    p.mark('empty', r3(c + 0.3))
    mv(p, 'O5', c + 0.2, [(0.55, 5.0)], 'cut', tag='flash: high post')
    mv(p, 'O2', c + 0.1, [(4.9, 7.9)], 'drift', tag='space')
    c2 = p.pass_('O3', 'O5', r3(c + 0.7), mark='p_hp', min_hold=0.7)
    face(p, 'O5', c2 + 0.05, c2 + 0.6)
    p.zone(p.marks['p_hp'] + 0.05, {'X2': (-0.25, 3.45), 'X3': (1.5, 3.6)}, only={'X2', 'X3'}, react={'X2': 0.05, 'X3': 0.2})
    mv(p, 'O4', c2 - 0.2, [(-3.2, 0.75), (-1.35, 0.95)], 'cut', tag='baseline')
    c3 = p.pass_('O5', 'O4', r3(c2 + 0.7), style='bounce', mark='p_in', min_hold=0.6)
    mv(p, 'O5', p.marks['p_in'] + 0.15, [(0.6, 6.1)], 'jog', tag='pass and step out')
    p.layup('O4', c3, finish=(-0.7, 1.35))
    p.claim(type='open', player='O5', at='p_hp_c', min=1.5, says='the middle defender dropped: high post open')
    p.claim(type='open', player='O4', at='p_in_c', min=1.0, says='the rim defender stepped up: the baseline is empty')
    reg(p, read='middle')
    # V5 (owner 20 Dec, 2:02): version A, read 2. The chaser SINKS to close the pass to the high post (he leaves his
    # elbow spot (2.05, 5.85) and sits on O5's line) -> the weak-side wing (O1, drifted from the slot to the left wing)
    # is wide open: X2 is on the rim (corner rule: weak wing to the rim) -> skip over the top, long closeout, three.
    p = Play('e2al14-c5-skip', 'E2AL-014 ch5: version A, the chaser sinks on the high post, skip to the weak-side wing')
    p.start(C5, Z('R_WING'), ball='O2')
    c = p.pass_('O2', 'O3', 0.8, style='bounce', mark='p_corner')
    p.zone(0.8, 'R_CORNER', catch=c, onball='X5')
    p.mark('empty', r3(c + 0.3))
    mv(p, 'O5', c + 0.2, [(0.55, 5.0)], 'cut', tag='flash: high post')
    mv(p, 'O2', c + 0.1, [(4.9, 7.9)], 'drift', tag='space')
    mv(p, 'O1', c - 0.2, [(-5.05, 6.9)], 'drift', tag='weak-side wing')
    face(p, 'O1', c + 0.8, c + 2.4)
    t_sink = r3(c + 0.45)
    p.zone(t_sink, {'X1': (1.0, 5.55)}, only={'X1'}, kinds={'X1': 'adjust'}, react={'X1': 0.0})
    p.mark('sink', t_sink)
    t = r3(c + 1.15)
    c2 = p.pass_('O3', 'O1', t, style='overhead', fl=1.1, mark='p_skip', min_hold=1.1)
    p.zone(t + 0.05, {'X2': (-4.0, 5.6)}, catch=c2, only={'X2'}, kinds={'X2': 'closeout'}, react={'X2': 0.1})
    p.shot('O1', r3(c2 + 0.45), three=True)
    p.claim(type='open', player='O1', at='p_skip_c', min=2.0, says='the chaser sank on the high post: weak-side wing wide open')
    reg(p, read='skipA')

    # V5 (owner 20 Dec, 2:15): version B = the wing defender takes the corner. The baseline defender STAYS HOME and covers
    # the short corner (no advantage there: never shown as open). X1 drops to the ball-side wing (takes the pass back to
    # O2), X3 sinks to the ball-side post, X2 is on the rim. The open spots are the high post and the weak-side wing.
    VB = {**Z('R_CORNER'), 'X4': (6.05, 2.1), 'X5': (4.1, 1.35), 'X3': (2.25, 3.0), 'X1': (4.15, 6.75)}

    def vb_prefix(pid, title):
        p = Play(pid, title)
        p.start(C5, Z('R_WING'), ball='O2')
        c = p.pass_('O2', 'O3', 0.8, style='bounce', mark='p_corner')
        p.zone(0.8, VB, catch=c, onball='X4', kinds={'X4': 'run', 'X5': 'adjust', 'X1': 'run'})
        p.mark('wing_down', r3(c + 0.2))
        mv(p, 'O2', c + 0.1, [(5.15, 7.85)], 'drift', tag='space')
        mv(p, 'O1', c - 0.2, [(-5.05, 6.9)], 'drift', tag='weak-side wing')
        return p, c

    # read 1: the middle defender sinks -> pass to the high post, O5 catches, faces, shoots from the free-throw line
    p, c = vb_prefix('e2al14-c5-wing', 'E2AL-014 ch5: version B, the middle defender sinks, pass to the high post')
    mv(p, 'O5', c + 0.35, [(0.4, 5.15)], 'cut', tag='flash: high post')
    c2 = p.pass_('O3', 'O5', r3(c + 1.0), mark='p_hp', min_hold=1.0)
    face(p, 'O5', c2 + 0.05, c2 + 0.7)
    p.zone(p.marks['p_hp'] + 0.1, {'X3': (1.5, 3.85), 'X2': (-0.6, 3.0)}, only={'X3', 'X2'}, kinds={'X3': 'closeout'},
           react={'X3': 0.3, 'X2': 0.2})
    p.shot('O5', r3(c2 + 0.6), three=False)
    p.claim(type='open', player='O5', at='p_hp_c', min=1.3, says='version B: the middle defender sank, the high post is open')
    reg(p, read='hpB')
    # read 2: the middle defender steps up to the high post -> skip to the weak-side wing (X2 on the rim, long closeout)
    p, c = vb_prefix('e2al14-c5-wing-skip', 'E2AL-014 ch5: version B, the middle defender steps up, skip to the weak-side wing')
    mv(p, 'O5', c + 0.35, [(0.4, 5.15)], 'cut', tag='flash: high post')
    p.zone(r3(c + 0.55), {'X3': (0.95, 4.55)}, only={'X3'}, kinds={'X3': 'run'}, react={'X3': 0.0})
    p.mark('stepup', r3(c + 0.55))
    face(p, 'O1', c + 0.8, c + 2.4)
    t = r3(c + 1.2)
    c2 = p.pass_('O3', 'O1', t, style='overhead', fl=1.1, mark='p_skip', min_hold=1.2)
    # X2 leaves the rim for the long closeout: the ball is now on the weak side, so X5 rotates from the short corner to
    # the rim (zone rule after a skip) and X3 drops back to the middle
    p.zone(t + 0.05, {'X2': (-4.0, 5.6), 'X5': (0.9, 2.0), 'X3': (0.2, 3.7)}, catch=c2, only={'X2', 'X5', 'X3'},
           kinds={'X2': 'closeout'}, react={'X2': 0.1, 'X5': 0.05, 'X3': 0.2})
    p.shot('O1', r3(c2 + 0.45), three=True)
    p.claim(type='open', player='O1', at='p_skip_c', min=2.0, says='version B: the middle defender stepped up, weak-side wing open')
    reg(p, read='skipB')


# ------------------------------------------------------------------------------------------------ CH 6: baseline runner
C6 = {'O1': 'L_SLOT', 'O2': 'R_SLOT', 'O3': 'R_WING', 'O4': 'L_CORNER', 'O5': (0.9, 6.15)}   # V3: O5 waits on the FT line


def c6_prefix(pid, title):
    """ball to the right wing; O4 runs the baseline from the left corner to the right short corner under the defence"""
    p = Play(pid, title)
    p.start(C6, Z('L_SLOT'))
    c = p.pass_('O1', 'O2', 0.8, mark='p1'); p.zone(0.8, 'R_SLOT', catch=c, onball='X1')
    c = p.pass_('O2', 'O3', r3(c + 0.6), mark='p_wing', min_hold=0.6); p.zone(p.marks['p_wing'], 'R_WING', catch=c, onball='X4')
    mv(p, 'O4', p.marks['p1'] + 0.4, [(-4.6, 0.75), (-1.2, 0.55), (2.2, 0.6), (4.25, 0.95)], 'cut', tag='baseline run')
    p.mark('run', r3(p.marks['p1'] + 0.4))
    mv(p, 'O1', c, [(-0.6, 8.75)], 'drift', tag='top')
    return p, c


def c6_reads():
    # A: the baseline defender is late (he watched the ball) -> catch, face, attack the baseline: layup
    p, c = c6_prefix('e2al14-c6-lay', 'E2AL-014 ch6: baseline runner, short corner catch, layup')
    t = r3(max(c + 0.6, p.m['O4'].t + 0.05))
    c2 = p.pass_('O3', 'O4', t, style='bounce', mark='p_sc', min_hold=0.6)
    face(p, 'O4', c2 + 0.05, c2 + 0.45)
    p.zone(p.marks['p_sc'] + 0.05, {'X5': (3.05, 2.35), 'X3': (1.6, 3.4)}, only={'X5', 'X3'}, react={'X5': 0.35, 'X3': 0.2})
    p.layup('O4', c2, finish=(0.75, 1.3))
    p.claim(type='open', player='O4', at='p_sc_c', min=1.2, says='the runner arrives before the baseline defender')
    reg(p, read='layup')
    # B: X5 plays the ball, X3 fronts the post, nobody has the middle man -> dump-off to O5 diving
    p, c = c6_prefix('e2al14-c6-dump', 'E2AL-014 ch6: short corner catch, the middle defender helps, dump-off')
    t = r3(max(c + 0.6, p.m['O4'].t + 0.05))
    c2 = p.pass_('O3', 'O4', t, style='bounce', mark='p_sc', min_hold=0.6)
    face(p, 'O4', c2 + 0.05, c2 + 0.6)
    p.zone(p.marks['p_sc'] - 0.1, {**Z('R_SHORT'), 'X3': (2.75, 2.2)}, catch=c2, onball='X5')
    mv(p, 'O5', c2 + 0.05, [(1.0, 3.35)], 'cut', tag='dive')
    face(p, 'O5', c2 + 1.0, c2 + 1.5)
    c3 = p.pass_('O4', 'O5', r3(c2 + 0.75), style='bounce', mark='p_dump', min_hold=0.7)
    p.shot('O5', r3(c3 + 0.4), three=False)
    p.claim(type='open', player='O5', at='p_dump_c', min=1.3, says='the middle defender helped: dump-off')
    reg(p, read='dump')
    # C: the wing sinks to help -> O3 has drifted to the corner -> kick, three
    p, c = c6_prefix('e2al14-c6-kick', 'E2AL-014 ch6: short corner catch, the wing sinks, kick to the corner')
    t = r3(max(c + 0.6, p.m['O4'].t + 0.05))
    c2 = p.pass_('O3', 'O4', t, style='bounce', mark='p_sc', min_hold=0.6)
    face(p, 'O4', c2 + 0.05, c2 + 0.6)
    p.zone(p.marks['p_sc'] + 0.05, {**Z('R_SHORT'), 'X4': (4.75, 2.85)}, catch=c2, onball='X5', kinds={'X4': 'run'})
    mv(p, 'O3', c2 + 0.05, [(6.4, 4.0), (6.8, 2.2)], 'jog', tag='drift to the corner')
    face(p, 'O3', c2 + 0.95, c2 + 1.5)
    c3 = p.pass_('O4', 'O3', r3(max(c2 + 0.7, p.m['O3'].t + 0.25)), mark='p_kick', min_hold=0.65)
    p.zone(p.marks['p_kick'] + 0.1, {'X4': (5.35, 3.35)}, only={'X4'}, kinds={'X4': 'closeout'}, react={'X4': 0.2})
    p.shot('O3', r3(c3 + 0.45), three=True)
    p.claim(type='open', player='O3', at='p_kick_c', min=1.5, says='the wing sank to help: corner open')
    reg(p, read='kick')


# ------------------------------------------------------------------------------------------------ CH 7: high post
C7 = {'O1': 'L_SLOT', 'O2': 'R_SLOT', 'O3': 'R_WING', 'O4': 'L_CORNER', 'O5': (-2.65, 2.35)}


def c7_prefix(pid, title):
    """ball wing -> slot; the middle defender turns his head with the ball; O5 flashes into the high post behind him"""
    p = Play(pid, title)
    p.start(C7, Z('R_WING'), ball='O3')
    c = p.pass_('O3', 'O2', 0.7, mark='p_rev'); p.zone(0.7, 'R_SLOT', catch=c, onball='X1', react={'X3': 0.4})
    p.mark('head', 0.75)
    mv(p, 'O5', 0.8, [(-2.8, 3.4), (-2.3, 4.6), (-0.75, 5.6)], 'cut', tag='flash')
    p.mark('flash', 0.8)
    t = r3(max(c + 0.5, p.m['O5'].t - 0.2))
    c2 = p.pass_('O2', 'O5', t, mark='p_hp', min_hold=0.5)
    p.act('O5', {'type': 'chin', 'from': r3(c2), 'to': r3(c2 + 0.35), 'face': 'ball'})
    face(p, 'O5', c2 + 0.35, c2 + 0.9)
    p.mark('face', r3(c2 + 0.4))
    return p, c2


def c7_reads():
    # 1: the baseline defender steps up -> pass behind him (O4 from the corner along the baseline) -> layup
    p, c = c7_prefix('e2al14-c7-stepup', 'E2AL-014 ch7: high post catch, baseline defender steps up, pass behind him')
    p.x5_stepup = True
    p.zone(p.marks['p_hp'] + 0.1, {'X5': (-0.55, 3.85), 'X3': (0.35, 4.9), 'X1': (0.35, 6.9), 'X2': (-3.3, 4.3)},
           only={'X5', 'X3', 'X1', 'X2'}, react={'X5': 0.05})
    mv(p, 'O4', c + 0.1, [(-5.4, 0.8), (-2.2, 0.75)], 'cut', tag='baseline')
    c2 = p.pass_('O5', 'O4', r3(c + 0.9), style='bounce', lead=True, mark='p_base', min_hold=0.85)
    mv(p, 'O5', p.marks['p_base'] + 0.05, [(-0.75, 6.15)], 'jog', tag='pass and step out')
    p.layup('O4', c2, finish=(-0.75, 1.35))
    p.claim(type='open', player='O4', at='p_base_c', min=1.1, says='the baseline behind the step-up')
    reg(p, read='baseline')
    # 2: a wing pinches (X2 digs) -> the guard behind him is open
    p, c = c7_prefix('e2al14-c7-pinch', 'E2AL-014 ch7: high post catch, the wing pinches, hit the open shooter')
    p.zone(p.marks['p_hp'] - 0.05, {'X2': (-1.8, 4.85), 'X3': (0.35, 4.55), 'X1': (0.6, 7.2)}, only={'X2', 'X3', 'X1'})
    mv(p, 'O1', c - 0.4, [(-4.6, 7.6)], 'drift', tag='space')
    face(p, 'O1', c + 0.6, c + 1.3)
    c2 = p.pass_('O5', 'O1', r3(c + 0.9), mark='p_kick', min_hold=0.85)
    mv(p, 'O5', p.marks['p_kick'] + 0.05, [(-0.75, 6.15)], 'jog', tag='pass and step out')
    p.zone(p.marks['p_kick'] + 0.1, {'X2': (-3.25, 6.3)}, only={'X2'}, kinds={'X2': 'closeout'})
    p.shot('O1', r3(c2 + 0.5), three=True)
    p.claim(type='open', player='O1', at='p_kick_c', min=1.5, says='the wing pinched: open shooter')
    reg(p, read='shooter')
    # 3: nobody comes -> shoot from the high post
    p, c = c7_prefix('e2al14-c7-shoot', 'E2AL-014 ch7: high post catch, nobody comes, shoot')
    p.zone(p.marks['p_hp'] - 0.05, {'X3': (0.95, 4.6)}, only={'X3'}, react={'X3': 0.35})
    p.shot('O5', r3(c + 0.95), three=False)
    p.claim(type='open', player='O5', at='shot', min=1.4, says='nobody comes: shoot')
    reg(p, read='shoot')


# ------------------------------------------------------------------------------------------------ CH 8: reversal + skip
def c8_reversal():
    """two quick passes (catch-look-pass, 0.35 s) beat the shift: the far corner catches before the baseline defender"""
    p = Play('e2al14-c8-reversal', 'E2AL-014 ch8: fast reversal, two quick passes')
    p.start({**BASE, 'O4': 'L_WING'}, Z('L_WING'), ball='O4')
    c = p.pass_('O4', 'O1', 0.8, mark='p1'); p.zone(0.8, 'L_SLOT', catch=c, onball='X1')
    c = p.pass_('O1', 'O2', r3(c + 0.35), mark='p2', min_hold=0.35)
    p.zone(p.marks['p2'], 'R_SLOT', catch=c, onball='X1')
    face(p, 'O3', c - 0.3, c + 1.4)
    mv(p, 'O5', c - 0.2, [O5WL], 'jog', tag='left elbow')
    c = p.pass_('O2', 'O3', r3(c + 0.35), mark='p3', min_hold=0.35, style='bounce', fl=FL_SKIP)
    p.zone(p.marks['p3'], 'R_CORNER', catch=c, onball='X5')
    p.shot('O3', r3(c + 0.45), three=True)
    p.claim(type='open', player='O3', at='shot', min=1.5, says='the ball beats the shift')
    return reg(p)


def c8_skip():
    """overload right, the zone shifts; skip over the top to the far corner: the baseline defender's longest run"""
    p = Play('e2al14-c8-skip', 'E2AL-014 ch8: skip pass to the far corner, long baseline rotation')
    p.start({'O1': 'L_SLOT', 'O2': 'R_WING', 'O3': 'R_CORNER', 'O4': 'L_CORNER', 'O5': (2.6, 2.95)}, Z('R_WING'), ball='O2')
    c = 0.5
    p.mark('p_wing_c', c)
    p.mark('shift', r3(c + 0.5))
    face(p, 'O4', c + 0.3, c + 3.6)
    t = r3(c + 0.6)
    c2 = p.pass_('O2', 'O4', t, style='overhead', fl=FL_SKIP, mark='p_skip', min_hold=0.6)
    p.zone(t + 0.05, {**Z('L_CORNER'), 'X5': (-6.0, 1.7)}, catch=c2, onball='X5', kinds={'X5': 'run'},
           react={'X5': 0.1})
    p.shot('O4', r3(c2 + 0.45), three=True)
    p.claim(type='open', player='O4', at='p_skip_c', min=1.5, says='corner to corner: the longest run in the zone')
    return reg(p)


# ------------------------------------------------------------------------------------------------ CH 9: traps
def c9_wingtrap(pid='e2al14-c9-wingtrap', title='E2AL-014 ch9: wing trap, pivot away, pass out to the guard behind it', tail=None):
    p = Play(pid, title)
    p.start({'O1': 'L_SLOT', 'O2': 'R_WING', 'O3': 'R_CORNER', 'O4': 'L_CORNER', 'O5': O5W}, Z('R_WING'), ball='O2')
    c = 0.4                                   # O2 has just caught the ball on the wing (contain picture)
    p.mark('p_wing_c', c)
    tz = Z('R_WING_TRAP')
    p.zone(0.25, {k: v for k, v in tz.items() if k not in ('X1', 'X4')}, react={k: 0.0 for k in tz})
    e1 = p.trap(0.3, 'X4', 'O2', (-0.35, -0.94), dist=1.05)
    e2 = p.trap(0.3, 'X1', 'O2', (-0.88, 0.47), dist=1.05)
    p.mark('trap', r3(max(e1, e2) - 0.2))
    # O2: stop, ball high, pivot away from the pressure (front foot toward the sideline/top, <= 0.45 m)
    p.act('O2', {'type': 'chin', 'from': r3(c + 0.05), 'to': r3(c + 1.3), 'face': 'ball'})
    mv(p, 'O2', c + 0.5, [(5.35, 7.25)], 'adjust', tag='pivot', dur=0.45)
    p.mark('pivot', r3(c + 0.5))
    # outlets in place before the trap arrives: the guard behind it, the high post, the short corner
    mv(p, 'O1', c - 0.2, [(1.35, 9.6)], 'jog', tag='outlet behind')
    mv(p, 'O5', c + 0.1, [(0.5, 5.15)], 'cut', tag='outlet middle (flash)')
    mv(p, 'O3', c + 0.15, [(4.3, 1.0)], 'jog', tag='outlet short corner')
    p.mark('outlets', r3(c + 0.9))
    c2 = p.pass_('O2', 'O1', r3(c + 1.35), style='overhead', fl=FL_OUT, mark='p_out', min_hold=1.3)
    mv(p, 'O5', p.marks['p_out'] + 0.2, [(0.35, 6.15)], 'adjust', tag='out of the lane')
    return p, c2


def c9_cornertrap():
    p = Play('e2al14-c9-cornertrap', 'E2AL-014 ch9: corner trap, pivot, pass to the middle')
    p.start({'O1': 'L_SLOT', 'O2': 'R_WING', 'O3': 'R_CORNER', 'O4': 'L_SHORT', 'O5': O5WL}, Z('R_WING'), ball='O2')
    c = p.pass_('O2', 'O3', 0.8, style='bounce', mark='p_corner')
    tz = Z('R_CORNER_TRAP')
    p.zone(0.8, {k: v for k, v in tz.items() if k not in ('X5', 'X4')}, catch=c)
    e1 = p.trap(0.85, 'X5', 'O3', (-0.6, -0.5), dist=1.0)
    e2 = p.trap(0.9, 'X4', 'O3', (-0.45, 0.89), dist=1.05)
    p.mark('trap', r3(max(e1, e2) - 0.2))
    p.act('O3', {'type': 'chin', 'from': r3(c + 0.05), 'to': r3(c + 1.3), 'face': 'ball'})
    mv(p, 'O3', c + 0.5, [(6.85, 1.7)], 'adjust', tag='pivot', dur=0.45)
    p.mark('pivot', r3(c + 0.5))
    mv(p, 'O5', c + 0.6, [(1.1, 5.2)], 'cut', tag='outlet middle (flash)')
    mv(p, 'O2', c + 0.1, [(5.4, 7.6)], 'drift', tag='outlet behind')
    p.mark('outlets', r3(c + 0.9))
    c2 = p.pass_('O3', 'O5', r3(c + 1.35), style='overhead', fl=FL_OUT, mark='p_out', min_hold=1.3)
    face(p, 'O5', c2 + 0.05, c2 + 0.6)
    # the zone scrambles back; 4 against 3 behind the trap: O5 -> O4 on the weak side, layup before X2 recovers
    p.zone(p.marks['p_out'] + 0.1, {'X2': (-1.45, 3.55), 'X3': (1.8, 3.6), 'X1': (2.3, 6.0)}, only={'X2', 'X3', 'X1'})
    mv(p, 'O4', c2 - 0.2, [(-3.0, 1.0), (-1.9, 1.15)], 'cut', tag='baseline')
    c3 = p.pass_('O5', 'O4', r3(c2 + 0.75), style='bounce', mark='p_in', min_hold=0.7)
    mv(p, 'O5', p.marks['p_in'] + 0.15, [(1.15, 6.15)], 'adjust', tag='pass and step out')
    p.layup('O4', c3, finish=(-0.75, 1.35))
    p.claim(type='open', player='O5', at='p_out_c', min=1.5, says='the corner trap leaves the middle')
    p.claim(type='open', player='O4', at='p_in_c', min=1.0, says='three defenders for four attackers')
    return reg(p)


def c9_retreat():
    """V3 (corrections batch 01, audit 014-04): BEFORE the trap closes. O2 catches on the wing, reads the trap coming
    (X1 from the top, X4 from below) and uses a controlled retreat dribble up and out: the trap has to chase, cannot close,
    and the new angle opens the pass down the sideline to O3, who lifts into the space X4 left. X4 recovers late."""
    p = Play('e2al14-c9-retreat', 'E2AL-014 ch9: before the trap closes, retreat dribble, new angle, pass out')
    p.start({'O1': 'L_SLOT', 'O2': 'R_WING', 'O3': 'R_CORNER', 'O4': 'L_CORNER', 'O5': O5W}, Z('R_WING'), ball='O2')
    c = 0.4
    p.mark('p_wing_c', c)
    tz = Z('R_WING_TRAP')
    p.zone(0.25, {k: v for k, v in tz.items() if k not in ('X1', 'X4')}, react={k: 0.0 for k in tz})
    # the trap starts: both trappers run at where the ball WAS
    mv(p, 'X1', 0.3, [(4.15, 7.95)], 'closeout', tag='trap: comes from the top')
    mv(p, 'X4', 0.3, [(4.6, 6.45)], 'closeout', tag='trap: comes from below')
    p.mark('trap_comes', 0.3)
    # O2 reads it early: controlled retreat dribble, up and out (away from both trappers)
    p.act('O2', {'type': 'chin', 'from': r3(c + 0.05), 'to': r3(c + 0.35), 'face': 'ball'})
    p.dribble('O2', 0.8, 1.9, [(5.35, 7.9), (5.6, 8.85)], 'jog', mark='retreat')
    # the trappers have to chase: the trap never closes
    mv(p, 'X1', 1.2, [(4.55, 9.15)], 'run', tag='chases, trap not closed')
    mv(p, 'X4', 1.15, [(5.05, 7.75)], 'run', tag='chases, trap not closed')
    # O3 lifts from the corner into the space X4 left; O1 and O5 keep the other outlets
    mv(p, 'O3', 0.9, [(6.55, 3.2), (6.45, 5.25)], 'run', tag='lifts into the space behind X4')
    mv(p, 'O1', 0.6, [(0.9, 9.7)], 'jog', tag='outlet behind')
    mv(p, 'O5', 0.9, [(0.9, 6.05)], 'adjust', tag='outlet middle (free-throw line)')
    p.mark('angle', 2.0)
    c2 = p.pass_('O2', 'O3', 2.15, style='chest', mark='p_out', min_hold=0.25)
    face(p, 'O3', c2 + 0.05, c2 + 0.8)
    # X4 has to turn and recover down to the new wing (late); X5 stays low and takes the corner side, X3 slides
    p.zone(p.marks['p_out'] + 0.1, {'X4': (5.95, 6.15), 'X5': (5.1, 2.55), 'X3': (2.9, 4.7)}, only={'X4', 'X5', 'X3'},
           react={'X4': 0.15, 'X5': 0.15, 'X3': 0.2})
    p.claim(type='open', player='O3', at='p_out_c', min=1.5, says='the retreat dribble changed the angle: the trap never closed')
    return reg(p, end=c2 + 1.5)


def c9_reads():
    p, c = c9_wingtrap()
    face(p, 'O1', c + 0.05, c + 0.5)
    p.zone(p.marks['p_out'] + 0.1, {'X1': (1.6, 8.3), 'X4': (4.2, 6.3)}, only={'X1', 'X4'}, react={'X1': 0.2})
    p.claim(type='open', player='O1', at='p_out_c', min=2.0, says='the guard behind the trap')
    reg(p, read='wing', end=c + 1.6)
    c9_cornertrap()
    c9_retreat()


# ------------------------------------------------------------------------------------------------ CH 10: advantages
def c10_prefix(pid, title):
    """wing trap -> out to O1 (4 v 3 behind it) -> fast pass to the left corner -> the closeout is long"""
    p, c = c9_wingtrap(pid, title)
    face(p, 'O1', c + 0.05, c + 0.3)
    p.zone(p.marks['p_out'] + 0.1, {'X1': (1.9, 8.2), 'X4': (4.3, 6.4), 'X3': (0.4, 5.3)}, only={'X1', 'X4', 'X3'})
    face(p, 'O4', c, c + 0.9)
    c2 = p.pass_('O1', 'O4', r3(c + 0.4), mark='p_corner', min_hold=0.4, style='overhead', fl=FL_SKIP)
    p.mark('four_v_three', r3(c - 0.4))
    return p, c2


def c10_reads():
    # A: the advantage + the long closeout that stops short -> shoot it
    p, c = c10_prefix('e2al14-c10-short', 'E2AL-014 ch10: out of the trap, fast pass, the long closeout stops short: shoot')
    p.zone(p.marks['p_corner'] + 0.05, {'X5': (-4.75, 2.05), 'X2': (-1.0, 3.0)}, onball='X5', only={'X5', 'X2'},
           kinds={'X5': 'run'}, react={'X5': 0.05})
    p.shot('O4', r3(c + 0.45), three=True)
    p.claim(type='open', player='O4', at='shot', min=1.6, says='the closeout stops short: shoot')
    reg(p, read='short')
    # B: the closeout flies -> shot fake, drive past him, layup before the help
    p, c = c10_prefix('e2al14-c10-fly', 'E2AL-014 ch10: long closeout flies at the shooter: shot fake, drive')
    p.zone(p.marks['p_corner'] + 0.05, {'X2': (-5.85, 2.4)}, onball='X2', only={'X2'}, kinds={'X2': 'closeout'}, react={'X2': 0.55})
    p.zone(p.marks['p_corner'] + 0.05, {'X5': (-1.4, 2.0)}, only={'X5'}, kinds={'X5': 'run'})
    p.act('O4', {'type': 'face', 'from': r3(c + 0.04), 'to': r3(c + 0.45), 'face': 'rim'})
    p.mark('fake', r3(c + 0.08))
    d0 = r3(c + 0.5)
    mv(p, 'X2', d0 - 0.25, [(-6.6, 2.35)], 'adjust', tag='flies by')
    d1 = p.dribble('O4', d0, d0 + 1.15, [(-5.75, 0.8), (-3.5, 1.05)], mark='drive')
    p.zone(d0 + 0.3, {'X5': (-1.75, 2.45), 'X3': (-0.6, 4.6)}, only={'X5', 'X3'})
    mv(p, 'O5', d0 + 0.2, [(2.75, 1.25)], 'jog', tag='dunker spot (outside the lane)')
    p.shot('O4', r3(d1 + 0.1), three=False)
    p.claim(type='open', player='O4', at='drive', min=1.2, says='shot fake: the closeout flies by')
    reg(p, read='fly')
    # C: the help comes -> one more pass
    p, c = c10_prefix('e2al14-c10-extra', 'E2AL-014 ch10: long closeout under control, help comes: one more pass')
    p.zone(p.marks['p_corner'] + 0.05, {'X2': (-5.6, 2.4), 'X5': (-2.6, 1.9)}, onball='X2', only={'X2', 'X5'},
           kinds={'X2': 'closeout'}, react={'X2': 0.55})
    mv(p, 'O1', c - 0.3, [(-2.9, 8.55)], 'jog', tag='follow')
    face(p, 'O1', c + 0.5, c + 1.4)
    c2 = p.pass_('O4', 'O1', r3(c + 0.6), mark='p_extra', min_hold=0.55)
    p.zone(p.marks['p_extra'] + 0.1, {'X1': (-1.55, 7.3)}, only={'X1'}, kinds={'X1': 'closeout'}, react={'X1': 0.3})
    p.shot('O1', r3(c2 + 0.5), three=True)
    p.claim(type='open', player='O1', at='p_extra_c', min=1.5, says='one more pass')
    reg(p, read='extra')


# ------------------------------------------------------------------------------------------------ CH 11: mistakes
def m1():
    # WRONG: O2 dribbles down into the wing; X1 + X4 trap; the panicked pass is intercepted by X2 (the interceptor)
    p = Play('e2al14-m1-wrong', 'E2AL-014 mistake 1: dribbling into the trap')
    p.start(BASE, Z('L_SLOT'))
    c = p.pass_('O1', 'O2', 0.7, mark='p1'); p.zone(0.7, 'R_SLOT', catch=c, onball='X1')
    d0 = r3(c + 0.6)
    d1 = p.dribble('O2', d0, d0 + 1.1, [(4.1, 7.6), (5.0, 6.6)], mark='dribble')
    tz = Z('R_WING_TRAP')
    p.zone(d0 + 0.2, {k: v for k, v in tz.items() if k not in ('X1', 'X4')})
    e1 = p.trap(d0 + 0.3, 'X4', 'O2', (-0.35, -0.94), dist=1.05)
    p.trap(d0 + 0.2, 'X1', 'O2', (-0.88, 0.47), dist=1.05)
    p.mark('trap', r3(e1))
    p.act('O2', {'type': 'chin', 'from': r3(d1), 'to': r3(d1 + 0.9), 'face': 'ball'})
    mv(p, 'X2', d1 + 0.3, [(-2.2, 4.3)], 'run', tag='jump the lane')
    c2 = p.steal('O2', 'X2', r3(d1 + 0.95), mark='p_force', min_hold=0.5, fl=FL_SKIP)
    p.mark('steal', c2)
    reg(p, verdict='mistake', end=c2 + 1.5)
    # RIGHT: O2 passes before the trap arrives: the chaser committed, the ball goes back, open shot
    p = Play('e2al14-m1-right', 'E2AL-014 mistake 1 fix: pass before the trap arrives')
    p.start(BASE, Z('L_SLOT'))
    c = p.pass_('O1', 'O2', 0.7, mark='p1'); p.zone(0.7, 'R_SLOT', catch=c, onball='X1')
    d0 = r3(c + 0.5)
    d1 = p.dribble('O2', d0, d0 + 0.55, [(3.4, 8.0)], mark='dribble')
    tz = Z('R_WING_TRAP')
    p.zone(d0 + 0.05, {'X4': (3.75, 7.0), 'X1': (2.45, 8.25)}, only={'X1', 'X4'})
    face(p, 'O1', d1 - 0.2, d1 + 1.2)
    mv(p, 'O1', c, [(-1.6, 8.9)], 'drift', tag='reversal spot')
    c2 = p.pass_('O2', 'O1', r3(d1 + 0.1), mark='p_early', min_hold=0.3)
    p.zone(p.marks['p_early'] + 0.1, {'X1': (-0.3, 7.55), 'X2': (-3.4, 6.2)}, only={'X1', 'X2'}, kinds={'X1': 'closeout'},
           react={'X1': 0.2})
    p.shot('O1', r3(c2 + 0.5), three=True)
    p.claim(type='open', player='O1', at='shot', min=1.5, says='pass before the trap: the chaser cannot recover')
    reg(p, verdict='right')


def m2():
    # WRONG: guards side by side, the middle and the baseline men together in the lane: one defender guards two
    p = Play('e2al14-m2-wrong', 'E2AL-014 mistake 2: poor spacing')
    # V3 (C-014-1): the crowd stays OUTSIDE the lane (no 3 seconds even in the wrong example): O4 and O5 stacked on the
    # right lane line, next to each other; the left side is empty
    p.start({'O1': (-0.75, 8.9), 'O2': (0.95, 8.95), 'O3': (4.6, 6.6), 'O4': (2.75, 2.35), 'O5': (2.8, 4.05)},
            {**Z('TOP'), 'X1': (0.1, 8.0), 'X5': (0.9, 2.5), 'X3': (0.6, 5.0)})
    p.mark('crowd', 0.4)
    c = p.pass_('O1', 'O2', 1.0, mark='p1')
    p.zone(1.0, {'X1': (0.75, 8.1)}, only={'X1'})
    c = p.pass_('O2', 'O3', r3(c + 0.8), mark='p2')
    p.zone(p.marks['p2'], {'X4': (4.1, 5.95), 'X1': (2.0, 7.6), 'X3': (1.6, 4.4), 'X5': (1.6, 2.4), 'X2': (-1.6, 4.6)},
           catch=c, onball='X4')
    p.mark('covered', r3(c + 0.5))
    reg(p, verdict='mistake', end=c + 1.8)


def m3():
    # WRONG: catch, hold, look... the zone is always set; the late pass is contested
    p = Play('e2al14-m3-wrong', 'E2AL-014 mistake 3: slow ball movement')
    p.start({**BASE, 'O4': 'L_WING'}, Z('L_WING'), ball='O4')
    c = p.pass_('O4', 'O1', 0.8, mark='p1'); p.zone(0.8, 'L_SLOT', catch=c, onball='X1')
    p.act('O1', {'type': 'chin', 'from': r3(c + 0.2), 'to': r3(c + 1.8), 'face': 'ball'})
    c = p.pass_('O1', 'O2', r3(c + 2.0), mark='p2', min_hold=2.0)
    p.zone(p.marks['p2'], 'R_SLOT', catch=c, onball='X1')
    p.mark('hold', r3(c + 0.3))
    mv(p, 'O5', c + 2.0, [O5WL], 'jog', tag='left elbow')
    c = p.pass_('O2', 'O3', r3(c + 2.0), mark='p3', min_hold=2.0, style='bounce', fl=FL_SKIP)
    p.zone(p.marks['p2'] + 1.0, {'X5': (5.0, 1.75), 'X4': (4.6, 4.6), 'X2': (-0.45, 2.45)}, only={'X5', 'X4', 'X2'})
    p.zone(p.marks['p3'], {**Z('R_CORNER'), 'X5': (5.75, 1.85)}, catch=c, onball='X5', react={'X5': 0.25})
    p.mark('set', r3(c))
    reg(p, verdict='mistake', end=c + 1.6)


def m4():
    # WRONG: nobody below the free-throw line: the baseline defender steps up and smothers the high post
    p = Play('e2al14-m4-wrong', 'E2AL-014 mistake 4: ignoring the baseline')
    p.start({'O1': 'L_SLOT', 'O2': 'R_SLOT', 'O3': (5.4, 6.1), 'O4': (-5.4, 6.1), 'O5': (1.6, 6.15)}, Z('L_SLOT'))
    c = p.pass_('O1', 'O2', 0.8, mark='p1'); p.zone(0.8, {**Z('R_SLOT'), 'X5': (0.9, 3.35)}, catch=c, onball='X1')
    p.mark('nobody', r3(c + 0.2))
    mv(p, 'O5', c - 0.2, [(1.45, 4.55)], 'cut', tag='flash: high post')
    p.x5_stepup = True
    mv(p, 'X5', c + 0.3, [(1.2, 3.8)], 'adjust', tag='sandwich')
    p.mark('sandwich', r3(c + 0.9))
    reg(p, verdict='mistake', end=c + 2.2)


def m5():
    # WRONG: the pass to the high post through the middle defender: interception
    p = Play('e2al14-m5-wrong', 'E2AL-014 mistake 5: forcing a pass through a defender')
    p.start({'O1': 'L_SLOT', 'O2': 'R_WING', 'O3': 'R_CORNER', 'O4': 'L_CORNER', 'O5': (-0.2, 5.0)}, Z('R_WING'), ball='O2')
    mv(p, 'X3', 0.3, [(1.0, 5.6)], 'adjust', tag='deny')
    p.mark('closed', 0.6)
    c = p.steal('O2', 'X3', 1.2, style='chest', mark='p_force')
    p.mark('steal', c)
    reg(p, verdict='mistake', end=c + 1.5)


if __name__ == '__main__':
    c2_shift(); c3_bad(); c3_good(); c4_reads(); c5_reads(); c6_reads(); c7_reads(); c8_reversal(); c8_skip()
    c9_reads(); c10_reads(); m1(); m2(); m3(); m4(); m5()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(f"{k:24s} {v['duration']:6.2f} s")
