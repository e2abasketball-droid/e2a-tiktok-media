"""V008 mix = the V007 mix with the V008 dialogue (only Adria's A05 line is new). All V007 gains are FROZEN (voice-bus
normalisation g0/g1 and the master gain are computed on the V007 dialogue and premix, then applied unchanged), the music edit,
automation, carve, ambience and the V007 SFX stem are the same, so the mix only differs where the new line is (plus the
limiter / ducking release, < 0.5 s). usage: mix8.py OUTDIR [sfx_sum.wav]
V007 mix = V006 mix on the V007 narration (A02 tail recovered, everything after it 4 frames = 0.1333 s later): the automation
points tied to the voices move with them; the climax (31.95-35.0) stays on the music.
V006 mix (from V004/V005): three narrator stems (Alfred, Adria, Marcos) summed to one dialogue bus, room-tone ambience stem, edited founder narration (one continuous bus, no time-stretch), owner music edit with hand automation
(intro forward, ducked under the voices, lifts only in the gaps, boost after SPAIN TEAM TOURS, growth under BETTER TEAM,
resolution on the final basket), voice-keyed mid-band carve (no broadband pumping), optional SFX stem (V005), master -14 LUFS /
TP <= -1 dBTP (4x oversampled limiter, ceiling -1.3). usage: mix4.py OUTDIR [sfx_sum.wav]"""
import sys, os, json, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import firwin, fftconvolve, resample_poly
from numpy.lib.stride_tricks import sliding_window_view
SR = 48000; DUR = 35.0; N = int(DUR * SR)
OUT = sys.argv[1]; SFX = sys.argv[2] if len(sys.argv) > 2 else None
os.makedirs(OUT, exist_ok=True); meter = pyln.Meter(SR)

def rd(p):
    x = sf.read(p)[0][:N]; return np.concatenate([x, np.zeros(N - len(x))])
NARR7 = {k: rd(f'/tmp/ose7/voice/voice_edit7_{k}.wav') for k in ('N1_Alfred', 'N2_Adria', 'N3_Marcos')}
NARR = {k: rd(f'/tmp/ose8/voice/voice_edit8_{k}.wav') for k in ('N1_Alfred', 'N2_Adria', 'N3_Marcos')}
voice7 = sum(NARR7.values()); voice = sum(NARR.values())
def peak_ctl(x, ceil_db, rel_s=0.05, la_ms=1.5):
    c = 10 ** (ceil_db / 20); need = np.minimum(1, c / np.maximum(np.abs(x), 1e-9)); la = int(la_ms * SR / 1000)
    win = sliding_window_view(np.concatenate([need, np.ones(la)]), la + 1).min(1)[:len(x)]
    g = np.empty(len(x)); s_ = 1.0; r = np.exp(-1 / (rel_s * SR))
    for i in range(len(x)):
        v = win[i]; s_ = v if v < s_ else r * s_ + (1 - r) * v; g[i] = s_
    return x * g, float(20 * np.log10(g.min()))
g0 = 10 ** ((-16.5 - meter.integrated_loudness(voice7)) / 20); voice7 *= g0          # V008: gains from the V007 dialogue
voice7, _ = peak_ctl(voice7, -0.5)
g1 = 10 ** ((-16.5 - meter.integrated_loudness(voice7)) / 20); voice7 *= g1
voice *= g0; voice, vgr = peak_ctl(voice, -0.5); voice *= g1
# narrator stems carry the same gain path (peak control is a few tenths of a dB at most on one or two peaks)
NARR = {k: v * g0 * g1 for k, v in NARR.items()}

words7 = json.load(open('/tmp/ose7/voice/words7.json')); words = json.load(open('/tmp/ose8/voice/words8.json'))
t = np.arange(N) / SR
def activity(ws):
    a = np.zeros(N)
    for w in ws: a[int(w['s'] * SR):int(max(w['e'], w['s'] + 0.12) * SR)] = 1
    return a
act = activity(words)
def smooth(x, att, rel):
    y = np.empty_like(x); s = 0.0; aa = np.exp(-1 / (att * SR)); ar = np.exp(-1 / (rel * SR))
    for i in range(0, len(x), 48):
        v = x[i]; c = aa if v > s else ar; s = c * s + (1 - c) * v; y[i:i + 48] = s
    return y
act_s = smooth(act, 0.06, 0.35); act_s7 = smooth(activity(words7), 0.06, 0.35)

music, sr = sf.read('/tmp/ose4/mix/music_edit4.wav'); assert sr == SR; music = music[:N]
if len(music) < N: music = np.concatenate([music, np.zeros((N - len(music), 2))])
P = [(0.00, 1.5), (2.45, 1.5), (2.62, -8.0),                    # music protagonist for the intro; drop + Alfred together (2.575)
     (5.25, -8.0), (5.37, -6.5), (5.70, -8.0),                  # section-B hit breathes under "thousands" (court lines start to grow)
     (7.17, -8.0), (7.31, -5.5), (7.44, -8.2),                  # Alfred -> Adria
     (10.85, -8.2), (10.99, -7.0), (11.30, -8.4),               # hit B2 on "and experience"
     (12.99, -8.4), (13.11, -5.5), (13.20, -8.6),               # Adria -> Marcos: lift in the gap after the complete "culture" (V007)
     (14.333, -8.6), (15.753, -11.2),                         # anticipation: music slowly steps back under "we created the E-2-A"
     (15.873, -7.0), (16.933, -7.0),                          # back up on "Spain" with the wall reveal
     (16.973, -4.0), (17.073, -4.0), (17.153, -8.0),           # breath after "Tours" before Alfred
     (21.083, -8.0), (21.183, -5.5), (21.283, -8.2),           # Alfred -> Adria
     (24.533, -8.2), (24.603, -6.8), (24.683, -8.5),           # Adria -> Alfred (music splice 24.738 is beat-aligned)
     (28.033, -8.5), (28.383, -6.2), (28.513, -7.8), (30.033, -6.0),  # growth under "better team"
     (30.34, -6.0), (30.46, -3.0), (30.71, -7.0),               # after "team" (ends 30.358): riser comes up, Marcos on "Bring" (30.755)
     (31.95, -7.0), (32.20, 0.0), (32.60, 2.0), (35.00, 2.0)]   # resolution on the final basket (climax 32.595)
px, py = zip(*P); g_db = np.interp(t, px, py)
def band(x, lo, hi):
    h = firwin(2047, [lo, hi], pass_zero=False, fs=SR)
    return np.stack([fftconvolve(x[:, c], h, 'same') for c in range(x.shape[1])], 1)
mid = band(music, 700, 4500)
def music_bus(a_s, v):
    m = (music + mid * (10 ** (-4.0 * a_s / 20) - 1)[:, None]) * (10 ** (g_db / 20))[:, None]
    ve = smooth((np.abs(v) > 0.02).astype(float), 0.03, 0.45); return m * (10 ** (-1.5 * ve / 20))[:, None]
m_out = music_bus(act_s, voice); m_out7 = music_bus(act_s7, voice7)

sfx = np.zeros((N, 2))
if SFX:
    s, sr = sf.read(SFX); s = s if s.ndim > 1 else np.stack([s, s], 1); sfx[:min(N, len(s))] = s[:N]
# ambience: room tone from the founders' own isolated takes (their quietest 10 ms frames), very low, only under the dialogue span,
# so narrator changes never fall into digital silence. No hall noise, no ball sounds (owner rules).
amb = np.zeros(N); rt = []
for nm in ['01_Alfred_Hook', '03_Marcos_Team_Tours', '04_Alfred_Experience', '06_Alfred_Better_Players']:
    x = sf.read(f'/tmp/ose2/voice/src/{nm}.wav')[0]; x = x if x.ndim == 1 else x.mean(1); h = 480
    e = np.array([np.mean(x[i:i + h] ** 2) for i in range(0, len(x) - h, h)]); q = np.where(e < np.percentile(e, 10))[0]
    rt += [x[i * h:(i + 1) * h] for i in q]
rt = np.concatenate(rt); rt = rt - rt.mean()
k = 0; pos = int(2.3 * SR); end = int(32.4 * SR); seg = int(0.25 * SR); xf = int(0.05 * SR)
win = np.ones(seg); win[:xf] = np.linspace(0, 1, xf); win[-xf:] = np.linspace(1, 0, xf)
rng = np.random.default_rng(6)
while pos < end:
    st = rng.integers(0, max(1, len(rt) - seg)); amb[pos:pos + seg] += rt[st:st + seg][:len(amb[pos:pos + seg])] * win[:len(amb[pos:pos + seg])]; pos += seg - xf
amb *= 10 ** ((-62.0 - 10 * np.log10(np.mean(amb[int(2.5 * SR):int(32 * SR)] ** 2) + 1e-20)) / 20)
fade = np.clip((t - 2.3) / 0.3, 0, 1) * np.clip((32.4 - t) / 0.4, 0, 1); amb *= fade
premix = np.stack([voice + amb, voice + amb], 1) + m_out + sfx
premix7 = np.stack([voice7 + amb, voice7 + amb], 1) + m_out7 + sfx
def limiter(x, ceil_db=-1.3):
    c = 10 ** (ceil_db / 20); up = np.abs(resample_poly(x, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1)[:len(x)]
    need = np.minimum(1, c / np.maximum(up, 1e-9)); la = int(0.002 * SR)
    win = sliding_window_view(np.concatenate([need, np.ones(la)]), la + 1).min(1)[:len(x)]
    g = np.ones(len(x)); s = 1.0; rel = np.exp(-1 / (0.08 * SR))
    for i in range(len(x)):
        v = win[i]; s = v if v < s else rel * s + (1 - rel) * v; g[i] = s
    return x * g[:, None], float(20 * np.log10(g.min()))
gain = -14.0 - meter.integrated_loudness(premix7)                # V008: the V007 master gain, found on the V007 premix
for _ in range(3):
    m7, _ = limiter(premix7 * 10 ** (gain / 20)); gain += -14.0 - meter.integrated_loudness(m7)
master, gr = limiter(premix * 10 ** (gain / 20))
mg = 10 ** (gain / 20) * 10 ** (gr / 20) if False else 10 ** (gain / 20)
sf.write(f'{OUT}/voice_bus.wav', voice.astype(np.float32), SR, subtype='FLOAT')
for k, v in NARR.items(): sf.write(f'{OUT}/stem_{k}.wav', (v * mg).astype(np.float32), SR, subtype='FLOAT')
sf.write(f'{OUT}/stem_dialogue_clean.wav', (voice * mg).astype(np.float32), SR, subtype='FLOAT')
sf.write(f'{OUT}/stem_music.wav', (m_out * mg).astype(np.float32), SR, subtype='FLOAT')
sf.write(f'{OUT}/stem_ambience.wav', (amb * mg).astype(np.float32), SR, subtype='FLOAT')
sf.write(f'{OUT}/stem_sfx.wav', (sfx * mg).astype(np.float32), SR, subtype='FLOAT')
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
