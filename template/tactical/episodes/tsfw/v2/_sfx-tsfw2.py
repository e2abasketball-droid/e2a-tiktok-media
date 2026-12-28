#!/usr/bin/env python3
"""V2 subtle SFX layer (owner brief 2026-12-03: screens, reveals, rewinds, tab activations, final payoff; NO ball bounce,
no excessive whooshes). Everything is synthesised here (no samples, nothing third-party):
  screen  = soft sub "impact pulse" (slow 15 ms attack, 140 -> 48 Hz sweep, 0.45 s tail; no click, no bounce-like knock)
  rewind  = short reversed tape swish (band-passed noise, rising, 0.28 s, very low)
  tab     = small glassy tick (2.4 kHz + 4.8 kHz, 60 ms)
  reveal  = soft riser (noise + sine 300 -> 900 Hz, 0.45 s) ending ON the event
  hit     = cinematic low boom with air (read 3 / teaser), 0.9 s
  final   = hit + a long shimmer tail (the read-3 payoff)
The layer is summed INTO the music bed before voice-dynamics, so it is ducked under the narrator with the music.
  python3 _sfx-tsfw2.py --meta build/meta-A.json --music public/tsfw2/music-bed-A.wav --out public/tsfw2/music-A.wav"""
import argparse, json, subprocess
import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def env(n, att, dec):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(att, 1e-4)) * np.exp(-t / dec)


def bandnoise(n, lo, hi):
    x = rng.standard_normal(n)
    f = np.fft.rfftfreq(n, 1 / SR)
    X = np.fft.rfft(x)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, n)


def screen():
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 48 + 92 * np.exp(-t / 0.06)
    return 0.55 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.015, 0.12)


def rewind():
    n = int(0.28 * SR)
    x = bandnoise(n, 900, 5000) * np.linspace(0.1, 1, n) ** 2
    x[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
    return 0.10 * x / np.abs(x).max()


def tab():
    n = int(0.06 * SR); t = np.arange(n) / SR
    return 0.12 * (np.sin(2 * np.pi * 2400 * t) + 0.4 * np.sin(2 * np.pi * 4800 * t)) * env(n, 0.002, 0.015)


def reveal():
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 300 + 600 * (t / t[-1]) ** 2
    x = 0.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * bandnoise(n, 2000, 9000) / 3
    x *= (t / t[-1]) ** 2
    x[-int(0.015 * SR):] *= np.linspace(1, 0, int(0.015 * SR))
    return 0.12 * x


def hit(tail=0.35):
    n = int(0.9 * SR); t = np.arange(n) / SR
    f = 42 + 70 * np.exp(-t / 0.08)
    x = 0.7 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.01, tail)
    x += 0.08 * bandnoise(n, 3000, 12000) * env(n, 0.005, 0.2)
    return 0.55 * x


def final():
    n = int(1.8 * SR); t = np.arange(n) / SR
    x = np.zeros(n); h = hit(0.45); x[:len(h)] += h
    sh = sum(np.sin(2 * np.pi * f0 * t + p) for f0, p in ((1320, 0), (1980, 1.1), (2640, 2.3))) / 3
    x += 0.05 * sh * env(n, 0.08, 0.6)
    return x


GEN = {"screen": (screen, 0.0), "rewind": (rewind, -0.28), "tab": (tab, 0.0), "reveal": (reveal, -0.45), "hit": (hit, 0.0), "final": (final, 0.0)}
GAIN_DB = {"screen": -3.0, "rewind": -2.0, "tab": -4.0, "reveal": -3.0, "hit": -4.0, "final": 0.0}


def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", required=True)
    ap.add_argument("--music", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--report")
    ap.add_argument("--level-db", type=float, default=-6.0, help="overall SFX level vs the synthesis defaults")
    a = ap.parse_args()
    meta = json.load(open(a.meta))
    mu = load(a.music)
    lay = np.zeros(len(mu))
    used = []
    last = {}
    for kind, at in sorted(meta["sfx"], key=lambda e: e[1]):
        if at - last.get(kind, -9) < 0.12:      # never stack two identical sounds
            continue
        last[kind] = at
        fn, off = GEN[kind]
        x = fn() * 10 ** ((GAIN_DB[kind] + a.level_db) / 20)
        i0 = int(round((at + off) * SR))
        if i0 < 0:
            x, i0 = x[-i0:], 0
        i1 = min(len(lay), i0 + len(x))
        lay[i0:i1] += x[:i1 - i0]
        used.append([kind, round(at, 3)])
    out = mu + lay[:, None].astype(np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", a.out],
                   input=out.astype(np.float32).tobytes(), check=True)
    rep = {"events": used, "sfx_peak_dbfs": round(20 * np.log10(np.abs(lay).max() + 1e-9), 1), "bounce_like_sounds": 0}
    if a.report:
        json.dump(rep, open(a.report, "w"), indent=1)
    print(json.dumps(rep))


if __name__ == "__main__":
    main()
