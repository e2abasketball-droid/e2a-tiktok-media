#!/usr/bin/env python3
"""E2A Studio V5 'Make Them Stop' props generator (owner Master Prompt V5, 18 Dec 2026).
Real shots = V3 EDL (A_V3_COMMERCIAL_props.json): same sources, in-points and order; only the B&W photo (laieta4k@25.7)
is replaced (laieta4k@15.0, founders talking on the court). Voice = Nathaniel take A4a (V4 placement, last block +0.3 s).
Usage: gen_v5.py OUT.json [--internal]"""
import json, sys
L4K, GYM, ELEV, HAM, MIA = 'studio3/clips/laieta4k.mp4', 'studio2/clips/gym.mp4', 'studio2/clips/elev_clean.mp4', 'studio2/clips/hammer.mp4', 'studio2/clips/miami.mp4'
D3 = 'studio5/3d/'
T0 = 19.75  # transformation start
segs = [
  dict(kind='hook', **{'from': 0.0}, to=3.27, src=L4K, at=0.0),
  dict(kind='full', **{'from': 3.27}, to=5.0, src=L4K, at=3.27, label='DOCUMENTARY', sub='Europa vs Laietà · 1922'),
  dict(kind='full', **{'from': 5.0}, to=6.4, src=L4K, at=15.0, trans='line', under=dict(src=L4K, at=5.0)),   # V5 replacement
  dict(kind='full', **{'from': 6.4}, to=8.13, src=GYM, at=22.2),
  dict(kind='full', **{'from': 8.13}, to=9.75, src=L4K, at=8.2),
  dict(kind='full', **{'from': 9.75}, to=11.25, src=L4K, at=18.1, label='STORYTELLING', sub='Our first documentary reel'),
  dict(kind='full', **{'from': 11.25}, to=12.46, src=GYM, at=12.0, label='ATHLETE TRAINING'),
  dict(kind='full', **{'from': 12.46}, to=14.3, src=ELEV, at=12.0, label='GAME ANALYSIS', sub='Elevator screen · 3D recreation', freezeAt=0.5, freezeDur=0.5,
       ann=dict(circle=[480, 862, 78], arrow=[[486, 950], [500, 1180], [560, 1330]]), trans='line', under=dict(src=GYM, at=13.21)),
  dict(kind='full', **{'from': 14.3}, to=15.2, src=HAM, at=2.0, label='3D ANIMATION', trans='mask', under=dict(src=ELEV, at=13.34)),
  dict(kind='full', **{'from': 15.2}, to=16.23, src=MIA, at=14.95, label='TACTICS'),
  dict(kind='wall', **{'from': 16.23}, to=T0, statAt=1.3, tiles=[dict(src=L4K, at=11.0), dict(src='studio2/clips/pf7.mp4', at=22.0), dict(src=GYM, at=32.6),
       dict(src='studio2/clips/pf3.mp4', at=27.0), dict(src=HAM, at=20.5), dict(src='studio2/clips/pf4.mp4', at=13.8)]),
  dict(kind='transform', **{'from': T0}, to=26.35, tf=dict(w0=D3 + 'W0_e2a.mp4', w2=D3 + 'W2_ng.mp4', p3=D3 + 'P3_ng.mp4', o2=D3 + 'O2_ng.mp4',
       lineAt=round(21.2 - T0, 3), wipeAt=round(22.35 - T0, 3), wipeDur=0.6, p3At=round(23.75 - T0, 3), p3Src=3.8, o2At=round(25.15 - T0, 3), o2Src=1.6,
       words=[['YOUR COLOURS', round(23.16 - T0, 3)], ['YOUR PLAYERS', round(24.14 - T0, 3)]],
       tac=dict(**{'from': round(25.35 - T0, 3)}, ring=[795, 800, 72], arrow=[[770, 740], [640, 610], [470, 640]]))),
  dict(kind='vertex', **{'from': 26.35}, to=27.35, src=GYM, at=19.2),
  dict(kind='full', **{'from': 27.35}, to=28.2, src=GYM, at=24.0),
  dict(kind='full', **{'from': 28.2}, to=29.15, src=L4K, at=34.3),
  dict(kind='full', **{'from': 29.15}, to=30.2, src=HAM, at=11.4),
  dict(kind='cta', **{'from': 30.2}, to=33.2, under=dict(src=HAM, at=12.45)),
]
subs = [
  (2.41, 3.97, "It's not just the game.", 1180), (3.99, 5.61, "It's the way it's shown."),
  (6.14, 8.173, 'At E2A, we turn real sport'), (8.193, 10.16, 'into powerful content.'),
  (10.18, 11.648, 'From cinematic storytelling'), (11.668, 12.93, 'and athlete training'),
  (12.95, 14.075, 'to game analysis'), (14.095, 15.59, 'and advanced 3D.'),
  (16.24, 17.589, 'Over 70,000 people'), (17.609, 19.4, 'already follow what we create.'),
  (20.13, 21.484, 'Now imagine that content', 1420), (21.504, 23.0, 'built around your club.', 1420),
  (27.43, 29.16, 'We understand your sport.'), (29.18, 30.2, 'We bring it to life.'),
]
props = dict(duration=33.2, segs=segs, strokes=[3.1],
             subs=[dict(**{'from': a}, to=b, text=t, **({'y': y[0]} if y else {})) for a, b, t, *y in subs])
if '--internal' in sys.argv: props['internal'] = 'E2A STUDIO V5 · INTERNAL PREVIEW · CONCEPT CLUBS ARE FICTIONAL'
json.dump(props, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
print('wrote', sys.argv[1], len(segs), 'segs')
