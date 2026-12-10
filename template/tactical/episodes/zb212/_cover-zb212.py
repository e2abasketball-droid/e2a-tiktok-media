#!/usr/bin/env python3
"""Cover props per version: one frozen live-3D frame of a key shot + Anton title (brief covers), sub chip, 2026 logo, no
subtitles. Render: npx remotion still Tactical3D OUT.png --props=JSON --frame=15.
  python3 tactical/episodes/zb212/_cover-zb212.py a|b|c OUT.json"""
import importlib.util, json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); v, out = sys.argv[1], sys.argv[2]
sys.path.insert(0, D)
r3 = lambda x: round(x, 3)
spec = importlib.util.spec_from_file_location('g', os.path.join(D, f'_gen-zb212-{v}.py')); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props, meta = g.build(g.words(v), f'zb212/{v}/mix.final.wav', True)
ep = props['episode']
CFG = {'a': ('s4', 2.6, ['DESTROY', 'THE 2-1-2'], 'ONE SCREEN. TWO WAYS TO SCORE.'),
       'b': ('s5', 0.5, ['ONE SCREEN.', 'TWO OPTIONS.'], '3 POINTS? 2 POINTS?'),
       'c': ('s1', 2.2, ["THE ZONE'S", 'BLIND SPOT'], 'ATTACK THE 2-1-2')}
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
s['screen'] = [{'type': 'scrim', 'opacity': 0.3, 'from': -1.0, 'to': 5.0},
               {'type': 'title', 'lines': lines, 'gold': [1], 'reveal': 'block', 'from': -1.0, 'to': 5.0, 'y': 230, 'size': 150, 'noIn': True,
                **({'accent': '#3DDC84'} if v == 'c' else {})},
               {'type': 'chip', 'text': sub, 'tone': 'gold', 'align': 'center', 'size': 70 if v == 'a' else 86, 'from': -1.0, 'to': 5.0, 'y': 1420},
               {'type': 'logo', 'y': 1640, 'width': 170, 'from': -1.0, 'to': 5.0}]
s.pop('split', None)
ep['shots'] = [s]; ep['noSubtitles'] = True
json.dump(props, open(out, 'w'))
print(out, sid, round(pt, 2))
