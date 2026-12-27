"""V002/V003 mix: restored founder takes placed sample-exact, music edit with manual automation (12-18 dB under the voice),
a voice-keyed mid-band carve (no broadband pumping), SFX stems from the E2A library, master -14 LUFS / TP <= -1 dBTP."""
import sys, os, json, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import firwin, fftconvolve
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tl2
SR = 48000; N = int(tl2.DUR_F / tl2.FPS * SR)
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ose2/mix/v2'
REST = '/tmp/ose2/voice/rest'
TAKE = {'A01': '01_Alfred_Hook', 'A02': '02_Adria_Basketball_Culture', 'A03': '03_Marcos_Team_Tours', 'A04': '04_Alfred_Experience',
        'A05': '05_Adria_Custom_Program', 'A06': '06_Alfred_Better_Players', 'A07': '07_Adria_Better_Team', 'A08': '08_Marcos_Bring_Your_Team'}
meter = pyln.Meter(SR)

# ---- voice bus (mono, takes untouched in time: no stretch, no trims inside speech) ----
FORCE = os.environ.get('VOICE_REBUILD') == '1'
VB = f'{OUT}/voice_restored_bus.wav'
voice = np.zeros(N); spans = []
for k, f in tl2.VOICE.items():
    x, sr = sf.read(f'{REST}/{TAKE[k]}.wav'); assert sr == SR
    x = x.mean(1) if x.ndim > 1 else x
    a = f * SR // tl2.FPS; voice[a:a + len(x)] += x[:N - a]; spans.append((a / SR, (a + len(x)) / SR))
assert all(spans[i][1] <= spans[i + 1][0] + 0.005 for i in range(len(spans) - 1)), 'takes overlap'
voice *= 10 ** ((-16.5 - meter.integrated_loudness(voice)) / 20)          # voice bus ~ -16.5 LUFS before master gain
def peak_ctl(x, ceil_db, rel_s=0.04, la_ms=1.5):
    from numpy.lib.stride_tricks import sliding_window_view
    c = 10 ** (ceil_db / 20); need = np.minimum(1, c / np.maximum(np.abs(x), 1e-9)); la = int(la_ms * SR / 1000)
    win = sliding_window_view(np.concatenate([need, np.ones(la)]), la + 1).min(1)[:len(x)]
    g = np.empty(len(x)); s_ = 1.0; r = np.exp(-1 / (rel_s * SR))
    for i in range(len(x)):
        v = win[i]; s_ = v if v < s_ else r * s_ + (1 - r) * v; g[i] = s_
    return x * g, float(20 * np.log10(g.min()))
if FORCE or not os.path.exists(VB):
    voice, vgr = peak_ctl(voice, -0.5, rel_s=0.05)
    voice *= 10 ** ((-16.5 - meter.integrated_loudness(voice)) / 20)
    print('voice peak control max GR', round(vgr, 2))
    os.makedirs(OUT, exist_ok=True); sf.write(VB, voice.astype(np.float32), SR, subtype='FLOAT')
voice = sf.read(VB)[0].astype(np.float64)        # the SFX engine and the gate hash this exact file

# voice activity (smoothed) from the word list -> drives the mid-band carve and the "gap" lifts
V001 = {'A01': 0.0, 'A02': 5.0, 'A03': 11.05, 'A04': 16.0, 'A05': 20.07, 'A06': 23.59, 'A07': 27.59, 'A08': 30.25}
words = []
for w in json.load(open('/tmp/ose/edit/words.json')):
    t0 = tl2.VOICE[w['take']] / tl2.FPS - V001[w['take']]
    words.append(dict(text=w['text'], start=round(w['start'] + t0, 4), end=round(w['end'] + t0, 4)))
json.dump(words, open(f'{OUT}/words_reel.json', 'w'), indent=0)
t = np.arange(N) / SR
act = np.zeros(N)
for w in words: act[int(w['start'] * SR):int(w['end'] * SR)] = 1
def smooth(x, att, rel):
    y = np.empty_like(x); s = 0.0; aa = np.exp(-1 / (att * SR)); ar = np.exp(-1 / (rel * SR))
    for i in range(0, len(x), 48):                       # 1 ms control rate
        v = x[i]; c = aa if v > s else ar; s = c * s + (1 - c) * v; y[i:i + 48] = s
    return y
act_s = smooth(act, 0.06, 0.35)

# ---- music automation (dB vs the edit's own level), hand-set per section ----
music, sr = sf.read('/tmp/ose2/mix/music_edit.wav'); assert sr == SR and len(music) >= N; music = music[:N]
P = [  # (time s, dB vs the edit's own level) intro full -> pause -> under voices (12-18 dB) with growth -> lift -> recovery -> climax
 (0.00, 1.5), (2.45, 1.5), (2.80, -8.0),           # music falls into its pause; Alfred enters at 2.867
 (7.70, -8.0), (7.95, -6.0), (8.05, -8.2),           # breath between Alfred and Adria
 (13.75, -8.5), (14.00, -6.5), (14.15, -9.2),
 (18.40, -9.0), (18.62, -6.5), (18.78, -8.0),        # into "Training camps"
 (22.65, -7.8), (22.95, -6.0), (23.10, -8.4),
 (26.40, -8.2), (26.70, -6.5), (26.85, -8.7),
 (28.50, -8.7), (30.40, -7.3),                       # music grows under BETTER PLAYERS
 (30.55, -5.0), (30.85, -8.4),
 (32.75, -8.4), (32.95, 3.0), (33.42, 3.0), (33.58, -3.0),   # small lift right after "better team"
 (34.62, -3.0), (34.95, 3.0), (37.05, 2.5), (37.20, 2.0), (38.00, 2.0)]  # recovery, riser, climax
px, py = zip(*P); g_db = np.interp(t, px, py)
mid_cut = -4.0 * act_s                                 # extra -3 dB on 700 Hz-4.5 kHz only while words are spoken
def band(x, lo, hi):
    h = firwin(2047, [lo, hi], pass_zero=False, fs=SR) if lo else firwin(2047, hi, fs=SR)
    return np.stack([fftconvolve(x[:, c], h, 'same') for c in range(x.shape[1])], 1)
mid = band(music, 700, 4500)
m_out = (music + mid * (10 ** (mid_cut / 20) - 1)[:, None]) * (10 ** (g_db / 20))[:, None]
# gentle sidechain on top (max 1.5 dB, slow) - keeps consonants clear without audible pumping
venv = smooth(np.abs(voice) > 0.02, 0.03, 0.45)
m_out *= (10 ** (-1.5 * venv / 20))[:, None]

# ---- SFX (E2A library, separate stem) ----
sfx = np.zeros((N, 2))
sfx_path = f'{OUT}/sfx/sfx_sum.wav'
if os.path.exists(sfx_path):
    s, sr = sf.read(sfx_path); s = s if s.ndim > 1 else np.stack([s, s], 1); sfx[:min(N, len(s))] = s[:N]

# ---- sum + master ----
v2 = np.stack([voice, voice], 1)
premix = v2 + m_out + sfx
gain = -14.0 - meter.integrated_loudness(premix)
master = premix * 10 ** (gain / 20)
# true-peak safe limiter: 4x oversampled peak detection, 2 ms lookahead, 80 ms release, ceiling -1.3 dBTP
from scipy.signal import resample_poly
def limiter(x, ceil_db=-1.3):
    c = 10 ** (ceil_db / 20); up = np.abs(resample_poly(x, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1)[:len(x)]
    need = np.minimum(1, c / np.maximum(up, 1e-9))
    la = int(0.002 * SR); need = np.minimum.accumulate(np.concatenate([need[la:], np.ones(la)])[::-1])[::-1] if False else need
    g = np.ones(len(x)); s = 1.0; rel = np.exp(-1 / (0.08 * SR)); look = np.concatenate([need[la:], np.ones(la)])
    mn = np.array([look[max(0, i - la):i + 1].min() for i in range(0, len(x), 1)]) if False else None
    # running min over the lookahead window (vectorised with a strided view)
    from numpy.lib.stride_tricks import sliding_window_view
    pad = np.concatenate([need, np.ones(la)]); win = sliding_window_view(pad, la + 1).min(1)[:len(x)]
    for i in range(len(x)):
        v = win[i]; s = v if v < s else rel * s + (1 - rel) * v; g[i] = s
    return x * g[:, None], float(20 * np.log10(g.min()))
master, gr = limiter(master)
for _ in range(2):                                     # re-trim integrated loudness after limiting
    d = -14.0 - meter.integrated_loudness(master); master, gr = limiter(premix * 10 ** ((gain + d) / 20)); gain += d
os.makedirs(OUT, exist_ok=True)
sf.write(f'{OUT}/music_automated.wav', m_out.astype(np.float32), SR, subtype='FLOAT')
sf.write(f'{OUT}/sfx_stem.wav', sfx.astype(np.float32), SR, subtype='FLOAT')
sf.write(f'{OUT}/mix_master.wav', master.astype(np.float32), SR, subtype='FLOAT')
json.dump(dict(automation=P, mid_carve_db=-4.0, sidechain_max_db=-1.5, master_gain_db=round(gain, 2), limiter_max_gr_db=round(gr, 2)),
          open(f'{OUT}/mix_settings.json', 'w'), indent=1)
# voice vs music while speaking (short-term, K-weighted)
def lufs_seg(x, a, b):
    seg = x[int(a * SR):int(b * SR)]
    return meter.integrated_loudness(seg) if len(seg) > SR * 0.5 else float('nan')
rows = []
for k, f in tl2.VOICE.items():
    ws = [w for w in words if abs(w['start'] - (f / tl2.FPS)) < 6 and w['start'] >= f / tl2.FPS - 0.01]
    a = f / tl2.FPS; b = a + {'A01': 4.78, 'A02': 5.79, 'A03': 4.29, 'A04': 3.91, 'A05': 3.35, 'A06': 3.76, 'A07': 1.89, 'A08': 1.13}[k]
    lv, lm = lufs_seg(np.stack([voice, voice], 1), a, b), lufs_seg(m_out, a, b)
    rows.append((k, round(lv - lm, 1)))
print('voice-over-music (dB) per take:', rows)
print('master gain', round(gain, 2), 'limiter max GR', round(gr, 2), 'integrated', round(meter.integrated_loudness(master), 2))
