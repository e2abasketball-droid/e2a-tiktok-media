#!/usr/bin/env python3
"""SRT from the edit props (one sentence per cue, same grouping as the burnt subtitles).
  python3 tactical/episodes/dpin/_srt.py props.json out.srt"""
import json, sys
ep = json.load(open(sys.argv[1]))["episode"]
w, g = ep["words"], ep["subtitleGroups"]
ts = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
out, i = [], 0
for n, k in enumerate(g, 1):
    seg = w[i:i + k]; i += k
    out.append(f"{n}\n{ts(seg[0]['start'])} --> {ts(seg[-1]['end'])}\n{' '.join(x['text'] for x in seg)}\n")
open(sys.argv[2], "w").write("\n".join(out))
print(len(out), "cues")
