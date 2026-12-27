#!/usr/bin/env python3
"""Make a library music track longer by repeating one stretch of it (no new generation, no credits).

    python3 tools/audio/music_extend.py music/cinematic/cine-09.mp3 /tmp/cine-09x.mp3   # 45 s -> ~53 s

The cinematic library tracks are 30-45 s; a hybrid reel can run past 50 s. The script searches a splice point t1 (24-38 s) and a jump
back L (7-11 s) where the 2.5 s of spectrum after t1 and after t1-L match best, then crossfades 80 ms. Prints the match score
(> 0.75 = seamless in practice) and the new length. Used first for the Virtus-Madrid SLOB reel (27 Dec 2026).
"""
import subprocess
import sys

import numpy as np

SR = 44100


def load(p):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()


def main():
    src, out = sys.argv[1], sys.argv[2]
    x = load(src)
    m = x.mean(1)
    n, h = 2048, 512
    fr = np.lib.stride_tricks.sliding_window_view(m, n)[::h] * np.hanning(n)
    S = np.log1p(np.abs(np.fft.rfft(fr, axis=1)))[:, :300]
    S = S - S.mean(1, keepdims=True)
    S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9
    fps = SR / h
    W = int(2.5 * fps)
    best = None
    for t1 in np.arange(24, 38, 0.02):
        for L in np.arange(7, 11, 0.02):
            i1, i2 = int(t1 * fps), int((t1 - L) * fps)
            c = (S[i1:i1 + W] * S[i2:i2 + W]).sum(1).mean()
            if best is None or c > best[0]:
                best = (c, t1, L)
    c, t1, L = best
    a, b, xf = int(t1 * SR), int((t1 - L) * SR), int(0.08 * SR)
    head, tail = x[:a + xf].copy(), x[b:].copy()
    r = np.linspace(0, 1, xf)[:, None]
    head[-xf:] = head[-xf:] * (1 - r) + tail[:xf] * r
    y = np.concatenate([head, tail[xf:]])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '256k', out],
                   input=y.astype(np.float32).tobytes(), check=True)
    print(f'match {c:.3f} splice {t1:.2f} s back {L:.2f} s -> {len(y) / SR:.2f} s')


if __name__ == '__main__':
    main()
