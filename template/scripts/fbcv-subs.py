#!/usr/bin/env python3
"""FBCV pilot (2026-12-03): SRT + VTT from the real word timings of a Tactical3D episode (<id>.words.json).
Cues break at sentence ends, at pauses > 0.45 s and at ~max chars (2 lines of ~42); a cue never shows
before its first word is spoken and ends 0.3 s after its last word (or 0.04 s before the next cue).
Usage: python3 scripts/fbcv-subs.py tactical/episodes/<id>.json out_basename [--max 84]"""
import json, sys, re
ep_file, base = sys.argv[1], sys.argv[2]
MAX = int(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else 84
words = json.load(open(ep_file.replace('.json', '.words.json')))
cues, cur = [], []
for i, w in enumerate(words):
    t = ' '.join(x['text'] for x in cur + [w])
    if cur and len(t) > MAX:
        # no orphan: keep going if the sentence ends within the next 2 words
        tail_end = any(re.search(r'[.?!]$', x['text']) for x in words[i:i + 2])
        if not (tail_end and len(t) < MAX + 22):
            # break at the last comma inside the cue when there is one
            ci = max([j for j, x in enumerate(cur) if re.search(r'[,:;]$', x['text'])], default=-1)
            if ci >= 1:
                cues.append(cur[:ci + 1]); cur = cur[ci + 1:]
            else:
                cues.append(cur); cur = []
    cur.append(w)
    nxt = words[i + 1] if i + 1 < len(words) else None
    if re.search(r'[.?!]$', w['text']) or (nxt and nxt['start'] - w['end'] > 0.45) or (re.search(r'[,:;]$', w['text']) and len(' '.join(x['text'] for x in cur)) > MAX * 0.55):
        cues.append(cur); cur = []
if cur: cues.append(cur)
out = []
for k, c in enumerate(cues):
    a, b = c[0]['start'], c[-1]['end'] + 0.3
    if k + 1 < len(cues): b = min(b, cues[k + 1][0]['start'] - 0.04)
    text = ' '.join(x['text'] for x in c)
    if len(text) > 42:  # two balanced lines
        sp = [m.start() for m in re.finditer(' ', text)]
        cut = min(sp, key=lambda s: abs(s - len(text) / 2))
        text = text[:cut] + '\n' + text[cut + 1:]
    out.append((a, b, text))
f = lambda s, sep: f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d}{sep}{int(round(s % 1 * 1000)) % 1000:03d}"
with open(base + '.srt', 'w') as fh:
    for n, (a, b, t) in enumerate(out, 1): fh.write(f"{n}\n{f(a, ',')} --> {f(b, ',')}\n{t}\n\n")
with open(base + '.vtt', 'w') as fh:
    fh.write('WEBVTT\n\n')
    for n, (a, b, t) in enumerate(out, 1): fh.write(f"{n}\n{f(a, '.')} --> {f(b, '.')}\n{t}\n\n")
print(len(out), 'cues ->', base + '.srt/.vtt')
