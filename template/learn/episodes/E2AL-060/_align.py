#!/usr/bin/env python3
"""E2AL-060: map the REAL Scribe transcription of the take (an audio upload, not the TTS alignment) onto the script words
and report every difference (repeated / missing / changed words). -> e2al060.words.json [{w, s, e}] for _voice.py.
  python3 learn/episodes/E2AL-060/_align.py /tmp/e2al60/scribe.json"""
import json, os, re, sys, difflib
D = os.path.dirname(os.path.abspath(__file__))
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
lines = json.load(open(os.path.join(D, 'script.json')))['lines']
sw = [(k, w) for k, (_, t) in enumerate(lines) for w in t.split()]
# split hyphenated words into parts on both sides, keep the owner index
def parts(ws):
    out = []
    for i, w in enumerate(ws):
        for p in re.split('[-]', w):
            if norm(p):
                out.append((i, norm(p)))
    return out
sc = [w for w in json.load(open(sys.argv[1]))['words'] if w.get('type', 'word') == 'word']
A, B = parts([w for _, w in sw]), parts([w['text'] for w in sc])
sm = difflib.SequenceMatcher(a=[x[1] for x in A], b=[x[1] for x in B], autojunk=False)
t = {}
diffs = []
for op, a0, a1, b0, b1 in sm.get_opcodes():
    if op != 'equal':
        diffs.append({'op': op, 'script': ' '.join(x[1] for x in A[a0:a1]), 'heard': ' '.join(x[1] for x in B[b0:b1]),
                      'line': sw[A[a0][0]][0] if a0 < len(A) else None, 'at': sc[B[b0][0]]['start'] if b0 < len(B) else None})
    if op in ('equal', 'replace'):
        n = min(a1 - a0, b1 - b0)
        for j in range(a1 - a0):
            bi = B[b0 + min(j, n - 1)][0] if n else None
            if bi is not None:
                t.setdefault(A[a0 + j][0], []).append(bi)
out = []
for i, (k, w) in enumerate(sw):
    if i in t:
        s, e = sc[min(t[i])]['start'], sc[max(t[i])]['end']
    else:   # deleted (not heard): squeeze between neighbours
        s = e = out[-1]['e'] if out else 0.0
    out.append({'w': w, 's': round(s, 3), 'e': round(e, 3)})
json.dump(out, open(os.path.join(D, 'e2al060.words.json'), 'w'))
miss = [i for i in range(len(sw)) if i not in t]
print(f'script words {len(sw)}, heard {len(sc)}, unmatched script words {len(miss)}')
for d in diffs:
    print('DIFF', d)
