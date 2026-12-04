#!/usr/bin/env python3
"""SRT for bob3 from the fitted word timings (one cue per phrase, at most 10 words, split at punctuation).
  python3 tactical/episodes/bob3/_srt-bob3.py A|B out.srt"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
mode, out = sys.argv[1], sys.argv[2]
W = json.load(open(os.path.join(D, f"words_{mode}.json")))
cues, cur = [], []
for i, w in enumerate(W):
    cur.append(w)
    t = w["text"]
    sentence = t[-1] in ".!?" and not (t.endswith("...") and len(cur) < 3)
    if sentence or (t.endswith(",") and len(cur) >= 3) or len(cur) >= 10 or i == len(W) - 1:
        cues.append(cur); cur = []
ts = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
with open(out, "w") as f:
    for n, c in enumerate(cues, 1):
        a = c[0]["start"]; b = min(c[-1]["end"] + 0.25, cues[n][0]["start"] if n < len(cues) else c[-1]["end"] + 0.6)
        f.write(f"{n}\n{ts(a)} --> {ts(b)}\n{' '.join(x['text'] for x in c)}\n\n")
print(len(cues), "cues")
