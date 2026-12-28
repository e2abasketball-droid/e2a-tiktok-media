"""Temporary narration timing for editorial development (no paid voice). Replaced by Scribe words of the real take."""
import json, sys
s = json.load(open(sys.argv[1])); t = 0.15; out = []
for i, (_, line) in enumerate(s['lines']):
    for w in line.split():
        d = 0.2 + 0.045 * len(w.strip('.,:'))
        out.append({'text': w, 'start': round(t, 3), 'end': round(t + d, 3)}); t += d + 0.02
        if w.endswith('.') or w.endswith(':'): t += 0.18
    t += 0.55 if i == 3 else 0.3
json.dump(out, open(sys.argv[2], 'w'), indent=0); print(len(out), 'words', round(t, 2), 's')
