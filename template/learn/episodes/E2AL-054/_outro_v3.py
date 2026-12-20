#!/usr/bin/env python3
"""E2AL-054 V3 outro (owner 20 Dec): the closing "E2A Learn. More than a game." of THE E2AL-001 TAKE replaces this
take's reading (054 left a ~0.22 s gap between "E2A" and "Learn"). No new voice: the audio is the 001 take's own
last line (v3-splice line 44, orig 250.768-253.6 s; the same audio as the E2AL-001 master's end card), level-matched.
It starts 0.175 s after the outro card appears (exactly the offset the line has in the E2AL-001 master: card 301.695,
voice 301.870, measured by waveform correlation), so it lands with the logo, "E2A LEARN" and "MORE THAN A GAME" reveals. Run after _voice.py:

  python3 learn/episodes/E2AL-054/_voice.py && python3 learn/episodes/E2AL-054/_outro_v3.py     (from template/)
"""
import json, os, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
VOICE = os.path.join(T, 'public/e2al054/voice.wav')
SRC = os.path.join(T, 'public/e2al001/take-raw.mp3')
SRC_A, SRC_B = 250.62, 253.45          # 001 take: silence before "E2A" (onset 250.70) .. after "game." (end 253.30)
SRC_ON = 250.70
OUTRO = json.load(open(os.path.join(D, 'e2al054.meta.json')))['cuts']['outro']   # card start (unchanged)
OFFSET = 0.175                          # 001 master: voice onset - card start (waveform-correlated vs the V7 master: 301.870 - 301.695)
OLD_FROM = 352.75                       # 054 fitted voice: digital silence after "gambling." (its own "E2A" onset 353.18)
# 001 word timings (take seconds, from the measured envelope: 0.38 s silence between the two sentences)
W001 = [('E2A', 250.70, 251.16), ('Learn.', 251.20, 251.92), ('More', 252.32, 252.52), ('than', 252.54, 252.66),
        ('a', 252.70, 252.76), ('game.', 252.78, 253.30)]


def load(p, ss=None, to=None):
    a = ['ffmpeg', '-v', 'error'] + (['-ss', str(ss), '-to', str(to)] if ss is not None else []) + ['-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, dtype=np.float32).copy()


def rms_voiced(x):
    h = SR // 50
    e = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x) - h, h)])
    v = e[e > 10 ** (-35 / 20)]
    return float(np.sqrt(np.mean(v ** 2)))


def main():
    y = load(VOICE)
    old = y[int(OLD_FROM * SR):].copy()
    seg = load(SRC, SRC_A, SRC_B)
    g = rms_voiced(old) / rms_voiced(seg)
    seg *= g
    f = int(0.005 * SR)
    seg[:f] *= np.linspace(0, 1, f)
    seg[-f:] *= np.linspace(1, 0, f)
    at = OUTRO + OFFSET - (SRC_ON - SRC_A)
    assert at >= OLD_FROM - 1e-6, (at, OLD_FROM)
    y[int(OLD_FROM * SR):] = 0.0
    i = int(round(at * SR))
    y[i:i + len(seg)] = seg[:len(y) - i]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', VOICE],
                   input=y.astype(np.float32).tobytes(), check=True)
    fp = os.path.join(D, 'e2al054.fit.words.json')
    fit = json.load(open(fp))
    sh = at - SRC_A
    for k, (w, s, e) in enumerate(W001):
        fit[-6 + k].update({'start': round(s + sh, 3), 'end': round(e + sh, 3)})
        assert fit[-6 + k]['text'] == w, (fit[-6 + k]['text'], w)
    json.dump(fit, open(fp, 'w'))
    print(f"outro line from E2AL-001 at {at + SRC_ON - SRC_A:.3f} s (card {OUTRO}), gain {20 * np.log10(g):+.1f} dB, "
          f"ends {at + 253.30 - SRC_A:.3f} s, voice {len(y) / SR:.3f} s")


if __name__ == '__main__':
    main()
