#!/usr/bin/env python3
"""E2A LEARN 011 - BREAKING A 2-2-1 FULL-COURT PRESS: every play of the lesson (game speed; the edit remaps time).

Built with learn/lib/pb221.py (offence vs the 2-2-1) on the shared full-court system: fullcourt.py (FIBA full court,
throw-in from out of bounds), pressbreak.py (E2AL-006 offence kit) and the 2-2-1 rules of E2AL-010 (press221.py:
SET / CATCH / TRAP / BACK / CATCH mirrored (reversal) / MIDDLE / MIDDLE_STAY / MIDDLE_COLLAPSE / FORWARD / LONG / BROKEN). The defenders always run those rules;
a lesson's defensive choice is a named state or a logged timing / target override (learnMeta.press).

Numbering (every play): O4 inbounder, O1 right receiver, O2 left receiver, O3 between the lines, O5 deep.
X1 / X2 front line (right / left), X3 / X4 second line (right / left), X5 safety.
Coach frame: offence attacks y = 0, half line y = 14, throw-in from behind y = 28, sx > 0 = right.

  python3 learn/episodes/E2AL-011/plays.py        -> template/tactical/plays/e2al11-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, catmull, arclen  # noqa: E402
from pb221 import setup221pb, S2, press221_spots  # noqa: E402

ALL = {}

# ---- SYS-2 (13 Dec, Learn data only, no engine change): the v33 render flies every pass as a gravity arc, apex ~ chord
# height + g*T^2/8, so a long flight hangs the ball high. Chest / bounce passes are capped at an apex of 2.4 m (chord ~1.40 m
# measured on ballV33) by delaying the RELEASE and keeping the catch time (every later event, mark and edit anchor is
# keyed to the catch, so nothing downstream moves). Overhead passes keep their explicit fl (full court cap 4.0 m).
import math as _m  # noqa: E402
import playkit as _pk  # noqa: E402
_T_CHEST = round(_m.sqrt(8 * (2.38 - 1.40) / 9.81), 3)
_pass0 = _pk.Play.pass_


def _pass_capped(self, a, b, t0, style='chest', fl=None, *args, **kw):
    if style in ('chest', 'bounce') and fl is None and a == self.holder:
        if self.ball and self.ball[-1]['type'] == 'pass':
            t0 = max(t0, self.tb + kw.get('min_hold', 1.0))
        pa, pb = self.pos(a, t0), self.pos(b, t0 + 0.6)
        nat = _pk.flight(style, _m.hypot(pa[0] - pb[0], pa[1] - pb[1]))
        if nat > _T_CHEST:
            t_new = r3(t0 + nat - _T_CHEST)
            last = self.ball[-1] if self.ball else None
            if last and last['type'] == 'hold' and abs(last['to'] - t0) < 1e-3:
                last['to'] = t_new          # a hold cut at the old release (dribble pick-up) runs to the new one
            t0, fl = t_new, _T_CHEST
    return _pass0(self, a, b, t0, style, fl, *args, **kw)


_pk.Play.pass_ = _pass_capped
# ---- V4 (owner review 20 Dec 2026, item 2: D1-D4 spin and fall after reaching their spot): a defender that has arrived
# STANDS in his defensive stance. The press kit's alive() stance shuffle (0.4 m back and forth every ~0.5 s while the ball
# is live) is switched off for every E2AL-011 play (the V3.3 body read each reversal as a 180-degree turn: spins / falls),
# long runs back to the basket run facing the path (retreat_face), and every play gets the opt-in engine flag v33legs
# (E2AL-006 V4: braking cadence + reach guarantee, defender footwork windows).
import pressbreak as _pbk  # noqa: E402
_pbk.PBPlay.alive = lambda self, *a, **k: None
CATCH = (4.6, 22.9)          # first catch right: wide, high (the 2-2-1 lets it in)
CATCH_L = (-4.6, 22.9)
SAFE = (2.2, 25.4)


def reg(p, mistake=None, **meta):
    p.retreat_face = True
    if mistake:
        p.flags['mistake'] = mistake
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **({'mistake': mistake} if mistake else {}), **meta}
    p.write()
    _v4_flag(p.pid)
    return p


def _v4_flag(pid):
    f = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays', f'{pid}.json')
    d = json.load(open(f))
    d['v33legs'] = True
    json.dump(d, open(f, 'w'), indent=1)


def drib(p, pid, t0, t1, pts, kind='run', mark=None):
    s0 = max(t0, p.m[pid].t + 0.02)
    L = arclen(catmull([p.m[pid].pos] + [tuple(q) for q in pts]))[-1]
    dur = max(t1 - t0, 1.875 * L / 6.2)
    return p.dribble(pid, r3(s0), r3(s0 + dur), pts, kind, mark=mark)


def first_catch(p, t0=0.15, spot=CATCH, rec='O1', side=1, react=None, over=None, step=SAFE):
    """receiver steps to the catch spot (no denial vs the 2-2-1), throw-in, catch facing the court; the press goes CATCH"""
    arr = p.move(rec, t0, [spot], 'jog', tag='to the catch')
    rel = r3(max(0.9, arr - 0.45))
    c = p.inbound('O4', rec, rel, style='chest', step_in=(step if side > 0 else (-step[0], step[1])))
    p.press(rel, 'CATCH', side, react=react, over=over)
    x5 = (over or {}).get('X5') or press221_spots('CATCH', side)['X5']
    p.move('X5', r3(c + 0.1), [(r3(x5[0] + 0.5 * side), r3(x5[1] - 0.3))], 'drift', tag='shades with the catch')
    p.act(rec, {'type': 'face', 'face': 'rim', 'from': r3(c + 0.05), 'to': r3(c + 0.55)})
    p.mark('catch', c)
    p.mark('eight_start', c)
    return rel, c


# ============================================================================================================ chapter 1
def c1_shape():
    p = setup221pb('e2al11-c1-shape', 'E2AL-011 the 2-2-1 from the offence: throw-in allowed, sideline funnel, trap with two lines')
    rel, c = first_catch(p)
    d0 = r3(c + 0.5)
    e = drib(p, 'O1', d0, d0 + 2.6, [(5.6, 20.6), (6.0, 17.9)], 'jog', mark='funnel')
    p.trap221(d0 + 0.6, (6.0, 17.9), 1, extra={'X5': (1.8, 6.8)})
    p.trap(r3(e), 'O1', 'X1', 'X3', until=e + 2.0)
    p.move('O3', rel + 0.4, [(0.0, 18.6)], 'adjust')
    p.move('O2', rel + 0.5, [(-4.2, 20.6)], 'jog')
    p.move('O5', rel + 0.6, [(-1.2, 10.4)], 'adjust')
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(e + 2.0))


# ============================================================================================================ chapter 2
def c2_align():
    p = setup221pb('e2al11-c2-align', 'E2AL-011 alignment: width, depth, one player between the lines (before the throw-in)')
    p.move('O1', 0.3, [(4.2, 23.0)], 'adjust')
    p.move('O2', 0.45, [(-4.2, 23.0)], 'adjust')
    p.move('O3', 0.6, [(0.2, 18.8)], 'adjust', tag='between the lines')
    p.move('O5', 0.5, [(-1.2, 10.0)], 'adjust', tag='stretches the safety')
    p.pb.update({'inbound': False})
    return reg(p, end=4.6)


def c2_behind():
    p = setup221pb('e2al11-c2-behind', 'E2AL-011 mistake: three players lined up behind the second line, no angles', align='behind')
    p.move('O2', 0.4, [(-3.3, 15.0)], 'adjust')
    p.move('O3', 0.5, [(0.1, 15.2)], 'adjust')
    p.move('O5', 0.6, [(3.3, 15.0)], 'adjust')
    p.move('X5', 0.7, [(-0.2, 11.4)], 'shuffle', tag='nobody deep: safety steps up')
    p.pb.update({'inbound': False})
    return reg(p, mistake='behind', end=4.6)


# ============================================================================================================ chapter 3
def c3_reverse():
    """catch, the front line funnels; ball back to the inbounder, then across: the front line runs sideways, a gap opens"""
    p = setup221pb('e2al11-c3-reverse', 'E2AL-011 first line: back to the inbounder, then across, the gap opens')
    rel, c = first_catch(p)
    p.move('O2', rel + 0.3, [(-4.6, 22.4)], 'jog', tag='reversal spot')
    p.move('O3', rel + 0.2, [(-0.4, 18.6)], 'adjust')
    t2 = r3(c + 0.7)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    p.press(t2, 'BACK', 1)
    t3 = r3(c2 + 0.85)
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='across')
    p.press(t3, 'REVERSE', -1, react={'X2': 0.35, 'X1': 0.25}, kinds={'X1': 'run'})
    p.move('O3', t3 + 0.2, [(-2.4, 19.6)], 'cut', tag='gap')
    d0 = r3(c3 + 0.3)
    e = drib(p, 'O2', d0, d0 + 1.5, [(-4.4, 20.0), (-3.6, 18.2)], 'run', mark='gap')
    p.move('O1', t3 + 0.4, [(4.6, 19.0)], 'jog')
    p.move('O5', t3 + 0.2, [(-3.6, 11.4)], 'jog')
    p.press(d0 + 0.2, 'MIDDLE', -1, over={'X4': (-3.0, 16.4), 'X2': (-4.6, 19.8), 'X1': (-0.6, 19.6), 'X3': (1.4, 14.8), 'X5': (-1.0, 7.4)})
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(e + 1.0))


def c3_flash():
    """the middle player flashes behind the front line on the ball side: one pass beats two defenders"""
    p = setup221pb('e2al11-c3-flash', 'E2AL-011 first line: middle flash behind the front line, pass behind it')
    rel, c = first_catch(p)
    p.move('O3', c + 0.15, [(2.4, 19.4)], 'cut', tag='flash behind the front line')
    p.move('O2', rel + 0.4, [(-4.6, 16.4), (-5.0, 12.6)], 'run', tag='left lane')
    p.move('O5', rel + 0.3, [(-0.8, 8.6)], 'jog')
    t2 = r3(c + 0.95)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='behind')
    p.press(t2, 'MIDDLE', 1, over={'X3': (2.6, 17.4), 'X1': (3.4, 20.6), 'X2': (0.0, 18.6), 'X4': (-2.4, 14.0), 'X5': (-0.6, 7.2)},
            kinds={'X1': 'run', 'X2': 'run'})
    p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(c2 + 0.05), 'to': r3(c2 + 0.55)})
    p.move('O1', t2 + 0.3, [(5.6, 17.6), (5.8, 13.4)], 'run', tag='right lane')
    t3 = r3(c2 + 0.75)               # V3 (SYS-2): the chest cap delays the release, same catch time (was 1.16 s = 3.01 m apex)
    c3 = p.pass_('O3', 'O2', t3, 'chest', mark='ahead')
    p.move('X4', t3 + 0.1, [(-3.6, 9.6)], 'run')
    p.move('X5', t3 + 0.15, [(-1.6, 5.4)], 'shuffle')
    return reg(p, end=r3(c3 + 1.4))


def c3_dribble():
    """the front line overplays the passing lanes: controlled dribble, change of direction to the middle, eyes up"""
    p = setup221pb('e2al11-c3-dribble', 'E2AL-011 first line: overplayed passes, controlled dribble to the middle')
    rel, c = first_catch(p, over={'X1': (3.2, 21.7), 'X2': (1.6, 21.6)})   # both front defenders shade the passing lanes
    d0 = r3(c + 0.45)
    e = drib(p, 'O1', d0, d0 + 2.2, [(5.6, 21.0), (4.4, 19.4), (2.4, 17.8)], 'run', mark='change')
    p.press(d0 + 0.5, 'MIDDLE', 1, over={'X3': (2.2, 15.6), 'X1': (3.0, 18.8), 'X2': (0.2, 18.6), 'X4': (-2.0, 13.6), 'X5': (0.0, 7.2)})
    p.move('O3', rel + 0.4, [(-2.2, 18.0)], 'jog', tag='clears the middle')
    p.move('O5', rel + 0.4, [(2.6, 10.6)], 'jog')
    p.move('O2', rel + 0.4, [(-4.8, 15.0)], 'jog')
    c2 = p.pass_('O1', 'O5', r3(e + 0.1), 'chest', mark='ahead')
    return reg(p, end=r3(c2 + 1.2))


# ============================================================================================================ chapter 4
def c4_gap(pid='e2al11-c4-gap', title='E2AL-011 between the lines: flash on the commit, catch, three choices', early=False):
    p = setup221pb(pid, title)
    rel, c = first_catch(p)
    if early:
        # flashes before the front line commits: X2 drops into the middle lane and closes it
        p.move('O3', rel + 0.2, [(2.2, 19.6)], 'cut', tag='too early')
        p.move('X2', rel + 0.35, [(1.7, 20.3)], 'run', tag='closes the gap')
        p.move('X1', c + 0.3, [(3.8, 21.6)], 'adjust')
        p.mark('closed', c + 0.4)
        p.move('O2', rel + 0.5, [(-4.4, 21.0)], 'jog')
        p.pb.update({'endsInBackcourt': True})
        return reg(p, mistake='early-flash', end=r3(c + 2.6))
    # the front line commits to the ball (X1 closes, X2 shades ball side) -> O3 flashes into the gap it leaves
    p.move('X1', c + 0.3, [(4.0, 22.2)], 'shuffle', tag='commits to the ball')
    p.move('X2', c + 0.35, [(1.8, 21.4)], 'shuffle', tag='shades ball side')
    tf = r3(c + 0.55)
    p.move('O3', tf, [(1.6, 19.2)], 'cut', tag='flash on the commit')
    p.move('O2', rel + 0.4, [(-4.8, 17.4)], 'run', tag='weak side')
    p.move('O5', rel + 0.4, [(1.2, 9.8)], 'jog', tag='deep')
    t2 = r3(c + 1.35)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='gap')
    p.press(t2, 'MIDDLE', 1, over={'X3': (2.0, 16.7), 'X1': (3.2, 20.6), 'X2': (0.2, 20.0), 'X4': (-2.2, 14.6), 'X5': (0.0, 7.4)})
    p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(c2 + 0.05), 'to': r3(c2 + 0.6)})
    p.move('O1', t2 + 0.25, [(5.6, 18.4), (5.8, 14.2)], 'run', tag='up the line')
    p.mark('choices', c2 + 0.6)
    return reg(p, end=r3(c2 + 2.2))


def c4_behind():
    """O3 hides directly behind X3 (no lane); one step into the gap and the lane opens"""
    p = setup221pb('e2al11-c4-behind', 'E2AL-011 behind a defender vs one step into the gap', off={'O3': (3.3, 15.2)})
    rel, c = first_catch(p)
    p.mark('hidden', c + 0.3)
    ts = r3(c + 1.7)
    p.move('O3', ts, [(2.0, 19.0)], 'cut', tag='step into the gap')
    p.move('O2', rel + 0.4, [(-4.6, 20.2)], 'jog')
    p.move('O5', rel + 0.4, [(-1.0, 9.6)], 'adjust')
    t2 = r3(p.m['O3'].t - 0.1)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='open')
    p.press(t2, 'MIDDLE', 1, over={'X3': (2.0, 16.6), 'X1': (3.2, 20.4), 'X2': (0.0, 19.8), 'X4': (-2.0, 14.6), 'X5': (0.0, 7.4)})
    return reg(p, end=r3(c2 + 1.4))


# ============================================================================================================ chapter 5
def c5_reverse(pid='e2al11-c5-reverse', title='E2AL-011 ball reversal: one side, back, across, the far lane opens', passive=False):
    p = setup221pb(pid, title)
    rel, c = first_catch(p)
    d0 = r3(c + 0.35)
    e = drib(p, 'O1', d0, d0 + 1.3, [(5.4, 21.0)], 'jog', mark='one_side')
    p.press(d0 + 0.3, 'CATCH', 1, over={'X1': (4.4, 20.2), 'X2': (1.4, 20.0), 'X3': (5.4, 17.2), 'X4': (1.2, 15.2), 'X5': (1.8, 8.6)})
    p.move('O4', p.m['O4'].t + 0.05, [(2.8, 23.6)], 'jog', tag='outlet behind')
    p.move('O2', rel + 0.5, [(-4.8, 22.0)], 'jog', tag='weak side')
    p.move('O3', rel + 0.4, [(-0.6, 18.6)], 'adjust')
    t2 = r3(e + 0.1)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    p.press(t2, 'BACK', 1, over={'X1': (3.0, 22.2), 'X2': (-1.0, 21.4), 'X3': (3.6, 16.6), 'X4': (-2.4, 16.4), 'X5': (0.4, 8.2)})
    t3 = r3(c2 + (0.8 if not passive else 1.4))
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='across')
    if not passive:
        p.press(t3, 'REVERSE', -1, react={'X2': 0.3, 'X1': 0.3}, kinds={'X1': 'run'})
        p.move('O5', t3, [(-4.8, 11.0)], 'run', tag='far lane')
        p.move('O3', t3 + 0.2, [(-2.0, 18.4)], 'cut')
        d1 = r3(c3 + 0.25)
        e2 = drib(p, 'O2', d1, d1 + 1.6, [(-5.4, 19.0), (-5.6, 15.6)], 'run', mark='attack')
        c4 = p.pass_('O2', 'O5', r3(e2 + 0.05), 'chest', mark='forward')
        p.move('X4', d1 + 0.3, [(-4.4, 13.6)], 'run')
        p.move('X5', e2 - 0.2, [(-2.6, 7.4)], 'shuffle')
        p.mark('look', c3 + 0.1)
        end = c4 + 1.4
    else:
        p.press(t3, 'REVERSE', -1)
        p.move('O4', c3, [(0.4, 24.8)], 'adjust')
        t4 = r3(c3 + 1.5)
        c4 = p.pass_('O2', 'O4', t4, 'chest', mark='back2')
        p.press(t4, 'BACK', -1)
        t5 = r3(c4 + 1.5)
        c5 = p.pass_('O4', 'O1', t5, 'chest', mark='side3')
        p.press(t5, 'CATCH', 1)
        p.pb.update({'endsInBackcourt': True})
        end = c5 + 1.5
    return reg(p, mistake='passive' if passive else None, end=r3(end))


# ============================================================================================================ chapter 6
def trap_setup(pid, title, react=None):
    """catch, dribble up the sideline; the second-liner steps up; returns (p, t_dribble_end)"""
    p = setup221pb(pid, title)
    rel, c = first_catch(p)
    d0 = r3(c + 0.4)
    e = drib(p, 'O1', d0, d0 + 2.0, [(5.6, 20.8), (6.0, 18.0)], 'run', mark='sideline')
    p.trap221(d0 + 0.5, (6.0, 18.0), 1, extra={'X5': (1.8, 6.8)}, react=react)
    p.mark('trap_coming', d0 + 0.8)
    return p, rel, c, d0, e


def c6_early():
    p, rel, c, d0, e = trap_setup('e2al11-c6-early', 'E2AL-011 trap response 1: pass before the trap closes, up the line behind the second-liner')
    p.move('O5', rel + 0.3, [(5.2, 13.8), (6.2, 12.6)], 'run', tag='up the line, behind X3')
    p.move('O3', rel + 0.4, [(0.0, 19.8)], 'jog')
    p.move('O2', rel + 0.4, [(-4.4, 15.6)], 'run')
    t2 = r3(e - 0.9)                 # pass on the move, before the trap closes (dribble pick-up = release)
    p.ball[-1]['to'] = r3(t2)        # the live dribble ends at the release
    p.m['O1'].t = min(p.m['O1'].t, t2 + 0.6)
    c2 = p.pass_('O1', 'O5', t2, 'chest', mark='early')
    p.press(t2, 'FORWARD', 1, over={'X3': (4.0, 11.6)}, kinds={'X3': 'sprint'})
    return reg(p, end=r3(c2 + 1.6))


def c6_outlet():
    p, rel, c, d0, e = trap_setup('e2al11-c6-outlet', 'E2AL-011 trap response 2: trapped, pivot, ball high, outlet behind')
    p.trap(r3(e - 0.3), 'O1', 'X1', 'X3', until=e + 2.4)
    p.move('O4', p.m['O4'].t + 0.05, [(3.8, 21.4)], 'run', tag='outlet behind')
    p.move('O3', rel + 0.4, [(0.0, 19.8)], 'jog')
    p.move('O2', rel + 0.4, [(-4.6, 19.8)], 'jog', tag='weak side')
    p.act('O1', {'type': 'face', 'face': 'O4', 'from': r3(e + 0.4), 'to': r3(e + 1.1)})      # pivot: look back
    t2 = r3(e + 1.4)
    c2 = p.pass_('O1', 'O4', t2, 'overhead', arc=2.6, mark='outlet')
    p.press(t2, 'BACK', 1, over={'X1': (4.0, 20.0), 'X3': (3.6, 16.6), 'X2': (-1.0, 19.2), 'X4': (-2.6, 15.0), 'X5': (0.0, 8.0)})
    t3 = r3(c2 + 0.75)
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='weak')
    p.press(t3, 'REVERSE', -1, over={'X2': (-3.4, 18.8), 'X4': (-4.6, 15.8)})
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(c3 + 1.3))


def c6_gap():
    # the weak front defender is late into the middle: gap between the trap and the second line
    p, rel, c, d0, e = trap_setup('e2al11-c6-gap', 'E2AL-011 trap response 3: the trapper left a gap, pass between the lines',
                                  react={'X2': 1.0})
    p.trap(r3(e - 0.3), 'O1', 'X1', 'X3', until=e + 1.8)
    p.move('O3', e - 0.2, [(3.0, 16.0)], 'cut', tag='into the gap')
    p.move('O2', rel + 0.4, [(-4.6, 16.0), (-5.0, 12.0)], 'run')
    p.move('O5', rel + 0.4, [(-0.6, 9.8)], 'jog')
    t2 = r3(e + 0.9)
    c2 = p.pass_('O1', 'O3', t2, 'overhead', arc=2.7, mark='gap')
    p.press(t2, 'MIDDLE', 1, over={'X4': (0.8, 11.8), 'X2': (2.0, 15.6), 'X1': (4.6, 16.6), 'X3': (5.0, 14.8), 'X5': (0.0, 6.8)},
            kinds={'X4': 'run'})
    d1 = r3(c2 + 0.3)
    e2 = drib(p, 'O3', d1, d1 + 1.4, [(2.6, 12.0)], 'run', mark='attack')
    return reg(p, end=r3(e2 + 1.0))


def c6_dribble():
    p, rel, c, d0, e = trap_setup('e2al11-c6-dribble', 'E2AL-011 mistake: dribbling down the sideline into the trap')
    p.trap(r3(e - 0.3), 'O1', 'X1', 'X3', until=e + 3.4)
    p.move('O3', rel + 0.5, [(0.0, 19.8)], 'adjust')
    p.move('O2', rel + 0.5, [(-4.2, 19.6)], 'jog')
    p.act('O1', {'type': 'face', 'face': 'X3', 'from': r3(e + 0.2), 'to': r3(e + 3.0)})
    p.mark('closely', e + 0.3)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='sideline-dribble', end=r3(e + 3.4))


# ============================================================================================================ chapter 7
def read_play(pid, title, read):
    """O1 catch, O3 receives in the middle gap; the second line reacts: STEP (r1) / STAY (r2) / COLLAPSE (r3)"""
    p = setup221pb(pid, title)
    rel, c = first_catch(p)
    p.move('X1', c + 0.3, [(4.0, 22.2)], 'shuffle')
    p.move('O3', c + 0.5, [(1.2, 19.0)], 'cut', tag='gap')
    p.move('O5', rel + 0.4, [(-0.8, 9.6)], 'adjust')
    t2 = r3(c + 1.25)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='gap')
    p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(c2 + 0.05), 'to': r3(c2 + 0.55)})
    p.mark('react', c2 + 0.5)
    if read == 'r1':      # X3 steps up -> O1 runs behind him up the line
        p.move('O2', rel + 0.4, [(-4.6, 18.8)], 'jog')
        p.press(t2, 'MIDDLE', 1, over={'X3': (1.8, 17.4), 'X1': (2.8, 20.4), 'X2': (-0.4, 20.0), 'X4': (-1.8, 14.2), 'X5': (0.6, 7.4)},
                kinds={'X3': 'run'})
        p.move('O1', t2 + 0.2, [(5.8, 17.6), (5.6, 13.0)], 'sprint', tag='behind the second-liner')
        t3 = r3(c2 + 1.0)
        c3 = p.pass_('O3', 'O1', t3, 'chest', mark='behind')
        p.move('X5', t3 + 0.2, [(3.0, 7.6)], 'run')
        p.move('X3', t3 + 0.2, [(4.2, 13.6)], 'sprint')
        end = c3 + 1.4
    elif read == 'r2':    # the second line stays deep -> turn, face, advance under control
        p.move('O2', rel + 0.4, [(-4.8, 16.2)], 'jog')
        p.press(t2, 'MIDDLE_STAY', 1, over={'X1': (2.2, 20.4), 'X2': (-0.8, 20.4)})
        p.move('O1', t2 + 0.3, [(5.6, 18.6)], 'jog')
        d0 = r3(c2 + 0.6)
        e = drib(p, 'O3', d0, d0 + 1.8, [(1.0, 16.4), (0.8, 15.2)], 'jog', mark='advance')
        p.move('X3', d0 + 0.6, [(2.4, 14.4)], 'shuffle')
        p.move('X4', d0 + 0.6, [(-2.4, 14.2)], 'shuffle')
        end = e + 1.2
    else:                 # the defence collapses -> weak side
        p.move('O2', rel + 0.4, [(-5.4, 17.6)], 'jog', tag='weak side')
        p.press(t2, 'MIDDLE_COLLAPSE', 1)
        p.move('X4', p.m['X4'].t + 0.3, [(-1.4, 17.0)], 'adjust', tag='squeezes')
        t3 = r3(c2 + 1.0)
        c3 = p.pass_('O3', 'O2', t3, 'chest', mark='weak')
        p.press(t3, 'REVERSE', -1, over={'X4': (-4.2, 15.6), 'X2': (-2.6, 18.6), 'X1': (-0.4, 18.6), 'X3': (0.6, 14.2), 'X5': (-1.2, 7.8)})
        d1 = r3(c3 + 0.3)
        e2 = drib(p, 'O2', d1, d1 + 1.3, [(-5.6, 14.4)], 'run', mark='attack')
        end = e2 + 1.0
    return reg(p, end=r3(end))


# ============================================================================================================ chapter 8
def finish_3v2(p, b, w, cu, t_catch, s, chasers):
    """ball handler b (caught up the line on side s) attacks: 3 v 2 (b, wing w, deep player in the corner vs the stopper
    and the safety) -> pass to the far wing, the safety commits -> 2 v 1, b cuts, layup. Chasers sprint back behind."""
    stop = 'X4' if s > 0 else 'X3'
    d0 = r3(t_catch + 0.3)
    e = drib(p, b, d0, d0 + 1.6, [(3.6 * s, 8.4)], 'run', mark='attack')
    p.move(stop, d0 + 0.1, [(2.3 * s, 8.6)], 'run', tag='stops the ball')
    p.move('X5', d0 + 0.2, [(0.6 * s, 5.0)], 'shuffle', tag='basket')
    p.move(w, d0 - 0.4, [(-4.7 * s, 7.4)], 'run', tag='far lane, width')
    p.move(cu, d0 - 0.2, [(6.2 * s, 1.8)], 'run', tag='corner, width')
    for x, tgt in chasers.items():
        p.move(x, d0 + 0.1, [tgt], 'sprint', tag='chases back')
    p.claim(type='advantage', t=r3(e), off=3, **{'def': 2})
    c2 = p.pass_(b, w, r3(e + 0.1), 'chest', mark='three_two')
    p.move('X5', c2 - 0.35, [(-2.6 * s, 5.8)], 'run', tag='commits')  # (9 Dec) steps UP to the ball: the bounce lane to the cutter stays open
    p.claim(type='advantage', t=r3(c2 + 0.05), off=2, **{'def': 1})
    d1 = r3(c2 + 0.25)
    p.move(b, d1 - 0.1, [(1.4 * s, 5.0), (0.5 * s, 3.2)], 'cut', tag='cuts to the rim')
    p.move(stop, d1, [(1.6 * s, 6.4)], 'run', tag='trails')
    e2 = drib(p, w, d1, d1 + 0.8, [(-3.4 * s, 5.2)], 'run', mark='commit')
    c3 = p.pass_(w, b, r3(e2 + 0.05), 'bounce', mark='two_one')
    p.layup(b, c3, finish=(0.45 * s, 1.45))
    return c3


def finish_post(p, b, w, post, t_catch, s, chasers):
    """V4 (owner review 20 Dec 2026, items 1 + 5): the ball handler b (caught up the line on side s) attacks to the three-point
    line: 3 v 2 (b, the far wing w, the five `post` vs the stopper and the safety). The five does NOT open to the arc: he
    holds the ball-side low post (block, outside the lane) as the inside threat. The far wing w keeps his width (no cut).
    The stopper sinks to the far wing; b keeps attacking until the safety commits to the ball, then passes inside to the
    five, who finishes at the rim. Chasers sprint back behind the play."""
    stop = 'X4' if s > 0 else 'X3'
    d0 = r3(t_catch + 0.3)
    e = drib(p, b, d0, d0 + 1.6, [(3.6 * s, 8.4)], 'run', mark='attack')
    p.move(stop, d0 + 0.1, [(-1.6 * s, 7.2)], 'run', tag='sinks to the far wing')
    p.move('X5', max(d0 - 0.6, p.m['X5'].t + 0.02), [(1.0 * s, 3.4)], 'shuffle', tag='basket, between ball and post')
    p.move(w, d0 - 0.4, [(-5.0 * s, 7.0)], 'run', tag='far wing, width')
    p.move(post, d0 + 0.2, [(3.0 * s, 2.4)], 'jog', tag='low post, inside threat')
    for x, tgt in chasers.items():
        p.move(x, d0 + 0.1, [tgt], 'sprint', tag='chases back')
    p.claim(type='advantage', t=r3(e), off=3, **{'def': 2})
    p.mark('three_two', e)
    p.mark('beat', e)          # both lines beaten: the press rules (safety deepest, basket) end here
    d1 = r3(e + 0.05)
    e2 = drib(p, b, d1, d1 + 0.9, [(2.4 * s, 6.4)], 'run', mark='commit')
    p.move('X5', max(d1 - 0.25, p.m['X5'].t + 0.3), [(1.4 * s, 5.4)], 'shuffle', tag='commits to the ball')
    p.claim(type='advantage', t=r3(e2), off=2, **{'def': 1})
    c3 = p.pass_(b, post, r3(e2 + 0.05), 'bounce', mark='two_one')
    p.move(w, c3, [(-5.2 * s, 6.6)], 'adjust', tag='stays wide')
    p.layup(post, c3, finish=(0.45 * s, 1.45))
    return c3


def c8_safety():
    """both lines beaten: 3 v 2 -> 2 v 1 at the safety, keep the width, make him commit, pass, layup"""
    p = setup221pb('e2al11-c8-safety', 'E2AL-011 attacking the safety: 3 v 2 -> 2 v 1, layup')
    rel, c = first_catch(p)
    p.move('X1', c + 0.3, [(4.0, 22.2)], 'shuffle')
    p.move('O3', c + 0.5, [(1.2, 19.0)], 'cut')
    p.move('O2', rel + 0.4, [(-4.6, 17.6), (-5.0, 13.6)], 'run', tag='left lane')
    p.move('O5', rel + 0.3, [(-0.8, 10.0), (1.8, 6.4)], 'jog', tag='deep: inside threat')   # V4
    t2 = r3(c + 1.25)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='gap')
    p.press(t2, 'MIDDLE', 1, over={'X3': (1.8, 17.4), 'X1': (3.0, 18.2), 'X2': (-1.6, 17.6)}, kinds={'X3': 'run'})
    p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(c2 + 0.05), 'to': r3(c2 + 0.5)})
    p.move('O1', t2 + 0.2, [(5.9, 17.6), (5.6, 13.2)], 'sprint', tag='behind the second-liner')
    t3 = r3(c2 + 0.9)
    c3 = p.pass_('O3', 'O1', t3, 'chest', mark='behind')
    finish_post(p, 'O1', 'O2', 'O5', c3, 1, {'X3': (3.8, 10.6), 'X1': (1.2, 12.8), 'X2': (-1.8, 11.8)})   # V4
    return reg(p)


# ============================================================================================================ chapter 10
def c10_outside():
    """V4 (owner review 20 Dec 2026, item 3): mistake #1 belongs to number FOUR. After the throw-in the inbounder drifts away,
    behind the baseline corner, outside the press: the trapped receiver has no outlet behind him. The five opening wide
    is NOT the mistake (a valid option: it pulls the safety with him), so he does it here and the safety follows."""
    p = setup221pb('e2al11-c10-outside', 'E2AL-011 mistake: number four stays outside the press (no outlet)')
    rel, c = first_catch(p, step=(-4.6, 27.0))
    p.move('O4', r3(rel + 0.9), [(-6.2, 27.4)], 'jog', tag='drifts away: outside the press')
    p.move('O2', rel + 0.4, [(-4.6, 21.6)], 'adjust')
    p.move('O3', rel + 0.4, [(0.4, 18.8)], 'adjust')
    p.move('O5', rel + 0.3, [(5.6, 9.0)], 'jog', tag='opens wide: pulls the safety (valid)')
    d0 = r3(c + 0.6)
    e = drib(p, 'O1', d0, d0 + 2.0, [(5.8, 21.0), (6.1, 18.2)], 'jog')
    p.trap221(d0 + 0.5, (6.1, 18.2), 1, extra={'X5': (3.4, 8.6)})
    p.trap(r3(e - 0.3), 'O1', 'X1', 'X3', until=e + 2.0)
    p.act('O1', {'type': 'face', 'face': 'O4', 'from': r3(e + 0.3), 'to': r3(e + 1.1)})     # looks back: nobody there
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='outside', end=r3(e + 2.0))


def c10_crowd():
    p = setup221pb('e2al11-c10-crowd', 'E2AL-011 mistake: two players in one space', align='crowd')
    rel, c = first_catch(p)
    p.move('O2', rel + 0.4, [(2.2, 19.4)], 'jog', tag='same space')
    p.move('O3', rel + 0.5, [(2.6, 18.4)], 'jog', tag='same space')
    p.move('X2', rel + 0.6, [(2.0, 20.4)], 'shuffle', tag='one defender guards two')
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='crowd', end=r3(c + 2.4))


def c10_force():
    p = setup221pb('e2al11-c10-force', 'E2AL-011 mistake: forcing the middle pass (steal)')
    rel, c = first_catch(p)
    p.move('O3', rel + 0.4, [(0.6, 18.8)], 'adjust')
    t2 = r3(c + 0.9)
    p.steal('O1', 'X2', t2, 'chest', fl=0.42)
    p.event('turnover', t2 + 0.45)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='forced-middle', end=r3(t2 + 2.0))


def c10_nodeep():
    p = setup221pb('e2al11-c10-nodeep', 'E2AL-011 mistake: nobody deep, the safety joins the press', off={'O5': (-1.2, 15.6)})
    rel, c = first_catch(p)
    p.move('X5', rel + 0.2, [(0.6, 13.2)], 'run', tag='free to step up')
    p.move('O3', rel + 0.4, [(0.6, 18.8)], 'adjust')
    p.pb.update({'endsInBackcourt': True})
    return reg(p, mistake='no-deep', end=r3(c + 2.4))


def c10_rush():
    p = setup221pb('e2al11-c10-rush', 'E2AL-011 mistake: rushed shot right after breaking the press')
    rel, c = first_catch(p)
    p.move('X1', c + 0.3, [(4.0, 22.2)], 'shuffle')
    p.move('O3', c + 0.5, [(1.2, 19.0)], 'cut')
    p.move('O2', rel + 0.4, [(-4.6, 12.0)], 'run')
    p.move('O5', rel + 0.4, [(2.6, 8.4)], 'jog')
    t2 = r3(c + 1.25)
    c2 = p.pass_('O1', 'O3', t2, 'chest')
    p.press(t2, 'MIDDLE', 1, over={'X3': (1.4, 15.2), 'X4': (-1.2, 12.4), 'X1': (2.6, 15.6), 'X2': (-1.4, 16.0), 'X5': (0.0, 5.2)},
            kinds={'X1': 'sprint', 'X2': 'sprint'})
    d0 = r3(c2 + 0.35)
    e = drib(p, 'O3', d0, d0 + 1.8, [(0.9, 13.4), (0.4, 9.4)], 'run')
    p.move('X3', d0 + 0.5, [(1.1, 8.0)], 'run', tag='contest')
    p.shot('O3', r3(e + 0.1), make=False, three=True)
    return reg(p, mistake='rushed-shot')


# ============================================================================================================ chapter 11
def p1_reverse_gap():
    p = setup221pb('e2al11-p1', 'E2AL-011 possession 1: reversal, catch between the lines, 3 v 2, layup')
    rel, c = first_catch(p)
    p.move('O2', rel + 0.4, [(-4.6, 22.4)], 'jog')
    p.move('O3', rel + 0.3, [(-0.2, 18.8)], 'adjust')
    t2 = r3(c + 0.7)
    c2 = p.pass_('O1', 'O4', t2, 'chest', mark='back')
    p.press(t2, 'BACK', 1)
    t3 = r3(c2 + 0.8)
    c3 = p.pass_('O4', 'O2', t3, 'chest', mark='across')
    p.press(t3, 'REVERSE', -1, react={'X2': 0.3, 'X1': 0.3}, kinds={'X1': 'run'})
    p.move('O3', c3 - 0.1, [(-1.6, 19.4)], 'cut', tag='flash between the lines')
    p.move('O1', t3 + 0.3, [(4.6, 19.0)], 'jog')
    t4 = r3(c3 + 0.9)
    c4 = p.pass_('O2', 'O3', t4, 'chest', mark='gap')
    p.press(t4, 'MIDDLE', -1, over={'X4': (-1.6, 17.6), 'X2': (-3.3, 18.9), 'X1': (1.2, 17.8)}, kinds={'X4': 'run'})
    p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(c4 + 0.05), 'to': r3(c4 + 0.5)})
    p.move('O2', t4 + 0.2, [(-5.9, 17.6), (-5.6, 13.2)], 'sprint', tag='behind the second-liner')
    p.move('O1', t4 + 0.2, [(4.8, 14.0)], 'run', tag='right lane')
    p.move('O5', t4, [(-1.8, 6.4)], 'jog', tag='deep: inside threat')   # V4
    t5 = r3(c4 + 0.9)
    c5 = p.pass_('O3', 'O2', t5, 'chest', mark='ahead')
    finish_post(p, 'O2', 'O1', 'O5', c5, -1, {'X4': (-3.8, 10.6), 'X2': (-1.2, 12.8), 'X1': (1.8, 11.8)})   # V4
    return reg(p)


def p2_beat_trap():
    p = setup221pb('e2al11-p2', 'E2AL-011 possession 2: see the trap coming, pass early up the line, 2 v 1, score')
    rel, c = first_catch(p)
    d0 = r3(c + 0.4)
    e = drib(p, 'O1', d0, d0 + 2.0, [(5.6, 20.8), (6.0, 18.0)], 'run', mark='sideline')
    p.trap221(d0 + 0.5, (6.0, 18.0), 1, extra={'X5': (1.8, 6.8)})
    p.mark('trap_coming', d0 + 0.8)
    p.move('O5', rel + 0.3, [(5.2, 13.8), (6.2, 12.6)], 'run', tag='behind the second-liner')
    p.move('O3', rel + 0.4, [(0.0, 19.8)], 'jog')
    p.move('O2', rel + 0.4, [(-4.6, 15.6)], 'run', tag='left lane')
    t2 = r3(e - 0.9)
    p.ball[-1]['to'] = r3(t2)
    p.m['O1'].t = min(p.m['O1'].t, t2 + 0.6)
    c2 = p.pass_('O1', 'O5', t2, 'chest', mark='early')
    p.press(t2, 'FORWARD', 1, over={'X3': (2.2, 10.8)}, kinds={'X3': 'sprint'})
    p.move('O2', t2 + 0.1, [(-4.8, 9.2)], 'run', tag='weak-side wing')   # V3: a step higher (shorter skip, 2 v 1 at the catch)
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(c2 + 0.05), 'to': r3(c2 + 0.5)})
    # X5 steps up to stop the ball, X4 takes the basket: the weak-side wing is open.
    # V3 (SYS-2): the skip flies 0.85 s (13.5 m/s; was 1.63 s = 4.88 m apex in the v33 render)
    t3 = r3(c2 + 1.0)
    c3 = p.pass_('O5', 'O2', t3, 'overhead', arc=3.0, fl=0.85, mark='middle')
    # V3 (SYS-1): O5 cuts to the short block OUTSIDE the lane and only steps in on the layup (no 3 seconds)
    p.move('O5', t3 + 0.05, [(4.2, 7.0), (3.0, 3.3)], 'sprint', tag='cuts to the rim')
    p.move('X5', t3 + 0.2, [(3.0, 9.6)], 'run', tag='trails')
    p.claim(type='advantage', t=r3(c3 + 0.3), off=2, **{'def': 1})
    d1 = r3(c3 + 0.3)
    e2 = drib(p, 'O2', d1, d1 + 1.1, [(-2.9, 5.7)], 'run', mark='commit')
    p.move('X4', d1 + 0.3, [(-1.6, 3.6)], 'shuffle', tag='commits')
    c4 = p.pass_('O2', 'O5', r3(e2 + 0.05), 'bounce', mark='two_one')
    p.layup('O5', c4, finish=(0.45, 1.45))
    return reg(p)


def p3_no_advantage():
    p = setup221pb('e2al11-p3', 'E2AL-011 possession 3: press broken, no advantage, half-court offence')
    rel, c = first_catch(p)
    p.move('X1', c + 0.3, [(4.0, 22.2)], 'shuffle')
    p.move('O3', c + 0.5, [(1.2, 19.0)], 'cut')
    p.move('O2', rel + 0.4, [(-4.6, 16.4)], 'jog')
    p.move('O5', rel + 0.3, [(-1.0, 9.8)], 'adjust')
    t2 = r3(c + 1.25)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='gap')
    p.press(t2, 'MIDDLE_STAY', 1, over={'X1': (2.2, 20.4), 'X2': (-0.8, 20.4)})
    p.move('O1', t2 + 0.3, [(5.6, 17.4), (5.2, 12.4)], 'run')
    d0 = r3(c2 + 0.5)
    e = drib(p, 'O3', d0, d0 + 2.4, [(1.0, 15.6), (0.6, 10.8)], 'jog', mark='cross')
    # BROKEN: the defense is back (2-3 zone shape), no numbers -> no rush, set the half-court offence
    p.press(d0, 'LONG', 1, over={'X1': (1.8, 8.4), 'X2': (-1.8, 8.4), 'X3': (3.4, 3.6), 'X4': (-3.4, 3.6), 'X5': (0.0, 2.2)},
            kinds={'X1': 'sprint', 'X2': 'sprint', 'X3': 'run', 'X4': 'run'})
    p.mark('broken', d0)
    p.move('O1', e - 0.6, [(5.4, 6.4)], 'jog', tag='right wing')
    p.move('O2', e - 0.8, [(-5.4, 6.4)], 'jog', tag='left wing')
    # V3 (SYS-1): O5 crosses the lane and settles on the low block OUTSIDE it (|x| >= 2.6), in and out well under 3 s
    p.move('O5', d0 + 0.2, [(-0.6, 6.4), (-2.4, 2.6), (-3.0, 1.3)], 'jog', tag='post')
    p.move('O4', rel + 1.0, [(1.4, 19.0), (-1.2, 12.2)], 'jog', tag='trails')
    p.mark('halfcourt', e)
    return reg(p, end=r3(e + 1.8))


def build():
    c1_shape()
    c2_align()
    c2_behind()
    c3_reverse()
    c3_flash()
    c3_dribble()
    c4_gap()
    c4_gap('e2al11-c4-early', 'E2AL-011 mistake: flash too early, the space closes', early=True)
    c4_behind()
    c5_reverse()
    c5_reverse('e2al11-c5-passive', 'E2AL-011 mistake: passing just to pass (eight seconds)', passive=True)
    c6_early()
    c6_outlet()
    c6_gap()
    c6_dribble()
    read_play('e2al11-c7-r1', 'E2AL-011 read 1: the second-liner steps up, pass behind him', 'r1')
    read_play('e2al11-c7-r2', 'E2AL-011 read 2: the second line stays deep, turn, face, advance', 'r2')
    read_play('e2al11-c7-r3', 'E2AL-011 read 3: the defence collapses, find the weak side', 'r3')
    c8_safety()
    c10_outside()
    c10_crowd()
    c10_force()
    c10_nodeep()
    c10_rush()
    p1_reverse_gap()
    p2_beat_trap()
    p3_no_advantage()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k.replace('e2al11-', '')} {v['duration']:.1f}s" for k, v in b.items()))
