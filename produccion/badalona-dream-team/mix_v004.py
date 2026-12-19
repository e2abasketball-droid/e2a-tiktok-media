# E2A Badalona Dream Team V002 — audio mix (48 kHz stereo). Voices first; the owner's song (instrumental stem) as the only music.
import numpy as np, subprocess, json, os
from scipy.signal import firwin, filtfilt
SR = 48000
OUT = '/tmp/bdl/v4/audio'; os.makedirs(OUT, exist_ok=True)
GAPS = [(18.93, 0.25), (20.11, 0.25), (21.12, 0.25), (22.44, 0.30)]
def Mt(t): return t + sum(d for c, d in GAPS if t >= c)
NARR0 = 9.95; MARC0 = Mt(51.82); T_OUTRO = MARC0 + 6.85; END = round(T_OUTRO + 1.0, 3)
N = int(END * SR)
A0, CUT_IN, CUT_OUT = 0.95, 3.668, 3.93
MUSIC_SRC = '/tmp/bdl/v2/sep/inst.flac'      # vocals removed from E2A_Badalona_Music_Reference.wav (UVR MDX-Net Inst HQ3)
MUSIC0 = 0.0                                  # song t=0 at edit t=0: its accent at 3.99 s lands on "arena"
SFXL = '/home/user/e2a-tiktok-media/template/public/sfx/e2a'

def load(path, af=None, ss=None, t=None, ch=1):
    cmd = ['ffmpeg', '-v', 'error']
    if ss is not None: cmd += ['-ss', f'{ss:.3f}']
    if t is not None: cmd += ['-t', f'{t:.3f}']
    cmd += ['-i', path]
    if af: cmd += ['-af', af]
    cmd += ['-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']
    a = np.frombuffer(subprocess.check_output(cmd), np.float32).copy()
    return a.reshape(-1, ch) if ch > 1 else a

def place(buf, sig, t0):
    i = int(round(t0 * SR)); j = min(len(buf), i + len(sig))
    if j > i: buf[i:j] += sig[:j - i]

def fade(sig, fi=0.0, fo=0.0):
    s = sig.copy(); n = len(s)
    if fi: k = int(fi * SR); r = np.linspace(0, 1, k); s[:k] *= r if s.ndim == 1 else r[:, None]
    if fo: k = int(fo * SR); r = np.linspace(1, 0, k); s[n - k:] *= r if s.ndim == 1 else r[:, None]
    return s

def lufs(sig):
    p = f'{OUT}/_tmp.wav'; ch = 1 if sig.ndim == 1 else sig.shape[1]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', p], input=sig.astype(np.float32).tobytes())
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float([l for l in o.splitlines() if 'I:' in l][-1].split()[1])

REAL_CHAIN = 'highpass=f=90,afftdn=nr=10:nf=-40,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=2.5,deesser=i=0.3,acompressor=threshold=-22dB:ratio=2:attack=10:release=150'
NARR_CHAIN = 'highpass=f=85,equalizer=f=300:t=q:w=1:g=-2,equalizer=f=2800:t=q:w=1.4:g=3,equalizer=f=7000:t=q:w=1:g=-1.5,deesser=i=0.45,acompressor=threshold=-18dB:ratio=1.6:attack=8:release=140'

# --- real dialogue: A = IMG_1108 (word "game" removed, same cut as the picture), B = IMG_1113 as V001 ---
hook = np.zeros(N, np.float32)
a_full = load('/tmp/bdl/wav/IMG_1108.wav', REAL_CHAIN)
a1 = a_full[int(A0 * SR):int(CUT_IN * SR)]; a2 = a_full[int(CUT_OUT * SR):int(4.75 * SR)]
place(hook, fade(a1, 0.04, 0.012), 0.0)
place(hook, fade(a2, 0.012, 0.15), CUT_IN - A0)
B = load('/tmp/bdl/wav/IMG_1113.wav', REAL_CHAIN, ss=3.71 + 3.38, t=6.95)
place(hook, fade(B, 0.12, 0.35), 3.38)
marc = np.zeros(N, np.float32)
Mv = load('/tmp/bdl/wav/IMG_1124.wav', REAL_CHAIN, ss=0.88, t=5.95 - 0.88)
place(marc, fade(Mv, 0.15, 0.18), MARC0 + 0.88)

# --- narration: same single take, short pauses added between the four names ---
narr = np.zeros(N, np.float32)
nv = load('/tmp/bdl/voice/nathaniel_raw.mp3', NARR_CHAIN)
cuts = [0.0] + [c - NARR0 for c, _ in GAPS] + [len(nv) / SR]
shift = 0.0
for k in range(len(cuts) - 1):
    seg = nv[int(cuts[k] * SR):int(cuts[k + 1] * SR)]
    place(narr, fade(seg, 0.006 if k else 0.01, 0.006), NARR0 + cuts[k] + shift)
    if k < len(GAPS): shift += GAPS[k][1]

for sig, tgt in ((hook, -18), (marc, -18), (narr, -18)):
    sig *= 10 ** ((tgt - lufs(sig)) / 20)
voice = hook + marc + narr

# --- music ---
mv = load(MUSIC_SRC, 'highpass=f=35', ch=2)[:N]
mus = np.zeros((N, 2), np.float32); place(mus, mv, MUSIC0)
# speech activity -> smooth ducking (attack ~110 ms, release ~400 ms, 250 ms hold), no per-syllable pumping
env = np.convolve(np.abs(voice), np.ones(int(0.02 * SR)) / int(0.02 * SR), 'same')
act = np.convolve((env > 10 ** (-44 / 20)).astype(np.float32), np.ones(int(0.25 * SR)), 'same') > 0
def smooth(target, att, rel):
    out = np.empty_like(target); y = float(target[0]); aa = np.exp(-48 / (att * SR)); ar = np.exp(-48 / (rel * SR))
    for i in range(0, len(target), 48):
        c = aa if target[i] < y else ar; y = c * y + (1 - c) * target[i]; out[i:i + 48] = y
    return out
duck = smooth(np.where(act, 10 ** (-6 / 20), 1.0).astype(np.float32), 0.11, 0.40)
# extra dynamic carve of the 1-4 kHz voice band in the music while someone speaks (-4 dB)
taps = firwin(1025, [1000, 4000], pass_zero=False, fs=SR)
band = np.stack([filtfilt(taps, [1.0], mus[:, c]) for c in range(2)], 1).astype(np.float32)
bgain = smooth(np.where(act, 10 ** (-4 / 20), 1.0).astype(np.float32), 0.11, 0.40)
mus = mus - band * (1 - bgain)[:, None]
# musical automation (dB)
auto = np.zeros(N, np.float32)
def ramp(t0, t1, d0, d1):
    i, j = int(t0 * SR), min(N, int(t1 * SR)); auto[i:j] = np.linspace(d0, d1, j - i)
def hold(t0, t1, d): ramp(t0, t1, d, d)
ramp(0.0, 0.9, -3, -3); ramp(0.9, 10.0, -3, -2)            # intimate under the real voices, low start
ramp(10.0, 10.4, -2, 1); hold(10.4, 12.45, 1); ramp(12.45, 12.8, 1, 0)        # V004: small lift on the 1992 reveal
hold(12.8, 31.30, 0)
ramp(31.30, 31.64, 0, -1.5); hold(31.64, 33.50, -1.5); ramp(33.50, 33.90, -1.5, 0)   # V004: gentle dip on 'never ... timeout'
hold(33.90, 40.04, 0)
ramp(40.04, 40.32, 0, 2); hold(40.32, 41.2, 2); ramp(41.2, 41.8, 2, 1.5)      # V004: medal tail lift, then legacy breathes
hold(41.8, Mt(51.9), 1.5)
ramp(Mt(51.9), MARC0 + 1.0, 1.5, -5); hold(MARC0 + 1.0, MARC0 + 5.75, -5)   # make room for Marcos (1 dB more than V003)
ramp(MARC0 + 5.75, MARC0 + 6.2, -5, 1); hold(MARC0 + 6.2, END, 1)
mus *= (duck * 10 ** (auto / 20))[:, None]
# ending: short fade from the end of the song's phrase (song t~59.5) to the end of the navy hold
fo0 = 59.55; i0 = int(fo0 * SR)
mus[i0:] *= (np.cos(np.linspace(0, np.pi / 2, N - i0)) ** 1.5)[:, None]
mus *= 10 ** ((-24.0 - lufs(mv)) / 20)                    # song bed (un-ducked) at -24 LUFS vs speech -18

# --- SFX: few, soft, under voice and music ---
T_TEAM = Mt(22.44) + 0.04; T_GOLD = Mt(38.70)
EVENTS = [(3.93, '07_reveals/reveal_air.flac', -19), (12.70, '08_subtle_transitions/transition_soft_swell.flac', -22), (31.64, '07_reveals/reveal_air.flac', -24), (38.85, '07_reveals/reveal_bloom.flac', -22), (10.0, '08_subtle_transitions/transition_air_pass.flac', -15),
          (T_TEAM, '01_impacts/impact_soft_screen.flac', -15), (T_GOLD, '10_musical_resolutions/resolve_hit_a.flac', -16)]
sfx = np.zeros((N, 2), np.float32)
for t0, f, db in EVENTS: place(sfx, load(f'{SFXL}/{f}', ch=2) * 10 ** (db / 20), t0)

mix = np.repeat(voice[:, None], 2, 1) + mus + sfx
for name, sig in [('voice_hook', hook), ('voice_narration', narr), ('voice_marcos', marc), ('music', mus), ('sfx', sfx), ('premix', mix)]:
    a = sig if sig.ndim == 2 else sig[:, None]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(a.shape[1]), '-i', '-', '-c:a', 'pcm_s24le', f'{OUT}/stem_{name}.wav'], input=a.astype(np.float32).tobytes())
Ipre = lufs(mix); gain = -14.0 - Ipre
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/stem_premix.wav', '-af',
                f'volume={gain + 0.3:.2f}dB,alimiter=limit=0.85:attack=3:release=60:level=disabled,aresample=48000',
                '-c:a', 'pcm_s24le', f'{OUT}/mix_master.wav'])
print(json.dumps({'END': END, 'premix_lufs': Ipre, 'gain_db': round(gain, 2), 'voice': lufs(voice), 'music': lufs(mus), 'sfx': lufs(sfx)}))
