#!/usr/bin/env python3
"""SRT of THE 1-3-1 ZONE EXPLAINED from the final voice file's real word timings (z131x.words.json, Scribe of the ONE take,
shifted by the sentence-boundary breaths) and the edit's sense groups (_gen-z131x-reel.py LINES/GROUPS). Full text, including the
hook and CTA lines that are hidden on screen (titles carry them).
  python3 tactical/episodes/z131x/_srt-z131x.py out.srt"""
import importlib.util, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('g', os.path.join(D, '..', '_gen-z131x-reel.py')); g = importlib.util.module_from_spec(s)
sys.argv, argv = sys.argv[:1], sys.argv
s.loader.exec_module(g)
W = json.load(open(os.path.join(D, 'z131x.words.json')))
groups, i = [], 0
for k, _ in g.LINES:
    for n in g.GROUPS[k]:
        groups.append(W[i:i + n]); i += n
assert i == len(W), (i, len(W))


def fmt(t):
    ms = int(round(t * 1000))
    return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


txt = lambda w: w['text'].replace('one-three-one', '1-3-1')
out = []
for n, grp in enumerate(groups, 1):
    a = grp[0]['start']; b = max(grp[-1]['end'] + 0.15, a + 0.7)
    if n < len(groups):
        b = min(b, groups[n][0]['start'] - 0.02)
    out.append(f"{n}\n{fmt(a)} --> {fmt(b)}\n{' '.join(txt(w) for w in grp)}\n")
open(argv[1], 'w').write('\n'.join(out))
print(len(out), 'cues')
