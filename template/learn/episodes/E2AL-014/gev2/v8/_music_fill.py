#!/usr/bin/env python3
"""E2AL-014 V8: A-DROPOUT gate + fix on the music bed (same defect class as the V6 fix: the sparse intro groove of the
synthesised bed decays below -60 dBFS between hits, and where the voice also pauses the whole mix goes silent for
40-70 ms, which sounds like a cut).

Detector (as the V6 audit): whole mix below -55 dBFS for >= 40 ms between the first and the last word. Fix: only inside
those spans (+-60 ms, 15 ms raised-cosine crossfades) the bed gets its own reverb tail (aecho of the same music), so the
hits ring on instead of dropping to digital quiet. Nothing else in the bed changes; the voice is never touched.

  python3 learn/episodes/E2AL-014/_music_fill.py public/e2al014/music.mp3 public/e2al014/voice.mix.wav WORDS.json
      -> rewrites the music file in place (mp3, same format as e2a_music.py: 44.1 kHz stereo 256k), prints the spans fixed
"""
import json, subprocess, sys
import numpy as np

SR = 48000
H = SR // 100


def load(p, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).copy()


def spans(x, a, b, thr=-55.0, min_ms=40):
    fr = x[:len(x) // H * H].reshape(-1, H)
    q = 20 * np.log10(np.abs(fr).max(axis=1) + 1e-9) < thr
    out, s = [], None
    for i, v in enumerate(list(q) + [False]):
        if v and s is None:
            s = i
        if not v and s is not None:
            if (i - s) * 10 >= min_ms and a <= s / 100 <= b:
                out.append((s / 100, i / 100))
            s = None
    return out


music_p, voice_p, words_p = sys.argv[1:4]
m = load(music_p)
v = load(voice_p)
w = json.load(open(words_p))
a, b = w[0]['start'], w[-1]['end']
n = min(len(m), len(v))
mix = m[:n] * 10 ** (2.0 / 20) + v[:n]           # bed at the _audio.sh music gain, before ducking (worst case = no voice)
bad = spans(mix, a, b, -57.0, 30)                # a little stricter than the gate, so the gate passes after the mix
if not bad:
    print('music fill: no dropout spans')
    sys.exit(0)
tail = load(music_p, 'aecho=0.8:0.7:60|130|210:0.5|0.35|0.25')[:len(m)]
env = np.zeros(len(m), np.float32)
r = int(0.015 * SR)
for s0, s1 in bad:
    i0, i1 = int((s0 - 0.06) * SR), int((s1 + 0.06) * SR)
    env[i0:i1] = 1.0
    env[i0 - r:i0] = np.maximum(env[i0 - r:i0], 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, r)))
    env[i1:i1 + r] = np.maximum(env[i1:i1 + r], 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, r)))
y = m * (1 - env) + (m + 0.5 * tail) * env
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', '2', '-ar', '44100', '-b:a', '256k', music_p],
               input=y.astype(np.float32).tobytes(), check=True)
print('music fill: spans', [(round(s0, 2), round(s1, 2)) for s0, s1 in bad])
