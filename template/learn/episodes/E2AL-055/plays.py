#!/usr/bin/env python3
"""E2A LEARN 055 - PRESS BREAK USING THE INBOUNDER: every play of the lesson (game speed; the edit remaps time).

Expands the three press-break lessons (E2AL-006 diamond, E2AL-011 2-2-1, E2AL-019 man-to-man) around ONE player, the
inbounder O4. Built only with the shared kits, unchanged:
    diamond 1-2-1-1   learn/lib/pressbreak.py (setup_pb, PBPlay: E2AL-005 press.py rules)
    2-2-1             learn/lib/pb221.py      (setup221pb, PB221Play: E2AL-010 press221.py rules)
    man-to-man        learn/lib/manpress.py   (setup_mp, MPPlay: defenders COMPUTED from rules by defend())
Inbounder rules of this lesson (FIBA Art. 17 / 23 / 33) are checked by learn/lib/validate_inb.py (new, additive):
designated throw-in (<= 1 m sideways), made-basket throw-in (may run the endline), the thrower never touches the ball
before another player, he is INSIDE the court before any catch after the throw-in, legal (stationary) screens.

Numbering: O4 inbounder, O1 right receiver, O2 left receiver, O3 middle, O5 deep. Coach frame: offence attacks y = 0,
centre line y = 14, throw-in from behind y = 28, sx > 0 = right.

  python3 learn/episodes/E2AL-055/plays.py        -> template/tactical/plays/e2al55-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, catmull, arclen  # noqa: E402
from pressbreak import setup_pb, vcut, PBPlay  # noqa: E402
from pb221 import setup221pb, press221_spots  # noqa: E402
from manpress import setup_mp  # noqa: E402

ALL = {}
LEGS = True
# V3 (owner 20 Dec): a defender who has arrived and does not need to move keeps a STABLE stance: the press kit's
# alive() shuffle (0.4 m every 0.5 s, read as constant steps / turns) becomes a small slow weight shift (opt-in attrs).
PBPlay.alive_amp, PBPlay.alive_period = 0.12, 1.4
ONLY = sys.argv[1:]
D_CATCH = (4.9, 21.1)            # diamond: good first catch (right), high, off the sideline (E2AL-006)
Z_CATCH = (4.6, 22.9)            # 2-2-1: first catch right (E2AL-011)
SAFE = (2.2, 25.4)
POP_OPEN = (5.9, 22.9)            # V3: screener's pop after the ball handler attacks the middle (open right side)               # inbounder after stepping in: behind the ball, toward the middle


def reg(p, mistake=None, system='', inb=None, **meta):
    """finish + write. inb = pbMeta['inbounder'] for validate_inb.py ({'throwIn': 'made-basket'|'designated', ...})"""
    if mistake:
        p.flags['mistake'] = mistake
    p.pb['inbounder'] = {'player': 'O4', 'throwIn': 'made-basket', **p.pb.get('inbounder', {}), **(inb or {})}
    if mistake:
        p.pb['inbounder']['mistake'] = mistake
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    if hasattr(p, 'defend'):
        p.defend()
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'system': system,
                  **({'mistake': mistake} if mistake else {}), **meta}
    d = p.write()
    if LEGS:   # V3 (owner 20 Dec, legs): opt-in engine leg fix of E2AL-006 V4 (library33/compile33/motion33)
        d['v33legs'] = True
        json.dump(d, open(os.path.join(HERE, '..', '..', '..', 'tactical', 'plays', p.pid + '.json'), 'w'), indent=1)
    return p


def drib(p, pid, t0, t1, pts, kind='run', mark=None, vavg=2.6):
    """live dribble that starts when the player's previous move has ended (no overlap); vavg caps the average speed
    (man-press plays: 2.5 m/s, as E2AL-019)"""
    s0 = max(t0, p.m[pid].t + 0.02)
    L = arclen(catmull([p.m[pid].pos] + [tuple(q) for q in pts]))[-1]
    dur = max(t1 - t0, 1.875 * L / 6.2, L / vavg if vavg else 0)
    return p.dribble(pid, r3(s0), r3(s0 + dur), pts, kind, mark=mark)


def chin(p, pid, t0, t1):
    p.act(pid, {'type': 'chin', 'from': r3(t0), 'to': r3(t1)})


def face(p, pid, who, t0, t1):
    p.act(pid, {'type': 'face', 'face': who, 'from': r3(t0), 'to': r3(t1)})


def dia_catch(p, t0=0.15, step=SAFE, react=None, extra=None, catch=D_CATCH):
    """diamond: O1 V-cut -> throw-in -> catch facing the court (E2AL-006 good_catch); O4 steps in to `step`"""
    t_go = vcut(p, 'O1', t0, catch, sell=1.2) - 0.55
    rel = r3(max(0.9, t_go))
    c = p.inbound('O4', 'O1', rel, style='overhead', step_in=step)
    p.trap_at(rel, catch, 1, react=react, extra=extra)
    face(p, 'O1', 'rim', c + 0.05, c + 0.55)
    p.mark('catch', c)
    p.mark('eight_start', c)
    return rel, c


def z_catch(p, t0=0.15, spot=Z_CATCH, step=SAFE, react=None, over=None):
    """2-2-1: the receiver steps to the catch (no denial), throw-in, the press goes CATCH (E2AL-011 first_catch)"""
    arr = p.move('O1', t0, [spot], 'jog', tag='to the catch')
    rel = r3(max(0.9, arr - 0.45))
    c = p.inbound('O4', 'O1', rel, style='chest', step_in=step)
    p.press(rel, 'CATCH', 1, react=react, over=over)
    x5 = (over or {}).get('X5') or press221_spots('CATCH', 1)['X5']
    p.move('X5', r3(c + 0.1), [(r3(x5[0] + 0.5), r3(x5[1] - 0.3))], 'drift', tag='shades with the catch')
    face(p, 'O1', 'rim', c + 0.05, c + 0.55)
    p.mark('catch', c)
    p.mark('eight_start', c)
    return rel, c


def m_catch(p, t0=0.3, sell=(3.0, 19.9), catch=(4.6, 22.6), step=(2.3, 25.6), rel_lead=0.62):
    """man-to-man: O1 V-cut vs denial, X1 beaten at the plant (E2AL-019 vcut_catch); O4 steps in"""
    t1 = p.move('O1', t0, [sell], 'jog', tag='vcut-walk')
    t2 = p.move('O1', t1 + 0.06, [catch], 'cut', tag='vcut-explode')
    p.lag('X1', t1 - 0.05, t2 + 0.2, 0.5)
    rel = r3(t2 - rel_lead)
    c = p.inbound('O4', 'O1', rel, style='chest', step_in=step)
    chin(p, 'O1', c + 0.02, c + 0.55)
    face(p, 'O1', 'rim', c + 0.3, c + 0.9)
    p.mark('catch', c)
    p.mark('eight_start', c)
    return rel, c


# ============================================================================================================ chapter 1
def c1_static():
    """MISTAKE: the inbounder stays out of bounds after the throw-in. The trap closes on O1: no pass behind the ball."""
    p = setup_pb('e2al55-c1-static', 'E2AL-055 the forgotten player: the inbounder stays out of bounds, the trap has no outlet')
    rel, c = dia_catch(p, step=None)
    p.oob[-1]['to'] = 999.0                       # legal to stand there, but useless: he cannot receive the ball out of bounds
    p.move('O4', rel + 0.5, [(1.9, 28.85)], 'adjust', tag='stays out of bounds')
    p.move('O2', rel + 0.4, [(-4.6, 22.6)], 'jog')
    p.move('O3', rel + 0.3, [(0.4, 18.6)], 'adjust')
    p.trap_at(r3(c + 0.35), D_CATCH, 1, tight=True)
    p.trap(r3(c + 0.9), 'O1', 'X1', 'X2', until=r3(c + 3.0))
    chin(p, 'O1', c + 0.6, c + 3.0)
    face(p, 'O1', 'O4', c + 1.2, c + 1.9)
    p.mark('nobody', c + 1.3)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='stay-out', system='diamond', end=r3(c + 3.0))


def c1_active():
    """the inbounder steps in at once to an angle behind the ball: the trap loads, the ball goes back before it closes"""
    p = setup_pb('e2al55-c1-active', 'E2AL-055 the active inbounder: steps in to an angle, the ball always has a way back')
    rel, c = dia_catch(p, step=(2.6, 24.9))
    p.move('O2', rel + 0.4, [(-4.6, 22.6)], 'jog')
    p.move('O3', rel + 0.3, [(-0.9, 18.3)], 'adjust')
    t2 = r3(c + 0.8)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    p.press(t2, 'BACK', 1, over={'X3': (2.0, 23.9), 'X1': (-1.7, 22.6), 'X2': (5.2, 20.1), 'X4': (0.2, 19.6), 'X5': (0.0, 9.5)},
            kinds={'X3': 'run'}, react={'X1': 1.2})   # V2: 0.9 -> 1.2, X1/X3 crossed (0.29 m) once the SYS-2 throw-in landed 0.5 s earlier
    face(p, 'O4', 'rim', c2 + 0.05, c2 + 0.6)
    p.mark('sees', c2 + 0.4)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, system='diamond', end=r3(c2 + 1.8))


# ============================================================================================================ chapter 2
def c2_designated():
    """designated throw-in (after a violation): the thrower stays inside 1 m sideways, may step back; then steps in"""
    p = setup_mp('e2al55-c2-designated', 'E2AL-055 designated throw-in: one metre sideways at most, he may step back')
    p.move('O4', 0.2, [(1.75, 29.15)], 'adjust', tag='a step back')
    p.move('O4', 0.9, [(1.15, 29.15)], 'adjust', tag='sideways, inside one metre')
    rel, c = m_catch(p, t0=0.4)
    p.move('O3', rel + 0.4, [(1.0, 17.4)], 'jog')
    p.move('O2', rel + 0.2, [(-3.6, 19.0)], 'run')
    face(p, 'O4', 'rim', c + 0.9, c + 1.5)
    return reg(p, system='man', inb={'throwIn': 'designated', 'spot': [1.35, 28.75]}, end=r3(c + 1.9))


def c2_run():
    """after a made basket: the inbounder runs the endline away from his defender (D1 of the diamond), new angle, throw-in
    to the left receiver, then steps in"""
    p = setup_pb('e2al55-c2-run', 'E2AL-055 after a made basket: run the endline away from the defender, new angle')
    t1 = p.move('O4', 0.25, [(0.2, 28.85), (-2.2, 28.85)], 'run', tag='runs the endline')
    p.move('X1', 0.55, [(-0.9, 27.3)], 'shuffle', tag='follows late')
    t_go = vcut(p, 'O2', 0.35, (-4.9, 21.1), sell=1.2) - 0.55
    rel = r3(max(t1 + 0.25, t_go))
    c = p.inbound('O4', 'O2', rel, style='overhead', step_in=(-2.4, 25.2))
    p.trap_at(rel, (-4.9, 21.1), -1)
    face(p, 'O2', 'rim', c + 0.05, c + 0.55)
    p.move('O1', rel + 0.4, [(4.4, 22.4)], 'jog')
    p.move('O3', rel + 0.3, [(0.9, 17.2)], 'adjust')
    p.mark('catch', c)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, system='diamond', end=r3(c + 1.9))


# ============================================================================================================ chapter 3
def c3_return():
    """2-2-1: O4 steps in behind the ball, slightly toward the middle; the trap starts to close on O1's dribble; the ball
    goes back BEFORE it closes; the trappers turn, the front line runs; O4 faces up: middle and weak side open"""
    p = setup221pb('e2al55-c3-return', 'E2AL-055 the safety outlet: pass back before the trap closes, the pressure moves')
    rel, c = z_catch(p, step=(2.4, 25.3))
    d0 = r3(c + 0.35)
    e = drib(p, 'O1', d0, d0 + 1.4, [(5.4, 20.8)], 'jog', mark='one_side')
    p.press(d0 + 0.3, 'CATCH', 1, over={'X1': (4.3, 20.0), 'X2': (1.4, 20.0), 'X3': (5.4, 17.4), 'X4': (1.2, 15.2), 'X5': (1.8, 8.6)})
    p.mark('trap_coming', d0 + 0.5)
    p.move('O4', p.m['O4'].t + 0.05, [(2.8, 23.8)], 'jog', tag='outlet behind')
    p.move('O2', rel + 0.5, [(-4.8, 22.0)], 'jog', tag='weak side')
    p.move('O3', rel + 0.4, [(-0.6, 18.6)], 'adjust')
    t2 = r3(e + 0.1)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    p.press(t2, 'BACK', 1, over={'X1': (3.2, 22.0), 'X2': (-1.0, 21.4), 'X3': (3.6, 16.6), 'X4': (-2.4, 16.4), 'X5': (0.4, 8.2)})
    face(p, 'O4', 'rim', c2 + 0.05, c2 + 0.6)
    p.move('O3', c2 - 0.2, [(-1.2, 19.0)], 'adjust')
    p.mark('open', c2 + 0.5)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, system='2-2-1', end=r3(c2 + 2.0))


# ============================================================================================================ chapter 4
def c4_rev_dia():
    """diamond: back to the inbounder, one touch across; D1 chases, the far wing sprints; O2 attacks the gap, ball ahead"""
    p = setup_pb('e2al55-c4-rev-dia', 'E2AL-055 reversal vs the diamond: back, one touch across, attack the gap', off={'O2': (-3.6, 22.6)})
    rel, c = dia_catch(p)
    p.move('O4', p.m['O4'].t + 0.02, [(3.4, 25.6)], 'jog', tag='safety outlet')
    p.move('O2', rel + 0.4, [(-5.0, 23.6)], 'jog', tag='reversal spot')
    p.move('O3', rel + 0.3, [(-0.6, 18.4)], 'jog')
    t2 = r3(c + 0.55)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    p.press(t2, 'BACK', 1, over={'X3': (2.0, 23.9), 'X1': (-1.7, 22.6), 'X2': (5.6, 19.9), 'X4': (0.2, 19.6), 'X5': (0.0, 9.5)},
            kinds={'X3': 'run'}, react={'X1': 0.6})   # V2: 0.9 -> 0.6, X1/X3 0.6 m apart (validate 0.8 m) after the SYS-2 throw-in
    t3 = r3(c2 + 1.0)
    face(p, 'O4', 'O2', c2 + 0.05, t3)                 # eyes already on the weak side
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='across')
    p.press(t3, 'SKIP', 1, over={'X3': (-2.6, 23.4), 'X1': (-3.0, 21.2), 'X4': (-3.6, 17.6), 'X2': (0.4, 20.8), 'X5': (-2.2, 6.6)},
            kinds={'X3': 'sprint', 'X1': 'sprint'})
    d0 = r3(c3 + 0.25)
    e = drib(p, 'O2', d0, d0 + 1.8, [(-5.6, 18.6), (-5.3, 16.4)], 'run', mark='attack')
    p.move('O3', t3 + 0.2, [(-2.0, 12.2)], 'cut')
    p.move('O5', t3, [(-3.4, 8.4)], 'run')
    p.move('O1', t3 + 1.0, [(3.8, 18.0), (4.4, 15.6)], 'run')
    p.move('O4', c3 + 0.4, [(1.2, 22.8)], 'jog', tag='trails behind the ball')
    c4 = p.pass_('O2', 'O3', r3(e + 0.1), 'chest', mark='ahead')
    p.mark('front', c4)
    return reg(p, system='diamond', end=r3(c4 + 1.4))


def c4_rev_221():
    """2-2-1: back, across before the front line slides; the far lane opens"""
    p = setup221pb('e2al55-c4-rev-221', 'E2AL-055 reversal vs the 2-2-1: across before the front line slides')
    rel, c = z_catch(p)
    d0 = r3(c + 0.35)
    e = drib(p, 'O1', d0, d0 + 1.3, [(5.4, 21.0)], 'jog', mark='one_side')
    p.press(d0 + 0.3, 'CATCH', 1, over={'X1': (4.4, 20.2), 'X2': (1.4, 20.0), 'X3': (5.4, 17.2), 'X4': (1.2, 15.2), 'X5': (1.8, 8.6)})
    p.move('O4', p.m['O4'].t + 0.05, [(2.8, 23.6)], 'jog', tag='outlet behind')
    p.move('O2', rel + 0.5, [(-4.8, 22.0)], 'jog', tag='weak side')
    p.move('O3', rel + 0.4, [(-0.6, 18.6)], 'adjust')
    t2 = r3(e + 0.1)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    face(p, 'O4', 'O2', c2 + 0.05, c2 + 0.75)
    p.press(t2, 'BACK', 1, over={'X1': (3.0, 22.2), 'X2': (-1.0, 21.4), 'X3': (3.6, 16.6), 'X4': (-2.4, 16.4), 'X5': (0.4, 8.2)})
    t3 = r3(c2 + 0.8)
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='across')
    p.press(t3, 'REVERSE', -1, react={'X2': 0.3, 'X1': 0.3}, kinds={'X1': 'run'})
    p.mark('slide', t3 + 0.3)
    p.move('O5', t3, [(-4.8, 11.0)], 'run', tag='far lane')
    p.move('O3', t3 + 0.2, [(-2.0, 18.4)], 'cut')
    p.move('O4', c3 + 0.3, [(0.6, 23.6)], 'jog', tag='stays behind the ball')
    d1 = r3(c3 + 0.25)
    e2 = drib(p, 'O2', d1, d1 + 1.6, [(-5.4, 19.0), (-5.6, 15.6)], 'run', mark='attack')
    c4 = p.pass_('O2', 'O5', r3(e2 + 0.05), 'chest', mark='forward')
    p.move('X4', d1 + 0.3, [(-4.4, 13.6)], 'run')
    p.move('X5', e2 - 0.2, [(-2.6, 7.4)], 'shuffle')
    return reg(p, system='2-2-1', end=r3(c4 + 1.4))


def c4_denied():
    """2-2-1: the reversal is denied (the weak front defender jumps the lane): O4 holds, pivots, looks to the middle,
    O3 flashes into the gap, pass, face up"""
    p = setup221pb('e2al55-c4-denied', 'E2AL-055 reversal denied: hold, pivot, look to the middle, never force it')
    rel, c = z_catch(p)
    d0 = r3(c + 0.35)
    e = drib(p, 'O1', d0, d0 + 1.3, [(5.4, 21.0)], 'jog')
    p.press(d0 + 0.3, 'CATCH', 1, over={'X1': (4.4, 20.2), 'X2': (1.4, 20.0), 'X3': (5.4, 17.2), 'X4': (1.2, 15.2), 'X5': (1.8, 8.6)})
    p.move('O4', p.m['O4'].t + 0.05, [(2.8, 23.6)], 'jog', tag='outlet behind')
    p.move('O2', rel + 0.5, [(-4.8, 22.0)], 'jog', tag='weak side')
    p.move('O3', rel + 0.4, [(-1.4, 17.2)], 'adjust')
    t2 = r3(e + 0.1)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    # BACK, but the weak front defender jumps into the reversal lane (deny) instead of protecting the middle
    p.press(t2, 'BACK', 1, over={'X1': (3.4, 22.6), 'X2': (-2.9, 22.4), 'X3': (3.4, 16.8), 'X4': (-2.6, 16.6), 'X5': (0.2, 8.4)},
            kinds={'X2': 'run'})
    p.mark('denied', c2 + 0.2)
    face(p, 'O4', 'O2', c2 + 0.05, c2 + 0.5)
    p.move('O4', c2 + 0.5, [(2.55, 23.75)], 'adjust', tag='pivot')
    face(p, 'O4', 'O3', c2 + 0.6, c2 + 1.3)
    p.move('O3', c2 + 0.1, [(0.2, 19.4)], 'cut', tag='flash to the middle')
    t3 = r3(c2 + 1.2)
    c3 = p.pass_('O4', 'O3', t3, 'chest', mark='middle')
    p.press(t3, 'MIDDLE_STAY', 1, react={'X1': 0.25, 'X2': 0.25}, over={'X3': (1.6, 15.8), 'X4': (-1.4, 15.8)})
    face(p, 'O3', 'rim', c3 + 0.05, c3 + 0.55)
    p.move('O2', t3 + 0.2, [(-5.4, 16.4)], 'run')
    p.move('O1', t3 + 0.2, [(5.2, 16.8)], 'run')
    p.pb.update({'endsInBackcourt': True})
    return reg(p, system='2-2-1', end=r3(c3 + 1.6))


# ============================================================================================================ chapter 5
def middle_inb(pid, title, replace=True):
    """2-2-1: nobody in the middle (O3 deep left). The inbounder steps in, then cuts into the gap behind the front line
    and catches facing up the floor. replace=True: O2 rotates back as the new safety; False = MISTAKE no safety: O1 is
    trapped with no pass behind him."""
    p = setup221pb(pid, title, off={'O3': (-3.4, 14.8)})
    rel, c = z_catch(p, step=(2.0, 25.6))
    tc = r3(c + 0.6)
    arr = p.move('O4', tc, [(1.8, 21.6), (1.0, 18.4)], 'cut', tag='into the middle gap')
    p.mark('cut', tc)
    p.move('O3', rel + 0.3, [(-4.2, 13.6)], 'adjust')
    p.move('O5', rel + 0.3, [(-0.8, 9.6)], 'adjust')
    if replace:
        p.move('O2', tc + 0.2, [(-2.4, 23.4), (0.8, 24.8)], 'run', tag='replaces him: new safety')
        t2 = r3(arr - 0.35)
        c2 = p.pass_('O1', 'O4', t2, 'chest', mark='middle')
        p.ball[-1]['overTrap'] = ['X1']                # over the front defender's hands
        p.press(t2, 'MIDDLE', 1, react={'X1': 0.5, 'X2': 0.35}, over={'X3': (1.4, 16.4), 'X4': (-1.0, 13.0)})
        p.act('O4', {'type': 'face', 'face': 'rim', 'from': r3(c2 + 0.05), 'to': r3(c2 + 0.55)})
        p.mark('faces', c2 + 0.3)
        p.move('O1', t2 + 0.3, [(5.4, 18.4)], 'run')
        p.move('O3', t2 + 0.1, [(-5.6, 10.6)], 'run')
        p.pb.update({'endsInBackcourt': True})
        return reg(p, system='2-2-1', end=r3(c2 + 1.6))
    # mistake: the middle is guarded (X2 drops on the cut), nobody behind the ball, the trap closes on O1
    p.move('O2', tc + 0.2, [(-4.8, 21.4)], 'jog')
    p.move('X2', tc + 0.15, [(-0.4, 19.6)], 'run', tag='drops on the cutter')
    d0 = r3(c + 0.8)
    e = drib(p, 'O1', d0, d0 + 1.4, [(5.6, 20.4)], 'jog')
    p.trap221(d0 + 0.3, (5.6, 20.4), 1, extra={'X2': (-0.3, 19.7)})
    p.trap(r3(e + 0.1), 'O1', 'X1', 'X3', until=r3(e + 2.4))
    chin(p, 'O1', e + 0.1, e + 2.4)
    face(p, 'O1', 'O4', e + 0.5, e + 1.2)
    p.mark('nobody', e + 0.6)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='no-safety', system='2-2-1', end=r3(e + 2.4))


# ============================================================================================================ chapter 6
def c6_gng(pid='e2al55-c6-gng', title='E2AL-055 give-and-go: pass, cut behind the defender, the return pass beats the press'):
    """man-to-man: after the throw-in D4 drops to help (E2AL-018 rule) and turns his head to the ball; O4 steps in and
    cuts hard up the floor behind him; return pass, O4 is past the press"""
    p = setup_mp(pid, title)
    rel, c = m_catch(p, step=(2.0, 26.6))
    p.move('O3', rel + 0.4, [(-1.6, 16.6)], 'jog', tag='clears the middle')
    p.move('O2', rel + 0.2, [(-4.6, 19.0)], 'run')
    tc = r3(p.m['O4'].t + 0.05)
    arr = p.move('O4', tc, [(1.6, 23.2), (1.8, 18.6)], 'cut', tag='give-and-go cut')
    p.mark('cut', tc)
    p.lag('X4', tc, arr + 0.6, 0.8)                     # head turned to the ball: late
    p.pb['inbounder'] = {'actions': [[tc, 99.0, 'give-and-go cut']]}
    t2 = r3(arr - 0.55)
    c2 = p.pass_('O1', 'O4', t2, 'chest', fl=0.6, lead=True, mark='go')
    p.ball[-1]['overTrap'] = ['X1']                    # over the on-ball defender's hands
    chin(p, 'O4', c2 + 0.02, c2 + 0.3)
    e = drib(p, 'O4', c2 + 0.6, c2 + 2.4, [(1.5, 13.2)], 'run')
    p.move('O1', t2 + 0.4, [(4.4, 18.6)], 'run')
    return reg(p, system='man', end=r3(e + 0.6))


def c6_denied():
    """man-to-man: D4 denies the cut; O4 keeps going and clears the middle; O1 reads the next window: O3 flashes back to
    the middle (V-cut, D3 late), pass"""
    p = setup_mp('e2al55-c6-denied', 'E2AL-055 the cut is denied: keep going, clear the middle, the next window opens',
                 off={'O3': (-0.6, 17.6)})
    rel, c = m_catch(p, step=(2.0, 26.6))
    p.move('O2', rel + 0.2, [(-4.6, 19.4)], 'run')
    tc = r3(p.m['O4'].t + 0.05)
    p.mode('X4', 'man', tc - 0.1, man='O4', deny=0.9, tau=0.55)  # he denies the cut
    arr = p.move('O4', tc, [(1.6, 23.2), (2.4, 18.0), (4.6, 13.4)], 'cut', tag='keeps going, clears')
    p.mark('cut', tc)
    p.mark('denied', tc + 0.9)
    p.pb['inbounder'] = {'actions': [[tc, 99.0, 'cut, clears the middle']]}
    t1 = p.move('O3', tc + 1.0, [(-1.6, 15.4)], 'jog', tag='vcut-walk')
    t3 = p.move('O3', t1 + 0.06, [(0.8, 19.0)], 'cut', tag='flash back to the middle')
    p.lag('X3', t1 - 0.05, t3 + 0.3, 0.55)
    t2 = r3(t3 - 0.5)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='window')
    chin(p, 'O3', c2 + 0.02, c2 + 0.4)
    face(p, 'O3', 'rim', c2 + 0.3, c2 + 0.9)
    p.move('O1', t2 + 0.4, [(5.2, 20.6)], 'run')
    p.pb.update({'endsInBackcourt': True})
    return reg(p, system='man', end=r3(c2 + 1.5))


# ============================================================================================================ chapter 7
def screen_ball(pid='e2al55-c7-screen-ball', title='E2AL-055 the inbounder screens the ball handler\'s defender: separation',
                game=False):
    """man-to-man: O4 steps in and sets a legal (stationary) screen on X1, O1 dribbles off it toward the middle, X1 hits
    the screen, separation; O4 pops back behind the ball as the safety"""
    p = setup_mp(pid, title, off={'O5': (-1.2, 9.4)} if game else None)
    rel, c = m_catch(p, step=(2.4, 25.4))
    p.move('O3', rel + 0.4, [(-2.2, 16.6)], 'jog', tag='clears the middle')
    p.move('O2', rel + 0.2, [(-4.8, 18.6)], 'run')
    scr = (3.55, 21.95)
    for i, sp in enumerate([(1.2, 20.6), (0.8, 20.0), (0.4, 19.7), (0.7, 19.4), (0.3, 19.8), (0.6, 19.4), (0.2, 19.0)]):
        p.spot('X4', r3(rel + 0.3 + 0.9 * i), sp, vmax=3.0)          # D4 sags to the middle (helps, ball side)
    ts = p.move('O4', p.m['O4'].t + 0.02, [(2.7, 23.5), scr], 'jog', tag='sets the screen')
    go = r3(ts + 0.45)                                 # the dribbler WAITS for the screen
    e = drib(p, 'O1', go, go + 2.6, [(4.05, 23.05), (3.3, 22.95), (2.6, 22.35), (2.15, 20.7), (1.9, 18.0)], 'jog', mark='off_screen')
    hit = r3(go + 0.75)
    p.screen('O4', 'X1', ts, hit + 0.55, contact=hit, hold=0.7)
    for i, sp in enumerate([(-0.2, 18.0), (-0.8, 16.2), (-1.2, 14.0), (-1.0, 11.6), (-0.6, 9.4)]):
        p.spot('X4', r3(hit + 0.2 + 0.9 * i), sp, vmax=4.5)          # D4 retreats: protects the basket
    p.pb['inbounder'] = {'actions': [[r3(rel + 0.3), r3(hit + 1.6), 'screen']]}
    p.mark('separation', hit + 0.5)
    # V3 (owner 20 Dec): the ball handler attacks the MIDDLE, so the screener does not pop back into the middle (same
    # space as the dribbler): he opens back AND OUT to the sideline side the dribbler has just left -> a clear pass line
    # behind the ball, the two attackers several metres apart.
    pop = p.move('O4', hit + 0.6, [(4.7, 22.7), POP_OPEN], 'jog', tag='pops back to the open side: safety')
    p.mark('pop', hit + 0.6)
    if not game:
        p.pb.update({'endsInBackcourt': True})
        return reg(p, system='man', end=r3(max(e, pop) + 0.6))
    # possession 3: up the floor, across half court, the inbounder trails as the outlet; two on one ahead -> layup
    p.move('O4', pop + 0.1, [(5.4, 19.6)], 'run', tag='trails as the outlet on the open side')
    p.move('O5', e - 1.6, [(2.6, 4.0)], 'run')
    p.move('O3', e - 2.0, [(-4.4, 12.4)], 'run', tag='left lane')
    p.move('O2', e - 1.2, [(-5.2, 17.6)], 'run')
    c2 = p.lob('O1', 'O3', r3(e + 0.3), arc=3.4, speed=9.0, mark='ahead')
    p.mark('cross', c2)
    p.layup('O3', c2, finish=(-0.45, 1.45))
    return reg(p, system='man')


def c7_screen_rec(scr=(1.8, 19.04), o3=(2.0, 18.2), drop=(0.6, 17.4), to=(-0.4, 20.2)):
    """man-to-man: O3 (ball side, low) is denied by X3. O4 steps in and sets a legal screen on X3's middle side; O3 drops,
    then cuts off it to the middle, X3 chasing runs into the screen; catch; O4 pops back behind the ball as the safety.
    D4 (the inbounder's man) sags to the middle-back (the man rule leaves him free after the throw-in)."""
    p = setup_mp('e2al55-c7-screen-rec', 'E2AL-055 the inbounder screens for another receiver, then pops back as the safety',
                 off={'O3': o3})
    rel, c = m_catch(p, sell=(4.2, 20.2))
    p.move('O2', rel + 0.2, [(-4.6, 18.6)], 'run')
    for i, sp in enumerate([(0.6, 24.2), (0.0, 23.6), (-0.6, 23.2), (0.0, 22.8), (-0.7, 23.3), (-0.1, 23.7), (-0.8, 23.0), (-0.1, 22.6),
                            (-0.8, 22.9), (-0.2, 23.5), (-0.9, 23.0), (-0.3, 22.6), (-1.0, 23.1)]):
        p.spot('X4', r3(rel + 0.3 + 0.9 * i), sp, vmax=3.0)
    ts = p.move('O4', p.m['O4'].t + 0.02, [(r3(scr[0] - 0.6), r3(scr[1] + 2.4)), scr], 'run', tag='sets the screen')
    drib(p, 'O1', c + 1.6, c + 2.8, [(4.3, 21.9)], 'jog')          # live dribble: no 5-second count while he waits
    go = r3(ts + 0.4)
    t1 = p.move('O3', go, [drop], 'jog', tag='drops')
    t3 = p.move('O3', t1 + 0.06, [to], 'cut', tag='off the screen to the middle')
    hit = r3(go + 0.45)
    p.screen('O4', 'X3', ts, hit + 0.5, contact=hit, hold=0.7)
    p.pb['inbounder'] = {'actions': [[r3(rel + 0.3), r3(hit + 1.6), 'screen']]}
    p.move('O4', hit + 0.55, [(2.2, 22.4), (1.8, 24.4)], 'jog', tag='pops back: safety')
    p.mark('pop', hit + 0.55)
    t2 = r3(t3 - 0.5)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='free')
    chin(p, 'O3', c2 + 0.02, c2 + 0.4)
    face(p, 'O3', 'rim', c2 + 0.3, c2 + 0.9)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, system='man', end=r3(c2 + 1.5))


# ============================================================================================================ chapter 9 - mistakes
def m_follow():
    """MISTAKE: the inbounder follows right behind the ball handler up the sideline: no angle, the trap covers both"""
    p = setup_pb('e2al55-m-follow', 'E2AL-055 mistake: following right behind the ball handler, a shadow not an angle')
    rel, c = dia_catch(p, step=(4.4, 25.4))
    d0 = r3(c + 0.4)
    e = drib(p, 'O1', d0, d0 + 2.0, [(5.75, 20.4), (6.05, 18.6)], 'jog')
    p.move('O4', d0 + 0.2, [(5.0, 22.6), (5.6, 20.6)], 'jog', tag='follows right behind')
    p.press(d0 + 0.2, 'SIDE', 1, over={'X2': (5.75, 17.5), 'X1': (4.95, 19.55), 'X4': (4.4, 15.8), 'X3': (0.4, 19.6), 'X5': (2.6, 7.6)},
            kinds={'X1': 'run'})
    p.trap(r3(e + 0.1), 'O1', 'X2', 'X1', until=r3(e + 2.2))
    chin(p, 'O1', e + 0.1, e + 2.2)
    face(p, 'O1', 'O4', e + 0.5, e + 1.2)
    p.move('O3', rel + 0.3, [(0.4, 18.6)], 'adjust')
    p.move('O2', rel + 0.4, [(-4.6, 21.6)], 'jog')
    p.mark('shadow', e + 0.4)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='follow', system='diamond', end=r3(e + 2.2))


def m_lane():
    """MISTAKE then fix: the inbounder steps in ON the passing lane O1 -> O3; he slides out of it, the pass goes through"""
    p = setup221pb('e2al55-m-lane', 'E2AL-055 mistake: standing in the passing lane; slide out of it, the pass goes through',
                   off={'O3': (2.0, 17.6)})
    rel, c = z_catch(p, step=(2.4, 25.3))
    p.move('O4', p.m['O4'].t + 0.02, [(1.6, 21.6), (3.13, 19.9)], 'jog', tag='steps into the passing lane')
    p.move('O2', rel + 0.5, [(-4.6, 22.2)], 'jog')
    p.mark('lane', p.m['O4'].t)
    tf = r3(p.m['O4'].t + 1.3)
    out = p.move('O4', tf, [(4.5, 19.8), (5.7, 19.5)], 'jog', tag='slides out of the lane')
    p.mark('fix', tf)
    t2 = r3(out - 0.3)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='through')
    p.press(t2, 'MIDDLE_STAY', 1, react={'X1': 0.3, 'X2': 0.3}, over={'X3': (3.6, 15.6), 'X4': (0.2, 14.8), 'X1': (2.6, 19.4)})
    face(p, 'O3', 'rim', c2 + 0.05, c2 + 0.55)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='lane', system='2-2-1', end=r3(c2 + 1.4))


def m_noscan():
    """MISTAKE: the inbounder receives the pass back without scanning (eyes on O1 only), turns slowly and throws across;
    the front line already slid: interception"""
    p = setup221pb('e2al55-m-noscan', 'E2AL-055 mistake: receiving without scanning, the slide is already there')
    rel, c = z_catch(p)
    d0 = r3(c + 0.35)
    e = drib(p, 'O1', d0, d0 + 1.3, [(5.4, 21.0)], 'jog')
    p.press(d0 + 0.3, 'CATCH', 1, over={'X1': (4.4, 20.2), 'X2': (1.4, 20.0), 'X3': (5.4, 17.2), 'X4': (1.2, 15.2), 'X5': (1.8, 8.6)})
    p.move('O4', p.m['O4'].t + 0.05, [(2.8, 23.6)], 'jog')
    p.move('O2', rel + 0.5, [(-4.8, 22.0)], 'jog')
    p.move('O3', rel + 0.4, [(-0.6, 18.6)], 'adjust')
    t2 = r3(e + 0.1)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    face(p, 'O4', 'O1', c2 - 0.6, c2 + 0.9)            # eyes only on the ball, back to the press
    p.press(t2, 'BACK', 1, over={'X1': (3.4, 22.6), 'X2': (-2.4, 22.4), 'X3': (3.4, 16.8), 'X4': (-2.6, 16.6), 'X5': (0.2, 8.4)},
            kinds={'X2': 'run'})
    t3 = r3(c2 + 1.3)
    p.steal('O4', 'X2', t3, 'chest', mark='steal')
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='no-scan', system='2-2-1', end=r3(t3 + 1.6))


def m_force():
    """MISTAKE: the return pass is covered (D1 sits in the lane) and O1 forces it: interception"""
    p = setup_pb('e2al55-m-force', 'E2AL-055 mistake: forcing the return pass when it is covered')
    rel, c = dia_catch(p, step=(2.6, 24.9))
    p.move('O2', rel + 0.4, [(-4.6, 22.6)], 'jog')
    p.move('O3', rel + 0.3, [(0.4, 18.6)], 'adjust')
    p.move('X1', c + 0.15, [(4.05, 22.55)], 'run', tag='sits in the return lane')
    p.mark('covered', c + 0.7)
    t2 = r3(c + 1.1)
    c3 = p.steal('O1', 'X1', t2, 'chest', fl=0.15, mark='steal')   # V2: X1 is 1.2 m away (SYS-2 throw-in), 8 m/s
    p.move('X1', c3 + 0.2, [(3.0, 24.4)], 'jog', tag='takes it the other way')
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='force', system='diamond', end=r3(t2 + 1.6))


def m_illegal():
    """MISTAKE: designated throw-in (after a violation) and the thrower walks 2.4 m sideways along the endline before the
    release: violation, the ball goes to the other team"""
    p = setup_mp('e2al55-m-illegal', 'E2AL-055 mistake: illegal throw-in, more than one metre sideways from the designated spot')
    p.move('O4', 0.3, [(-1.05, 28.75)], 'jog', tag='walks sideways: illegal')
    p.move('O2', 0.4, [(-3.2, 21.6)], 'jog')
    p.move('O2', 1.6, [(-4.7, 23.3)], 'cut')
    p.lag('X2', 1.5, 2.6, 0.5)
    rel = 2.15
    c = p.inbound('O4', 'O2', rel, style='chest')
    p.oob[-1]['to'] = 999.0                       # dead ball after the whistle: he stays out
    p.event('violation', rel, kind='throw-in: moved more than 1 m sideways', by='O4')
    p.mark('whistle', rel + 0.05)
    p.pb.update({'endsInBackcourt': True, 'freezeOk': True})
    return reg(p, mistake='illegal-throw-in', system='man', inb={'throwIn': 'designated', 'spot': [1.35, 28.75]}, end=r3(c + 1.2))


# ============================================================================================================ chapter 10 - possessions
def p1_diamond():
    """possession 1 vs the diamond: back to the inbounder (on the court), straight across, the press is late, 3 v 2,
    extra pass, layup"""
    p = setup_pb('e2al55-p1', 'E2AL-055 possession 1: back to the inbounder, across, three on two')
    rel, c = dia_catch(p)
    p.move('O4', p.m['O4'].t + 0.02, [(3.4, 25.6)], 'jog')
    p.move('O2', rel + 0.4, [(-5.0, 23.6)], 'jog')
    p.move('O3', rel + 0.3, [(-0.4, 18.6)], 'jog')
    p.move('O5', rel, [(-1.6, 11.8)], 'jog')
    t2 = r3(c + 0.5)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    p.press(t2, 'BACK', 1, over={'X3': (2.0, 23.9), 'X1': (-1.7, 22.6), 'X2': (5.6, 19.9), 'X4': (0.2, 19.6), 'X5': (0.0, 9.5)},
            kinds={'X3': 'run'}, react={'X1': 0.6})   # V2: 0.9 -> 0.6, X1/X3 0.6 m apart (validate 0.8 m) after the SYS-2 throw-in
    t3 = r3(c2 + 1.0)
    face(p, 'O4', 'O2', c2 + 0.05, t3)
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='across')
    p.press(t3, 'SKIP', 1, over={'X3': (-2.6, 23.4), 'X1': (-3.0, 21.2), 'X4': (-3.6, 17.6), 'X2': (0.4, 20.8), 'X5': (-2.2, 6.6)},
            kinds={'X3': 'sprint', 'X1': 'sprint'})
    p.move('O4', c3 + 0.4, [(0.8, 22.6)], 'jog', tag='trails behind the ball')
    d0 = r3(c3 + 0.25)
    e = drib(p, 'O2', d0, d0 + 2.0, [(-5.6, 18.6), (-5.0, 13.0)], 'run', mark='attack')
    p.move('O3', t3 + 0.2, [(-1.2, 11.0)], 'cut')
    p.move('O5', t3, [(3.6, 6.4), (6.6, 1.5)], 'run', tag='corner')
    p.move('O1', t3 + 0.3, [(4.8, 15.0)], 'run')
    p.move('X4', d0 + 0.2, [(-2.6, 10.4)], 'sprint')
    p.move('X5', d0 + 0.2, [(0.6, 4.4)], 'run')
    c4 = p.pass_('O2', 'O3', r3(e + 0.05), 'chest', mark='three_two')
    p.claim(type='advantage', t=r3(c4 - 0.9), off=3, says='Three on two.', **{'def': 2})
    d1 = r3(c4 + 0.25)
    e2 = drib(p, 'O3', d1, d1 + 0.9, [(0.2, 7.2)], 'run')
    p.move('X5', d1, [(-0.2, 5.8)], 'run', tag='steps up')
    p.move('X4', d1 + 0.1, [(-1.4, 5.4)], 'run')
    c5 = p.pass_('O3', 'O5', r3(e2 + 0.05), 'chest', mark='extra')
    p.shot('O5', r3(c5 + 0.45), make=True, three=True)
    return reg(p, system='diamond')


def p2_221():
    """possession 2 vs the 2-2-1: the inbounder steps into the middle gap, faces up; O2 replaces him behind the ball;
    pass ahead to O5 running the lane, layup"""
    p = setup221pb('e2al55-p2', 'E2AL-055 possession 2: the inbounder in the middle gap, a teammate replaces him, layup',
                   off={'O3': (-3.4, 14.8), 'O5': (2.6, 9.6)})
    rel, c = z_catch(p, step=(2.0, 25.6))
    tc = r3(c + 0.5)
    arr = p.move('O4', tc, [(1.8, 21.6), (1.0, 18.4)], 'cut', tag='into the middle gap')
    p.move('O3', rel + 0.3, [(-4.4, 13.4)], 'adjust')
    p.move('O2', tc + 0.2, [(-2.4, 23.4), (0.8, 24.8)], 'run', tag='replaces him: new safety')
    t2 = r3(arr - 0.35)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='middle')
    p.ball[-1]['overTrap'] = ['X1']
    p.press(t2, 'MIDDLE', 1, react={'X1': 0.5, 'X2': 0.35}, over={'X3': (1.4, 16.4), 'X4': (-1.0, 13.0)})
    p.act('O4', {'type': 'face', 'face': 'rim', 'from': r3(c2 + 0.05), 'to': r3(c2 + 0.5)})
    p.move('O5', t2 + 0.2, [(4.8, 6.4)], 'run', tag='right lane')
    p.move('O3', t2 + 0.1, [(-5.4, 7.6)], 'run', tag='left lane')
    p.move('O1', t2 + 0.3, [(5.4, 17.4)], 'run')
    t3 = r3(c2 + 0.75)
    c3 = p.lob('O4', 'O3', t3, arc=3.4, speed=9.5, mark='ahead')   # V2 (C-055-1): SYS-2 caps the flight at the authorised apex; 3.4 keeps it <= 14 m/s
    p.move('X5', t3 + 0.25, [(-3.0, 4.4)], 'run', tag='stops the ball')
    p.move('X4', t3 + 0.2, [(-0.8, 8.0)], 'sprint')
    p.move('O5', c3 - 0.3, [(2.4, 3.6), (1.0, 2.6)], 'cut', tag='cuts to the rim')
    c4 = p.pass_('O3', 'O5', r3(c3 + 0.4), 'bounce', mark='two_one')
    p.layup('O5', c4, finish=(0.45, 1.45))
    return reg(p, system='2-2-1')


def build():
    fns = [c1_static, c1_active, c2_designated, c2_run, c3_return, c4_rev_dia, c4_rev_221, c4_denied,
           lambda: middle_inb('e2al55-c5-middle', 'E2AL-055 the inbounder as a middle receiver: into the gap, a teammate replaces him'),
           lambda: middle_inb('e2al55-m-nosafety', 'E2AL-055 mistake: the inbounder cuts and nobody replaces him', replace=False),
           c6_gng, c6_denied, screen_ball, c7_screen_rec, m_follow, m_lane, m_noscan, m_force, m_illegal, p1_diamond, p2_221,
           lambda: screen_ball('e2al55-p3', 'E2AL-055 possession 3: screen for the ball handler, up the floor, the inbounder trails',
                               game=True)]
    old = json.load(open(os.path.join(HERE, 'plays-index.json'))) if ONLY and os.path.exists(os.path.join(HERE, 'plays-index.json')) else {}
    for f in fns:
        f()
    if ONLY:
        old.update(ALL)
    json.dump(old or ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k.replace('e2al55-', '')} {v['duration']:.1f}s" for k, v in b.items()))
