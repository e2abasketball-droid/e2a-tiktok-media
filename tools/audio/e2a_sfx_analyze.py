#!/usr/bin/env python3
"""E2A SFX envelope analyser (Sound Design System v1). Measures what the owner asked to control on every effect:
attack, peak, decay/tail length, clean start/end (no clicks from cuts), DC offset, and a K-weighted short-term
loudness used to normalise sounds against each other and against the narrator.

  python3 tools/audio/e2a_sfx_analyze.py FILE [FILE...]      -> table + JSON lines
Also imported by e2a_sfx_library.py, e2a_sound_events.py and e2a_audio_gate.py (one measurement, one truth).
Note: these are signal measurements, not perceptual listening; a person still listens before delivery.
"""
import json
import subprocess
import sys

import numpy as np


def load(path, sr=48000, ch=2):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', str(ch), '-ar', str(sr), '-f', 'f32le', '-'],
                       capture_output=True, check=True).stdout
    x = np.frombuffer(b, dtype=np.float32).copy()
    return x.reshape(-1, ch).T


def k_weight(x, sr):
    """Approximate ITU-R BS.1770 K-weighting in the frequency domain: high-pass ~60 Hz (RLB) + +4 dB shelf above ~1.7 kHz."""
    X = np.fft.rfft(x)
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / sr), 1.0)
    hp = 1 / np.sqrt(1 + (60.0 / f) ** 4)
    sh = 1 + (10 ** (4 / 20) - 1) / (1 + (1700.0 / f) ** 2)
    return np.fft.irfft(X * hp * sh, len(x))


def k_loud_max(st, sr, win=0.1):
    """Loudest 100 ms (K-weighted, channels summed as power) in dB. Short SFX are compared by their loudest moment."""
    if st.ndim == 1:
        st = st[None]
    p = sum(k_weight(c, sr) ** 2 for c in st)
    w = max(1, int(win * sr))
    if len(p) < w:
        return 10 * np.log10(np.mean(p) * len(p) / w + 1e-12)
    c = np.cumsum(np.r_[0, p])
    m = (c[w:] - c[:-w]) / w
    return float(10 * np.log10(np.max(m) + 1e-12))


def analyse_array(st, sr=48000):
    if st.ndim == 1:
        st = st[None]
    mono = np.max(np.abs(st), axis=0)
    pk = float(np.max(mono) + 1e-12)
    h = max(1, int(0.001 * sr))
    n = len(mono) // h
    env = np.array([np.sqrt(np.mean(np.mean(st[:, i * h:(i + 1) * h] ** 2, axis=0))) for i in range(n)]) + 1e-12
    edb = 20 * np.log10(env / env.max())
    ipk = int(np.argmax(edb))
    a3 = int(np.argmax(edb >= -3))
    after = np.where(edb[ipk:] <= -40)[0]
    tail40 = float(after[0]) if len(after) else float(n - ipk)
    last = st[:, -max(1, int(0.002 * sr)):]
    return {
        'duration_s': round(st.shape[1] / sr, 3),
        'peak_db': round(20 * np.log10(pk), 2),
        'k_loud_db': round(k_loud_max(st, sr), 2),
        'attack_ms': round(float(a3), 1),
        'peak_at_s': round(ipk / 1000, 3),
        'tail_to_m40_ms': round(tail40, 0),
        'end_level_db': round(float(20 * np.log10(np.sqrt(np.mean(last ** 2)) + 1e-12) - 20 * np.log10(pk)), 1),
        'starts_at_zero': bool(np.max(np.abs(st[:, 0])) < 1e-3),
        'ends_at_zero': bool(np.max(np.abs(st[:, -1])) < 1e-3),
        'dc_offset': round(float(np.max(np.abs(st.mean(axis=1)))), 5),
        'max_step': round(float(np.max(np.abs(np.diff(st, axis=1)))), 4),
    }


def analyse_file(path, sr=48000):
    return analyse_array(load(path, sr), sr)


if __name__ == '__main__':
    for p in sys.argv[1:]:
        m = analyse_file(p)
        print(json.dumps({'file': p, **m}))
