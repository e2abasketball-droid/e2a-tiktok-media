#!/usr/bin/env python3
"""E2A LEARN 049 - BREAKING THE 1-3-1 THREE-QUARTER COURT PRESS: every play of the lesson (game speed; the edit remaps time).

Built with learn/lib/pb131.py (offence vs the 1-3-1 3/4 press, rules of E2AL-045 learn/lib/press131.py) on the shared
full-court system: fullcourt.py (FIBA full court, throw-in from out of bounds) and pressbreak.py (E2AL-006 offence kit).
The defenders always run the press131 states (SET / PICKUP / STEER / TRAP / BACK / LONG + zone131 after the press); a
lesson's defensive choice is a named state or a logged timing / target override (learnMeta.press).

Numbering: O4 inbounder (trailer after stepping in), O1 right receiver, O2 left receiver, O3 the middle, O5 deep.
X1 front · X2 left wing · X3 middle · X4 right wing · X5 safety (E2AL-045 / zone131 numbering).
Coach frame: offence attacks y = 0, centre line y = 14, throw-in from behind y = 28, sx > 0 = right.

  python3 learn/episodes/E2AL-049/plays.py        -> template/tactical/plays/e2al49-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3  # noqa: E402
from pb131 import setup131pb, first_catch131, drib, face, trap_spots131, press131_spots, S4  # noqa: E402

ALL = {}
TRAP_BALL = (6.1, 16.6)          # where the press wants the dribble: right sideline, just before half court


def reg(p, mistake=None, **meta):
    if mistake:
        p.flags['mistake'] = mistake
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **({'mistake': mistake} if mistake else {}), **meta}
    p.write()
    return p


def to_trap(p, c, ball=TRAP_BALL, side=1, dur=2.4, wing_go=1.1, extra=None, rec=None):
    """after the catch the receiver dribbles up the sideline: STEER (X1 shadows the middle shoulder, X4 waits ahead), the
    support rotates, the ball-side wing steps up `wing_go` s before the end of the dribble (trap on time, never early)"""
    rec = rec or ('O1' if side > 0 else 'O2')
    d0 = r3(c + 0.45)
    bp = (r3(ball[0] * side), ball[1])
    st = p.pos(rec)
    mid = (r3(5.6 * side), r3((ball[1] + st[1]) / 2))
    e = drib(p, rec, d0, d0 + dur, [mid, bp], 'run', mark='sideline')
    p.press131(d0 + 0.1, 'STEER', side)
    sp = trap_spots131(bp, side, extra)
    wing = 'X4' if side > 0 else 'X2'
    p.press131(r3(e - wing_go), 'TRAP', side, spots=sp, react={x: 0.0 for x in sp})
    p.mark('trap_coming', r3(e - wing_go))
    return d0, e


# ============================================================================================================ chapter 1
def c1_recog():
    """the inbound is allowed, the catch is easy; O1 dribbles straight up the sideline without reading: X1 shadows,
    X4 waits ahead at half court, the trap closes before the centre line (also Mistakes #1 and #2)"""
    p = setup131pb('e2al49-c1-recog', 'E2AL-049 the easy first pass, then straight up the sideline into the trap')
    rel, c = first_catch131(p)
    p.mark('allowed', rel)
    p.move('O3', rel + 0.4, [(0.6, 20.4)], 'adjust')
    p.move('O2', rel + 0.5, [(-4.4, 22.6)], 'jog')
    p.move('O5', rel + 0.6, [(-1.8, 10.6)], 'adjust')
    d0, e = to_trap(p, c, dur=2.5)
    p.trap_mark(r3(e - 0.3), 'O1', 1, until=r3(e + 2.4))
    face(p, 'O1', e + 0.2, 2.0, 'X4')
    p.mark('closely', e + 0.3)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='dribble-into-trap', end=r3(e + 2.4))


# ============================================================================================================ chapter 2
def c2_align():
    p = setup131pb('e2al49-c2-align', 'E2AL-049 organization: back support, two receivers high and wide, the middle, one deep')
    p.move('O1', 0.3, [(4.7, 24.4)], 'adjust', tag='high and wide')
    p.move('O2', 0.45, [(-4.7, 24.4)], 'adjust', tag='high and wide')
    p.move('O3', 0.6, [(0.2, 19.4)], 'adjust', tag='behind the front defender')
    p.move('O5', 0.5, [(-2.2, 9.8)], 'adjust', tag='occupies the safety')
    p.move('X5', 0.8, [(-0.4, 8.0)], 'shuffle', tag='safety stays deeper than O5')
    p.pb.update({'inbound': False})
    return reg(p, end=5.0)


# ============================================================================================================ chapter 3
def c3_swing(pid='e2al49-c3-swing', title='E2AL-049 move the first defender: back to the trailer, across, he must run'):
    p = setup131pb(pid, title)
    rel, c = first_catch131(p)
    p.move('O2', rel + 0.3, [(-4.6, 23.6)], 'jog', tag='reversal spot')
    p.move('O3', rel + 0.2, [(0.2, 20.2)], 'adjust')
    p.move('O5', rel + 0.4, [(-1.6, 10.2)], 'adjust')
    t2 = r3(c + 0.8)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    p.press131(t2, 'BACK', 1)
    t3 = r3(c2 + 0.75)
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='across')
    p.press131(t3, 'PICKUP', -1, react={'X1': 0.15}, kinds={'X1': 'sprint'}, over={'X1': (-3.4, 23.2)})
    p.mark('run', t3 + 0.3)
    face(p, 'O2', c3 + 0.05, 0.4)
    d0 = r3(c3 + 0.4)
    e = drib(p, 'O2', d0, d0 + 1.2, [(-3.6, 22.2)], 'jog', mark='attack')
    p.move('O1', t3 + 0.3, [(4.2, 21.4)], 'jog')
    p.move('O3', t3 + 0.2, [(-0.6, 19.8)], 'adjust')
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(e + 0.7))


def c3_drive():
    """controlled dribble at X1 toward the middle: he commits to stop it, the other side opens (skip to O2)"""
    p = setup131pb('e2al49-c3-drive', 'E2AL-049 attack the front defender toward the middle: he commits, the other side opens')
    rel, c = first_catch131(p, over={'X1': (2.4, 23.0)})
    p.move('O2', rel + 0.4, [(-4.6, 23.0)], 'jog', tag='other side')
    p.move('O3', rel + 0.3, [(-0.8, 19.8)], 'adjust')
    p.move('O5', rel + 0.4, [(-1.6, 10.2)], 'adjust')
    d0 = r3(c + 0.45)
    p.move('X1', d0, [(1.8, 22.4)], 'shuffle', tag='commits: stops the drive in front')
    e = drib(p, 'O1', d0, d0 + 1.3, [(3.9, 23.9), (3.1, 23.4)], 'jog', mark='drive')
    p.move('X3', d0 + 0.3, [(0.9, 18.6)], 'shuffle', tag='middle')
    p.mark('commit', d0 + 0.7)
    t2 = r3(e + 0.05)
    c2 = p.pass_('O1', 'O2', t2, 'overhead', arc=2.9, mark='other')
    p.press131(t2, 'PICKUP', -1, react={'X1': 0.2}, over={'X1': (-3.2, 22.6)})
    face(p, 'O2', c2 + 0.05, 0.4)
    p.move('O1', t2 + 0.3, [(4.4, 21.8)], 'jog')
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(c2 + 1.4))


# ============================================================================================================ chapter 4
def c4_seam(pid='e2al49-c4-seam', title='E2AL-049 between the lines: from behind a defender into the seam, scan, catch, face',
            mistake=None):
    """O3 starts hidden straight behind X3 (no lane). Correct: scans, steps up into the right seam (between X4 and X3,
    behind X1), shows the hands, catches over the front defender, pivots and faces the basket.
    Mistake (mistake='behind'): stays behind X3, the pass is intercepted."""
    p = setup131pb(pid, title, off={'O3': (0.9, 15.6)})
    rel, c = first_catch131(p)
    p.move('O2', rel + 0.4, [(-4.6, 22.8)], 'jog')
    p.move('O5', rel + 0.4, [(-2.0, 10.0)], 'adjust')
    p.mark('hidden', c + 0.2)
    if mistake:
        t2 = r3(c + 1.4)
        p.move('X3', t2 + 0.1, [(1.6, 17.6)], 'run', tag='reads it')
        p.steal('O1', 'X3', t2, 'chest')
        p.event('turnover', t2 + 0.8)
        p.safety = None
        p.pb.update({'endsInBackcourt': True})
        return reg(p, mistake=mistake, end=r3(t2 + 2.2))
    face(p, 'O3', c + 0.25, 0.5, 'O1')               # scan: the ball, the defenders around him
    p.mark('scan', c + 0.25)
    ts = r3(c + 0.8)
    arr = p.move('O3', ts, [(2.0, 16.6), (2.5, 18.2), (2.4, 19.6)], 'cut', tag='into the seam')
    p.mark('seam', ts)
    t2 = r3(arr - 0.15)
    p.mark('hands', t2 - 0.3)
    c2 = p.lob('O1', 'O3', t2, arc=2.7, mark='seam_pass', speed=9.0)
    p.move('X3', t2 + 0.15, [(1.8, 17.8)], 'shuffle', tag='steps up: stops the ball in front')
    p.move('X1', t2 + 0.2, [(3.3, 21.4)], 'run', tag='turns and chases')
    face(p, 'O3', c2 + 0.05, 0.6)
    p.mark('face', c2 + 0.4)
    p.move('O1', t2 + 0.3, [(5.8, 20.6), (6.0, 15.6)], 'run', tag='up the line')
    p.move('O2', t2 + 0.2, [(-4.8, 18.6)], 'run', tag='weak side')
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(c2 + 1.6))


# ============================================================================================================ chapter 5
def c5_early():
    """O1 dribbles up the line, the trap is coming: pass early to O3, the central support (before the trap closes)"""
    p = setup131pb('e2al49-c5-early', 'E2AL-049 sideline: pass early to the central support before the trap closes')
    rel, c = first_catch131(p)
    p.move('O2', rel + 0.4, [(-4.6, 21.6)], 'jog')
    p.move('O5', rel + 0.4, [(-1.6, 10.2)], 'adjust')
    d0 = r3(c + 0.45)
    e = drib(p, 'O1', d0, d0 + 1.2, [(5.6, 22.8), (5.8, 21.2)], 'run', mark='sideline')
    p.press131(d0 + 0.1, 'STEER', 1)
    p.mark('trap_coming', d0 + 0.6)
    p.move('O3', d0 + 0.1, [(2.8, 18.6)], 'cut', tag='central support')
    t2 = r3(e + 0.05)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='early')
    p.move('X3', t2 + 0.15, [(1.9, 17.0)], 'shuffle', tag='steps up in front')
    p.move('X1', t2 + 0.2, [(3.6, 20.8)], 'run', tag='chases')
    face(p, 'O3', c2 + 0.05, 0.5)
    p.move('O1', t2 + 0.3, [(6.0, 16.2)], 'run', tag='up the line')
    t3 = r3(c2 + 1.0)
    c3 = p.pass_('O3', 'O2', t3, 'chest', mark='weak')
    p.press131(t3, 'PICKUP', -1, only=['X2', 'X3', 'X5'], over={'X2': (-4.0, 18.6), 'X3': (-0.8, 17.6), 'X5': (-1.4, 8.6)})
    face(p, 'O2', c3 + 0.05, 0.4)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(c3 + 1.2))


def c5_back():
    """trap coming: retreat dribble (change of direction under control), pass back to the trailer, reverse"""
    p = setup131pb('e2al49-c5-back', 'E2AL-049 keep a pass back: retreat dribble, back to the trailer, reverse the ball')
    rel, c = first_catch131(p)
    p.move('O2', rel + 0.4, [(-4.6, 23.2)], 'jog', tag='reversal spot')
    p.move('O3', rel + 0.4, [(-0.4, 20.0)], 'adjust')
    p.move('O5', rel + 0.4, [(-1.6, 10.2)], 'adjust')
    d0 = r3(c + 0.45)
    e = drib(p, 'O1', d0, d0 + 1.0, [(5.6, 22.4)], 'run', mark='sideline')
    p.press131(d0 + 0.1, 'STEER', 1)
    p.mark('trap_coming', d0 + 0.5)
    e2 = drib(p, 'O1', e + 0.02, e + 0.9, [(5.0, 23.6)], 'jog', mark='retreat')    # change of direction, back
    for h in p.ball:                       # crossover at the change of direction: the hand away from X1
        if h.get('dribble') and h['player'] == 'O1':
            h['handSet'] = True
    p.ball[-1]['hand'] = -1                # retreat dribble: left hand -> merged into one live dribble with a crossover
    p.move('O4', p.m['O4'].t + 0.05, [(2.0, 24.0)], 'jog', tag='back support')
    t2 = r3(e2 + 0.05)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back', fl=0.38)
    p.press131(t2, 'BACK', 1, react={'X3': 0.0})
    t3 = r3(c2 + 0.7)
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='across')
    p.press131(t3, 'PICKUP', -1, react={'X1': 0.15}, kinds={'X1': 'sprint'}, over={'X1': (-3.2, 22.4)})
    face(p, 'O2', c3 + 0.05, 0.4)
    p.mark('reversed', c3)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(c3 + 1.2))


# ============================================================================================================ chapter 6
def c6_weak(pid='e2al49-c6-weak', title='E2AL-049 the weak side: back, across, attack forward right away'):
    p = setup131pb(pid, title)
    rel, c = first_catch131(p)
    p.move('O2', rel + 0.4, [(-4.6, 23.0)], 'jog', tag='weak side')
    p.move('O3', rel + 0.4, [(0.0, 20.0)], 'adjust')
    p.move('O5', rel + 0.4, [(-2.4, 10.4)], 'adjust')
    d0 = r3(c + 0.45)
    e = drib(p, 'O1', d0, d0 + 1.0, [(5.6, 22.6)], 'run', mark='sideline')
    p.press131(d0 + 0.1, 'STEER', 1)
    p.mark('shift', d0 + 0.5)
    p.move('O4', p.m['O4'].t + 0.05, [(2.0, 24.0)], 'jog', tag='trailer')
    t2 = r3(e + 0.05)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    p.press131(t2, 'BACK', 1, react={'X3': 0.0})
    t3 = r3(c2 + 0.65)
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='across')
    p.press131(t3, 'PICKUP', -1, react={'X1': 0.15, 'X2': 0.1}, kinds={'X1': 'sprint'},
               over={'X1': (-3.0, 22.0), 'X2': (-4.4, 17.2), 'X3': (-1.0, 17.0), 'X4': (2.2, 13.2), 'X5': (-1.4, 8.4)})
    face(p, 'O2', c3 + 0.05, 0.3)
    d1 = r3(c3 + 0.25)
    e2 = drib(p, 'O2', d1, d1 + 1.4, [(-5.4, 20.6), (-5.4, 18.8)], 'run', mark='attack')
    p.move('O5', d1, [(-5.8, 12.0)], 'cut', tag='up the left line')
    p.move('O3', t3 + 0.3, [(-1.6, 16.0)], 'cut', tag='middle')
    p.move('O1', t3 + 0.3, [(4.4, 18.8)], 'jog')
    c4 = p.pass_('O2', 'O5', r3(e2 + 0.05), 'chest', mark='ahead')
    p.move('X2', e2 - 0.4, [(-5.0, 14.4)], 'run', tag='late')
    p.mark('beat', c4)
    face(p, 'O5', c4 + 0.05, 0.4)
    p.move('X5', c4 - 0.3, [(-3.2, 8.4)], 'run', tag='stops the ball in front')
    return reg(p, end=r3(c4 + 1.2))


def c6_diag(pid='e2al49-c6-diag', title='E2AL-049 diagonal pass: only when the lane is clear', read='clear'):
    """O1 up the right line (STEER). read 'clear': X3 shaded to the ball, the diagonal to O2 in the far lane is clear ->
    lob ahead. read 'closed': X3 can step into it -> one more pass (O3 in the middle, then O2).
    read 'forced' (mistake): the diagonal is thrown anyway, X3 intercepts."""
    p = setup131pb(pid, title)
    rel, c = first_catch131(p)
    p.move('O3', rel + 0.4, [(0.6, 20.6)], 'adjust')
    p.move('O5', rel + 0.4, [(-1.8, 10.4)], 'adjust', tag='holds the safety')
    d0 = r3(c + 0.4)
    e = drib(p, 'O1', d0, d0 + 1.6, [(5.6, 22.4), (5.8, 19.8)], 'run', mark='up')
    x3 = (2.4, 16.6) if read == 'clear' else (0.4, 17.4)
    p.press131(d0 + 0.1, 'STEER', 1, over={'X3': x3, 'X2': (-2.2, 13.2)})
    p.mark('shift', d0 + 0.8)
    p.move('O2', d0 - 0.2, [(-4.8, 20.2), (-5.4, 15.2)], 'run', tag='far lane')
    t2 = r3(e + 0.05)
    if read == 'clear':
        c2 = p.lob('O1', 'O2', t2, arc=3.5, lead=True, mark='diagonal', speed=10.0)   # V2 C-049-1: arc 3.1 -> 3.5 (the SYS-2 cap made 3.1 a 14.5 m/s ball)
        p.press131(t2, 'LONG', 1, only=['X2', 'X5', 'X3', 'X1'], over={'X2': (-4.2, 12.8), 'X5': (-2.4, 7.6), 'X3': (-0.6, 13.8), 'X1': (2.6, 17.6)})
        p.safety = None
        face(p, 'O2', c2 + 0.05, 0.4)
        d1 = r3(c2 + 0.3)
        e2 = drib(p, 'O2', d1, d1 + 1.2, [(-5.2, 11.4)], 'run', mark='attack')
        p.mark('beat', e2)
        return reg(p, end=r3(e2 + 0.8))
    if read == 'forced':
        p.move('X3', t2 - 0.4, [(-1.6, 16.4)], 'run', tag='steps into the lane')
        p.steal('O1', 'X3', t2, 'overhead', arc=2.8, fl=0.85)
        p.event('turnover', t2 + 1.0)
        p.safety = None
        p.pb.update({'endsInBackcourt': True})
        return reg(p, mistake='forced-diagonal', end=r3(t2 + 2.2))
    # closed: one more pass
    p.mark('closed', t2 - 0.3)
    p.move('O3', d0 + 0.6, [(2.8, 17.8)], 'cut', tag='middle')
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='onemore')
    p.move('X3', t2 + 0.15, [(2.4, 16.4)], 'shuffle', tag='steps up to the ball')
    p.move('X1', t2 + 0.2, [(3.6, 21.0)], 'run')
    face(p, 'O3', c2 + 0.05, 0.5)
    t3 = r3(c2 + 0.9)
    c3 = p.pass_('O3', 'O2', t3, 'chest', mark='weak')
    p.move('X2', t3 + 0.1, [(-4.4, 13.2)], 'run', tag='late')
    p.move('X5', t3 + 0.2, [(-1.8, 8.0)], 'shuffle')
    face(p, 'O2', c3 + 0.05, 0.4)
    p.mark('beat', c3)
    return reg(p, end=r3(c3 + 1.2))


# ============================================================================================================ chapter 7
def c7_trapped(pid='e2al49-c7-trapped', title='E2AL-049 escaping a completed trap: pivot, ball high, three windows, over to the middle',
               passive=False):
    p = setup131pb(pid, title)
    rel, c = first_catch131(p)
    p.move('O3', rel + 0.4, [(0.4, 20.6)], 'adjust')
    p.move('O2', rel + 0.4, [(-4.6, 22.0)], 'jog')
    p.move('O5', rel + 0.4, [(-1.8, 10.4)], 'adjust')
    d0, e = to_trap(p, c, dur=2.4, extra={'X3': (2.0, 15.2)})
    p.trap_mark(r3(e - 0.3), 'O1', 1, until=r3(e + 3.0))
    p.mark('closed', e)
    if passive:
        face(p, 'O1', e + 0.2, 2.0, 'O3')
        p.mark('frozen', e + 0.6)
        t2 = r3(e + 2.2)
        p.move('X3', t2 - 0.5, [(2.6, 17.4)], 'run', tag='reads it')
        p.steal('O1', 'X3', t2, 'overhead', arc=2.6, fl=0.5, over_trap=['X1', 'X4'])
        p.event('turnover', t2 + 1.0)
        p.safety = None
        p.pb.update({'endsInBackcourt': True})
        return reg(p, mistake='passive', end=r3(t2 + 2.2))
    # three windows: behind (O4), middle (O3), up the sideline (O5 comes, X5 takes it away)
    p.move('O4', max(p.m['O4'].t + 0.05, e - 0.6), [(4.0, 20.8)], 'jog', tag='window behind')
    p.move('O3', e - 0.4, [(2.0, 18.9)], 'cut', tag='window middle')
    p.move('O5', e - 1.6, [(0.4, 11.6), (4.4, 12.2)], 'run', tag='window up the line')
    p.move('O2', e - 0.2, [(-4.8, 19.0)], 'run', tag='weak side, deeper')
    p.mark('windows', e + 0.3)
    face(p, 'O1', e + 0.3, 0.6, 'O3')          # pivot to open the angle
    p.mark('pivot', e + 0.3)
    t2 = r3(e + 1.2)
    c2 = p.lob('O1', 'O3', t2, arc=2.9, over_trap=['X1', 'X4'], mark='over')
    p.move('X3', t2 + 0.15, [(1.6, 16.8)], 'shuffle', tag='steps up in front')
    p.move('X1', t2 + 0.2, [(3.4, 19.6)], 'run', tag='chases')
    p.move('X4', t2 + 0.25, [(4.6, 14.6)], 'run', tag='drops')
    face(p, 'O3', c2 + 0.05, 0.6)
    p.move('O2', c2 - 0.3, [(-5.2, 13.6)], 'sprint', tag='left lane')
    t3 = r3(c2 + 1.0)
    c3 = p.pass_('O3', 'O2', t3, 'chest', mark='forward')
    p.move('X2', t3 + 0.1, [(-3.4, 10.6)], 'run', tag='stops the ball')
    face(p, 'O2', c3 + 0.05, 0.4)
    p.mark('beat', c3)
    return reg(p, end=r3(c3 + 1.2))


# ============================================================================================================ chapter 8
def finish_3v2(p, b, w, cu, t_catch, s, chasers, stop, safe, cu_spot=None):
    """ball handler b (behind the middle line, side s) attacks: 3 v 2 (b, far wing w, cu in the corner vs `stop` and the
    safety) -> pass to the far wing, the safety commits -> 2 v 1, b cuts, bounce pass, layup. Chasers sprint back."""
    d0 = r3(t_catch + 0.3)
    e = drib(p, b, d0, d0 + 1.6, [(3.4 * s, 8.4)], 'run', mark='attack')
    p.move(stop, d0 + 0.1, [(2.2 * s, 7.0)], 'run', tag='stops the ball (in front)')
    p.move(safe, d0 + 0.2, [(0.6 * s, 4.8)], 'shuffle', tag='basket')
    p.move(w, d0 - 0.4, [(-5.15 * s, 6.4)], 'run', tag='far lane, width (behind the arc)')
    p.move(cu, d0 - 0.2, [cu_spot or (6.2 * s, 1.8)], 'run', tag='corner, width' if not cu_spot else 'trails, open')
    for x, tgt in chasers.items():
        p.move(x, d0 + 0.1, [tgt], 'sprint', tag='chases back')
    p.claim(type='advantage', t=r3(e), off=3, **{'def': 2})
    # V2: the SYS-2 cap shortened this chest flight by ~0.06 s; released 0.06 s later so the catch keeps the V1 time
    c2 = p.pass_(b, w, r3(e + 0.16), 'chest', mark='three_two')
    p.move(safe, c2 - 0.35, [(-2.6 * s, 5.8)], 'run', tag='commits')
    p.claim(type='advantage', t=r3(c2 + 0.05), off=2, **{'def': 1})
    d1 = r3(c2 + 0.25)
    p.move(b, d1 - 0.1, [(1.0 * s, 5.6), (0.45 * s, 3.2)], 'cut', tag='cuts to the rim')
    p.move(stop, d1, [(3.4 * s, 5.4)], 'run', tag='trails, outside')
    e2 = drib(p, w, d1, d1 + 0.8, [(-3.4 * s, 5.2)], 'run', mark='commit')
    c3 = p.pass_(w, b, r3(e2 + 0.05), 'bounce', mark='two_one')
    p.layup(b, c3, finish=(0.45 * s, 1.45))
    return c3


def c8_numbers(pid='e2al49-c8-numbers', title='E2AL-049 behind the middle line: catch in the middle, face up, forward, 3 v 2, 2 v 1, layup'):
    p = setup131pb(pid, title)
    rel, c = first_catch131(p)
    p.move('O2', rel + 0.4, [(-4.6, 21.6)], 'jog')
    p.move('O5', rel + 0.4, [(-2.0, 10.4)], 'adjust')
    d0 = r3(c + 0.45)
    e = drib(p, 'O1', d0, d0 + 1.3, [(5.6, 22.4), (5.8, 20.6)], 'run', mark='sideline')
    p.press131(d0 + 0.1, 'STEER', 1)
    p.move('O3', d0 + 0.3, [(2.6, 18.4)], 'cut', tag='seam')
    t2 = r3(e + 0.05)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='middle')
    p.move('X3', t2 + 0.15, [(1.9, 16.6)], 'shuffle', tag='steps up in front')
    p.move('X1', t2 + 0.2, [(3.9, 20.2)], 'run', tag='chases')
    p.move('X4', t2 + 0.2, [(4.4, 15.4)], 'run')
    face(p, 'O3', c2 + 0.05, 0.5)
    p.mark('face', c2 + 0.3)
    arr = p.move('O2', t2 - 0.3, [(-5.0, 17.0), (-5.2, 12.0)], 'sprint', tag='left lane')
    p.move('O5', t2 + 0.3, [(-5.6, 6.0)], 'jog', tag='wide: clears the lane')
    p.move('O1', t2 + 0.25, [(6.1, 16.0), (5.0, 9.6)], 'sprint', tag='right lane')
    t3 = r3(max(c2 + 0.95, arr - 0.55))
    # V2: the SYS-2 cap shortens this chest flight by 0.22 s; O3 releases 0.22 s later so the catch (and the whole 3 v 2
    # finish, the defenders' drops) keep the V1 timing
    c3 = p.pass_('O3', 'O2', r3(t3 + 0.22), 'chest', mark='forward')
    p.mark('behind', c3)
    p.mark('beat', c3)
    p.move('X2', t3, [(-2.6, 9.8)], 'run')
    p.move('X5', t3 + 0.3, [(0.4, 6.4)], 'run', tag='drops: basket first')
    finish_3v2(p, 'O2', 'O1', 'O5', c3, -1, {'X1': (2.8, 14.6), 'X3': (0.6, 12.4), 'X4': (3.4, 11.0)}, 'X2', 'X5')
    return reg(p)


# ============================================================================================================ chapter 9
def c9_entry(pid='e2al49-c9-entry', title='E2AL-049 half-court entry: cross under control, no numbers, set up the offense'):
    p = setup131pb(pid, title)
    rel, c = first_catch131(p)
    p.move('O2', rel + 0.4, [(-4.6, 22.6)], 'jog')
    p.move('O3', rel + 0.4, [(0.0, 20.2)], 'adjust')
    p.move('O5', rel + 0.4, [(-2.0, 10.4)], 'adjust')
    t2 = r3(c + 0.8)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    p.press131(t2, 'BACK', 1)
    t3 = r3(c2 + 0.7)
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='across')
    p.press131(t3, 'PICKUP', -1, react={'X1': 0.15}, kinds={'X1': 'sprint'}, over={'X1': (-3.2, 22.0), 'X2': (-4.6, 17.0)})
    face(p, 'O2', c3 + 0.05, 0.4)
    d0 = r3(c3 + 0.4)
    e = drib(p, 'O2', d0, d0 + 3.2, [(-3.4, 19.8), (-2.2, 15.4), (-2.0, 12.2)], 'jog', mark='cross')
    p.mark('centre', d0 + 2.5)
    # the press is over: the five slide into the half-court 1-3-1 zone (basket first)
    p.zone131(d0 + 0.3, 'TOP', kinds={x: 'run' for x in ['X2', 'X3', 'X4', 'X5']}, only=['X2', 'X3', 'X4', 'X5'],
              vmax={'X2': 4.4, 'X3': 4.4, 'X4': 4.4, 'X5': 4.0})
    p.move('X1', d0 + 0.4, [(-1.6, 16.4), (-1.0, 9.6)], 'run', vmax=4.6, tag='runs back in front of the ball')
    p.mark('broken', d0 + 0.3)
    p.safety = None
    p.move('O1', d0 + 0.2, [(4.6, 17.6), (5.4, 6.6)], 'jog', tag='right wing')
    p.move('O3', d0 + 0.3, [(-0.8, 16.0), (1.6, 8.4)], 'jog', tag='right slot')
    p.move('O5', d0 + 0.6, [(-5.4, 6.4)], 'jog', tag='left wing')
    p.move('O4', d0 + 0.2, [(0.8, 20.0), (0.4, 12.6)], 'jog', tag='trails to the top')
    p.mark('halfcourt', e)
    face(p, 'O2', e + 0.05, 0.6)
    return reg(p, end=r3(e + 1.8))


# ============================================================================================================ mistakes
def m_outside():
    p = setup131pb('e2al49-m-outside', 'E2AL-049 mistake: nobody in the middle, everybody outside the press', align='outside')
    rel, c = first_catch131(p, spot=(5.0, 24.6))
    p.move('O2', rel + 0.4, [(-5.6, 23.4)], 'adjust')
    d0, e = to_trap(p, c, dur=2.3)
    p.trap_mark(r3(e - 0.3), 'O1', 1, until=r3(e + 1.8))
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='no-middle', end=r3(e + 1.8))


def m_long():
    """forcing the long pass over the top: the safety reads it and intercepts"""
    p = setup131pb('e2al49-m-long', 'E2AL-049 mistake: ignoring the safety, the long pass over the top is his steal')
    rel, c = first_catch131(p)
    p.move('O3', rel + 0.4, [(0.4, 20.4)], 'adjust')
    p.move('O5', rel + 0.4, [(-1.4, 10.6)], 'adjust', tag='covered')
    t2 = r3(c + 0.9)
    p.move('X5', t2 + 0.1, [(-1.2, 11.8)], 'run', tag='reads it')
    p.steal('O1', 'X5', t2, 'overhead', arc=3.85, fl=1.3)   # V2 C-049-1: V1 arc 3.6 fl 1.4 peaked 4.02 m; with the SYS-2 cap arc 3.2 (audit) made a 16.9 m/s ball; 3.85 = slower ball, apex < 4.0
    p.event('turnover', t2 + 1.5)
    p.safety = None
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='forced-long', end=r3(t2 + 2.6))


def m_rush():
    p = setup131pb('e2al49-m-rush', 'E2AL-049 mistake: rushed contested shot right after breaking the press')
    rel, c = first_catch131(p)
    p.move('O2', rel + 0.4, [(-4.6, 21.6)], 'jog')
    p.move('O5', rel + 0.4, [(-2.0, 10.4)], 'adjust')
    d0 = r3(c + 0.45)
    e = drib(p, 'O1', d0, d0 + 1.3, [(5.6, 22.4), (5.8, 20.6)], 'run', mark='sideline')
    p.press131(d0 + 0.1, 'STEER', 1)
    p.move('O3', d0 + 0.3, [(2.2, 18.6)], 'cut', tag='seam')
    t2 = r3(e + 0.05)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='middle')
    p.press131(t2, 'LONG', 1, kinds={'X1': 'run', 'X2': 'run', 'X3': 'run', 'X4': 'run'}, vmax={'X1': 4.8, 'X2': 4.8, 'X3': 4.8, 'X4': 4.8},
               over={'X1': (3.6, 12.4), 'X2': (-3.6, 8.6), 'X3': (0.8, 10.6), 'X4': (3.6, 9.6), 'X5': (0.6, 5.6)})
    p.mark('broken', t2)
    p.safety = None
    face(p, 'O3', c2 + 0.05, 0.4)
    d1 = r3(c2 + 0.35)
    e2 = drib(p, 'O3', d1, d1 + 1.9, [(2.0, 14.0), (1.2, 9.6)], 'jog')
    p.move('X3', d1 + 0.6, [(1.0, 8.1)], 'run', tag='contest')
    p.shot('O3', r3(e2 + 0.6), make=False, three=True)
    p.ball[-1]['contested'] = True
    return reg(p, mistake='rushed-shot')


# ============================================================================================================ chapter 11
def p1_game():
    """possession 1: the swing moves X1 (back, across), O3 catches in the seam behind him, faces up, passes forward to O5
    up the left line: 3 v 2 (O5, O1 in the far lane, O3 trailing), one more pass, 2 v 1, layup"""
    p = setup131pb('e2al49-p1', 'E2AL-049 possession 1: swing, seam catch, face up, forward, 3 v 2, layup')
    rel, c = first_catch131(p)
    p.move('O2', rel + 0.3, [(-4.6, 23.6)], 'jog', tag='reversal spot')
    p.move('O3', rel + 0.2, [(0.2, 20.2)], 'adjust')
    p.move('O5', rel + 0.4, [(-2.4, 10.6)], 'adjust')
    t2 = r3(c + 0.75)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    p.press131(t2, 'BACK', 1, react={'X3': 0.0})
    t3 = r3(c2 + 0.7)
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='across')
    p.press131(t3, 'PICKUP', -1, react={'X1': 0.15}, kinds={'X1': 'sprint'}, over={'X1': (-3.4, 23.0)})
    face(p, 'O2', c3 + 0.05, 0.4)
    arr = p.move('O3', c3 - 0.2, [(-2.4, 19.8)], 'cut', tag='left seam')
    p.move('O1', t3 + 0.3, [(4.6, 19.6)], 'run', tag='right lane')
    t4 = r3(max(c3 + 0.75, arr - 0.1))
    c4 = p.pass_('O2', 'O3', t4, 'chest', mark='seam')
    p.move('X3', t4 + 0.15, [(-1.6, 17.6)], 'shuffle', tag='steps up in front')
    p.move('X1', t4 + 0.2, [(-2.8, 21.6)], 'run', tag='chases')
    face(p, 'O3', c4 + 0.05, 0.5)
    p.move('O1', t4 + 0.2, [(5.4, 14.0), (4.8, 8.6)], 'sprint', tag='right lane')
    a5 = p.move('O5', t4 + 0.1, [(-5.4, 12.8)], 'run', tag='up the left line')
    t5 = r3(max(c4 + 0.9, a5 - 0.5))
    c5 = p.pass_('O3', 'O5', t5, 'chest', mark='forward')
    p.move('X2', t5 + 0.1, [(-2.4, 9.4)], 'run')
    p.move('O3', t5 + 0.3, [(0.2, 18.4), (1.8, 8.6)], 'sprint', tag='trails')
    p.mark('beat', c5)
    finish_3v2(p, 'O5', 'O1', 'O3', c5, -1, {'X1': (-1.8, 14.4), 'X3': (-0.6, 12.6), 'X4': (2.8, 11.4)}, 'X2', 'X5',
               cu_spot=(0.6, 6.6))
    return reg(p)


def p2_game():
    """possession 2: the trap is coming; back before it closes, across to the weak side, the press arrives late, the
    offense crosses half court under control and sets up"""
    p = setup131pb('e2al49-p2', 'E2AL-049 possession 2: back before the trap, across, the press is late, cross under control')
    rel, c = first_catch131(p)
    p.move('O2', rel + 0.4, [(-4.6, 23.0)], 'jog', tag='weak side')
    p.move('O3', rel + 0.4, [(0.0, 20.0)], 'adjust')
    p.move('O5', rel + 0.4, [(-2.2, 10.4)], 'adjust')
    d0 = r3(c + 0.45)
    e = drib(p, 'O1', d0, d0 + 1.3, [(5.6, 22.4), (5.8, 21.0)], 'run', mark='sideline')
    p.press131(d0 + 0.1, 'STEER', 1)
    p.mark('trap_coming', d0 + 0.7)
    p.move('O4', p.m['O4'].t + 0.05, [(2.8, 23.8)], 'jog', tag='back support')
    t2 = r3(e + 0.05)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    p.press131(t2, 'BACK', 1)
    t3 = r3(c2 + 0.55)
    p.move('O2', t3 - 0.5, [(-4.4, 21.4)], 'jog', tag='comes forward')
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='across')
    p.press131(t3, 'PICKUP', -1, react={'X1': 0.15, 'X2': 0.15}, kinds={'X1': 'sprint'},
               over={'X1': (-3.0, 21.6), 'X2': (-4.6, 16.8), 'X3': (-1.0, 17.0), 'X4': (2.2, 13.2), 'X5': (-1.4, 8.4)})
    face(p, 'O2', c3 + 0.05, 0.3)
    p.mark('late', c3 + 0.4)
    d1 = r3(c3 + 0.15)
    e2 = drib(p, 'O2', d1, d1 + 2.3, [(-3.4, 18.8), (-2.6, 15.6), (-2.4, 12.0)], 'jog', mark='cross')
    p.zone131(d1 + 0.6, 'TOP', kinds={x: 'run' for x in ['X2', 'X3', 'X4', 'X5']}, only=['X2', 'X3', 'X4', 'X5'],
              vmax={'X2': 4.4, 'X3': 4.4, 'X4': 4.4, 'X5': 4.0})
    p.move('X1', d1 + 0.6, [(-1.6, 15.6), (-0.8, 9.6)], 'run', vmax=4.6, tag='back in front of the ball')
    p.mark('broken', d1 + 0.6)
    p.safety = None
    p.move('O3', d1 + 0.4, [(1.8, 16.4), (2.8, 8.4)], 'jog', tag='right slot')
    p.move('O1', t3 + 0.4, [(4.8, 17.0), (5.4, 6.6)], 'jog', tag='right wing')
    p.move('O5', d1 + 0.4, [(-5.4, 6.6)], 'jog', tag='left wing')
    p.move('O4', d1 + 1.0, [(0.6, 19.6), (0.6, 12.6)], 'jog', tag='trails to the top')
    p.mark('halfcourt', e2)
    face(p, 'O2', e2 + 0.05, 0.6)
    return reg(p, end=r3(e2 + 1.6))


def p3_game():
    """possession 3: the trap closes; pivot, ball high, three windows; over to the middle, forward; no numbers -> set up"""
    p = setup131pb('e2al49-p3', 'E2AL-049 possession 3: trap closes, three windows, over to the middle, forward, no numbers, set up')
    rel, c = first_catch131(p)
    p.move('O3', rel + 0.4, [(0.4, 20.6)], 'adjust')
    p.move('O2', rel + 0.4, [(-4.6, 22.0)], 'jog')
    p.move('O5', rel + 0.4, [(-1.8, 10.4)], 'adjust')
    d0, e = to_trap(p, c, dur=2.4, extra={'X3': (2.0, 15.2)})
    p.trap_mark(r3(e - 0.3), 'O1', 1, until=r3(e + 3.0))
    p.mark('closed', e)
    p.move('O4', max(p.m['O4'].t + 0.05, e - 0.6), [(4.0, 20.8)], 'jog', tag='window behind')
    p.move('O3', e - 0.4, [(2.0, 18.9)], 'cut', tag='window middle')
    p.move('O5', e - 1.6, [(0.4, 11.6), (4.4, 12.2)], 'run', tag='window up the line')
    p.move('O2', e - 0.2, [(-4.8, 19.0)], 'run')
    face(p, 'O1', e + 0.3, 0.6, 'O3')
    p.mark('pivot', e + 0.3)
    t2 = r3(e + 1.2)
    c2 = p.lob('O1', 'O3', t2, arc=2.9, over_trap=['X1', 'X4'], mark='over')
    p.move('X3', t2 + 0.15, [(1.6, 16.8)], 'shuffle', tag='steps up in front')
    p.move('X1', t2 + 0.2, [(3.4, 19.6)], 'run', tag='chases')
    p.move('X4', t2 + 0.25, [(4.6, 14.6)], 'run', tag='drops')
    face(p, 'O3', c2 + 0.05, 0.6)
    p.move('O2', c2 - 0.3, [(-5.2, 13.2)], 'run', tag='left lane')
    t3 = r3(c2 + 1.0)
    c3 = p.pass_('O3', 'O2', t3, 'chest', mark='forward')
    face(p, 'O2', c3 + 0.05, 0.4)
    # the defense is back: no numbers -> slow down, keep the ball, set up (half-court 1-3-1)
    p.zone131(t3 + 0.2, 'L_WING', kinds={x: 'run' for x in ['X1', 'X2', 'X3', 'X4', 'X5']},
              vmax={'X1': 4.6, 'X2': 4.4, 'X3': 4.4, 'X4': 4.4, 'X5': 4.0})
    p.mark('broken', t3 + 0.2)
    p.safety = None
    d1 = r3(c3 + 0.35)
    e2 = drib(p, 'O2', d1, d1 + 2.2, [(-5.2, 11.6), (-5.0, 8.4)], 'jog', mark='cross')
    p.move('O3', t3 + 0.3, [(0.4, 14.4), (0.2, 9.0)], 'jog', tag='top')
    p.move('O5', t3 + 0.1, [(6.95, 1.45)], 'jog', tag='right corner, behind the 3-pt line')
    p.move('O1', t3 + 0.5, [(5.6, 12.0), (5.4, 6.8)], 'jog', tag='right wing')
    p.move('O4', t3 + 0.4, [(3.6, 15.0), (2.6, 3.2)], 'jog', tag='post')
    p.mark('halfcourt', e2)
    p.mark('setup', e2 + 0.3)
    face(p, 'O2', e2 + 0.05, 0.6)
    return reg(p, end=r3(e2 + 1.6))


def build():
    c1_recog()
    c2_align()
    c3_swing()
    c3_drive()
    c4_seam()
    c4_seam('e2al49-m-behind', 'E2AL-049 mistake: standing straight behind the middle defender, the pass is intercepted', mistake='behind')
    c5_early()
    c5_back()
    c6_weak()
    c6_diag()
    c6_diag('e2al49-c6-onemore', 'E2AL-049 the middle defender can step in: one more pass', read='closed')
    c6_diag('e2al49-m-diag', 'E2AL-049 mistake: forcing the diagonal pass, the middle defender intercepts', read='forced')
    c7_trapped()
    c7_trapped('e2al49-m-passive', 'E2AL-049 mistake: passive teammates, no window, the pass out is intercepted', passive=True)
    c8_numbers()
    c9_entry()
    m_outside()
    m_long()
    m_rush()
    p1_game()
    p2_game()
    p3_game()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k.replace('e2al49-', '')} {v['duration']:.1f}s" for k, v in b.items()))
