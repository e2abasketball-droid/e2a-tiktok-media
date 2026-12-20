#!/usr/bin/env python3
"""E2AL-004 V6 final mix = the V5 master audio, sample for sample up to 444.95 s (everything before the new principles
intro is unchanged: no regression risk on the V5 fixes at 1:28 / 2:27 / 5:00 / 7:13), then the V6 tail from the full
pipeline (_audio.sh: _voice.py with the V6 take + splice_edge_fix + gate, same music generator re-run for the new
length, voice-dynamics --preserve, -14 LUFS, limiter -2 dB). 100 ms equal-power crossfade inside a digital-silence pause
of the voice (music only), tail gain-matched to V5 by least squares on 420-444 s (g = 0.99267), V5 AAC decode offset 48
samples. AAC 216k mono, source trimmed so the decoded length equals the timeline (lag 0 verified).

  python3 learn/episodes/E2AL-004/_v6_mix.py V5.m4a NEW_PIPELINE_mix.final.wav OUT.m4a     (from template/)
"""
import subprocess, sys
import numpy as np

SR, LAG, G, T0, XF = 48000, 48, 0.99267, 444.95, 0.1


def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, dtype=np.float32)


def enc(x, out):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'aac', '-b:a', '216k', out],
                   input=x.astype(np.float32).tobytes(), check=True)
    return load(out)


def main(v5, new, out):
    a, b = load(v5), load(new)
    i0, n = int(T0 * SR), int(XF * SR)
    tail = b[i0 - LAG:] * G
    r = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
    y = np.concatenate([a[:i0], a[i0:i0 + n] * (1 - r) + tail[:n] * r, tail[n:]])[:len(b)]
    ex = len(enc(y, out)) - len(y)
    d = enc(y[:len(y) - ex], out)
    print('samples', len(y), 'decoded', len(d), 'peak', float(np.abs(y).max()))


if __name__ == '__main__':
    main(*sys.argv[1:4])
