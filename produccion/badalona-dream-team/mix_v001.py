# E2A Badalona Dream Team V001 — audio mix (48 kHz stereo). Voice first, music ducked, few SFX.
import numpy as np, subprocess, json, os, sys
SR = 48000; END = 59.9; N = int(END * SR)
OUT = '/tmp/bdl/audio'; os.makedirs(OUT, exist_ok=True)
NARR0 = 9.95; MARC0 = 51.82; MUSIC0 = 4.6
SFXL = '/home/user/e2a-tiktok-media/template/public/sfx/e2a'

def load(path, af=None, ss=None, t=None, ch=1):
    cmd = ['ffmpeg', '-v', 'error']
    if ss is not None: cmd += ['-ss', f'{ss:.3f}']
    if t is not None: cmd += ['-t', f'{t:.3f}']
    cmd += ['-i', path]
    if af: cmd += ['-af', af]
    cmd += ['-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']
    a = np.frombuffer(subprocess.check_output(cmd), np.float32)
    return a.reshape(-1, ch) if ch > 1 else a

def place(buf, sig, t0):
    i = int(round(t0 * SR)); j = min(len(buf), i + len(sig))
    if j > i: buf[i:j] += sig[:j - i]

def fade(sig, fi=0.0, fo=0.0):
    s = sig.copy(); n = len(s)
    if fi: k = int(fi * SR); s[:k] *= np.linspace(0, 1, k) if s.ndim == 1 else np.linspace(0, 1, k)[:, None]
    if fo: k = int(fo * SR); s[n - k:] *= np.linspace(1, 0, k) if s.ndim == 1 else np.linspace(1, 0, k)[:, None]
    return s

REAL_CHAIN = 'highpass=f=90,afftdn=nr=10:nf=-40,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-22dB:ratio=2:attack=10:release=150'
NARR_CHAIN = 'highpass=f=85,equalizer=f=300:t=q:w=1:g=-2,equalizer=f=2800:t=q:w=1.4:g=3,equalizer=f=7000:t=q:w=1:g=-1.5,deesser=i=0.45,acompressor=threshold=-18dB:ratio=1.6:attack=8:release=140'

# --- real dialogue (single location, single ambience bed: A then B) ---
dial = np.zeros(N, np.float32)
A = load('/tmp/bdl/wav/IMG_1103.wav', REAL_CHAIN, ss=2.90, t=3.50)        # edit 0.00-3.50
B = load('/tmp/bdl/wav/IMG_1113.wav', REAL_CHAIN, ss=3.71 + 3.38, t=6.95)  # edit 3.38-10.33
place(dial, fade(A, 0.03, 0.12), 0.0)
place(dial, fade(B, 0.12, 0.35), 3.38)
M = load('/tmp/bdl/wav/IMG_1124.wav', REAL_CHAIN, ss=0.88, t=5.95 - 0.88)  # edit 52.70-57.77 (mute 'No.' + dribble after)
place(dial, fade(M, 0.15, 0.18), 52.70)

def lufs_gain(sig, target):
    p = '/tmp/bdl/audio/_tmp.wav'
    a = sig if sig.ndim == 1 else sig
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1' if a.ndim == 1 else '2', '-i', '-', p], input=a.astype(np.float32).tobytes())
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float([l for l in o.splitlines() if 'I:' in l][-1].split()[1])
    return 10 ** ((target - I) / 20), I

# --- narration ---
narr = np.zeros(N, np.float32)
nv = load('/tmp/bdl/voice/nathaniel_raw.mp3', NARR_CHAIN)
place(narr, fade(nv, 0.01, 0.05), NARR0)

# match speech loudness: real voices and narration ~ same perceived level
segA = dial[:int(10.3 * SR)]; segM = dial[int(52.7 * SR):int(57.8 * SR)]
gH, IH = lufs_gain(segA, -18); gM, IM = lufs_gain(segM, -18); gN, IN = lufs_gain(nv, -18)
dial[:int(10.4 * SR)] *= gH; dial[int(52.6 * SR):] *= gM; narr *= gN
print('speech LUFS raw: hook', IH, 'marcos', IM, 'narr', IN)
voice = dial + narr

# --- music: final hit lands right after Marcos' last word ---
mus = np.zeros((N, 2), np.float32)
mv = load('/tmp/bdl/music/music.wav', 'highpass=f=35,equalizer=f=2500:t=q:w=1.5:g=-3', ch=2)  # carve the vocal band
mv = mv[:int((END - MUSIC0) * SR)]
place(mus, fade(mv, 1.2, 0.4), MUSIC0)
# envelope-based ducking keyed by the voice (smooth attack/release, no pumping)
env = np.abs(voice); k = int(0.02 * SR)
env = np.convolve(env, np.ones(k) / k, 'same')
active = (env > 10 ** (-42 / 20)).astype(np.float32)
# hold 250 ms, then smooth
hold = int(0.25 * SR); act = np.convolve(active, np.ones(hold), 'same') > 0
g = np.where(act, 10 ** (-11 / 20), 1.0).astype(np.float32)
# one-pole smoothing: attack 120 ms, release 600 ms
out = np.empty_like(g); y = 1.0; aa = np.exp(-1 / (0.12 * SR)); ar = np.exp(-1 / (0.6 * SR))
for i in range(0, len(g), 48):
    tgt = g[i]; c = aa if tgt < y else ar
    for _ in range(48): y = c * y + (1 - c) * tgt
    out[i:i + 48] = y
duck = out
# manual automation (dB) on top of ducking
auto = np.zeros(N, np.float32)
def ramp(t0, t1, d0, d1):
    i, j = int(t0 * SR), int(t1 * SR); auto[i:j] = np.linspace(d0, d1, j - i)
ramp(0, 52.4, 0, 0)
ramp(52.4, 52.9, 0, -6); ramp(52.9, 57.45, -6, -6); ramp(57.45, 57.6, -6, 0)
mus *= (duck * 10 ** (auto / 20))[:, None]
gMu, IMu = lufs_gain(mv, -19.5); mus *= gMu
print('music raw LUFS', IMu)

# --- SFX (E2A Sound Design Library, separate stem) ---
EVENTS = [(10.00, '08_subtle_transitions/transition_air_pass.flac', -10),
          (10.88, '07_reveals/reveal_bloom.flac', -9),
          (22.58, '01_impacts/impact_soft_screen.flac', -10),
          (24.08, '02_clicks/click_tag_on.flac', -14),
          (26.88, '09_decision_accents/accent_option_1.flac', -13),
          (35.18, '02_clicks/click_precise_a.flac', -14),
          (38.60, '10_musical_resolutions/resolve_hit_a.flac', -12),
          (45.78, '03_quick_whooshes/whoosh_quick_air.flac', -14)]
sfx = np.zeros((N, 2), np.float32)
for t0, f, db in EVENTS:
    s = load(f'{SFXL}/{f}', ch=2) * 10 ** (db / 20)
    place(sfx, s, t0)

mix = np.repeat(voice[:, None], 2, 1) + mus + sfx
for name, sig in [('voice', voice), ('music', mus), ('sfx', sfx), ('premix', mix)]:
    a = sig if sig.ndim == 2 else sig[:, None]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(a.shape[1]), '-i', '-', '-c:a', 'pcm_s24le', f'{OUT}/stem_{name}.wav'], input=a.astype(np.float32).tobytes())
# fixed gain to -14 LUFS + true-peak limiter (no heavy compression)
_, Ipre = lufs_gain(mix, -14)
gain = -14.0 - Ipre
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/stem_premix.wav', '-af',
                f'volume={gain + 0.3:.2f}dB,alimiter=limit=0.85:attack=3:release=60:level=disabled,aresample=48000',
                '-c:a', 'pcm_s24le', f'{OUT}/mix_master.wav'])
print(json.dumps({'premix_lufs': Ipre, 'gain_db': gain, 'events': len(EVENTS)}))
