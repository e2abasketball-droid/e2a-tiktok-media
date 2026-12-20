#!/usr/bin/env python3
"""E2AL-014 V5 (owner 2026-12-20, item 4): the end card had no voice. The spoken sign-off "E2A Learn. More than a game."
is REUSED from E2A LEARN 001 (the video the owner named): the exact samples of the Nathaniel line in the 001 take
(public/e2al001/take-raw.v3.flac 264.45-267.40 s, media branch claude/project-thread-i3bskk, 001 V7), stored here as
public/e2al014/outro-e2al001.flac. 0 cr, no regeneration.

Placed on the voice track at the end card (outro item = last word end + 0.6 s) + LEAD_IN, so "E2A" lands as the
'E2A LEARN' title fades in (0.6 s into the card) and "More than a game" while 'MORE THAN A GAME' is on screen; it ends
~1 s before the video ends (music fades under the logo). Gain-matched to the active-speech RMS of the lesson's last line.

  python3 learn/episodes/E2AL-014/_outro.py public/e2al014/voice.wav     (from template/, in place)
"""
import json, os, subprocess, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
LEAD_IN = 0.45


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def active_rms(y):
    n = int(0.05 * SR)
    fr = y[:len(y) // n * n].reshape(-1, n)
    r = np.sqrt(np.mean(fr ** 2, axis=1))
    return float(np.sqrt(np.mean(r[r > r.max() * 10 ** (-30 / 20)] ** 2)))


path = sys.argv[1]
v = load(path)
words = json.load(open(os.path.join(D, 'e2al014.fit.words.json')))
last = [w for w in words if w['line'] == words[-1]['line']]
ref = active_rms(v[int(last[0]['start'] * SR):int(last[-1]['end'] * SR)])
clip = load(os.path.join(T, 'public/e2al014/outro-e2al001.flac'))
g = ref / active_rms(clip)
at = words[-1]['end'] + 0.6 + LEAD_IN
i = int(round(at * SR))
assert i + len(clip) <= len(v) - int(0.5 * SR), 'end card too short for the sign-off'
assert np.max(np.abs(v[i:i + len(clip)])) < 1e-4, 'voice track not silent under the sign-off'
v[i:i + len(clip)] += clip * g
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', path],
               input=v.tobytes(), check=True)
json.dump({'at': round(at, 3), 'end': round(at + len(clip) / SR, 3), 'video_end': round(len(v) / SR, 3), 'gain_db': round(20 * np.log10(g), 2),
           'source': 'E2AL-001 take-raw.v3.flac 264.45-267.40 (i3bskk)'}, open(os.path.join(D, 'outro-fit.json'), 'w'), indent=1)
print('outro sign-off at', round(at, 3), 'gain', round(20 * np.log10(g), 2), 'dB')
