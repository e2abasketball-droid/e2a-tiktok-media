#!/usr/bin/env python3
"""E2A LEARN N02 - DRIVE AND KICK: CREATE AND USE THE ADVANTAGE (Level 1/2). Every play at game speed (the edit remaps
time). Kit: ../E2AL-N01/_kit.py (copied from E2AL-015 V3) on learn/lib/offball.py. Five-out.

Owner spacing rules encoded (E2AL-015 V3 owner review, 20 Dec):
  * corners stay occupied; a corner that leaves is refilled at once by the wing above it
  * off-ball players adjust on every drive: the top slides behind the drive (safety outlet), the weak-side wing lifts/drops
  * cuts NEVER take the driver's path: on a BASELINE drive the weak-side corner rises into the middle (never along the
    baseline); on a MIDDLE drive the weak-side corner may cut along the baseline behind the helper
Plays (ids learn-n02-*):
  finish   middle drive from the top, nobody helps -> the driver finishes
  corner   baseline drive (right wing), X4 helps from the corner -> kick to the corner, open three   (015 pencorner)
  rise     baseline drive, X5 helps at the rim -> weak corner rises into the middle, wing fills the corner (015 penbl)
  midcut   middle drive from the 45, X5 steps up -> baseline cut behind him, the wing fills the corner  (015 blcut)
  extra    middle drive from the top, X2 helps -> kick to the wing, X4 rotates out of the corner -> EXTRA PASS to the corner
  mistakes lane (a teammate cuts into the driving lane), blbad (baseline drive: the corner cuts along the baseline into
           the driver's path), hold (kick-out caught and held: the closeout arrives, no extra pass, advantage gone)
  game     baseline drive, X5 helps -> rise into the middle -> X3 closes out -> extra pass to the refilled corner -> three

  python3 learn/episodes/E2AL-N02/plays.py     (from template/) -> tactical/plays/learn-n02-*.json + plays-index.json
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'E2AL-N01'))
from _kit import (Registry, P, place, r3, triple, front, man_spot, TOP, RW, LW, RC, LC, FIVE_OUT)  # noqa: E402

R = Registry()
BL = [(5.0, 5.4), (4.55, 3.4), (3.4, 1.85)]
RISE = [(-5.75, 1.75), (-3.6, 2.95), (-1.2, 3.95)]
MID45 = [(4.15, 6.15), (2.75, 5.05), (1.35, 4.05)]
GAP = [(1.2, 7.8), (1.85, 5.9), (1.9, 4.5)]          # middle drive from the top through the right gap
WING = dict(FIVE_OUT, ball='O2')


def bl_drive(p, t_go, variant):
    path = BL if variant != 'corner' else [(5.0, 5.4), (4.6, 3.6), (4.2, 2.75)]
    end = p.drive('O2', t_go, path, t_go + (2.0 if variant != 'corner' else 1.75), 'run')
    p.mark('drive', t_go)
    p.lmove('X2', t_go + 0.14, [(4.05, 5.75), (3.75, 3.9), (3.4, 2.95) if variant != 'corner' else (3.75, 3.35)], 'run', tag='beaten baseline, chases')
    p.lmove('O1', t_go + 0.25, [(1.7, 8.9), (2.6, 8.45)], 'jog', tag='slides behind the drive')
    p.mark('slide', t_go + 0.25)
    p.lmove('X1', t_go + 0.45, [(1.5, 7.3)], 'shuffle', tag='sinks')
    return end


def corner(pid, title):
    p = P(pid=pid, title=title, al=WING, roles={'O2': 'Driver (right wing)', 'O4': 'Right corner (stays)'})
    t_go = 0.55
    p.dribble_to(t_go)
    end = bl_drive(p, t_go, 'corner')
    p.lmove('O4', t_go + 0.3, [(6.85, 1.05)], 'adjust', tag='stays deep in the corner')
    p.mark('stay', t_go + 0.3)
    th = r3(t_go + 0.75)
    p.lmove('X4', th, [(4.75, 2.05), (3.35, 2.15)], 'run', tag='help')
    p.ev('help', th, who='X4')
    p.mark('help', th)
    p.lmove('O3', t_go + 0.55, [(-3.2, 8.2), (-1.6, 8.85)], 'jog', tag='lifts to the top behind the slide')
    p.lmove('X3', t_go + 0.7, [(-2.4, 6.6)], 'shuffle', tag='sinks')
    p.lmove('X5', t_go + 0.7, [(-4.85, 2.2)], 'adjust', tag='sinks, stays near his man')
    p.lmove('O5', t_go + 0.6, [(-6.8, 1.15)], 'adjust', tag='holds the corner')
    rel = r3(max(end + 0.02, th + 0.75))
    c = p.pass_('O2', 'O4', rel, style='chest', fl=0.38, mark='p_kick')
    p.closeout('X4', r3(max(rel + 0.15, p.m['X4'].t + 0.05)), front((6.85, 1.05), 1.95))
    p.shot('O4', r3(c + 0.5), three=True)
    p.claim(type='open', player='O4', at='shot', min=1.4, says='the corner stayed home: the helper left an open three')
    return R.reg(p)


def rise(pid, title, game=False):
    p = P(pid=pid, title=title, al=WING, roles={'O2': 'Driver (right wing)', 'O4': 'Right corner (stays)', 'O5': 'Weak-side corner', 'O3': 'Left wing'})
    t_go = 0.55
    p.dribble_to(t_go)
    end = bl_drive(p, t_go, 'rise')
    p.lmove('O4', t_go + 0.3, [(6.85, 1.1)], 'adjust', tag='stays in the corner')
    p.mark('stay', t_go + 0.3)
    p.lmove('X4', t_go + 0.35, [(5.6, 1.95)], 'adjust', tag='stays home on the corner')
    th = r3(t_go + 0.65)
    p.help('X5', th, (1.3, 1.85), 'run')
    p.mark('help', th)
    tcut = r3(th + 0.15)
    p.lmove('O5', tcut, RISE, 'cut', tag='rises into the middle, behind the help')
    p.mark('cut', tcut)
    p.lmove('O3', tcut + 0.2, [(-5.95, 4.6), (-6.65, 1.45)], 'jog', tag='drops into the empty corner')
    p.mark('fill', tcut + 0.2)
    p.lmove('X3', tcut + 0.35, [(-3.3, 4.4)], 'shuffle', tag='sinks between the ball and the corner')
    rel = r3(max(end - 0.05, p.m['O5'].t - 0.55))
    c = p.pass_('O2', 'O5', rel, style='chest', mark='p_cut')
    p.lmove('X5', r3(c - 0.1), [(0.05, 3.15)], 'run', tag='turns, recovers late')
    if not game:
        p.act('O5', {'type': 'shotready', 'face': 'rim', 'from': r3(c), 'to': r3(c + 0.45)})
        p.shot('O5', r3(c + 0.45), three=False)
        p.claim(type='open', player='O5', at='p_cut_c', min=0.9, says='the weak-side corner rises into the middle behind his helper')
        return R.reg(p)
    # game: X3 leaves the corner to close out on the catch in the middle -> extra pass to O3 in the refilled corner
    p.lmove('X3', r3(c - 0.25), [(-2.1, 3.9)], 'run', tag='steps up to stop the shot')
    p.mark('step', r3(c - 0.25))
    rel2 = r3(c + 0.75)
    p.hold_to(rel2)
    c2 = p.pass_('O5', 'O3', rel2, style='chest', fl=0.6, mark='p_extra', min_hold=0.6)
    p.closeout('X3', r3(rel2 + 0.12), front((-6.65, 1.45), 1.7))
    p.shot('O3', r3(c2 + 0.5), three=True)
    p.claim(type='open', player='O3', at='shot', min=1.4, says='extra pass to the refilled corner')
    return R.reg(p)


def midcut(pid, title):
    p = P(pid=pid, title=title, al=WING, roles={'O2': 'Driver (45)', 'O5': 'Weak-side corner (cutter)', 'O3': 'Left wing (fills the corner)'})
    t_go = 0.6
    p.dribble_to(t_go)
    p.mark('drive', t_go)
    p.lmove('X1', t_go + 0.45, [(0.4, 6.6)], 'shuffle', tag='sinks into the gap')
    end = p.drive('O2', t_go, MID45, t_go + 1.75, 'run')
    p.follow('X2', 'O2', t_go + 0.1, end + 0.5, stance='trail', lag=0.3)
    p.lmove('O1', t_go + 0.3, [(-1.4, 8.95), (-2.75, 8.45)], 'jog', tag='slides away to the left slot')
    p.mark('slide', t_go + 0.3)
    p.lmove('X4', t_go + 0.5, [(5.75, 2.0)], 'adjust', tag='stays home: the right corner is filled')
    th = t_go + 0.7
    p.help('X5', th, (-0.35, 3.55), 'run')
    p.mark('help', th)
    p.lmove('X3', th + 0.1, [(-3.2, 5.7)], 'shuffle', tag='sinks')
    tcut = th + 0.3
    p.lmove('O5', tcut, [(-5.7, 0.95), (-3.3, 0.72), (-1.05, 1.0)], 'cut', tag='baseline cut, behind his back')
    p.mark('cut', tcut)
    p.lmove('O3', tcut + 0.25, [(-5.9, 4.6), (-6.65, 1.5)], 'jog', tag='drops into the empty corner')
    p.mark('fill', tcut + 0.25)
    p.lmove('X3', tcut + 0.6, [(-4.8, 3.1)], 'shuffle', tag='between the ball and the corner')
    tc = max(p.catch_on_run('O5', tcut, (-0.55, 1.4), 2.3), end + 0.55)
    c = p.lead_pass('O2', 'O5', tc, style='bounce', mark='p_cut')
    p.lmove('X5', c - 0.2, [(-0.75, 2.35)], 'run', tag='turns back, too late')
    p.layup('O5', c, finish=(-0.55, 1.4))
    p.claim(type='open', player='O5', at='p_cut_c', min=0.9, says='middle drive: baseline cut behind the helper, the corner refilled')
    return R.reg(p)


def top_drive(p, t_go, dur=1.55, pts=GAP, chase=True):
    end = p.drive('O1', t_go, pts, t_go + dur, 'run')
    p.mark('drive', t_go)
    if chase:
        p.lmove('X1', t_go + 0.14, [(0.4, 7.6), (1.0, 6.2), (1.15, 5.15)], 'run', tag='beaten, chases')
    # weak side lifts behind the drive into the slot the driver left; the corners stay home
    p.lmove('O3', t_go + 0.5, [(-3.6, 8.1), (-2.3, 8.75)], 'jog', tag='lifts behind the drive: safety outlet')
    p.mark('lift', t_go + 0.5)
    p.lmove('X3', t_go + 0.65, [(-2.3, 6.4)], 'shuffle', tag='sinks')
    p.lmove('X5', t_go + 0.6, [(-2.6, 2.4)], 'adjust', tag='sinks to the help line')
    return end


def finish(pid, title):
    p = P(pid=pid, title=title, roles={'O1': 'Driver (top)'})
    t_go = 0.6
    p.dribble_to(t_go)
    end = top_drive(p, t_go, 1.7, [(1.1, 7.7), (1.45, 5.6), (1.05, 3.15)], chase=False)
    p.follow('X1', 'O1', t_go + 0.1, end + 0.2, stance='trail', lag=0.3)
    p.teach('X1', end, end + 8.0, 'beaten on the drive: trails the layup')
    p.lmove('X2', t_go + 0.5, [(4.0, 6.3)], 'shuffle', tag='stays with the shooter: no help')
    p.lmove('X4', t_go + 0.5, [(5.6, 2.0)], 'adjust', tag='stays home')
    p.layup('O1', end, finish=(0.5, 1.4))
    p.claim(type='open', player='O1', at='layup', min=0.6, says='no help: finish')
    return R.reg(p)


def extra(pid, title, hold=False):
    p = P(pid=pid, title=title, roles={'O1': 'Driver (top)', 'O2': 'Right wing (first pass)', 'O4': 'Right corner (extra pass)'})
    t_go = 0.6
    p.dribble_to(t_go)
    end = top_drive(p, t_go)
    th = r3(t_go + 0.5)
    p.help('X2', th, (2.85, 4.85), 'run')
    p.mark('help', th)
    p.lmove('O2', t_go + 0.45, [(5.25, 7.2)], 'adjust', tag='stays wide, ready')
    p.lmove('O4', t_go + 0.4, [(6.85, 1.15)], 'adjust', tag='stays deep in the corner')
    p.lmove('X4', t_go + 0.55, [(5.0, 2.6)], 'shuffle', tag='sinks between the corner and the wing')
    rel = r3(max(end + 0.08, th + 0.95))
    c = p.pass_('O1', 'O2', rel, style='chest', mark='p_kick')
    p.lmove('O1', r3(rel + 0.1), [(2.6, 6.6), (1.3, 8.6)], 'jog', tag='steps out, refills the top')
    p.mark('o1_out', r3(rel + 0.06))
    p.lmove('X1', r3(c + 0.05), [(1.2, 7.0)], 'shuffle', tag='back to his man')
    # X2 is too deep to recover: X4 leaves the corner to close out on the wing; X2 recovers toward the corner
    p.closeout('X4', r3(rel + 0.1), front((5.25, 7.2), 1.5))
    p.mark('rotate', r3(rel + 0.1))
    p.lmove('X2', r3(rel + 0.2), [(4.1, 3.6), (5.2, 2.4)], 'run', tag='recovers toward the corner, late')
    p.teach('X2', r3(rel), r3(rel + 6.0), 'helped on the drive, recovers to the corner (switch of assignments in the rotation)')
    p.teach('X4', r3(rel), r3(rel + 6.0), 'rotated out of the corner to the wing')
    if hold:
        # MISTAKE: he holds and looks; the closeout arrives, X2 gets back to the corner: the advantage is gone
        p.act('O2', {'type': 'shotready', 'face': 'rim', 'from': r3(c), 'to': r3(c + 1.6)})
        p.mark('hold', r3(c + 0.2))
        p.lmove('X2', r3(c + 0.9), [(6.0, 1.75)], 'shuffle', tag='back home: the corner is covered')
        t_out = r3(c + 1.7)
        p.dribble_to(t_out, 'O2')
        d_end = p.dribble('O2', t_out, r3(t_out + 0.9), [(4.6, 8.3)], 'jog', mark='o2_out')
        p.mark('gone', t_out)
        p.hold_to(r3(d_end + 0.6))
        return R.reg(p, end=r3(d_end + 1.0))
    triple(p, 'O2', c, 0.4)
    rel2 = r3(c + 0.45)
    c2 = p.pass_('O2', 'O4', rel2, style='chest', mark='p_extra', min_hold=0.4)
    p.closeout('X2', r3(rel2 + 0.12), front((6.85, 1.15), 1.9))
    p.shot('O4', r3(c2 + 0.5), three=True)
    p.claim(type='open', player='O4', at='shot', min=1.4, says='extra pass: from a good shot to a great shot')
    return R.reg(p)


def lane(pid, title):
    """MISTAKE: middle drive from the top; the wing in front of the driver cuts into the driving lane and brings X2 into it"""
    p = P(pid=pid, title=title, roles={'O1': 'Driver (top)', 'O2': 'Wing in front of the drive'})
    t_go = 0.6
    p.dribble_to(t_go)
    end = p.drive('O1', t_go, [(1.3, 7.5), (1.25, 6.4)], t_go + 1.0, 'run')
    p.mark('drive', t_go)
    p.lmove('X1', t_go + 0.14, [(0.55, 6.3)], 'run', tag='chases')
    p.lmove('O2', t_go + 0.15, [(3.7, 6.3), (2.2, 5.1), (1.3, 4.1)], 'cut', tag='cuts into the driving lane')
    p.mark('cut', t_go + 0.15)
    p.follow('X2', 'O2', 0.0, end + 1.3, stance='sag', lag=0.24)
    p.mark('stuck', end)
    p.hold_to(end + 1.3)
    return R.reg(p, end=end + 1.6)


def blbad(pid, title):
    """MISTAKE: baseline drive; the weak-side corner cuts along the baseline INTO the driver's path: X5 goes with him,
    two attackers and two defenders meet at the rim, no pass, the drive dies"""
    p = P(pid=pid, title=title, al=WING, roles={'O2': 'Driver (right wing)', 'O5': 'Weak-side corner'})
    t_go = 0.55
    p.dribble_to(t_go)
    end = p.drive('O2', t_go, [(5.0, 5.4), (4.55, 3.4), (3.7, 2.3)], t_go + 1.7, 'run')
    p.mark('drive', t_go)

    p.lmove('O1', t_go + 0.25, [(1.7, 8.9), (2.6, 8.45)], 'jog', tag='slides behind the drive')
    p.lmove('X4', t_go + 0.35, [(5.6, 1.95)], 'adjust', tag='stays home')
    tcut = r3(t_go + 0.4)
    p.lmove('O5', tcut, [(-5.7, 0.95), (-3.0, 0.8), (-0.6, 0.95), (1.2, 1.05)], 'cut', tag='baseline cut: into the driver\'s path')
    p.mark('cut', tcut)
    p.lmove('X5', tcut + 0.8, [(0.75, 2.25)], 'run', tag='goes with him: brings the help into the lane')
    p.teach('X5', tcut, tcut + 4.0, 'goes with the baseline cutter into the lane')
    p.lmove('O3', t_go + 0.9, [(-5.05, 7.05)], 'adjust', tag='stays on the wing: the left corner is empty')
    p.lmove('X3', t_go + 0.8, [(-2.9, 5.2)], 'shuffle', tag='sinks: nobody behind him')
    p.lmove('X1', t_go + 0.45, [(1.5, 7.3)], 'shuffle', tag='sinks')
    p.mark('stuck', end)
    t_out = r3(end + 0.2)
    p.dribble_to(t_out)
    d_end = p.dribble('O2', t_out, r3(t_out + 0.9), [(4.7, 4.3)], 'jog', mark='o2_out')
    p.follow('X2', 'O2', t_go + 0.1, r3(t_out + 1.4), stances=[(0.0, 'trail'), (t_out + 0.2, 'straight')], lag=0.3)
    p.lmove('O5', r3(end + 0.6), [(-1.2, 1.1), (-3.3, 1.0)], 'jog', tag='clears back out')
    p.hold_to(r3(d_end + 0.6))
    return R.reg(p, end=r3(d_end + 1.0))


def build():
    finish('learn-n02-finish', 'E2AL-N02 middle drive from the top: no help, the driver finishes')
    corner('learn-n02-corner', 'E2AL-N02 baseline drive: the corner helps -> kick-out to the corner, open three')
    rise('learn-n02-rise', 'E2AL-N02 baseline drive: weak-side help -> the corner rises into the middle, the wing fills the corner')
    midcut('learn-n02-midcut', 'E2AL-N02 middle drive from the 45: baseline cut behind the helper, the wing fills the corner')
    extra('learn-n02-extra', 'E2AL-N02 drive, kick, the corner defender rotates -> extra pass to the corner')
    extra('learn-n02-hold', 'E2AL-N02 mistake: the kick-out is held, the closeout arrives, no extra pass', hold=True)
    lane('learn-n02-lane', 'E2AL-N02 mistake: a teammate cuts into the driving lane')
    blbad('learn-n02-blbad', 'E2AL-N02 mistake: on a baseline drive the corner cuts along the baseline into the driver\'s path')
    rise('learn-n02-game', 'E2AL-N02 game: baseline drive, rise into the middle, the closeout comes, extra pass to the refilled corner', game=True)
    R.dump(os.path.join(HERE, 'plays-index.json'))
    return R.ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k} {v['duration']:.1f}s" for k, v in b.items()))
