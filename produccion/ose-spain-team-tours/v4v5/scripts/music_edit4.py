"""V004/V005 music edit: owner's track only, no reconstruction. Three spans, beat-aligned equal-power crossfades.
  span 1  file 3.442 -> 28.182  (intro, break at file 6.0 = reel 2.558, BIG HIT reel 5.370)
  jump    file 28.182 -> 32.730 (12 beats = 3 bars of the same loop; beat-feature similarity 0.69/0.70, best of all candidates)
  span 2  file 32.730 -> 38.360 (build + section-C downbeat, as in V002/V003)
  splice  file 38.360 -> 45.270 (riser downbeat, same splice as V002/V003)
  span 3  file 45.270 -> end    (riser, CLIMAX file 47.495 -> reel 32.595 = final basket)"""
import numpy as np, soundfile as sf, json, os
x, sr = sf.read('/tmp/ose2/music/ref.wav')
SPANS = [(3.442, 28.182), (32.730, 38.360), (45.270, None)]
XF = [0.030, 0.040]
END = float(os.environ.get('END_REEL', '35.00')); FADE = 0.75
parts = []
for k, (a, b) in enumerate(SPANS):
    a_s = int(a * sr) - (int(XF[k-1] * sr) // 2 if k > 0 else 0)
    b_s = (int(b * sr) + int(XF[k] * sr) // 2) if b is not None else len(x)
    parts.append(x[a_s:b_s].copy())
y = parts[0]
for k, p in enumerate(parts[1:]):
    n = int(XF[k] * sr); w = np.linspace(0, np.pi / 2, n)[:, None]
    y = np.concatenate([y[:-n], y[-n:] * np.cos(w) + p[:n] * np.sin(w), p[n:]])
y = y[:int(END * sr)]
f = int(FADE * sr); y[-f:] *= (np.cos(np.linspace(0, np.pi / 2, f)) ** 1.5)[:, None]
os.makedirs('/tmp/ose4/mix', exist_ok=True)
sf.write('/tmp/ose4/mix/music_edit4.wav', y.astype(np.float32), sr, subtype='FLOAT')
def reel(ft):
    if ft < 28.182: return round(ft - 3.442, 3)
    if 32.730 <= ft < 38.360: return round(ft - 3.442 - 4.548, 3)
    if ft >= 45.270: return round(38.360 - 3.442 - 4.548 + (ft - 45.270), 3)
    return None
M = {'intro_accent_1': reel(4.748), 'intro_accent_2': reel(4.928), 'intro_strong_hit': reel(5.300), 'crescendo_peak': reel(5.6),
     'last_intro_onset': reel(5.979), 'drop_decay_start': reel(6.0), 'quiet_low_point': reel(8.5), 'BIG_HIT_section_B': reel(8.812),
     'falling_sweep': [reel(13.5), reel(14.4)], 'hit_B2': reel(14.431), 'strong_onset_B3': reel(23.859), 'jump_reel': reel(28.18),
     'build_before_break': [reel(36.049), reel(38.33)], 'riser_start': reel(45.27), 'CLIMAX_HIT': reel(47.495), 'bass_decay_end': reel(48.5)}
json.dump({'source': 'E2A_OSE_Music_Reference.wav (owner upload, md5 4d431c2a5675fedcbfbe771d49dba56b)', 'spans_file_s': SPANS,
           'crossfades_s': XF, 'end_reel': END, 'fade_s': FADE, 'markers_reel': M}, open('/tmp/ose4/mix/music_markers4.json', 'w'), indent=1)
print(json.dumps(M), 'len', len(y) / sr)
