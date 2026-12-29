#!/usr/bin/env python3
"""E2A LEARN 010 - THE 2-2-1 FULL-COURT PRESS: every play of the lesson (game speed; the edit remaps time).

Built with learn/lib/press221.py (ONE rule set: SET / CATCH / TRAP / BACK / MIDDLE / FORWARD / FORWARD_TRAP / LONG /
2-3 fallback) on learn/lib/fullcourt.py + playkit.py. Offense O1-O5 (O4 inbounds after the made basket and steps in to
SAFE, O1 / O2 first receivers, O3 middle between the lines, O5 deep); defense X1-X5 = D1-D5 (X1 / X2 front line right /
left, X3 / X4 second line right / left, X5 safety). Inbound from the RIGHT of the basket; first catch right (side +1).
Teaching mistakes are flagged (learnMeta.flags.mistake) so the validators report them instead of failing them.

Reusable for E2AL-011: the helpers below (first_catch, sideline_trap) build the standard 2-2-1 possession that the
offence lesson attacks.

  python3 learn/episodes/E2AL-010/plays.py        -> template/tactical/plays/e2al10-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3  # noqa: E402
from press221 import setup221, press221_spots, trap_spots, d5_spot, man_spots, SAFE, hold_all  # noqa: E402
from fullcourt import LOB_ZCAP, LOB_ZMEAN  # noqa: E402
import math  # noqa: E402

ALL = {}
CATCH_PT = (4.1, 23.0)          # first catch: wide, just above the backcourt free-throw line extended
TRAP_PT = (6.1, 17.7)           # sideline trap point near half court (2.3 m before the centre line)


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'flags': p.flags, **meta}
    p.write()
    return p


def go(p, pid, t, pts, kind='run', tag=None):
    """a move that starts at t or right after the player's current move"""
    return p.move(pid, max(t, p.m[pid].t + 0.02), pts, kind, tag=tag)


def lob_release(p, a, b, tc, arc=3.0, speed=11.0):
    """V9: the release time of a lob a -> b that is caught at tc (same flight rule as fullcourt.lob)"""
    t = tc - 1.0
    for _ in range(6):
        pa, pb = p.pos(a, t), p.pos(b, t + 0.9)
        fl = max(0.6, 0.2 + math.hypot(pa[0] - pb[0], pa[1] - pb[1]) / speed)
        fl = max(0.6, r3(min(fl, math.sqrt(8 * max(0.2, min(arc, LOB_ZCAP) - LOB_ZMEAN) / 9.81))))
        t = tc - fl
    return r3(t)


def time_at_y(p, pid, y, after=0.0):
    """first time after `after` the player's track crosses y (moving towards the basket)"""
    w = p.m[pid].wp
    for a, b in zip(w, w[1:]):
        if b[0] > after and a[2] >= y >= b[2]:
            f = (a[2] - y) / max(1e-9, a[2] - b[2])
            return r3(a[0] + (b[0] - a[0]) * f)
    raise ValueError((pid, y))


def moving_catch(p, passer, rec, t_cut, path, catch_y, kind='run', arc=3.0, over_trap=None, mark='middle', drive_tag='drive', hand=None):
    """V9 (owner 2026-12-28, 3:54): the receiver catches ALREADY MOVING towards the basket and the first dribble is linked
    to the catch (no stop): ONE run along `path` (cut + drive); the lob is timed to arrive when he is past catch_y or
    reaches 3.3 m/s (caught under control, still accelerating; test-play: receiver <= 3.5 m/s), whichever is first; the
    dribble starts on the catch (playkit.secure_catches keeps the ball in the pocket 0.3 s while he runs = the gather)."""
    import copy
    te = p.tb + (1.0 if p.ball and p.ball[-1]['type'] == 'pass' else 0.0)   # pass_ min_hold after a catch
    real = p.m[rec]
    for _ in range(6):
        sim = copy.deepcopy(real)
        sim.go(max(t_cut, sim.t), path, kind)
        p.m[rec] = sim
        tc = time_at_y(p, rec, catch_y, t_cut)
        w = [q for q in sim.wp if q[0] >= t_cut]
        for a_, b_ in zip(w, w[1:]):
            if math.hypot(b_[1] - a_[1], b_[2] - a_[2]) / max(1e-6, b_[0] - a_[0]) > 3.3 or b_[0] >= tc:
                tc = min(tc, r3(a_[0]))
                break
        t = lob_release(p, passer, rec, tc, arc)
        p.m[rec] = real
        if t >= te - 1e-3:
            break
        t_cut = r3(t_cut + te - t + 0.02)
    end = p.move(rec, t_cut, path, kind, tag=drive_tag)
    c = p.lob(passer, rec, t, arc=arc, over_trap=over_trap, mark=mark, speed=11.0)
    p.ball.append({'type': 'hold', 'player': rec, 'from': r3(c), 'to': r3(end), 'dribble': True, **({'hand': hand, 'handSet': True} if hand else {})})
    p.tb = r3(end)
    p.dribbles.append((rec, r3(c), r3(end)))
    p.mark('broken', c)
    return t, c, end


def first_catch(p, t_in=1.0, catch=CATCH_PT, x1=(3.35, 22.15), o3=None, o5=None):
    """made basket -> O1 releases wide, inbound, the CATCH rule (X1 contains inside, X2 drops to the middle lane,
    X3 up the line, X4 slides in, X5 shades). Returns the catch time."""
    p.move('O1', t_in - 0.55, [catch], 'cut', tag='release wide')
    c = p.inbound('O4', 'O1', t_in, style='chest', step_in=SAFE)
    p.press221(t_in, 'CATCH', 1, over={'X1': x1})
    p.move('O2', t_in + 0.3, [(-3.9, 23.4)], 'jog', tag='reversal outlet')
    if o3:
        p.move('O3', t_in + 0.3, [o3], 'jog')
    if o5:
        p.move('O5', t_in + 0.4, [o5], 'jog')
    p.mark('catch', c)
    p.act('O1', {'type': 'face', 'face': 'rim', 'from': r3(c), 'to': r3(c + 0.9)})
    return c


def sideline_trap(p, c, ball=TRAP_PT, dribble=2.0, x3_go=0.95, early=False, extra=None):
    """O1 attacks the sideline with the dribble, X1 stays on the inside hip, X3 steps up and cuts off the sideline as the
    dribble arrives (TRAP); behind the trap X2 = middle lane, X4 = frontcourt middle, X5 = ball side and deepest.
    Returns the time the trap is set (end of the dribble)."""
    t0 = r3(c + 0.45)
    d = p.dribble('O1', t0, t0 + dribble, [(5.35, 21.2), (5.95, 19.4), ball], 'jog', mark='dribble')
    p.move('X1', t0 + 0.12, [(4.5, 20.9), (trap_spots(ball)['X1'])], 'run', tag='inside hip')
    sp = trap_spots(ball, 1, extra)
    # the rest rotate with the ball; the second-line trapper leaves at x3_go of the dribble (arrives with it)
    p.press221(t0 + 0.35, 'TRAP', 1, spots={k: v for k, v in sp.items() if k in ('X2', 'X4', 'X5')})
    go = t0 + (0.15 if early else x3_go)
    p.move('X3', go, [sp['X3']], 'run' if not early else 'cut', tag='step up, cut off the sideline')
    p.mark('trap', d)
    p.trap(d, 'O1', 'X1', 'X3', until=d + 2.6, settle=0.55)
    p.act('O1', {'type': 'face', 'face': 'rim', 'from': r3(d + 0.05), 'to': r3(d + 2.4)})
    return d


def offense_core(p, c):
    """offense spacing behind / around the trap: O3 middle between the lines, O5 up the line in the frontcourt, O2 weak
    side reversal outlet, O4 safety behind the ball"""
    p.move('O3', c + 0.7, [(0.4, 18.6)], 'jog', tag='middle')
    p.move('O5', c + 0.6, [(4.0, 11.4)], 'jog', tag='up the line, frontcourt')
    p.move('O2', c + 1.1, [(-3.2, 21.6)], 'jog', tag='weak side')


def core_play(pid, title, d5=True, **kw):
    p = setup221(pid, title)
    p.auto_d5 = d5
    c = first_catch(p)
    offense_core(p, c)
    d = sideline_trap(p, c, **kw)
    return p, c, d


# =========================================================================== CORE: SET -> first catch -> sideline trap
p, c, d = core_play('e2al10-core', 'Set, first catch, sideline trap')
reg(p, end=r3(d + 3.0))

# mirrored core (left side, same rules): X2 + X4 trap, X1 middle lane, X3 frontcourt middle
p = setup221('e2al10-core-left', 'The same press, mirrored: trap on the left')
p.move('O2', 0.45, [(-4.1, 23.0)], 'cut', tag='release wide')
c = p.inbound('O4', 'O2', 1.0, style='chest', step_in=SAFE, fl=0.88)  # V4 SYS-2: chest pass apex <= 2.4 m (0.97 s flew 2.53 m)
p.press221(1.0, 'CATCH', -1, over={'X2': (-3.35, 22.15)})
p.move('O1', 1.3, [(3.9, 23.4)], 'jog')
p.move('O3', c + 0.7, [(-0.9, 17.2)], 'jog')
p.move('O5', c + 0.6, [(-4.0, 11.4)], 'jog')
t0 = r3(c + 0.45)
bl = (-TRAP_PT[0], TRAP_PT[1])
dl = p.dribble('O2', t0, t0 + 2.0, [(-5.35, 21.2), (-5.95, 19.4), bl], 'jog')
p.move('X2', t0 + 0.12, [(-4.5, 20.9), trap_spots(bl, -1)['X2']], 'run', tag='inside hip')
sp = trap_spots(bl, -1)
p.press221(t0 + 0.35, 'TRAP', -1, spots={k: v for k, v in sp.items() if k in ('X1', 'X3', 'X5')})
p.move('X4', t0 + 0.95, [sp['X4']], 'run')
p.trap(dl, 'O2', 'X2', 'X4', until=dl + 2.6, settle=0.55)
p.mark('trap', dl)
reg(p, end=r3(dl + 3.0))

# =========================================================================== CHAPTER 3: the first line
# reversal (V9 owner 2026-12-28): catch right, ball back to O4 (PHASE A: X1 stays with the passer, X2 out on the
# inbounder, X4 up to the middle), then to O2 (PHASE B: X2 takes the ball, X1 drops to the middle, X3 holds the middle,
# X4 goes out in front, up the line, for the next trap)
p = setup221('e2al10-reverse', 'Reversal: the front line moves together')
c = first_catch(p)
t = r3(c + 1.3)
cb = p.pass_('O1', 'O4', t, style='chest', fl=0.42)
p.move('O1', t + 0.3, [(4.6, 22.3)], 'adjust', tag='relocates after the pass')
p.move('O2', t + 0.2, [(-4.2, 22.7)], 'jog')
p.back221(t, SAFE, (4.6, 22.3), o3=p.m['O3'].pos)
t2 = r3(cb + 1.05)
c2 = p.pass_('O4', 'O2', t2, style='chest')
p.reverse221(t2, (-4.2, 22.7), o3=p.m['O3'].pos)
p.move('O4', t2 + 0.4, [(0.4, 24.6)], 'jog', tag='safety behind the ball')
p.mark('back', t)
p.mark('rev', t2)
p.mark('rev_c', c2)
reg(p, end=r3(c2 + 2.0))

# WRONG: D1 jumps at the ball, D2 chases too: the gap opens, one pass through the middle beats two defenders
p = setup221('e2al10-chase-bad', 'Mistake: chasing the ball opens the middle')
c = first_catch(p, x1=(3.35, 22.15))
p.flags['mistake'] = 'chase'
p.move('X1', c + 0.2, [(4.1, 22.15)], 'run', tag='jumps at the ball (wrong)')
p.move('X2', c + 0.25, [(3.0, 23.45)], 'run', tag='chases too (wrong)')
p.move('O3', c + 0.35, [(0.6, 20.4)], 'cut', tag='flash to the gap')
t = r3(c + 1.15)
cm = p.lob('O1', 'O3', t, arc=3.0, over_trap=['X1'], mark='middle', speed=11.0)
p.press221(t, 'MIDDLE', 1, over={'X3': (0.9, 17.9), 'X1': (3.0, 15.6), 'X2': (1.5, 16.3)}, react={'X1': 0.4, 'X2': 0.4})
p.dribble('O3', cm + 0.3, cm + 1.4, [(-0.6, 18.7)], 'jog')
p.move('O5', c + 0.6, [(-1.2, 10.6)], 'jog')
reg(p, end=r3(cm + 2.0))

# =========================================================================== CHAPTER 4: the trap
# WRONG: unsupported / early trap: D3 leaves the second line before the dribble arrives, the pass up the line is open
p = setup221('e2al10-early-bad', 'Mistake: the second line traps too early')
c = first_catch(p)
p.flags['mistake'] = 'trap-early'
p.move('O3', c + 0.7, [(0.9, 17.2)], 'jog')
p.move('O2', c + 1.1, [(-3.2, 21.6)], 'jog')
t0 = r3(c + 0.45)
p.move('X3', t0 - 0.2, [(4.9, 20.6)], 'cut', tag='leaves early (wrong)')
p.move('X1', t0 + 0.1, [(4.2, 21.5)], 'run')
d = p.dribble('O1', t0, t0 + 1.0, [(5.0, 21.9)], 'jog')
p.press221(t0 + 0.35, 'TRAP', 1, spots={'X2': (1.6, 20.6), 'X4': (-0.6, 12.4), 'X5': (2.2, 9.0)})
p.auto_d5 = False   # the mistake: the safety reacts late (explicit below)
p.move('O5', c + 0.2, [(5.9, 15.6)], 'cut', tag='up the line, behind the trap')
p.trap(d, 'O1', 'X1', 'X3', until=d + 0.9, settle=0.4)
t = r3(d + 0.6)
cu = p.lob('O1', 'O5', t, arc=3.4, over_trap=['X1', 'X3'], mark='upline', speed=11.0)
p.dribble('O5', cu + 0.25, cu + 1.6, [(5.6, 11.0)], 'run')
p.move('X5', cu - 0.3, [(4.3, 9.6)], 'run', tag='late')
p.move('X3', cu + 0.1, [(4.9, 14.2)], 'sprint', tag='chases')
p.move('X1', cu + 0.2, [(3.4, 16.4)], 'sprint')
reg(p, end=r3(cu + 2.4))

# =========================================================================== CHAPTER 6: five situations (from the trap)
# 1 pass back to the inbounder (V9 PHASE A): X1 stays with the passer, X2 comes out to contain the inbounder (oriented
#   to his own side), X4 steps up to protect the middle, X3 back to the up-the-line lane, X5 close to O5. No trap.
p, c, d = core_play('e2al10-s1-back', 'Situation 1: the pass back')
t = r3(d + 1.2)
cb = p.lob('O1', 'O4', t, arc=3.6, over_trap=['X1', 'X3'], mark='back')
p.move('O1', t + 0.4, [(4.6, 21.6)], 'jog', tag='release up')
p.move('O2', t + 0.3, [(-4.2, 22.8)], 'jog')
p.move('O3', t + 0.4, [(0.4, 18.2)], 'jog')
p.back221(t, SAFE, (4.6, 21.6), o3=(0.4, 18.2), kinds={'X2': 'sprint', 'X4': 'sprint', 'X1': 'run', 'X3': 'run'},
          react={'X1': 0.3, 'X2': 0.15, 'X4': 0.2, 'X3': 0.35})
reg(p, end=r3(cb + 2.2))

# 2 reversal (V9 PHASE A -> B -> C): back to O4 (phase A as above), then to O2: X2 slides to contain the new receiver,
#   X4 leaves the middle and goes out in front to trap with X2, X3 holds the middle during the transition, X1 drops into
#   the middle lane; O2 attacks the sideline and the NEW TRAP is set (X2 + X4), then X3 takes the weak diagonal and X1
#   owns the middle; X5 inside, close to O5.
p, c, d = core_play('e2al10-s2-reverse', 'Situation 2: the reversal')
t = r3(d + 1.2)
cb = p.lob('O1', 'O4', t, arc=3.6, over_trap=['X1', 'X3'], mark='back')
p.move('O1', t + 0.4, [(4.6, 21.6)], 'jog')
p.move('O2', t + 0.3, [(-4.3, 22.8)], 'jog')
p.move('O3', t + 0.4, [(-0.4, 18.2)], 'jog')
p.back221(t, SAFE, (4.6, 21.6), o3=(-0.4, 18.2), kinds={'X2': 'sprint', 'X4': 'sprint', 'X1': 'run', 'X3': 'run'},
          react={'X1': 0.3, 'X2': 0.15, 'X4': 0.2, 'X3': 0.35})
t2 = r3(cb + 1.0)
c2 = p.pass_('O4', 'O2', t2, style='chest', mark='rev')
p.move('O5', t2 + 0.3, [(-4.0, 11.4)], 'jog', tag='up the line, ball side')
p.reverse221(t2, (-4.3, 22.8), o3=(-0.4, 18.2), react={'X2': 0.1, 'X4': 0.15, 'X3': 0.2, 'X1': 0.25})
p.move('O1', t2 + 0.5, [(3.4, 21.0)], 'jog', tag='weak side')
p.move('O4', t2 + 0.4, [(-0.8, 24.4)], 'jog', tag='safety behind the ball')
t0 = r3(c2 + 0.45)
bl = (-TRAP_PT[0], TRAP_PT[1])
sp = trap_spots(bl, -1)
d2 = p.dribble('O2', t0, t0 + 1.9, [(-5.35, 21.0), (-5.95, 19.4), bl], 'jog', mark='dribble2')
go(p, 'X2', t0 + 0.12, [(-4.5, 20.7), sp['X2']], 'run', tag='inside hip')
go(p, 'X4', t0 + 0.9, [sp['X4']], 'run', tag='new trap: in front, cuts off the sideline')
x1_in = go(p, 'X1', t0 + 0.35, [sp['X1']], 'run', tag='middle lane')
p.mark('x3_diag', r3(max(min(d2 - 0.35, x1_in - 1.1), p.m['X3'].t + 0.02)))
go(p, 'X3', min(d2 - 0.35, x1_in - 1.1), [sp['X3']], 'run', tag='weak diagonal as the trap is set (X1 takes the middle)')
p.d5_follow(t0 + 0.5)
p.trap(d2, 'O2', 'X2', 'X4', until=d2 + 2.2, settle=0.55)
p.mark('trap2', d2)
p.act('O2', {'type': 'face', 'face': 'rim', 'from': r3(d2 + 0.05), 'to': r3(d2 + 2.0)})
# V9 QC: the outlets look for the ball (O3 flashes behind X1, O1 cuts down the weak side = the diagonal X3 now covers)
p.move('O3', d2 - 0.4, [(-0.9, 19.6)], 'jog', tag='flashes for the outlet')
p.move('O1', d2 - 0.2, [(3.2, 15.4)], 'jog', tag='weak-side cut: the diagonal threat')
go(p, 'X3', p.m['O1'].t - 0.9, [(1.8, 14.0)], 'adjust', tag='weak diagonal: on the cutter')
reg(p, end=r3(d2 + 2.4))

# 3 the middle (from the first catch, before the trap): the nearest second-liner stops the ball, the front line sprints
#   back below it, X4 drops middle-deep, X5 holds the basket
p = setup221('e2al10-s3-middle', 'Situation 3: the pass into the middle')
c = first_catch(p)
p.move('O3', c + 0.25, [(1.7, 19.4)], 'cut', tag='flash to the gap')
p.move('O5', c + 0.5, [(-1.0, 11.2)], 'jog')
t = r3(c + 1.1)
cm = p.lob('O1', 'O3', t, arc=3.0, over_trap=['X1'], mark='middle', speed=11.0)
p.press221(t, 'MIDDLE', 1, over={'X3': (1.75, 18.1), 'X1': (3.1, 15.8), 'X2': (-1.9, 16.2), 'X4': (-1.2, 12.8), 'X5': (0.0, 7.2)},
           kinds={'X1': 'sprint', 'X2': 'sprint'})
p.move('O1', t + 0.4, [(5.2, 19.6)], 'run', tag='up the line')
p.move('O2', t + 0.3, [(-4.4, 18.6)], 'run', tag='wide lane')
reg(p, end=r3(cm + 2.4))

# 4 up the sideline past the trap: X5 stops the ball in front, contain (X4 not home yet)
p, c, d = core_play('e2al10-s4-forward', 'Situation 4: the pass up the sideline (contain)')
p.move('O5', d + 0.2, [(5.95, 12.6)], 'cut', tag='up the line')
t = r3(max(d + 1.1, p.m['O5'].t - 0.75))
cf = p.lob('O1', 'O5', t, arc=3.4, over_trap=['X1', 'X3'], mark='forward')
p.press221(t, 'FORWARD', 1, over={'X5': (5.05, 11.45)}, kinds={'X3': 'sprint', 'X1': 'sprint', 'X4': 'sprint'})
p.move('O1', t + 0.4, [(4.8, 16.0)], 'run')
p.move('O3', t + 0.3, [(0.4, 13.8)], 'run')
reg(p, end=r3(cf + 2.6))

# 4b second trap: X4 already has the basket and X3 is close -> X3 chases from behind, X5 in front
p, c, d = core_play('e2al10-s4-trap', 'Situation 4: second trap with support')
p.move('O5', d + 0.2, [(5.95, 12.6)], 'cut', tag='up the line')
t = r3(max(d + 1.1, p.m['O5'].t - 0.75))
cf = p.lob('O1', 'O5', t, arc=3.4, over_trap=['X1', 'X3'], mark='forward')
p.press221(t, 'FORWARD_TRAP', 1, over={'X3': (5.4, 13.4), 'X5': (5.2, 11.85), 'X4': (-0.3, 4.8)}, kinds={'X3': 'sprint', 'X1': 'sprint', 'X4': 'sprint'}, react={'X4': 0.0})
p.move('O1', t + 0.4, [(4.6, 16.4)], 'run')
p.move('O3', t + 0.3, [(0.6, 14.4)], 'run')
p.trap(r3(cf + 0.5), 'O5', 'X3', 'X5', until=r3(cf + 2.4), settle=0.7)
reg(p, end=r3(cf + 2.8))

# 5 the long pass: X5 stays between ball and basket and delays, everybody sprints back
p, c, d = core_play('e2al10-s5-long', 'Situation 5: the long pass')
t = r3(d + 1.0)
p.move('O5', d - 0.3, [(5.3, 6.2)], 'cut', tag='deep, behind the second line')
cl = p.lob('O1', 'O5', t, arc=3.8, over_trap=['X1', 'X3'], mark='long', speed=11.0)  # V4 (C-010-1): arc 4.6 -> 3.8; fullcourt.lob caps the flight (SYS-2)
p.press221(t, 'LONG', 1, over={'X5': (3.75, 4.75), 'X4': (-0.5, 4.0), 'X3': (2.6, 8.8), 'X1': (1.6, 12.4), 'X2': (-1.6, 11.0)},
           kinds={'X5': 'shuffle', 'X1': 'sprint', 'X2': 'sprint', 'X3': 'sprint', 'X4': 'sprint'})
p.move('O1', t + 0.4, [(4.6, 13.6)], 'run')
p.move('O3', t + 0.3, [(0.8, 12.0)], 'run')
p.move('O5', cl + 0.15, [(5.4, 6.0)], 'adjust', tag='held up')
# 9 Dec review: O5 catches in stride and keeps running ~5 m: he must dribble (it was a travel); held up by X5 after it
assert p.holder == 'O5' and abs(p.tb - cl) < 1e-6
p.ball.append({'type': 'hold', 'player': 'O5', 'from': r3(cl), 'to': r3(cl + 1.5), 'dribble': True})
p.tb = r3(cl + 1.5)
reg(p, end=r3(cl + 2.6))

# =========================================================================== CHAPTER 7 + 11 (P2): controlled pressure
# containment: no trap, push the ball wide, burn the clock; the ball crosses late and the defence is already in its 2-3
p = setup221('e2al10-contain', 'Containment: no trap, the ball crosses late')
c = first_catch(p)
p.move('O3', c + 0.7, [(-0.6, 16.0)], 'jog')
p.move('O5', c + 0.6, [(-2.2, 8.6)], 'jog')
p.move('O2', c + 1.1, [(-3.4, 20.6)], 'jog')
t0 = r3(c + 0.5)
d1 = p.dribble('O1', t0, t0 + 2.4, [(5.2, 21.4), (5.6, 19.6)], 'walk')
p.move('X1', t0 + 0.15, [(4.7, 20.9), (4.85, 19.05)], 'shuffle', tag='contain, inside hip')
p.press221(t0 + 0.3, 'CATCH', 1, spots={'X2': (1.0, 19.6), 'X3': (4.4, 16.4), 'X4': (-1.4, 15.4), 'X5': (0.4, 7.6)})
# V6 (owner 20 Dec, 5:42 double dribble): O1 keeps dribbling (in place) between the two dribbles; before, the 0.5 s
# gap was a two-hand gather followed by a new dribble. Same path, same marks.
p.ball.append({'type': 'hold', 'player': 'O1', 'from': r3(d1), 'to': r3(d1 + 0.5), 'dribble': True})
p.tb = r3(d1 + 0.5)
p.dribbles.append(('O1', r3(d1), r3(d1 + 0.5)))
d2 = p.dribble('O1', d1 + 0.5, d1 + 3.4, [(5.7, 16.6), (5.4, 13.2)], 'walk', mark='cross')
p.event('cross', r3(d1 + 2.6), player='O1')
p.move('X1', d1 + 0.6, [(4.6, 16.4), (4.3, 12.6)], 'shuffle', tag='contain')
# the press falls back into the 2-3 while the ball comes up slowly
p.zone23(d1 + 1.0, 'R_WING', over={'X1': (3.6, 8.2), 'X3': (4.6, 3.6)})
p.move('X1', d2 + 0.1, [(4.1, 8.4)], 'run')
p.move('O3', d1 + 1.5, [(-0.8, 10.2)], 'jog')  # V4 (S-SPACING): >= 1.5 m from O5 (was 1.28 m)
p.move('O2', d1 + 1.6, [(-4.6, 8.0)], 'jog')
p.move('O4', d1 + 1.4, [(1.4, 16.6)], 'jog')
d3 = p.dribble('O1', d2 + 0.3, d2 + 1.6, [(5.1, 8.6)], 'jog')
p.zone23(d2 + 0.2, 'R_WING', only=['X2', 'X3', 'X4', 'X5'])
p.mark('zone_set', d3)
reg(p, end=r3(d3 + 2.0))

# WRONG (ch 7 risk / mistake 2): unnecessary trap with no middle: X2 joins the ball too, the middle is empty.
# V9 (owner 2026-12-28, 3:54): O3 catches ALREADY RUNNING to the basket and dribbles on the catch, O2 keeps sprinting up
# the left lane, O5 runs the right: THREE attackers against TWO defenders (X4, X5).
p = setup221('e2al10-openmid-bad', 'Mistake: an open middle behind the trap')
c = first_catch(p)
p.move('O3', c + 0.7, [(0.2, 20.3)], 'jog', tag='high in the middle')
p.move('O5', c + 0.6, [(4.0, 11.4)], 'jog', tag='up the line, frontcourt')
p.move('O2', c + 1.1, [(-3.2, 21.6)], 'jog', tag='weak side')
d = sideline_trap(p, c)
p.flags['mistake'] = 'open-middle'
p.move('X2', d - 0.6, [(4.0, 19.2)], 'run', tag='joins the ball (wrong)')
t, cm, de = moving_catch(p, 'O1', 'O3', d + 0.35, [(0.8, 18.6), (0.7, 15.6), (0.6, 13.6)], 18.2,
                         over_trap=['X1', 'X3'], drive_tag='catches running, drives (3 v 2)', hand=-1)
p.auto_d5 = False   # the press is broken: X5 is the last defender (X5 / X4 own the 3 v 2, no D5-follow)
p.move('O5', t + 0.15, [(4.6, 7.2), (4.2, 4.6)], 'run', tag='3 v 2: right lane')
p.move('O2', t + 0.1, [(-4.4, 14.6), (-4.3, 7.0)], 'sprint', tag='3 v 2: keeps running the left lane')
p.press221(t, 'MIDDLE', 1, over={'X3': (2.8, 14.6), 'X4': (0.4, 12.0), 'X5': (2.2, 5.6), 'X1': (3.8, 15.4), 'X2': (2.6, 16.2)},
           react={'X1': 0.5, 'X2': 0.6, 'X3': 0.45, 'X4': 0.15, 'X5': 0.2}, kinds={'X1': 'sprint', 'X2': 'sprint', 'X3': 'sprint', 'X4': 'run'})
p.mark('three_v_two', cm)
_h = next(e for e in p.ball if e['type'] == 'hold' and e.get('player') == 'O3' and e.get('dribble'))
_h['cross'] = [r3(cm + 1.0)]      # left hand away from X3, crossover to the right as X4 steps up on his left
# X4 stops the ball, X5 takes the right side: the left lane is open, O3 finds O2 in stride
# O2 catches at the end of his lane run (under control) and attacks the basket at once
ck = p.pass_('O3', 'O2', max(de + 0.05, p.m['O2'].t - 0.95), style='chest', mark='open_man')
p.dribble('O2', max(ck + 0.05, p.m['O2'].t + 0.02), ck + 1.5, [(-2.2, 3.4)], 'run')
go(p, 'X4', ck - 0.2, [(-1.2, 7.4)], 'run', tag='too late')
# V9 QC (rules gate FROZEN): the 3 v 2 never stops: O3 follows his pass, O5 dives to the dunker spot, O1 trails; the
# beaten defenders sprint back (too late)
p.move('O3', ck + 0.1, [(0.8, 7.4)], 'run', tag='follows the pass: 3 v 2 continues')
p.move('O5', max(ck + 0.3, p.m['O5'].t + 0.02), [(3.0, 2.4)], 'run', tag='dunker spot')
p.move('O1', ck, [(5.0, 13.0)], 'jog', tag='trails up the sideline')
go(p, 'X3', 0, [(2.4, 9.4)], 'sprint', tag='chases back (too late)')
go(p, 'X2', 0, [(3.0, 11.8)], 'sprint', tag='chases back')
go(p, 'X1', 0, [(4.4, 11.0)], 'sprint', tag='chases back')
reg(p, end=r3(ck + 1.8))

# =========================================================================== CHAPTER 8 + 11 (P3): press broken -> 2-3
# quick pass through the middle before the trap: X3 (in the middle, in front of the dribbler) stops the ball (V6: was 'X5'), everybody sprints back, basket - ball - shooter,
# the front line becomes the top of the 2-3, X3 / X4 / X5 the back three.
# V9 (owner 2026-12-28): O3 catches already running to the basket and dribbles on the catch (no stop); O1 / O2 keep
# running their lanes. man=True (possession 3 of chapter 11): the press is beaten and the defence recovers to MAN-TO-MAN
# (X3 stays with the ball, X5 takes the rim first, the others pick up the open attackers and call the matchups).
def broken_play(pid, title, man=False):
    p = setup221(pid, title)
    c = first_catch(p, o3=(-0.5, 19.3))
    p.move('O5', c + 0.4, [(-2.4, 10.4)], 'jog')
    t, cm, de = moving_catch(p, 'O1', 'O3', c + 0.1, [(1.0, 18.9), (2.3, 17.1), (2.5, 14.4), (1.3, 10.8)], 18.6,
                             over_trap=['X1'], drive_tag='catches running, attacks the middle')
    p.auto_d5 = False
    p.press221(t, 'MIDDLE', 1, over={'X1': (3.1, 15.8), 'X2': (-1.9, 16.2), 'X4': (-1.4, 12.6),
                                     'X5': d5_spot((-2.4, 10.4), (1.5, 17.0))}, kinds={'X1': 'sprint', 'X2': 'sprint'},
               only=['X1', 'X2', 'X4', 'X5'])
    p.move('O1', t + 0.3, [(5.4, 17.8), (5.6, 8.6)], 'sprint', tag='fills the lane')
    p.move('O2', t + 0.4, [(-4.8, 16.2), (-5.0, 8.4)], 'sprint', tag='fills the lane')
    p.move('O4', t + 0.6, [(0.6, 18.8)], 'jog')
    if not man:
        go(p, 'X3', t + 0.3, [(2.9, 13.0), (1.2, 5.2)], 'sprint', tag='sprint back below the ball')
        go(p, 'X5', cm + 0.45, [(-0.4, 5.6)], 'run', tag='retreats with the 5, protects the rim')
        go(p, 'X1', 0, [(3.9, 9.8)], 'sprint')
        go(p, 'X2', 0, [(-2.6, 8.4)], 'sprint')
        go(p, 'X4', 0, [(-2.6, 3.2)], 'sprint')
        p.move('O5', cm + 0.5, [(-4.7, 2.4)], 'run')
        p.move('O3', de + 0.1, [(0.6, 10.2)], 'adjust')
        tz = r3(de + 0.5)
        p.zone23(tz, 'TOP', over={'X5': (0.0, 2.9)})
        p.mark('zone23', tz)
        # V10 (owner 29 Dec, no steps with the ball in the hands): O3 keeps a live dribble at the top while the zone sets
        p.ball.append({'type': 'hold', 'player': 'O3', 'from': r3(p.tb), 'to': r3(tz + 2.6), 'dribble': True})
        p.dribbles.append(('O3', r3(p.tb), r3(tz + 2.6)))
        p.tb = r3(tz + 2.6)
        return reg(p, end=r3(tz + 2.6))
    # MAN-TO-MAN recovery
    go(p, 'X3', t + 0.3, [(2.9, 13.0), (1.5, 9.0)], 'sprint', tag='stops the ball and STAYS with him')
    go(p, 'X5', cm + 0.3, [(0.0, 2.7)], 'sprint', tag='rim first')
    go(p, 'X1', 0, [(4.2, 10.2)], 'sprint', tag='sprints back, finds O1')
    go(p, 'X4', 0, [(-3.6, 6.4)], 'sprint', tag='sprints back, finds O2')
    go(p, 'X2', 0, [(-0.4, 15.0)], 'sprint', tag='sprints back, finds the trailer')
    p.move('O5', cm + 0.5, [(-2.6, 2.6)], 'run', tag='short corner')
    p.move('O4', p.m['O4'].t + 0.1, [(0.4, 13.6), (-1.2, 11.0), (-2.4, 8.4)], 'sprint', tag='trailer: keeps coming, fills the left slot')
    p.move('O3', de + 0.05, [(1.2, 10.0)], 'adjust')
    # the ball handler keeps a live dribble at the top while the defence matches up
    tb0 = r3(p.tb)
    tm = r3(de + 0.35)
    # V10 (owner 29 Dec): the attacker who stays farthest (the trailer O4) keeps coming and fills the left slot, his
    # defender X2 goes with him (no attacker left standing at half court)

    off = {o: p.m[o].pos for o in ('O1', 'O2', 'O3', 'O4', 'O5')}
    match = {'X3': 'O3', 'X1': 'O1', 'X4': 'O2', 'X2': 'O4', 'X5': 'O5'}
    sp = man_spots(off, match, 'O3')
    for x in ('X3', 'X1', 'X4'):
        go(p, x, tm, [sp[x]], 'run', tag='man-to-man: ' + match[x])
    # X2 goes WITH the trailer: he arrives 0.25 s after O4 (between his man and the basket)
    st2 = max(tm, p.m['X2'].t + 0.02)
    p.move('X2', st2, [sp['X2']], 'run', max(0.6, p.m['O4'].t + 0.25 - st2), tag='man-to-man: goes with the trailer O4')
    go(p, 'X5', tm + 0.7, [sp['X5']], 'shuffle', tag='rim first, then O5')
    p.event('call', r3(tm), what='matchups: ball, I got O1, I got O2, I got the trailer, I got five')
    p.mark('man', tm)
    p.mark('man_set', r3(max(p.m[x].t for x in ('X1', 'X2', 'X3', 'X4', 'X5'))))
    p.flags['defence_end'] = 'man-to-man 5 v 5'
    p.matchups = match
    end = r3(p.marks['man_set'] + 1.4)
    # the ball handler keeps a live dribble at the top until the end (no pick-up = no steps with the ball in the hands)
    p.ball.append({'type': 'hold', 'player': 'O3', 'from': tb0, 'to': end, 'dribble': True})
    p.dribbles.append(('O3', tb0, end))
    p.tb = end
    return reg(p, end=end)


broken_play('e2al10-broken', 'Press broken: sprint back into the 2-3')
broken_play('e2al10-p3-man', 'Possession 3: press broken, recover to man-to-man', man=True)

# WRONG (mistake 8): pressing a broken press: X1 / X2 / X3 keep chasing the dribbler from behind, nobody is home
p = setup221('e2al10-keeppress-bad', 'Mistake: pressing a broken press')
c = first_catch(p)
p.flags['mistake'] = 'keep-pressing'
p.move('O3', c + 0.15, [(1.6, 19.6)], 'cut')
p.move('O5', c + 0.4, [(-2.4, 10.4)], 'jog')
t = r3(c + 0.75)
cm = p.lob('O1', 'O3', t, arc=3.0, over_trap=['X1'], mark='middle', speed=11.0)
p.move('X1', t + 0.2, [(2.3, 20.2)], 'run', tag='chases (wrong)')
p.move('X2', t + 0.2, [(1.1, 20.4)], 'run', tag='chases (wrong)')
p.move('X3', t + 0.2, [(2.7, 18.6)], 'run')
t2 = r3(cm + 0.55)
db = p.dribble('O3', t2, t2 + 2.7, [(1.6, 15.0), (0.8, 9.6)], 'run', mark='broken')
p.move('O2', t + 0.4, [(-4.8, 16.2), (-3.8, 6.0)], 'sprint')
p.move('X1', p.m['X1'].t + 0.1, [(2.8, 15.4)], 'run', tag='keeps chasing')
p.move('X2', p.m['X2'].t + 0.1, [(-0.4, 15.0)], 'run')
p.move('X3', p.m['X3'].t + 0.1, [(2.7, 14.6)], 'run')
p.move('X5', t2 + 0.6, [(0.2, 5.6)], 'shuffle')
p.move('X4', t + 0.4, [(-3.7, 11.8), (-3.2, 8.6)], 'run')
cp = p.pass_('O3', 'O2', db + 0.1, style='chest', mark='kick')
p.move('X4', p.m['X4'].t + 0.05, [(-3.4, 5.4)], 'run', tag='late')
reg(p, end=r3(cp + 1.8))

# =========================================================================== CHAPTER 9 mistakes
# 1 front line too wide: the inbound goes straight into the middle
p = setup221('e2al10-wide-bad', 'Mistake: front line too wide', deff={'X1': (4.5, 22.6), 'X2': (-4.5, 22.6)})
p.flags['mistake'] = 'front-wide'
p.move('O3', 0.35, [(0.3, 21.9)], 'cut', tag='flash into the gap')
ci = p.inbound('O4', 'O3', 1.0, style='chest', step_in=SAFE)
p.mark('middle', 1.0)
p.press221(1.0, 'MIDDLE', 1, over={'X3': (1.4, 19.4), 'X4': (-1.2, 14.0), 'X1': (2.6, 17.6), 'X2': (-2.4, 17.6)}, kinds={'X1': 'sprint', 'X2': 'sprint'},
           react={'X1': 0.45, 'X2': 0.45})
p.dribble('O3', ci + 0.3, ci + 1.6, [(-0.8, 18.8)], 'jog')
reg(p, end=r3(ci + 2.4))

# 3 (alias of early-bad) / 4 silence: X4 does not rotate, the diagonal to O5 is open
p, c, d = core_play('e2al10-nocall-bad', 'Mistake: silent rotation, the diagonal is open')
p.flags['mistake'] = 'no-call'
# X4 stays home (no call): override his rotation by holding him wide
p.m['X4'].wp = [w for w in p.m['X4'].wp if w[0] <= c + 0.85]
p.m['X4'].pos, p.m['X4'].t = (p.m['X4'].wp[-1][1], p.m['X4'].wp[-1][2]), p.m['X4'].wp[-1][0]
p.move('X4', p.m['X4'].t + 0.1, [(-3.4, 16.2)], 'adjust', tag='stays (no call)')
p.auto_d5 = False   # the diagonal is D4's job: the safety stays home (alone)
p.move('O5', d - 0.6, [(-0.8, 12.2)], 'cut', tag='diagonal')
t = r3(max(d + 0.9, p.m['O5'].t - 0.8))
cd = p.lob('O1', 'O5', t, arc=3.4, over_trap=['X1', 'X3'], mark='diagonal', speed=11.0)
t5 = max(cd + 0.25, p.m['O5'].t + 0.02)
p.dribble('O5', t5, t5 + 1.25, [(-0.5, 7.6)], 'run')
p.move('X5', t + 0.3, [(-0.3, 5.6)], 'run', tag='alone')
p.move('X4', t + 0.3, [(-2.2, 10.6)], 'sprint', tag='too late')
reg(p, end=r3(cd + 2.2))

# 5 safety too high: the long pass goes over him
p, c, d = core_play('e2al10-safetyhigh-bad', 'Mistake: safety too high', d5=False, extra={'X5': (2.2, 13.2)})
p.flags['mistake'] = 'safety-high'
p.auto_d5 = False   # the mistake: the safety is too high and does not go with the 5
p.move('O5', d - 0.5, [(-1.4, 6.6)], 'cut', tag='behind the safety')
t = r3(max(d + 0.9, p.m['O5'].t - 0.9))
cl = p.lob('O1', 'O5', t, arc=3.8, over_trap=['X1', 'X3'], mark='long', speed=11.0)  # V4 (C-010-1): arc 4.6 -> 3.8; fullcourt.lob caps the flight (SYS-2)
p.move('X5', t + 0.25, [(0.4, 6.8)], 'sprint', tag='too high, too late')
p.layup('O5', cl)
reg(p, end=r3(p.marks['layup_in'] + 1.0))

# 7 slow reversal: X2 late on the reversal, O2 catches and drives the middle
p = setup221('e2al10-slowrev-bad', 'Mistake: a slow reversal')
c = first_catch(p)
p.flags['mistake'] = 'slow-reversal'
t = r3(c + 1.3)
cb = p.pass_('O1', 'O4', t, style='chest', fl=0.42)
p.move('O1', t + 0.3, [(4.6, 22.3)], 'adjust')
p.move('O2', t + 0.2, [(-4.2, 22.7)], 'jog')
p.back221(t, SAFE, (4.6, 22.3), o3=p.m['O3'].pos)
t2 = r3(cb + 1.0)
c2 = p.pass_('O4', 'O2', t2, style='chest', mark='rev')
# V9: the PHASE B rotation starts on the catch instead of on the pass (late): X2 arrives late and square, the middle opens
p.reverse221(t2, (-4.2, 22.7), o3=p.m['O3'].pos, over={'X2': (-2.8, 21.4)}, react={'X2': 1.2, 'X1': 1.1, 'X4': 1.0, 'X3': 1.0},
             kinds={'X2': 'shuffle'})
p.dribble('O2', c2 + 0.25, c2 + 1.6, [(-2.6, 20.4), (-2.1, 19.2)], 'run', mark='drive')
reg(p, end=r3(c2 + 2.4))

# 9 reaching foul in the trap: X1 reaches through the ball handler
p, c, d = core_play('e2al10-reach-bad', 'Mistake: a reaching foul in the trap')
p.flags['mistake'] = 'reach'
p.move('X1', d + 0.5, [(5.42, 18.02)], 'adjust', tag='reaches (wrong)')
p.event('foul', r3(d + 0.9), by='X1', on='O1', kind='reaching')
p.mark('foul', d + 0.9)
reg(p, end=r3(d + 2.4))

# =========================================================================== CHAPTER 11 possession 1: trap -> turnover
p, c, d = core_play('e2al10-p1', 'Possession 1: sideline trap, turnover')
t = r3(d + 1.1)
p.move('O3', d + 0.3, [(1.0, 19.0)], 'cut', tag='middle outlet')
p.move('X2', d + 0.85, [(2.3, 18.5)], 'shuffle', tag='jumps the lane')
ce = p.steal('O1', 'X2', t, style='chest', mark='steal', over_trap=['X1', 'X3'])
p.event('steal', t, by='X2')
p.move('X2', p.m['X2'].t + 0.02, [(1.6, 17.6)], 'adjust')
p.ball.append({'type': 'hold', 'player': 'X2', 'from': r3(ce), 'to': r3(ce + 1.6), 'dribble': True})
p.tb, p.holder = r3(ce + 1.6), 'X2'
p.move('X2', ce + 0.15, [(2.7, 20.0), (1.9, 23.2)], 'run', tag='turnover, attack')
reg(p, end=r3(ce + 1.8))

json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
print(len(ALL), 'plays')
