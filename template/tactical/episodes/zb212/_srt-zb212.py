#!/usr/bin/env python3
"""SRT per version from the REAL narration words (Scribe on the take, reel time), same blocks as the burned-in subtitles.
  python3 tactical/episodes/zb212/_srt-zb212.py a|b|c OUT.srt"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from zb_lib import sub_groups3  # noqa: E402
v, out = sys.argv[1], sys.argv[2]
W = json.load(open(os.path.join(D, f'zb212{v}.words.json')))
ts = lambda t: f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round((t % 1) * 1000)) % 1000:03d}'
rep = [('two-one-two', '2-1-2'), ('Two-one-two', '2-1-2'), ('defense', 'defence')]
i, n, lines = 0, 1, []
for k in sub_groups3(W):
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
