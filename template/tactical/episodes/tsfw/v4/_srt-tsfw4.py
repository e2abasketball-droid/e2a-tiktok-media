#!/usr/bin/env python3
"""SRT from a Two Screens props file (the same phrase groups the burnt-in white subtitles use):
  python3 tactical/episodes/tsfw/v4/_srt-tsfw4.py props.json out.srt"""
import json, sys
ep = json.load(open(sys.argv[1]))['episode']
W, G = ep['words'], ep['subtitleGroups']
ts = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
out, i = [], 0
for n, g in enumerate(G):
    ws = W[i:i + g]; i += g
    a = ws[0]['start']; b = max(ws[-1]['end'], a + 0.6)
    if n + 1 < len(G) and i < len(W):
        b = min(b + 0.15, W[i]['start'] - 0.02)
    out.append(f"{n + 1}\n{ts(a)} --> {ts(b)}\n{' '.join(w['text'] for w in ws)}\n")
assert i == len(W), (i, len(W))
open(sys.argv[2], 'w').write('\n'.join(out))
print(len(out), 'cues')
