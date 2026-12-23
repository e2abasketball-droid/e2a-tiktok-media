#!/usr/bin/env python3
"""E2A SOUND DESIGN LIBRARY v1 (2026-12-10): builds every library sound from scratch with numpy.

No samples, no third-party recordings, no AI service, no credits: E2A owns every file (same policy as
music/make_sfx.py and tools/audio/horns_minimal_bed.py). Deterministic (fixed seeds), so the library can be rebuilt
bit-for-bit and edited by changing parameters here, never by hand-editing audio.

Design principles (owner brief "SOUND DESIGN SYSTEM V1", standard: docs/e2a-video-memory/E2A_SOUND_DESIGN_STANDARD.md)
  - sporty, cinematic, premium; never meme, cartoon, video-game, sci-fi or glitch
  - NO ball-bounce, NO sneaker squeak, NO crowd, NO explosion (owner rules 2026-11-18 and 2026-12-10)
  - every sound gets the envelope its job needs: impacts keep an instant attack, whooshes fade in, risers build to a
    defined resolution point, tails are controlled; every file starts and ends at true zero (no clicks from cuts)
  - low end below 120 Hz is mono (safe on phones, no phase smear); width only in the air band

  python3 tools/audio/e2a_sfx_library.py [--out template/public/sfx/e2a] [--only NAME]
Writes <out>/<NN_category>/<name>.flac (48 kHz, 24-bit, stereo), <out>/library.json (catalogue + measured stats)
and <out>/LIBRARY.md. Measured stats come from tools/audio/e2a_sfx_analyze.py (same numbers the gate uses).
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

SR = 48000
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2a_sfx_analyze import analyse_array  # noqa: E402

# ----------------------------------------------------------------------------- DSP helpers


def t_axis(dur):
    return np.arange(int(round(dur * SR))) / SR


def rng(seed):
    return np.random.default_rng(seed)


def stft_paint(dur, mask_fn, seed, n=2048, hop=256):
    """White noise shaped by a time-varying spectral mask: mask_fn(t_seconds, freqs) -> gain array.
    Used for whooshes, air, risers and shutter noise (smooth, alias-free sweeps without IIR loops)."""
    N = int(round(dur * SR)) + n
    x = rng(seed).standard_normal(N)
    win = np.hanning(n)
    out = np.zeros(N)
    norm = np.zeros(N)
    f = np.fft.rfftfreq(n, 1 / SR)
    for i in range(0, N - n, hop):
        X = np.fft.rfft(x[i:i + n] * win)
        g = mask_fn((i + n / 2) / SR, f)
        y = np.fft.irfft(X * g, n) * win
        out[i:i + n] += y
        norm[i:i + n] += win ** 2
    out = out / np.maximum(norm, 1e-3)
    return out[n // 2:n // 2 + int(round(dur * SR))]


def band(f, lo, hi, slope=2.0):
    """Smooth band-pass gain (Butterworth-like magnitude)."""
    f = np.maximum(f, 1.0)
    return 1 / np.sqrt(1 + (lo / f) ** (2 * slope)) / np.sqrt(1 + (f / hi) ** (2 * slope))


def fft_filter(x, fn):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * fn(f), len(x))


def sine_glide(dur, f0, f1, curve=3.0, phase=0.0):
    t = t_axis(dur)
    k = np.exp(-curve * t / max(dur, 1e-6))
    k = (k - k[-1]) / (k[0] - k[-1] + 1e-12)
    f = f1 + (f0 - f1) * k
    return np.sin(phase + 2 * np.pi * np.cumsum(f) / SR)


def exp_env(dur, tau, attack=0.0005):
    t = t_axis(dur)
    e = np.exp(-t / tau)
    na = max(1, int(attack * SR))
    e[:na] *= np.linspace(0, 1, na)
    return e


def lin_fade(x, fin=0.0, fout=0.0, shape_out='cos'):
    y = x.copy()
    ni, no = int(fin * SR), int(fout * SR)
    if ni > 1:
        y[:ni] *= np.sin(np.linspace(0, np.pi / 2, ni)) ** 2
    if no > 1:
        r = np.linspace(0, 1, no)
        g = np.cos(r * np.pi / 2) ** 2 if shape_out == 'cos' else (1 - r)
        y[-no:] *= g
    return y


def reverb_ir(dur, rt60, seed, bright=6000):
    """Short exponentially decaying noise IR (room/plate-like), low-passed so the tail is never hissy."""
    t = t_axis(dur)
    ir = rng(seed).standard_normal(len(t)) * np.exp(-6.91 * t / rt60)
    ir = fft_filter(ir, lambda f: band(f, 120, bright, 1.5))
    return ir / (np.sqrt(np.sum(ir ** 2)) + 1e-9)


def convolve(x, ir):
    n = len(x) + len(ir) - 1
    m = 1 << (n - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[:n]
    return y


def soft_sat(x, drive=1.5):
    return np.tanh(drive * x) / np.tanh(drive)


def to_stereo(mid, side=None, width=0.0):
    if side is None:
        return np.stack([mid, mid])
    return np.stack([mid + width * side, mid - width * side])


def pad_to(x, n):
    return np.pad(x, (0, max(0, n - len(x))))[:n]


def finish(st, fade_in=0.0005, fade_out=0.02, peak_db=-1.0):
    """Every file: DC removed, micro fade-in (keeps the transient: 0.5 ms), category fade-out, true zero at both ends,
    peak-normalised. The fade-out length is the sound's own release, chosen per sound (never a blanket long fade)."""
    st = st - st.mean(axis=1, keepdims=True)
    st = np.stack([lin_fade(c, fade_in, fade_out) for c in st])
    st[:, 0] = 0.0
    st[:, -1] = 0.0
    pk = np.max(np.abs(st)) + 1e-12
    return st / pk * 10 ** (peak_db / 20)


def trim_tail(st, floor_db=-66.0, keep=0.03):
    """Cut digital silence after the audible tail (with a short guard), then the caller's fade makes the end clean."""
    e = np.max(np.abs(st), axis=0)
    thr = 10 ** (floor_db / 20) * (np.max(e) + 1e-12)
    idx = np.where(e > thr)[0]
    end = min(st.shape[1], (idx[-1] if len(idx) else st.shape[1]) + int(keep * SR))
    return st[:, :end]


# ----------------------------------------------------------------------------- sound recipes
# Each recipe returns a stereo float array (2, n). Names are stable ids used by episode event files.


def impact_sub(dur=0.9, f0=92, f1=44, tau=0.26, click=0.35, body=0.5, sat=1.8, seed=1, room=0.12):
    """Cinematic sub impact (the E2A answer to the 'Vine Boom' idea, without the meme timbre): pitch-dropping sine
    with saturation for phone-speaker harmonics, a 2-4 kHz transient so the hit reads on small speakers, a short
    low-mid body and a dark, short room. Instant attack (transient preserved), exponential decay, tail <= dur."""
    t = t_axis(dur)
    sub = sine_glide(dur, f0, f1, curve=4.0) * exp_env(dur, tau, 0.0004)
    sub = soft_sat(sub * 1.2, sat)                       # harmonics at 2f/3f: audible on phones
    bod = fft_filter(rng(seed).standard_normal(len(t)), lambda f: band(f, 90, 420, 2)) * exp_env(dur, 0.06, 0.0003)
    clk = fft_filter(rng(seed + 1).standard_normal(len(t)), lambda f: band(f, 1800, 5200, 2)) * exp_env(dur, 0.006, 0.0002)
    mono = sub + body * bod / (np.max(np.abs(bod)) + 1e-9) * 0.5 + click * clk / (np.max(np.abs(clk)) + 1e-9) * 0.6
    wet = convolve(mono, reverb_ir(0.6, 0.45, seed + 2, bright=2500))[:len(t)]
    wet = fft_filter(wet, lambda f: band(f, 150, 3000, 1.5))  # no reverb in the sub: stays tight and mono
    side = fft_filter(wet, lambda f: band(f, 300, 3000, 1.5))
    st = to_stereo(mono + room * wet * 3, side * room * 2, 1.0)
    return st


def impact_soft(dur=0.42, seed=11):
    """Soft screen / contact impact: low pulse + muffled body, no pitched ring between 150-250 Hz (so it can never be
    mistaken for a ball bounce) and no high transient. For the moment a screen lands, under the voice."""
    t = t_axis(dur)
    pulse = sine_glide(dur, 70, 52, 3.0) * exp_env(dur, 0.09, 0.002)
    bod = fft_filter(rng(seed).standard_normal(len(t)), lambda f: band(f, 60, 300, 2.5)) * exp_env(dur, 0.045, 0.003)
    mono = soft_sat(pulse, 1.3) + 0.35 * bod / (np.max(np.abs(bod)) + 1e-9)
    return to_stereo(mono)


def impact_reveal(dur=1.5, seed=21):
    """Final-reveal impact: sub hit + low tom-like body + controlled dark air tail (1.2 s), fades to zero."""
    hit = impact_sub(dur, 84, 42, 0.32, click=0.25, body=0.6, seed=seed, room=0.16)
    air = stft_paint(dur, lambda tt, f: band(f, 400, 3200, 1.5) * np.exp(-tt / 0.35) * min(1, tt / 0.01), seed + 5)
    side = stft_paint(dur, lambda tt, f: band(f, 400, 3200, 1.5) * np.exp(-tt / 0.35) * min(1, tt / 0.01), seed + 6)
    a = air / (np.max(np.abs(air)) + 1e-9) * 0.12
    s = side / (np.max(np.abs(side)) + 1e-9) * 0.12
    return hit + np.stack([a + s, a - s])


def click(dur=0.045, fc=3600, q_lo=2400, q_hi=6500, tau=0.0045, seed=31, tone=0.0, tone_f=2400, body=0.0):
    """Precision UI click: a 1-3 ms filtered noise tick (+ optional tiny tonal component, no 'cartoon' pitch)."""
    t = t_axis(dur)
    n = fft_filter(rng(seed).standard_normal(len(t)), lambda f: band(f, q_lo, q_hi, 2.5)) * exp_env(dur, tau, 0.0002)
    n = n / (np.max(np.abs(n)) + 1e-9)
    if tone:
        n = n + tone * np.sin(2 * np.pi * tone_f * t) * exp_env(dur, tau * 1.6, 0.0003)
    if body:
        n = n + body * np.sin(2 * np.pi * 900 * t) * exp_env(dur, 0.004, 0.0003)
    return to_stereo(n)


def click_double(gap=0.038, seed=35):
    a = click(0.045, seed=seed)
    b = click(0.045, q_lo=2000, q_hi=5200, seed=seed + 1) * 0.8
    n = int((gap + 0.05) * SR)
    out = np.zeros((2, n))
    out[:, :a.shape[1]] += a
    o = int(gap * SR)
    out[:, o:o + b.shape[1]] += b[:, :n - o]
    return out


def whoosh(dur, f_lo0, f_lo1, f_hi0, f_hi1, peak_pos=0.62, width=0.5, seed=41, sub=0.0, sub_f=(60, 45), air=0.0):
    """Swept band-pass noise whoosh. The band moves (f_lo0->f_lo1, f_hi0->f_hi1), the amplitude rises to peak_pos
    (fraction of dur, i.e. the moment the graphic arrives) and falls quickly after. Decorrelated sides give width."""
    def mask(tt, f, ph=0.0):
        p = tt / dur
        lo = f_lo0 + (f_lo1 - f_lo0) * p
        hi = f_hi0 + (f_hi1 - f_hi0) * p
        if p < peak_pos:
            a = (p / peak_pos) ** 2.2
        else:
            a = np.exp(-((p - peak_pos) / (1 - peak_pos)) * 4.0)
        return band(f, lo, hi, 2.0) * a
    m = stft_paint(dur, mask, seed)
    s = stft_paint(dur, mask, seed + 100)
    m /= np.max(np.abs(m)) + 1e-9
    s /= np.max(np.abs(s)) + 1e-9
    mono = m
    if sub:
        t = t_axis(dur)
        pk = peak_pos * dur
        env = np.where(t < pk, (t / pk) ** 2, np.exp(-(t - pk) / 0.12))
        mono = mono + sub * sine_glide(dur, sub_f[0], sub_f[1], 2.0) * env
    if air:
        a = stft_paint(dur, lambda tt, f: band(f, 6000, 14000, 2) * np.sin(np.pi * min(1, tt / dur)) ** 2, seed + 7)
        mono = mono + air * a / (np.max(np.abs(a)) + 1e-9)
    return to_stereo(mono, s, width)


def riser(dur, f0=300, f1=2600, tone=0.35, tone_f=(110, 220), shimmer=0.25, seed=61, curve=2.4, width=0.5):
    """Anticipation riser that RESOLVES at its last sample: noise band climbs f0->f1 while amplitude grows with an
    exponential-like curve; a quiet tonal layer glides one octave; a shimmer layer adds air near the end.
    Anchor rule: place by its END on the reveal frame (event anchor 'end'). Release = 25 ms (it hands off to the
    reveal, it does not fade away), so the resolution is exact and click-free."""
    def mask(tt, f):
        p = min(1.0, tt / dur)
        c = f0 * (f1 / f0) ** p
        return band(f, c * 0.45, c * 1.8, 2.0) * (p ** curve)
    m = stft_paint(dur, mask, seed)
    s = stft_paint(dur, mask, seed + 100)
    m /= np.max(np.abs(m)) + 1e-9
    s /= np.max(np.abs(s)) + 1e-9
    t = t_axis(dur)
    p = t / dur
    ton = np.zeros_like(t)
    if tone:
        f = tone_f[0] * (tone_f[1] / tone_f[0]) ** p
        ph = 2 * np.pi * np.cumsum(f) / SR
        ton = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * p ** (curve * 0.8) * tone
    sh = np.zeros_like(t)
    if shimmer:
        sh = stft_paint(dur, lambda tt, f: band(f, 5000, 12000, 2) * min(1, tt / dur) ** 4, seed + 9)
        sh = sh / (np.max(np.abs(sh)) + 1e-9) * shimmer
    return to_stereo(m + ton + sh, s + 0.6 * sh, width)


def shutter(seed=71, gap=0.032, soft=False):
    """Camera shutter: two short mechanical 'clacks' (open/close) 25-40 ms apart, each a filtered noise burst with a
    tiny resonance, then nothing. No flash 'zap', no wind-on motor. ~0.12 s total."""
    n = int(0.14 * SR)
    out = np.zeros(n)
    for k, (o, lo, hi, g) in enumerate([(0.0, 1800, 7500, 1.0), (gap, 1200, 6000, 0.75)]):
        d = 0.05
        t = t_axis(d)
        b = fft_filter(rng(seed + k).standard_normal(len(t)), lambda f: band(f, lo * (0.7 if soft else 1), hi * (0.7 if soft else 1), 2.5))
        b = b * exp_env(d, 0.006 if not soft else 0.009, 0.0002)
        res = np.sin(2 * np.pi * (2900 if k == 0 else 2300) * t) * exp_env(d, 0.004, 0.0002) * 0.3
        b = (b / (np.max(np.abs(b)) + 1e-9) + res) * g
        i = int(o * SR)
        out[i:i + len(b)] += b[:n - i]
    side = fft_filter(out, lambda f: band(f, 3000, 9000, 2)) * 0.3
    return to_stereo(out, side, 1.0)


def reveal_air(dur=1.1, seed=81, low=0.5):
    """Reveal: a soft low swell that blooms into a bright-but-dark air tail; no hit. For space/blind-spot reveals."""
    t = t_axis(dur)
    pk = 0.18
    env = np.where(t < pk, (t / pk) ** 1.5, np.exp(-(t - pk) / 0.32))
    m = stft_paint(dur, lambda tt, f: band(f, 500, 4500, 1.5) * (min(1, tt / pk) ** 1.5 if tt < pk else np.exp(-(tt - pk) / 0.32)), seed)
    s = stft_paint(dur, lambda tt, f: band(f, 500, 4500, 1.5) * (min(1, tt / pk) ** 1.5 if tt < pk else np.exp(-(tt - pk) / 0.32)), seed + 1)
    m /= np.max(np.abs(m)) + 1e-9
    s /= np.max(np.abs(s)) + 1e-9
    lowp = sine_glide(dur, 62, 50, 2) * env * low
    return to_stereo(0.7 * m + lowp, 0.7 * s, 0.8)


def reveal_bloom(dur=0.9, seed=85):
    """Reveal with a defined arrival: tiny transient + muted major-third tone pair (A2+C#3, felt not heard) + air."""
    t = t_axis(dur)
    tones = (np.sin(2 * np.pi * 110 * t) + 0.5 * np.sin(2 * np.pi * 138.6 * t) + 0.25 * np.sin(2 * np.pi * 220 * t))
    tones = tones * exp_env(dur, 0.28, 0.006)
    air = reveal_air(dur, seed, low=0.0)
    clk = click(dur, q_lo=1500, q_hi=4500, tau=0.004, seed=seed + 3)[0] * 0.35
    return air * 0.8 + to_stereo(0.55 * tones + clk)


def transition_swell(dur=0.7, seed=91, peak=0.7):
    """Subtle transition: low-passed noise swell (300-1500 Hz) that peaks at the cut, then 120 ms release."""
    def mask(tt, f):
        p = tt / dur
        a = (p / peak) ** 2 if p < peak else np.exp(-(p - peak) / (1 - peak) * 3)
        return band(f, 250, 1500, 2) * a
    m = stft_paint(dur, mask, seed)
    s = stft_paint(dur, mask, seed + 1)
    return to_stereo(m / (np.max(np.abs(m)) + 1e-9), s / (np.max(np.abs(s)) + 1e-9), 0.6)


def accent_tone(f0, dur=0.42, seed=101, bright=0.25, tau=0.12):
    """Tactical decision accent: muted mallet-like tone (fundamental + soft inharmonic partial), percussive, short.
    Two pitches give two clearly different 'option' accents without melody or game-show feel."""
    t = t_axis(dur)
    x = np.sin(2 * np.pi * f0 * t) * exp_env(dur, tau, 0.002)
    x += bright * np.sin(2 * np.pi * f0 * 2.76 * t) * exp_env(dur, tau / 3.5, 0.001)
    x += 0.3 * np.sin(2 * np.pi * f0 / 2 * t) * exp_env(dur, tau * 1.3, 0.003)
    k = click(dur, q_lo=2000, q_hi=6000, tau=0.002, seed=seed)[0] * 0.15
    wet = convolve(x, reverb_ir(0.5, 0.35, seed, 4000))[:len(t)] * 0.6
    return to_stereo(x + k + wet * 0.5, wet * 0.5, 1.0)


def accent_threat(dur=0.38, seed=111):
    """Threat accent: short low muted pulse pair (heartbeat-like but faster, 90 ms apart), dark, under the voice."""
    n = int(dur * SR)
    out = np.zeros(n)
    for o, g in [(0.0, 1.0), (0.09, 0.7)]:
        p = impact_soft(0.25, seed + int(o * 100))[0] * g
        i = int(o * SR)
        out[i:i + len(p)] += p[:n - i]
    return to_stereo(out)


def resolve_hit(dur=1.3, root=55.0, seed=121, chord=(1, 1.5, 2, 2.5), tail=0.45):
    """Musical resolution: downbeat sub hit + soft power-chord pad (root, fifth, octave, major third) that decays.
    Root A (55 Hz) by default; pass root to match a track key. Neutral, triumphant-but-brief."""
    t = t_axis(dur)
    hit = impact_sub(dur, 80, 50, 0.22, click=0.2, body=0.4, seed=seed, room=0.1)
    pad = sum(np.sin(2 * np.pi * root * 2 * r * t + i) / (1 + i * 0.6) for i, r in enumerate(chord))
    pad = fft_filter(soft_sat(pad * 0.5, 1.3), lambda f: band(f, 80, 3500, 1.5)) * exp_env(dur, tail, 0.012)
    side = fft_filter(pad, lambda f: band(f, 300, 3500, 1.5))
    return hit * 0.8 + to_stereo(0.45 * pad / (np.max(np.abs(pad)) + 1e-9), 0.2 * side / (np.max(np.abs(side)) + 1e-9), 1.0)


def resolve_sting(dur=1.6, seed=131):
    """Final sting: reverse-swell (0.35 s) into resolve_hit; for the last reveal / end card, never mid-video."""
    pre = 0.35
    sw = transition_swell(pre, seed, peak=0.98) * 0.6
    sw = np.stack([lin_fade(c, 0.0, 0.006) for c in sw])   # 6 ms hand-off: no discontinuity at the join
    hit = resolve_hit(dur - pre, seed=seed + 1)
    return np.concatenate([sw, hit], axis=1)


def net_swish(dur=0.42, seed=141, f_hi=6200.0, f_lo=2600.0, tau=0.062, snap=0.34):
    """The ball through a nylon net: soft-edged noise that opens at once and falls in pitch while the cords run past the ball, then the net whips back once (`snap`). No ring, no low end, no
    transient: it must never read as a bounce."""
    def mask(t, f):
        u = min(1.0, t / 0.2)
        c = f_hi * (f_lo / f_hi) ** u
        run = min(1.0, t / 0.022) * np.exp(-max(0.0, t - 0.03) / tau)
        whip = snap * np.exp(-0.5 * ((t - 0.185) / 0.026) ** 2)
        return band(f, 0.55 * c, 1.7 * c, 1.6) * (run + whip)
    a, b = stft_paint(dur, mask, seed, 1024, 96), stft_paint(dur, mask, seed + 1, 1024, 96)
    t = t_axis(dur)[:len(a)]
    cords = 1 + 0.35 * np.sin(2 * np.pi * (74 - 60 * t) * t)                       # the cords pass one after the other, slower and slower
    return to_stereo(soft_sat(a * cords, 1.2), b * cords, 0.45)


# ----------------------------------------------------------------------------- catalogue

CATS = {
    '01_impacts': 'IMPACTS', '02_clicks': 'CLICKS', '03_quick_whooshes': 'QUICK WHOOSHES', '04_deep_whooshes': 'DEEP WHOOSHES',
    '05_risers': 'RISERS', '06_shutters': 'CAMERA SHUTTERS', '07_reveals': 'REVEALS', '08_subtle_transitions': 'SUBTLE TRANSITIONS',
    '09_decision_accents': 'TACTICAL DECISION ACCENTS', '10_musical_resolutions': 'MUSICAL RESOLUTIONS', '11_court': 'COURT',
}

# (id, category, builder, fade_out_s, peak_db, intensity 1-5, character, use, avoid, anchor, rel_db_vs_voice, voice_mode)
LIB = [
    ('impact_hook_sub_a', '01_impacts', lambda: impact_sub(), 0.08, -1.0, 5,
     'Cinematic sub hit, pitch drop 92->44 Hz, saturated harmonics for phones, 2-4 kHz transient, dark short room; ~0.9 s.',
     'First word of an aggressive hook (STOP...), big tactical error reveal. Max 1-2 per reel.',
     'Every cut; over a stressed consonant if it masks it; meme timing; more than 2 per reel.', 'onset', -2.0, 'feature'),
    ('impact_hook_sub_b', '01_impacts', lambda: impact_sub(0.62, 100, 50, 0.17, click=0.45, body=0.45, seed=3, room=0.08), 0.06, -1.0, 4,
     'Tighter, shorter sub hit (0.6 s), more transient; leaves room for the next word sooner.',
     'Hook first word when the second word follows fast; first graphic reveal of the hook.',
     'Same as A; do not stack with A.', 'onset', -3.0, 'feature'),
    ('impact_soft_screen', '01_impacts', lambda: impact_soft(), 0.06, -1.0, 2,
     'Soft low pulse + muffled body, no ring, no transient; ~0.4 s.',
     'Moment a screen/pin lands, a defender is sealed. Under the voice.',
     'Rhythmic use (would read as dribbling); on every contact.', 'onset', -12.0, 'under'),
    ('impact_reveal_tail', '01_impacts', lambda: impact_reveal(), 0.25, -1.0, 4,
     'Sub hit + dark air tail 1.2 s that fades to zero.',
     'Final reveal / payoff when the narration has a breath after it.',
     'Mid-sentence; before another event within 1.2 s.', 'onset', -4.0, 'feature'),
    ('click_precise_a', '02_clicks', lambda: click(), 0.004, -1.0, 1,
     'Neutral modern tick, 2.4-6.5 kHz noise, ~4 ms decay.',
     'Player highlight, number pop, label on, selecting an option.',
     'On a stressed word of the narrator; trains of clicks; childish UI.', 'onset', -20.0, 'under'),
    ('click_soft_b', '02_clicks', lambda: click(0.05, q_lo=1300, q_hi=3800, tau=0.006, seed=33, body=0.3), 0.005, -1.0, 1,
     'Rounder, darker tick (1.3-3.8 kHz) with a tiny body.',
     'Defensive map cells, coverage labels (version C "tech" maps).',
     'Same as A.', 'onset', -20.0, 'under'),
    ('click_double_select', '02_clicks', lambda: click_double(), 0.004, -1.0, 2,
     'Two ticks 38 ms apart (select/confirm).',
     'Choosing one option; locking a decision card.',
     'More than twice per reel.', 'onset', -19.0, 'under'),
    ('click_tag_on', '02_clicks', lambda: click(0.06, q_lo=2600, q_hi=7000, tau=0.004, seed=37, tone=0.18, tone_f=1760), 0.006, -1.0, 1,
     'Tick with a very short, quiet 1.76 kHz glint (not a melody).',
     'Threat tag / screener tag appearing.',
     'Repeated tags in a row (use one).', 'onset', -21.0, 'under'),
    ('whoosh_quick_a', '03_quick_whooshes', lambda: whoosh(0.32, 700, 2200, 2500, 7000, 0.62, 0.5, 41), 0.04, -1.0, 2,
     'Upward band sweep, peaks at 62 % (0.2 s) then falls fast; airy, light.',
     'Arrow/trajectory reveal, title entry; place its PEAK on the frame the graphic lands.',
     'One per arrow; three graphics within 1 s get ONE whoosh.', 'peak', -14.0, 'under'),
    ('whoosh_quick_b', '03_quick_whooshes', lambda: whoosh(0.26, 2400, 800, 7000, 2600, 0.5, 0.6, 43), 0.03, -1.0, 2,
     'Downward sweep, shorter (0.26 s).',
     'Graphic exits, map slides away, change of focus.',
     'Same as A.', 'peak', -15.0, 'under'),
    ('whoosh_quick_air', '03_quick_whooshes', lambda: whoosh(0.42, 1500, 3000, 6000, 11000, 0.7, 0.7, 45), 0.05, -1.0, 1,
     'Very light high air pass (0.42 s).',
     'Small label slides; version C tech overlays.',
     'Under a sibilant-heavy phrase.', 'peak', -18.0, 'under'),
    ('whoosh_deep_a', '04_deep_whooshes', lambda: whoosh(0.95, 180, 600, 900, 2600, 0.68, 0.5, 51, sub=0.55, sub_f=(70, 46)), 0.12, -1.0, 3,
     'Low wide pass with sub swell under it, peaks at 68 % (0.65 s), 0.95 s.',
     'Perspective change, defence transformation, cut back to the decision moment.',
     'Simple cuts; more than 2 per reel.', 'peak', -9.0, 'under'),
    ('whoosh_deep_rewind', '04_deep_whooshes', lambda: whoosh(0.7, 2500, 250, 7000, 900, 0.85, 0.5, 53, sub=0.4, sub_f=(45, 75)), 0.04, -1.0, 3,
     'Falling sweep that lands (peak at 85 %) with a rising sub: "back to that moment".',
     'Match-cut back to the decision for the SECOND READ (short, no long rewind).',
     'Long rewinds; using it for forward transitions.', 'peak', -9.0, 'under'),
    ('whoosh_deep_b', '04_deep_whooshes', lambda: whoosh(1.2, 120, 450, 700, 2000, 0.6, 0.55, 55, sub=0.6, sub_f=(60, 40), air=0.15), 0.18, -1.0, 3,
     'Longer, darker space reveal pass with air layer (1.2 s).',
     'Revealing empty space / blind spot (version C).',
     'Busy narration passages.', 'peak', -10.0, 'under'),
    ('riser_short_1s', '05_risers', lambda: riser(1.0, 400, 3000, 0.3, (147, 294), 0.2, 61, 2.2), 0.025, -1.0, 2,
     'Short build (1.0 s), resolves at last sample.',
     'Just before a pass reveal / open shooter when the setup is quick.',
     'Without a visual reward at its end.', 'end', -13.0, 'under'),
    ('riser_2s', '05_risers', lambda: riser(2.0, 300, 2800, 0.35, (110, 220), 0.25, 63, 2.4), 0.025, -1.0, 3,
     'Standard build (2.0 s): noise band + octave tone glide + shimmer; resolves at last sample.',
     'Screen setting up -> skip pass -> free shooter. End exactly on the reveal frame.',
     'More than 1-2 per reel; under dense explanation.', 'end', -12.0, 'under'),
    ('riser_3s_subtle', '05_risers', lambda: riser(3.0, 250, 2200, 0.25, (98, 196), 0.15, 65, 3.0, 0.4), 0.03, -1.0, 2,
     'Long but very subtle (3 s, mostly in the last second).',
     'Version C progressive build before the advantage reveal.',
     'Short scenes; hooks.', 'end', -15.0, 'under'),
    ('shutter_a', '06_shutters', lambda: shutter(), 0.01, -1.0, 2,
     'Two mechanical clacks 32 ms apart, ~0.1 s, no flash zap.',
     'Tactical freeze-frame / decision freeze ("we are analysing this instant").',
     'Every freeze; white flashes; photo-slideshow rhythm.', 'onset', -15.0, 'under'),
    ('shutter_soft_b', '06_shutters', lambda: shutter(73, 0.026, True), 0.01, -1.0, 1,
     'Darker, softer shutter.',
     'Second freeze in the same reel; comparison of two responses.',
     'Same as A.', 'onset', -17.0, 'under'),
    ('reveal_air', '07_reveals', lambda: reveal_air(), 0.2, -1.0, 2,
     'Low swell blooming into a dark air tail, no hit (1.1 s).',
     'Space / blind spot / open lane appears.',
     'Overlapping a riser resolution (use one).', 'onset', -12.0, 'under'),
    ('reveal_bloom', '07_reveals', lambda: reveal_bloom(), 0.15, -1.0, 3,
     'Tiny transient + muted A/C# tone pair + air (0.9 s).',
     'Clean reveal of the inside option / the answer.',
     'With music in a clashing key at high level (tones are quiet; check).', 'onset', -12.0, 'under'),
    ('transition_soft_swell', '08_subtle_transitions', lambda: transition_swell(), 0.12, -1.0, 1,
     'Low-mid noise swell peaking at the cut (0.7 s).',
     'Coverage transitions, camera moves that need glue but not drama.',
     'Every camera move.', 'peak', -18.0, 'under'),
    ('transition_air_pass', '08_subtle_transitions', lambda: whoosh(0.55, 900, 1600, 3500, 6000, 0.55, 0.8, 95), 0.08, -1.0, 1,
     'Very quiet wide air pass (0.55 s).',
     'Version C map-to-court transitions.',
     'Loud contexts.', 'peak', -20.0, 'under'),
    ('accent_option_1', '09_decision_accents', lambda: accent_tone(220.0, seed=101), 0.06, -1.0, 2,
     'Muted mallet tone A3 (220 Hz), short.',
     'Option 1 / Read 1 appears (pair with accent_option_2).',
     'Melodic sequences; more than once per option.', 'onset', -16.0, 'under'),
    ('accent_option_2', '09_decision_accents', lambda: accent_tone(293.7, seed=103), 0.06, -1.0, 2,
     'Muted mallet tone D4 (294 Hz), short: clearly a different option.',
     'Option 2 / Read 2 appears.',
     'Same as option 1.', 'onset', -16.0, 'under'),
    ('accent_threat', '09_decision_accents', lambda: accent_threat(), 0.05, -1.0, 2,
     'Two low muted pulses 90 ms apart, dark.',
     'Identifying the threat / defender in trouble.',
     'Repetition (reads as heartbeat cliche).', 'onset', -12.0, 'under'),
    ('accent_inside_clean', '09_decision_accents', lambda: accent_tone(146.8, 0.6, 107, 0.15, 0.2), 0.08, -1.0, 2,
     'Clean low tone D3 with soft body (0.6 s).',
     'Version C: the inside alternative is discovered.',
     'Same as options.', 'onset', -14.0, 'under'),
    ('resolve_hit_a', '10_musical_resolutions', lambda: resolve_hit(), 0.25, -1.0, 4,
     'Downbeat sub hit + A power-chord pad decaying (1.3 s).',
     'Payoff (made shot/score) when music is in A or neutral; finish of a read.',
     'Clashing music key (use root parameter / B variant), more than 2 per reel.', 'onset', -8.0, 'under'),
    ('resolve_hit_d', '10_musical_resolutions', lambda: resolve_hit(root=73.42, seed=123), 0.25, -1.0, 4,
     'Same as A rooted on D.',
     'Payoff over D-based beds.',
     'Same as A.', 'onset', -8.0, 'under'),
    ('resolve_sting_final', '10_musical_resolutions', lambda: resolve_sting(), 0.3, -1.0, 4,
     'Swell into resolve hit (1.6 s).',
     'Last reveal or end card only.',
     'Mid-video.', 'onset', -7.0, 'under'),
    ('net_swish_a', '11_court', lambda: net_swish(), 0.08, -1.0, 2,
     'Ball through the net: soft noise falling from 6 to 2.6 kHz, one whip of the net after 0.18 s; 0.4 s.',
     'The frame in which the drawn ball falls through the ring. Under the voice.',
     'Baskets that are not on the screen; together with a resolve hit at full level.', 'onset', -17.0, 'under'),
    ('net_swish_b', '11_court', lambda: net_swish(0.36, 151, 7200.0, 3100.0, 0.05, 0.22), 0.07, -1.0, 1,
     'Shorter and lighter net (0.36 s).',
     'Second and third basket of a montage.',
     'Same as A.', 'onset', -19.0, 'under'),
]


def write_flac(st, path):
    x = np.clip(st, -1, 1)
    raw = (x.T * (2 ** 23 - 1)).astype('<i4').tobytes()
    p = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                        '-af', 'volume=256', '-sample_fmt', 's32', '-c:a', 'flac', '-bits_per_raw_sample', '24', path],
                       input=raw)
    if p.returncode:
        raise SystemExit('ffmpeg failed for ' + path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='template/public/sfx/e2a')
    ap.add_argument('--only', default='', help='ids with a comma between them; the other files stay as they are')
    ap.add_argument('--merge', action='store_true', help='with --only: write these entries into the library.json that is there')
    a = ap.parse_args()
    only = set(filter(None, a.only.split(',')))
    cat = {'library': 'E2A Sound Design Library', 'version': '1.0', 'date': '2026-12-10', 'sample_rate': SR,
           'builder': 'tools/audio/e2a_sfx_library.py', 'categories': CATS,
           'licence': 'Synthesised in this repository with numpy (no samples, no third-party audio, no AI service). '
                      'Owned by E2A; commercial use OK; matches config/asset_licences.json "sfx/*".',
           'banned': ['ball bounce / dribble', 'sneaker squeak', 'crowd', 'explosion', 'game / cartoon UI', 'glitch'],
           'sounds': []}
    for (sid, c, fn, fout, pk, inten, ch, use, avoid, anchor, rel, vmode) in LIB:
        if only and sid not in only:
            continue
        st = fn()
        st = trim_tail(st)
        st = finish(st, fade_out=fout, peak_db=pk)
        os.makedirs(os.path.join(a.out, c), exist_ok=True)
        rel_path = f'{c}/{sid}.flac'
        write_flac(st, os.path.join(a.out, rel_path))
        m = analyse_array(st, SR)
        cat['sounds'].append({
            'id': sid, 'category': c, 'category_name': CATS[c], 'file': rel_path, 'duration_s': m['duration_s'],
            'intensity': inten, 'character': ch, 'use': use, 'avoid': avoid,
            'licence': 'E2A-owned, synthesised (tools/audio/e2a_sfx_library.py)',
            'default_anchor': anchor, 'default_rel_db_vs_voice': rel, 'default_voice_mode': vmode,
            'release_s': fout, 'measured': m,
            'variants': [x[0] for x in LIB if x[1] == c and x[0] != sid],
        })
        print(f"{sid:24s} {m['duration_s']:5.2f}s peak {m['peak_db']:6.1f} kload {m['k_loud_db']:6.1f} attack {m['attack_ms']:6.1f} ms "
              f"tail-40 {m['tail_to_m40_ms']:6.0f} ms  start0 {m['starts_at_zero']} end0 {m['ends_at_zero']}")
    lib = os.path.join(a.out, 'library.json')
    if a.only and a.merge:
        with open(lib) as f:
            old = json.load(f)
        old['categories'] = CATS
        old['sounds'] = [x for x in old['sounds'] if x['id'] not in only] + cat['sounds']
        with open(lib, 'w') as f:
            json.dump(old, f, indent=1)
    if not a.only:
        with open(lib, 'w') as f:
            json.dump(cat, f, indent=1)
        write_md(cat, os.path.join(a.out, 'LIBRARY.md'))


def write_md(cat, path):
    L = [f"# {cat['library']} v{cat['version']} ({cat['date']})", '',
         'Generated by `tools/audio/e2a_sfx_library.py` (do not edit audio by hand). Licence: ' + cat['licence'], '',
         'Levels: `rel dB` = default level of the sound\'s loudest 100 ms (K-weighted) relative to the narrator\'s median '
         'speech loudness. The event engine sets the gain per file from the measured loudness, so files are normalised '
         'against each other automatically.', '',
         '| Category | id | Dur s | Int. | Anchor | rel dB | Voice mode | Character | Use | Avoid |', '|---|---|---|---|---|---|---|---|---|---|']
    for s in cat['sounds']:
        L.append(f"| {s['category_name']} | `{s['id']}` | {s['duration_s']:.2f} | {s['intensity']} | {s['default_anchor']} | "
                 f"{s['default_rel_db_vs_voice']} | {s['default_voice_mode']} | {s['character']} | {s['use']} | {s['avoid']} |")
    L += ['', 'Measured envelope (attack to -3 dB of peak, time from peak to -40 dB, start/end at zero) is in `library.json`.']
    open(path, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
