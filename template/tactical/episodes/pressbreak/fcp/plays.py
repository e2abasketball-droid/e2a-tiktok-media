#!/usr/bin/env python3
"""E2A FULL COURT PRESS BREAK V001 (owner brief 26 Dec 2026, WhatsApp reference 20.40.21): the engine plays of the reel.

Five decisions against full-court pressure + the FIBA 8-second / backcourt rule. Built on the E2A Learn full-court
press-break kit (template/learn/lib/pressbreak.py on press.py, the 1-2-1-1 rule set that E2AL-005/006 validated): the
defenders always run those rules (SET / CORNER / SIDE / MIDDLE / BACK / SKIP); where the lesson needs a defensive choice
(the middle defender is late, the safety steps up) it is a timing / spot override of the same rule.

Numbering (every play): O4 thrower-in then safety, O1 right receiver (the ball handler of the lesson), O2 left receiver,
O3 middle, O5 deep. X1-X5 = D1-D5 of press.py. Coach frame: the offence attacks y = 0, centre line y = 14 (part of the
BACKCOURT, FIBA Art. 2.3), throw-in from behind y = 28, sx > 0 = right.

  fcp-trap     HOOK + mistakes: catch, dribble up the right sideline into the half-court corner, sideline trap (X2
               chases, X4 cuts him off), he picks the ball up with his back to the court; O3 is open in the middle
  fcp-escape   the same possession, second by second, until the trap; then: protect + pivot, pass over the trap to O3,
               O3 turns and attacks, 3 v 2 -> 2 v 1 -> lay-up
  fcp-center   principle 1 done right: same catch, he dribbles to the middle, away from the lines, and crosses
  fcp-middle   principle 2: O3 flashes into the gap, catch, turn, face up the floor
  fcp-reverse  principle 3: one side closed -> back to the safety (O4) -> across to O2, the far side is open
  fcp-rule     8 s / backcourt: crossing in the middle (both feet + ball over the line), then a pass back to O4 in the
               backcourt = ILLEGAL return (Art. 30), a declared violation demo

  python3 template/tactical/episodes/pressbreak/fcp/plays.py      -> template/tactical/plays/fcp-*.json
  python3 template/learn/lib/validate_pb.py template/tactical/plays/fcp-*.json
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, '..', '..', '..', '..', 'learn', 'lib')
sys.path.insert(0, LIB)
from playkit import r3, catmull, arclen  # noqa: E402
from pressbreak import setup_pb, S, vcut  # noqa: E402

ALL = {}
CATCH = (4.9, 21.1)          # first catch: high, off the sideline
TRAP = (6.45, 16.3)          # half-court sideline corner, still BACKCOURT (y > 14)
MID_OPEN = (-0.2, 17.2)      # O3: open in the middle while the trap closes
FLAGS = dict(v33pivotRate=True, v33faceUp=True, v33legs=True)
# Coaching Lab cast (tools/gev2/pieces/coaching_lab.py): id -> person number, the same ten people in every play
CAST = {**{f'O{i}': i for i in range(1, 6)}, **{f'X{i}': 5 + i for i in range(1, 6)}}


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    d = p.to_dict()
    d.update(FLAGS)
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    path = os.path.join(HERE, '..', '..', '..', 'plays', p.pid + '.json')
    j = json.load(open(path))
    j.update(FLAGS)
    j.update(clCast=CAST, clHidden=[])
    json.dump(j, open(path, 'w'))
    return p


def drib(p, pid, t0, t1, pts, kind='run', mark=None):
    """live dribble that starts when the player's previous move has ended (no overlap), min-jerk peak <= 6.2 m/s"""
    s0 = max(t0, p.m[pid].t + 0.02)
    L = arclen(catmull([p.m[pid].pos] + [tuple(q) for q in pts]))[-1]
    dur = max(t1 - t0, 1.875 * L / 6.2)
    return p.dribble(pid, r3(s0), r3(s0 + dur), pts, kind, mark=mark)


def good_catch(p, t0=0.15, react=None, extra=None):
    """O1 V-cut -> throw-in from O4 -> catch at CATCH facing the court (E2AL-006). Returns (release, catch)."""
    t_go = vcut(p, 'O1', t0, CATCH, sell=1.2) - 0.55
    rel = r3(max(0.9, t_go))
    c = p.inbound('O4', 'O1', rel, style='overhead', step_in=S('SAFE_R'))
    p.trap_at(rel, CATCH, 1, react=react, extra=extra)
    p.act('O1', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.05), 'to': r3(c + 0.55)})
    p.mark('catch', c)
    p.mark('eight_start', c)          # Art. 28.1.1: the 8 s start when the throw-in is touched in the backcourt
    return rel, c


def half_trap(pid, title):
    """common start of fcp-trap / fcp-escape: identical tracks until the trap is set (the replay of the reel needs it)"""
    p = setup_pb(pid, title)
    rel, c = good_catch(p, react={'X2': 0.25}, extra={'X3': (-1.3, 20.8)})
    d0 = r3(c + 0.35)
    e = drib(p, 'O1', d0, d0 + 2.4, [(5.9, 19.9), (6.45, 17.9), TRAP], 'jog', mark='dribble')
    # SIDE rule (press.py): the trapping wing (X2) chases from behind, X4 cuts the ball off in front; X1 is late to the
    # middle (the defensive choice of the lesson: two defenders on the ball means a free man), X3 drops weak side
    p.press(d0 + 0.4, 'SIDE', 1, over={'X2': (5.7, 16.95), 'X4': (5.85, 15.45), 'X1': (3.3, 19.9), 'X3': (-2.9, 14.4), 'X5': (2.3, 7.6)},
            react={'X1': 0.5})
    p.trap(r3(e - 0.1), 'O1', 'X2', 'X4', until=e + 2.6)
    p.move('O3', rel + 1.4, [MID_OPEN], 'jog', tag='open in the middle')
    p.move('O2', rel + 0.5, [(-4.0, 17.8)], 'jog', tag='weak side')
    p.move('O5', rel + 0.3, [(-1.2, 9.6)], 'jog', tag='deep')
    p.mark('trap_set', e)
    p.flags['mistake'] = 'middle-defender-late'      # the press error the lesson punishes: X1 never owns the middle lane
    return p, rel, c, e


def fcp_trap():
    p, rel, c, e = half_trap('fcp-trap', 'FCP hook / mistake: dribble into the half-court sideline corner, trapped, ball picked up, back to the court')
    p.act('O1', {'type': 'face', 'face': 'O4', 'from': r3(e + 0.35), 'to': r3(e + 2.2)})      # turns his back to the court
    p.claim(type='open', player='O3', at='trap_set', min=2.6, says='O3 is open in the middle while two defenders trap the ball')
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(e + 2.2))


def fcp_escape():
    p, rel, c, e = half_trap('fcp-escape', 'FCP principle 4 + 5: trapped, protect + pivot, pass over the trap to the middle, attack 3 v 2 -> 2 v 1, lay-up')
    p.act('O1', {'type': 'face', 'face': 'O3', 'from': r3(e + 0.45), 'to': r3(e + 1.25)})       # reads the floor
    p.move('O1', r3(e + 0.55), [(6.75, 16.6)], 'adjust', tag='pivot away from the trap')            # reverse pivot: one legal step back, ball high
    p.mark('pivot', e + 0.55)
    tp = r3(e + 1.3)
    c2 = p.pass_('O1', 'O3', tp, 'overhead', fl=0.62, arc=2.75, mark='over')
    p.ball[-1]['overTrap'] = ['X2', 'X4']
    p.mark('broken', c2)
    # MIDDLE rule: everyone sprints back below the ball, X3 stops the ball, X5 protects the basket
    p.press(tp, 'MIDDLE', 1, over={'X4': (3.6, 12.6), 'X2': (5.2, 14.6), 'X1': (1.8, 17.6), 'X3': (-0.8, 9.4), 'X5': (0.0, 5.2)},
            kinds={'X4': 'sprint', 'X3': 'run'}, react={'X2': 0.2, 'X4': 0.25, 'X1': 0.4})
    p.move('O2', c2 - 0.5, [(-4.8, 13.2), (-5.0, 8.4)], 'sprint', tag='left lane')
    p.move('O5', c2 - 0.4, [(3.2, 7.4)], 'run', tag='right lane')
    p.move('O1', tp + 1.0, [(4.6, 18.6)], 'jog', tag='trails behind the ball')
    p.move('O4', tp + 0.1, [(1.6, 20.4)], 'jog', tag='safety')
    d0 = r3(c2 + 0.35)
    e1 = drib(p, 'O3', d0, d0 + 2.0, [(0.0, 13.6), (0.15, 9.4)], 'run', mark='attack')
    p.move('X3', d0 + 0.5, [(0.0, 7.4)], 'run', tag='stops the ball')
    p.move('X5', d0 + 0.4, [(-1.0, 4.4)], 'shuffle')
    p.claim(type='advantage', t=r3(e1 - 0.2), off=3, says='Press broken: three on two.', **{'def': 2})
    c3 = p.pass_('O3', 'O2', r3(e1 + 0.1), 'chest', mark='three_two')
    p.move('O2', c3 - 0.35, [(-4.4, 6.8)], 'run')
    d1 = r3(c3 + 0.25)
    e2 = drib(p, 'O2', d1, d1 + 0.9, [(-2.8, 4.4)], 'run', mark='commit')
    p.move('X5', d1 + 0.1, [(-2.5, 3.2)], 'run', tag='commits')
    p.move('O5', c3 + 0.4, [(2.6, 3.6), (1.7, 3.1)], 'cut')
    p.claim(type='advantage', t=r3(e2 - 0.1), off=2, says='Three on two becomes two on one.', **{'def': 1})
    c4 = p.pass_('O2', 'O5', r3(e2 + 0.05), 'bounce', mark='two_one')
    p.layup('O5', c4, finish=(0.85, 2.55))    # in front of the rim, never from under it (V001 QC: the first finish went up through the net)
    return reg(p)


def fcp_center():
    p = setup_pb('fcp-center', 'FCP principle 1 done right: catch, dribble to the middle away from the lines, cross half court')
    rel, c = good_catch(p, react={'X2': 0.5, 'X1': 0.35}, extra={'X2': (4.9, 22.6)})      # the wing arrives behind the catch
    d0 = r3(c + 0.3)
    e = drib(p, 'O1', d0, d0 + 2.6, [(3.6, 19.2), (1.7, 16.4), (0.9, 12.6)], 'run', mark='middle')
    # MIDDLE rule: X4 stops the ball without lunging (retreats in front), the rest sprint back below the ball
    p.press(d0 + 0.2, 'MIDDLE', 1, over={'X4': (0.9, 10.9), 'X2': (5.4, 15.4), 'X1': (2.8, 19.4), 'X3': (-2.8, 12.6), 'X5': (0.0, 5.4)},
            react={'X4': 0.2}, kinds={'X4': 'run', 'X3': 'sprint'})
    p.move('O3', rel + 0.8, [(-2.2, 17.8), (-4.6, 12.4)], 'run', tag='clears to the left lane')
    p.move('O2', rel + 0.5, [(-4.4, 17.2)], 'jog')
    p.move('O5', rel + 0.3, [(4.6, 8.6)], 'run', tag='right lane')
    p.mark('front', e)
    return reg(p, end=r3(e + 1.2))


def fcp_middle():
    p = setup_pb('fcp-middle', 'FCP principle 2: the middle man flashes into the gap, catch, turn, face up the floor')
    rel, c = good_catch(p, react={'X3': 0.2, 'X4': 0.05})
    mid = (1.3, 19.9)
    p.move('O3', rel + 0.7, [mid], 'cut', tag='flash middle')
    p.move('O5', rel + 0.15, [(5.9, 15.4)], 'run', tag='up the sideline')
    p.move('O2', rel + 0.4, [(-4.4, 13.6)], 'run', tag='weak side ahead')
    t2 = r3(c + 0.6)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='to_middle')
    p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(c2 + 0.05), 'to': r3(c2 + 0.6)})
    p.mark('turn', c2 + 0.05)
    p.move('O1', t2 + 0.6, [(5.4, 20.0)], 'jog', tag='follows up the sideline')
    p.press(t2, 'MIDDLE', 1, over={'X4': (2.3, 13.6), 'X3': (-3.0, 14.6), 'X1': (-1.0, 20.4), 'X2': (2.9, 19.3), 'X5': (0.0, 6.5)},
            react={'X4': 0.55}, kinds={'X3': 'sprint', 'X4': 'sprint'})
    d0 = r3(c2 + 0.7)
    e = drib(p, 'O3', d0, d0 + 1.7, [(0.9, 16.2), (0.6, 12.6)], 'run', mark='attack')
    p.move('O2', c2, [(-5.0, 10.6)], 'run')
    p.move('O5', c2, [(5.3, 9.6)], 'run')
    return reg(p, end=r3(e + 0.9))


def fcp_reverse():
    p = setup_pb('fcp-reverse', 'FCP principle 3: one side closed, back to the safety, across to the open side', off={'O2': (-3.6, 22.6)})
    rel, c = good_catch(p)
    p.move('O4', p.m['O4'].t + 0.02, [(3.4, 25.6)], 'jog', tag='safety outlet')
    p.move('O2', rel + 0.4, [(-5.0, 23.6)], 'jog', tag='reversal spot')
    p.move('O3', rel + 0.3, [(-0.6, 18.4)], 'jog')
    p.act('O1', {'type': 'face', 'face': 'O5', 'from': r3(c + 0.05), 'to': r3(c + 0.45)})          # looks ahead: closed
    t2 = r3(c + 0.65)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    p.press(t2, 'BACK', 1, over={'X3': (2.0, 23.9), 'X1': (-1.7, 22.6), 'X2': (5.6, 19.9), 'X4': (0.2, 19.6), 'X5': (0.0, 9.5)},
            kinds={'X3': 'run'}, react={'X1': 0.15, 'X3': 0.7})
    t3 = r3(c2 + 1.0)
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='across')
    p.press(t3, 'SKIP', 1, over={'X3': (-2.6, 23.4), 'X1': (-3.0, 21.2), 'X4': (-3.6, 17.6), 'X2': (0.4, 20.8), 'X5': (-2.2, 6.6)},
            kinds={'X3': 'sprint', 'X1': 'sprint'})
    d0 = r3(c3 + 0.25)
    e = drib(p, 'O2', d0, d0 + 1.8, [(-5.6, 18.6), (-5.2, 14.6)], 'run', mark='attack')
    p.move('O3', t3 + 0.2, [(-2.0, 12.2)], 'cut')
    p.move('O5', t3, [(-3.4, 8.4)], 'run')
    p.move('O1', t3 + 1.0, [(3.8, 18.0), (4.4, 15.6)], 'run')
    c4 = p.pass_('O2', 'O3', r3(e + 0.1), 'chest', mark='ahead')
    p.mark('front', c4)
    return reg(p, end=r3(c4 + 1.4))


def fcp_rule():
    p = setup_pb('fcp-rule', 'FCP rule: 8 s from the throw-in touch, crossing on the dribble, then an ILLEGAL pass back to the backcourt (Art. 30 demo)')
    rel, c = good_catch(p, react={'X2': 0.5, 'X1': 0.35}, extra={'X2': (4.9, 22.6)})
    d0 = r3(c + 0.3)
    e = drib(p, 'O1', d0, d0 + 3.0, [(3.6, 19.2), (1.9, 16.2), (1.2, 12.4)], 'run', mark='middle')
    p.press(d0 + 0.2, 'MIDDLE', 1, over={'X4': (1.2, 10.4), 'X2': (5.4, 14.8), 'X1': (3.0, 18.2), 'X3': (-2.8, 11.6), 'X5': (0.0, 5.4)},
            react={'X4': 0.2}, kinds={'X4': 'run', 'X3': 'sprint'})
    p.move('O3', rel + 0.8, [(-2.2, 17.8), (-4.6, 11.4)], 'run')
    p.move('O2', rel + 0.5, [(-4.4, 16.4)], 'jog')
    p.move('O5', rel + 0.3, [(4.6, 8.6)], 'run')
    p.move('O4', p.m['O4'].t + 0.02, [(0.2, 18.6)], 'jog', tag='trails in the backcourt')
    p.mark('front', e)
    tb = r3(e + 0.55)
    p.act('O1', {'type': 'face', 'face': 'O4', 'from': r3(e + 0.1), 'to': r3(tb)})
    cb = p.pass_('O1', 'O4', tb, 'chest', mark='back_pass')
    p.event('violation', cb, kind='backcourt', art='30')
    p.mark('violation', cb)
    p.pb.update({'backcourtDemo': True})
    return reg(p, end=r3(cb + 1.4))


def build():
    fcp_trap(); fcp_escape(); fcp_center(); fcp_middle(); fcp_reverse(); fcp_rule()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)


if __name__ == '__main__':
    build()
    for k, v in ALL.items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items()})
