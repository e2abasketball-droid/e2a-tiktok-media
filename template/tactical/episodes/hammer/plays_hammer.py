#!/usr/bin/env python3
"""E2A ORIGINALS EP03 - THE HAMMER ACTION: the hero possession rebuilt in 3D (game speed; the edit remaps time).

Source of the reconstruction (frame analysis of the NBA official highlights of 2014 WCF Game 2, OKC @ SAS, 21 May 2014,
2nd quarter 2:26-2:20, owner screen recording "Grabacion de pantalla 2026-12-14 193131.mp4" src 15.1-21.6 + baseline replay
22.17-27.57; see docs/E2A_Hammer_Real_Footage_Event_Map.json):
  * Ginobili (#20) drives the LEFT baseline and is trapped near the left corner by two defenders (#15 and #3).
  * Duncan (#21) screens Durant (#35, Green's defender) on the weak side (right elbow / wing area).
  * Green (#4) relocates to the RIGHT corner; Ginobili throws a one-handed (left) pass along the baseline; catch-and-shoot
    three, made.
  * Diaw (#33) at the free-throw line, Parker (#9) high on the ball side; Adams (#12) in the lane, Westbrook (#0) on Parker.
  The other positions are APPROXIMATIONS from the broadcast frames (documented as such); timings are game-like, not frame exact.

Built on learn/lib/hammerkit.py (E2AL-021 Hammer kit: legal stationary back screen recorded for validate_man.py) mirrored to
the real side: drive on the LEFT (x < 0), weak side on the RIGHT. Kit = concept kits (play.kitSet 'sas', no team marks).
  python3 tactical/episodes/hammer/plays_hammer.py   -> template/tactical/plays/hammer-hero.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'learn', 'lib'))
from playkit import r3, ball_rules  # noqa: E402
from helpkit import chase, smooth_tracks, toward  # noqa: E402
from hammerkit import setup  # noqa: E402

PLAYS = os.path.join(HERE, '..', '..', 'plays')
OFF = {'O1': (-5.55, 5.35),   # Ginobili, left wing, ball
       'O2': (5.35, 4.95),    # Green, right wing (weak side)
       'O3': (-1.55, 8.45),   # Parker, top (ball side)
       'O4': (-0.35, 5.95),   # Diaw, free-throw line
       'O5': (2.35, 5.25)}    # Duncan, right elbow
DEF = {'X1': (-4.85, 4.75),   # Jackson #15 on Ginobili
       'X2': (4.05, 4.45),    # Durant #35 on Green (help side, one step in)
       'X3': (-1.15, 7.35),   # Westbrook #0 on Parker
       'X4': (-0.6, 4.95),    # Jones #3 on Diaw
       'X5': (1.45, 3.7)}     # Adams #12 on Duncan (sagging into the lane)
NUMS = {'O1': '20', 'O2': '4', 'O3': '9', 'O4': '33', 'O5': '21', 'X1': '15', 'X2': '35', 'X3': '0', 'X4': '3', 'X5': '12'}
NAMES = {'O1': 'Ginobili (driver, passer)', 'O2': 'Green (shooter)', 'O3': 'Parker (safety, top)', 'O4': 'Diaw (free-throw line)',
         'O5': 'Duncan (weak-side screener)', 'X1': 'Jackson (on Ginobili)', 'X2': 'Durant (on Green, screened)', 'X3': 'Westbrook (on Parker)',
         'X4': 'Jones (on Diaw, traps the drive)', 'X5': 'Adams (on Duncan, lane)'}
CORNER_R = (6.8, 1.0)          # right corner, feet behind the line (FIBA corner 6.6 m; NBA 6.71 m)
DRIVE = [(-5.9, 4.1), (-5.75, 2.55), (-5.35, 1.35), (-5.05, 0.95)]   # left baseline, stops short of the corner (trap)
TRAP = (-4.35, 2.2)            # the second defender (X4) arrives on the baseline side, in front of the driver
ALL = {}


def build():
    p = setup('hammer-hero', 'E2A Originals EP03: the Spurs Hammer (2014 WCF G2), Ginobili baseline, Duncan screens Durant, Green corner three',
              off=OFF, deff=DEF, ball='O1')
    for k, v in NAMES.items():
        p.role(k, v)
    # 1) the baseline drive; X1 chases at the hip; the defence shifts toward the ball
    t = 0.45
    p.hold_to(t)
    pick = p.dribble('O1', t, t + 2.2, list(DRIVE), 'run', mark='drive')
    chase(p, 'X1', 'O1', t + 0.15, pick + 0.3, gap=0.7, side=0.15, lag=0.3)
    p.move('X4', t + 0.75, [(-2.6, 3.0), TRAP], 'run', tag='leaves Diaw: traps the baseline drive')
    p.mark('trap', t + 0.75)
    p.call(t + 0.8, 'X4', 'BALL!')
    p.move('X5', t + 0.9, [(0.15, 2.85)], 'shuffle', tag='sinks into the lane (protects the rim)')
    p.move('X3', t + 1.0, [(-1.9, 6.35)], 'shuffle', tag='sinks between Parker and Diaw (rotation)')
    p.move('O4', t + 0.9, [(-0.85, 5.15)], 'adjust', tag='slides into the gap: outlet')
    p.move('X2', t + 0.4, [(2.85, 3.85)], 'shuffle', tag='help side: one more step toward the ball')
    p.mark('shift', t + 0.75)
    # 2) weak side: Duncan steps to Durant and sets a STATIONARY back screen (between Durant and the right corner)
    ts_go = t + 0.5
    spot = toward((2.85, 3.85), CORNER_R, 0.95)
    e = p.move('O5', ts_go, [(3.25, 4.95), (3.85, 4.25), spot], 'run', tag='sets the back screen on Durant')
    p.move('X5', max(p.m['X5'].t + 0.02, e - 0.2), [(0.45, 2.75)], 'adjust', tag='stays in the lane')
    ts = r3(e + 0.08)
    contact = r3(ts + 0.62)
    p.screen('O5', 'X2', ts, ts + 1.35, contact=contact, label='hscreen')
    # 3) Green fades from the wing to the deep right corner, timed with the screen
    t_fade = r3(ts - 0.15)
    f_end = p.move('O2', t_fade, [(6.35, 3.05), CORNER_R], 'sprint', tag='relocates to the right corner off the screen')
    p.mark('fade', t_fade)
    p.mark('fade_end', f_end)
    # 4) Durant tries to recover: runs into the screen (contact), then over the top, late closeout
    bump = toward((2.85, 3.85), spot, 0.08)
    p.move('X2', ts - 0.05, [bump], 'adjust', tag='turns to recover')
    e2 = p.move('X2', contact + 0.32, [(3.45, 4.25), (4.75, 3.6)], 'run', tag='over the top of the screen: late')
    # 5) the pass along the baseline (one hand, low, ballistic) from the trap -> catch -> shot
    rel = r3(max(pick + 0.3, f_end - 0.6))
    p.mark('pick', pick)
    c = p.pass_('O1', 'O2', rel, style='chest', fl=0.9, mark='hammer')
    p.move('X2', max(p.m['X2'].t + 0.02, c - 0.35), [(5.95, 1.65)], 'closeout', tag='closeout: late')
    p.act('O2', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + 0.42)})
    s_in = p.shot('O2', r3(c + 0.42), three=True)
    p.move('O5', ts + 1.5, [(2.75, 2.75)], 'adjust', tag='seals Durant after the screen, crashes')
    p.claim(type='open', player='O2', at='shot', min=1.2, says='the screen holds Durant; the corner is open at the catch')
    p.mark('screen_set', ts)
    p.mark('screen_hit', contact)
    p.finish(end=r3(s_in + 1.3))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'calls': p.calls}
    d = p.to_dict()
    smooth_tracks(d)
    ball_rules(d)
    # trapping defender X4 leaves his man on purpose (the read the play punishes) -> declared for validate_man
    d['learnMeta']['taught'] = [{'x': 'X4', 't0': r3(t + 0.7), 't1': p.END, 'why': 'traps the baseline drive (two defenders on the ball)'},
                                {'x': 'X3', 't0': r3(t + 0.9), 't1': p.END, 'why': 'rotates down to Diaw'}]
    for pl in d['players']:
        pl['num'] = NUMS[pl['id']]
    d['kitSet'] = 'sas'
    d['hammerSource'] = 'reconstruction of WCF 2014 G2 2nd Q 2:26-2:20 (NBA official highlights); side/players observed, other spots approximated'
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return ALL


if __name__ == '__main__':
    for k, v in build().items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items()})
