#!/usr/bin/env python3
"""E2AL-006 V6 (owner 28 Dec 2026): the ONE take with two script lines replaced by ONE Nathaniel patch generation
(eleven_v4, same voice 9rR45HW0vcBmpCbkc4m9, no voice settings, 271.5 cr; flow P9PbeAuYQsdmwZ6DSHRx node
9r5bSIgI58s5IMlHgclb, generation EUTaHYzAhrTKqA8a3hG9 -> public/e2al006/patch-v6.mp3, NEVER regenerate).

  line 36 (chapter 9, numerical advantages) -> patch words 0..54   ("Two defenders ... Simple layup.")
  line 52 (possession 1, through the middle) -> patch words 55..90 ("The middle player ... Layup.")

Cuts: in the take at the measured-silence cuts _voice.py already used (V1-V5); in the patch at the quietest 20 ms
between its two lines. 0.15 s of digital silence pads each joint, so _voice.py still finds a >= 0.22 s silence there.
The patch is gain-matched to the take (median RMS of voiced 50 ms frames).

  python3 learn/episodes/E2AL-006/_v6_take.py   (from template/)  -> public/e2al006/take-raw.v6.wav + e2al006.words.v6.json
"""
import json, os, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
CUT = {35: 204.1567, 36: 216.2217, 51: 267.251, 52: 276.1898}   # take: after line k (voice-fit.json V5)
PAD = 0.15


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def voiced_rms(x):
    n = int(0.05 * SR)
    f = x[:len(x) // n * n].reshape(-1, n)
    r = np.sqrt((f ** 2).mean(1))
    return float(np.median(r[r > 0.02 * r.max()]))


def quietest(x, a, b, win=0.02):
    i0, i1, n = int(a * SR), int(b * SR), int(win * SR)
    e = np.convolve(x[i0:i1] ** 2, np.ones(n), 'valid')
    return (i0 + int(np.argmin(e)) + n // 2) / SR


def main():
    take = load(os.path.join(T, 'public/e2al006/take-raw.mp3'))
    patch = load(os.path.join(T, 'public/e2al006/patch-v6.mp3'))
    words = json.load(open(os.path.join(D, 'e2al006.words.json')))
    pw = json.load(open(os.path.join(D, 'patch-v6.words.json')))['words']
    g = voiced_rms(take) / voiced_rms(patch)
    patch = patch * g
    pc = quietest(patch, pw[54]['e'], pw[55]['s'])
    pA, pB = patch[:int(pc * SR)], patch[int(pc * SR):]
    z = np.zeros(int(PAD * SR), np.float32)
    ci = {k: int(round(v * SR)) for k, v in CUT.items()}
    y = np.concatenate([take[:ci[35]], z, pA, z, take[ci[36]:ci[51]], z, pB, z, take[ci[52]:]])
    out = os.path.join(T, 'public/e2al006/take-raw.v6.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', out],
                   input=y.astype(np.float32).tobytes(), check=True)
    # words in the new take time (the replaced lines are the take words inside the two cut windows)
    a36 = CUT[35] + PAD
    d1 = PAD + len(pA) / SR + PAD - (CUT[36] - CUT[35])          # shift of the take after line 36
    a52 = CUT[51] + d1 + PAD
    d2 = d1 + PAD + len(pB) / SR + PAD - (CUT[52] - CUT[51])
    new36 = [{'w': q['w'], 's': round(a36 + q['s'], 3), 'e': round(a36 + q['e'], 3)} for q in pw[:55]]
    new52 = [{'w': q['w'], 's': round(a52 + q['s'] - pc, 3), 'e': round(a52 + q['e'] - pc, 3)} for q in pw[55:]]
    sh = lambda w, d: {'w': w['w'], 's': round(w['s'] + d, 3), 'e': round(w['e'] + d, 3)}
    res = [w for w in words if w['s'] < CUT[35]] + new36 + [sh(w, d1) for w in words if CUT[36] < w['s'] < CUT[51]] + new52 + \
          [sh(w, d2) for w in words if w['s'] > CUT[52]]
    json.dump(res, open(os.path.join(D, 'e2al006.words.v6.json'), 'w'))
    print(f'take v6 {len(y) / SR:.2f} s (was {len(take) / SR:.2f}), gain {20 * np.log10(g):+.1f} dB, patch split {pc:.3f} s, words {len(res)}')


if __name__ == '__main__':
    main()
