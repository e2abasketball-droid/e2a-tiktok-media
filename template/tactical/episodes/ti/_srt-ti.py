#!/usr/bin/env python3
"""SRT per version from the reel-time words and the same subtitle groups as the edit (two-three -> 2-3).
  python3 tactical/episodes/ti/_srt-ti.py a|b|c OUT.srt"""
import importlib.util, json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); v, out = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location('g', os.path.join(D, '..', f'_gen-ti-{v}.py')); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
W = json.load(open(os.path.join(D, v, f'ti{v}.words.json')))
ts = lambda t: f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round((t % 1) * 1000)) % 1000:03d}'
i, n, lines = 0, 1, []
for k in g.GROUPS:
    seg = W[i:i + k]; i += k
    txt = ' '.join(w['text'] for w in seg).replace('two-three', '2-3').replace('three-two', '3-2')
    lines.append(f"{n}\n{ts(seg[0]['start'])} --> {ts(seg[-1]['end'] + 0.08)}\n{txt}\n"); n += 1
open(out, 'w').write('\n'.join(lines))
print(out, n - 1)
