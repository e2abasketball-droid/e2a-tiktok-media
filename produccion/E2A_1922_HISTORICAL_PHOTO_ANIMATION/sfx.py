"""Original, fully synthetic sound design (no samples, no music, no voice, no ball/crowd/whistle).
python3 sfx.py out.wav [duration]
  0.0-1.3  paper handling texture (sparse filtered grains)
  1.8-4.0  soft whoosh following the camera acceleration + gentle low swell, released at 4.0
  4.0-4.7  near silence (room tone only) for the still photograph
  4.7-end  airy 'living photo' texture + warm low tone, fading to silence at the end
"""
import sys, wave
import numpy as np

SR = 48000
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 7.0
n = int(SR * DUR)
t = np.arange(n) / SR
rng = np.random.default_rng(1922)




def fft_band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    w = np.clip((f - lo * 0.7) / (lo * 0.3 + 1e-9), 0, 1) * np.clip((hi * 1.3 - f) / (hi * 0.3), 0, 1)
    return np.fft.irfft(X * w, len(x))


def env(t0, a, s, r, t1):
    e = np.zeros(n)
    e += np.clip((t - t0) / a, 0, 1)
    e *= np.where(t < t1 - r, 1.0, np.clip((t1 - t) / r, 0, 1))
    return e ** s


def smooth(x):
    return x * x * (3 - 2 * x)


L = np.zeros(n); R = np.zeros(n)

# room tone (very low, whole clip)
room = fft_band(rng.normal(0, 1, n), 40, 260)
room /= np.abs(room).max()
room_env = smooth(np.clip(t / 0.4, 0, 1)) * smooth(np.clip((DUR - t) / 0.5, 0, 1))
L += 0.05 * room * room_env; R += 0.05 * np.roll(room, 731) * room_env

# paper handling: sparse grains of band-limited noise
paper = np.zeros(n)
for _ in range(70):
    c = rng.uniform(0.05, 1.25); d = rng.uniform(0.004, 0.03); amp = rng.uniform(0.2, 1.0) * np.exp(-((c - 0.45) / 0.5) ** 2)
    i0 = int(c * SR); m = int(d * SR)
    if i0 + m >= n:
        continue
    g = rng.normal(0, 1, m) * np.hanning(m) * amp
    paper[i0:i0 + m] += g
paper = fft_band(paper, 1500, 7500)
paper /= np.abs(paper).max() + 1e-9
pan = 0.35
L += 0.22 * paper * (1 - pan * 0.5); R += 0.22 * paper * (1 + pan * 0.5) * 0.9

# whoosh: noise through a time-varying band (computed in short overlapping blocks)
wn = rng.normal(0, 1, n)
wh = np.zeros(n); blk = 2048; hop = 512; win = np.hanning(blk)
for s in range(0, n - blk, hop):
    tc = (s + blk / 2) / SR
    p = np.clip((tc - 1.4) / 2.2, 0, 1)
    fc = 250 * (1 + 7 * p ** 2)
    seg = fft_band(wn[s:s + blk] * win, fc * 0.6, fc * 1.8)
    wh[s:s + blk] += seg * win
wh /= np.abs(wh).max() + 1e-9
wenv = np.exp(-((t - 2.6) / 0.65) ** 2) * np.where(t < 3.85, 1.0, np.clip(1 - (t - 3.85) / 0.15, 0, 1))
L += 0.30 * wh * wenv; R += 0.30 * np.roll(wh, 240) * wenv

# swell: soft low pad (A2/E3/A3), slow attack, released at the stillness point
pad = sum(a * np.sin(2 * np.pi * f * t + ph) for f, a, ph in [(110, 1.0, 0), (164.8, 0.55, 1.1), (220.4, 0.35, 2.3), (110.3, 0.5, 0.4)])
penv = smooth(np.clip((t - 2.0) / 1.8, 0, 1)) * np.clip(1 - (t - 3.85) / 0.25, 0, 1)
L += 0.09 * pad * penv; R += 0.09 * pad * penv

# living photo texture: airy band noise + very soft warm tone, in from 4.7, out by the end
air = fft_band(rng.normal(0, 1, n), 3000, 9000); air /= np.abs(air).max()
aenv = smooth(np.clip((t - 4.7) / 0.9, 0, 1)) * smooth(np.clip((DUR - t) / 0.9, 0, 1))
tone = np.sin(2 * np.pi * 146.8 * t) * 0.6 + np.sin(2 * np.pi * 220 * t + 0.7) * 0.3
L += (0.06 * air + 0.05 * tone) * aenv; R += (0.06 * np.roll(air, 977) + 0.05 * tone) * aenv

out = np.stack([L, R], 1)
out /= np.abs(out).max() + 1e-9
out *= 0.5
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
    pcm = (np.clip(out, -1, 1) * (2 ** 23 - 1)).astype(np.int32)
    b = np.zeros((pcm.size, 3), np.uint8); flat = pcm.reshape(-1)
    b[:, 0] = flat & 255; b[:, 1] = (flat >> 8) & 255; b[:, 2] = (flat >> 16) & 255
    w.writeframes(b.tobytes())
print("wrote", sys.argv[1])
