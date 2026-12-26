"""Voice + music mix for E2A x OSE V001.  python3 mix.py [music_option]  (A=cine-04 arranged, B=cine-10, C=procedural file)
Writes stems and a premix into /tmp/ose/audio/<option>/ ; master gain + true-peak limiter are applied in master.sh."""
import numpy as np, subprocess, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as T
SR = 48000
OPT = sys.argv[1] if len(sys.argv) > 1 else 'A'
OUT = f'/tmp/ose/audio/{OPT}'; os.makedirs(OUT, exist_ok=True)
N = int(round(T.DUR * SR))
fr = lambda t: int(t * T.FPS + 0.5)

def load(path, ch=2):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).T.astype(np.float64)

def save(path, x):
    x = np.atleast_2d(x)
    p = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', str(x.shape[0]), '-i', '-', '-c:a', 'pcm_s24le', path],
                       input=np.ascontiguousarray(x.T).astype(np.float64).tobytes(), check=True)

def hpf(x, fc=75.0):
    # 2nd-order Butterworth high-pass (biquad), applied twice = 24 dB/oct
    w0 = 2*np.pi*fc/SR; a = np.sin(w0)/(2*0.7071); c = np.cos(w0)
    b0, b1, b2 = (1+c)/2, -(1+c), (1+c)/2; a0, a1, a2 = 1+a, -2*c, 1-a
    b = np.array([b0, b1, b2])/a0; aa = np.array([a1, a2])/a0
    for _ in range(2):
        y = np.zeros_like(x); x1 = x2 = y1 = y2 = 0.0
        for i in range(len(x)):
            v = b[0]*x[i] + b[1]*x1 + b[2]*x2 - aa[0]*y1 - aa[1]*y2
            x2, x1, y2, y1 = x1, x[i], y1, v; y[i] = v
        x = y
    return x

def hpf_fast(x, fc=75.0):
    # same response through FFT-domain magnitude (zero-phase is fine for a gentle rumble filter)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR)
    H = 1/np.sqrt(1 + (fc/np.maximum(f, 1e-3))**8)
    return np.fft.irfft(X*H, len(x))

# ---------------- voice ----------------
speaker = {'A01': 'alfred', 'A04': 'alfred', 'A06': 'alfred', 'A02': 'adria', 'A05': 'adria', 'A07': 'adria', 'A03': 'marcos', 'A08': 'marcos'}
stems = {k: np.zeros(N) for k in ('alfred', 'adria', 'marcos')}
vplace = []
for take, t in T.VOICE:
    st = fr(t) / T.FPS
    x = load(T.SRC[take], 2).mean(0)          # dual-mono takes -> mono
    x = hpf_fast(x, 75.0)
    n = len(x); fi = int(0.008*SR); fo = int(0.035*SR)
    if take == 'A01': fo = int(0.17*SR)       # 02 starts 0.035 s before 01's file ends: gentle tail
    env = np.ones(n); env[:fi] = np.linspace(0, 1, fi)**2; env[-fo:] = np.cos(np.linspace(0, np.pi/2, fo))**2
    x *= env
    i0 = int(round(st*SR)); i1 = min(N, i0+n)
    stems[speaker[take]][i0:i1] += x[:i1-i0]
    vplace.append(dict(take=take, start=st, end=st+n/SR))
voice = sum(stems.values())

# voice activity (for ducking) -> smoothed 0..1
hop = 480; nf = N//hop
r = np.sqrt((voice[:nf*hop].reshape(nf, hop)**2).mean(1)); db = 20*np.log10(r+1e-9)
act = (db > db.max()-32).astype(float)
pre, hold = int(0.15*100), int(0.25*100)
a2 = act.copy()
for i in np.where(act > 0)[0]:
    a2[max(0, i-pre):i+hold] = 1
sm = np.zeros(nf); g = 0.0
for i in range(nf):                            # attack 120 ms, release 650 ms
    k = 1-np.exp(-1/(0.12*100)) if a2[i] > g else 1-np.exp(-1/(0.65*100))
    g += (a2[i]-g)*k; sm[i] = g
vad = np.interp(np.arange(N), np.arange(nf)*hop+hop/2, sm)

# ---------------- music ----------------
def arrange_A():
    m = load('/home/user/e2a-tiktok-media/music/cinematic/cine-04.mp3', 2)
    beat = 60/115.0; ph = 0.485
    bar0 = ph + 3*beat                          # first downbeat 2.050
    bar = lambda k: bar0 + 4*beat*k             # bar k start (k=3 -> 8.31, k=5 -> 12.48, k=9 -> 20.83, k=11 -> 25.01)
    t0 = ph                                     # start on the first beat
    segs = [(t0, bar(9)), (bar(5), bar(9)), (bar(9), m.shape[1]/SR)]   # repeat 4 bars of the build (12.48-20.83)
    out = np.zeros((2, 0)); xf = int(0.04*SR)
    for a, b in segs:
        s = m[:, int(round(a*SR)):int(round(b*SR))].copy()
        if out.shape[1]:
            w = np.sin(np.linspace(0, np.pi/2, xf))**2
            s[:, :xf] = s[:, :xf]*w + out[:, -xf:]*(1-w)
            out = np.concatenate([out[:, :-xf], s], 1)
        else:
            out = s
    marks = dict(repeat_at=bar(9)-t0, lift=21.879-bar(9)+bar(9)-bar(5)+bar(9)-t0, end_stop=bar(11)-bar(5)+bar(9)-t0)
    return out, marks

def arrange_B():
    m = load('/home/user/e2a-tiktok-media/music/cinematic/cine-10.mp3', 2)
    t0 = 30.25-29.65
    return m[:, int(t0*SR):], dict(climax=29.65)

def arrange_C():
    m = load('/tmp/ose/audio/C_src.wav', 2)
    return m, {}

music, marks = {'A': arrange_A, 'B': arrange_B, 'C': arrange_C}[OPT]()
if music.shape[1] < N:
    music = np.concatenate([music, np.zeros((2, N-music.shape[1]))], 1)
music = music[:, :N]

# level: music sits ~15 dB under the voice while speaking (LUFS-ish via K-weight-free RMS on speech)
def rms_db(x, mask=None):
    x = np.atleast_2d(x).mean(0)
    if mask is not None: x = x[mask]
    return 10*np.log10((x**2).mean()+1e-12)
speech = vad > 0.5
v_db = rms_db(voice, speech); m_db = rms_db(music, speech)
target_gap = 15.0
base = v_db - target_gap - m_db                # dB to apply to the music (before ducking)
# automation (dB, relative), smooth keyframes: structural swells only
keys = [(0.0, 4.0), (4.6, 4.0), (5.2, 2.5), (10.8, 2.5), (11.25, 0.0), (15.20, 0.0), (15.45, 3.0), (15.95, 3.0), (16.25, 0.0),
        (29.40, 0.0), (29.62, 4.0), (30.05, 4.0), (30.30, -0.5), (31.40, -0.5), (31.80, 4.5), (34.5, 4.5)]
kt, kv = zip(*keys)
t = np.arange(N)/SR
auto = np.interp(t, kt, kv)
duck_db = 4.0
gain_db = base + auto - duck_db*vad
mg = 10**(gain_db/20)
music_mixed = music*mg
# final fade of the music bed over the last 0.6 s (the track's own ring-out is mostly done by then)
fl = int(0.6*SR); music_mixed[:, -fl:] *= np.cos(np.linspace(0, np.pi/2, fl))**2

premix = music_mixed + voice[None, :]
for k, v in stems.items(): save(f'{OUT}/voice_{k}.wav', v)
save(f'{OUT}/voice_all.wav', voice)
save(f'{OUT}/music_arranged_prefader.wav', music)
save(f'{OUT}/music_mixed.wav', music_mixed)
save(f'{OUT}/premix.wav', premix)
info = dict(option=OPT, voice_rms_speech_db=round(v_db, 2), music_base_gain_db=round(base, 2), duck_db=duck_db,
            target_voice_over_music_db=target_gap, automation=keys, marks=marks, voice_place=vplace)
json.dump(info, open(f'{OUT}/mix_info.json', 'w'), indent=1)
print(json.dumps({k: info[k] for k in ('option', 'voice_rms_speech_db', 'music_base_gain_db', 'marks')}))
