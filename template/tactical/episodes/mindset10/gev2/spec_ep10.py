#!/usr/bin/env python3
"""EP10 with the new engine: the 10 plates of V1 (same seconds, plays and cameras) as Gev2Specs.
  python spec_ep10.py --plates plates.json --plays <repo>/template/tactical/plays --out specs --bundle <bundle> [--tag -g] [--style socialV21]"""
import argparse, json, os
ap = argparse.ArgumentParser()
for a, d in (('plates', None), ('plays', None), ('out', 'specs'), ('bundle', 'bundle/ep10'), ('tag', '-g'), ('style', 'socialV21'), ('stills', 'out_ep10')): ap.add_argument('--' + a, default=d)
A = ap.parse_args(); os.makedirs(A.out, exist_ok=True); os.makedirs(A.stills, exist_ok=True)
W = json.load(open(A.plates))['episode']
# same hall as EP08: muted LED boards, no lettering on the near sideline, so titles and subtitles stay readable
HALL = dict(kind='bowl', bg='#0A1226', crowd=0.9, seat='#1A2F5C', step='#26304A', led='#24386A', ledBg='#0B1C3D', ledK=1.05, boards=True, truss=True, roof=0.6, house=True, quiet=[0.32, 0.24, 0.90])
G, R, WH, B = '#C9A24D', '#E5483A', '#FFFFFF', '#8EC5F0'
NAME = {'F': 'ep10-fail', 'L': 'ep10-listen', 'X': 'xout2'}
P = {k: json.load(open(f'{A.plays}/{n}{A.tag}.json')) for k, n in NAME.items()}
M = {k: p['marks'] for k, p in P.items()}
ring = lambda p, c, st, a, b: dict(painter='playerRing', args=dict(ids=[p], state=st, color=c), clip=[a, b])
corner = lambda a, b: dict(painter='emptyCorner', args=dict(corner='left', color=R), clip=[a, b])
run = lambda p, t0, t1, c, a, b: dict(painter='bodyRoute', args={'id': p, 'from': t0, 'to': t1, 'color': c}, clip=[a, b])
arc = lambda a, b: dict(fx='passArc', args={'from': 'O2', 'to': 'O4', 'taken': True, 'color': WH}, clip=[a, b])
# the way he should have gone: whole line (dashes mean "pass" in this engine)
sink = lambda p, a, b: dict(painter='pass', args=dict(a=p, b=[2.65, 5.05], color=WH, dash=[60, 0.001], width=0.1, draw=0.4), clip=[a, b])
lab = lambda t, p, a, b, err=False: dict(text=t, on=p, clip=[a, b], **({'role': 'error'} if err else {}))
F, X = M['F'], M['X']
E = {
 's1': dict(floor=[corner(1.386, 4.43)], fx=[arc(.402, 2.086)]),
 's2': dict(floor=[ring('X3', B, 'defender', .2, 7.75), ring('X4', G, 'helper', 1.51, 3.926), sink([4.25, 6.15], 4.36, 5.5), corner(4.76, 7.75)], fx=[arc(3.576, 5.46)],
            labels=[lab('WEAK-SIDE WING', 'X3', .3, 4.31), lab('NO SINK', 'X3', 4.75, 5.9, True), lab('WIDE OPEN', 'O4', 6.0, 7.75, True)]),
 's3': dict(floor=[ring('X3', B, 'defender', -1, 4.04), ring('O2', WH, 'handler', .1, 4.04), sink([4.25, 6.15], 1.41, 4.04)],
            labels=[lab('SINK', [2.65, 5.05], 1.6, 4.04), lab('BALL STILL HERE', 'O2', 2.7, 4.04)]),
 's4': dict(labels=[lab('"HE WAS MY MAN."', 'X3', 1.13, 2.4, True)]),
 's5': dict(floor=[ring('X3', R, 'error', .1, 3.32), run('X3', F['CORNER_CATCH'], F['shot'], R, 1.866, 3.32), corner(1.566, 3.32)], fx=[arc(1.018, 2.166)],
            labels=[lab('SAME MISTAKE', 'X3', 1.0, 2.0, True), lab('OPEN', 'O4', 2.05, 3.32, True)]),
 's6': dict(labels=[lab('LISTENS', 'X3', 2.34, 3.25), lab('ASKS', 'X3', 3.3, 4.97)]),
 's7': dict(floor=[ring('X3', B, 'defender', -1, 3.2), ring('O2', WH, 'handler', -1, 3.2), run('X3', X['WEAK_WING_SINK_START'], X['WEAK_WING_SINK_ESTABLISHED'], G, .277, 3.2)],
            labels=[lab('BEFORE', 'X3', 2.25, 3.2)]),
 's8': dict(floor=[ring('X3', G, 'helper', -1, 5.01), run('X3', X['CORNER_ROTATION_START'], X['CORNER_CLOSEOUT'], G, 2.065, 5.01)], fx=[arc(1.953, 3.358)],
            labels=[lab('SINK', 'X3', 1.157, 2.19), lab('ON THE PASS', 'X3', 2.29, 3.8), lab('CONTESTED', 'O4', 3.85, 5.01)]),
 's9': dict(floor=[run('X3', X['CORNER_ROTATION_START'], X['CORNER_CLOSEOUT'], G, 2.59, 6.22), run('X4', X['WING_ROTATION_START'], X['WING_RECOVERY_COMPLETE'], G, 2.652, 6.22)]),
 's10': {},
}
CAM = {}     # id -> camera keys of fit_cams.py: V1 angle and lens, aim and distance on the players who matter
if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cams_ep10.json')): CAM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cams_ep10.json')))
# #3 makes the mistake and the excuse; the one who listens ("different player") and then rotates well is somebody else
C12 = dict(skin='c12', tone=5, face={'f6': 1}, hair='hightop', wear=['Wristband_R'], cut='hightop', beard='stubble', iris='brown')
WHO = {'F': {'X3': {'num': '3'}}, 'L': {'X3': {'num': '12', 'character': C12}}, 'X': {'X3': {'num': '12', 'character': C12}}}
# shirt numbers of V1 (= the digit of the player id); without this the engine gives everybody its own number
for w in WHO.values():
    for i in [t + n for t in 'OX' for n in '12345']: w[i] = {'num': i[1], **w.get(i, {})}
shots = []
for s in W['shots']:
    i, pk = s['id'], s['play']; cam = s['camera']
    if i in CAM: cam = CAM[i]
    shots.append(dict(id=i, anim=f'gev2/anim/{NAME[pk]}{A.tag}.anim.json', play=P[pk], style=A.style, overrides={'kits': {'O': 'white', 'X': 'navy'}, 'court': {'wordSides': False, 'word': '', 'logo': {'center': 3.0, 'apron': 0, 'opacity': .4}}, 'arena': HALL},
                      players=WHO[pk], time=s['remap'], camera=cam, duration=s['remap'][-1][0], tier='PRODUCTION', **E[i]))
    json.dump(shots[-1], open(f'{A.out}/{i}.json', 'w'))
json.dump({'shots': shots}, open(f'{A.out}/clip.json', 'w'))
T = {'s1': (10, 60, 120), 's2': (30, 150, 215), 's3': (100,), 's4': (10, 60), 's5': (45, 90), 's6': (15, 85, 130), 's7': (85,), 's8': (50, 90, 140), 's9': (120, 180), 's10': (60,)}
D = {s['id']: s for s in shots}
json.dump(dict(serveUrl=os.path.abspath(A.bundle), comp='Gev2Still', jobs=[dict(props={'spec': D[i]}, frame=f, out=os.path.abspath(f'{A.stills}/{i}_{f:03d}.jpg'), scale=.5) for i, fs in T.items() for f in fs]), open(f'{A.out}/jobs.json', 'w'))
print(len(shots), 'shots', sum(round(s['duration'] * 30) for s in shots), 'frames')
