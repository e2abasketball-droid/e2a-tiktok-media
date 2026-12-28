"""English SRT from the edited word timings (one cue per phrase, max ~5 words)"""
import json, sys
src, out = sys.argv[1], sys.argv[2]
w = json.load(open(src)); w = w["words"] if isinstance(w, dict) else w
cues, cur = [], []
for x in w:
    cur.append(x)
    if x["text"][-1] in ".,?:" or len(cur) >= 5:
        cues.append(cur); cur = []
if cur: cues.append(cur)
ts = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t % 3600 // 60, int(t % 60), round(t * 1000) % 1000)
with open(out, "w") as f:
    for i, c in enumerate(cues):
        end = min(c[-1]["end"] + 0.25, cues[i + 1][0]["start"] - 0.02) if i + 1 < len(cues) else c[-1]["end"] + 0.6
        f.write(f"{i+1}\n{ts(c[0]['start'])} --> {ts(end)}\n{' '.join(x['text'] for x in c)}\n\n")
