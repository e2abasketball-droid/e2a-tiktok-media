#!/usr/bin/env python3
"""E2AL-013 PROVISIONAL word timings (no take yet): 2.63 words/s (the E2AL-002 Nathaniel take rate), word length by
characters (sentence gaps are inside the measured rate), then the same pauses as _voice.py. Lets the edit be built and checked before the
take exists. Replaced by _voice.py output as soon as the ONE take is generated (never used for the final render).
  python3 learn/episodes/E2AL-013/_estimate.py   -> learn/episodes/E2AL-013/e2al013.est.words.json
"""
import json, os, importlib.util
D = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('v', os.path.join(D, '_voice.py'))
v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
lines = json.load(open(os.path.join(D, 'script.json')))['lines']
RATE = 2.63
t, out = v.LEAD, []
for k, (_, text) in enumerate(lines):
    ws = text.split()
    dur = len(ws) / RATE
    tot = sum(len(w) + 2 for w in ws)
    for j, w in enumerate(ws):
        d = dur * (len(w) + 2) / tot
        out.append({'text': w, 'start': round(t, 3), 'end': round(t + d * 0.92, 3), 'line': k})
        t += d
        t += v.WORD_PAUSES.get((k, j), 0)
    t += v.PAUSES.get(k, 0)
json.dump(out, open(os.path.join(D, 'e2al013.est.words.json'), 'w'))
print(f'provisional voice end {out[-1]["end"]:.1f} s -> video ~{out[-1]["end"] + v.TAIL:.1f} s ({(out[-1]["end"] + v.TAIL) / 60:.2f} min)')
