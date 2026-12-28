#!/usr/bin/env python3
"""E2AL-014 V8 gate: exit 1 if the final mix is below -55 dBFS for >= 40 ms anywhere between the first and last word.
  python3 learn/episodes/E2AL-014/_dropout_gate.py public/e2al014/mix.final.wav learn/episodes/E2AL-014/e2al014.fit.words.json"""
import json, subprocess, sys
import numpy as np
SR, H = 48000, 480
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                 capture_output=True, check=True).stdout, dtype=np.float32)
w = json.load(open(sys.argv[2]))
a, b = w[0]['start'], w[-1]['end']
q = 20 * np.log10(np.abs(x[:len(x) // H * H].reshape(-1, H)).max(axis=1) + 1e-9) < -55
bad, s = [], None
for i, v in enumerate(list(q) + [False]):
    if v and s is None:
        s = i
    if not v and s is not None:
        if i - s >= 4 and a <= s / 100 <= b:
            bad.append((s / 100, (i - s) * 10))
        s = None
print('dropout gate:', 'PASS' if not bad else f'FAIL {bad}')
sys.exit(1 if bad else 0)
