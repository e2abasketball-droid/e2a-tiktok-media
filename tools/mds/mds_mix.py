#!/usr/bin/env python3
"""E2A MDS v1 — voice-first mix automation (module `audio`).

The voice is NEVER cut, padded, moved or re-timed. Only the music gets an automation envelope:
  * ducking under speech: raised-cosine pre-roll (120-200 ms) before each speech region, hold, recovery (400-900 ms);
    gaps shorter than `min_gap` stay ducked (no pumping between words)
  * gentle swells (+2..+3 dB) at chosen cues (syncmap scene_change / title_in), only where the voice is silent
  * music base level set so the speech-to-music ratio DURING SPEECH hits the profile target (K-weighted, BS.1770)
  * fixed master gain to -14 LUFS, then a true-peak limiter (4x oversampled alimiter, ceiling -1.5 dBFS) -> TP <= -1 dBTP;
    no bus compression (dynamics kept)
  * optional cleanup chain for REAL recordings (HPF 80 Hz, gentle de-ess, light afftdn, mild expander as a de-reverb
    approximation); never on TTS voices that are already clean
Treatments on the SAME material: A voice priority, B documentary balanced, C cinematic.
Measurements: ffmpeg ebur128 (integrated LUFS, LRA, true peak) + numpy K-weighted speech-to-music ratio.
These are MEASUREMENTS: the tool cannot listen. A human listening pass is still required (owner rule).

  python3 tools/mds/mds_mix.py --voice V.wav --music M.wav [--syncmap s.json] --profiles A,B,C --out DIR \
      [--excerpt 0:15] [--cleanup]
"""
import argparse, json, os, re, subprocess

import numpy as np
from scipy.signal import lfilter

SR = 48000
PROFILES = {
    'A': {'label': 'voice priority', 'smr_db': 18.0, 'duck_db': 9.0, 'pre_ms': 150, 'rel_ms': 700, 'swell_db': 0.0, 'min_gap': 0.9},
    'B': {'label': 'documentary balanced', 'smr_db': 14.0, 'duck_db': 6.0, 'pre_ms': 180, 'rel_ms': 800, 'swell_db': 2.0, 'min_gap': 1.0},
    'C': {'label': 'cinematic', 'smr_db': 10.0, 'duck_db': 4.0, 'pre_ms': 120, 'rel_ms': 600, 'swell_db': 3.0, 'min_gap': 0.8},
}
TARGET_LUFS, TP_CEIL_DB = -14.0, -1.5
CLEANUP = ('highpass=f=80,deesser=i=0.2:m=0.5:f=0.5,afftdn=nr=6:nf=-42,'
           'agate=threshold=0.015:range=0.6:ratio=1.6:attack=8:release=150')


def load(path, sr=SR, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', path] + (['-af', af] if af else []) + ['-ac', '2', '-ar', str(sr), '-f', 'f32le', '-']
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).astype(np.float64)
    return x.reshape(-1, 2)


def save(path, x, sr=SR):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', path],
                       input=x.astype(np.float32).tobytes(), check=True)
    return p


def ebur128(path_or_x, sr=SR):
    if isinstance(path_or_x, str):
        cmd = ['ffmpeg', '-nostats', '-i', path_or_x, '-af', 'ebur128=peak=true', '-f', 'null', '-']
        r = subprocess.run(cmd, capture_output=True, text=True)
    else:
        cmd = ['ffmpeg', '-nostats', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-']
        r = subprocess.run(cmd, input=path_or_x.astype(np.float32).tobytes(), capture_output=True)
        r = type('R', (), {'stderr': r.stderr.decode()})
    tail = r.stderr[r.stderr.rfind('Summary:'):]
    g = lambda k: float(re.search(k + r':\s+(-?[\d.]+|-inf)', tail).group(1).replace('-inf', '-120'))
    return {'lufs': g('I'), 'lra': g('LRA'), 'tp_dbtp': g('Peak')}


# ---------------------------------------------------------------- K-weighting (BS.1770, 48 kHz)
_B1, _A1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
_B2, _A2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]


def kweight(x):
    return lfilter(_B2, _A2, lfilter(_B1, _A1, x, axis=0), axis=0)


def loud_masked(xk, mask):
    """Loudness (LUFS-like) of K-weighted stereo signal over a boolean sample mask."""
    if mask.sum() == 0:
        return -120.0
    ms = (xk[mask] ** 2).mean(0).sum()
    return -0.691 + 10 * np.log10(ms + 1e-20)


def short_term_ratio(vk, mk, mask, win=0.4):
    n = int(win * SR)
    out = []
    for i in range(0, len(vk) - n, n):
        m = mask[i:i + n]
        if m.mean() < 0.8:
            continue
        lv = loud_masked(vk[i:i + n], m); lm = loud_masked(mk[i:i + n], m)
        if lm > -90:
            out.append(lv - lm)
    return np.array(out)


# ---------------------------------------------------------------- speech + envelope
def speech_regions(voice, rel_db=32.0, floor_db=-45.0, hop=0.01):
    mono = voice.mean(1)
    n = int(hop * SR)
    fr = mono[:len(mono) // n * n].reshape(-1, n)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    thr = max(floor_db, np.percentile(db, 97) - rel_db)
    on = db > thr
    regs, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]:
                j += 1
            regs.append([i * hop, j * hop]); i = j
        else:
            i += 1
    return regs


def merge_regions(regs, min_gap):
    out = []
    for s, e in regs:
        if out and s - out[-1][1] < min_gap:
            out[-1][1] = e
        else:
            out.append([s, e])
    return out


def rc(u):
    """raised cosine 0->1"""
    u = np.clip(u, 0, 1)
    return 0.5 - 0.5 * np.cos(np.pi * u)


def duck_envelope(n, regions, duck_db, pre_ms, rel_ms, rate=1000):
    """Music gain in dB at `rate` Hz control points (0 = base, -duck_db under speech)."""
    m = int(np.ceil(n / SR * rate)) + 1
    t = np.arange(m) / rate
    env = np.zeros(m)
    pre, rel = pre_ms / 1000, rel_ms / 1000
    for s, e in regions:
        g = np.zeros(m)
        a = (t >= s - pre) & (t < s)
        g[a] = -duck_db * rc((t[a] - (s - pre)) / pre)
        g[(t >= s) & (t <= e)] = -duck_db
        b = (t > e) & (t < e + rel)
        g[b] = -duck_db * (1 - rc((t[b] - e) / rel))
        env = np.minimum(env, g)
    return t, env


def add_swells(t, env, cues, swell_db, duck_db, up=0.35, down=0.9):
    if swell_db <= 0 or not cues:
        return env
    sw = np.zeros_like(env)
    for c in cues:
        a = (t >= c - up) & (t < c); sw[a] = np.maximum(sw[a], swell_db * rc((t[a] - (c - up)) / up))
        b = (t >= c) & (t < c + down); sw[b] = np.maximum(sw[b], swell_db * (1 - rc((t[b] - c) / down)))
    free = 1 - np.clip(-env / max(duck_db, 1e-6), 0, 1)  # swell only where the voice is silent
    return env + sw * free


def to_samples(t, env_db, n):
    ts = np.arange(n) / SR
    return 10 ** (np.interp(ts, t, env_db) / 20)


def true_peak_limit(x, ceiling_db=TP_CEIL_DB):
    lim = 10 ** (ceiling_db / 20)
    af = f'aresample=192000,alimiter=limit={lim:.4f}:attack=1:release=60:level=0:latency=1,aresample={SR}'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', af,
                        '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    y = np.frombuffer(r.stdout, np.float32).astype(np.float64).reshape(-1, 2)
    return y[:len(x)] if len(y) >= len(x) else np.pad(y, ((0, len(x) - len(y)), (0, 0)))


def mix_profile(voice, music, regions_raw, prof, cues=None):
    n = min(len(voice), len(music))
    v, m = voice[:n], music[:n]
    regs = merge_regions(regions_raw, prof['min_gap'])
    mask = np.zeros(n, bool)
    for s, e in regions_raw:
        mask[int(s * SR):int(e * SR)] = True
    vk, mk = kweight(v), kweight(m)
    Lv, Lm = loud_masked(vk, mask), loud_masked(mk, mask)
    base_db = Lv - prof['smr_db'] - Lm + prof['duck_db']
    t, env = duck_envelope(n, regs, prof['duck_db'], prof['pre_ms'], prof['rel_ms'])
    env = add_swells(t, env, cues or [], prof['swell_db'], prof['duck_db'])
    g = to_samples(t, env + base_db, n)[:, None]
    mus = m * g
    pre = v + mus
    # fixed gain + true-peak limiter, iterate to land on -14 LUFS
    gain = TARGET_LUFS - ebur128(pre)['lufs']
    for _ in range(4):
        out = true_peak_limit(pre * 10 ** (gain / 20))
        meas = ebur128(out)
        err = TARGET_LUFS - meas['lufs']
        if abs(err) <= 0.2 and meas['tp_dbtp'] <= -1.0:
            break
        gain += err
    mk2 = kweight(mus)
    st = short_term_ratio(vk, mk2, mask)
    d = np.diff(env)  # dB per control step (1 ms)
    step, rise = float(np.abs(d).max()), float(max(0.0, d.max()))
    cycles = sum(1 for s, e in regs) / (n / SR) * 10
    rep = {'profile': prof, 'music_base_gain_db': round(base_db, 2), 'master_gain_db': round(gain, 2), **{k: round(v, 2) for k, v in meas.items()},
           'smr_speech_integrated_db': round(Lv - loud_masked(mk2, mask), 2),
           'smr_speech_short_term_db': {'median': round(float(np.median(st)), 2) if len(st) else None,
                                        'p10': round(float(np.percentile(st, 10)), 2) if len(st) else None},
           'duck_regions': len(regs), 'duck_cycles_per_10s': round(cycles, 2), 'max_gain_step_db_per_ms': round(step, 4),
           'max_recovery_slope_db_per_ms': round(rise, 4),
           'gates': {}}
    rep['gates'] = {k: bool(v) for k, v in {
        'lufs_-14_pm1': -15.0 <= meas['lufs'] <= -13.0, 'true_peak_le_-1': meas['tp_dbtp'] <= -1.0,
        'smr_within_2db_of_target': abs(rep['smr_speech_integrated_db'] - prof['smr_db']) <= 2.0,
        # duck attack may be fast (pre-roll), recovery must be slow, and the music must not breathe between words
        'no_pumping': step <= 0.12 and rise <= 0.03 and cycles <= 4.0}.items()}
    rep['pass'] = bool(all(rep['gates'].values()))
    return out, rep, {'t': t, 'env_db': env + base_db}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--voice', required=True); ap.add_argument('--music', required=True); ap.add_argument('--syncmap')
    ap.add_argument('--profiles', default='A,B,C'); ap.add_argument('--out', required=True)
    ap.add_argument('--excerpt', default='0:15', help='a:b seconds exported per treatment')
    ap.add_argument('--cleanup', action='store_true', help='cleanup chain for REAL recordings (not for TTS)')
    ap.add_argument('--name', default='mix')
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    voice = load(a.voice, af=CLEANUP if a.cleanup else None)
    music = load(a.music)
    regions = speech_regions(voice)
    cues = []
    if a.syncmap:
        sm = json.load(open(a.syncmap))
        cues = [c['t'] for c in sm.get('cues', []) if c.get('type') in ('scene_change', 'title_in', 'logo_in') and 't' in c]
    ex = tuple(float(v) for v in a.excerpt.split(':'))
    reports = {}
    for k in a.profiles.split(','):
        out, rep, env = mix_profile(voice, music, regions, PROFILES[k], cues)
        full = os.path.join(a.out, f'{a.name}_{k}_full.wav'); save(full, out)
        exc = out[int(ex[0] * SR):int(ex[1] * SR)].copy()
        fade = int(0.25 * SR)
        exc[-fade:] *= np.linspace(1, 0, fade)[:, None]
        exf = os.path.join(a.out, f'{a.name}_{k}_excerpt_{int(ex[0])}-{int(ex[1])}s.wav'); save(exf, exc)
        rep['excerpt'] = {'file': os.path.basename(exf), **ebur128(exf)}
        rep['full_file'] = os.path.basename(full)
        rep['envelope_10hz_db'] = [round(float(v), 2) for v in env['env_db'][::100]]
        reports[k] = rep
        print(f"{k} {PROFILES[k]['label']:22s} LUFS={rep['lufs']} TP={rep['tp_dbtp']} LRA={rep['lra']} "
              f"SMR={rep['smr_speech_integrated_db']} (st median {rep['smr_speech_short_term_db']['median']}, p10 {rep['smr_speech_short_term_db']['p10']}) "
              f"step={rep['max_gain_step_db_per_ms']} pass={rep['pass']}")
    res = {'meta': {'tool': 'mds_mix.py v1', 'voice': a.voice, 'music': a.music, 'cleanup': a.cleanup, 'speech_regions': len(regions),
                    'swell_cues_s': cues, 'note': 'Measured with ffmpeg ebur128 + numpy K-weighting. Not listened to: a human '
                                                  'listening pass (phone + headphones) is still required.'},
           'treatments': reports}
    json.dump(res, open(os.path.join(a.out, f'{a.name}_report.json'), 'w'), indent=1)
    return res


if __name__ == '__main__':
    main()
