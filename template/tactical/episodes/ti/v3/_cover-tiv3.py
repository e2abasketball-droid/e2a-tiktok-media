#!/usr/bin/env python3
"""V3 B cover props: one frozen live-3D frame of the V3 2-3 count shot + Anton title, sub chip, small 2026 logo, no subtitles.
Render with scripts/_ti-stills.mjs (frame 0.5 s).  python3 tactical/episodes/ti/v3/_cover-tiv3.py OUT.json"""
import importlib.util, json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); v, out = 'b', sys.argv[1]
sys.path.insert(0, D)

r3 = lambda x: round(x, 3)
spec = importlib.util.spec_from_file_location('g', os.path.join(D, '_gen-tiv3-b.py')); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props, meta = g.build(g.words3(), 'ti/v3/b/mix.final.wav', True, 'A')
ep = props['episode']
CFG = {'a': ('count', 4.6, ['MOVE ONE', 'DEFENDER.'], '2-3 VS 3-2'),
       'b': ('s4', 3.4, ['HOW DO YOU', 'STOP THEM?'], '2-3 OR 3-2?'),
       'c': ('z32', 3.2, ['EVERY DEFENCE', 'HAS A TRADE-OFF'], '2-3 VS 3-2')}
sid, lt, lines, sub = CFG[v]
s = json.loads(json.dumps(next(x for x in ep['shots'] if x['id'] == sid)))
rm = s['remap']; pt = rm[-1][1]
for (a, pa), (b, pb) in zip(rm, rm[1:]):
    if a <= lt <= b:
        pt = pa + (pb - pa) * (lt - a) / max(1e-9, b - a); break
s['at'] = 0.0; s['remap'] = [[0, r3(pt)], [5.0, r3(pt)]]
cams = s['camera']; ck = cams[0]
for k in cams:
    if k['at'] <= lt:
        ck = k
s['camera'] = [dict(ck, at=0.0), dict(ck, at=5.0)]
s['ov3'] = [o for o in s['ov3'] if o['from'] <= lt <= o['to']]
for o in s['ov3']:
    o['from'] = -1.0; o['to'] = 5.0
s['screen'] = [{'type': 'scrim', 'opacity': 0.35, 'from': -1.0, 'to': 5.0},
               {'type': 'title', 'lines': lines, 'gold': [1], 'reveal': 'block', 'from': -1.0, 'to': 5.0, 'y': 230, 'size': 150 if v != 'c' else 112, 'noIn': True},
               {'type': 'chip', 'text': sub, 'tone': 'gold', 'align': 'center', 'size': 96, 'from': -1.0, 'to': 5.0, 'y': 1420},
               {'type': 'logo', 'y': 1640, 'width': 170, 'from': -1.0, 'to': 5.0}]
if v == 'c':
    s['screen'].insert(1, {'type': 'blueprint', 'from': -1.0, 'to': 5.0, 'strength': 0.55})
s.pop('split', None)
ep['shots'] = [s]
json.dump(props, open(out, 'w'))
print(out, sid, round(pt, 2))
