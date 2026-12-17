#!/usr/bin/env python3
"""E2A ORIGINALS EP02 - THE IVERSON CUT: the two plays of the reel (game speed; the edit remaps time).

Built on the reusable Iverson kit (template/learn/lib/iverson.py, E2AL-041: two STATIONARY elbow screens, the cutter
across the top, FIBA time-and-distance + shoulder-to-shoulder records, authored trailing defender with two contacts).

Kit ids vs the owner's reference (Basquete Jungle animation, WhatsApp 2026-12-14 01.27.07, analysed frame by frame):
  kit O2 = reference 3  : the cutter (right wing -> left wing, over the top of both elbow screens)
  kit O4 = reference 5  : FIRST screener (right elbow), afterwards OPENS UP to the cutter's original side (pop to the wing)
  kit O5 = reference 4  : SECOND screener (left elbow), afterwards CUTS to the basket and finishes
  kit O1 = reference 1  : ball handler at the top
  kit O3 = reference 2  : spacing player, LEFT corner (the side the cutter goes to, as in the reference)

ivcut-classic  LAYER A: two screens, one horizontal cut, X2 trails into both screens, catch on the left wing (window).
ivcut-variant  LAYER B (the attached variation): same cut; X5 steps out to show on the cutter at the second screen (the
               defence shifts toward the cutter); O4 pops to the right wing, O1 -> O4; O5 dives behind X5, O4 -> O5,
               X3 rotates late from the corner (a contest, not a guaranteed basket). ONE pass sequence, ONE finish.
  python3 tactical/episodes/ivcut/plays_ivcut.py        -> template/tactical/plays/ivcut-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'learn', 'lib'))
from playkit import r3  # noqa: E402
from iverson import IVPlay, IVERSON, TOP, CATCH, dist  # noqa: E402

CORNER_L = (-6.65, 1.4)
ALIGN = dict(IVERSON, name='Iverson cut (right to left), corner on the arrival side',
             off=dict(IVERSON['off'], O3=CORNER_L))
D0 = {'X3': (-5.0, 2.45), 'X1': (0.15, 8.95)}      # X1 shades the cutter's side (ball to the right is open)
ROLES = {'O3': 'Spacing player (left corner)', 'O4': 'First screener, then opens up', 'O5': 'Second screener, then cuts to the rim'}
POP = (4.55, 7.85)                 # O4 opens up to the cutter's original side: right wing / slot, outside the arc
ALL = {}
NUMS = {'1': '1', '2': '3', '3': '2', '4': '5', '5': '4'}


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    # jersey numbers = the owner's reference numbering (cutter 3, first screener 5, second screener 4, corner 2); defenders
    # wear their man's number (Scene.tsx opt-in p.num)
    fp = os.path.join(HERE, '..', '..', 'plays', p.pid + '.json')
    d = json.load(open(fp))
    for pl in d['players']:
        pl['num'] = NUMS[pl['id'][1]]
    d['ivcutNumbers'] = 'kit O2/O3/O4/O5 shown as 3/2/5/4 (reference numbering)'
    json.dump(d, open(fp, 'w'), indent=1)
    return p


def wing_pass(p, end, passer='O1', spot=CATCH):
    fl = 0.25 + dist(p.pos(passer, end), spot) / 11.0
    rel = r3(end - fl + 0.1)
    p.hold_to(rel)
    d_ = dist(p.pos(passer, rel), spot)
    return rel, p.pass_(passer, 'O2', rel, style='chest', fl=r3(min(fl, d_ / 7.2)), mark='p_wing')


def classic():
    p = IVPlay('ivcut-classic', 'E2A Originals EP02 Layer A: the classic Iverson cut (two screens, catch on the wing)',
               align=ALIGN, roles=ROLES, d0=D0)
    p.screens_on(0.3)
    go, end = p.sell_and_go(0.5)
    p.trail_bumps(out=(-4.05, 7.35))
    rel, c = wing_pass(p, end)
    p.lmove('X2', p.m['X2'].t, [(-4.55, 7.45)], 'adjust', tag='still recovering at the catch')
    p.act('O2', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + 1.4)})
    p.mark('window', c)
    p.claim(type='open', player='O2', at='p_wing_c', min=0.9, says='two screens: the defender is a step behind at the catch')
    return reg(p, end=r3(c + 1.5))


def variant():
    p = IVPlay('ivcut-variant', 'E2A Originals EP02 Layer B: the cutter as space creator (screener opens, the other cuts)',
               align=ALIGN, roles=ROLES, d0=D0)
    e1, e2 = p.screens_on(0.3)
    go, end = p.sell_and_go(0.5)
    p.trail_bumps(out=(-4.0, 7.3))
    p1, p2 = p.marks['past1'], p.marks['past2']
    # the defence shifts: X5 steps out of the lane to show on the cutter at the second screen (high side)
    th = r3(p2 - 0.75)
    p.lmove('X5', th, [(-2.7, 5.3), (-3.2, 5.95)], 'run', tag='steps out to show on the cutter')
    p.mark('shift', th)
    p.teach('X5', th, 30.0, 'shows on the cutter: his screener cuts behind him')
    # O4 OPENS UP: releases his screen after the cutter and the trailing X2 have gone by, pops to the right wing
    t_pop = r3(p1 + 0.55)
    e1['t_off'] = r3(t_pop - 0.05)
    p.lmove('O4', t_pop, [(3.4, 7.0), POP], 'run', tag='opens up to the wing (pop)')
    p.mark('pop', t_pop)
    p.lmove('X4', r3(t_pop + 0.2), [(3.05, 6.55)], 'run', tag='goes with the popper')
    # first pass O1 -> O4 (natural chest pass, O4 has arrived and shows his hands)
    t_arr = p.m['O4'].t
    rel1 = r3(max(t_arr - 0.35, end - 0.1))
    p.hold_to(rel1)
    d1 = dist(p.pos('O1', rel1), POP)
    c1 = p.pass_('O1', 'O4', rel1, style='chest', fl=r3(0.25 + d1 / 11.0), mark='p_pop')
    p.lmove('X4', r3(c1 - 0.45), [(3.75, 7.05)], 'closeout', tag='closes out on the catch (late)')
    # the other screener CUTS to the basket behind X5 (who is still high on the cutter's side)
    t_cut = r3(c1 + 0.38)                     # O4 has the ball and reads; X5 is still high
    e2['t_off'] = r3(t_cut - 0.05)
    fin = (-0.55, 1.65)
    p.lmove('O5', t_cut, [(-2.0, 4.7), (-1.2, 3.1), (-0.8, 2.3)], 'cut', tag='cuts to the basket')
    p.mark('cut5', t_cut)
    p.lmove('X5', r3(t_cut + 0.4), [(-2.45, 4.75), (-1.75, 3.35)], 'run', tag='recovers from behind: late')
    tc = p.catch_on_run('O5', c1 + 1.0, fin, 2.4)
    c2 = p.lead_pass('O4', 'O5', tc, style='bounce', mark='p_cut')
    p.lmove('X3', r3(c2 - 0.5), [(-2.6, 2.3), (-1.45, 1.95)], 'run', tag='rotates from the corner: late')
    p.layup('O5', c2, finish=fin)
    lay = [e for e in p.ball if e.get('type') == 'layup'][-1]
    lay['contested'] = True        # X3 arrives at the release: a real chance at the rim, never shown as a free basket
    p.claim(type='open', player='O5', at='p_cut_c', min=0.9, says='the defence shifted to the cutter: the screener is free inside')
    return reg(p)


def build():
    classic()
    variant()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return ALL


if __name__ == '__main__':
    b = build()
    for k, v in b.items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items()})
