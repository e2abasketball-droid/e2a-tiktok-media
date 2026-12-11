#!/usr/bin/env python3
"""Cover / thumbnail props: one frozen live-3D frame of the SCREEN THE SCREENER shot (O5 gold, O2's back screen on X5, O5's cut,
the lane to the rim) + Anton title, chip, 2026 logo, no subtitles. Render: npx remotion still Tactical3D OUT.png --props=JSON --frame=15.
  python3 tactical/episodes/bsts/v3/_cover-bsts-v3.py OUT.json"""
import importlib.util, json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]
r3 = lambda x: round(x, 3)
spec = importlib.util.spec_from_file_location('g', os.path.join(D, '_gen-bsts-v3-reel.py')); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props, meta = g.build(g.words(), 'bsts/v3/main/mix.final.wav', True)
ep = props['episode']
sid, lt = 's6', 0.9
s = json.loads(json.dumps(next(x for x in ep['shots'] if x['id'] == sid)))
rm = s['remap']; pt = rm[-1][1]
for (a, pa), (b, pb) in zip(rm, rm[1:]):
    if a <= lt <= b:
        pt = pa + (pb - pa) * (lt - a) / max(1e-9, b - a); break
s['at'] = 0.0; s['remap'] = [[0, r3(pt)], [5.0, r3(pt)]]
ck = s['camera'][0]
s['camera'] = [dict(ck, at=0.0), dict(ck, at=5.0)]
s['ov3'] = [o for o in s['ov3'] if o['from'] <= lt <= o['to']]
for o in s['ov3']:
    o['from'] = -1.0; o['to'] = 5.0
s['screen'] = [{'type': 'scrim', 'opacity': 0.22, 'from': -1.0, 'to': 5.0},
               {'type': 'title', 'lines': ['SCREEN THE', 'SCREENER'], 'gold': [1], 'reveal': 'block', 'from': -1.0, 'to': 5.0, 'y': 150, 'size': 150, 'noIn': True},
               {'type': 'chip', 'text': 'THE SCREENER SCORES', 'tone': 'gold', 'align': 'center', 'size': 80, 'from': -1.0, 'to': 5.0, 'y': 1430},
               {'type': 'logo', 'y': 1640, 'width': 170, 'from': -1.0, 'to': 5.0}]
ep['shots'] = [s]; ep['noSubtitles'] = True
json.dump(props, open(out, 'w'))
print(out, sid, round(pt, 2))
