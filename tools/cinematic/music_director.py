#!/usr/bin/env python3
"""E2A Cinematic Music Director v1 (numpy + ffmpeg; no new dependencies).

Music-first audio for storytelling reels. Everything editable lives in ONE JSON (the episode audio spec):
  music.src / music.edit_offset (SOURCE_AUDIO_TIME = EDIT_TIMELINE_TIME + edit_offset) / music.end
  voice.raw + voice.chunks [[take_start, take_end, edit_offset_s], ...]  (cuts only inside natural pauses, never moved inside)
  automation: [{t, gainDb, interp, event, reason, voicePriority, duckingEnabled}]   (scene/phrase gain relative to the
             reference music level 0 dB; smooth cosine interpolation, no steps)
  duck: {depthDb, attackMs, releaseMs, lookaheadMs, thresholdDb, maxTotalCutDb}       (soft voice-dependent extra ducking)
  eq:   {midCutDb, midHz, midQ}  dynamic mid cut on the music only while the voice speaks (crossfaded by voice activity)
  master: {lufs, tpLimit}  fixed gain + true-peak limiter (no bus compression)
  mixes: {A: {musicOffsetDb, duckDepthDb, gapLiftDb}, ...}  previews share the same voice and timing.
Outputs in --out: 01_VOICEOVER.wav (placed + processed), 02_USER_MUSIC.wav (edited, automated), 02_USER_MUSIC_edit_raw.wav,
03_REAL_GAME_AMBIENCE.wav / 04_SOUND_EFFECTS.wav / 05_OPTIONAL_LICENSED_MUSIC_ALTERNATIVE.wav (silent placeholders unless
given), mix_<X>.wav (-14 LUFS master per mix), gain_curve.json (the music gain actually applied, 100 Hz), report.json.
  python3 tools/cinematic/music_director.py SPEC.json --out DIR [--mix B] [--all-mixes]
"""
import argparse, json, math, os, subprocess, wave
import numpy as np

SR = 48000


def sh(*a):
    subprocess.run(list(a), check=True)


def read_f32(path, ch):
    """read any audio via ffmpeg -> float32 numpy (n, ch) at 48 kHz"""
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], check=True, capture_output=True)
    return np.frombuffer(p.stdout, dtype=np.float32).reshape(-1, ch).astype(np.float64)


def write(path, x):
    x = np.asarray(x, dtype=np.float32)
    if x.ndim == 1:
        x = x[:, None]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-c:a', 'pcm_s24le', path], stdin=subprocess.PIPE)
    p.communicate(x.tobytes())


def ffilter(x, af):
    """run a numpy signal through an ffmpeg audio filter chain (same length out)"""
    ch = x.shape[1]
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-af', af, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                       input=np.asarray(x, dtype=np.float32).tobytes(), check=True, capture_output=True)
    y = np.frombuffer(p.stdout, dtype=np.float32).reshape(-1, ch).astype(np.float64)
    out = np.zeros_like(x); n = min(len(x), len(y)); out[:n] = y[:n]
    return out


def lufs(path):
    p = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    I = TP = LRA = None
    for line in p.stderr.splitlines()[-14:]:
        s = line.strip()
        if s.startswith('I:'): I = float(s.split()[1])
        if s.startswith('LRA:'): LRA = float(s.split()[1])
        if s.startswith('Peak:'): TP = float(s.split()[1])
    return I, TP, LRA


def smooth_curve(points, n, key='gainDb'):
    """cosine interpolation between automation points -> per-sample dB curve (holds before first / after last)"""
    t = np.arange(n) / SR; g = np.full(n, points[0][key], dtype=np.float64)
    for a, b in zip(points, points[1:]):
        i0, i1 = int(a['t'] * SR), int(b['t'] * SR)
        if i1 <= i0: continue
        u = (t[i0:i1] - a['t']) / (b['t'] - a['t'])
        if a.get('interp', 'cosine') == 'linear':
            w = u
        elif a.get('interp') == 'hold':
            w = np.zeros_like(u)
        else:
            w = 0.5 - 0.5 * np.cos(np.pi * u)
        g[i0:i1] = a[key] + (b[key] - a[key]) * w
    g[int(points[-1]['t'] * SR):] = points[-1][key]
    return g


def one_pole(x, att, rel, rate=1000):
    """dB-domain smoothing at the 1 kHz control rate: moving toward more reduction uses attack, back uses release"""
    a_att = math.exp(-1.0 / (att * rate)); a_rel = math.exp(-1.0 / (rel * rate))
    y = np.empty_like(x); s = x[0]
    for i in range(len(x)):
        v = x[i]; a = a_att if v < s else a_rel; s = a * s + (1 - a) * v; y[i] = s
    return y


def voice_activity(v, thr_db, look):
    """0/1 voice activity at 1 kHz control rate from a 10 ms RMS envelope, with lookahead (s)"""
    hop = SR // 1000; m = v[:, 0] if v.ndim > 1 else v
    n = len(m) // hop
    e = np.sqrt(np.convolve(m[:n * hop] ** 2, np.ones(480) / 480, 'same')[::hop][:n] + 1e-12)
    act = (20 * np.log10(e) > thr_db).astype(float)
    # bridge short gaps inside a phrase (< 180 ms) so the ducking does not pump between words
    k = 180; idx = np.where(act > 0)[0]
    for a, b in zip(idx, idx[1:]):
        if 1 < b - a < k: act[a:b] = 1.0
    L = int(look * 1000)
    if L > 0: act = np.concatenate([act[L:], np.zeros(L)])
    return act


def ctrl_to_samples(c, n):
    return np.interp(np.arange(n) / SR, np.arange(len(c)) / 1000.0, c)


def build(spec, out, mix_name, base=None):
    os.makedirs(out, exist_ok=True)
    M, V = spec['music'], spec['voice']
    mix = spec['mixes'][mix_name]
    dur = spec['duration']; n = int(round(dur * SR))
    rep = {'mix': mix_name, 'duration': dur}
    if base is None:
        base = {}
        # MUSIC EDIT: remove the leading digital silence only (SOURCE = EDIT + edit_offset), natural end of the track kept
        mu = read_f32(M['src'], 2)
        s0 = int(round(M['edit_offset'] * SR)); mu = mu[s0:]
        if len(mu) < n: mu = np.vstack([mu, np.zeros((n - len(mu), 2))])
        mu = mu[:n] * 10 ** (M.get('refGainDb', 0.0) / 20)      # reference level: music at 0 dB ~ the voice loudness
        fo = int(M.get('fadeOut', 0.25) * SR); mu[n - fo:] *= np.linspace(1, 0, fo)[:, None]
        base['mu_raw'] = mu
        write(os.path.join(out, '02_USER_MUSIC_edit_raw.wav'), mu)
        # VOICE: chunks placed at their edit offsets, 12 ms fades at chunk edges (edges sit in pauses), one processing chain
        vr = read_f32(V['raw'], 1)[:, 0]
        vo = np.zeros(n); log = []
        for ts, te, off in V['chunks']:
            a, b = int(round(ts * SR)), min(len(vr), int(round(te * SR)))
            seg = vr[a:b].copy(); f = int(0.012 * SR)
            seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
            d0 = int(round((ts + off) * SR)); d1 = min(n, d0 + len(seg))
            assert np.abs(vo[d0:d1]).max(initial=0) == 0, ('voice chunks overlap', ts, te, off)
            vo[d0:d1] = seg[:d1 - d0]
            edge = max(np.abs(vr[max(0, a - 240):a + 240]).max(), np.abs(vr[max(0, b - 240):b + 240]).max())
            log.append({'take': [ts, te], 'edit': [round(ts + off, 3), round(te + off, 3)], 'edge_peak_dbfs': round(20 * math.log10(edge + 1e-9), 1)})
        rep['voice_chunks'] = log
        vp = ffilter(vo[:, None], V.get('chain', 'highpass=f=75,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.3:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2:attack=6:release=180:knee=6:makeup=1'))
        base['vo'] = vp[:, 0]
        write(os.path.join(out, '01_VOICEOVER.wav'), np.repeat(vp, 2, axis=1))
        base['act'] = voice_activity(vp, spec['duck'].get('thresholdDb', -42), spec['duck'].get('lookaheadMs', 120) / 1000)
        eq = spec['eq']
        base['mu_eq'] = ffilter(mu, f"equalizer=f={eq['midHz']}:t=q:w={eq['midQ']}:g={eq['midCutDb']},equalizer=f={eq.get('lowMidHz', 900)}:t=q:w=1.0:g={eq.get('lowMidCutDb', -1.0)}")
    mu, vo, act = base['mu_raw'], base['vo'], base['act']
    D = spec['duck']
    # 1) manual scene / phrase automation (+ per-mix offsets: overall and in voice-free gaps)
    pts = spec['automation']
    man = smooth_curve(pts, len(act) * 0 + int(dur * 1000) * 0 + n)
    man_c = man[::SR // 1000][:len(act)]
    gap = 1 - np.convolve(act, np.ones(300) / 300, 'same')            # 1 in voice-free passages (300 ms smoothing)
    man_c = man_c + mix.get('musicOffsetDb', 0) + mix.get('gapLiftDb', 0) * gap
    # 2) soft voice-dependent ducking (attack/release one-pole at 1 kHz), only where the automation point allows it
    duck_ok = smooth_curve([dict(p, d=1.0 if p.get('duckingEnabled', True) else 0.0) for p in pts], n, key='d')[::SR // 1000][:len(act)]
    target = -mix.get('duckDepthDb', D['depthDb']) * act * duck_ok
    dk = one_pole(target, D['attackMs'] / 1000, D['releaseMs'] / 1000)
    tot = np.maximum(man_c + dk, -abs(D.get('maxTotalCutDb', 18)))
    g = 10 ** (ctrl_to_samples(tot, n) / 20)
    # 3) dynamic mid EQ on the music while the voice speaks (crossfade by smoothed activity, no static EQ in the gaps)
    wv = ctrl_to_samples(one_pole(act, 0.06, 0.35), n)[:, None]
    # 2026-12-15 EP04 V2 (opt-in): a mix may disable the dynamic EQ (mix test A/B vs C); default unchanged (on)
    mu_dyn = mu * (1 - wv) + base['mu_eq'] * wv if mix.get('dynEq', True) else mu
    mus = mu_dyn * g[:, None]
    write(os.path.join(out, f'02_USER_MUSIC_{mix_name}.wav'), mus)
    json.dump({'rate_hz': 100, 'mix': mix_name, 'gain_db': [round(float(x), 2) for x in tot[::10]]}, open(os.path.join(out, f'gain_curve_{mix_name}.json'), 'w'))
    # optional stems
    amb = np.zeros((n, 2)); sfx = np.zeros((n, 2))
    if spec.get('sfx'):
        sfx_ = read_f32(spec['sfx'], 2); sfx[:min(n, len(sfx_))] = sfx_[:n]
    for k, x in (('03_REAL_GAME_AMBIENCE', amb), ('04_SOUND_EFFECTS', sfx), ('05_OPTIONAL_LICENSED_MUSIC_ALTERNATIVE', np.zeros((n, 2)))):
        if not os.path.exists(os.path.join(out, k + '.wav')): write(os.path.join(out, k + '.wav'), x)
    s = mus + vo[:, None] * 10 ** (mix.get('voiceDb', 0) / 20) + sfx + amb
    tmp = os.path.join(out, f'_sum_{mix_name}.wav'); write(tmp, s)
    I, _, _ = lufs(tmp); G = spec['master']['lufs'] - I
    fin = os.path.join(out, f'mix_{mix_name}.wav')
    sh('ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f"volume={G:.2f}dB,alimiter=limit={spec['master'].get('limiterDb', -1.6)}dB:level=disabled:attack=1:release=80:asc=1", '-ar', str(SR), '-c:a', 'pcm_s24le', fin)
    os.remove(tmp)
    I2, TP, LRA = lufs(fin)
    # voice-over-music margin during speech (phone-band 300-4k proxy)
    vb = ffilter(vo[:, None], 'highpass=f=300,lowpass=f=4000')[:, 0]; mb = ffilter(mus, 'highpass=f=300,lowpass=f=4000').mean(1)
    on = ctrl_to_samples(act, n) > 0.5
    margin = 10 * math.log10((vb[on] ** 2).mean() / ((mb[on] ** 2).mean() + 1e-12)) if on.any() else None
    gap_mu = 10 * math.log10((mus[~on] ** 2).mean() + 1e-12) - 10 * math.log10((mus[on] ** 2).mean() + 1e-12)
    jumps = np.abs(np.diff(tot)).max()          # dB per ms
    rep.update({'master_gain_db': round(G, 2), 'integrated_lufs': I2, 'true_peak_dbtp': TP, 'lra': LRA,
                'voice_over_music_phoneband_db': round(margin, 1) if margin is not None else None,
                'music_gap_vs_speech_db': round(gap_mu, 1), 'max_gain_step_db_per_ms': round(float(jumps), 3),
                'music_gain_range_db': [round(float(tot.min()), 1), round(float(tot.max()), 1)]})
    return rep, base


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('spec'); ap.add_argument('--out', required=True)
    ap.add_argument('--mix', default='B'); ap.add_argument('--all-mixes', action='store_true'); A = ap.parse_args()
    spec = json.load(open(A.spec)); base = None; reps = []
    for m in (spec['mixes'] if A.all_mixes else [A.mix]):
        r, base = build(spec, A.out, m, base); reps.append(r); print(json.dumps({k: v for k, v in r.items() if k != 'voice_chunks'}))
    json.dump(reps, open(os.path.join(A.out, 'report.json'), 'w'), indent=1)
