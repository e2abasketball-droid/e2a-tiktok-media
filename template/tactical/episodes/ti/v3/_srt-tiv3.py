#!/usr/bin/env python3
"""SRT for V3 B from the REAL narration words (Scribe on the take + lead, reel time), same blocks as the edit.
  python3 tactical/episodes/ti/v3/_srt-tiv3.py OUT.srt"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'v2'))
sys.path.insert(0, D)
from importlib import import_module  # noqa: E402
sub_groups3 = import_module('_gen-tiv3-b').sub_groups3
out = sys.argv[1]
W = json.load(open(os.path.join(D, 'tiv3b.words.json')))
ts = lambda t: f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round((t % 1) * 1000)) % 1000:03d}'
rep = [('two-three', '2-3'), ('three-two', '3-2'), ('Two-three', '2-3'), ('Three-two', '3-2')]
G = sub_groups3(W)  # same blocks as the burned-in subtitles
i, n, lines = 0, 1, []
for k in G:
    seg = W[i:i + k]; i += k
    txt = ' '.join(w['text'] for w in seg)
    for a, b in rep:
        txt = txt.replace(a, b)
    end = seg[-1]['end'] + 0.08
    if i < len(W):
        end = min(end, W[i]['start'] - 0.01)
    lines.append(f"{n}\n{ts(seg[0]['start'])} --> {ts(max(end, seg[0]['start'] + 0.3))}\n{txt}\n"); n += 1
open(out, 'w').write('\n'.join(lines))
print(out, n - 1)
