#!/usr/bin/env python3
"""E2A LEARN 026 - BREAKING A 1-2-2 FULL-COURT PRESS: every play of the lesson (game speed; the edit remaps time).

Built with learn/lib/pb122.py (offence vs the 1-2-2, rules of E2AL-025) on the shared full-court system: fullcourt.py
(FIBA full court, throw-in from out of bounds) and pressbreak.py (E2AL-006 offence kit). The defenders always run the
1-2-2 states (SET / CATCH / TRAP / BACK / REVERSE / MIDDLE / MIDDLE_STAY / FORWARD / LONG / ZONE); a lesson's defensive
choice is a named state or a logged timing / target override (learnMeta.press).

Numbering: O4 inbounder, O1 right receiver, O2 left receiver, O3 middle (between the lines), O5 deep.
X1 point · X2 left wing · X3 right wing · X4 left deep · X5 right deep (E2AL-025 / zone32 numbering).
Coach frame: offence attacks y = 0, half line y = 14, throw-in from behind y = 28, sx > 0 = right.

  python3 learn/episodes/E2AL-026/plays.py        -> template/tactical/plays/e2al26-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, catmull, arclen  # noqa: E402
from pb122 import setup122pb, press122_spots, SAFE, trap_spots122  # noqa: E402

ALL = {}
CATCH = (4.9, 23.0)          # first catch right: wide, high, never the corner
CATCH_L = (-4.9, 23.0)


def reg(p, mistake=None, **meta):
    if mistake:
        p.flags['mistake'] = mistake
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **({'mistake': mistake} if mistake else {}), **meta}
    p.write()
    return p


def drib(p, pid, t0, t1, pts, kind='run', mark=None):
    s0 = max(t0, p.m[pid].t + 0.02)
    L = arclen(catmull([p.m[pid].pos] + [tuple(q) for q in pts]))[-1]
    dur = max(t1 - t0, 1.875 * L / 6.2, (L / 1.25 + 0.6) / 2)      # <= 1.4 m per bounce (ballhandling_audit SHORT)
    return p.dribble(pid, r3(s0), r3(s0 + dur), pts, kind, mark=mark)


def face(p, pid, t, dt=0.5, to='rim'):
    p.act(pid, {'type': 'face', 'face': to, 'from': r3(t), 'to': r3(t + dt)})


def first_catch(p, t0=0.15, spot=CATCH, rec='O1', side=1, react=None, over=None, step=SAFE):
    """receiver steps to the catch spot (the 1-2-2 allows it), throw-in, catch facing the court; the press goes CATCH"""
    arr = p.move(rec, t0, [spot], 'jog', tag='to the catch')
    rel = r3(max(0.9, arr - 0.45))
    c = p.inbound('O4', rec, rel, style='chest', step_in=(step if side > 0 else (-step[0], step[1])))
    p.press(rel, 'CATCH', side, react=react, over=over)
    face(p, rec, c + 0.05)
    p.mark('catch', c)
    p.mark('eight_start', c)
    return rel, c


def trap_setup(p, rel, c, side=1, ball=(6.0, 18.8), react=None, extra=None, dur=2.0, wing_go=1.15):
    """after the catch the receiver dribbles up the sideline; E2AL-025 sideline_trap timing: support (weak wing, backs)
    rotates first, X1 closes from behind, the ball-side wing waits on the wall and steps up `wing_go` s before the end of
    the dribble (trap on time, not early)"""
    rec = 'O1' if side > 0 else 'O2'
    d0 = r3(c + 0.4)
    bp = (r3(ball[0] * side), ball[1])
    mid = (r3(5.7 * side), r3((ball[1] + 23.0) / 2))
    e = drib(p, rec, d0, d0 + dur, [mid, bp], 'run', mark='sideline')
    sp = trap_spots122(bp, side, extra)
    wing = 'X3' if side > 0 else 'X2'
    p.press(d0 + 0.45, 'TRAP', side, spots={k: v for k, v in sp.items() if k != wing}, react=react)
    p.move(wing, r3(e - wing_go), [sp[wing]], 'run', tag='steps up, cuts off the sideline')
    p.mark('trap_coming', d0 + 0.8)
    return d0, e


# ============================================================================================================ chapter 2
def c2_shape():
    p = setup122pb('e2al26-c2-shape', 'E2AL-026 the 1-2-2 from the offence: first pass allowed, sideline funnel, trap point + wing')
    rel, c = first_catch(p)
    p.move('O3', rel + 0.4, [(0.6, 21.8)], 'adjust')
    p.move('O2', rel + 0.5, [(-4.2, 21.6)], 'jog')
    p.move('O5', rel + 0.6, [(-1.2, 11.0)], 'adjust')
    d0, e = trap_setup(p, rel, c, dur=2.6)
    p.trap(r3(e - 0.3), 'O1', 'X1', 'X3', until=e + 2.0)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(e + 2.0))


# ============================================================================================================ chapter 3
def c3_align():
    p = setup122pb('e2al26-c3-align', 'E2AL-026 alignment: inbounder, two high wide receivers, one between the lines, one deep')
    p.move('O1', 0.3, [(4.9, 23.2)], 'adjust', tag='high and wide')
    p.move('O2', 0.45, [(-4.9, 23.2)], 'adjust', tag='high and wide')
    p.move('O3', 0.6, [(0.4, 22.4)], 'adjust', tag='between the lines')
    p.move('O5', 0.5, [(-1.4, 9.6)], 'adjust', tag='stretches the back line')
    p.move('X4', 0.8, [(-1.0, 8.0)], 'shuffle', tag='safety stays deeper than O5')
    p.pb.update({'inbound': False})
    return reg(p, end=5.0)


# ============================================================================================================ chapter 4
def c4_two():
    """X1 shades the right receiver: the left receiver is open, the throw-in goes there (press CATCH on the left)"""
    p = setup122pb('e2al26-c4-two', 'E2AL-026 two outside options: the point takes one, the other is open',
                   deff={'X1': (1.5, 26.9)})
    p.move('O1', 0.2, [(4.8, 23.4)], 'jog', tag='option 1')
    arr = p.move('O2', 0.25, [CATCH_L], 'jog', tag='option 2')
    p.move('X1', 0.35, [(1.9, 26.6)], 'shuffle', tag='takes the right side')
    p.mark('read', 0.9)
    rel = r3(max(1.6, arr - 0.3))
    c = p.inbound('O4', 'O2', rel, style='chest', step_in=(-0.4, 25.6))
    p.press(rel, 'REVERSE', -1, react={'X1': 0.25}, only=['X1', 'X2', 'X3'])
    p.move('X5', rel + 0.05, [(-0.6, 9.0)], 'run', tag='the new safety drops first')
    p.move('X4', rel + 0.45, [(-0.8, 11.8), (-1.6, 13.4), (-3.0, 14.6), (-5.0, 15.2)], 'run', tag='up the left line, around O5')
    face(p, 'O2', c + 0.05)
    p.mark('catch', c)
    p.move('O3', rel + 0.3, [(-0.6, 22.0)], 'adjust')
    p.move('O1', rel + 0.4, [(3.6, 21.4)], 'jog')
    p.safety = None                            # X5 drops by itself (explicit move) and stays the deepest
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(c + 1.8))


def c4_options():
    """four options + baseline run: the inbounder runs the baseline to the left, the point follows; the middle flash is open"""
    p = setup122pb('e2al26-c4-options', 'E2AL-026 four options; run the baseline to change the angle, middle flash')
    p.move('O1', 0.2, [(4.9, 23.4)], 'jog', tag='option 1')
    p.move('O2', 0.25, [(-5.0, 23.6)], 'jog', tag='option 2')
    p.move('O5', 0.3, [(-1.0, 9.2)], 'jog', tag='long option')
    tb = p.move('O4', 0.4, [(-1.5, 28.8)], 'jog', tag='runs the baseline')
    p.move('X1', 0.55, [(-1.9, 26.9)], 'shuffle', tag='follows the ball')
    p.mark('baseline', 0.4)
    tf = r3(tb - 0.6)
    p.move('O3', tf, [(0.9, 23.3)], 'cut', tag='middle flash')
    p.mark('flash', tf)
    rel = r3(p.m['O3'].t - 0.15)
    c = p.inbound('O4', 'O3', rel, style='chest', step_in=(-2.0, 25.8))
    p.press(rel, 'MIDDLE', 1, over={'X1': (-0.2, 25.0), 'X3': (2.4, 21.0), 'X2': (-1.0, 21.2), 'X5': (2.4, 14.8), 'X4': (-0.6, 8.4)})
    face(p, 'O3', c + 0.05, 0.6)
    p.mark('catch', c)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(c + 1.8))


# ============================================================================================================ chapter 5
def c5_swing():
    """catch right, the point and the wing come; back to the inbounder (stepped in), across: the point cannot cover both"""
    p = setup122pb('e2al26-c5-swing', 'E2AL-026 first line: back to the inbounder, swing it, the point cannot cover both sides')
    rel, c = first_catch(p)
    p.move('O2', rel + 0.3, [(-4.8, 22.8)], 'jog', tag='reversal spot')
    p.move('O3', rel + 0.2, [(0.0, 21.8)], 'adjust')
    t2 = r3(c + 0.75)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    p.press(t2, 'BACK', 1, over={'X1': (1.0, 23.6)})
    t3 = r3(c2 + 0.8)
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='across')
    p.press(t3, 'REVERSE', -1, react={'X1': 0.25, 'X2': 0.3, 'X5': 0.0, 'X4': 1.0}, kinds={'X1': 'run', 'X5': 'run'},
            over={'X1': (-2.9, 24.0), 'X2': (-3.2, 20.0), 'X5': (-0.4, 9.4)})
    p.safety = None                            # X5 drops by itself (REVERSE) and stays the deepest
    p.mark('beaten', c3 + 0.4)
    d0 = r3(c3 + 0.35)
    e = drib(p, 'O2', d0, d0 + 1.8, [(-5.2, 20.6), (-5.0, 17.6)], 'run', mark='attack')
    p.move('O3', t3 + 0.3, [(-1.2, 18.8)], 'cut')
    p.move('O1', t3 + 0.4, [(4.6, 19.4)], 'jog')
    p.move('O5', t3 + 0.2, [(-3.6, 11.6)], 'jog')
    p.move('X3', d0 + 0.5, [(0.3, 18.4)], 'shuffle', tag='weak wing sinks: owns the middle')
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(e + 0.8))


# ============================================================================================================ chapter 6
def c6_middle():
    """the point and the wing commit to the ball; O3 flashes into the middle behind them; catch, pivot, face: both sides
    and forward are open"""
    p = setup122pb('e2al26-c6-middle', 'E2AL-026 the middle: flash when they commit, catch, pivot, face the court')
    rel, c = first_catch(p)
    p.move('X1', c + 0.25, [(4.0, 23.4)], 'shuffle', tag='commits to the ball')
    tf = r3(c + 0.45)
    p.move('O3', tf, [(1.4, 22.0)], 'cut', tag='flash on the commit')
    p.mark('flash', tf)
    p.move('O2', rel + 0.4, [(-4.8, 19.4)], 'run', tag='weak side')
    p.move('O5', rel + 0.4, [(-1.0, 10.4)], 'jog', tag='deep')
    t2 = r3(c + 1.25)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='middle')
    p.press(t2, 'MIDDLE', 1, over={'X2': (0.0, 19.8), 'X1': (2.4, 21.2), 'X3': (3.4, 19.2), 'X5': (2.6, 13.8), 'X4': (-0.4, 8.2)})
    face(p, 'O3', c2 + 0.05, 0.7)
    p.mark('face', c2 + 0.5)
    p.move('O1', t2 + 0.25, [(5.6, 19.0), (5.8, 15.6)], 'run', tag='up the line')
    t3 = r3(c2 + 1.1)
    c3 = p.pass_('O3', 'O2', t3, 'chest', mark='weak')
    p.mark('choices', c2 + 0.6)
    p.move('X2', t3 + 0.12, [(-3.2, 17.8)], 'run')
    p.move('X4', t3 + 0.2, [(-1.6, 8.0)], 'shuffle')
    p.move('X5', t3 + 0.25, [(0.6, 13.6)], 'run', tag='shifts to the ball: owns the middle')
    p.move('X1', t3 + 0.2, [(1.0, 21.0)], 'run', tag='sprints back to the middle')
    d1 = r3(c3 + 0.3)
    e = drib(p, 'O2', d1, d1 + 1.3, [(-5.0, 15.2)], 'run', mark='attack')
    return reg(p, end=r3(e + 0.8))


# ============================================================================================================ chapter 7
def c7_gap():
    """O3 starts hidden behind X2 (no lane); scans over his shoulder, steps into the gap between the wings and the back
    line, shows the hands, catches, faces"""
    p = setup122pb('e2al26-c7-gap', 'E2AL-026 between the lines: from behind a defender into the gap, scan, catch, face',
                   off={'O3': (1.4, 20.2)})
    rel, c = first_catch(p)
    p.mark('hidden', c + 0.2)
    p.move('X4', c + 0.1, [(-0.4, 8.2)], 'shuffle', tag='safety mirrors the ball')
    face(p, 'O3', c + 0.35, 0.55, 'X5')           # scan: over the shoulder, the deep defenders
    p.mark('scan', c + 0.35)
    ts = r3(c + 0.95)
    p.move('O3', ts, [(2.5, 18.0)], 'cut', tag='into the gap')
    p.move('X2', ts + 0.3, [(0.7, 19.2)], 'run', tag='weak wing pinches the middle')
    p.move('O2', rel + 0.4, [(-4.6, 20.4)], 'jog')
    p.move('O5', rel + 0.4, [(-1.2, 10.0)], 'adjust')
    t2 = r3(p.m['O3'].t - 0.1)
    p.mark('hands', t2 - 0.3)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='gap')
    p.press(t2, 'MIDDLE', 1, over={'X3': (3.6, 20.4), 'X1': (3.6, 22.6), 'X2': (-0.1, 18.6), 'X5': (3.4, 14.2), 'X4': (0.8, 8.0)})
    face(p, 'O3', c2 + 0.05, 0.6)
    p.move('O1', t2 + 0.3, [(5.7, 19.6), (5.8, 15.4)], 'run', tag='up the line')
    t3 = r3(c2 + 0.85)
    c3 = p.pass_('O3', 'O1', t3, 'chest', mark='ahead')
    p.mark('beat', c3)                              # caught up the line past the second line: the press is beaten
    p.move('X5', t3 + 0.15, [(4.6, 12.6)], 'run', tag='contains up the line')
    p.move('X4', t3 + 0.2, [(1.6, 7.4)], 'shuffle', tag='safety: ball side, still the deepest')
    face(p, 'O1', c3 + 0.05, 0.4)
    return reg(p, end=r3(c3 + 1.2))


def c7_diag():
    """ball up the right side: the back line shifts to the ball (X5 up the line, X4 shades right): the far lane opens.
    Diagonal pass forward, ahead of O2 (over the middle, never through a defender)"""
    p = setup122pb('e2al26-c7-diag', 'E2AL-026 diagonal pass forward: the back line shifts, the far lane opens')
    rel, c = first_catch(p)
    d0 = r3(c + 0.35)
    e = drib(p, 'O1', d0, d0 + 1.5, [(5.6, 21.2), (5.4, 19.6)], 'run', mark='up')
    p.press(d0 + 0.2, 'CATCH', 1, over={'X1': (4.4, 21.6), 'X3': (5.0, 18.4), 'X2': (1.4, 19.8), 'X5': (4.6, 14.6), 'X4': (1.6, 10.8)})
    p.mark('shift', d0 + 0.8)
    p.move('O5', rel + 0.4, [(1.6, 11.6)], 'jog', tag='holds the safety')
    p.move('O3', rel + 0.3, [(0.6, 21.6)], 'adjust')
    p.move('O2', d0 - 0.3, [(-4.8, 18.6), (-5.2, 12.8)], 'sprint', tag='far lane')
    t2 = r3(e + 0.05)
    c2 = p.lob('O1', 'O2', t2, arc=3.6, lead=True, mark='diagonal', speed=10.0)  # V2 SYS-2: capped flight (apex 3.6 <= 4.0 m), 3.1 gave a 15 m/s pass
    p.mark('far', t2 - 0.5)
    p.press(t2, 'FORWARD', -1, over={'X2': (-1.6, 15.4), 'X4': (-2.8, 7.8), 'X5': (2.8, 9.4), 'X3': (3.0, 14.0), 'X1': (3.2, 18.0)},
            kinds={'X4': 'run'})
    p.safety = None
    face(p, 'O2', c2 + 0.05, 0.4)
    d1 = r3(c2 + 0.3)
    e2 = drib(p, 'O2', d1, d1 + 1.3, [(-4.8, 8.4)], 'run', mark='attack')
    return reg(p, end=r3(e2 + 0.8))


# ============================================================================================================ chapter 8
def c8_reverse(pid='e2al26-c8-reverse', title='E2AL-026 ball reversal: back, across before the trap closes, attack the weak side'):
    p = setup122pb(pid, title)
    rel, c = first_catch(p)
    d0 = r3(c + 0.35)
    e = drib(p, 'O1', d0, d0 + 0.8, [(5.5, 22.0)], 'jog', mark='one_side')
    p.press(d0 + 0.2, 'TRAP', 1, spots={'X1': (4.4, 22.6), 'X3': (5.6, 20.2), 'X2': (1.6, 20.4), 'X5': (5.0, 14.6), 'X4': (0.8, 9.0)})
    p.mark('trap_coming', d0 + 0.6)
    p.move('O4', p.m['O4'].t + 0.05, [(2.6, 24.6)], 'jog', tag='outlet behind')
    p.move('O2', rel + 0.5, [(-4.9, 22.4)], 'jog', tag='weak side')
    p.move('O3', rel + 0.4, [(-0.2, 21.6)], 'adjust')
    t2 = r3(e + 0.05)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    p.press(t2, 'BACK', 1, over={'X1': (2.0, 23.0), 'X3': (4.0, 21.0), 'X2': (-1.4, 21.2), 'X4': (0.2, 9.0)})
    t3 = r3(c2 + 0.7)
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='across')
    p.press(t3, 'REVERSE', -1, react={'X2': 0.3, 'X1': 0.3, 'X5': 0.05, 'X3': 0.05}, kinds={'X1': 'run', 'X5': 'sprint'},
            only=['X1', 'X2', 'X3', 'X5'], over={'X1': (-2.6, 23.6), 'X2': (-4.5, 20.4), 'X3': (-0.2, 19.4), 'X5': (-0.8, 8.4)})
    p.move('X4', t3 + 0.9, [(-1.4, 12.2), (-5.0, 13.6)], 'run', tag='up the left line once X5 has dropped')
    p.safety = None
    p.mark('weak', c3)
    p.move('O5', t3, [(-1.8, 10.6)], 'adjust', tag='holds the safety')
    p.move('O3', t3 + 0.2, [(-1.8, 17.6), (-1.8, 13.0)], 'cut', tag='behind the wing')
    p.move('O1', t3 + 0.3, [(4.6, 18.6)], 'jog')
    d1 = r3(c3 + 0.25)
    e2 = drib(p, 'O2', d1, d1 + 1.6, [(-5.4, 19.0), (-5.6, 15.8)], 'run', mark='attack')
    p.move('X3', d1 + 0.6, [(-0.3, 16.4)], 'run', tag='weak wing sinks with the ball')
    c4 = p.pass_('O2', 'O3', r3(e2 + 0.05), 'chest', mark='inside')
    face(p, 'O3', c4 + 0.05, 0.5)
    return reg(p, end=r3(c4 + 1.3))


# ============================================================================================================ chapter 9
def c9_early():
    p = setup122pb('e2al26-c9-early', 'E2AL-026 sideline trap: pass before it closes, to the middle in front of the point')
    rel, c = first_catch(p)
    p.move('O2', rel + 0.4, [(-4.6, 19.8)], 'jog')
    p.move('O5', rel + 0.4, [(-0.8, 10.6)], 'jog')
    d0 = r3(c + 0.4)
    e = drib(p, 'O1', d0, d0 + 1.05, [(5.6, 21.6), (5.9, 20.6)], 'run', mark='sideline')
    p.trap122(d0 + 0.45, (6.0, 18.8), 1, extra={'X2': (0.4, 18.4)})   # the trap is coming to where the dribble goes
    p.mark('trap_coming', d0 + 0.8)
    p.move('O3', d0 + 0.3, [(2.4, 19.8)], 'cut', tag='middle, under the point')
    t2 = r3(e + 0.05)                # pass before the trap closes
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='early')
    p.press(t2, 'MIDDLE', 1, over={'X2': (0.0, 19.0), 'X1': (3.2, 20.6), 'X3': (4.2, 17.2), 'X5': (3.6, 13.4), 'X4': (0.0, 8.2)},
            kinds={'X1': 'run', 'X3': 'run'})
    face(p, 'O3', c2 + 0.05, 0.5)
    p.move('O1', t2 + 0.3, [(6.0, 15.4)], 'run', tag='up the line')
    t3 = r3(c2 + 0.9)
    c3 = p.pass_('O3', 'O2', t3, 'chest', mark='weak')
    p.move('X2', t3 + 0.12, [(-2.8, 17.4)], 'run')
    p.move('X5', t3 + 0.25, [(1.0, 13.6)], 'run', tag='shifts to the ball: owns the middle')
    return reg(p, end=r3(c3 + 1.3))


def c9_trapped():
    p = setup122pb('e2al26-c9-trapped', 'E2AL-026 trapped: stay calm, pivot away, ball high, outlet behind, reverse')
    rel, c = first_catch(p)
    p.move('O3', rel + 0.4, [(0.4, 21.4)], 'jog')
    p.move('O2', rel + 0.4, [(-4.6, 21.4)], 'jog', tag='weak side')
    d0, e = trap_setup(p, rel, c, dur=2.2)
    p.trap(r3(e - 0.3), 'O1', 'X1', 'X3', until=e + 2.4)
    p.move('O4', p.m['O4'].t + 0.05, [(3.8, 22.2)], 'run', tag='outlet behind')
    face(p, 'O1', e + 0.4, 0.7, 'O4')          # pivot away: look back
    p.mark('pivot', e + 0.4)
    t2 = r3(e + 1.05)
    c2 = p.lob('O1', 'O4', t2, arc=2.6, over_trap=['X1', 'X3'], mark='outlet')
    p.press(t2, 'BACK', 1, over={'X1': (3.6, 20.6), 'X3': (4.0, 18.4), 'X2': (-0.8, 20.0), 'X5': (3.2, 14.6), 'X4': (-0.6, 8.6)})
    t3 = r3(c2 + 0.6)
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='weak')
    p.move('X1', t3 + 0.2, [(1.4, 23.4), (-1.2, 23.6)], 'run', tag='crosses above the middle')
    p.move('X4', t3 + 0.2, [(-3.2, 9.6), (-4.4, 15.2)], 'run', tag='up the left line, around O5')
    p.press(t3, 'REVERSE', -1, only=['X2', 'X3', 'X5'], over={'X2': (-3.4, 19.6), 'X3': (-0.4, 18.6), 'X1': (-1.4, 22.8), 'X5': (-0.6, 8.6)})
    p.safety = None
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(c3 + 1.3))


def c9_dribble():
    p = setup122pb('e2al26-c9-dribble', 'E2AL-026 mistake: dribbling down the sideline into the trap')
    rel, c = first_catch(p)
    p.move('O3', rel + 0.5, [(0.2, 21.6)], 'adjust')
    p.move('O2', rel + 0.5, [(-4.2, 21.6)], 'jog')
    d0, e = trap_setup(p, rel, c, ball=(6.1, 18.2), dur=2.4)
    p.trap(r3(e - 0.3), 'O1', 'X1', 'X3', until=e + 3.0)
    face(p, 'O1', e + 0.2, 2.6, 'X3')
    p.mark('closely', e + 0.3)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='sideline-dribble', end=r3(e + 3.0))


# ============================================================================================================ chapter 10
def c10_read(pid, title, read):
    """O3 catches in the middle past the second line: the back line must decide. step = X5 steps up -> pass behind him
    to O1 up the line; stay = both stay deep -> controlled dribble, X4 commits, pass to O5."""
    p = setup122pb(pid, title)
    rel, c = first_catch(p)
    p.move('X1', c + 0.25, [(4.0, 23.4)], 'shuffle')
    p.move('O3', c + 0.35, [(1.4, 21.6), (1.5, 19.0)], 'jog', tag='past the second line')
    p.move('X2', c + 0.45, [(-0.9, 19.9)], 'shuffle', tag='weak wing pinches the middle')
    p.move('O5', rel + 0.4, [(-1.4, 10.4)], 'adjust')
    t2 = r3(c + 1.3)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='gap')
    face(p, 'O3', c2 + 0.05, 0.5)
    p.mark('decide', c2 + 0.4)
    if read == 'step':
        p.move('O2', rel + 0.4, [(-4.8, 18.2)], 'jog')
        p.press(t2, 'MIDDLE', 1, over={'X5': (1.6, 16.0), 'X2': (-0.9, 19.7), 'X1': (2.2, 21.4), 'X3': (3.6, 19.6), 'X4': (-0.2, 8.8)},
                kinds={'X5': 'run'})
        p.mark('step', t2 + 0.3)
        p.move('O1', t2 + 0.2, [(5.8, 18.6), (5.6, 12.6)], 'sprint', tag='behind the deep defender')
        t3 = r3(c2 + 1.0)
        c3 = p.pass_('O3', 'O1', t3, 'chest', mark='behind')
        p.move('X5', t3 + 0.2, [(4.0, 12.4)], 'sprint', tag='turns and chases')
        p.move('X4', t3 + 0.2, [(1.8, 7.0)], 'run', tag='basket')
        face(p, 'O1', c3 + 0.05, 0.4)
        p.mark('beat', c3)
        end = c3 + 1.2
    else:
        p.move('O2', rel + 0.4, [(-4.8, 16.8)], 'jog')
        p.press(t2, 'MIDDLE_STAY', 1, over={'X1': (2.0, 21.4), 'X2': (-1.0, 19.8)})
        p.move('O1', t2 + 0.3, [(5.6, 18.2)], 'jog')
        d0 = r3(c2 + 0.55)
        e = drib(p, 'O3', d0, d0 + 1.9, [(0.8, 16.2), (0.4, 13.2)], 'jog', mark='advance')
        p.move('X4', d0 + 0.9, [(0.2, 11.4)], 'run', tag='commits')
        p.move('X5', d0 + 0.3, [(0.4, 8.2)], 'run', tag='rotates to the basket behind the commit')
        p.mark('commit', d0 + 1.2)
        p.move('O5', d0 + 1.0, [(-3.4, 9.6)], 'jog', tag='opens behind')
        c3 = p.pass_('O3', 'O5', r3(e + 0.05), 'chest', mark='pass')
        face(p, 'O5', c3 + 0.05, 0.4)
        p.mark('beat', d0 + 0.9)
        end = c3 + 1.2
    return reg(p, end=r3(end))


# ============================================================================================================ chapter 11
def finish_3v2(p, b, w, cu, t_catch, s, chasers, stop, safe):
    """ball handler b (caught up the line on side s) attacks: 3 v 2 (b, far wing w, cu in the corner vs `stop` and the
    safety) -> pass to the far wing, the safety commits -> 2 v 1, b cuts, bounce pass, layup. Chasers sprint back."""
    d0 = r3(t_catch + 0.3)
    e = drib(p, b, d0, d0 + 1.6, [(3.6 * s, 8.4)], 'run', mark='attack')
    p.move(stop, d0 + 0.1, [(3.0 * s, 7.0)], 'run', tag='stops the ball (in front, out of the passing lane)')
    p.move(safe, d0 + 0.2, [(0.6 * s, 5.0)], 'shuffle', tag='basket')
    p.move(w, d0 - 0.4, [(-4.7 * s, 6.4)], 'run', tag='far lane, width')
    p.move(cu, d0 - 0.2, [(6.2 * s, 1.8)], 'run', tag='corner, width')
    for x, tgt in chasers.items():
        p.move(x, d0 + 0.1, [tgt], 'sprint', tag='chases back')
    p.claim(type='advantage', t=r3(e), off=3, **{'def': 2})
    c2 = p.pass_(b, w, r3(e + 0.1), 'chest', mark='three_two')
    p.move(safe, c2 - 0.35, [(-2.6 * s, 5.8)], 'run', tag='commits')
    p.claim(type='advantage', t=r3(c2 + 0.05), off=2, **{'def': 1})
    d1 = r3(c2 + 0.25)
    p.move(b, d1 - 0.1, [(1.0 * s, 5.6), (0.45 * s, 3.2)], 'cut', tag='cuts to the rim')
    p.move(stop, d1, [(3.4 * s, 5.4)], 'run', tag='trails, outside')
    e2 = drib(p, w, d1, d1 + 0.8, [(-3.4 * s, 5.2)], 'run', mark='commit')
    c3 = p.pass_(w, b, r3(e2 + 0.05), 'bounce', mark='two_one')
    p.layup(b, c3, finish=(0.45 * s, 1.45))
    return c3


def c11_3v2():
    """middle catch, X5 steps up, pass behind him up the line: 3 v 2 against X5 (chasing) ... -> 2 v 1, layup"""
    p = setup122pb('e2al26-c11-3v2', 'E2AL-026 numbers: two lines beaten, 3 v 2, make one commit, 2 v 1, layup')
    rel, c = first_catch(p)
    p.move('X1', c + 0.25, [(4.0, 23.4)], 'shuffle')
    p.move('O3', c + 0.35, [(1.4, 21.6), (1.5, 19.0)], 'jog')
    p.move('X2', c + 0.45, [(-0.9, 19.9)], 'shuffle', tag='weak wing pinches the middle')
    p.move('O2', rel + 0.4, [(-4.6, 18.4), (-5.0, 14.2)], 'run', tag='left lane')
    p.move('O5', rel + 0.3, [(0.4, 11.2), (2.6, 10.4)], 'jog')
    t2 = r3(c + 1.3)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='gap')
    p.press(t2, 'MIDDLE', 1, over={'X5': (1.6, 16.0), 'X2': (-1.0, 19.6), 'X1': (2.2, 21.4), 'X3': (3.6, 19.6), 'X4': (-0.2, 8.8)},
            kinds={'X5': 'run'})
    face(p, 'O3', c2 + 0.05, 0.5)
    p.move('O1', t2 + 0.2, [(5.8, 18.6), (5.6, 12.8)], 'sprint', tag='behind the deep defender')
    t3 = r3(c2 + 0.95)
    c3 = p.pass_('O3', 'O1', t3, 'chest', mark='behind')
    p.mark('beat', c3)
    finish_3v2(p, 'O1', 'O2', 'O5', c3, 1, {'X3': (3.8, 12.6), 'X2': (-1.8, 12.6), 'X1': (2.4, 15.8)}, 'X5', 'X4')
    return reg(p)


def c11_slow(pid='e2al26-c11-slow', title='E2AL-026 no numbers: the defense is back, slow down, keep the ball, set the offense'):
    p = setup122pb(pid, title)
    rel, c = first_catch(p)
    p.move('X1', c + 0.25, [(4.0, 23.4)], 'shuffle')
    p.move('O3', c + 0.35, [(1.4, 21.6), (1.5, 19.6)], 'jog')
    p.move('X2', c + 0.45, [(-0.9, 20.2)], 'shuffle', tag='weak wing pinches the middle')
    p.move('O2', rel + 0.4, [(-4.6, 17.0)], 'jog')
    p.move('O5', rel + 0.3, [(-1.0, 10.4)], 'adjust')
    t2 = r3(c + 1.3)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='gap')
    p.press(t2, 'MIDDLE_STAY', 1, over={'X1': (2.2, 21.6), 'X2': (-1.0, 20.2)})
    face(p, 'O3', c2 + 0.05, 0.5)
    p.move('O1', t2 + 0.3, [(5.6, 17.6), (5.2, 12.6)], 'run')
    d0 = r3(c2 + 0.5)
    e = drib(p, 'O3', d0, d0 + 2.6, [(1.0, 15.8), (0.6, 10.8)], 'jog', mark='cross')
    # the defence is back (half-court 1-2-2 / 3-2 zone): no numbers -> no rush, set the half-court offence
    p.zone(d0, 'TOP', kinds={'X2': 'run', 'X3': 'run', 'X4': 'run', 'X5': 'run'}, only=['X2', 'X3', 'X4', 'X5'],
           vmax={'X2': 4.4, 'X3': 4.4, 'X4': 4.0, 'X5': 4.0})
    p.move('X1', d0 + 0.12, [(3.2, 15.2), (0.3, 7.9)], 'run', vmax=4.6, tag='runs back around the ball')
    p.mark('broken', d0)
    p.move('O1', e - 0.6, [(5.4, 6.4)], 'jog', tag='right wing')
    p.move('O2', e - 0.8, [(-5.4, 6.4)], 'jog', tag='left wing')
    p.move('O5', d0 + 0.2, [(-0.8, 6.4), (-3.0, 3.5)], 'jog', tag='post')
    p.move('O4', rel + 1.0, [(1.4, 19.0), (-1.2, 12.6)], 'jog', tag='trails')
    p.mark('halfcourt', e)
    return reg(p, end=r3(e + 1.8))


def p1_game():
    """the game-speed possession: two options (left is open), back and across, middle flash between the lines, diagonal
    pass ahead, 3 v 2, one more pass, layup"""
    p = setup122pb('e2al26-p1', 'E2AL-026 game speed: two options, back and across, middle, diagonal ahead, 3 v 2, layup',
                   deff={'X1': (1.5, 26.9)})
    p.move('O1', 0.2, [(4.8, 23.4)], 'jog', tag='option 1')
    arr = p.move('O2', 0.25, [CATCH_L], 'jog', tag='option 2')
    p.move('X1', 0.35, [(1.9, 26.6)], 'shuffle')
    rel = r3(max(1.6, arr - 0.3))
    c = p.inbound('O4', 'O2', rel, style='chest', step_in=(-1.6, 26.0))
    p.press(rel, 'REVERSE', -1, react={'X1': 0.25}, only=['X1', 'X2', 'X3'], over={'X1': (-3.4, 22.8)})
    p.move('X5', rel + 0.05, [(-0.6, 9.0)], 'run', tag='the new safety drops first')
    p.move('X4', rel + 0.45, [(-2.4, 10.9), (-4.1, 12.6), (-4.8, 15.2)], 'run', tag='up the left line, around O5')
    face(p, 'O2', c + 0.05)
    p.mark('catch', c)
    p.move('O1', rel + 0.4, [(4.9, 22.6)], 'jog', tag='reversal spot')
    p.move('O3', rel + 0.3, [(0.4, 21.8)], 'adjust')
    t2 = r3(c + 0.7)
    c2 = p.pass_('O2', 'O4', t2, 'chest', mark='back')
    p.press(t2, 'BACK', -1, over={'X5': (-0.8, 8.6)})
    t3 = r3(c2 + 0.7)
    c3 = p.pass_('O4', 'O1', t3, 'chest', mark='across')
    p.press(t3, 'CATCH', 1, react={'X1': 0.3, 'X3': 0.3, 'X5': 1.3, 'X4': 0.0}, kinds={'X1': 'run', 'X4': 'sprint'},
            over={'X1': (3.6, 23.6), 'X3': (5.2, 20.4), 'X2': (-1.0, 20.4), 'X5': (4.6, 15.4), 'X4': (-1.8, 8.0)})
    face(p, 'O1', c3 + 0.05, 0.4)
    p.move('O3', c3 - 0.1, [(1.6, 19.2)], 'cut', tag='flash between the lines')
    p.move('O2', t3 + 0.2, [(-4.8, 19.4)], 'run', tag='left lane')
    p.move('O5', t3, [(-4.2, 10.4)], 'jog', tag='left wing, deep')
    t4 = r3(c3 + 0.75)
    c4 = p.pass_('O1', 'O3', t4, 'chest', mark='gap')
    p.press(t4, 'MIDDLE', 1, over={'X2': (-1.0, 19.8), 'X1': (2.6, 21.4), 'X3': (3.8, 19.8), 'X5': (1.8, 14.4), 'X4': (-0.6, 8.6)},
            kinds={'X5': 'run'})
    face(p, 'O3', c4 + 0.05, 0.5)
    p.move('O2', t4 - 0.2, [(-5.2, 16.0), (-5.4, 12.4)], 'sprint', tag='far lane')
    p.move('O1', t4 + 0.3, [(5.6, 18.4), (5.6, 13.6)], 'run', tag='right lane')
    t5 = r3(c4 + 0.85)
    c5 = p.lob('O3', 'O2', t5, arc=3.4, lead=True, mark='diagonal', speed=10.0)
    p.move('X4', t5 + 0.15, [(-2.4, 9.6)], 'run', tag='stops the ball')
    p.move('X5', t5 + 0.1, [(-0.2, 7.2)], 'sprint', tag='basket')
    p.safety = None
    p.mark('beat', c5)
    finish_3v2(p, 'O2', 'O1', 'O5', c5, -1, {'X2': (-2.4, 12.2), 'X1': (3.2, 16.0), 'X3': (3.8, 12.6)}, 'X4', 'X5')
    return reg(p)


# ============================================================================================================ chapter 12
def m2_crowd():
    p = setup122pb('e2al26-m2-crowd', 'E2AL-026 mistake: poor spacing, two players in one space', align='crowd')
    rel, c = first_catch(p)
    p.move('O2', rel + 0.4, [(2.6, 21.4)], 'jog', tag='same space')
    p.move('O3', rel + 0.5, [(2.2, 20.0)], 'jog', tag='same space')
    p.press(rel, 'CATCH', 1, over={'X2': (2.0, 20.8)}, only=['X2'])
    p.move('X2', p.m['X2'].t + 0.1, [(1.3, 21.0)], 'adjust', tag='one defender guards two')
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='crowd', end=r3(c + 2.6))


def m3_outside():
    p = setup122pb('e2al26-m3-outside', 'E2AL-026 mistake: ignoring the middle, everybody outside the press', align='outside')
    rel, c = first_catch(p, spot=(5.4, 24.0))
    p.move('O2', rel + 0.4, [(-5.8, 22.8)], 'adjust')
    d0, e = trap_setup(p, rel, c, ball=(6.1, 18.6), dur=2.2)
    p.trap(r3(e - 0.3), 'O1', 'X1', 'X3', until=e + 1.8)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='outside', end=r3(e + 1.8))


def m4_long():
    """forcing a long pass over the press: the deep defender reads it and intercepts"""
    p = setup122pb('e2al26-m4-long', 'E2AL-026 mistake: forcing the long pass, the deep defender intercepts')
    rel, c = first_catch(p)
    p.move('O3', rel + 0.4, [(0.4, 21.6)], 'adjust')
    p.move('O5', rel + 0.4, [(-1.6, 10.4)], 'adjust', tag='covered')
    t2 = r3(c + 0.9)
    p.move('X4', t2 + 0.1, [(-1.4, 11.6)], 'run', tag='reads it')
    p.steal('O1', 'X4', t2, 'overhead', arc=3.4, fl=1.35)
    p.event('turnover', t2 + 1.4)
    p.safety = None
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='forced-long', end=r3(t2 + 2.6))


def m5_noscan():
    """O3 catches in the gap facing the ball, without a look: he turns into the trap (X5 up, X2 from behind)"""
    p = setup122pb('e2al26-m5-noscan', 'E2AL-026 mistake: receiving without scanning, the trap is already there',
                   off={'O3': (1.4, 20.2)})
    rel, c = first_catch(p)
    ts = r3(c + 0.6)
    p.move('O3', ts, [(2.4, 18.4)], 'cut', tag='no look')
    p.move('O2', rel + 0.4, [(-4.6, 20.4)], 'jog')
    p.move('O5', rel + 0.4, [(-1.2, 10.0)], 'adjust')
    t2 = r3(p.m['O3'].t - 0.1)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='gap')
    p.press(t2, 'MIDDLE', 1, over={'X5': (2.6, 17.2), 'X2': (1.4, 19.0), 'X3': (3.8, 20.2), 'X1': (3.6, 22.6), 'X4': (-0.2, 8.6)},
            kinds={'X5': 'run'}, react={'X5': 0.0, 'X2': 0.0})
    face(p, 'O3', c2 + 0.3, 0.9)                    # turns only after the catch: the help is already there
    p.trap(r3(c2 + 0.5), 'O3', 'X5', 'X2', until=c2 + 2.4)
    p.mark('trapped', c2 + 0.5)
    p.safety = None
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='no-scan', end=r3(c2 + 2.4))


def m6_rush():
    p = setup122pb('e2al26-m6-rush', 'E2AL-026 mistake: rushed contested shot right after breaking the press')
    rel, c = first_catch(p)
    p.move('X1', c + 0.25, [(4.0, 23.4)], 'shuffle')
    p.move('O3', c + 0.35, [(1.4, 21.6), (1.9, 19.2)], 'jog')
    p.move('X2', c + 0.45, [(-0.9, 19.9)], 'shuffle', tag='weak wing pinches the middle')
    p.move('O2', rel + 0.4, [(-4.6, 12.4)], 'run')
    p.move('O5', rel + 0.4, [(1.8, 11.8), (2.8, 9.4)], 'jog')
    t2 = r3(c + 1.3)
    c2 = p.pass_('O1', 'O3', t2, 'chest')
    p.press(t2, 'MIDDLE', 1, over={'X2': (-1.8, 15.4), 'X3': (3.2, 14.6), 'X1': (4.0, 16.4), 'X5': (1.8, 10.6), 'X4': (-0.6, 5.4)},
            kinds={'X1': 'run', 'X2': 'run', 'X3': 'run'}, vmax={'X1': 4.8, 'X2': 4.8, 'X3': 4.8})
    d0 = r3(c2 + 0.35)
    e = drib(p, 'O3', d0, d0 + 1.8, [(0.9, 13.4), (0.5, 9.4)], 'jog')
    p.move('X5', d0 + 0.5, [(0.9, 8.0)], 'run', tag='contest')
    p.safety = None
    p.shot('O3', r3(e + 0.6), make=False, three=True)
    p.ball[-1]['contested'] = True                  # the mistake: a contested shot (test-play: no openness check)
    return reg(p, mistake='rushed-shot')


def build():
    c2_shape()
    c3_align()
    c4_two()
    c4_options()
    c5_swing()
    c6_middle()
    c7_gap()
    c7_diag()
    c8_reverse()
    c9_early()
    c9_trapped()
    c9_dribble()
    c10_read('e2al26-c10-step', 'E2AL-026 back line read 1: a deep defender steps up, pass behind him', 'step')
    c10_read('e2al26-c10-stay', 'E2AL-026 back line read 2: they stay deep, dribble under control, make one commit', 'stay')
    c11_3v2()
    c11_slow()
    p1_game()
    m2_crowd()
    m3_outside()
    m4_long()
    m5_noscan()
    m6_rush()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k.replace('e2al26-', '')} {v['duration']:.1f}s" for k, v in b.items()))
