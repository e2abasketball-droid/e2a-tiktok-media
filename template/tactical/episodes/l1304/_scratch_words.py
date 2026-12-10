#!/usr/bin/env python3
"""ANIMATIC ONLY: synthetic narration timings from script.txt (no TTS, no credits), with the episode gaps applied, so the
edit can be built and checked before the real take. Pace ~2.55 words/s, sentence/comma pauses like a calm coach.
  python3 tactical/episodes/l1304/_scratch_words.py -> l1304/words-scratch.json"""
import json, os, re
D = os.path.dirname(os.path.abspath(__file__))
text = open(os.path.join(D, 'script.txt')).read().split()
ep = json.load(open(os.path.join(D, '..', 'l1304-reject.json')))
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
keys = [norm(w) for w in text]
gap_after = {}
for g in ep['gaps']:
    p = [norm(x) for x in g['after'].split() if norm(x)]
    for i in range(len(keys) - len(p) + 1):
        if keys[i:i + len(p)] == p:
            gap_after[i + len(p) - 1] = g['sec']
            break
    else:
        raise SystemExit('gap anchor not found: ' + g['after'])
t = ep['preroll']
out = []
for i, w in enumerate(text):
    syl = max(1, len(re.findall(r'[aeiouy]+', w.lower())))
    d = 0.11 + 0.12 * syl
    out.append({"text": w, "start": round(t, 3), "end": round(t + d, 3)})
    t += d + 0.05
    if w.endswith(('.',)):
        t += 0.45
    elif w.endswith((',', ':')):
        t += 0.18
    t += gap_after.get(i, 0)
json.dump(out, open(os.path.join(D, 'words-scratch.json'), 'w'))
print('words', len(out), 'end', round(out[-1]['end'], 2))
