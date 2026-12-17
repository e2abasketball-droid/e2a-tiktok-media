#!/usr/bin/env python3
"""Cover props for one version: one frozen live-3D frame of a chosen shot + Anton title, sub, small 2026 logo, no
subtitles. Render with scripts/_ti-stills.mjs (frame 0.5 s).  python3 tactical/episodes/ti/_cover-ti.py a|b|c OUT.json"""
import importlib.util, json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); v, out = sys.argv[1], sys.argv[2]
sys.path.insert(0, D)
from ti_lib import words, r3  # noqa: E402
spec = importlib.util.spec_from_file_location('g', os.path.join(D, '..', f'_gen-ti-{v}.py')); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props, meta = g.build(words(v), f'ti/{v}/mix.final.wav', nosubs=True)
ep = props['episode']
CFG = {'a': ('morph', 4.1, ['MOVE ONE', 'DEFENDER.'], '2-3 VS 3-2'),
       'b': ('s5', 3.0, ["YOU'RE THE", 'COACH.'], '2-3 OR 3-2?'),
       'c': ('cmp', 2.0, ['SAME FIVE.', 'DIFFERENT DEFENCE.'], '2-3 VS 3-2')}
sid, lt, lines, sub = CFG[v]
s = json.loads(json.dumps(next(x for x in ep['shots'] if x['id'] == sid)))
# play time of the chosen local time, frozen
rm = s['remap']; pt = rm[-1][1]
for (a, pa), (b, pb) in zip(rm, rm[1:]):
    if a <= lt <= b:
        pt = pa + (pb - pa) * (lt - a) / max(1e-9, b - a); break
s['at'] = 0.0; s['remap'] = [[0, r3(pt)], [5.0, r3(pt)]]
s['camera'] = [dict(k, at=0.0) if i == 0 else dict(k, at=5.0) for i, k in enumerate(s['camera'][:1] + s['camera'][-1:])]
if 'split' in s:
    s['split']['remap'] = [[0, r3(pt)], [5.0, r3(pt)]]
    s['split']['camera'] = [dict(s['split']['camera'][0], at=0.0), dict(s['split']['camera'][-1], at=5.0)]
    for o in s['split'].get('ov3', []):
        o['from'] = -1.0; o['to'] = 5.0
s['ov3'] = [o for o in s['ov3'] if o['from'] <= lt <= o['to']]
for o in s['ov3']:
    o['from'] = -1.0; o['to'] = 5.0
s['screen'] = [{'type': 'scrim', 'opacity': 0.35, 'from': -1.0, 'to': 5.0},
               {'type': 'title', 'lines': lines, 'gold': [1], 'reveal': 'block', 'from': -1.0, 'to': 5.0, 'y': 230, 'size': 150 if v != 'c' else 118, 'noIn': True},
               {'type': 'chip', 'text': sub, 'tone': 'gold', 'align': 'center', 'size': 96, 'from': -1.0, 'to': 5.0, 'y': 1420},
               {'type': 'logo', 'y': 1640, 'width': 170, 'from': -1.0, 'to': 5.0}]
if v == 'c':
    s['screen'].insert(1, {'type': 'blueprint', 'from': -1.0, 'to': 5.0})
    s['screen'] = [x for x in s['screen']]
ep['shots'] = [s]
json.dump(props, open(out, 'w'))
print(out, sid, round(pt, 2))
