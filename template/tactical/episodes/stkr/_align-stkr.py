#!/usr/bin/env python3
"""Word timings for the ONE Nathaniel take (gen kFUJEDqWU3njyZTnt9Qt, 963 cr): the TTS alignment returned with the take
(stkr-take.tts-align.json; the 0-credit Scribe node on a TTS output returns this same alignment, not a transcript) drifts
0.1-0.35 s. Every natural pause of the take (RMS < -45 dB for > 120 ms, measured on the audio) is snapped to the nearest
punctuated word boundary, and the word times are warped piecewise-linearly between those anchors. Detects, never edits audio.
  python3 _align-stkr.py -> stkr-take.words.json (all spoken words, tags removed, take time)"""
import json, os, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(os.path.join(D, '..', '..', '..'))
SR = 48000
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(T, 'public/stkr/nathaniel-stkr-take-raw.mp3'), '-ac', '1',
                  '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, dtype=np.float32)
w = int(0.02 * SR); e = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same')); lo = 20 * np.log10(e + 1e-9) < -45
pauses, i = [], 0
while i < len(lo):
    if lo[i]:
        j = i
        while j < len(lo) and lo[j]:
            j += 1
        if (j - i) / SR > 0.12:
            pauses.append((i / SR, j / SR))
        i = j
    else:
        i += 1
raw = json.load(open(os.path.join(D, 'stkr-take.tts-align.json')))
W, tag = [], False
for q in raw:
    t = q['text']
    if t.startswith('['):
        tag = True
    if not tag:
        W.append(dict(q))
    if t.endswith(']'):
        tag = False
speech_on = next(k / SR for k in range(len(lo)) if not lo[k])
anchors = [(W[0]['start'], speech_on)]
for a, b in pauses:
    if a < speech_on + 0.1 or b > W[-1]['end'] + 0.5:
        continue
    cands = [k for k in range(len(W) - 1) if W[k]['text'][-1] in ',.?!:']
    k = min(cands, key=lambda k: abs(W[k]['end'] - a) + abs(W[k + 1]['start'] - b))
    if abs(W[k]['end'] - a) < 0.6:
        anchors += [(W[k]['end'], a + 0.03), (W[k + 1]['start'], b - 0.02)]
end_sp = max(k / SR for k in range(len(lo)) if not lo[k])
anchors.append((W[-1]['end'], end_sp))
anchors = sorted(set(anchors))
src, dst = [p[0] for p in anchors], [p[1] for p in anchors]
warp = lambda t: float(np.interp(t, src, dst))
out = [{'text': q['text'], 'start': round(warp(q['start']), 3), 'end': round(warp(q['end']), 3)} for q in W]
for a_, b_ in zip(out, out[1:]):
    assert a_['start'] < a_['end'] <= b_['start'] + 1e-3, (a_, b_)
json.dump(out, open(os.path.join(D, 'stkr-take.words.json'), 'w'), indent=0)
print(len(out), 'words; anchors', len(anchors), 'max shift', round(max(abs(d - s) for s, d in anchors), 3))
