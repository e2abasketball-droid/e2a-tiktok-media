#!/usr/bin/env python3
"""TRIPLE IMPACT V2 narration = E2A Audio System V2 (continuous narration, global voice track).
ONE continuous ElevenLabs take per version (Nathaniel 9rR45HW0vcBmpCbkc4m9, eleven_v4, one paragraph, one direction tag,
generations_count 1). The take is used AS IS: no pause insertion, no padding inside the narration, no time stretch,
no gate, no splices. Only allowed edits: a head trim before the first narrated word (B: the model read part of the
direction tag aloud before "They keep scoring", cut at the digital-silence gap 5.80-5.83 s) and the reel lead-in.
The edit is built around the voice (audio first): reel length = LEAD + voice + END (CTA card), both outside the narration.
  python3 tactical/episodes/ti/v2/_voice-tiv2.py --ver a|b|c
Outputs public/ti/v2/voice-tiv2<v>.wav (48 kHz mono 24-bit) + v2/tiv2<v>.words.json (reel time) + JSON meta."""
import argparse, json, os, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(os.path.join(D, '..', '..', '..', '..'))
SR = 48000; LEAD = 0.25; END = 2.8
HEAD = {'a': 0.0, 'b': 5.815, 'c': 0.0}
ap = argparse.ArgumentParser(); ap.add_argument('--ver', choices='abc', required=True); a = ap.parse_args(); v = a.ver
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(T, f'public/ti/v2/nathaniel-tiv2-{v}-take-raw.mp3'), '-ac', '1',
                  '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, dtype=np.float32).copy()
h = int(HEAD[v] * SR); x = x[h:]
if h:
    f = int(0.005 * SR); x[:f] *= np.linspace(0, 1, f)
W = json.load(open(os.path.join(D, f'tiv2{v}-take.tts-align.json')))
off = LEAD - HEAD[v]
R = [{'text': q['text'], 'start': round(max(LEAD, q['start'] + off), 3), 'end': round(q['end'] + off, 3)} for q in W]
# Word timing refinement (the eleven_v4 alignment drifts up to ~0.3 s on punchy takes): every word that follows a pause
# (. ? , :) is snapped to the real energy onset found in the audio (+-0.35 s); that phrase's later words get the same shift.
sr2 = 100; hop = SR // sr2
yy = np.concatenate([np.zeros(int(LEAD * SR), np.float32), x])
en = 20 * np.log10(np.sqrt(np.mean(yy[:len(yy) // hop * hop].reshape(-1, hop) ** 2, 1)) + 1e-12)
delta = 0.0; SNAP = []
for k, q in enumerate(R):
    if k == 0 or R[k - 1]['text'][-1] in '.?,:!':
        lo = int(max(0, q['start'] - 0.4) * sr2); hi = int((q['start'] + 0.35) * sr2)
        seg = en[lo:hi]; quiet = seg < -45
        # end of the longest silent run (>= 40 ms) in the window = onset of the phrase
        best, run, endi = 0, 0, None
        for m, f in enumerate(quiet):
            run = run + 1 if f else 0
            if run >= best and run >= 4: best, endi = run, m
        if endi is not None:
            on = np.where(seg[endi:] > -38)[0]
            if len(on):
                delta = (lo + endi + on[0]) / sr2 - q['start']; SNAP.append(round(delta, 2))
    q['start'] = round(q['start'] + delta, 3); q['end'] = round(q['end'] + delta, 3)
for a_, b_ in zip(R, R[1:]):
    if a_['end'] > b_['start']: a_['end'] = b_['start']
dur = round(LEAD + len(x) / SR + END - max(0.0, len(x) / SR - (W[-1]['end'] - HEAD[v])), 3)
y = np.concatenate([np.zeros(int(LEAD * SR), np.float32), x])
n = int(round(dur * 30)) * SR // 30
y = np.pad(y, (0, max(0, n - len(y))))[:n]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le',
                os.path.join(T, f'public/ti/v2/voice-tiv2{v}.wav')], input=y.tobytes(), check=True)
json.dump(R, open(os.path.join(D, f'tiv2{v}.words.json'), 'w'), indent=0)
print(json.dumps({'ver': v, 'duration': round(n / SR, 3), 'frames': n * 30 // SR, 'first_word': R[0]['start'], 'last_end': R[-1]['end'],
                  'which': next(q['start'] for q in R if q['text'] == 'Which'), 'words': len(R), 'snap': SNAP}))
