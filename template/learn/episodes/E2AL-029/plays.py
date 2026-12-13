#!/usr/bin/env python3
"""E2A LEARN 029 - SCREENING AGAINST ZONE DEFENSE: every play of the lesson (game speed; the edit remaps time to the voice).

Coach frame (learn/lib/playkit.py): sx = meters right of the basket line as seen from half court, y = metres from the
baseline. Zone rules UNCHANGED from the shared kits: 2-3 = playkit.zone_spots (X1 top-left, X2 top-right, X3 low-left,
X4 low-right, X5 middle), 3-2 = zone32 (X1 top, X2 left wing, X3 right wing, X4 left low, X5 right low), 1-3-1 = zone131
(X1 chaser, X2 left wing, X3 middle, X4 right wing, X5 baseline). Screens = learn/lib/zscreen.py. The reaction of a
screened defender (bump, then around the screen) and of the teammate who takes his job are written here explicitly.

  area       2-3: ball top -> right wing. O5 sets on X2's path to the wing BEFORE the pass; X2 bumps, goes over the top;
             X4 has to come up to the wing (two areas: wing + corner); swing to the corner, X5 runs out late: open three
  areabad    same start, the screen is set on X1, who only drops to the free-throw line: hits nobody, no advantage (M1)
  moving     same as area, the screener is still moving at the contact: offensive foul (M2)
  pnr23      2-3: ball screen on X2 (ball-side top) at the right slot; O1 attacks the gap, X1 takes him, X5 steps up;
             O5 rolls, X4 sinks to the roller; kick-out to the right wing, X2 still behind the screen: open three
  top32      3-2: ball on the right wing (X1 sunk to the elbow); pass back to the top, O5 screens X1's recovery from the
             high post; X1 late, X2 too far: open shot at the top
  inner23    2-3: ball on the right wing; O5 (short corner) sets on X4's path to the corner before the pass; X4 bumps;
             X5 has to cover the corner from the paint: too far, open corner three
  inner23b   same screen; X5 leaves the paint early and gets to the corner; O5 rolls into the space he left: layup
  late       inner23 with the screen set after the catch: X4 already closed out (M3)
  wrong      inner23 but the screen is set on X5: X4 closes out freely (M4)
  crowd      inner23 but the screen is set next to the shooter: X5 follows the screener into the corner (M5)
  stand      inner23b but the screener stands after the screen: X4 recovers, no pass (M6)
  base131    1-3-1: ball on the right wing; O5 sets in X5's baseline lane; skip to the left corner; X5 goes around the
             screen: open corner three
  delay32    3-2: ball to the right corner; the passer cuts; O5 screens X4's slide across to the ball-side post: late,
             layup
  ovl23      2-3 overload right (O1 slot, O2 wing, O4 corner, O5 right elbow) vs one weak-side attacker; the zone
             shifts, O5 screens X1's long closeout, skip to the left wing: open three

  python3 learn/episodes/E2AL-029/plays.py        -> template/tactical/plays/e2al29-*.json  (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import Play, SPOTS, r3, zone_spots as Z23, toward_rim  # noqa: E402
from zone32 import Play32, zone32_spots as Z32  # noqa: E402
from zone131 import Play131, zone131_spots as Z131  # noqa: E402
from zscreen import zscreen_class, on_path, around, smooth  # noqa: E402

ALL = {}
C = 'e2a-learn-offense'


def lenient(Base):
    class L(zscreen_class(Base)):
        """episode-local: a move asked to start before the player's previous move ended starts right after it"""
        def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
            pts = [SPOTS[q] if isinstance(q, str) else q for q in pts]
            if len(pts) >= 2 and len(pts) < 6:          # multi-leg route: corner-cut (no acceleration spike at the joints)
                pts = smooth([self.m[pid].pos] + list(pts), it=3, step=0.35)[1:]
            return Base.move(self, pid, max(t0, self.m[pid].t + 0.01), pts, kind, dur, vmax, tag)
    return L


P23, P32, P131 = lenient(Play), lenient(Play32), lenient(Play131)


def reg(p, **meta):
    p.secure_catch = 0.3
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    d = p.write()
    if getattr(p, 'shot_ready', False):
        pass
    return p


def shooter(p, pid, c, rel):
    """catch-and-shoot: faces the rim from 0.3 s before the catch to the release (rule 5)"""
    p.act(pid, {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(rel)})


# ================================================================================================ 2-3: screen the area
AREA_O = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (2.2, 5.6)}


def area(variant='good'):
    pid = {'good': 'e2al29-area', 'bad': 'e2al29-areabad', 'moving': 'e2al29-moving'}[variant]
    p = P23(pid, f'E2AL-029 screen the area (2-3, top -> wing) [{variant}]', concept=C)
    p.start(AREA_O, Z23('TOP'))
    tp = 3.0 if variant == 'bad' else 2.0
    zw = Z23('R_WING')
    x2_to = toward_rim(SPOTS['R_WING'], 1.05)
    if variant == 'good':
        at = (2.55, 6.95)        # X2's right hip, on his path to the wing (0.9 m), 2.6 m from the receiver
        ev = p.set_screen('O5', 'X2', at, 0.3, None, 3.0, purpose='hold X2 out of the wing area')
    elif variant == 'bad':
        at = (-2.5, 6.8)         # on X1's outside hip; X1 will only drop to the free-throw line (away from the screen)
        p.move('O5', 0.2, [(-0.9, 5.75)], 'run', tag='across')
        p.set_screen('O5', 'X1', at, 0.2, None, 3.4, contact=None, hit=False, purpose='none: X1 was not going anywhere', kind='run')
        p.m['O5'].wp = [w for w in p.m['O5'].wp]
    else:
        # MISTAKE #2: the screener is late and walks INTO X2's path while X2 is already moving: contact while moving
        at = (2.55, 6.95)
        p.m['O5'].wp = [[0.0, 2.85, 6.25]]; p.m['O5'].pos = (2.85, 6.25)
        p.move('O5', r3(tp + 0.1), [at], 'jog', dur=0.6, tag='moving into the path')
        p.set_screen('O5', 'X2', at, r3(tp + 0.7), r3(tp + 0.12), r3(tp + 1.4), contact=r3(tp + 0.45), legal=False,
                     purpose='moving screen = offensive foul', kind='jog')
    c = p.pass_('O1', 'O2', tp, mark='p_wing')
    if variant == 'bad':
        p.zone(tp, 'R_WING', catch=c, onball='X2')
        p.mark('stuck', r3(c + 1.6))
        return reg(p, end=c + 2.6)
    # X2 starts to the wing and meets the screen, then goes over the top of it (late)
    if variant == 'good':
        p.meet(ev, r3(tp + 0.1), (1.95, 6.98))
    hit = p.marks['screen_hit']
    p.zone(tp, {k: v for k, v in zw.items() if k in ('X1', 'X3', 'X5')}, catch=c, only={'X1', 'X3', 'X5'})
    if variant == 'moving':
        p.m['X2'].wp = [w for w in p.m['X2'].wp if w[0] <= tp + 0.1 + 1e-6]; p.m['X2'].pos = (1.65, 7.05); p.m['X2'].t = tp + 0.1
        p.move('X2', r3(tp + 0.12), [(2.0, 7.02)], 'adjust', dur=0.4, tag='to the wing')
        p.move('X2', r3(hit + 0.02), [(1.72, 7.3)], 'adjust', dur=0.65, tag='knocked back')
        p.mark('foul', r3(hit + 0.1))
        p.notes.append('MISTAKE #2: the screener is still moving into X2 at the contact = offensive foul (test-play flags it on purpose).')
        return reg(p, end=hit + 1.2)
    p.screened('X2', hit + 0.36, around(p.m['X2'].pos, at, (4.25, 7.05), -1), 'run', vmax=3.1)
    # X4 has to come up out of his area to the wing: two areas (wing + corner) for one defender
    p.move('X4', r3(tp + 0.35), [(3.85, 4.6), x2_to], 'closeout', tag='up to the wing')
    p.mark('x4_up', p.m['X4'].t)
    # swing to the empty corner
    t2 = r3(max(c + 1.05, p.m['X4'].t + 0.2))
    c2 = p.pass_('O2', 'O4', t2, mark='p_corner')
    shooter(p, 'O4', c2, r3(c2 + 0.42))
    p.x5_rotate_at = t2
    p.move('X5', r3(t2 + 0.3), [(5.2, 1.85)], 'closeout', tag='out to the corner, late')
    p.move('X4', r3(t2 + 0.55), [(3.7, 3.7)], 'run', tag='back down')
    p.move('O5', r3(p.marks['screen_off'] + 0.05), [(1.4, 3.0)], 'cut', tag='dive')
    p.claim(type='open', player='O4', at='shot', min=2.0, says='Nobody is there')
    p.shot('O4', r3(c2 + 0.42))
    return reg(p)


# ================================================================================================ 2-3: ball screen
def pnr23():
    p = P23('e2al29-pnr23', 'E2AL-029 ball screen on the top line of a 2-3', concept=C)
    off = {'O1': 'R_SLOT', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'L_CORNER', 'O5': (0.5, 5.4)}
    p.start(off, Z23('R_SLOT'))
    # O5 sets on X2's middle (left) side: O1 goes left into the gap between the guards
    at = (1.05, 7.55)
    ev = p.set_screen('O5', 'X2', at, 0.3, None, 2.35, purpose='hold the ball-side guard')
    t0 = 1.45
    end = p.dribble('O1', t0, 3.1, [(1.45, 8.8), (0.2, 8.25), (-0.4, 6.95)], kind='jog', mark='drive')
    p.meet(ev, 1.6, (1.58, 7.2))
    p.screened('X2', 2.5, around(p.m['X2'].pos, at, (2.6, 8.05), 1), 'run', vmax=2.3)
    p.move('X1', 1.7, [(-0.95, 6.1)], 'shuffle', tag='takes the ball')
    p.move('X5', 2.0, [(-0.05, 4.55)], 'shuffle', tag='steps up')
    p.mark('two_on_ball', 2.9)
    p.move('O5', 2.4, [(0.7, 6.8), (1.4, 3.6)], 'cut', tag='roll')
    p.move('X4', 2.6, [(2.3, 2.75)], 'shuffle', tag='sinks to the roller')
    p.move('X3', 2.3, [(-2.2, 2.6)], 'adjust')
    c = p.pass_('O1', 'O2', r3(end + 0.3), mark='p_kick')
    shooter(p, 'O2', c, r3(c + 0.42))
    p.move('X2', r3(c + 0.05), [(4.2, 7.3)], 'closeout', tag='late closeout')
    p.claim(type='open', player='O2', at='shot', min=2.0, says='The wing is open')
    p.shot('O2', r3(c + 0.42))
    return reg(p)


# ================================================================================================ 3-2: screen the top line
def top32():
    p = P32('e2al29-top32', 'E2AL-029 indirect screen on the 3-2 point defender (recovery to the top)', concept=C)
    off = {'O1': (0.0, 8.95), 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (0.35, 5.2)}
    p.start(off, Z32('R_WING'), ball='O2')
    # the point defender is sunk to the ball-side elbow; O5 sets on his path back to the top, BEFORE the pass
    x1 = Z32('R_WING')['X1']
    top = Z32('TOP')['X1']
    at = on_path(x1, top, 0.85)
    ev = p.set_screen('O5', 'X1', at, 0.2, None, 2.9, purpose='hold the point defender in the elbow area')
    tp = 1.9
    c = p.pass_('O2', 'O1', tp, mark='p_top')
    shooter(p, 'O1', c, r3(c + 0.42))
    p.meet(ev, r3(tp + 0.1), on_path(x1, top, 0.28))
    p.screened('X1', r3(p.marks['screen_hit'] + 0.36), around(p.m['X1'].pos, at, (0.45, 8.0), 1), 'run', vmax=3.4)
    zt = Z32('R_SLOT')
    p.zone(tp, {k: v for k, v in zt.items() if k in ('X3', 'X4', 'X5')}, catch=c, only={'X3', 'X4', 'X5'})
    p.move('X2', r3(tp + 0.3), [(-1.55, 7.0)], 'run', tag='too far')
    p.move('O5', r3(p.marks['screen_off'] + 0.05), [(0.9, 3.6)], 'cut', tag='dive')
    p.claim(type='open', player='O1', at='shot', min=2.0, says='Open shot')
    p.shot('O1', r3(c + 0.42))
    return reg(p)


# ================================================================================================ 2-3: screen the bottom line
IN_O = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (4.0, 0.9)}


def inner23(variant='good'):
    names = {'good': 'inner23', 'roll': 'inner23b', 'late': 'late', 'wrong': 'wrong', 'crowd': 'crowd', 'stand': 'stand'}
    p = P23('e2al29-' + names[variant], f'E2AL-029 screen the low defender of a 2-3 for the corner [{variant}]', concept=C)
    p.start(IN_O, Z23('R_WING'), ball='O2')
    zw, zc = Z23('R_WING'), Z23('R_CORNER')
    x4 = zw['X4']
    tp = 2.5 if variant == 'wrong' else 1.95
    at = on_path(x4, zc['X4'], 0.82)            # on X4's path to the corner (his baseline side), 2.2 m from the shooter
    if variant in ('good', 'roll', 'stand'):
        ev = p.set_screen('O5', 'X4', at, 0.35, None, r3(tp + 1.2), purpose='hold the low defender inside')
    elif variant == 'late':
        p.set_screen('O5', 'X4', at, r3(tp + 0.75), None, r3(tp + 2.8), contact=None, hit=False, purpose='late: X4 already gone')
    elif variant == 'wrong':
        at = (1.35, 1.45)                        # on X5 (middle) - not the corner defender. V2: was (1.05, 1.75), 0.4 m nearer the lane line
        # V2 C-029-2 (owner: shorten the stay, same teaching): O5 waits just outside the lane, steps in at the last moment (set
        # 2.3 s, before the pass, as in V1) and steps out after the catch (lane time < 2.8 s; V1 5.98 s)
        p.move('O5', 0.4, [(2.95, 1.0)], 'run', tag='along the baseline')
        p.set_screen('O5', 'X5', at, 1.18, None, r3(tp + 0.8), contact=None, hit=False, purpose='wrong defender')
        p.move('O5', r3(tp + 0.82), [(3.2, 0.95)], 'jog', tag='steps out of the lane')
    else:
        at = (5.85, 1.05)                        # next to the shooter's spot
        p.set_screen('O5', 'X4', at, 0.35, None, r3(tp + 1.4), contact=None, hit=False, purpose='in the receiver space')
        p.move('X5', 0.5, [(4.6, 1.55)], 'shuffle', tag='follows the screener')
        p.x5_rotate_at = 0.5
    c = p.pass_('O2', 'O4', tp, mark='p_corner')
    others = {k: v for k, v in zc.items() if k in ('X1', 'X2', 'X3')}
    if variant in ('good', 'roll', 'stand'):
        p.zone(tp, others, catch=c, only=set(others))
        p.meet(ev, r3(tp + 0.12), on_path(x4, zc['X4'], 0.22))
        p.x5_rotate_at = tp
        if variant == 'good':
            # X5 has to leave the paint late (he guarded the screener's area): too far
            p.move('X5', r3(tp + 0.45), [(3.9, 1.4), (5.5, 1.75)], 'closeout', tag='from the paint, under the screen, too far')
            p.screened('X4', r3(p.marks['screen_hit'] + 0.36), around(p.m['X4'].pos, at, (4.75, 3.45), -1), 'run', vmax=3.2)
            shooter(p, 'O4', c, r3(c + 0.42))
            p.claim(type='open', player='O4', at='shot', min=1.9, says='Too far')
            p.shot('O4', r3(c + 0.42))
            return reg(p)
        # X5 leaves early and gets to the corner; X4 stays stuck behind the screen
        p.move('X5', r3(tp + 0.15), [(4.4, 1.1), (5.75, 2.25)], 'closeout', vmax=4.2, tag='leaves the paint early, under the screen')
        p.screened('X4', r3(p.marks['screen_hit'] + 0.36), [(4.6, 2.95)], 'shuffle')
        p.mark('x5_out', p.m['X5'].t)
        if variant == 'roll':
            off = p.marks['screen_off']
            p.move('O5', r3(off + 0.02), [(3.6, 1.45), (1.85, 1.55)], 'cut', tag='roll into the space')
            p.move('X3', r3(off + 0.4), [(0.2, 2.35)], 'run', tag='late help')
            tpass = r3(max(c + 0.55, off + 0.35))
            c2 = p.pass_('O4', 'O5', tpass, style='bounce', mark='p_roll')
            p.layup('O5', c2, finish=(0.55, 1.35))
            p.claim(type='open', player='O5', at='p_roll_c', min=1.3, says='Layup')
            return reg(p)
        # stand: the screener stays; X4 recovers, the corner holds, swing back out
        p.move('X4', r3(p.marks['screen_off'] + 0.3), [(3.9, 2.6)], 'shuffle', tag='recovers')
        c2 = p.pass_('O4', 'O2', r3(c + 1.6), style='overhead', arc=3.0, fl=0.78, mark='p_back')
        p.mark('stuck', r3(c + 1.2))
        return reg(p, end=c2 + 1.0)
    # late / wrong / crowd: X4 closes out freely, the corner is covered
    zx = dict(zc)
    if variant == 'crowd':
        zx = {k: v for k, v in zc.items() if k != 'X5'}
        zx['X4'] = (5.75, 2.1)                   # the screener stands on the shooter's spot: the closeout comes from above
    p.zone(tp, zx, catch=c, onball='X4',
           only={'X1', 'X2', 'X3', 'X4'} if variant == 'crowd' else None)
    if variant == 'crowd':
        p.move('X5', r3(tp + 0.7), [(4.75, 2.85)], 'shuffle', tag='two defenders in the corner')
    p.mark('stuck', r3(c + 1.0))
    c2 = p.pass_('O4', 'O2', r3(c + 1.5), style='overhead', arc=3.0, fl=0.78, mark='p_back')
    return reg(p, end=c2 + 1.0)


# ================================================================================================ 1-3-1: baseline screen
def base131():
    p = P131('e2al29-base131', 'E2AL-029 baseline screen on the 1-3-1 baseline defender, skip to the far corner', concept=C)
    off = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_CORNER', 'O4': 'R_CORNER', 'O5': (0.6, 3.1)}
    p.start(off, Z131('R_WING'), ball='O2')
    x5 = Z131('R_WING')['X5']
    at = (2.85, 1.75)                         # in X5's baseline lane, between him and the far corner
    ev = p.set_screen('O5', 'X5', at, 0.2, None, 3.6, purpose='hold the baseline defender on the ball side')
    tp = 2.2
    c = p.pass_('O2', 'O3', tp, style='overhead', arc=3.35, mark='p_skip')   # V2 C-029-1: was 3.6 (5.46 m); 3.2 = 15 m/s over 13.2 m (test-play max 14), 3.35 = 13.9 m/s
    shooter(p, 'O3', c, r3(c + 0.42))
    zl = dict(Z131('L_CORNER'))
    zl['X4'] = (1.1, 3.85)
    p.zone(tp, {k: v for k, v in zl.items() if k in ('X1', 'X4')}, catch=c, only={'X1', 'X4'})
    p.meet(ev, r3(tp + 0.15), (3.35, 1.9))
    p.screened('X5', r3(p.marks['screen_hit'] + 0.36), around(p.m['X5'].pos, at, (1.6, 2.85), 1) + [(-0.6, 2.2), (-3.9, 1.45)], 'run', vmax=2.85)
    p.move('X2', r3(tp + 0.3), [(-0.55, 3.15)], 'adjust', tag='stays at the rim')
    p.move('X3', r3(tp + 0.12), [(-1.9, 4.3), (-2.55, 3.1)], 'run', tag='ball-side post')
    p.claim(type='open', player='O3', at='shot', min=2.0, says='The corner three is open')
    p.shot('O3', r3(c + 0.42))
    return reg(p)


# ================================================================================================ 3-2: screen the rotation
def delay32():
    p = P32('e2al29-delay32', 'E2AL-029 screen the 3-2 rotation (low defender sliding across), passer cuts', concept=C)
    off = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (2.75, 1.3)}   # V2 SYS-1: short corner outside the lane (was (0.9, 0.75))
    p.start(off, Z32('R_WING'), ball='O2')
    x4 = Z32('R_WING')['X4']
    zc = dict(Z32('R_CORNER'))
    zc['X5'] = (5.9, 2.35)                    # closes out from the inside (high hands)
    at = on_path(x4, zc['X4'], 0.85)
    tp = 1.7
    ev = p.set_screen('O5', 'X4', at, 0.95, None, r3(tp + 1.15), purpose='delay the slide across to the ball-side post', kind='run')   # V2 SYS-1: from outside the lane (was t_go 0.25, off tp+1.7)
    c = p.pass_('O2', 'O4', tp, mark='p_corner')
    zc['X2'] = (-1.4, 2.8)
    p.zone(tp, {k: v for k, v in zc.items() if k != 'X4'}, catch=c, onball='X5', only={'X1', 'X2', 'X3', 'X5'})
    p.meet(ev, r3(tp + 0.16), on_path(x4, zc['X4'], 0.2))
    p.screened('X4', r3(p.marks['screen_off'] - 0.2), around(p.m['X4'].pos, at, (1.95, 3.4), -1), 'run', vmax=2.9)
    # pass and cut: the cut starts at the release (rule 13)
    p.move('O2', r3(tp + 0.05), [(3.05, 5.05), (2.55, 2.7), (1.6, 1.75)], 'cut', tag='basket cut')
    tpass = r3(c + 0.7)
    c2 = p.pass_('O4', 'O2', tpass, style='bounce', lead=True, mark='p_cut')
    p.move('O5', r3(p.marks['screen_off'] + 0.02), [(-3.0, 0.9)], 'run', tag='clears the lane')   # V2 SYS-1: out of the lane (was (-2.3, 0.95) jog)
    p.layup('O2', c2, finish=(0.6, 1.35))
    p.claim(type='open', player='O2', at='p_cut_c', min=1.3, says='the layup is open')
    return reg(p)


# ================================================================================================ 2-3: overload + screen + skip
def ovl23():
    p = P23('e2al29-ovl23', 'E2AL-029 overload, screen the closeout, skip (2-3)', concept=C)
    off = {'O1': 'R_SLOT', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (2.75, 6.05)}   # V2 C-029-3: elbow above the FT line (was (1.6, 4.9))
    p.start(off, Z23('R_SLOT'))
    t = 0.8
    c = p.pass_('O1', 'O2', t, fl=0.42, mark='p_wing'); p.zone(t, 'R_WING', catch=c, onball='X2')
    t = r3(c + 1.1)
    c = p.pass_('O2', 'O4', t, mark='p_corner'); p.zone(t, 'R_CORNER', catch=c, onball='X4')
    t = r3(c + 1.1)
    c = p.pass_('O4', 'O2', t, mark='p_back'); p.zone(t, 'R_WING', catch=c, onball='X2')
    x1 = Z23('R_WING')['X1']
    x1_to = (-4.15, 6.1)
    at = on_path(x1, x1_to, 0.85)
    p.move('O5', r3(c - 1.75), [(0.7, 4.35), (-0.6, 4.95)], 'jog', tag='across under X1')   # V2: leaves 0.85 s earlier (longer route from the elbow): screen set and skip at the V1 times
    ev = p.set_screen('O5', 'X1', at, r3(p.m['O5'].t + 0.01), None, r3(c + 3.2), purpose='screen the long closeout')
    ts = r3(max(c + 1.05, ev['t_set'] + 0.4))
    c2 = p.pass_('O2', 'O3', ts, style='overhead', arc=3.2, mark='p_skip')   # V2 C-029-1: was 3.5 (4.23 m)
    shooter(p, 'O3', c2, r3(c2 + 0.42))
    p.meet(ev, r3(ts + 0.12), on_path(x1, x1_to, 0.25))
    p.screened('X1', r3(p.marks['screen_hit'] + 0.36), around(p.m['X1'].pos, at, (-3.5, 6.2), -1), 'run', vmax=3.6)
    zl = dict(Z23('L_WING'))
    zl['X2'] = (1.0, 6.95)
    p.zone(ts, {k: v for k, v in zl.items() if k in ('X2', 'X3', 'X4', 'X5')}, catch=c2, only={'X2', 'X3', 'X4', 'X5'})
    p.claim(type='open', player='O3', at='shot', min=2.0, says='Open three')
    p.shot('O3', r3(c2 + 0.42))
    return reg(p)


if __name__ == '__main__':
    area('good'); area('bad'); area('moving')
    pnr23(); top32()
    for v in ('good', 'roll', 'late', 'wrong', 'crowd', 'stand'):
        inner23(v)
    base131(); delay32(); ovl23()
    json.dump(sorted(ALL), open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print(len(ALL), 'plays')
