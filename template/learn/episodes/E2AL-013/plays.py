#!/usr/bin/env python3
"""E2A LEARN 013 - THE 1-3-1 ZONE DEFENSE: every play of the lesson (game speed; the edit remaps time to the voice).

Coach frame (learn/lib/playkit.py): sx = metres right of the basket line as seen from half court, y = metres from the
baseline. 1-3-1 numbering and rules = learn/lib/zone131.py (shared with E2AL-014): X1 CHASER, X2 LEFT WING, X3 MIDDLE,
X4 RIGHT WING, X5 BASELINE. Variations (traps, late rotations, mistakes) are written here explicitly.

  rot          top -> right wing -> corner -> wing -> top -> left wing (contain pictures; all five move on every pass;
               the pass back to the top goes OVER the chaser: he denies it)
  ctrap        wing -> corner: X5 (baseline side) + X4 (top side) trap ON THE PASS, no gap; X1 denies the wing, X3 fronts
               the post, X2 protects the rim; the trapped corner pivots and lobs back to the wing, X1 picks it off
  trapsoft     same entry, X4 arrives late and high: gap between the trappers, the corner splits it, X3 has to step up,
               dump-off to the post, layup  (ch5 "a late trap gets split" + MISTAKE #2)
  wtrap        top -> wing: X1 + X4 trap the wing, X3 denies the flash, X5 denies the corner, X2 = interceptor; soft skip
               to the weak wing, X2 reads the passer and steals it
  hpgood       ball on the wing (contain): the weak-side post flashes to the high post, X3 steps into the lane
  hpbad        wing trap, X3 watches the ball: flash catch at the high post, X2 has to step up, kick to the weak wing,
               open three  (ch7 weakness + MISTAKE #3)
  hpin         the ball gets into the high post from the slot: X3 plays it, X1 digs from behind, wings pinch, X5 rim,
               ball back out
  skipw        ball on the wing (contain), skip to the weak-side wing: X2 closes out short, everybody slides (L_WING)
  skipcgood    skip to the far corner: X5 leaves on the passer's wind-up, sprints the baseline, high hands; swing
  skipclate    same skip, X5 leaves on the catch: open corner three  (ch8 weakness + MISTAKE #4)
  reb          wing trap broken by a pass to the slot, quick three missed long: X5 + X3 inside, weak wing boxes out,
               X1 takes the long rebound, outlet, run
  rebbad       same shot, nobody boxes out: offensive rebound and put-back  (MISTAKE #5)
  static       top -> wing, the zone waits: open shot  (MISTAKE #1)

  python3 learn/episodes/E2AL-013/plays.py        -> template/tactical/plays/e2al13-*.json  (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import SPOTS, r3, flight  # noqa: E402
from zone131 import Play131, zone131_spots as Z  # noqa: E402

ALL = {}
C = 'e2a-learn-defense'


# (2026-12-13, V3 audit C-013-2 / SYS-2) the v33 ball is purely ballistic: apex = mid-height + g*T^2/8, the `arc`
# value is not used by the render. A lob over the zone stays <= 3.4 m: the flight of an overhead pass is capped at
# 1.1 s (v33 mid-height ~1.65 m + 1.48 m = ~3.1 m). A longer, slower skip is not a 'floating' lob: the defence beats it by moving early.
FL_OVERHEAD_MAX = 1.1
TP_HPBAD, TP_HPIN = 3.428, 1.719          # V2 pass times kept by the V3 high-post fix (C-013-1: 'do not move the passes')


class P131(Play131):
    """episode-local: a move asked to start before the player's previous move ended starts right after it"""
    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        return Play131.move(self, pid, max(t0, self.m[pid].t + 0.01), pts, kind, dur, vmax, tag)

    def pass_(self, a, b, t0, style='chest', fl=None, lead=False, arc=None, mark=None, eyes=0.35, min_hold=1.0):
        if style == 'overhead':
            if fl is None:
                pa, pb = self.pos(a, t0), self.pos(b, t0 + 0.6)
                fl = flight(style, math.hypot(pa[0] - pb[0], pa[1] - pb[1]))
            fl = min(fl, FL_OVERHEAD_MAX)
            arc = min(arc or 3.4, 3.4)
        return Play131.pass_(self, a, b, t0, style=style, fl=fl, lead=lead, arc=arc, mark=mark, eyes=eyes, min_hold=min_hold)


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def catch_x(p, x, frm, t0, t1):
    p.act(x, {'type': 'catchReady', 'face': frm, 'from': r3(t0 - 0.3), 'to': r3(t1 + 0.04)})


FIVE = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': 'L_CORNER'}


# ------------------------------------------------------------------------------------ CH2-4: one system, ball movement
def rot():
    p = P131('e2al13-rot', 'E2AL-013 ch4: 1-3-1 rotations (top, wing, corner, wing, top, left wing)', concept=C)
    p.start(FIVE, Z('TOP'))
    t = 2.2
    c = p.pass_('O1', 'O2', t, mark='p_wing'); p.zone(t, 'R_WING', catch=c, onball='X4', react={'X5': 0.45, 'X2': 0.05})
    t = r3(c + 2.4)
    c = p.pass_('O2', 'O4', t, mark='p_corner'); p.zone(t, 'R_CORNER', catch=c, onball='X5')
    t = r3(c + 2.2)
    c = p.pass_('O4', 'O2', t, mark='p_back'); p.zone(t, 'R_WING', catch=c, onball='X4')
    t = r3(c + 1.5)
    # the chaser sits in the lane back to the top: the reversal goes over him (lob)
    c = p.pass_('O2', 'O1', t, style='overhead', arc=3.4, fl=0.86, mark='p_top')
    p.zone(t, 'TOP', catch=c, onball='X1', react={'X1': 0.55}, over={'X1': (0.3, 7.7)})
    t = r3(c + 1.4)
    c = p.pass_('O1', 'O3', t, mark='p_left'); p.zone(t, 'L_WING', catch=c, onball='X2')
    return reg(p, end=c + 2.2)


# ------------------------------------------------------------------------------------ CH5: corner traps
# (V3, C-013-1) O5 = the baseline attacker behind the zone: outside the lane (|x| >= 2.6), in the lane only to cut
TSET = {'O1': (0.6, 8.7), 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (2.95, 3.35)}


def ctrap():
    p = P131('e2al13-ctrap', 'E2AL-013 ch5: corner trap on the pass, escape passes denied, lob picked off', concept=C)
    p.start(TSET, Z('R_WING'), ball='O2')
    t = 0.9
    c = p.pass_('O2', 'O4', t, mark='p_corner')
    # the weak-side big ducks in to the ball-side post on the pass; the wing lifts to give the corner an outlet
    p.move('O5', r3(t + 0.15), [(2.85, 2.4)], 'jog', tag='short corner')
    p.move('O2', r3(t + 0.3), [(5.5, 7.75)], 'jog', tag='lift')
    tr = dict(Z('R_CORNER_TRAP'))
    tr['X3'] = (3.4, 1.9)                      # fronts the post (between the corner and O5); gev2 remake: 15 cm lower, off O5's body
    p.zone(t, {k: v for k, v in tr.items() if k != 'X3'}, catch=c, onball='X5', kinds={'X4': 'run'}, only={'X1', 'X2', 'X4', 'X5'})
    p.move('X3', r3(t + 0.12), [(3.6, 3.25), tr['X3']], 'run', vmax=3.8, tag='front the post')       # around the post, not through him
    p.mark('trap', r3(max(p.m['X4'].t, p.m['X5'].t)))
    p.act('X5', {'type': 'closeout', 'face': 'O4', 'from': r3(c - 0.05), 'to': r3(c + 2.4)})
    p.act('X4', {'type': 'closeout', 'face': 'O4', 'from': r3(p.m['X4'].t - 0.2), 'to': r3(c + 2.4)})
    # trapped: pivot to open the angle (<= 0.45 m), then the lob back to the wing
    p.move('O4', r3(c + 0.9), [(6.75, 1.4)], 'adjust', tag='pivot')     # gev2 remake: pivots less into X4 (the ball overhead went into his head)
    tl = r3(c + 1.9)
    p.mark('lob', tl)
    p.move('X1', r3(tl - 0.25), [(5.3, 6.55)], 'run', tag='jump the lane')
    s = p.steal('O4', 'X1', tl, style='overhead', fl=0.84, arc=3.7, mark='p_lob')
    p.dribble('X1', r3(max(s + 0.45, p.m['X1'].t + 0.02)), r3(s + 2.6), [(4.3, 8.2), (3.7, 10.3)], kind='jog', mark='run')
    return reg(p, end=s + 3.0)


def trapsoft():
    p = P131('e2al13-trapsoft', 'E2AL-013 ch5 + MISTAKE #2: late, soft corner trap gets split', concept=C)
    p.start(TSET, Z('R_WING'), ball='O2')
    t = 0.9
    c = p.pass_('O2', 'O4', t, mark='p_corner')
    p.move('O5', r3(t + 0.15), [(2.85, 2.4)], 'jog', tag='short corner')
    p.move('O2', r3(t + 0.3), [(5.5, 7.75)], 'jog', tag='lift')
    tr = dict(Z('R_CORNER_TRAP'))
    tr['X3'] = (3.5, 1.95)                     # V3: O5 posts at the short corner (2.85, 2.4), outside the lane
    # X4 waits for the catch, then jogs down and stops high: a 2 m gap between the trappers
    p.zone(t, {k: v for k, v in tr.items() if k not in ('X4', 'X3', 'X1')}, catch=c, onball='X5', only={'X2', 'X5'})
    p.move('X3', r3(t + 0.12), [(3.45, 3.2), tr['X3']], 'run', vmax=3.8, tag='front the post')
    p.move('X1', r3(t + 0.1), [(3.0, 6.3), tr['X1']], 'run', tag='deny the wing')
    p.move('X4', r3(c + 0.25), [(5.45, 5.85), (6.35, 3.45)], 'jog', tag='late trap')
    p.mark('gap', r3(c + 0.9))
    p.act('X5', {'type': 'closeout', 'face': 'O4', 'from': r3(c - 0.05), 'to': r3(c + 1.2)})
    # the corner attacks the gap (right hand away from X5 ... auto_hands picks it), splits, X3 has to leave the post
    d0 = r3(c + 0.75)
    p.mark('split', d0)
    d1 = p.dribble('O4', d0, r3(d0 + 1.1), [(6.0, 2.45), (4.85, 3.25)], kind='jog', mark='drive')
    p.move('X5', r3(d0 + 0.25), [(5.55, 1.75), (4.95, 2.35)], 'run', vmax=3.6, tag='chase')
    p.move('X4', r3(d0 + 0.3), [(5.9, 3.7)], 'shuffle', tag='late')
    p.move('X3', r3(d0 + 0.45), [(3.55, 3.55)], 'run', tag='steps up')
    p.move('O5', r3(d0 + 0.55), [(1.25, 1.1)], 'cut', tag='dive')       # V3: from the short corner, under X3's step-up
    tp = r3(d1 + 0.05)
    c2 = p.pass_('O4', 'O5', tp, style='bounce', fl=0.5, mark='p_dump')
    p.move('X2', r3(tp - 0.2), [(0.45, 2.55)], 'shuffle', tag='late help')
    p.claim(type='open', player='O5', at='p_dump_c', min=1.1, says='the split pulls X3 off the post: dump-off')
    p.layup('O5', c2, finish=(0.55, 1.4), v_gather=1.6)
    return reg(p)


# ------------------------------------------------------------------------------------ CH6: wing traps
WSET = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-3.1, 3.2)}


def wtrap():
    p = P131('e2al13-wtrap', 'E2AL-013 ch6: wing trap (chaser + wing), interceptor steals the soft skip', concept=C)
    p.start(WSET, Z('TOP'))
    t = 1.2
    c = p.pass_('O1', 'O2', t, mark='p_wing')
    p.zone(t, 'R_WING_TRAP', catch=c, onball='X4', kinds={'X1': 'run'})
    p.mark('trap', r3(max(p.m['X1'].t, p.m['X4'].t)))
    p.act('X4', {'type': 'closeout', 'face': 'O2', 'from': r3(c - 0.05), 'to': r3(c + 2.6)})
    p.act('X1', {'type': 'closeout', 'face': 'O2', 'from': r3(p.m['X1'].t - 0.2), 'to': r3(c + 2.6)})
    # the top relocates (no lane: X1), the weak post flashes and X3 sits in that lane
    p.move('O1', r3(c + 0.2), [(-1.6, 8.9)], 'jog', tag='relocate')
    p.move('O5', r3(c + 0.3), [(-1.2, 5.0)], 'cut', tag='flash')
    p.move('X3', r3(c + 0.45), [(1.75, 5.75)], 'adjust', tag='deny flash')
    # trapped: pivot, then the soft skip; X2 reads the eyes and jumps the lane in front of the weak wing
    p.move('O2', r3(c + 1.0), [(5.25, 7.25)], 'adjust', tag='pivot')
    ts = r3(c + 2.0)
    p.mark('skip', ts)
    # V3 (C-013-2): realistic 1.1 s skip (was a 1.5 s floater, apex 4.3 m): X2 reads the pivot and leaves earlier
    p.move('X2', r3(ts - 0.6), [(-3.9, 6.55)], 'run', tag='interceptor')
    s = p.steal('O2', 'X2', ts, style='overhead', fl=1.1, arc=3.4, mark='p_skip')
    p.dribble('X2', r3(max(s + 0.45, p.m['X2'].t + 0.02)), r3(s + 2.6), [(-3.4, 10.0)], kind='jog', mark='run')
    return reg(p, end=s + 3.0)


# ------------------------------------------------------------------------------------ CH7: the high post
HSET = {'O1': (-1.6, 8.9), 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-3.0, 2.9)}


def hpgood():
    p = P131('e2al13-hpgood', 'E2AL-013 ch7: the middle sits between the ball and the flash', concept=C)
    w = dict(Z('R_WING'))
    w['X1'] = (2.2, 7.95)
    p.start(HSET, w, ball='O2')
    t = 0.8
    p.move('O5', t, [(-2.75, 3.9), (-1.9, 5.3), (-0.35, 6.05)], 'cut', vmax=4.5, tag='flash')
    p.mark('flash', t)
    p.move('X3', r3(t + 0.15), [(1.1, 5.85)], 'shuffle', tag='deny flash')
    p.mark('deny', r3(p.m['X3'].t))
    # no lane: the wing holds, the cutter goes back out, the wing dribbles out to the top
    p.move('O5', r3(p.m['O5'].t + 0.6), [(-2.2, 5.0), (-3.0, 2.9)], 'jog', tag='clear')
    d0 = r3(p.m['X3'].t + 1.0)
    p.dribble('O2', d0, r3(d0 + 1.2), [(3.9, 8.3)], kind='jog', mark='out')
    p.zone(d0, 'R_SLOT', only={'X1', 'X3', 'X4', 'X5', 'X2'}, kinds={'X4': 'shuffle'})
    return reg(p, end=d0 + 2.6)


def hpbad():
    p = P131('e2al13-hpbad', 'E2AL-013 ch7 + MISTAKE #3: the middle watches the ball, flash catch beats the trap', concept=C)
    p.start({**HSET, 'O1': 'TOP'}, Z('TOP'))
    t = 1.0
    c = p.pass_('O1', 'O2', t, mark='p_wing')
    tr = dict(Z('R_WING_TRAP'))
    tr['X3'] = (2.9, 5.1)                      # ball-watching: drifts toward the trap, out of the lane
    p.zone(t, tr, catch=c, onball='X4', kinds={'X1': 'run'})
    p.act('X4', {'type': 'closeout', 'face': 'O2', 'from': r3(c - 0.05), 'to': r3(c + 2.4)})
    p.act('X1', {'type': 'closeout', 'face': 'O2', 'from': r3(p.m['X1'].t - 0.2), 'to': r3(c + 2.4)})
    p.act('X3', {'type': 'face', 'face': 'O2', 'from': r3(c), 'to': r3(c + 2.2)})
    p.move('O1', r3(c + 0.2), [(-1.6, 8.9)], 'jog', tag='relocate')
    p.move('O5', r3(c + 0.2), [(-2.75, 3.9), (-1.9, 5.3), (-0.1, 6.05)], 'cut', vmax=4.5, tag='flash')
    tp = TP_HPBAD                              # V3: pass time of V2 kept (the flash ends 0.7 m higher)
    p.move('O2', r3(c + 0.7), [(5.3, 7.2)], 'adjust', tag='pivot')
    c2 = p.pass_('O2', 'O5', tp, fl=0.769, mark='p_flash')     # V2 flight kept
    p.claim(type='open', player='O5', at='p_flash_c', min=1.6, says='the flash catches it: nobody in the lane')
    # the defense chases: X2 steps up from the weak side, X5 back to the rim, the weak wing is open
    p.zone(tp, {'X2': (-0.7, 5.0), 'X5': (0.4, 2.4), 'X3': (1.6, 5.15)}, only={'X2', 'X5', 'X3'}, react={'X2': 0.3, 'X5': 0.25, 'X3': 0.2})
    tk = r3(c2 + 1.0)
    c3 = p.pass_('O5', 'O3', tk, mark='p_kick')
    p.move('X2', r3(tk + 0.45), [(-3.9, 6.4)], 'closeout', tag='chasing')
    p.claim(type='open', player='O3', at='p_kick_c', min=2.2, says='one pass and the weak wing is open')
    p.shot('O3', r3(c3 + 0.6), three=True)
    return reg(p)


def hpin():
    p = P131('e2al13-hpin', 'E2AL-013 ch7: the ball gets into the high post - middle plays it, chaser digs, wings pinch', concept=C)
    p.start({'O1': 'L_SLOT', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (2.75, 2.35)}, Z('L_SLOT'))
    t = 0.6
    p.move('O5', t, [(1.6, 3.9), (0.55, 6.05)], 'cut', tag='flash')
    tp = TP_HPIN                               # V3: pass time of V2 kept
    c = p.pass_('O1', 'O5', tp, style='bounce', mark='p_in')
    hp = {'X3': (0.4, 5.05), 'X1': (0.85, 7.05), 'X2': (-2.6, 5.75), 'X4': (2.85, 5.65), 'X5': (0.0, 2.35)}
    p.zone(tp, hp, catch=c, onball='X3', react={'X3': 0.05})
    p.mark('dig', r3(p.m['X1'].t))
    p.act('X3', {'type': 'closeout', 'face': 'O5', 'from': r3(c), 'to': r3(c + 1.6)})
    p.act('X1', {'type': 'face', 'face': 'O5', 'from': r3(c), 'to': r3(c + 1.6)})
    tb = r3(c + 1.7)
    c2 = p.pass_('O5', 'O1', tb, mark='p_out')
    p.zone(tb, 'L_SLOT', catch=c2, onball='X1')
    return reg(p, end=c2 + 1.8)


# ------------------------------------------------------------------------------------ CH8: skip passes
SSET = {'O1': (-1.6, 8.9), 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-6.65, 1.45)}


def skipw():
    p = P131('e2al13-skipw', 'E2AL-013 ch8: skip to the weak-side wing, X2 closes out short, everybody slides', concept=C)
    w = dict(Z('R_WING'))
    w['X1'] = (2.2, 7.95)
    p.start(SSET, w, ball='O2')
    t = 1.0
    c = p.pass_('O2', 'O3', t, style='overhead', arc=3.4, mark='p_skip')
    p.zone(t, 'L_WING', catch=c, onball='X2', react={'X2': 0.05}, over={'X2': (-3.9, 6.05)})   # short: stops a step early
    p.act('X2', {'type': 'closeout', 'face': 'O3', 'from': r3(c - 0.2), 'to': r3(c + 1.2)})
    tb = r3(c + 1.6)
    c2 = p.pass_('O3', 'O1', tb, mark='p_back')
    p.zone(tb, 'L_SLOT', catch=c2, onball='X1')
    return reg(p, end=c2 + 1.6)




STUNT_PT, RECOVER_PT = (-3.95, 3.05), (-4.85, 4.45)
X5_VMAX = float(__import__('os').environ.get('E2AL13_X5_VMAX', '4.45'))   # V8: baseline sprint top speed (was 5.5)      # V5 stunt of the near wing (coach frame)


def skipc(mode):
    good = mode == 'good'
    p = P131(f'e2al13-skipc{mode}', f'E2AL-013 ch8: skip to the far corner, baseline defender {"leaves early" if good else "leaves late"}', concept=C)
    w = dict(Z('R_WING'))
    w['X1'] = (2.2, 7.95)
    w['X5'] = (1.6, 1.5)        # V3: both corners filled -> the baseline defender splits them from the ball-side rim
    p.start(SSET, w, ball='O2')
    t = 1.0
    p.mark('windup', r3(t - 0.5))
    # V3 (C-013-2): no author flight time (fl=2.0 floated the ball to 6.55 m); the flight cap gives ~1.0 s, apex <= 3.4 m.
    # The defence makes the difference: good = X5 leaves on the wind-up and arrives to CONTEST, late = leaves on the catch
    c = p.pass_('O2', 'O5', t, style='overhead', arc=3.4, mark='p_skip')
    lc = dict(Z('L_CORNER'))
    if good:
        # X5 reads the passer's wind-up and sprints the baseline; everybody else slides to the left-corner picture
        p.zone(t, {k: v for k, v in lc.items() if k not in ('X5', 'X2')}, catch=c, only={'X1', 'X3', 'X4'})
        # V5 (owner 20 Dec): the near (left) wing STUNTS: a short, realistic fake of help at the catcher while the ball is
        # in the air, hands up at the catch (the shooter hesitates), then he recovers to his own job, the wing (O3) and
        # the pass back. He never leaves his area: the stunt point is ~3.4 m from the catcher (one step + hands, he never leaves his lane), the recovery ends 2.5 m from O3.
        # The definitive closeout belongs to X5.
        p.move('X2', r3(t + 0.12), [STUNT_PT], 'run', vmax=4.6, tag='stunt')
        p.act('X2', {'type': 'closeout', 'face': 'O5', 'from': r3(c - 0.3), 'to': r3(c + 0.3)})
        p.mark('stunt', r3(c - 0.1))
        p.move('X2', r3(c + 0.32), [RECOVER_PT], 'run', vmax=4.2, tag='stunt recover')
        p.act('X2', {'type': 'face', 'face': 'O3', 'from': r3(c + 0.32), 'to': r3(c + 1.3)})
        p.mark('recover', r3(p.m['X2'].t))
        p.claim(type='near', a='X2', b='O5', at='stunt', max=3.7, says='the near wing fakes help at the catcher')
        # V3: leaves on the wind-up (0.5 s before the release), sprints the baseline and arrives short, hands high, as the
        # catch turns into a shot: the shot is CONTESTED (not a deflection), the corner swings it
        # V8 (owner 28 Dec, 4:16): X5 arrived so early that the near-wing stunt looked useless. He still leaves on the
        # wind-up, but his baseline run is a touch slower (vmax 5.5 -> X5_VMAX): he gets there ~0.3 s later, after the
        # stunt has made the shooter hesitate. No pause: same path, same start, lower top speed.
        p.move('X5', r3(t - 0.5), [(-5.45, 0.95)], 'closeout', vmax=X5_VMAX, tag='baseline sprint')
        p.act('X5', {'type': 'closeout', 'face': 'O5', 'from': r3(p.m['X5'].t - 0.35), 'to': r3(c + 1.6)})
        p.mark('arrive', r3(p.m['X5'].t))
        p.mark('contest', r3(max(c + 0.45, p.m['X5'].t)))   # V8: the stunt bought the time, the contest comes on his arrival
        p.claim(type='near', a='O5', b='X5', at='contest', max=1.7, says='X5 left on the wind-up: the corner three is contested')
        tb = r3(c + 1.3)
        c2 = p.pass_('O5', 'O3', tb, mark='p_swing')
        p.zone(tb, 'L_WING', catch=c2, onball='X2')
        return reg(p, end=c2 + 1.6)
    # late: X5 watches the ball until the catch; the others slide, the corner shoots
    p.zone(t, {k: v for k, v in lc.items() if k != 'X5'}, catch=c, only={'X1', 'X2', 'X3', 'X4'})
    p.move('X5', r3(c + 0.1), [(-1.6, 1.15), (-5.3, 1.0)], 'run', tag='late')
    p.act('X5', {'type': 'face', 'face': 'ball', 'from': r3(t), 'to': r3(c)})
    p.mark('late', c)
    p.claim(type='open', player='O5', at='p_skip_c', min=2.5, says='the baseline defender left late: open corner three')
    p.shot('O5', r3(c + 0.45), three=True)
    return reg(p)


# ------------------------------------------------------------------------------------ CH9: rebounding + MISTAKE #5
RSET = {'O1': (-2.3, 8.6), 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.75, 2.35)}


def reb(mode):
    good = mode == 'good'
    p = P131('e2al13-reb' if good else 'e2al13-rebbad', 'E2AL-013 ch9: rebounding after a trap' + ('' if good else ' (no box-out)'), concept=C)
    tr = dict(Z('R_WING_TRAP'))
    p.start(RSET, tr, ball='O2')
    p.act('X4', {'type': 'closeout', 'face': 'O2', 'from': 0.0, 'to': 1.2})
    p.act('X1', {'type': 'closeout', 'face': 'O2', 'from': 0.0, 'to': 1.2})
    t = 1.0
    c = p.pass_('O2', 'O1', t, style='overhead', arc=3.6, mark='p_out')
    sl = dict(Z('L_SLOT'))
    p.zone(t, sl, catch=c, onball='X1', kinds={'X1': 'run'}, react={'X1': 0.5})
    rel = r3(c + 0.6)
    rim = p.miss('O1', rel, hit=0.35, three=True)
    p.mark('miss', rel)
    # offence crashes
    if good:
        p.move('O5', r3(rel + 0.3), [(-2.1, 1.7)], 'jog', tag='crash')
    p.move('O4', r3(rel + 0.3), [(4.6, 1.9)], 'jog', tag='crash')
    p.move('O3', r3(rel + 0.4), [(-4.3, 4.6)], 'jog', tag='crash')
    # gev2 remake (23 Dec): in the no-box-out version X4 stays at (3.3, 5.75); O2 stopped 0.63 m from him and the new
    # bodies went through each other (65 frames). O2 crashes a step deeper, beside X4, not into him.
    p.move('O2', r3(rel + 0.4), [(3.6, 5.2) if good else (3.75, 4.6)], 'jog', tag='crash')
    if good:
        bo = r3(rel + 0.25)
        p.boxout('X5', 'O5', bo, r3(rim + 1.0))
        p.boxout('X3', 'O2', bo, r3(rim + 1.0), kind='run')
        p.boxout('X4', 'O4', bo, r3(rim + 1.0), kind='run')
        p.boxout('X2', 'O3', bo, r3(rim + 1.0))
        p.move('X1', r3(rel + 0.4), [(-0.6, 5.4)], 'jog', tag='long rebound')
        cr = p.rebound('X1', r3(rim + 0.95), H=0.25)
        # outlet: X2 leaks to the left lane, X1 hits him, he runs
        p.move('X2', r3(cr + 0.1), [(-3.1, 5.7), (-4.2, 8.6)], 'run', vmax=4.5, tag='outlet')
        to = r3(max(cr + 1.0, p.m['X2'].t - 0.2))
        c2 = p.pass_('X1', 'X2', to, mark='p_outlet')
        catch_x(p, 'X2', 'X1', to, c2)
        p.dribble('X2', r3(c2 + 0.35), r3(c2 + 2.2), [(-3.9, 11.2)], kind='jog', mark='run')
        return reg(p, end=c2 + 2.4)
    # no box-out: everybody turns to watch the ball, O5 steps in and takes it
    # V5 (owner 20 Dec, 5:40/5:42): O5 no longer runs under the backboard and through X5, and the rebound no longer
    # floats 1.3 s (it read as leaving the court). O5 takes two steps forward to the ball-side block, eyes on the miss,
    # jumps and catches it at the apex. The second chance is a kick-out to the shooter for a SECOND SHOT (the v33 rig
    # has one jump clip per player: a rebound jump + a put-back layup by the same player dropped the rebound jump and
    # the ball never reached his hands). The chaser sank to watch the rebound: nobody finds a body, O1 is open again.
    for x in ('X5', 'X3', 'X4', 'X2'):
        p.act(x, {'type': 'face', 'face': 'rim', 'from': r3(rel), 'to': r3(rim + 1.2)})  # watch the shot (a 'ball' look recursed in the v33 rig)
    p.move('X1', r3(rel + 0.4), [(-1.25, 6.0)], 'jog', vmax=2.4, tag='watches the rebound')
    p.act('X1', {'type': 'face', 'face': 'rim', 'from': r3(rel + 0.4), 'to': r3(rim + 1.4)})
    p.move('O5', r3(rel + 0.75), [(-2.1, 2.05)], 'jog', vmax=2.6, tag='free')
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(rel + 0.35), 'to': r3(rim + 0.2)})   # eyes on the miss
    cr = p.rebound('O5', r3(max(rim + 0.9, p.m['O5'].t + 0.05)), H=0.25)
    p.claim(type='open', player='O5', at='reb', min=0.9, says='no body on him: free offensive rebound')
    tk = r3(cr + 0.75)
    c2 = p.pass_('O5', 'O1', tk, mark='p_kick')
    p.claim(type='open', player='O1', at='p_kick_c', min=2.0, says='the chaser watched the rebound: open second shot')
    s_in = p.shot('O1', r3(c2 + 0.6), three=True, mark='second')     # gev2 remake: 0.1 s more to set the feet (catch into the arm, flat entry)
    return reg(p)


# ------------------------------------------------------------------------------------ MISTAKE #1: static zone
def static():
    p = P131('e2al13-static', 'E2AL-013 MISTAKE #1: a static zone, open shot', concept=C)
    p.start({**FIVE, 'O2': (5.6, 7.7)}, Z('TOP'))
    t = 1.2
    c = p.pass_('O1', 'O2', t, mark='p_wing')
    # the zone waits for the catch; the wing then jogs out late
    p.zone(t, {'X4': (4.6, 6.75)}, only={'X4'}, react={'X4': 1.0}, kinds={'X4': 'jog'})
    p.mark('wait', c)
    p.claim(type='open', player='O2', at='p_wing_c', min=1.9, says='the zone did not move on the pass: open shot')
    p.shot('O2', r3(c + 0.55), three=True)
    return reg(p)


if __name__ == '__main__':
    rot(); ctrap(); trapsoft(); wtrap(); hpgood(); hpbad(); hpin(); skipw(); skipc('good'); skipc('late')
    reb('good'); reb('bad'); static()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print(len(ALL), 'plays:', ', '.join(ALL))
