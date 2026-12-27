"""V004/V005 common mix: edited founder narration (one continuous bus, no time-stretch), owner music edit with hand automation
(intro forward, ducked under the voices, lifts only in the gaps, boost after SPAIN TEAM TOURS, growth under BETTER TEAM,
resolution on the final basket), voice-keyed mid-band carve (no broadband pumping), optional SFX stem (V005), master -14 LUFS /
TP <= -1 dBTP (4x oversampled limiter, ceiling -1.3). usage: mix4.py OUTDIR [sfx_sum.wav]"""
import sys, os, json, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import firwin, fftconvolve, resample_poly
from numpy.lib.stride_tricks import sliding_window_view
SR = 48000; DUR = 35.0; N = int(DUR * SR)
OUT = sys.argv[1]; SFX = sys.argv[2] if len(sys.argv) > 2 else None
os.makedirs(OUT, exist_ok=True); meter = pyln.Meter(SR)

voice = sf.read('/tmp/ose4/voice/voice_edit.wav')[0][:N]; voice = np.concatenate([voice, np.zeros(N - len(voice))])
def peak_ctl(x, ceil_db, rel_s=0.05, la_ms=1.5):
    c = 10 ** (ceil_db / 20); need = np.minimum(1, c / np.maximum(np.abs(x), 1e-9)); la = int(la_ms * SR / 1000)
    win = sliding_window_view(np.concatenate([need, np.ones(la)]), la + 1).min(1)[:len(x)]
    g = np.empty(len(x)); s_ = 1.0; r = np.exp(-1 / (rel_s * SR))
    for i in range(len(x)):
        v = win[i]; s_ = v if v < s_ else r * s_ + (1 - r) * v; g[i] = s_
    return x * g, float(20 * np.log10(g.min()))
voice *= 10 ** ((-16.5 - meter.integrated_loudness(voice)) / 20)
voice, vgr = peak_ctl(voice, -0.5)
voice *= 10 ** ((-16.5 - meter.integrated_loudness(voice)) / 20)

words = json.load(open('/tmp/ose4/analysis/words_edit.json'))
t = np.arange(N) / SR; act = np.zeros(N)
for w in words: act[int(w['s'] * SR):int(max(w['e'], w['s'] + 0.12) * SR)] = 1
def smooth(x, att, rel):
    y = np.empty_like(x); s = 0.0; aa = np.exp(-1 / (att * SR)); ar = np.exp(-1 / (rel * SR))
    for i in range(0, len(x), 48):
        v = x[i]; c = aa if v > s else ar; s = c * s + (1 - c) * v; y[i:i + 48] = s
    return y
act_s = smooth(act, 0.06, 0.35)

music, sr = sf.read('/tmp/ose4/mix/music_edit4.wav'); assert sr == SR; music = music[:N]
if len(music) < N: music = np.concatenate([music, np.zeros((N - len(music), 2))])
P = [(0.00, 1.5), (2.45, 1.5), (2.62, -8.0),                    # intro forward; music drops as Alfred enters (2.575)
     (5.25, -8.0), (5.37, -6.5), (5.70, -8.0),                  # let the section-B hit breathe under "thousands"
     (7.17, -8.0), (7.31, -5.5), (7.44, -8.2),                  # Alfred -> Adria
     (10.85, -8.2), (10.99, -7.0), (11.30, -8.4),               # hit B2 on "and experience"
     (12.76, -8.4), (12.92, -5.5), (13.06, -8.6),               # Adria -> Marcos
     (15.90, -8.6), (16.05, -7.2),                              # SPAIN TEAM TOURS: small lift under the title
     (17.06, -7.2), (17.19, -3.5), (17.33, -8.0),               # boost in the gap after "Tours"
     (21.20, -8.0), (21.34, -5.5), (21.46, -8.2),
     (24.62, -8.2), (24.76, -6.5), (24.86, -8.5),               # gentle (music splice at 24.738)
     (28.20, -8.5), (28.56, -6.2), (28.70, -7.8), (30.22, -6.0),  # growth under "better team"
     (30.40, -6.0), (30.56, -3.0), (30.86, -7.0),               # after "team": riser comes up
     (32.18, -7.0), (32.42, 0.0), (32.60, 2.0), (35.00, 2.0)]   # resolution on the final basket (climax 32.595)
px, py = zip(*P); g_db = np.interp(t, px, py)
def band(x, lo, hi):
    h = firwin(2047, [lo, hi], pass_zero=False, fs=SR)
    return np.stack([fftconvolve(x[:, c], h, 'same') for c in range(x.shape[1])], 1)
mid = band(music, 700, 4500); mid_cut = -4.0 * act_s
m_out = (music + mid * (10 ** (mid_cut / 20) - 1)[:, None]) * (10 ** (g_db / 20))[:, None]
venv = smooth((np.abs(voice) > 0.02).astype(float), 0.03, 0.45)
m_out *= (10 ** (-1.5 * venv / 20))[:, None]

sfx = np.zeros((N, 2))
if SFX:
    s, sr = sf.read(SFX); s = s if s.ndim > 1 else np.stack([s, s], 1); sfx[:min(N, len(s))] = s[:N]
premix = np.stack([voice, voice], 1) + m_out + sfx
def limiter(x, ceil_db=-1.3):
    c = 10 ** (ceil_db / 20); up = np.abs(resample_poly(x, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1)[:len(x)]
    need = np.minimum(1, c / np.maximum(up, 1e-9)); la = int(0.002 * SR)
    win = sliding_window_view(np.concatenate([need, np.ones(la)]), la + 1).min(1)[:len(x)]
    g = np.ones(len(x)); s = 1.0; rel = np.exp(-1 / (0.08 * SR))
    for i in range(len(x)):
        v = win[i]; s = v if v < s else rel * s + (1 - rel) * v; g[i] = s
    return x * g[:, None], float(20 * np.log10(g.min()))
gain = -14.0 - meter.integrated_loudness(premix)
for _ in range(3):
    master, gr = limiter(premix * 10 ** (gain / 20)); gain += -14.0 - meter.integrated_loudness(master)
master, gr = limiter(premix * 10 ** (gain / 20))
sf.write(f'{OUT}/voice_bus.wav', voice.astype(np.float32), SR, subtype='FLOAT')
sf.write(f'{OUT}/music_automated.wav', m_out.astype(np.float32), SR, subtype='FLOAT')
sf.write(f'{OUT}/sfx_stem.wav', sfx.astype(np.float32), SR, subtype='FLOAT')
sf.write(f'{OUT}/mix_master.wav', master.astype(np.float32), SR, subtype='FLOAT')
tp = 20 * np.log10(np.abs(resample_poly(master, 4, 1, axis=0)).max())
rows = []
for tk in ['A01', 'A02', 'A03', 'A04', 'A05', 'A06', 'A07', 'A08']:
    ws = [w for w in words if w['take'] == tk]; a, b = ws[0]['s'], ws[-1]['e']
    if b - a < 0.6: b = a + 0.6
    lv = meter.integrated_loudness(np.stack([voice, voice], 1)[int(a * SR):int(b * SR)]); lm = meter.integrated_loudness(m_out[int(a * SR):int(b * SR)])
    rows.append((tk, round(lv - lm, 1)))
info = dict(automation=P, mid_carve_db=-4.0, sidechain_max_db=-1.5, voice_peak_ctl_gr_db=round(vgr, 2), master_gain_db=round(gain, 2),
            limiter_max_gr_db=round(gr, 2), integrated_lufs=round(meter.integrated_loudness(master), 2), true_peak_dbtp=round(float(tp), 2),
            voice_over_music_db=rows, sfx=SFX)
json.dump(info, open(f'{OUT}/mix_settings.json', 'w'), indent=1)
print({k: v for k, v in info.items() if k != 'automation'})
