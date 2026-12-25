#!/usr/bin/env python3
"""E2AL-044 V3 voice fix, 0 credits: script line 31 said "Behind the trap, four defend three." (wrong: behind the trap the
offense has 4 v 3, so THREE defend FOUR; the on-screen chip already says "4 v 3 BEHIND THE TRAP").

The same ONE Nathaniel take is re-used, no generation: two words are swapped for words the narrator says elsewhere in it.
  "four"   (fitted 160.512-160.930) <- "Three" of line 10 "Three defenders talk." (61.622-62.030, cut in the d-closure)
  "three." (fitted 161.340-161.880) <- "four:"  of line 29 "Option four:"            (150.705-151.200, falling end)
Cut points are envelope minima (5 ms RMS) in the fitted voice; 6 ms equal-power crossfades; the patched region is padded
with the take's own near-silence so it keeps its exact length: nothing after 161.88 s moves (timeline, cuts, music unchanged).

Run AFTER _voice.py (from template/):  python3 learn/episodes/E2AL-044/_patch31.py
 -> rewrites public/e2al044/voice.wav and the two words in e2al044.fit.words.json (idempotent: checks the words first).
"""
import json, os, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
WAV = os.path.join(T, 'public/e2al044/voice.wav')
FIT = os.path.join(D, 'e2al044.fit.words.json')
# (dest_start, dest_end, src_start, src_end) in fitted-voice seconds
SWAPS = [(160.512, 160.930, 61.622, 62.030), (161.340, 161.880, 150.705, 151.200)]
XF = 0.006


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def main():
    words = json.load(open(FIT))
    l31 = [w for w in words if w['line'] == 31]
    if [w['text'] for w in l31[3:6]] == ['three', 'defend', 'four.']:
        print('already patched'); return
    assert [w['text'] for w in l31[3:6]] == ['four', 'defend', 'three.'], [w['text'] for w in l31[:6]]
    x = load(WAV)
    src = x.copy()
    n = int(XF * SR)
    fade_in = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
    for ds, de, ss, se in SWAPS:
        a, b = int(ds * SR), int(de * SR)
        seg = src[int(ss * SR) - n:int(se * SR) + n].copy()
        L = b - a
        body = seg[n:-n]
        if len(body) > L:
            body = body[:L]
        # pad with the take's own near-silence (the gap after the dest region) so length stays L
        pad = src[int(161.90 * SR):int(161.90 * SR) + (L - len(body))]
        out = x.copy()
        new = np.concatenate([body, pad])
        # crossfade in at a, out at b
        new[:n] = out[a:a + n] * (1 - fade_in) + new[:n] * fade_in
        if len(pad):  # short fade from the borrowed word into the padding
            k = min(n, len(pad))
            new[len(body) - k:len(body)] *= (1 - fade_in[:k])
        new[-n:] = new[-n:] * (1 - fade_in) + out[b - n:b] * fade_in
        x[a:b] = new
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', WAV],
                   input=x.astype(np.float32).tobytes(), check=True)
    # words: three (61.622+...) mapped to dest times
    l31[3]['text'], l31[3]['start'], l31[3]['end'] = 'three', 160.642, 160.93
    l31[5]['text'], l31[5]['start'], l31[5]['end'] = 'four.', 161.48, 161.84
    json.dump(words, open(FIT, 'w'))
    print('patched line 31: three defend four.')


if __name__ == '__main__':
    main()
