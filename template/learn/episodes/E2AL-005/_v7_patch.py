#!/usr/bin/env python3
"""E2AL-005 V7 (owner review 28 Dec 2026, rotation 1): the second sentence of line 28 changes from "D three pressures the
ball, D one recovers to the middle, the diamond flips sides." to "D one steps up to the ball, D two and D three sit in the
gaps, and the diamond flips sides." (D1 now takes the ball up top, owner rule). Nothing else in the narration moves.

ONE Nathaniel take (eleven_v4, no voice settings, 78 cr, flow MTiO3k9CX4B6upRhWH5h, generation Ktb8Gi3t7Vp3LyzwAU4B) of
the whole line for natural prosody -> public/e2al005/patch-v7.mp3. NEVER regenerate. Only the second sentence is used
(3.30-9.58 s of the take, cut in measured digital silence).

Spliced in the FINAL MIX (the V5/V6 mix is kept sample for sample outside 226.55-234.02 s): inside that window the mix is
rebuilt as the episode's own music bed (public/e2al005/music.mp3, measured gain +4.48 dB in the voice-free gap
232.45-234.05, 3 ms alignment) + the patch voice (light 3:1 compression, RMS matched to the old sentence), peak-limited at
-2 dBFS like the master chain, 200 ms crossfades inside pauses. The new sentence starts where the old one did (226.86 s)
and ends at 233.1 s, inside the 1.4 s pause before line 29 (234.1 s): every later cut stays on the same frame.

  python3 learn/episodes/E2AL-005/_v7_patch.py /tmp/e2al5/mix.final.wav /tmp/e2al5/mix.final.v7.wav   (from template/)
  -> the new mix + e2al005.fit.words.json (line 28 words from the take's alignment, shifted to the mix)
"""
import json, os, subprocess, sys
import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
S = lambda t: int(round(t * SR))
R0, R1, AT, P0, P1 = 226.55, 234.02, 226.86, 3.30, 9.58
PATCH_WORDS = [('D', 3.36, 3.52), ('one', 3.6, 3.84), ('steps', 3.92, 4.16), ('up', 4.24, 4.32), ('to', 4.4, 4.44), ('the', 4.48, 4.56),
               ('ball,', 4.64, 5.2), ('D', 5.28, 5.44), ('two', 5.52, 5.76), ('and', 5.92, 6.0), ('D', 6.08, 6.24), ('three', 6.32, 6.64),
               ('sit', 6.72, 6.88), ('in', 6.96, 7.0), ('the', 7.04, 7.12), ('gaps,', 7.2, 7.76), ('and', 7.8, 7.84), ('the', 7.92, 8.0),
               ('diamond', 8.08, 8.48), ('flips', 8.64, 8.96), ('sides.', 9.0, 9.76)]


def rd(path, af=None, mono=True):
    cmd = ['ffmpeg', '-v', 'error', '-i', path] + (['-af', af] if af else []) + ['-f', 'f32le', '-ar', str(SR)] + (['-ac', '1'] if mono else []) + ['-']
    return np.frombuffer(subprocess.check_output(cmd), np.float32).copy()


def main(src, out):
    m = rd(src, mono=False)                                   # the master mix is mono 48 kHz
    u = np.roll(rd(os.path.join(T, 'public/e2al005/music.mp3')), 144)
    p = rd(os.path.join(T, 'public/e2al005/patch-v7.mp3'), af='acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=1')
    gap = slice(S(232.45), S(234.05))
    g = np.sqrt(np.mean(m[gap] ** 2) / np.mean(u[gap] ** 2))
    a, b = S(226.9), S(232.33)
    v_rms = np.sqrt(max(np.mean(m[a:b] ** 2) - np.mean((g * u[a:b]) ** 2), 1e-9))
    ps = p[S(P0):S(P1)]
    v = ps * v_rms / np.sqrt(np.mean(ps ** 2))
    seg = g * u[S(R0):S(R1)].copy()
    i0 = S(AT) - S(R0)
    seg[i0:i0 + len(v)] += v
    lim = 10 ** (-2.0 / 20)
    need = np.minimum(1.0, lim / np.maximum(np.abs(seg), 1e-9))
    env = uniform_filter1d(maximum_filter1d(1 - need, size=S(0.006)), size=S(0.006))
    seg *= 1 - np.maximum(env, 1 - need)
    xf = S(0.2)
    w = np.linspace(0, 1, xf)
    seg[:xf] = m[S(R0):S(R0) + xf] * (1 - w) + seg[:xf] * w
    seg[-xf:] = seg[-xf:] * (1 - w) + m[S(R1) - xf:S(R1)] * w
    m[S(R0):S(R1)] = seg
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_s24le', out],
                   input=m.astype(np.float32).tobytes(), check=True)
    wf = os.path.join(D, 'e2al005.fit.words.json')
    W = json.load(open(wf))
    k = next(i for i, w in enumerate(W) if w['line'] == 28 and w['text'] == 'D')
    e = max(i for i, w in enumerate(W) if w['line'] == 28)
    if W[k + 1]['text'] == 'three':      # not patched yet
        tmpl = {kk: vv for kk, vv in W[k].items() if kk not in ('text', 'start', 'end')}
        new = [dict(tmpl, text=t, start=round(s - P0 + AT, 3), end=round(e_ - P0 + AT, 3)) for t, s, e_ in PATCH_WORDS]
        W = W[:k] + new + W[e + 1:]
        json.dump(W, open(wf, 'w'), indent=1)
    print('V7 patch: music gain %.2f dB, voice in %.2f-%.2f s' % (20 * np.log10(g), AT, AT + len(v) / SR))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
