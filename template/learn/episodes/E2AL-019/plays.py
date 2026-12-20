#!/usr/bin/env python3
"""E2A LEARN 019 - BREAKING MAN-TO-MAN FULL-COURT PRESSURE: every play of the lesson (game speed; the edit remaps time).

Built with learn/lib/manpress.py: the offence is scripted, the DEFENCE IS COMPUTED from the man-press rules (on-ball /
deny / help / safety, pursuit with reaction lag, speed and acceleration limits). Lesson choices are rule events: a
lag window (beaten by a plant or a change of pace), a screen hold, a jump switch / trap / switch (E2AL-018 run-and-jump
rules, thread jy7wni), a spot (a steal lane).

Numbering: O4 thrower-in, O1 point guard (right), O2 (left or up the right sideline in the run-and-jump alignment), O3
middle / weak side, O5 deep. Xn guards On (D1-D5). Coach frame: offence attacks y = 0, centre line y = 14, throw-in
from behind y = 28, sx > 0 = right.

  python3 learn/episodes/E2AL-019/plays.py        -> template/tactical/plays/e2al19-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, catmull, arclen  # noqa: E402
from manpress import setup_mp  # noqa: E402

ALL = {}
ONLY = sys.argv[1:]


def reg(p, end=None, **meta):
    p.finish(end=end)
    p.defend()
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def drib(p, pid, t0, t1, pts, kind='run', mark=None):
    """live dribble that starts when the player's previous move has ended; controlled speed with the ball"""
    s0 = max(t0, p.m[pid].t + 0.02)
    L = arclen(catmull([p.m[pid].pos] + [tuple(q) for q in pts]))[-1]
    dur = max(t1 - t0, L / 2.5)          # average <= 2.5 m/s: a real bounce every <= 1.4 m (audit SHORT)
    return p.dribble(pid, r3(s0), r3(s0 + dur), pts, kind, mark=mark)


def ib(p, rec, t, style='chest', step=(2.3, 25.6), **kw):
    """throw-in by O4 after a made basket (he may run the endline before it); step-in spot after the release"""
    return p.inbound('O4', rec, t, style=style, step_in=step, **kw)


def face(p, pid, who, t0, t1):
    p.act(pid, {'type': 'face', 'face': who, 'from': r3(t0), 'to': r3(t1)})


CORNER = (-6.85, 1.15)             # V3: left corner, behind the 6.75 m line (rim distance ~6.85 m)
INSIDE = (2.85, 1.45)              # V3: right block / dunker spot, outside the lane (3 s rule), one step from the rim


# ============================================================================================================ chapter 2
def c2_align():
    """man-to-man pressure before the throw-in: every defender on his man, denying; X5 deep; X4 on the inbounder"""
    p = setup_mp('e2al19-c2-align', 'E2AL-019 man-to-man pressure: everyone denied, one safety deep')
    p.move('O1', 0.3, [(3.2, 21.6)], 'jog')
    p.move('O1', 1.5, [(3.9, 22.9)], 'jog')
    p.move('O1', 2.8, [(3.5, 22.2)], 'adjust')
    p.move('O2', 0.6, [(-3.1, 21.7)], 'jog')
    p.move('O2', 1.9, [(-3.8, 22.8)], 'jog')
    p.move('O2', 3.2, [(-3.5, 22.3)], 'adjust')
    p.move('O3', 0.4, [(0.9, 18.8)], 'jog')
    p.move('O3', 1.8, [(-0.6, 18.2)], 'jog')
    p.move('O3', 3.1, [(0.3, 18.6)], 'adjust')
    p.move('O5', 0.8, [(-0.8, 12.6)], 'jog')
    p.move('O5', 2.4, [(-1.6, 11.8)], 'jog')
    p.move('O4', 1.0, [(1.0, 28.75)], 'adjust')
    p.move('O4', 2.6, [(1.5, 28.75)], 'adjust')
    p.pb.update({'inbound': False})
    return reg(p, end=5.0)


def c2_long():
    """nobody deep: D5 denies O5 high -> O5 goes long behind him, a long overhead throw-in, layup"""
    p = setup_mp('e2al19-c2-long', 'E2AL-019 nobody deep: the long pass beats everyone',
                 off={'O5': (-1.8, 17.2)})
    p.mode('X5', 'deny', 0.0, deny=0.95)              # the safety has joined the pressure: nobody deep
    p.move('O5', 0.3, [(-2.2, 18.0)], 'jog')         # one step towards the ball (D5 follows him up)
    t = p.move('O5', 1.05, [(-2.0, 11.0), (-1.5, 4.4)], 'run', tag='goes long')
    p.lag('X5', 1.0, 6.4, 1.35)                       # D5 turns late: beaten
    rel = 2.2                                         # V2: capped (faster) lob -> O5 still catches in stride (ballhandling 0, speed <= 16 m/s)
    c = ib(p, 'O5', rel, lob=dict(arc=3.9, speed=11.5, lead=True, mark='long'), step=(1.6, 25.8))   # V2 SYS-2: arc 4.6 -> 3.9 (3.8 forces a > 16 m/s pass)
    p.ball[-1]['overTrap'] = ['X4']                    # thrown over the hands of the thrower's defender
    p.layup('O5', c)
    p.spot('X5', c + 0.9, (-0.2, 3.9), vmax=5.5)       # arrives too late: trails the layup
    for k, spot in (('O1', (4.6, 17.0)), ('O2', (-4.6, 17.0)), ('O3', (0.6, 14.5))):
        p.move(k, 0.4, [spot], 'run')
    p.pb.update({'nobodyDeep': True})
    return reg(p)


# ============================================================================================================ chapter 3
VC_CATCH = (5.05, 22.5)


def vcut_catch(p, t0=0.3, sell=(3.0, 19.9), catch=VC_CATCH, rel_lead=0.62):
    """V-cut: walk the defender down the floor (inside), plant, explode back to the ball (outside). D1 is beaten at the
    plant (lag). Returns (release, catch)."""
    t1 = p.move('O1', t0, [sell], 'jog', tag='vcut-walk')
    p.mark('plant', t1)
    t2 = p.move('O1', t1 + 0.06, [catch], 'cut', tag='vcut-explode')
    p.lag('X1', t1 - 0.05, t2 + 0.2, 0.5)
    rel = r3(t2 - rel_lead)
    c = ib(p, 'O1', rel)
    p.chin('O1', c + 0.02, c + 0.55)
    face(p, 'O1', 'rim', c + 0.3, c + 0.9)          # pivot to face the court before the dribble
    p.mark('catch', c)
    return rel, c


def c3_vcut():
    p = setup_mp('e2al19-c3-vcut', 'E2AL-019 V-cut vs denial: walk him down, plant, explode back to the ball')
    rel, c = vcut_catch(p)
    p.move('O3', rel + 0.4, [(1.0, 17.0)], 'jog')
    p.move('O2', rel + 0.2, [(-3.6, 18.0)], 'run')
    drib(p, 'O1', c + 0.95, c + 2.6, [(4.6, 19.6), (3.8, 17.4)], 'jog')
    return reg(p, end=r3(c + 3.2))


def c3_backdoor():
    """D1 jumps the V-cut (anticipates the catch spot) -> O1 goes behind him, long overhead pass up the sideline"""
    p = setup_mp('e2al19-c3-backdoor', 'E2AL-019 backdoor: D1 jumps the V-cut, O1 goes behind him')
    t1 = p.move('O1', 0.3, [(3.0, 21.2)], 'jog', tag='vcut-walk')
    p.spot('X1', t1 - 0.35, (4.15, 22.35))            # D1 jumps the V-cut: he steps into the catch lane
    p.mark('plant', t1)
    t2 = p.move('O1', t1 + 0.05, [(4.6, 19.0), (5.8, 14.2)], 'run', tag='backdoor')
    p.guard('X1', 'O1', t1 + 0.55)
    p.lag('X1', t1 + 0.5, t2, 0.6)
    rel = r3(t1 + 0.55)
    c = ib(p, 'O1', rel, lob=dict(arc=3.4, speed=11.0, lead=True, mark='long'))   # V2 SYS-2: arc 4.0 -> 3.4
    p.mark('catch', c)
    p.move('O3', rel + 0.3, [(-0.6, 15.6)], 'run')
    p.move('O2', rel + 0.2, [(-4.4, 17.2)], 'run')
    drib(p, 'O1', c + 0.45, c + 2.4, [(5.2, 10.0), (4.2, 7.0)], 'run')
    return reg(p, end=r3(c + 3.0))


# ============================================================================================================ chapter 4
def c4_inbound():
    """positioning: a step behind the line beside the backboard; ball high, pass fake to the left, pass right (away from
    D4's hands); receivers high"""
    p = setup_mp('e2al19-c4-inbound', 'E2AL-019 inbounder: step back, ball high, fake, pass away from the hands')
    p.move('O4', 0.2, [(1.75, 28.95)], 'adjust', tag='a step back')
    face(p, 'O4', 'O2', 0.9, 1.55)                     # pass fake to the left
    p.act('O4', {'type': 'chin', 'from': 0.5, 'to': 0.9})
    p.spot('X4', 1.0, (0.85, 27.1), vmax=3.0)            # D4's hands follow the fake
    p.mode('X4', 'onball', 1.75, man='O4')
    p.move('O2', 0.5, [(-3.0, 21.4)], 'jog')
    p.move('O2', 1.4, [(-3.7, 22.8)], 'cut')
    rel, c = vcut_catch(p, t0=0.35, sell=(3.3, 20.4), catch=(4.9, 22.3), rel_lead=0.55)
    p.move('O3', rel + 0.4, [(1.2, 17.2)], 'jog')
    p.move('O5', 0.6, [(-1.0, 11.0)], 'jog')
    return reg(p, end=r3(c + 1.6))


def c4_corner():
    """teaching: the catch in the corner = the trap waits (D1 + D4 trap, sideline and endline help them)"""
    p = setup_mp('e2al19-c4-corner', 'E2AL-019 mistake: catching in the corner, the trap is waiting')
    p.move('O1', 0.25, [(5.4, 24.6), (6.0, 26.0)], 'run', tag='drifts to the corner')
    rel = 1.25
    c = ib(p, 'O1', rel, step=(2.6, 25.4))
    p.trap2('X4', 'O1', rel + 0.15)
    p.spot('X1', 0.5, (4.9, 24.7), vmax=5.0)                 # he lets him go to the corner and stays up-court
    p.mode('X1', 'onball', c + 0.05, man='O1', front=1.0, shade=-0.7)
    p.chin('O1', c + 0.05, c + 2.6)
    face(p, 'O1', 'O4', c + 0.9, c + 1.6)
    p.trap(r3(c + 0.6), 'O1', 'X1', 'X4', until=c + 2.6)
    p.move('O3', rel + 0.4, [(1.8, 20.4)], 'jog')
    p.pb.update({'cornerCatch': True, 'endsInBackcourt': True})
    return reg(p, end=r3(c + 2.6))


# ============================================================================================================ chapter 5
SC_O1, SC_SCREEN = (2.2, 21.0), (2.3, 21.3)


def screen_setup(pid, title):
    p = setup_mp(pid, title, off={'O1': SC_O1})
    p.mode('X1', 'man', 0.0, deny=0.85)
    t1 = p.move('O1', 0.3, [(1.2, 20.1)], 'jog', tag='sets up the screen')      # walks D1 down and inside
    ts = p.move('O3', 0.2, [(1.6, 18.8), (2.4, 20.2), SC_SCREEN], 'run', tag='screen')                       # arrives, then stationary
    return p, t1, ts


def c5_screen():
    p, t1, ts = screen_setup('e2al19-c5-screen', 'E2AL-019 screen for the denied point guard: shoulder to shoulder, back to the ball')
    go = r3(max(t1, ts) + 0.35)                       # the guard WAITS for the screen
    t2 = p.move('O1', go, [(3.0, 20.55), (4.8, 22.3)], 'cut', tag='off the screen')
    hit = r3(go + 0.45)
    p.screen('O3', 'X1', ts, t2 + 0.4, contact=hit, hold=0.7)
    rel = r3(t2 - 0.55)
    c = ib(p, 'O1', rel)
    p.chin('O1', c + 0.02, c + 0.5)
    face(p, 'O1', 'rim', c + 0.3, c + 0.9)
    p.mark('catch', c)
    p.move('O3', t2 + 0.45, [(1.0, 18.2)], 'jog')
    drib(p, 'O1', c + 0.95, c + 2.4, [(4.6, 19.8)], 'jog')
    return reg(p, end=r3(c + 2.6))


def c5_switch():
    p, t1, ts = screen_setup('e2al19-c5-switch', 'E2AL-019 the defense switches the screen: the screener seals and slips')
    go = r3(max(t1, ts) + 0.35)
    t2 = p.move('O1', go, [(3.0, 20.55), (4.8, 22.3)], 'cut', tag='off the screen')
    hit = r3(go + 0.45)
    p.screen('O3', 'X1', ts, hit + 0.35, contact=None)
    p.switch('X3', 'O1', hit - 0.1, deny=0.85)
    p.switch('X1', 'O3', hit - 0.1, deny=0.85)
    p.lag('X1', hit - 0.1, hit + 2.2, 0.85)             # sealed on the screener's back
    t3 = p.move('O3', hit + 0.35, [(1.7, 23.9)], 'cut', tag='slip')
    rel = r3(t3 - 0.55)
    c = ib(p, 'O3', rel)
    p.chin('O3', c + 0.02, c + 0.5)
    face(p, 'O3', 'rim', c + 0.3, c + 0.9)
    p.mark('catch', c)
    drib(p, 'O3', c + 0.95, c + 2.3, [(1.4, 20.6)], 'jog')
    return reg(p, end=r3(c + 2.5))


# ============================================================================================================ chapter 6-7 (run-and-jump alignment, E2AL-018)
def rj_catch(pid, title, catch=(4.3, 23.6)):
    """E2AL-018 alignment: the first catch is conceded to O1 (D1 ~1 m, middle shoulder)"""
    p = setup_mp(pid, title, align='rj')
    p.mode('X1', 'onball', 0.0, man='O1', front=1.0, trail=False)    # concedes the catch: down-court, middle shoulder
    p.mode('X2', 'man', 0.0, deny=0, helpmax=2.8)
    p.mode('X3', 'man', 0.0, deny=0, helpmax=3.4)
    t = p.move('O1', 0.2, [catch], 'jog')
    c = ib(p, 'O1', r3(t - 0.45))
    p.chin('O1', c + 0.02, c + 0.5)
    face(p, 'O1', 'rim', c + 0.3, c + 0.85)
    p.mark('catch', c)
    p.mode('X1', 'man', c, deny=0, trail=True)
    return p, c


def c6_protect():
    p, c = rj_catch('e2al19-c6-protect', 'E2AL-019 protect the ball: chin, then dribble with the hand away from the defender')
    t1 = drib(p, 'O1', c + 0.9, c + 2.6, [(4.9, 21.2), (5.0, 19.3)], 'jog')
    sw = r3(c + 2.0)
    p.mode('X1', 'onball', sw, man='O1', shade=0.75, front=1.0)      # D1 changes sides (now on his right)
    p.lag('X1', sw, sw + 0.4, 0.3)
    t2 = drib(p, 'O1', t1 + 0.02, t1 + 2.0, [(3.4, 17.4), (2.0, 16.0)], 'jog')     # crossover in front, attacks the middle
    p.mode('X1', 'onball', t1 + 0.6, man='O1', shade=None)
    p.lag('X1', t1, t1 + 0.6, 0.45)
    p.move('O2', c + 0.5, [(5.5, 13.0)], 'run')
    p.move('O3', c + 0.6, [(-2.6, 15.5)], 'run')
    return reg(p, end=r3(t2 + 0.6))


def c7_pace():
    p, c = rj_catch('e2al19-c7-pace', 'E2AL-019 change of pace: slow down, he settles, crossover, burst')
    t1 = drib(p, 'O1', c + 0.9, c + 2.0, [(4.1, 21.2)], 'jog')
    t2 = drib(p, 'O1', t1 + 0.02, t1 + 1.0, [(3.95, 20.75)], 'walk')          # hesitation: the defender settles
    p.mark('hesitate', t1)
    t3 = drib(p, 'O1', t2 + 0.02, t2 + 1.5, [(2.6, 18.6), (0.8, 16.2)], 'run')    # crossover + burst
    p.mark('burst', t2)
    p.lag('X1', t2, t3, 0.5)
    p.move('O2', c + 0.8, [(5.4, 12.5)], 'run')
    p.move('O3', c + 0.6, [(-3.0, 15.0)], 'run')
    p.move('O5', c + 1.0, [(-2.2, 7.5)], 'jog')
    return reg(p, end=r3(t3 + 0.6))


def c7_retreat():
    p, c = rj_catch('e2al19-c7-retreat', 'E2AL-019 retreat dribble: pushed to the sideline, two dribbles back, attack again')
    t1 = drib(p, 'O1', c + 0.9, c + 2.2, [(5.4, 21.0), (6.1, 19.2)], 'jog')     # D1 pushes him to the sideline
    p.mark('sideline', t1)
    t2 = drib(p, 'O1', t1 + 0.02, t1 + 1.0, [(5.5, 20.6)], 'adjust')            # retreat: two dribbles back
    face(p, 'O1', 'rim', t1, t2 + 0.2)
    p.mark('retreat', t1)
    t3 = drib(p, 'O1', t2 + 0.25, t2 + 1.9, [(3.6, 18.6), (1.8, 16.4)], 'run')   # crossover, attack the middle
    p.lag('X1', t2, t3, 0.45)
    p.move('O2', c + 0.6, [(5.2, 12.8)], 'run')
    p.move('O3', c + 0.6, [(-2.6, 16.0)], 'run')
    p.move('O5', c + 1.2, [(-0.4, 9.4)], 'walk')                                # O5 drifts: D5 shadows him
    p.move('O5', c + 3.2, [(-1.4, 8.4)], 'walk')
    return reg(p, end=r3(t3 + 0.6))


# ============================================================================================================ chapter 8
def c8_ahead():
    p, c = rj_catch('e2al19-c8-ahead', 'E2AL-019 pass ahead: beat your man, look ahead, throw over the lane defender')
    t1 = drib(p, 'O1', c + 0.9, c + 2.2, [(3.4, 20.0), (2.2, 18.2)], 'run')
    p.lag('X1', c + 1.3, t1 + 0.8, 0.6)                                           # beaten
    p.mode('X1', 'man', c + 1.3, deny=0, hip=(0.9, -1.1))                         # trails behind the hip
    p.move('O2', c + 0.6, [(5.5, 14.6)], 'jog')
    p.move('O2', c + 2.0, [(5.3, 11.5), (4.8, 7.6)], 'run', tag='runs the lane')
    p.lag('X2', c + 0.6, c + 4.5, 0.7)                                            # O2 outruns his man
    p.mode('X2', 'man', c + 0.6, deny=0, helpmax=1.6)
    p.spot('X4', c + 1.0, (2.9, 13.2), vmax=5.5)                                 # a helper stands in the lane
    p.move('O3', c + 0.7, [(-3.4, 15.0), (-6.2, 6.6), CORNER], 'run', tag='wide to the corner')   # V3: spaced, not two wings
    p.move('O5', c + 1.2, [(-2.0, 5.0), (-2.85, 1.45)], 'jog', tag='close to the basket')         # V3: weak-side block, outside the lane
    rel = r3(t1 + 0.05)
    c2 = p.lob('O1', 'O2', rel, arc=3.4, speed=10.0, lead=True, mark='ahead')
    p.layup('O2', c2)
    return reg(p)


# ============================================================================================================ chapter 9 (run and jump)
def rj_attack(pid, title, pts=((4.9, 21.6), (5.05, 20.4)), until=2.2):
    """O1 catches, dribbles up the right side under control until c + until (the dribble ENDS there: pass, pick-up or
    retreat follow); D2 is the jumper (2.5-3 m off O2 towards the ball)"""
    p, c = rj_catch(pid, title)
    t1 = drib(p, 'O1', c + 0.85, c + until, list(pts), 'jog')
    return p, c, t1


def c9_jump():
    p, c, t1 = rj_attack('e2al19-c9-jump', 'E2AL-019 jump switch: see him leave, pass before he arrives')
    rel = r3(t1 + 0.02)                                  # the pass ends the dribble, before the jumper arrives
    p.move('O1', rel + 0.35, [(3.4, 18.8), (2.8, 15.6)], 'run')   # pass and go, inside the jumper
    tj = r3(rel - 0.5)                                   # dribbler ~4.5 m away: D2 leaves O2
    ta = p.jump('X2', 'O1', tj, ahead=1.1, travel=0.95)
    p.move('O2', tj + 0.1, [(3.4, 14.6), (2.2, 13.6)], 'cut', tag='open: his man left')
    c2 = p.lob('O1', 'O2', rel, arc=3.2, speed=10.0, lead=True, mark='ahead')
    p.switch('X1', 'O2', rel + 0.1)                      # SWITCH: the beaten defender runs to the jumper's man
    p.mode('X2', 'man', ta + 0.1, man='O1', deny=0)
    d = drib(p, 'O2', c2 + 0.4, c2 + 2.2, [(1.4, 10.0), (0.8, 7.6)], 'run')
    p.move('O3', c + 0.6, [(-3.4, 15.0), (-6.2, 6.6), CORNER], 'run', tag='wide to the corner')   # V3: one outside threat
    p.move('O5', c + 1.0, [(0.6, 5.4), INSIDE], 'jog', tag='close to the basket')                 # V3: one inside threat (outside the lane)
    p.claim(type='advantage', t=r3(c2 + 0.3), off=3, **{'def': 3})
    return reg(p, end=r3(d + 0.5))


def c9_ignore():
    """mistake 3: head down, keeps dribbling into the jumper; D1 traps from behind, D5 steps up and steals the pass"""
    p, c, t1 = rj_attack('e2al19-c9-ignore', 'E2AL-019 mistake: ignoring the approaching defender',
                         pts=((4.9, 21.6), (5.1, 19.6)), until=2.9)
    stop = t1                                            # runs into the jumper, picks up the ball
    tj = r3(stop - 1.0)
    ta = p.jump('X2', 'O1', tj, ahead=0.9, travel=0.95)
    p.trap2('X1', 'O1', stop - 0.2)
    p.trap(r3(stop + 0.3), 'O1', 'X2', 'X1', until=stop + 2.4)
    p.chin('O1', stop + 0.05, stop + 1.4)
    p.move('O2', tj + 0.5, [(4.6, 15.0)], 'jog')
    steal_t = r3(stop + 1.45)
    p.spot('X5', stop - 0.4, (4.85, 16.6), vmax=6.0)     # TRAP rule: D5 steps up to O2's lane
    p.steal('O1', 'X5', steal_t, style='overhead', fl=0.42, arc=2.9, over_trap=['X2', 'X1'])
    p.move('O3', c + 0.6, [(-2.6, 17.0)], 'jog')
    p.pb.update({'endsInBackcourt': True, 'mistake': 'ignores the jumper'})
    return reg(p, end=r3(steal_t + 1.4))


def c10_pivot():
    """trap on the catch (D1 + D4): pivot away, ball high, outlet behind (the inbounder) or the middle flash"""
    p = setup_mp('e2al19-c10-pivot', 'E2AL-019 double team on the catch: pivot away, ball high, find the outlet',
                 off={'O1': (3.9, 22.2)})
    t = p.move('O1', 0.25, [(5.0, 23.0)], 'jog')
    rel = r3(t - 0.5)
    c = ib(p, 'O1', rel, step=(2.0, 25.9))
    p.trap2('X4', 'O1', rel + 0.25)                       # after the inbound rule (thrower's defender -> help)
    p.mode('X1', 'onball', c - 0.3, man='O1', front=1.0, shade=-0.6)
    p.trap(r3(c + 0.5), 'O1', 'X1', 'X4', until=c + 2.6)
    p.chin('O1', c + 0.02, c + 0.7)
    p.move('O1', c + 0.7, [(5.25, 23.35)], 'adjust', tag='pivot away')      # <= 0.45 m: legal pivot, ball high
    face(p, 'O1', 'O4', c + 0.7, c + 1.4)
    face(p, 'O1', 'O3', c + 1.4, c + 1.9)
    p.move('O3', c + 0.4, [(0.4, 19.3), (1.7, 20.9)], 'cut', tag='flash')
    p.mode('X3', 'man', c, deny=0, helpmax=2.0)
    p.move('O4', c + 0.2, [(5.05, 26.5)], 'jog', tag='outlet behind the ball')
    rel2 = r3(c + 1.95)
    c2 = p.pass_('O1', 'O4', rel2, style='overhead', arc=3.4, fl=0.5, mark='outlet')     # short, over the trap
    p.ball[-1]['overTrap'] = ['X1', 'X4']
    p.mode('X4', 'man', c2, man='O4', deny=0, helpmax=2.5)
    p.mode('X1', 'man', rel2 + 0.1, man='O1', deny=0.9)
    p.chin('O4', c2 + 0.02, c2 + 0.5)
    p.move('O1', c2 + 0.3, [(3.0, 20.6), (1.6, 17.6)], 'run', tag='clears to the middle')
    p.move('O5', c + 2.2, [(0.6, 12.4)], 'jog')                                  # D5 follows
    d = drib(p, 'O4', c2 + 0.9, c2 + 2.6, [(5.3, 23.0), (4.6, 19.8)], 'jog')
    p.move('O2', c + 0.5, [(-3.6, 18.0)], 'run')
    return reg(p, end=r3(d + 0.5))


def c10_retreat():
    """the trap arrives on the dribble: a retreat dribble stretches it, then the pass over it to the open man"""
    p, c, t1 = rj_attack('e2al19-c10-retreat', 'E2AL-019 retreat dribble stretches the trap, then pass over it',
                         pts=((4.9, 21.6), (5.05, 20.3)), until=2.4)
    t2 = drib(p, 'O1', t1 + 0.02, t1 + 1.2, [(4.75, 22.3)], 'adjust')            # the same live dribble, backwards
    face(p, 'O1', 'rim', t1, t2 + 0.2)
    p.mark('retreat', t1)
    tj = r3(t1 - 0.75)
    ta = p.jump('X2', 'O1', tj, ahead=0.95, travel=0.95)
    p.trap2('X1', 'O1', ta - 0.2)
    p.trap(r3(ta + 0.2), 'O1', 'X2', 'X1', until=t2 + 0.2)
    p.lag('X1', t1, t2, 0.35)
    p.lag('X2', t1, t2, 0.35)
    p.move('O2', tj + 0.2, [(4.3, 14.0)], 'run')                                  # his man jumped: open
    p.move('O3', c + 0.6, [(-2.0, 18.4)], 'jog')
    rel = r3(t2 + 0.05)
    c2 = p.lob('O1', 'O2', rel, arc=3.4, speed=9.0, mark='over')   # V2 SYS-2: arc 3.9 -> 3.4
    p.mode('X1', 'man', rel + 0.15, man='O1', deny=0)
    p.mode('X2', 'man', rel + 0.15, man='O2', deny=0)
    d = drib(p, 'O2', c2 + 0.85, c2 + 2.2, [(3.2, 10.5), (2.0, 8.0)], 'run')
    return reg(p, end=r3(d + 0.5))


# V3 (owner 20 Dec 2026 14:32Z): the 3 v 2 is SPACED. The ball attacks the middle and makes the top defender stop him,
# O3 runs WIDE to the corner (outside threat), O5 stays CLOSE TO THE BASKET on the opposite block, outside the lane
# (inside threat). The back defender (X5) cannot cover both: the reads are his choice. Never two attackers on similar
# outside spots.
TOP_STOP = (0.9, 7.0)              # where the ball handler is stopped (inside the arc, top of the key)
X3_STOP = (0.0, 5.9)               # the top defender, between the ball and the rim (shades the middle)


def c11_base(pid, title, path=((1.3, 9.6), TOP_STOP)):
    """the game-speed possession up to the 3 v 2: V-cut, catch, change of pace, D2 jumps, pass ahead before he arrives,
    O2 attacks the middle; O3 sprints wide to the corner, O5 sprints to the rim side. X3 steps up to stop the ball
    (unless the variant says otherwise), X1 and X2 trail the play (beaten by the jump / the switch)."""
    p = setup_mp(pid, title, align='rj', off={'O1': (4.3, 23.2), 'O5': (1.8, 9.4)})
    p.mode('X1', 'man', 0.0, deny=0.9)
    p.mode('X2', 'man', 0.0, deny=0, helpmax=2.8)
    p.mode('X3', 'man', 0.0, deny=0, helpmax=3.4)
    t1 = p.move('O1', 0.2, [(3.8, 21.0)], 'jog', tag='vcut-walk')
    t2 = p.move('O1', t1 + 0.06, [(4.7, 23.4)], 'cut', tag='vcut-explode')
    p.lag('X1', t1 - 0.05, t2 + 0.2, 0.5)
    c = ib(p, 'O1', r3(t2 - 0.55))
    p.mode('X1', 'man', c - 0.2, deny=0)
    p.chin('O1', c + 0.02, c + 0.5)
    face(p, 'O1', 'rim', c + 0.3, c + 0.85)
    p.mark('catch', c)
    a = drib(p, 'O1', c + 0.85, c + 1.8, [(4.6, 21.8)], 'jog')
    b = drib(p, 'O1', a + 0.02, a + 0.8, [(4.5, 21.45)], 'walk')                # change of pace
    p.mark('hesitate', a)
    e = drib(p, 'O1', b + 0.02, b + 1.1, [(4.2, 19.6)], 'run')                   # burst
    p.lag('X1', b, e + 0.5, 0.45)
    rel = r3(e + 0.02)
    p.move('O1', rel + 0.35, [(3.0, 18.4), (2.8, 16.2)], 'run')                  # pass and follow (the trailer)
    tj = r3(rel - 0.5)
    ta = p.jump('X2', 'O1', tj, ahead=1.1, travel=0.95)
    p.move('O2', tj - 0.3, [(4.0, 13.8), (2.2, 12.3)], 'cut')
    c2 = p.pass_('O1', 'O2', rel, style='chest', lead=True, mark='ahead')
    p.switch('X1', 'O2', rel + 0.15)                                             # the switch is late: he trails behind
    p.spot('X1', c2 + 0.2, (2.1, 11.2), vmax=5.0)                                 # beaten: chases from behind, out of the play
    p.spot('X1', c2 + 1.7, (2.4, 10.4), vmax=2.0)                                 # keeps jogging back, too late to matter
    p.mode('X2', 'man', ta + 0.1, man='O1', deny=0)
    # the two other attackers SPACE the 3 v 2: one wide (corner), one close to the basket
    p.move('O3', 0.8, [(-4.2, 17.0)], 'jog')                                       # weak side, level with the ball
    p.move('O3', 5.7, [(-5.2, 12.6), (-6.4, 6.2), CORNER], 'run', tag='wide to the corner')   # sprints WIDE as the ball goes ahead
    p.move('O5', 1.0, [(2.2, 8.0)], 'jog')
    p.move('O5', 6.9, [(2.75, 4.4), INSIDE], 'run', tag='close to the basket')     # rim side, outside the lane
    d = drib(p, 'O2', c2 + 0.3, c2 + 2.3, list(path), 'run', mark='attack')   # attacks the middle
    p.claim(type='advantage', t=r3(c2 + 0.5), off=3, **{'def': 2})
    p.mark('threes', r3(d - 0.6))
    p.pb.update({'spacing32': {'ball': 'O2', 'corner': 'O3', 'inside': 'O5', 'top': 'X3', 'back': 'X5'}})
    return p, c2, d


def stop_ball(p, c2, d):
    """X3 leaves the wing and steps up: he stops the ball at the top of the key"""
    p.spot('X3', c2 + 0.5, X3_STOP, vmax=5.6)


def c11_game():
    """read 1 (and the game-speed possession): the back defender protects the basket and the inside man -> kick to the
    corner, catch and shoot. X5 closes out late (the pass is faster than his run)."""
    p, c2, d = c11_base('e2al19-c11-game', 'E2AL-019 game speed: beat the jump, spaced 3 v 2, back defender stays home, kick to the corner')
    stop_ball(p, c2, d)
    p.spot('X5', c2 + 0.3, (1.55, 2.35), vmax=5.5)                     # protects the rim, on the inside man's high side
    rel = r3(d + 0.05)
    c3 = p.pass_('O2', 'O3', rel, style='chest', mark='extra')         # skip to the corner (~9.5 m)
    p.spot('X5', rel + 0.25, (-5.55, 2.05), vmax=5.8)                  # closes out late
    p.mode('X3', 'spot', rel + 0.3, at=(-1.8, 4.6), vmax=4.0)
    p.mark('read', rel)
    p.shot('O3', r3(c3 + 0.45), make=True, three=True)
    p.claim(type='open', at='extra_c', player='O3', min=4.0, says='corner open on the catch')
    return reg(p)


def c11_inside():
    """read 2: the back defender runs out to the corner -> the inside man is free: pass inside, layup"""
    p, c2, d = c11_base('e2al19-c11-inside', 'E2AL-019 spaced 3 v 2, read 2: the back defender runs to the corner, pass inside')
    stop_ball(p, c2, d)
    p.spot('X5', c2 + 0.3, (1.55, 2.35), vmax=5.5)
    p.spot('X5', d - 0.75, (-5.4, 2.1), vmax=6.2)                       # leaves early to take the corner
    rel = r3(d + 0.05)
    c3 = p.pass_('O2', 'O5', rel, style='bounce', mark='extra')        # bounce pass past X3's hip
    p.mark('read', rel)
    p.layup('O5', c3)
    p.mode('X3', 'spot', rel + 0.35, at=(1.2, 3.6), vmax=4.5)          # turns and chases: too late
    p.claim(type='open', at='extra_c', player='O5', min=2.0, says='inside man open on the catch')
    return reg(p)


def c11_drive():
    """read 3: nobody stops the ball (X3 stays out with the corner, X5 stays on the inside man) -> keep attacking: layup"""
    p, c2, d = c11_base('e2al19-c11-drive', 'E2AL-019 spaced 3 v 2, read 3: nobody stops the ball, keep attacking the rim',
                        path=((1.3, 9.6), (0.75, 6.6), (0.45, 3.9)))
    p.spot('X3', c2 + 0.6, (-4.6, 3.6), vmax=5.0)                       # sinks to the corner side: does not step up
    p.spot('X5', c2 + 0.3, (2.2, 2.05), vmax=5.5)                       # stays attached to the inside man
    p.mark('read', r3(p.marks['attack'] + 1.9))                         # passes the top of the key: nobody in front
    p.spot('X5', d - 0.2, (1.55, 2.2), vmax=4.0)                        # late help: the layup is already up
    p.layup('O2', d)                                                    # the live dribble continues to the rim
    p.claim(type='open', at='read', player='O2', min=2.0, says='nobody stops the ball')
    return reg(p)


def c11_recover():
    """the defense has recovered: no forced shot, set up the half-court offense"""
    p, c = rj_catch('e2al19-c11-recover', 'E2AL-019 the defense recovers: set up the half-court offense')
    p.mode('X2', 'man', 0.0, deny=0, helpmax=1.4)
    p.mode('X3', 'man', 0.0, deny=0, helpmax=1.4)
    t1 = drib(p, 'O1', c + 0.85, c + 4.6, [(3.6, 17.0), (1.2, 10.2)], 'jog')
    p.move('O2', c + 0.6, [(5.2, 7.2)], 'run')
    p.move('O3', c + 0.6, [(-5.2, 7.4)], 'run')
    p.move('O5', c + 1.0, [(-2.8, 2.6)], 'jog')                       # V2: low block OUTSIDE the lane (3 s)
    p.move('O4', c + 0.6, [(-1.2, 15.0), (-0.6, 6.4)], 'run')
    c2 = p.pass_('O1', 'O2', t1 + 0.05, style='chest', mark='set')
    p.chin('O2', c2 + 0.02, c2 + 0.6)
    p.pb.update({'halfcourt': True})
    return reg(p, end=r3(c2 + 1.3))


# ============================================================================================================ chapter 12 (common mistakes)
def m1_pickup():
    p, c, t1 = rj_attack('e2al19-m1-pickup', 'E2AL-019 mistake 1: picking up the dribble too early', pts=((4.9, 21.6),), until=1.9)
    stop = t1
    p.chin('O1', stop + 0.05, stop + 2.8)
    p.mode('X1', 'onball', stop, man='O1', front=0.95)
    p.mode('X2', 'trapper', stop + 0.2, man='O1', side=1.0)
    p.trap(r3(stop + 0.9), 'O1', 'X1', 'X2', until=stop + 2.8)
    p.mode('X3', 'man', stop + 0.2, man='O3', deny=0.9)
    p.mode('X5', 'deny', stop + 0.2, man='O5', deny=0.9)
    p.move('O2', c + 1.0, [(5.0, 15.0)], 'jog')
    p.pb.update({'endsInBackcourt': True, 'mistake': 'dead dribble'})
    return reg(p, end=r3(stop + 2.8))


def m2_sideline():
    p, c = rj_catch('e2al19-m2-sideline', 'E2AL-019 mistake 2: dribbling to the sideline with no escape')
    t1 = drib(p, 'O1', c + 0.85, c + 3.0, [(5.6, 20.8), (6.45, 17.6)], 'jog')
    p.mode('X1', 'onball', c + 0.9, man='O1', front=1.0, shade=-0.8)
    p.trap2('X1', 'O1', t1 - 0.5)                                                # D1 closes the back / middle side
    p.trap2('X2', 'O1', t1 - 0.9, front=True)                                    # the jumper closes the front
    p.trap(r3(t1), 'O1', 'X1', 'X2', until=t1 + 1.8)
    p.ball[-1]['to'] = r3(t1)
    p.chin('O1', t1 + 0.05, t1 + 1.8)
    p.move('O2', c + 0.6, [(4.4, 14.2)], 'jog')
    p.pb.update({'endsInBackcourt': True, 'mistake': 'sideline'})
    return reg(p, end=r3(t1 + 1.8))


def m4_angle():
    """mistake 4: the receiver drifts away from the ball (back to the court): D1 jumps the lane and steals"""
    p = setup_mp('e2al19-m4-angle', 'E2AL-019 mistake 4: poor receiving angle, the pass is stolen')
    t = p.move('O1', 0.25, [(4.4, 21.0), (5.0, 19.6)], 'jog', tag='drifts away')
    p.spot('X1', 0.7, (3.95, 21.55), vmax=5.0)
    p.spot('X4', 0.0, (0.55, 27.55), vmax=3.0)
    rel = 1.35
    c = p.steal('O4', 'X1', rel, style='chest', fl=0.62)
    p.oob = [o for o in p.oob if o['player'] != 'O4'] + [{'player': 'O4', 'to': 99.0}]
    p.events.append({'type': 'throw-in', 't': r3(rel), 'from': 'O4', 'to': 'X1'})
    p.mark('inbound', rel)
    p.move('O3', 0.6, [(1.0, 18.6)], 'jog')
    p.pb.update({'inbound': False, 'mistake': 'poor angle'})
    return reg(p, end=r3(c + 1.5))


def m5_force():
    """mistake 5: trapped on the catch, forces a pass into the middle through D3's lane: intercepted"""
    p = setup_mp('e2al19-m5-force', 'E2AL-019 mistake 5: forcing a pass under pressure',
                 off={'O1': (3.9, 22.2)})
    t = p.move('O1', 0.25, [(5.0, 23.0)], 'jog')
    rel = r3(t - 0.5)
    c = ib(p, 'O1', rel, step=(2.0, 25.9))
    p.mode('X4', 'trapper', rel + 0.1, man='O1')
    p.mode('X1', 'onball', c - 0.3, man='O1', front=1.0, shade=-0.6)
    p.trap(r3(c + 0.5), 'O1', 'X1', 'X4', until=c + 1.5)
    p.chin('O1', c + 0.02, c + 1.0)
    p.move('O3', c + 0.2, [(1.6, 19.2)], 'jog')
    p.spot('X3', c + 0.5, (2.75, 20.25), vmax=5.0)        # D3 reads the forced pass and jumps the lane
    st = r3(c + 1.15)
    p.steal('O1', 'X3', st, style='overhead', fl=0.5, arc=3.2, over_trap=['X1', 'X4'])
    p.pb.update({'endsInBackcourt': True, 'mistake': 'forced pass'})
    return reg(p, end=r3(st + 1.6))


PLAYS = [c2_align, c2_long, c3_vcut, c3_backdoor, c4_inbound, c4_corner, c5_screen, c5_switch, c6_protect, c7_pace,
         c7_retreat, c8_ahead, c9_jump, c9_ignore, c10_pivot, c10_retreat, c11_game, c11_inside, c11_drive, c11_recover, m1_pickup, m2_sideline,
         m4_angle, m5_force]

if __name__ == '__main__':
    for f in PLAYS:
        if ONLY and not any(o in f.__name__ for o in ONLY):
            continue
        f()
    idx = os.path.join(HERE, 'plays-index.json')
    old = json.load(open(idx)) if (ONLY and os.path.exists(idx)) else {}
    old.update(ALL)
    json.dump(old, open(idx, 'w'), indent=1)
    print(len(ALL), 'plays')
