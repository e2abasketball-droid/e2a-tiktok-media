#!/usr/bin/env python3
"""SRT of TRIPLE SCREEN ZONE OVERLOAD V2 from the V2 take's word timings (tsz2.words.json) and the V2 sense groups
(_gen-tsz-reel-v2.py LINES/GROUPS). Full text, including the parts hidden on screen (hook title, 2 VS 1, comparison).
  python3 tactical/episodes/tsz/v2/_srt-tsz2.py out.srt"""
import importlib.util, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('g', os.path.join(D, '..', '..', '_gen-tsz-reel-v2.py')); g = importlib.util.module_from_spec(s)
sys.argv, argv = sys.argv[:1], sys.argv
s.loader.exec_module(g)
W = json.load(open(os.path.join(D, 'tsz2.words.json')))
groups, i = [], 0
for k, _ in g.LINES:
    for n in g.GROUPS[k]:
        groups.append(W[i:i + n]); i += n
assert i == len(W), (i, len(W))
fmt = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t % 3600 // 60, int(t % 60), round((t - int(t)) * 1000) % 1000)
txt = lambda w: w['text'].replace('two-three', '2-3')
out = []
for n, grp in enumerate(groups, 1):
    a = grp[0]['start']; b = max(grp[-1]['end'], a + 0.7)
    if n < len(groups):
        b = min(b, groups[n][0]['start'] - 0.02)
    out.append(f"{n}\n{fmt(a)} --> {fmt(b)}\n{' '.join(txt(w) for w in grp)}\n")
open(argv[1], 'w').write('\n'.join(out))
print(len(out), 'cues')
