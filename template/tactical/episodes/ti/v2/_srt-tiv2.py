#!/usr/bin/env python3
"""SRT per V2 version from the continuous-take words (reel time) and the same subtitle blocks as the edit.
  python3 tactical/episodes/ti/v2/_srt-tiv2.py a|b|c OUT.srt"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from v2_lib import sub_groups, words2  # noqa: E402
v, out = sys.argv[1], sys.argv[2]
W = words2(v)
ts = lambda t: f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round((t % 1) * 1000)) % 1000:03d}'
i, n, lines = 0, 1, []
for k in sub_groups(W):
    seg = W[i:i + k]; i += k
    txt = ' '.join(w['text'] for w in seg).replace('two-three', '2-3').replace('three-two', '3-2').replace('Two-three', '2-3').replace('Three-two', '3-2')
    end = seg[-1]['end'] + 0.08
    if i < len(W):
        end = min(end, W[i]['start'] - 0.01)
    lines.append(f"{n}\n{ts(seg[0]['start'])} --> {ts(max(end, seg[0]['start'] + 0.3))}\n{txt}\n"); n += 1
open(out, 'w').write('\n'.join(lines))
print(out, n - 1)
