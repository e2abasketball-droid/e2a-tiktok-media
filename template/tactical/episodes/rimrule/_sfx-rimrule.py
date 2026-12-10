#!/usr/bin/env python3
"""EuroLeague vs NBA rim rule (2026-12-04): ORIGINAL sound effects, synthesised here (numpy), E2A-owned.
Writes public/sfx/rimrule/<name>.mp3 (new folder: the shared public/sfx files are untouched).
No dribble / floor-bounce sounds (owner rule 2026-11-18). 'touch' is a soft fingertip tap, high-passed, no floor thump.
  python3 tactical/episodes/rimrule/_sfx-rimrule.py"""
import os, subprocess, tempfile, wave
import numpy as np

SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(D))), 'public', 'sfx', 'rimrule')
rng = np.random.default_rng(20261204)
t_ = lambda d: np.arange(int(SR * d)) / SR


def env(t, a, d):
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def hp(x, fc):
    return x - lp(x, fc)


def sweep_noise(d, f0, f1, rev=False):
    t = t_(d)
    n = rng.standard_normal(len(t))
    # moving band: two one-pole filters with a time-varying cutoff, computed in blocks
    out = np.zeros_like(n)
    B = 480
    for k in range(0, len(n), B):
        u = k / len(n)
        fc = f0 * (f1 / f0) ** u
        out[k:k + B] = hp(lp(n[k:k + B], fc * 1.6), fc * 0.5)
    shape = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    if rev:
        shape = (t / d) ** 2.2 * np.exp(-np.maximum(0, t - d * 0.92) / 0.02)
    return out * shape


def rim_ting():
    t = t_(1.4)
    parts = [(1180, 1.0, 0.5), (1912, 0.55, 0.35), (2747, 0.35, 0.22), (3830, 0.2, 0.12), (620, 0.35, 0.3)]
    x = sum(g * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * env(t, 0.001, dd) for f, g, dd in parts)
    click = hp(rng.standard_normal(len(t)), 2500) * env(t, 0.0005, 0.006) * 0.6
    return x + click


def hook_hit():
    t = t_(1.6)
    f = 52 + 70 * np.exp(-t / 0.05)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.002, 0.45)
    snap = hp(rng.standard_normal(len(t)), 1800) * env(t, 0.0008, 0.03) * 0.5
    tail = lp(rng.standard_normal(len(t)), 900) * env(t, 0.01, 0.5) * 0.25
    return boom + snap + tail


def tick():
    t = t_(0.25)
    return np.sin(2 * np.pi * 2400 * t) * env(t, 0.0005, 0.018) + 0.4 * np.sin(2 * np.pi * 1200 * t) * env(t, 0.0005, 0.03)


def whoosh():
    return sweep_noise(0.7, 300, 3200) * 1.6


def rewind():
    t = t_(0.55)
    x = sweep_noise(0.55, 3500, 400, rev=False)
    wob = 1 + 0.4 * np.sin(2 * np.pi * 18 * t)
    return x * wob * 1.4


def touch():
    t = t_(0.3)
    tap = hp(rng.standard_normal(len(t)), 1400) * env(t, 0.0008, 0.022)
    body = np.sin(2 * np.pi * 330 * t) * env(t, 0.001, 0.03) * 0.25
    return (tap + body) * 0.8


def chime(notes, d=1.6, dec=0.55, step=0.11):
    t = t_(d)
    x = np.zeros_like(t)
    for i, f in enumerate(notes):
        tt = np.maximum(0, t - i * step)
        on = (t >= i * step).astype(float)
        x += on * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt) + 0.12 * np.sin(2 * np.pi * 3.01 * f * tt)) * env(tt, 0.003, dec)
    return x


def confirm():
    return chime([784, 1175], 1.6, 0.5)            # G5 -> D6, bright, positive


def shimmer():
    t = t_(1.5)
    x = np.zeros_like(t)
    for k in range(26):
        t0 = 0.04 * k + rng.uniform(0, 0.02)
        f = 1400 * 2 ** (k / 14) * rng.uniform(0.98, 1.02)
        tt = np.maximum(0, t - t0)
        x += (t >= t0) * np.sin(2 * np.pi * f * tt) * env(tt, 0.002, 0.18) * (0.35 + 0.65 * k / 26)
    return x * 0.22 + sweep_noise(1.5, 600, 6000) * 0.5


def alarm_low():
    t = t_(1.0)
    x = np.sin(2 * np.pi * 98 * t) + 0.5 * np.sin(2 * np.pi * 103.5 * t)
    return x * env(t, 0.03, 0.4) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t))


def neg_hit():
    t = t_(1.8)
    f = 44 + 50 * np.exp(-t / 0.06)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.002, 0.55)
    buzz = (np.sign(np.sin(2 * np.pi * 116.5 * t)) * 0.5 + np.sin(2 * np.pi * 123.5 * t)) * env(t, 0.004, 0.32)
    return boom + lp(buzz, 1400) * 0.35 + hp(rng.standard_normal(len(t)), 2000) * env(t, 0.001, 0.025) * 0.4


def transition():
    return sweep_noise(0.6, 2600, 260) * 1.4


def split_hit():
    t = t_(1.3)
    f = 60 + 60 * np.exp(-t / 0.04)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.002, 0.35) + hp(rng.standard_normal(len(t)), 2200) * env(t, 0.001, 0.02) * 0.5 \
        + chime([523, 466], 1.3, 0.4, 0.0) * 0.18


FX = dict(rim_ting=rim_ting, hook_hit=hook_hit, tick=tick, whoosh=whoosh, rewind=rewind, touch=touch, confirm=confirm,
          shimmer=shimmer, alarm_low=alarm_low, neg_hit=neg_hit, transition=transition, split_hit=split_hit)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, fn in FX.items():
        x = fn()
        fade = np.minimum(1, (len(x) - np.arange(len(x))) / (0.03 * SR))
        x = x * fade
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.7               # -3 dBFS peak; per-cue volume set in the edit
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
            w = wave.open(f.name, 'wb')
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((x * 32767).astype('<i2').tobytes())
            w.close()
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f.name, '-ac', '2', '-b:a', '160k', os.path.join(OUT, name + '.mp3')], check=True)
            os.unlink(f.name)
        print(name, round(len(x) / SR, 2), 's')
