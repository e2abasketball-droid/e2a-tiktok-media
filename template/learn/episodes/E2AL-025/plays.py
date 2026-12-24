#!/usr/bin/env python3
"""E2A LEARN 025 - THE 1-2-2 FULL-COURT PRESS: every play of the lesson (game speed; the edit remaps time).

Built with learn/lib/press122.py (ONE rule set: SET / CATCH / TRAP / BACK / REVERSE (= CATCH mirrored) / MIDDLE / FORWARD /
LONG / 3-2 half-court fallback) on learn/lib/fullcourt.py + playkit.py. Offense O1-O5 (O4 inbounds after the made basket
and steps in, O1 / O2 first receivers, O3 middle between the lines, O5 deep); defense X1-X5 = D1-D5 (X1 the point, X2 left
wing, X3 right wing, X4 left back, X5 right back). Inbound from the RIGHT of the basket; first catch right (side +1).
Teaching mistakes are flagged (learnMeta.flags.mistake) so the validators report them instead of failing them.
Comparison formations (Chapter 1): the 1-2-1-1 (press.py) and 2-2-1 (press221.py) SET pictures, formation only.

  python3 learn/episodes/E2AL-025/plays.py        -> template/tactical/plays/e2al25-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3  # noqa: E402
from press122 import setup122, trap_spots122, press122_spots, SAFE122, CATCH122  # noqa: E402
import press as P1211  # noqa: E402
import press221 as P221  # noqa: E402

ALL = {}
TRAP_PT = (6.15, 18.9)          # sideline trap point in the backcourt (5 m before the centre line)


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'flags': p.flags, **meta}
    p.write()
    return p


def first_catch(p, t_in=1.0, catch=CATCH122, over=None, o3=(0.2, 18.9), o5=(4.9, 12.6)):
    """made basket -> O1 releases to the corner, D1 shades the middle (the pass to the middle is gone, the corner is
    allowed), inbound, CATCH rule: D1 to the middle shoulder, D3 the sideline wall, D2 the middle lane, D5 up the line,
    D4 the safety. Returns the catch time."""
    p.move('O1', t_in - 0.55, [catch], 'cut', tag='release to the corner')
    c = p.inbound('O4', 'O1', t_in, style='chest', step_in=SAFE122)
    p.press122(t_in, 'CATCH', 1, over=over)
    p.move('O2', t_in + 0.3, [(-3.9, 23.6)], 'jog', tag='reversal outlet')
    if o3:
        p.move('O3', t_in + 0.4, [o3], 'jog', tag='middle')
    if o5:
        p.move('O5', t_in + 0.5, [o5], 'jog', tag='up the line')
    p.mark('catch', c)
    p.act('O1', {'type': 'face', 'face': 'rim', 'from': r3(c), 'to': r3(c + 0.8)})
    return c


def push_dribble(p, c, ball=TRAP_PT, dur=2.3, mark='dribble'):
    """D1 on the middle shoulder turns O1 up the sideline (no reaching): the dribble ends at `ball`. Returns its end."""
    t0 = r3(c + 0.5)
    d = p.dribble('O1', t0, t0 + dur, [(5.5, 23.0), (6.0, 20.9), ball], 'jog', mark=mark)
    sp = trap_spots122(ball)
    p.move('X1', t0 + 0.12, [(4.75, 22.3), (5.1, 20.4), sp['X1']], 'run', tag='middle shoulder, push to the sideline')
    return d


def sideline_trap(p, c, ball=TRAP_PT, x3_go=1.15, extra=None, support=True):
    """O1 pushed up the sideline, D3 cuts it off in front as the dribble arrives, D1 closes from behind = TRAP (first +
    second line). Behind it: D2 middle lane, D5 up the line, D4 safety. Returns the time the trap is set."""
    d = push_dribble(p, c, ball)
    sp = trap_spots122(ball, 1, extra)
    if support:
        p.press122(r3(c + 0.85), 'TRAP', 1, spots={k: v for k, v in sp.items() if k in ('X2', 'X4', 'X5')})
    p.move('X3', d - x3_go, [sp['X3']], 'run', tag='steps up, cuts off the sideline')
    p.mark('trap', d)
    p.trap(d, 'O1', 'X1', 'X3', until=d + 2.6, settle=0.55)
    p.act('O1', {'type': 'face', 'face': 'rim', 'from': r3(d + 0.05), 'to': r3(d + 2.4)})
    return d


def offense_core(p, c):
    """offense around the trap: O3 middle between the lines, O5 up the line in the frontcourt, O2 weak side, O4 behind"""
    p.move('O3', c + 1.0, [(-1.0, 18.2)], 'jog', tag='middle')
    p.move('O2', c + 1.2, [(-3.4, 22.2)], 'jog', tag='weak side')


def core_play(pid, title, o5=(4.9, 12.6), **kw):
    p = setup122(pid, title)
    c = first_catch(p, o5=o5)
    offense_core(p, c)
    d = sideline_trap(p, c, **kw)
    return p, c, d


# =========================================================================== FORMATIONS (chapter 1 / 2 / 3)
p = setup122('e2al25-set', 'The 1-2-2 set after a made basket')
reg(p, end=4.0)
q = P1211.setup('e2al25-cmp-1211', 'Compare: the 1-2-1-1 diamond')
reg(q, end=4.0)
q = P221.setup221('e2al25-cmp-221', 'Compare: the 2-2-1')
reg(q, end=4.0)

# =========================================================================== CORE: SET -> inbound -> push -> sideline trap
p, c, d = core_play('e2al25-core', 'Set, inbound, push, sideline trap')
reg(p, end=r3(d + 3.0))

# the trap -> pass back to the inbounder (the only easy pass): BACK, the press resets, the clock runs
p, c, d = core_play('e2al25-back', 'The pass back: contain, reset')
t = r3(d + 1.2)
cb = p.lob('O1', 'O4', t, arc=3.6, over_trap=['X1', 'X3'], mark='back')
p.press122(t, 'BACK', 1, over={'X1': (1.5, 23.7)}, kinds={'X1': 'sprint'})
p.move('O1', t + 0.4, [(5.0, 21.4)], 'jog', tag='release up')
p.move('O2', t + 0.3, [(-4.0, 23.2)], 'jog')
reg(p, end=r3(cb + 2.2))

# =========================================================================== REVERSAL (ch 2, 5, 6, 9) + contain + 3-2 zone
# catch right -> back to O4 -> reversal to O2: D1 crosses inside the ball, D2 steps up, D3 middle, D4 up the line,
# D5 safety (diagonal slide). Fast reversal: contain (no trap), push wide, the ball crosses late, the 3-2 zone.
p = setup122('e2al25-reverse', 'Reversal: the whole press moves together')
c = first_catch(p, o5=(-0.6, 12.4))
t = r3(c + 1.5)
cb = p.pass_('O1', 'O4', t, style='chest', fl=0.5, mark='back')
p.press122(t, 'BACK', 1, over={'X1': (1.3, 23.6), 'X3': (2.6, 20.4)}, kinds={'X1': 'run'})
p.move('O2', t + 0.2, [(-4.4, 23.0)], 'jog')
p.move('O3', t + 0.2, [(0.6, 18.6)], 'jog')
t2 = r3(cb + 1.0)
c2 = p.pass_('O4', 'O2', t2, style='chest', mark='rev')
rv = press122_spots('CATCH', -1)
p.press122(t2, 'CATCH', -1, over={'X1': (-3.15, 22.7), 'X2': (-4.3, 19.2)},
           react={'X4': 0.45, 'X5': 0.2}, kinds={'X1': 'run'})
p.move('O1', t2 + 0.3, [(3.9, 22.6)], 'jog')
p.mark('rev_c', c2)
# fast reversal: contain, no trap. O2 dribbles up the left sideline under control, D2 in front, D1 on the middle shoulder
t3 = r3(c2 + 0.6)
d3 = p.dribble('O2', t3, t3 + 3.5, [(-5.4, 21.4), (-5.9, 18.0), (-5.7, 13.6)], 'walk', mark='contain')
p.move('X2', t3 + 0.2, [(-5.0, 17.2), (-4.9, 12.6)], 'shuffle', tag='contain in front')
p.move('X1', t3 + 0.25, [(-4.4, 20.6), (-4.4, 16.4)], 'shuffle', tag='middle shoulder')
p.press122(t3 + 0.6, 'CATCH', -1, only=['X3', 'X4', 'X5'], over={'X3': (-1.2, 14.8), 'X4': (-2.9, 11.8), 'X5': (0.0, 7.6)})
p.move('O3', t3 + 0.8, [(-0.4, 15.6)], 'jog')
p.move('O1', t3 + 1.0, [(3.4, 17.4)], 'jog')
p.move('O5', t3 + 0.3, [(-2.2, 9.4)], 'jog', tag='clears the line')
p.move('O4', t3 + 1.2, [(0.8, 20.4)], 'jog')
d4 = p.dribble('O2', d3 + 0.6, d3 + 3.5, [(-5.2, 11.6), (-4.8, 8.8)], 'walk', mark='cross')
p.move('X2', d3 - 0.3, [(-4.3, 10.8), (-4.2, 7.0)], 'run', tag='contain in front, into the zone')
p.zone(d3 + 0.4, 'L_WING', only=['X1', 'X3', 'X4', 'X5'])
p.move('O5', d3 + 0.2, [(-0.6, 6.1)], 'jog', tag='high post, above the free-throw line (3 s)')
p.move('O3', d3 + 0.6, [(-0.6, 9.6)], 'jog')
p.move('O1', d3 + 0.6, [(4.4, 7.8)], 'jog')
p.move('O4', d3 + 0.8, [(1.2, 12.4)], 'jog')
p.mark('zone_set', d4 + 0.4)
reg(p, end=r3(d4 + 2.2))

# =========================================================================== MIDDLE (ch 10): a catch in the middle
# O3 flashes into the gap below D2 and catches: D5 steps up in front (no lunge), the wings pinch from behind, D1 sprints
# back below the ball and takes D5's spot up the line, D4 stays home. O3 is turned back: pass out to O1.
p = setup122('e2al25-middle', 'A catch in the middle: stop it in front')
c = first_catch(p, o3=(0.4, 18.6), o5=(4.6, 12.0))
p.move('O3', c + 0.7, [(1.1, 16.6)], 'cut', tag='flash to the gap')
t = r3(c + 1.25)
cm = p.lob('O1', 'O3', t, arc=3.2, mark='middle', speed=10.0)
p.press122(t, 'MIDDLE', 1, over={'X5': (1.3, 14.9), 'X2': (-0.6, 17.9), 'X3': (2.7, 17.6), 'X1': (4.1, 15.8), 'X4': (0.0, 9.0)},
           kinds={'X1': 'sprint', 'X5': 'run'}, react={'X5': 0.1})
p.move('O1', t + 0.5, [(5.4, 20.6)], 'jog', tag='release up')
p.move('O2', t + 0.4, [(-4.4, 19.8)], 'jog')
t2 = r3(cm + 1.4)
co = p.lob('O3', 'O4', t2, arc=3.0, mark='out', speed=10.0)
p.press122(t2, 'BACK', 1, spots={'X1': (1.6, 22.6), 'X3': (3.2, 20.6), 'X2': (-2.2, 20.4), 'X5': (4.4, 15.0), 'X4': (0.0, 10.2)}, kinds={'X1': 'run'})
reg(p, end=r3(co + 2.0))

# =========================================================================== STEAL (ch 5 + mistake 1 fix): the lazy middle pass
p, c, d = core_play('e2al25-steal', 'The lazy middle pass: D2 steals it')
t = r3(d + 1.0)
p.move('O3', d + 0.2, [(0.6, 19.4)], 'adjust', tag='calls for it')
p.move('X2', d + 0.55, [(2.6, 18.9)], 'shuffle', tag='jumps the lane')
ce = p.steal('O1', 'X2', t, style='overhead', arc=2.9, fl=0.5, mark='steal', over_trap=['X1', 'X3'])
p.ball.append({'type': 'hold', 'player': 'X2', 'from': r3(ce), 'to': r3(ce + 2.3), 'dribble': True})
p.tb, p.holder = r3(ce + 2.3), 'X2'
p.move('X2', ce + 0.15, [(2.2, 20.6), (1.6, 23.4)], 'run', tag='turnover, attack')
reg(p, end=r3(ce + 2.5))

# =========================================================================== FORWARD (ch 11): the pass up the sideline
# from the trap, a lob up the line to O5: D5 drops in front and stops the ball, D3 sprints back (chases from behind),
# D4 takes the basket, D2 the middle, D1 the weak side; the ball crosses under control -> the 3-2 half-court zone
p, c, d = core_play('e2al25-forward', 'Pass up the sideline: stop it in front, recover')
p.move('O5', d - 0.4, [(6.2, 12.2)], 'cut', tag='up the line')
t = r3(d + 1.0)
cf = p.lob('O1', 'O5', t, arc=3.6, over_trap=['X1', 'X3'], mark='forward', speed=10.0)
p.press122(t, 'FORWARD', 1, over={'X5': (5.2, 10.6), 'X3': (5.4, 14.0)}, kinds={'X3': 'sprint', 'X1': 'sprint', 'X2': 'sprint', 'X4': 'run'},
           react={'X5': 0.05})
p.move('O1', t + 0.4, [(4.9, 15.4)], 'run', tag='follows')
p.move('O3', t + 0.3, [(-0.6, 16.8)], 'run')
p.move('O2', t + 0.4, [(-4.0, 15.6)], 'run')
p.move('O4', t + 0.6, [(1.0, 20.4)], 'jog')
t2 = r3(cf + 0.7)
d2 = p.dribble('O5', t2, t2 + 1.6, [(6.05, 10.3), (5.7, 9.4)], 'walk', mark='stopped')
p.move('X5', t2 + 0.1, [(5.0, 7.3)], 'shuffle', tag='in front')
tz = r3(d2 + 0.2)
p.zone(tz, 'R_WING', over={'X3': (4.75, 9.6)}, only=['X1', 'X2', 'X3', 'X4'])
p.move('X5', tz + 0.6, [(3.0, 2.6)], 'run', tag='back to the low spot, D3 has the ball')
p.move('O3', tz + 0.2, [(0.6, 8.8)], 'jog')
p.move('O2', tz + 0.3, [(-4.6, 7.6)], 'jog')
p.move('O1', tz + 0.2, [(2.9, 11.6)], 'jog')
p.mark('zone_set', tz + 1.6)
reg(p, end=r3(tz + 2.8))

# =========================================================================== LONG (mistakes 3 + 5 fix): the safety delays
p, c, d = core_play('e2al25-long', 'The long pass: the safety stays home and delays')
p.move('O5', d - 1.2, [(3.2, 6.4)], 'cut', tag='deep')
p.move('X4', d - 1.0, [(2.0, 5.2)], 'run', tag='stays deeper than the deepest attacker')
t = r3(max(d + 1.0, p.m['O5'].t - 0.9))
cl = p.lob('O1', 'O5', t, arc=3.8, over_trap=['X1', 'X3'], mark='long', speed=11.0)
p.press122(t, 'LONG', 1, over={'X4': (2.2, 3.9), 'X5': (4.0, 8.2)}, kinds={'X4': 'run', 'X1': 'sprint', 'X2': 'sprint', 'X3': 'sprint', 'X5': 'sprint'})
p.move('O1', t + 0.4, [(4.6, 13.6)], 'run')
p.move('O3', t + 0.3, [(-1.4, 15.4)], 'run')
p.move('O2', t + 0.4, [(-4.0, 14.6)], 'run')
p.mark('delay', cl + 0.3)
p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(cl + 0.1), 'to': r3(cl + 2.6)})
reg(p, end=r3(cl + 2.8))

# =========================================================================== MISTAKES
# 1 an easy middle pass: D2 stays wide (no middle lane), O3 catches in the middle and attacks: 3 v 2
p = setup122('e2al25-middle-bad', 'Mistake: an easy middle pass')
p.flags['mistake'] = 'middle-open'
c = first_catch(p, over={'X2': (-3.6, 21.0)})
p.move('O3', c + 0.5, [(0.6, 20.4)], 'cut', tag='middle, wide open')
t = r3(c + 1.15)
cm = p.lob('O1', 'O3', t, arc=2.9, mark='middle', speed=10.5)
p.dribble('O3', cm + 0.35, cm + 3.7, [(0.4, 16.6), (0.2, 12.0)], 'run', mark='attack')
p.move('O5', t + 0.3, [(3.6, 8.2)], 'run')
p.move('O2', t + 0.3, [(-4.2, 15.0)], 'run')
p.move('X1', t + 0.35, [(2.4, 20.0)], 'run', tag='behind the ball')
p.move('X2', t + 0.45, [(-2.6, 17.4)], 'run', tag='too late')
p.press122(t, 'MIDDLE', 1, only=['X4', 'X5', 'X3'], over={'X5': (1.6, 10.6), 'X4': (-0.6, 7.2), 'X3': (3.0, 17.6)}, react={'X5': 0.5, 'X3': 0.5})
reg(p, end=r3(cm + 2.8))

# 2 trapping without support: D2 stays home on the weak side, D5 stays flat at half court -> the pass to the middle
p, c, d = core_play('e2al25-nosupport-bad', 'Mistake: trapping without support', support=False)
p.flags['mistake'] = 'no-support'
p.move('O3', d + 0.1, [(1.4, 17.2)], 'cut', tag='flash middle')
t = r3(d + 0.9)
cm = p.lob('O1', 'O3', t, arc=3.0, over_trap=['X1', 'X3'], mark='middle', speed=11.0)
p.dribble('O3', cm + 0.35, cm + 3.2, [(1.0, 13.4), (0.6, 9.8)], 'run', mark='attack')
p.move('O5', t + 0.2, [(4.4, 7.2)], 'run', tag='2 v 1')
p.move('O2', t + 0.2, [(-3.8, 14.6)], 'run')
p.move('X5', t + 0.45, [(2.4, 9.8)], 'run', tag='late')
p.move('X4', t + 0.5, [(0.0, 6.8)], 'shuffle')
p.move('X2', t + 0.5, [(-1.6, 16.8)], 'run', tag='too far')
reg(p, end=r3(cm + 2.6))

# 3 a flat back line: D4 and D5 level at half court, O5 runs behind them, the long pass, layup
p = setup122('e2al25-flat-bad', 'Mistake: a flat back line', deff={'X4': (-2.6, 14.4), 'X5': (2.6, 14.4)}, off={'O5': (-0.4, 15.8)})
p.flags['mistake'] = 'flat-back'
c = first_catch(p, over={'X4': (-1.8, 14.3), 'X5': (2.8, 14.4)}, o5=None)
p.move('O5', c + 0.3, [(0.3, 11.0), (1.2, 8.4)], 'cut', tag='behind both')   # V2: catch at y 8.4 (was 6.2): shorter long pass, apex <= 4.0 m, ball <= 14 m/s
t = r3(c + 1.4)
cl = p.lob('O1', 'O5', t, arc=4.0, mark='long', speed=11.5)   # V2: arc 4.6 -> 4.0 (SYS-2 full-court cap; V1 rendered 5.33 m)
p.move('X4', t + 0.35, [(0.4, 9.6)], 'sprint', tag='too late')
p.move('X5', t + 0.4, [(2.6, 10.0)], 'sprint')
p.layup('O5', cl, v_gather=4.0)   # V2: attacks the empty basket at game speed (caught 2 m higher than V1)
reg(p, end=r3(p.marks['layup_in'] + 1.0))

# 4 overcommitting to one side: everybody slides to the ball at the trap; the pass back and the reversal are wide open
p, c, d = core_play('e2al25-overcommit-bad', 'Mistake: overcommitting to one side', o5=(-3.9, 12.6),
                    extra={'X2': (3.4, 18.0), 'X4': (3.2, 9.4)})
p.flags['mistake'] = 'overcommit'
p.move('O2', d - 0.4, [(-4.4, 20.6)], 'jog', tag='weak side, alone')
t = r3(d + 0.9)
c2 = p.lob('O1', 'O2', t, arc=3.4, over_trap=['X1', 'X3'], mark='rev', speed=11.0)
p.move('X1', t + 0.35, [(1.2, 20.6)], 'sprint', tag='too late')
p.move('X2', t + 0.3, [(-1.2, 17.4)], 'sprint', tag='too far')
t2 = r3(c2 + 0.55)
c5 = p.pass_('O2', 'O5', t2, style='chest', mark='ahead', min_hold=0.5)
p.move('X4', t2 + 0.1, [(-0.8, 6.2)], 'sprint', tag='too far, too late')
p.layup('O5', c5)
reg(p, end=r3(p.marks['layup_in'] + 1.0))

# 5 leaving the basket unprotected: the safety (D4) jumps the pass to O3, misses, O3 throws ahead to O5: layup
p, c, d = core_play('e2al25-basket-bad', 'Mistake: the safety gambles, the basket is empty', o5=(-2.6, 11.6))
p.flags['mistake'] = 'basket'
p.move('O3', d + 0.1, [(1.0, 15.2)], 'cut', tag='flash, frontcourt middle')
t = r3(d + 1.0)
p.move('X4', t - 0.3, [(1.6, 13.4)], 'sprint', tag='jumps the pass (wrong)')
cm = p.lob('O1', 'O3', t, arc=3.4, over_trap=['X1', 'X3'], mark='middle', speed=11.0)
t2 = r3(cm + 0.5)
c5 = p.pass_('O3', 'O5', t2, style='chest', mark='long')
p.move('O5', t2 - 0.2, [(-1.6, 6.6)], 'run')
p.layup('O5', c5)
p.move('X4', p.m['X4'].t + 0.1, [(2.4, 5.6)], 'sprint', tag='too late')
reg(p, end=r3(p.marks['layup_in'] + 1.0))

json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
print(len(ALL), 'plays')
