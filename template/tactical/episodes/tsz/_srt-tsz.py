#!/usr/bin/env python3
"""SRT of the TRIPLE SCREEN ZONE OVERLOAD reel from the final take's Scribe word timings (tsz.words.json) and the reel's
sense groups (_gen-tsz-reel.py GROUPS). --hookb: trial reel (hook B head 0-3.6 s, then the body shifted by +0.2667 s).
  python3 tactical/episodes/tsz/_srt-tsz.py out.srt [--hookb]"""
import importlib.util, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('g', os.path.join(D, '..', '_gen-tsz-reel.py')); g = importlib.util.module_from_spec(s); s.loader.exec_module(g)
W = json.load(open(os.path.join(D, 'tsz.words.json')))
groups, i = [], 0
for k, _ in g.LINES:
    for n in g.GROUPS[k]:
        groups.append(W[i:i + n]); i += n
if '--hookb' in sys.argv:
    HB = json.load(open(os.path.join(D, 'tsz-hookb.words.json')))
    shift = 3.6 - 100 / 30
    body = [grp for grp in groups[3:]]                     # drop hook A (its 3 groups)
    groups = [HB[:5], HB[5:]] + [[dict(w, start=w['start'] + shift, end=w['end'] + shift) for w in grp] for grp in body]
fmt = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t % 3600 // 60, int(t % 60), round((t - int(t)) * 1000) % 1000)
out = []
for n, grp in enumerate(groups, 1):
    a = grp[0]['start']; b = max(grp[-1]['end'], a + 0.7)
    if n < len(groups):
        b = min(b, groups[n][0]['start'] - 0.02)
    out.append(f"{n}\n{fmt(a)} --> {fmt(b)}\n{' '.join(w['text'] for w in grp)}\n")
open(sys.argv[1], 'w').write('\n'.join(out))
print(len(out), 'cues')
