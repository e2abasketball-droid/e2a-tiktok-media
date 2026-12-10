#!/usr/bin/env python3
"""E2AL-052: ESTIMATED word timings until the ONE Nathaniel take exists (same format as the fitted words; pauses from
_voice.py PAUSES / MID / LEAD / TAIL). Lets the edit be built and QC'd now; _voice.py replaces it when the take exists.
  python3 learn/episodes/E2AL-052/_estwords.py  -> learn/episodes/E2AL-052/e2al052.est.words.json"""
import importlib.util, json, os, re
D = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('v', os.path.join(D, '_voice.py')); v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
lines = json.load(open(os.path.join(D, 'script.json')))['lines']
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
t = v.LEAD
out = []
for k, (_, text) in enumerate(lines):
    ws = text.split()
    for j, w in enumerate(ws):
        core = w.strip('.,:;!?')
        d = 0.047 * len(core) + 0.094
        out.append({'text': w, 'start': round(t, 3), 'end': round(t + d, 3), 'line': k})
        t += d + 0.023
        if w.endswith(','):
            t += 0.11
        elif w.endswith(('.', ':', '?', '!')):
            t += 0.235
        for (kk, word), p in v.MID.items():
            if kk == k and norm(word) == norm(w) and j < len(ws) - 1:
                t += p
    t += 0.11 + v.PAUSES.get(k, 0.0)
json.dump(out, open(os.path.join(D, 'e2al052.est.words.json'), 'w'))
print(len(out), 'words, voice ends', round(out[-1]['end'], 1), 's, total', round(out[-1]['end'] + v.TAIL, 1), 's')
