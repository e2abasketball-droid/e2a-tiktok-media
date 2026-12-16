#!/usr/bin/env python3
"""E2A LEARN 005 - THE 1-2-1-1 DIAMOND PRESS: every play of the lesson (game speed; the edit remaps time).

Built with learn/lib/press.py (ONE rule set: SET / CORNER / BACK / SIDE / MIDDLE / SKIP / LONG / BROKEN) on
learn/lib/fullcourt.py + playkit.py. Offense O1-O5 (O4 inbounds after the made basket, O1 / O2 first receivers, O3 middle,
O5 deep outlet); defense X1-X5 = D1-D5. Inbound from the RIGHT of the basket (side +1) unless stated.
Teaching mistakes are flagged (learnMeta.flags.mistake) so the press validator reports them instead of failing them.

  python3 learn/episodes/E2AL-005/plays.py        -> template/tactical/plays/e2al5-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3  # noqa: E402
from press import setup, press_spots, hold_all  # noqa: E402

ALL = {}
BALL_CORNER = (5.7, 25.3)


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'flags': p.flags, **meta}
    p.write()
    return p


def deny_at(att, ball, d=1.0, inside=0.0):
    """V5 (owner Error 01, 16 Dec): a deny spot ON the passing lane ball -> attacker, d metres from the attacker (ball
    side), pushed `inside` metres toward the middle of the floor (sx -> 0). Close enough to touch the catch, still in
    a stance that sees the ball: the help-and-deny spot of the two non-trapping wings of the diamond (D3 / D4)."""
    import math
    ux, uy = ball[0] - att[0], ball[1] - att[1]
    L = math.hypot(ux, uy) or 1.0
    x, y = att[0] + d * ux / L, att[1] + d * uy / L
    return (round(x - math.copysign(inside, att[0]) if abs(att[0]) > inside else x, 3), round(y, 3))


def tight_corner(o3, o2, ball=BALL_CORNER):
    """V5 (Error 01): D4 denies the pass up the line (0.9 m off O3, ball side, a touch inside), D3 denies the middle
    receiver (1.05 m off O2 on the lane). When nobody is in the middle (O2 spotted up on the weak sideline: the skip),
    D3 stays in the middle lane but shades to the skip side, under the skip lane."""
    t = {'X4': deny_at(o3, ball, 0.9, 0.2)}
    t['X3'] = deny_at(o2, ball, 1.05) if o2[0] > -3.0 else (-2.3, 21.9)
    return t


def mv(p, x, t, pts, kind, **kw):
    """move that never starts before the player's previous move ended"""
    return p.move(x, max(t, p.m[x].t + 0.02), pts, kind, **kw)


def first_trap(p, cut0=0.5, t_in=1.15, o3=(5.2, 19.2), o2=(0.0, 20.6), o4=(0.9, 26.9), o5=(2.6, 12.4), tight=True, over=None):
    """the core action of the lesson: O1 cuts to the right corner, inbound, D1 + D2 trap, the other three rotate.
    V5: D3 / D4 settle on deny spots of their attackers (tight_corner), not on fixed area spots"""
    p.move('O1', cut0, [(4.4, 24.6), BALL_CORNER], 'cut', tag='to the corner')
    p.move('X2', cut0 + 0.12, [press_spots('CORNER')['X2']], 'run', tag='shadow inside / up-court')
    c = p.inbound('O4', 'O1', t_in, style='bounce', step_in=o4)
    p.move('O3', t_in + 0.1, [o3], 'run', tag='up the line')
    p.move('O2', t_in + 0.25, [o2], 'cut', tag='flash middle')
    if o5:
        p.move('O5', t_in + 0.4, [o5], 'jog', tag='ball side')
    ov = tight_corner(o3, o2) if tight else {}
    ov.update(over or {})
    p.press(t_in, 'CORNER', 1, kinds={'X1': 'run'}, over=ov or None)
    p.trap(c, 'O1', 'X1', 'X2', until=c + 2.4, settle=0.7)
    p.act('O1', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.1), 'to': r3(c + 2.6)})
    return c


def trap_hold(p, c, t_end):
    hold_all(p, t_end)


# =========================================================================== CORE (correct)
# trap1: the diamond (t < 0.5 = formation for Chapter 1), first pass to the corner, first trap, rotations
p = setup('e2al5-trap1', 'First trap in the corner')
c = first_trap(p)
reg(p, end=r3(c + 3.2))

# deny-good: O1 tries the middle first, D2 beats him there, O1 settles for the corner -> same trap
p = setup('e2al5-deny-good', 'Deny the middle, give the sideline')
p.move('O1', 0.35, [(2.85, 22.45)], 'cut', tag='middle cut')
p.move('X2', 0.45, [(1.85, 22.9)], 'shuffle', tag='beat him to the middle')
p.move('X1', 0.6, [(0.55, 27.25)], 'adjust', tag='shade middle')
c = first_trap(p, cut0=1.35, t_in=2.05)
reg(p, end=r3(c + 3.0))


# V5 (owner 16 Dec, chosen after the reference reel): OPTION 2, THE DELAYED TRAP. D1 does not jump the catch: he takes
# away the pass back to the inbounder, D2 contains the ball up the sideline (stays in front, inside shoulder), and the
# moment the dribble dies D1 snaps the trap from behind with D2 already there. D3 / D4 deny like in the first trap.
DL_BALL0, DL_PICK = BALL_CORNER, (6.35, 22.2)
p = setup('e2al5-delay', 'Option 2: the delayed trap')
p.move('O1', 0.5, [(4.4, 24.6), DL_BALL0], 'cut', tag='to the corner')
p.move('X2', 0.62, [(4.75, 23.65)], 'run', tag='contain: in front, inside shoulder')
c = p.inbound('O4', 'O1', 1.15, style='bounce', step_in=(0.9, 26.9))
DL_BACK = (2.75, 26.15)                               # on the pass-back lane O1 -> O4, 2 m in front of the inbounder
p.move('O3', 1.25, [(5.4, 18.3)], 'run', tag='up the line')
p.move('O2', 1.4, [(0.1, 20.3)], 'cut', tag='flash middle')
p.move('O5', 1.55, [(2.6, 12.4)], 'jog', tag='ball side')
p.press(1.15, 'CORNER', 1, kinds={'X1': 'run'}, over={'X1': DL_BACK, 'X2': (4.75, 23.65), **tight_corner((5.4, 18.3), (0.1, 20.3))})
p.act('O1', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.1), 'to': r3(c + 0.55)})
d0 = r3(c + 0.6)
d = p.dribble('O1', d0, r3(d0 + 1.7), [(6.3, 23.9), DL_PICK], 'jog', mark='dribble')
mv(p, 'X2', d0 + 0.1, [(5.45, 21.05)], 'shuffle', tag='stays in front, turns him to the line')
mv(p, 'O4', c + 0.5, [(1.5, 25.7)], 'jog', tag='pass-back option')
mv(p, 'X1', c + 0.55, [(3.05, 25.5)], 'adjust', tag='denies the pass back')
mv(p, 'O3', d0 + 0.4, [(5.55, 17.6)], 'jog')
mv(p, 'X4', d0 + 0.5, [deny_at((5.55, 17.6), DL_PICK, 0.95, 0.2)], 'shuffle', tag='denies up the line')
mv(p, 'X3', d0 + 0.5, [deny_at((0.1, 20.3), DL_PICK, 1.1)], 'shuffle', tag='denies the middle')
p.mark('dead', d)
ts = r3(d - 0.15)                                   # D1 leaves as the ball is picked up: the snap
mv(p, 'X1', ts, [(5.95, 22.95)], 'sprint', tag='SNAP the trap from behind')
mv(p, 'X2', d + 0.05, [(6.05, 21.45)], 'adjust', tag='closes the gap, knee to knee')
p.trap(r3(ts + 0.75), 'O1', 'X1', 'X2', until=r3(ts + 3.0), settle=0.55)
p.act('O1', {'type': 'face', 'face': 'rim', 'from': r3(d + 0.05), 'to': r3(ts + 3.1)})
p.mark('snap', ts)
reg(p, end=r3(ts + 3.1))


# =========================================================================== CHAPTER 6 SITUATIONS (from the first trap)
def trapped(pid, title, hold=1.25):
    p = setup(pid, title)
    c = first_trap(p)
    return p, c, r3(c + hold)


# 1 pass back to the inbounder -> BACK, then the diamond flips sides (CORNER, side -1)
p, c, t = trapped('e2al5-back', 'Situation 1: pass back to the inbounder')
cb = p.lob('O1', 'O4', t, arc=3.8, over_trap=['X1', 'X2'])
p.press(t, 'BACK', 1, kinds={'X3': 'run', 'X1': 'run'})
p.move('O1', t + 0.4, [(4.6, 22.6)], 'jog', tag='release up')
p.move('O2', t + 0.2, [(-3.9, 23.3), (-5.7, 25.3)], 'cut', tag='to the left corner')
p.move('O3', t + 0.5, [(3.2, 18.6)], 'jog')
p.move('O5', t + 0.6, [(-1.8, 12.6)], 'jog')
t2 = r3(cb + 1.0)
c2 = p.pass_('O4', 'O2', t2, style='chest')
# V5 (Error 01): the offense refills the new ball side (O3 up the left line, O1 flashes middle) and the flipped
# diamond denies them like on the right: D4 on the up-the-line pass, D2 (now the weak wing) on the middle receiver
FL_O3, FL_O1, FL_BALL = (-5.1, 19.4), (-0.3, 21.0), (-5.7, 25.3)
mv(p, 'O3', t2 - 0.4, [(-1.0, 18.4), FL_O3], 'run', tag='refills the line')
mv(p, 'O1', t2 + 0.2, [(1.6, 21.9), FL_O1], 'cut', tag='flash middle')
p.press(t2, 'CORNER', -1, kinds={'X3': 'run', 'X1': 'run'}, over={'X3': (-4.7, 25.0), 'X1': (-5.35, 24.3),
        'X4': deny_at(FL_O3, FL_BALL, 0.9, 0.2), 'X2': deny_at(FL_O1, FL_BALL, 1.05)})  # the nearest trapper takes the inside
p.trap(c2, 'O2', 'X1', 'X3', until=c2 + 2.0, settle=1.05)  # the flip: a longer run to set
p.act('O2', {'type': 'face', 'face': 'rim', 'from': r3(c2 + 0.1), 'to': r3(c2 + 2.2)})
p.mark('back', t)
p.mark('back_c', cb)
p.mark('flip', t2)
reg(p, end=r3(c2 + 2.6))


# 2 pass up the sideline -> second trap just after crossing (D2 chases, D4 cuts it off), ending with a deflection (P2)
def sideline(pid, title, steal=True):
    p, c, t = trapped(pid, title)
    p.move('O3', t - 0.35, [(5.9, 16.2)], 'cut', tag='up the line, behind D4')
    cs = p.lob('O1', 'O3', t, arc=4.0, over_trap=['X1', 'X2'])
    mv(p, 'X3', t + 0.16, [(-0.7, 20.3), press_spots('SIDE')['X3']], 'run', tag='V5: around O2 on the weak side')
    p.press(t, 'SIDE', 1, kinds={'X4': 'run', 'X2': 'sprint', 'X1': 'run', 'X3': 'run', 'X5': 'shuffle'},
            over={'X4': (5.2, 14.55), 'X2': (5.05, 17.6)}, react={'X4': 0.12})
    p.move('O1', t + 0.5, [(4.6, 21.0)], 'jog', tag='follow')
    p.move('O2', t + 0.3, [(0.2, 18.6)], 'cut', tag='middle outlet')
    p.move('O4', t + 0.6, [(-2.2, 21.5)], 'jog', tag='safety outlet')
    p.move('O5', t + 0.3, [(3.4, 9.4)], 'jog')
    # O3 attacks the sideline with the dribble, crosses half court, D4 cuts him off in front, D2 arrives from behind
    d1 = p.dribble('O3', r3(cs + 0.25), r3(cs + 1.6), [(6.0, 14.6), (5.95, 12.9)], 'jog', mark='cross')
    p.event('cross', r3(cs + 0.95), player='O3')
    p.press(cs + 0.35, 'SIDE_FC', 1, kinds={'X4': 'shuffle', 'X2': 'run', 'X1': 'run', 'X3': 'run', 'X5': 'adjust'},
            over={'X4': (5.25, 11.95), 'X2': (5.15, 13.6), 'X1': deny_at((0.0, 15.4), (5.95, 12.9), 1.0),
                  'X3': (2.4, 10.6)})   # V5 (Error 01): D1 denies the middle outlet, D3 sits inside the pass ahead (middle lane, 1.5 m off O5)
    p.move('O2', cs + 0.9, [(0.0, 15.4)], 'jog', tag='middle outlet')
    p.move('O1', cs + 1.0, [(3.4, 17.2)], 'jog')
    p.trap(d1, 'O3', 'X2', 'X4', until=d1 + 2.0)
    p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(d1 + 0.05), 'to': r3(d1 + 1.6)})
    p.mark('side', t)
    p.mark('side_c', cs)
    if steal:
        # trapped against the line (cannot pass back into the backcourt): forced cross-court pass, D1 reads it
        ts = r3(d1 + 1.5)
        ce = p.steal('O3', 'X1', ts, style='chest', mark='deflect', over_trap=['X2', 'X4'])
        p.event('deflection', ts, by='X1')
        p.move('X1', ce + 0.1, [(1.4, 19.6)], 'run', tag='turnover, push')
        # 9 Dec review: the stealer dribbles the whole push (0.6 s then 4 m holding the ball was a travel)
        p.ball.append({'type': 'hold', 'player': 'X1', 'from': r3(ce), 'to': r3(ce + 1.6), 'dribble': True})
        p.tb, p.holder = r3(ce + 1.6), 'X1'
        return reg(p, end=r3(ce + 1.6))
    return reg(p, end=r3(d1 + 2.2))


sideline('e2al5-sideline', 'Situation 2: pass up the sideline, second trap after crossing, deflection')


# 3 pass to the middle (the dangerous one). V5 (owner Errors 02 / 03, 16 Dec): D3 denies the middle receiver, so D3
# is the one who jumps the catch and stops the ball (D4 keeps the sideline until then). D4 recovers to the middle
# BELOW the ball; only when D4 is there and takes the ball does D3 release back to his side. The trappers sprint back
# below the ball, D5 protects the basket. At no moment are the middle and the ball both left open.
MID_O2 = (-0.3, 19.6)
p, c, t = trapped('e2al5-middle', 'Situation 3: pass to the middle (D3 jumps, D4 recovers and takes over, D3 back)')
p.move('O2', t - 0.6, [MID_O2], 'cut', tag='flash behind D3')
mv(p, 'X3', t - 0.45, [(1.3, 19.65)], 'shuffle', tag='sags below the flash, protects the deep middle')
cm = p.lob('O1', 'O2', t, arc=3.6, over_trap=['X1', 'X2', 'X3'])
# 1. D3 jumps the catch: contain between the ball and the basket, a step off (no lunge)
mv(p, 'X3', t + 0.12, [(0.15, 18.55)], 'run', tag='1 jumps the catch, stops the ball')
# 2. D4 leaves the sideline only now, recovering to the middle below the ball; then steps up and takes the ball
x4a = mv(p, 'X4', t + 0.2, [(2.8, 18.4), (1.45, 17.35)], 'run', tag='2 recovers to the middle')
t_sw = r3(max(x4a + 0.1, cm + 0.75))          # D4 is in the middle, below the ball: the exchange
p.act('X3', {'type': 'stance', 'face': 'O2', 'from': r3(cm + 0.05), 'to': r3(t_sw - 0.05)})
# 3. D3 releases back to his side (weak-side lane) as D4 steps up and takes the ball (never both away from the ball)
mv(p, 'X3', t_sw - 0.05, [(-1.3, 18.25), (-3.1, 17.3)], 'run', tag='3 back to his side')
x4b = mv(p, 'X4', t_sw + 0.1, [(0.2, 18.5)], 'shuffle', tag='2 takes over the ball')
p.act('X4', {'type': 'stance', 'face': 'O2', 'from': r3(x4b - 0.1), 'to': r3(x4b + 2.2)})
# the trappers sprint back below the ball, D5 protects the basket
p.press(t, 'MIDDLE', 1, kinds={'X1': 'sprint', 'X2': 'sprint', 'X5': 'run'}, only=['X1', 'X2', 'X5'])
p.act('O2', {'type': 'face', 'face': 'rim', 'from': r3(cm + 0.1), 'to': r3(x4b + 2.2)})
p.move('O3', t + 0.3, [(5.8, 13.4)], 'run')
p.move('O1', t + 0.4, [(4.5, 21.5)], 'jog')
p.move('O5', t + 0.3, [(1.8, 9.2)], 'jog')
p.mark('middle', t)
p.mark('middle_c', cm)
p.mark('d4_in', x4a)
p.mark('d4_ball', x4b)
p.mark('d3_back', r3(t_sw))
reg(p, end=r3(x4b + 2.0))


# 4 skip to the weak sideline: D3 closes out and contains, D1 sprints across, D4 slides, D2 middle, D5 shades
def skip(pid, title, silent=False):
    p = setup(pid, title)
    c = first_trap(p, o2=(-5.6, 21.6))
    t = r3(c + 1.25)
    ck = p.lob('O1', 'O2', t, arc=4.3, over_trap=['X1', 'X2'], speed=8.5)
    if not silent:
        p.press(t, 'SKIP', 1, kinds={'X3': 'run', 'X1': 'sprint', 'X4': 'sprint', 'X2': 'run', 'X5': 'run'})
    else:
        # MISTAKE: nobody talks - D1 and D4 both run at the ball, D2 stays, the middle is empty
        p.press(t, 'SKIP', 1, kinds={'X3': 'run', 'X1': 'sprint', 'X4': 'sprint', 'X5': 'run'}, only=['X3', 'X1', 'X4', 'X5'],
                over={'X4': (-4.4, 20.2), 'X1': (-3.9, 22.4)})
        p.flags['mistake'] = 'silent rotation: middle empty'
    p.act('O2', {'type': 'face', 'face': 'rim', 'from': r3(ck + 0.1), 'to': r3(ck + 2.4)})
    p.move('O3', t + 0.4, [(0.9, 17.6)] if silent else [(1.8, 17.2)], 'cut' if silent else 'jog', tag='to the middle')
    p.move('O1', t + 0.5, [(6.4, 22.4)] if silent else [(4.2, 22.6)], 'jog')
    if silent:
        p.move('X2', t + 0.3, [(4.6, 23.4)], 'adjust', tag='ball watching')
    p.move('O5', t + 0.4, [(-1.6, 12.2)], 'jog')
    p.mark('skip', t)
    p.mark('skip_c', ck)
    if silent:
        cm = p.lob('O2', 'O3', r3(ck + 1.15), arc=3.2, over_trap=['X3'], mark='middle')
        p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(cm + 0.1), 'to': r3(cm + 1.6)})
        return reg(p, end=r3(cm + 1.8))
    return reg(p, end=r3(ck + 2.6))


skip('e2al5-skip', 'Situation 4: skip pass')


# 5 long pass over the press: D5 stops the ball in front of the basket, everybody else sprints back
def long_pass(pid, title, high=False):
    deff = {'X5': (0.2, 15.0)} if high else None
    p = setup(pid, title, deff=deff)
    c = first_trap(p, o5=None)
    t = r3(c + 1.1)
    if high:
        p.move('O5', t - 1.2, [(0.8, 10.6), (2.0, 7.2)], 'run', vmax=4.6, tag='long run')  # V4 SYS-2: catch at 7.2 (the 4.0 m cap makes a 20 m lob > 14 m/s)
    else:
        # V4 (SYS-2): the pass is ~0.75 s faster; O5's run (t - 1.0) still ends ~0.8 s before the catch, so its start
        # stays (leaving earlier makes O5 pass D5 while D5 is still setting the CORNER rotation: validator safety fail)
        p.move('O5', t - 1.0, [(0.8, 10.6), (2.6, 7.4)], 'run', vmax=4.0, tag='long run')
        p.move('X5', t - 0.95, [(1.5, 7.2)], 'sprint', tag='stay deeper than 5')
    cl = p.lob('O1', 'O5', t, arc=4.8, over_trap=['X1', 'X2'], lead=True)
    p.mark('long', t)
    p.mark('long_c', cl)
    if high:
        # MISTAKE: the safety played above the deepest attacker -> nobody between the ball and the basket
        p.move('X5', t + 1.35, [(3.0, 7.2)], 'sprint', tag='chases too late', vmax=5.0)
        p.press(t, 'LONG', 1, only=['X1', 'X2', 'X3', 'X4'], kinds={k: 'sprint' for k in ['X1', 'X2', 'X3', 'X4']})
        p.flags['mistake'] = 'safety too high'
        p.move('O3', t + 0.2, [(6.4, 16.2)], 'run')
        mk = p.layup('O5', cl)
        return reg(p, end=r3(mk + 1.0))
    p.press(t, 'LONG', 1, kinds={'X5': 'run', 'X1': 'sprint', 'X2': 'sprint', 'X3': 'sprint', 'X4': 'sprint'}, over={'X5': (1.75, 5.15)})
    p.act('X5', {'type': 'stance', 'face': 'O5', 'from': r3(cl + 0.4), 'to': r3(cl + 3.6)})
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(cl + 0.1), 'to': r3(cl + 3.6)})
    p.move('O3', t + 0.3, [(6.2, 15.4)], 'run')
    p.move('O2', t + 0.75, [(1.6, 17.5)], 'run')  # V5: leaves after D3 (who denied him) has gone
    return reg(p, end=r3(cl + 3.8))


long_pass('e2al5-long', 'Situation 5: long pass over the press')


# =========================================================================== CHAPTER 7 / POSSESSION 3: press broken
def broken(pid, title, chase=False):
    p = setup(pid, title)
    p.move('O1', 0.5, [(4.4, 24.6), BALL_CORNER], 'cut', tag='to the corner')
    p.move('X2', 0.62, [press_spots('CORNER')['X2']], 'run')
    c = p.inbound('O4', 'O1', 1.15, style='bounce', step_in=(0.9, 26.9))
    p.press(1.15, 'CORNER', 1, kinds={'X1': 'run'}, only=['X1', 'X3', 'X5'])
    # quick passing beats the press before the trap closes: O1 -> O3 up the line beyond D4 (D4 slow to slide)
    p.move('O3', 1.1, [(5.6, 17.0)], 'cut', tag='up the line')
    p.move('X4', 1.4, [(3.6, 19.6)], 'shuffle', tag='late slide')
    t = r3(c + 0.55)
    cs = p.lob('O1', 'O3', t, arc=4.0, over_trap=['X2'], mark='beat')
    if chase:
        p.move('O2', 1.6, [(-1.4, 20.6), (-4.6, 12.0), (-3.6, 6.2), (-2.2, 3.4)], 'run', tag='fill the left lane, to the rim', vmax=5.2)
        p.move('O5', 1.2, [(3.6, 10.5), (5.0, 6.4)], 'run', tag='fill the right lane')
        d = p.dribble('O3', r3(cs + 0.2), r3(cs + 1.5), [(3.6, 13.6)], 'run', mark='attack')
    else:
        p.move('O2', 1.4, [(-1.4, 20.6), (-4.6, 12.0), (-4.4, 6.5)], 'sprint', tag='fill the left lane', vmax=5.75)
        p.move('O5', 1.2, [(3.6, 10.5), (5.0, 6.4)], 'run', tag='fill the right lane')
        d = p.dribble('O3', r3(cs + 0.2), r3(cs + 2.5), [(3.4, 13.6), (0.6, 10.6)], 'run', mark='attack')
    p.mark('broken', t)
    if not chase:
        # BROKEN: basket first, ball second (D5 protects the rim, D4 sprints back and stops the ball), then match up
        p.move('X4', t + 0.15, [(1.6, 13.0), (0.55, 9.15)], 'sprint', tag='sprint back, stop the ball', vmax=5.75)
        p.move('X5', t + 0.2, [(0.0, 4.4)], 'run', tag='basket first')
        p.move('X1', t + 0.25, [(2.2, 17.0), (-2.6, 8.0)], 'sprint', tag='sprint back', vmax=5.75)
        p.move('X2', t + 0.2, [(4.0, 17.0), (2.0, 6.8)], 'sprint', tag='sprint back', vmax=5.75)
        p.move('X3', t + 0.15, [(-2.6, 15.0), (-1.4, 5.6)], 'sprint', tag='sprint back', vmax=5.75)
        p.act('X4', {'type': 'stance', 'face': 'O3', 'from': r3(d - 0.3), 'to': r3(d + 2.0)})
        cw = p.pass_('O3', 'O5', r3(d + 0.25), style='chest', mark='kick')
        p.move('X5', r3(d + 0.35), [(2.9, 4.2)], 'shuffle', tag='show and retreat')
        p.move('X4', r3(d + 0.5), [(-0.3, 4.0)], 'run', tag='rotate to the rim')
        p.move('X2', r3(cw + 0.2), [(4.1, 5.5)], 'run', tag='match up')
        p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(cw + 0.1), 'to': r3(cw + 2.2)})
        return reg(p, end=r3(cw + 2.4))
    # MISTAKE: the trappers keep chasing the ball, D5 steps up to the ball too: nobody is home
    p.move('X4', t + 0.15, [(2.8, 15.8)], 'run', tag='chases')
    p.move('X1', t + 0.3, [(2.6, 20.0), (1.6, 14.6)], 'run', tag='chases')
    p.move('X2', t + 0.2, [(4.4, 19.6), (3.6, 15.6)], 'run', tag='chases')
    p.move('X3', t + 0.5, [(-0.5, 17.8)], 'jog', tag='watches')
    p.move('X5', t + 0.4, [(3.4, 11.4)], 'run', tag='steps up to the ball')
    p.flags['mistake'] = 'keeps pressing a broken press'
    cw = p.pass_('O3', 'O2', r3(d + 0.05), style='bounce', mark='kick', lead=True)
    mk = p.layup('O2', cw)
    return reg(p, end=r3(mk + 0.9))


broken('e2al5-broken-good', 'Press broken: sprint back, basket first, stop the ball')
broken('e2al5-broken-bad', 'MISTAKE: chasing the ball after the press is broken', chase=True)


# =========================================================================== CHAPTER 3 / MISTAKE 1: catch in the middle
p = setup('e2al5-deny-bad', 'MISTAKE: first receiver catches in the middle', deff={'X2': (4.5, 24.1)})
p.flags['mistake'] = 'catch in the middle'
p.move('O1', 0.35, [(2.0, 22.4)], 'cut', tag='middle cut, wing behind')
p.move('X2', 0.6, [(3.0, 23.3)], 'run', tag='trails behind')
cm = p.inbound('O4', 'O1', 0.75, style='overhead', arc=2.7, fl=0.85, step_in=(0.9, 26.9))
p.press(0.75, 'SET', 1, only=['X1'], over={'X1': (1.2, 24.6)}, kinds={'X1': 'run'})
p.act('O1', {'type': 'face', 'face': 'rim', 'from': r3(cm + 0.1), 'to': r3(cm + 0.9)})
p.move('O3', 0.9, [(1.2, 16.8)], 'cut', tag='middle, open')
p.move('O2', 0.9, [(-4.6, 19.6)], 'run')
p.move('X4', 1.2, [(2.6, 18.9)], 'shuffle', tag='caught between')
p.move('X3', 1.0, [(-3.6, 21.0)], 'shuffle')
ca = p.pass_('O1', 'O3', r3(cm + 1.0), style='chest', mark='ahead')
p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(ca + 0.1), 'to': r3(ca + 1.4)})
p.mark('middle_c', cm)
reg(p, end=r3(ca + 1.6))


# =========================================================================== CHAPTER 8 MISTAKES (bad versions)
# 2 trap too early: D1 leaves the inbounder before the pass -> the throw-in goes over him to the middle
p = setup('e2al5-early-bad', 'MISTAKE: trapping too early')
p.flags['mistake'] = 'trap too early'
p.move('O1', 0.5, [(4.4, 24.6), BALL_CORNER], 'cut')
p.move('X2', 0.62, [press_spots('CORNER')['X2']], 'run')
p.move('X1', 0.75, [(4.6, 25.2)], 'run', tag='leaves early')
p.move('O3', 0.9, [(1.6, 19.4), (1.1, 21.3)], 'jog', tag='middle, open')
p.move('X4', 1.3, [(-0.4, 20.2)], 'shuffle', tag='late')
c = p.inbound('O4', 'O3', 1.45, style='overhead', arc=2.8, fl=1.0, step_in=(0.9, 26.9))
p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.1), 'to': r3(c + 1.6)})
p.move('O2', 1.3, [(-4.6, 19.4)], 'run')
p.move('X3', 1.6, [(-2.6, 21.6)], 'shuffle')
p.mark('early', 0.75)
reg(p, end=r3(c + 1.8))

# 3 trap without support: D3 and D4 stand still -> the pass up the line is open
p = setup('e2al5-nosupport-bad', 'MISTAKE: trapping without support')
p.flags['mistake'] = 'trap without support'
p.move('O1', 0.5, [(4.4, 24.6), BALL_CORNER], 'cut')
p.move('X2', 0.62, [press_spots('CORNER')['X2']], 'run')
c = p.inbound('O4', 'O1', 1.15, style='bounce', step_in=(0.9, 26.9))
p.press(1.15, 'CORNER', 1, only=['X1'], kinds={'X1': 'run'})
p.move('O3', 1.3, [(5.4, 19.6)], 'run')
p.move('O2', 1.4, [(-4.2, 20.8)], 'jog')
p.trap(c, 'O1', 'X1', 'X2', until=c + 1.4)
t = r3(c + 1.05)
cs = p.lob('O1', 'O3', t, arc=4.0, over_trap=['X1', 'X2'], mark='side')
p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(cs + 0.1), 'to': r3(cs + 0.5)})
d = p.dribble('O3', r3(cs + 0.5), r3(cs + 2.0), [(4.6, 14.6)], 'run')
reg(p, end=r3(d + 0.6))

# 4 bad angles: D2 comes from the inside straight at the ball -> O1 escapes up the sideline with the dribble
p = setup('e2al5-angle-bad', 'MISTAKE: bad trapping angles')
p.flags['mistake'] = 'bad angle'
p.move('O1', 0.5, [(4.4, 24.6), BALL_CORNER], 'cut')
p.move('X2', 0.62, [(3.9, 24.9)], 'run', tag='flat, inside')
c = p.inbound('O4', 'O1', 1.15, style='bounce', step_in=(0.9, 26.9))
p.press(1.15, 'CORNER', 1, only=['X1', 'X3', 'X4', 'X5'], kinds={'X1': 'run'}, over={'X1': (4.9, 26.25), **tight_corner((5.2, 19.2), (0.8, 21.6))})
p.move('X2', c + 0.1, [(4.95, 25.0)], 'adjust', tag='straight at the ball')
p.move('O3', 1.3, [(5.2, 19.2)], 'run')
p.move('O2', 1.4, [(0.8, 21.6)], 'cut')
d = p.dribble('O1', r3(c + 0.75), r3(c + 2.3), [(6.6, 23.6), (6.4, 20.2)], 'run', mark='escape')
reg(p, end=r3(d + 0.6))

# 5 gap in the trap: the trappers stay apart -> O1 splits the trap with the dribble
p = setup('e2al5-split-bad', 'MISTAKE: a gap between the trappers')
p.flags['mistake'] = 'split'
p.move('O1', 0.5, [(4.4, 24.6), BALL_CORNER], 'cut')
p.move('X2', 0.62, [(5.6, 23.9)], 'run')
c = p.inbound('O4', 'O1', 1.15, style='bounce', step_in=(0.9, 26.9))
p.press(1.15, 'CORNER', 1, kinds={'X1': 'run'}, over={'X1': (4.6, 26.15), **tight_corner((5.2, 19.2), (0.8, 21.6))})
p.move('O3', 1.3, [(5.2, 19.2)], 'run')
p.move('O2', 1.4, [(0.8, 21.6)], 'cut')
d = p.dribble('O1', r3(c + 0.9), r3(c + 2.2), [(4.65, 25.0), (3.2, 22.9)], 'run', mark='split')
reg(p, end=r3(d + 0.7))

# 6 empty middle: D3 does not rotate -> O2 flashes into the middle and catches
p = setup('e2al5-emptymid-bad', 'MISTAKE: an empty middle')
p.flags['mistake'] = 'empty middle'
c = first_trap(p, o2=(0.6, 21.0), over={'X3': (-3.6, 22.6)})   # V5: the MISTAKE is D3 staying wide (now really wide during the trap)
cm = p.lob('O1', 'O2', r3(c + 1.15), arc=3.6, over_trap=['X1', 'X2'], mark='middle')
p.act('O2', {'type': 'face', 'face': 'rim', 'from': r3(cm + 0.1), 'to': r3(cm + 1.4)})
reg(p, end=r3(cm + 1.6))

# 7 gambling: D4 jumps the up-the-line pass and misses it -> 4 against 3
p = setup('e2al5-gamble-bad', 'MISTAKE: gambling for the steal')
p.flags['mistake'] = 'gamble'
c = first_trap(p)
t = r3(c + 1.2)
p.move('O3', t - 0.35, [(5.9, 16.6)], 'cut')
p.move('X4', t + 0.05, [(5.4, 18.9)], 'sprint', tag='jumps the lane', vmax=5.75)
cs = p.lob('O1', 'O3', t, arc=4.0, over_trap=['X1', 'X2'], mark='side')
p.move('X4', cs + 0.05, [(5.0, 17.9)], 'adjust', tag='misses')
d = p.dribble('O3', r3(cs + 0.3), r3(cs + 2.0), [(4.2, 12.4)], 'run', mark='attack')
p.move('O5', t + 0.3, [(0.6, 10.9)], 'run')
p.move('O2', t + 0.3, [(-1.8, 15.0)], 'run')
reg(p, end=r3(d + 0.6))

# 8 safety too high (long pass -> layup)
long_pass('e2al5-safety-bad', 'MISTAKE: the safety plays too high', high=True)
# 9 silent rotations (after the skip, nobody takes the middle)
skip('e2al5-silent-bad', 'MISTAKE: silent rotations', silent=True)

# 11 unnecessary foul: D1 reaches into the trapped ball handler
p = setup('e2al5-foul-bad', 'MISTAKE: reaching in the trap')
p.flags['mistake'] = 'foul'
c = first_trap(p)
p.move('X1', c + 1.3, [(5.05, 25.05)], 'adjust', tag='reaches in')
p.act('X1', {'type': 'contest', 'face': 'O1', 'from': r3(c + 1.3), 'to': r3(c + 2.4)})
p.event('foul', r3(c + 1.6), by='X1')
p.mark('foul', r3(c + 1.6))
reg(p, end=r3(c + 2.6))


# =========================================================================== CHAPTER 10 POSSESSION 1: trap -> interception
p = setup('e2al5-pos1', 'Possession 1: sideline, trap, interception')
c = first_trap(p)
t = r3(c + 1.5)
p.move('O3', t - 0.3, [(5.5, 18.3)], 'jog', tag='asks for it up the line')
p.move('X4', t + 0.1, [(4.95, 19.75)], 'run', tag='reads the pass')
ce = p.steal('O1', 'X4', t, style='overhead', arc=3.4, fl=0.75)
p.ball[-1]['overTrap'] = ['X1', 'X2']
p.ball.append({'type': 'hold', 'player': 'X4', 'from': r3(ce), 'to': r3(ce + 1.4), 'dribble': True})
p.tb, p.holder = r3(ce + 1.4), 'X4'
p.move('X4', ce + 0.15, [(3.0, 22.2), (1.6, 24.0)], 'run', tag='turnover, attack')
reg(p, end=r3(ce + 1.6))

json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
print(len(ALL), 'plays')
