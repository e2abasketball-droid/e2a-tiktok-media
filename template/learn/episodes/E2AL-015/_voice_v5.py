#!/usr/bin/env python3
"""E2AL-015 V5 voice fix (owner 28 Dec 2026, "5:22 audio artifact on 'goes'").

Cause (measured): in the 20 Dec patch take (patch-v3.mp3, 28.44-28.81 s) the voiced "z" of "goes" is cut off by the TTS
(-18.6 dB -> -60 dB in 20 ms) and followed by 80 ms of near-digital silence (-87 dB) before "baseline": an audible hole
inside the phrase. It is in the generated take itself, not in our splice (voice.wav 321.69-321.79 s = the same profile).

Fix: ONE new Nathaniel take of the whole line 45 (eleven_v4, same tag, no voice settings, 83 cr, flow H7u10uXGUtPO0BrPVLLt,
gen I6S7irQ1arFYKlfKnaKJ, public/e2al015/patch-v5.mp3; NEVER regenerate). Only its first sentence "The drive goes
baseline." is used: cut inside measured silences of the new take (before "The", after the tail of "baseline"), placed
into the 2.4 s pause before it and the 0.3 s pause after it, so nothing after 322.72 s moves. Level matched by RMS of the
voiced frames. Runs after _voice_v3.py (rewrites public/e2al015/voice.wav and the 4 words in e2al015.fit.words.json).

  python3 learn/episodes/E2AL-015/_voice_v5.py   (from template/)
"""
import json, os, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
VOICE = os.path.join(T, 'public/e2al015/voice.wav')
TAKE = os.path.join(T, 'public/e2al015/patch-v5.mp3')
WORDS = os.path.join(D, 'e2al015.fit.words.json')
OLD = (320.60, 322.715)        # voice.wav span replaced: inside the silence before "The" .. inside the silence before "The corner"
CUT = (0.04, 1.90)             # new take: measured silences (-82 dB / -70 dB) around "The drive goes baseline."
AT = 320.645                   # where t=0 of the new take lands: "The" starts 0.2 s earlier than in V3, nothing later moves
NEW_WORDS = [('The', 0.08, 0.16), ('drive', 0.36, 0.56), ('goes', 0.64, 0.88), ('baseline.', 0.96, 1.72)]  # TTS alignment of the take


def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).copy()


def voiced_rms(x):
    w = int(0.02 * SR)
    f = np.array([np.sqrt(np.mean(x[i:i + w] ** 2)) for i in range(0, len(x) - w, w)])
    f = f[f > 10 ** (-35 / 20)]
    return float(np.sqrt(np.mean(f ** 2)))


def main():
    v = load(VOICE)
    t = load(TAKE)
    a, b = int(OLD[0] * SR), int(OLD[1] * SR)
    old = v[a:b].copy()
    seg = t[int(CUT[0] * SR):int(CUT[1] * SR)].copy()
    g = voiced_rms(old) / voiced_rms(seg)
    seg *= g
    f = int(0.005 * SR)
    seg[:f] *= np.linspace(0, 1, f)
    seg[-2 * f:] *= np.linspace(1, 0, 2 * f)
    edge = max(np.abs(v[a - 240:a + 240]).max(), np.abs(v[b - 240:b + 240]).max())
    assert 20 * np.log10(edge + 1e-9) < -50, 'cut not inside a silence'
    v[a:b] = 0.0
    s = int((AT + CUT[0]) * SR)
    assert a <= s and s + len(seg) <= b, 'new phrase does not fit the span'
    v[s:s + len(seg)] = seg
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', VOICE],
                   input=v.astype(np.float32).tobytes(), check=True)
    w = json.load(open(WORDS))
    i = next(k for k in range(len(w) - 3) if [x['text'] for x in w[k:k + 4]] == [n for n, _, _ in NEW_WORDS] and w[k]['line'] == 45)
    for k, (n, s0, e0) in enumerate(NEW_WORDS):
        w[i + k]['start'], w[i + k]['end'] = round(AT + s0, 3), round(AT + e0, 3)
    json.dump(w, open(WORDS, 'w'))
    print(f'V5 line 45 sentence 1 replaced: gain {20 * np.log10(g):+.1f} dB, words {i}-{i + 3}, phrase {AT + CUT[0]:.3f}-{AT + CUT[1]:.3f} s')


if __name__ == '__main__':
    main()
