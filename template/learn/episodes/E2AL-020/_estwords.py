#!/usr/bin/env python3
"""E2AL-020: ESTIMATED word timings (no voice take yet: the take is on hold until credits allow). Same format as the
fitted words (_voice.py output): [{'text', 'start', 'end', 'line'}], pauses from pauses.json. Lets the whole edit be
built, previewed and QC'd now; when the ONE Nathaniel take exists, _voice.py replaces this file and the edit re-anchors.
  python3 learn/episodes/E2AL-020/_estwords.py  -> learn/episodes/E2AL-020/e2al020.est.words.json
"""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
lines = json.load(open(os.path.join(D, 'script.json')))['lines']
P = json.load(open(os.path.join(D, 'pauses.json')))
t = P['lead']
out = []
for k, (_, text) in enumerate(lines):
    for w in text.split():
        core = w.strip('.,:;!?')
        d = 0.047 * len(core) + 0.094
        out.append({'text': w, 'start': round(t, 3), 'end': round(t + d, 3), 'line': k})
        t += d + 0.023
        if w.endswith(','):
            t += 0.11
        elif w.endswith(('.', ':', '?', '!')):
            t += 0.235
    t += 0.11 + P['after_line'].get(str(k), 0.0)
json.dump(out, open(os.path.join(D, 'e2al020.est.words.json'), 'w'))
print(len(out), 'words, voice ends', round(out[-1]['end'], 1), 's, total', round(out[-1]['end'] + P['tail'], 1), 's')
