#!/usr/bin/env python3
"""EuroLeague new fouls (2026-12-05): ORIGINAL sound effects, synthesised here (numpy), E2A-owned. Shared helpers are a
copy of tactical/episodes/rimrule/_sfx-rimrule.py (that file is untouched). Writes public/sfx/newfouls/<name>.mp3.
No dribble / floor-bounce sounds (owner rule 2026-11-18), no cartoon punches, no whistles, no squeaks.
  python3 tactical/episodes/newfouls/_sfx-newfouls.py"""
import os, subprocess, tempfile, wave
import numpy as np

SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(D))), 'public', 'sfx', 'newfouls')
rng = np.random.default_rng(20261205)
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


def chime(notes, d=1.6, dec=0.55, step=0.11):
    t = t_(d)
    x = np.zeros_like(t)
    for i, f in enumerate(notes):
        tt = np.maximum(0, t - i * step)
        on = (t >= i * step).astype(float)
        x += on * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt) + 0.12 * np.sin(2 * np.pi * 3.01 * f * tt)) * env(tt, 0.003, dec)
    return x


def shimmer():
    t = t_(1.5)
    x = np.zeros_like(t)
    for k in range(26):
        t0 = 0.04 * k + rng.uniform(0, 0.02)
        f = 1400 * 2 ** (k / 14) * rng.uniform(0.98, 1.02)
        tt = np.maximum(0, t - t0)
        x += (t >= t0) * np.sin(2 * np.pi * f * tt) * env(tt, 0.002, 0.18) * (0.35 + 0.65 * k / 26)
    return x * 0.22 + sweep_noise(1.5, 600, 6000) * 0.5


def neg_hit():
    t = t_(1.8)
    f = 44 + 50 * np.exp(-t / 0.06)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.002, 0.55)
    buzz = (np.sign(np.sin(2 * np.pi * 116.5 * t)) * 0.5 + np.sin(2 * np.pi * 123.5 * t)) * env(t, 0.004, 0.32)
    return boom + lp(buzz, 1400) * 0.35 + hp(rng.standard_normal(len(t)), 2000) * env(t, 0.001, 0.025) * 0.4


def transition():
    return sweep_noise(0.6, 2600, 260) * 1.4




def strike():
    """the old label is struck out: a fast bright swipe + a dry tick"""
    return sweep_noise(0.32, 900, 7000) * 1.3 + np.pad(tick(), (int(0.2 * SR), 0))[:int(0.32 * SR)] * 0.7


def cat_a():
    """first category card: clean electronic accent (A4/E5), short"""
    return chime([440, 659], 0.9, 0.22, 0.05) * 0.8 + hp(rng.standard_normal(int(0.9 * SR)), 3000) * env(t_(0.9), 0.0005, 0.01) * 0.3


def cat_b():
    """second category card: same family, a tone lower and darker (red side)"""
    return chime([392, 523], 0.9, 0.24, 0.05) * 0.8 + lp(np.sin(2 * np.pi * 98 * t_(0.9)), 400) * env(t_(0.9), 0.003, 0.18) * 0.6


def dis_contact():
    """muted contact accent (hand on the jersey): soft cloth/slap transient, low-passed, no ring, no floor thump"""
    t = t_(0.5)
    slap = lp(hp(rng.standard_normal(len(t)), 500), 2600) * env(t, 0.0015, 0.035)
    body = np.sin(2 * np.pi * (170 + 60 * np.exp(-t / 0.02)) * t) * env(t, 0.002, 0.06) * 0.45
    return slap + body


def freeze():
    """controlled freeze-frame accent: a short downward air swish with a soft click"""
    return sweep_noise(0.4, 5000, 900) * 0.9 + np.pad(tick(), (0, int(0.15 * SR)))[:int(0.4 * SR)] * 0.25


def fla_contact():
    """deeper impact for the flagrant contact: dull hit + short sub-bass response, a touch of grit, no cartoon"""
    t = t_(1.4)
    f = 46 + 55 * np.exp(-t / 0.05)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.002, 0.42)
    hit = lp(hp(rng.standard_normal(len(t)), 300), 2200) * env(t, 0.0015, 0.05) * 0.9
    return sub + hit


def ft_chime():
    return chime([659, 880], 1.2, 0.35, 0.09) * 0.9


def gd_no():
    t = t_(0.5)
    return lp(np.sin(2 * np.pi * 220 * t) + 0.5 * np.sin(2 * np.pi * 233 * t), 1200) * env(t, 0.002, 0.09)


def gd_yes():
    t = t_(1.2)
    f = 58 + 60 * np.exp(-t / 0.04)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.002, 0.3) + hp(rng.standard_normal(len(t)), 2200) * env(t, 0.001, 0.02) * 0.5


def tick_hit():
    t = t_(0.6)
    f = 70 + 50 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.002, 0.16) * 0.8 + np.pad(tick(), (0, int(0.35 * SR)))[:len(t)] * 0.6


def dq_hit():
    return neg_hit()


FX = dict(hook_hit=hook_hit, strike=strike, cat_a=cat_a, cat_b=cat_b, dis_contact=dis_contact, freeze=freeze, fla_contact=fla_contact,
          whoosh=whoosh, rewind=rewind, ft_chime=ft_chime, gd_no=gd_no, gd_yes=gd_yes, tick_hit=tick_hit, dq_hit=dq_hit,
          transition=transition, shimmer=shimmer)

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
