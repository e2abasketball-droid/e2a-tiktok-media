#!/usr/bin/env python3
"""E2A MDS v1 — audio-visual sync analyser (module `audio`).

Analyses a voice stem (+ optional music stem) and emits `syncmap.json` with typed visual cues that Remotion reads via
`template/src/mds/audio/useSyncCue.ts`.

  * speech segments (energy VAD) and, with STT words, the word-timing offset vs this audio (cross-correlation)
  * pauses: > 0.6 s inside a phrase and > 2.9 s anywhere (owner rule "no silence > ~2.9 s") are flagged
  * energy / brightness changes (RMS + spectral centroid deltas)
  * stressed words (energy peak of each word vs its +-3 s neighbourhood, content words only)
  * music: spectral-flux onsets (numpy), autocorrelation tempo, beat grid, downbeat estimate (low-band flux)
  * cues: title_in, stat_reveal, screen, basket, visual_hit, scene_change, photo_reveal, product_in, logo_in, logo_out.
    Auto-suggested from the words, or given by a plan ({"cues":[{"type","at_phrase"|"at_word"|"t", "which"}]}).
    A cue snaps to the nearest beat/onset within tolerance ONLY if the snapped time stays on its word.

  python3 tools/mds/mds_audio_sync.py --voice V.wav [--music M.wav] [--words stt.json] [--plan plan.json]
      [--window 0:15] [--fps 30] --out syncmap.json
"""
import argparse, json, re, subprocess

import numpy as np

SR = 22050
HOP = 256  # 11.6 ms
NFFT = 1024
STOP = {'the', 'a', 'an', 'of', 'to', 'in', 'on', 'at', 'for', 'and', 'or', 'but', 'with', 'from', 'by', 'he', 'she', 'it',
        'is', 'are', 'was', 'if', 'that', 'this', 'as', "that's", "it's", 'can', 'his', 'her', 'its', 'one', 'now', 'like',
        'into', 'than', 'then', 'there', 'be', 'we', 'you', 'they', 'them', 'our', 'your'}
CUE_TYPES = ['title_in', 'stat_reveal', 'screen', 'basket', 'visual_hit', 'scene_change', 'photo_reveal', 'product_in',
             'logo_in', 'logo_out']


def load(path, sr=SR, window=None):
    cmd = ['ffmpeg', '-v', 'error']
    if window:
        cmd += ['-ss', str(window[0]), '-t', str(window[1] - window[0])]
    cmd += ['-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).astype(np.float64)


def frames(x, hop=HOP, n=NFFT):
    pad = np.concatenate([np.zeros(n // 2), x, np.zeros(n)])
    m = 1 + (len(x)) // hop
    idx = np.arange(n)[None, :] + hop * np.arange(m)[:, None]
    return pad[idx]


def stft_mag(x):
    f = frames(x) * np.hanning(NFFT)[None, :]
    return np.abs(np.fft.rfft(f, axis=1))


def rms_db(x, hop=HOP):
    f = frames(x, hop, NFFT)
    return 20 * np.log10(np.sqrt((f ** 2).mean(1)) + 1e-9)


def smooth(v, n):
    if n <= 1:
        return v
    k = np.hanning(n + 2)[1:-1]; k /= k.sum()
    return np.convolve(v, k, mode='same')


def tt(i, hop=HOP, sr=SR):
    return i * hop / sr


# ---------------------------------------------------------------- speech
def vad(x, sr=SR, floor_db=-45.0, rel_db=32.0, min_gap=0.12, min_seg=0.08):
    db = smooth(rms_db(x), 3)
    thr = max(floor_db, np.percentile(db, 97) - rel_db)
    on = db > thr
    segs, i, n = [], 0, len(on)
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]:
                j += 1
            segs.append([tt(i), tt(j)]); i = j
        else:
            i += 1
    merged = []
    for s in segs:
        if merged and s[0] - merged[-1][1] < min_gap:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    return [[round(a, 3), round(b, 3)] for a, b in merged if b - a >= min_seg], float(thr)


def word_alignment(words, segs, dur, search=1.5, res=0.01, scales=(0.85, 1.20, 0.005)):
    """Affine map t' = scale * t + offset that best fits the STT word activity onto the speech segments of THIS audio
    (Jaccard of the two activity masks). Finds plain offsets and also time-stretched or re-processed takes
    (e.g. a voice processed after the STT). Returns (scale, offset, score)."""
    n = int(dur / res) + 1
    a = np.zeros(n, bool)
    for s, e in segs:
        a[int(s / res):int(e / res)] = True
    best = (-1.0, 1.0, 0.0)
    for sc in np.arange(scales[0], scales[1] + 1e-9, scales[2]):
        b = np.zeros(n + int(2 * search / res) + 2, bool)
        base = int(search / res)
        for w in words:
            i0, i1 = int(w['start'] * sc / res) + base, int(w['end'] * sc / res) + base
            if i0 < len(b):
                b[i0:min(len(b), i1)] = True
        for k in range(-base, base + 1):
            seg = b[base - k: base - k + n]
            if len(seg) < n:
                seg = np.pad(seg, (0, n - len(seg)))
            inter = np.count_nonzero(a & seg); uni = np.count_nonzero(a | seg)
            j = inter / uni if uni else 0
            if j > best[0]:
                best = (j, float(sc), k * res)
    return round(best[1], 4), round(best[2], 3), round(best[0], 4)


def align_phrases_to_segments(words, segs, gap=0.25, max_run=3):
    """Piecewise alignment for voices that were re-timed after the STT (pauses edited, chunks stretched).
    Phrases (raw words split at pauses > gap) are matched monotonically to runs of speech segments of THIS audio with
    a DP (one phrase -> 1..3 segments, or 2..3 phrases -> 1 segment); cost = |log duration ratio| vs the median
    ratio. Inside each match times are mapped linearly. Word order and relative timing inside a phrase are kept.
    Returns (aligned words, report)."""
    if not words or not segs:
        return words, {'method': 'none'}
    ph, cur = [], [0]
    for i in range(1, len(words)):
        if words[i]['start'] - words[i - 1]['end'] > gap:
            ph.append(cur); cur = []
        cur.append(i)
    ph.append(cur)
    P = [(words[p[0]]['start'], words[p[-1]]['end']) for p in ph]
    S = [tuple(x) for x in segs]
    ratio = (S[-1][1] - S[0][0]) / max(1e-6, P[-1][1] - P[0][0])
    INF = 1e18
    n, m = len(P), len(S)
    dp = np.full((n + 1, m + 1), INF); bk = {}
    dp[0, 0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if dp[i, j] >= INF:
                continue
            moves = [(1, k) for k in range(1, max_run + 1)] + [(k, 1) for k in range(2, max_run + 1)]
            for di, dj in moves:
                if i + di > n or j + dj > m:
                    continue
                pd = P[i + di - 1][1] - P[i][0]; sd = S[j + dj - 1][1] - S[j][0]
                c = abs(np.log(max(1e-3, sd) / max(1e-3, pd * ratio))) * (1 + 0.1 * (di + dj - 2))
                if dp[i, j] + c < dp[i + di, j + dj]:
                    dp[i + di, j + dj] = dp[i, j] + c; bk[(i + di, j + dj)] = (i, j)
    if dp[n, m] >= INF:
        return words, {'method': 'failed'}
    path, ij = [], (n, m)
    while ij != (0, 0):
        pij = bk[ij]; path.append((pij, ij)); ij = pij
    path.reverse()
    out = [dict(w) for w in words]
    matches = []
    for (i0, j0), (i1, j1) in path:
        p0, p1 = P[i0][0], P[i1 - 1][1]; s0, s1 = S[j0][0], S[j1 - 1][1]
        k = (s1 - s0) / max(1e-6, p1 - p0)
        for pi in range(i0, i1):
            for wi in ph[pi]:
                out[wi]['start'] = round(s0 + (words[wi]['start'] - p0) * k, 3)
                out[wi]['end'] = round(s0 + (words[wi]['end'] - p0) * k, 3)
        matches.append({'phrases': [i0, i1], 'segments': [j0, j1], 'stretch': round(k, 3)})
    return out, {'method': 'phrase_dp', 'cost': round(float(dp[n, m]), 3), 'global_ratio': round(ratio, 4), 'matches': matches}


def _jac(ws, segs, dur, res=0.01):
    n = int(dur / res) + 1
    a = np.zeros(n, bool); b = np.zeros(n, bool)
    for s_, e in segs:
        a[int(s_ / res):int(e / res)] = True
    for w in ws:
        b[max(0, int(w['start'] / res)):max(0, int(w['end'] / res))] = True
    return round(np.count_nonzero(a & b) / max(1, np.count_nonzero(a | b)), 4)


def pauses_from_words(words, inside_max=0.6, any_max=2.9, dur=None):
    out = []
    for w, nx in zip(words, words[1:]):
        g = nx['start'] - w['end']
        if g < 0.15:
            continue
        inside = not re.search(r'[.!?,;:]["\')]*$', w['text'])
        flag = None
        if g > any_max:
            flag = 'silence_over_2.9s'
        elif inside and g > inside_max:
            flag = 'pause_inside_phrase'
        out.append({'start': round(w['end'], 3), 'end': round(nx['start'], 3), 'dur': round(g, 3), 'inside_phrase': inside,
                    'after': w['text'], 'flag': flag})
    if dur is not None and words:
        for s, e, where in ((0.0, words[0]['start'], 'head'), (words[-1]['end'], dur, 'tail')):
            if e - s > any_max:
                out.append({'start': round(s, 3), 'end': round(e, 3), 'dur': round(e - s, 3), 'inside_phrase': False,
                            'after': where, 'flag': 'silence_over_2.9s'})
    return out


def pauses_from_segs(segs, any_max=2.9, inside_max=0.6):
    out = []
    for a, b in zip(segs, segs[1:]):
        g = b[0] - a[1]
        if g >= 0.15:
            out.append({'start': a[1], 'end': b[0], 'dur': round(g, 3), 'inside_phrase': None, 'after': None,
                        'flag': 'silence_over_2.9s' if g > any_max else ('long_pause' if g > inside_max else None)})
    return out


def energy_brightness_events(x, thr_db=6.0, thr_cent=0.45, win=1.5):
    mag = stft_mag(x)
    db = smooth(rms_db(x), 9)
    freqs = np.fft.rfftfreq(NFFT, 1 / SR)
    cen = (mag * freqs[None, :]).sum(1) / (mag.sum(1) + 1e-9)
    active = db > (np.percentile(db, 97) - 30)
    cen = np.where(active, cen, np.nan)
    L = int(win * SR / HOP)
    ev = []

    def means(v, i):
        a, b = v[max(0, i - L):i], v[i:i + L]
        if np.all(np.isnan(a)) or np.all(np.isnan(b)):
            return None
        return np.nanmean(a), np.nanmean(b)

    step = max(1, L // 4)
    for i in range(L, len(db) - L, step):
        m = means(np.where(active, db, np.nan), i)
        c = means(cen, i)
        if m and abs(m[1] - m[0]) > thr_db:
            ev.append({'t': round(tt(i), 3), 'kind': 'energy_up' if m[1] > m[0] else 'energy_down', 'delta_db': round(m[1] - m[0], 2)})
        if c and c[0] > 0 and abs(c[1] / c[0] - 1) > thr_cent:
            ev.append({'t': round(tt(i), 3), 'kind': 'bright_up' if c[1] > c[0] else 'bright_down', 'ratio': round(c[1] / c[0], 3)})
    # keep the strongest event per kind within 1.5 s
    ev.sort(key=lambda e: e['t'])
    kept = []
    for e in ev:
        k = abs(e.get('delta_db', 0)) + abs(e.get('ratio', 1) - 1) * 10
        if kept and kept[-1]['kind'] == e['kind'] and e['t'] - kept[-1]['t'] < 1.5:
            if k > kept[-1]['_k']:
                kept[-1] = {**e, '_k': k}
        else:
            kept.append({**e, '_k': k})
    for e in kept:
        e.pop('_k')
    return kept


def stressed_words(x, words, z_min=0.7, per_10s=3):
    db = rms_db(x)
    out = []
    peaks = []
    for w in words:
        a, b = int(w['start'] * SR / HOP), max(int(w['start'] * SR / HOP) + 1, int(w['end'] * SR / HOP))
        seg = db[a:b]
        peaks.append(float(seg.max()) if len(seg) else -120.0)
    peaks = np.array(peaks)
    for i, w in enumerate(words):
        n = re.sub(r"[^a-z0-9']", '', w['text'].lower())
        if n in STOP or len(n) < 3 or (w['end'] - w['start']) < 0.14:
            continue
        nb = [j for j, v in enumerate(words) if abs(v['start'] - w['start']) <= 3.0 and j != i]
        if len(nb) < 3:
            continue
        mu, sd = peaks[nb].mean(), peaks[nb].std() + 0.5
        z = (peaks[i] - mu) / sd
        dur_bonus = min(0.6, max(0, (w['end'] - w['start']) - 0.3))
        score = z + dur_bonus
        if score >= z_min:
            out.append({'word': w['text'], 'index': i, 't': w['start'], 'end': w['end'], 'z': round(float(score), 2)})
    # density cap
    out.sort(key=lambda s: -s['z'])
    kept = []
    for s in out:
        if sum(1 for k in kept if abs(k['t'] - s['t']) < 10) < per_10s:
            kept.append(s)
    return sorted(kept, key=lambda s: s['t'])


# ---------------------------------------------------------------- music
def onset_envelope(x):
    mag = np.log1p(100 * stft_mag(x))
    flux = np.maximum(0, np.diff(mag, axis=0, prepend=mag[:1])).sum(1)
    freqs = np.fft.rfftfreq(NFFT, 1 / SR)
    low = np.maximum(0, np.diff(mag[:, freqs < 150], axis=0, prepend=mag[:1, freqs < 150])).sum(1)
    return flux, low


def pick_onsets(x, flux, delta=0.08, min_ioi=0.05):
    env = flux / (flux.max() + 1e-9)
    med = np.array([np.median(env[max(0, i - 8):i + 8]) for i in range(len(env))])
    cand = [i for i in range(1, len(env) - 1) if env[i] >= env[i - 1] and env[i] > env[i + 1] and env[i] > med[i] + delta]
    # refine each onset in the time domain (abs envelope rise), +-1.5 hops
    ab = np.abs(x)
    k = int(0.002 * SR) or 1
    envt = np.convolve(ab, np.ones(k) / k, mode='same')
    out = []
    for i in cand:
        c = int(tt(i) * SR)
        a, b = max(0, c - int(1.5 * HOP) - NFFT // 2), min(len(x) - 1, c + int(1.5 * HOP))
        if b - a < 4:
            continue
        seg = envt[a:b]
        d = np.diff(seg)
        j = int(np.argmax(d))
        t = (a + j) / SR
        if out and t - out[-1][0] < min_ioi:
            if env[i] > out[-1][1]:
                out[-1] = (t, env[i])
            continue
        out.append((t, float(env[i])))
    return [{'t': round(t, 4), 'strength': round(s, 3)} for t, s in out]


def tempo_beats(flux, low, dur, bpm_range=(70, 180)):
    env = flux - smooth(flux, 33)
    env = np.maximum(env, 0)
    if env.max() <= 0:
        return None
    env = env / env.max()
    fr = SR / HOP
    ac = np.correlate(env, env, mode='full')[len(env) - 1:]
    lags = np.arange(len(ac))
    lo, hi = int(fr * 60 / bpm_range[1]), int(fr * 60 / bpm_range[0])
    if hi >= len(ac):
        return None
    bpms = 60 * fr / lags[lo:hi + 1]
    prior = np.exp(-0.5 * (np.log2(bpms / 120.0) / 0.9) ** 2)
    score = ac[lo:hi + 1] * prior
    lag = lo + int(np.argmax(score))
    # parabolic refinement
    if lo < lag < hi:
        y0, y1, y2 = ac[lag - 1], ac[lag], ac[lag + 1]
        den = y0 - 2 * y1 + y2
        lagf = lag + (0.5 * (y0 - y2) / den if den else 0)
    else:
        lagf = float(lag)
    period = lagf / fr
    # phase: maximise onset energy on the comb
    best, ph = -1, 0.0
    for p in np.arange(0, period, 0.005):
        idx = (np.arange(p, dur, period) * fr).astype(int)
        idx = idx[idx < len(env)]
        s = env[idx].sum()
        if s > best:
            best, ph = s, p
    beats = list(np.arange(ph, dur, period))
    # snap each beat to a local onset peak (+-35 ms)
    w = int(0.035 * fr)
    snapped = []
    for b in beats:
        i = int(b * fr)
        a, c = max(0, i - w), min(len(env), i + w + 1)
        j = a + int(np.argmax(env[a:c])) if c > a else i
        snapped.append(j / fr if env[j] > 0.15 else b)
    # downbeat: phase (of 4) with the strongest low-band flux
    lowr = low / (low.max() + 1e-9)
    sums = [sum(lowr[min(len(lowr) - 1, int(b * fr))] for b in snapped[k::4]) for k in range(4)]
    k0 = int(np.argmax(sums))
    conf = float(sorted(sums)[-1] / (sorted(sums)[-2] + 1e-9)) if len(sums) > 1 else 1.0
    return {'tempo_bpm': round(60 / period, 2), 'period_s': round(period, 4), 'beats': [round(b, 3) for b in snapped],
            'downbeats': [round(b, 3) for b in snapped[k0::4]], 'downbeat_confidence': round(conf, 2)}


# ---------------------------------------------------------------- cues
def norm(t):
    return re.sub(r"[^a-z0-9%$']", '', t.lower())


def find_phrase(words, phrase, occurrence=1):
    toks = [norm(t) for t in phrase.split()]
    hit = 0
    for i in range(len(words) - len(toks) + 1):
        if all(norm(words[i + j]['text']) == toks[j] for j in range(len(toks))):
            hit += 1
            if hit == occurrence:
                return i, i + len(toks) - 1
    return None


NUMW = {'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'twenty', 'thirty', 'hundred', 'million'}


def auto_plan(words, stressed, dur):
    plan = []
    if not words:
        return plan
    sent_starts = [0] + [i + 1 for i, w in enumerate(words[:-1]) if re.search(r'[.!?]["\')]*$', w['text'])]
    # title_in: the first stressed content word of the 2nd sentence (after the hook), else sentence 2 start
    s2 = sent_starts[1] if len(sent_starts) > 1 else 0
    st = [s for s in stressed if s['index'] >= s2]
    plan.append({'type': 'title_in', 'word_index': st[0]['index'] if st else s2, 'why': 'first stressed word after the hook'})
    for i, w in enumerate(words):
        n = norm(w['text'])
        if re.fullmatch(r'\$?\d+([.,]\d+)?(%|st|nd|rd|th)?', n) or (n in NUMW and n != 'one'):
            plan.append({'type': 'stat_reveal', 'word_index': i, 'why': 'number in the voice'})
        if n.startswith('screen') and not n.startswith('screener'):
            plan.append({'type': 'screen', 'word_index': i, 'why': 'word "screen"'})
        if n in ('basket', 'rim', 'hoop'):
            plan.append({'type': 'basket', 'word_index': i, 'why': f'word "{w["text"]}"'})
    for s in sent_starts[1:]:
        if s < len(words) and words[s]['start'] - words[s - 1]['end'] >= 0.3:
            plan.append({'type': 'scene_change', 'word_index': s, 'why': 'sentence start after a pause'})
    for s in stressed:
        plan.append({'type': 'visual_hit', 'word_index': s['index'], 'why': f'stressed word z={s["z"]}'})
    plan.append({'type': 'logo_in', 't': max(0.0, dur - 2.5), 'why': 'end card'})
    plan.append({'type': 'logo_out', 't': max(0.0, dur - 0.2), 'why': 'end'})
    return plan


def resolve_plan(plan, words, grid, tol, fps):
    cues = []
    for p in plan:
        typ = p['type']
        if typ not in CUE_TYPES:
            raise ValueError(f'unknown cue type {typ}')
        wi, which = p.get('word_index'), p.get('which', 'start')
        if 'at_phrase' in p:
            r = find_phrase(words, p['at_phrase'], p.get('occurrence', 1))
            if r is None:
                cues.append({'type': typ, 'error': f"phrase not found: {p['at_phrase']}"}); continue
            wi = r[0] if which == 'start' else r[1]
        elif 'at_word' in p:
            r = find_phrase(words, p['at_word'], p.get('occurrence', 1))
            if r is None:
                cues.append({'type': typ, 'error': f"word not found: {p['at_word']}"}); continue
            wi = r[0]
        if wi is not None:
            w = words[wi]
            t0 = w['start'] if which == 'start' else w['end']
            lo, hi = w['start'] - 0.06, w['end']
        else:
            t0 = float(p['t']); lo, hi = t0 - tol, t0 + tol
            w = None
        t0 += p.get('offset', 0.0)
        snap = None
        if grid and p.get('snap', True):
            pri = {'downbeat': 0, 'beat': 1, 'onset': 2}
            ok = [g for g in grid if abs(g['t'] - t0) <= tol and lo <= g['t'] <= hi]
            if ok:
                snap = min(ok, key=lambda g: (pri[g['kind']], abs(g['t'] - t0)))
        t = snap['t'] if snap else t0
        c = {'type': typ, 't': round(t, 3), 'frame': int(round(t * fps)), 'source': 'plan' if 'why' not in p else 'auto',
             'why': p.get('why'), 'snapped_to': snap['kind'] if snap else None,
             'snap_delta_ms': round((t - t0) * 1000, 1) if snap else 0.0}
        if w is not None:
            c.update({'word': w['text'], 'word_index': wi, 'word_start': w['start'], 'word_end': w['end']})
        cues.append(c)
    cues.sort(key=lambda c: (c.get('t', 1e9), c['type']))
    # index per type (useSyncCue(syncmap, type, index))
    cnt = {}
    for c in cues:
        if 't' in c:
            c['index'] = cnt.get(c['type'], 0); cnt[c['type']] = c['index'] + 1
    return cues


def waveform(x, fps, dur):
    n = int(round(dur * fps))
    per = len(x) / max(1, n)
    pk = [float(np.abs(x[int(i * per):int((i + 1) * per)]).max()) if int((i + 1) * per) > int(i * per) else 0.0 for i in range(n)]
    m = max(pk) or 1.0
    return [round(v / m, 3) for v in pk]


def analyse(voice, music=None, words=None, plan=None, window=None, fps=30, tol=0.08, auto_offset=True, offset=None,
            voice_sig=None, music_sig=None, refine=True):
    x = voice_sig if voice_sig is not None else load(voice, window=window)
    dur = len(x) / SR
    segs, thr = vad(x)
    res = {'meta': {'tool': 'mds_audio_sync.py v1', 'fps': fps, 'duration': round(dur, 3), 'voice': voice, 'music': music,
                    'window': window, 'vad_threshold_db': round(thr, 1), 'snap_tolerance_s': tol},
           'speech': segs}
    ws = []
    if words:
        ws = [dict(w) for w in words]
        if offset is not None or not auto_offset:
            scale, off, score = 1.0, offset or 0.0, None
        else:
            scale, off, score = word_alignment(ws, segs, dur)
        for w in ws:
            w['start'] = round(w['start'] * scale + off, 3); w['end'] = round(w['end'] * scale + off, 3)
        res['meta'].update({'word_offset_s': off, 'word_scale': scale, 'word_alignment_jaccard': score})
        if score is not None and refine:
            raw = [dict(w) for w in words]
            fine, _ = vad(x, min_gap=0.05, min_seg=0.04)  # finer segments give the DP more boundaries to choose from
            al, rep = align_phrases_to_segments(raw, fine, max_run=5)
            if rep.get('method') == 'phrase_dp' and _jac(al, segs, dur) > _jac(ws, segs, dur):
                ws = al
                res['meta']['phrase_alignment'] = rep
        res['words'] = ws
        # alignment quality: Jaccard of word activity vs speech segments after alignment
        res['meta']['aligned_jaccard'] = _jac(ws, segs, dur)
        res['pauses'] = pauses_from_words(ws, dur=dur)
        res['stressed'] = stressed_words(x, ws)
    else:
        res['pauses'] = pauses_from_segs(segs)
        res['stressed'] = []
    res['flags'] = [p for p in res['pauses'] if p['flag']]
    res['energy_events'] = energy_brightness_events(x)
    grid = []
    if music or music_sig is not None:
        m = music_sig if music_sig is not None else load(music, window=window)
        flux, low = onset_envelope(m)
        on = pick_onsets(m, flux)
        tb = tempo_beats(flux, low, len(m) / SR)
        res['music'] = {'onsets': on, **(tb or {})}
        grid = ([{'t': b, 'kind': 'downbeat'} for b in (tb or {}).get('downbeats', [])] +
                [{'t': b, 'kind': 'beat'} for b in (tb or {}).get('beats', []) if b not in (tb or {}).get('downbeats', [])] +
                [{'t': o['t'], 'kind': 'onset'} for o in on if o['strength'] > 0.5])
        res['waveform_music'] = waveform(m, fps, dur)
    res['waveform_voice'] = waveform(x, fps, dur)
    p = plan if plan is not None else auto_plan(ws, res['stressed'], dur)
    res['cues'] = resolve_plan(p, ws, grid, tol, fps)
    res['report'] = {'speech_segments': len(segs), 'pauses_flagged': len(res['flags']),
                     'stressed': [s['word'] for s in res['stressed']],
                     'tempo_bpm': res.get('music', {}).get('tempo_bpm'),
                     'cues': {t: sum(1 for c in res['cues'] if c['type'] == t) for t in CUE_TYPES},
                     'cues_snapped': sum(1 for c in res['cues'] if c.get('snapped_to'))}
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--voice', required=True); ap.add_argument('--music'); ap.add_argument('--words'); ap.add_argument('--plan')
    ap.add_argument('--window', help='a:b seconds of the stems to analyse (times re-based to 0)')
    ap.add_argument('--word-window', help='a:b seconds of the WORD timeline that correspond to the window (before offset)')
    ap.add_argument('--offset', type=float, help='fixed word offset (s); default = estimated')
    ap.add_argument('--fps', type=int, default=30); ap.add_argument('--tol', type=float, default=0.08)
    ap.add_argument('--out', required=True)
    ap.add_argument('--words-out', help='write the words aligned to THIS audio ({"words":[...]}, Scribe format)')
    a = ap.parse_args(argv)
    win = tuple(float(v) for v in a.window.split(':')) if a.window else None
    words = None
    if a.words:
        d = json.load(open(a.words))
        words = [{'text': w['text'], 'start': float(w['start']), 'end': float(w['end'])} for w in (d['words'] if isinstance(d, dict) else d)
                 if w.get('type', 'word') == 'word']
        if win:
            ww = tuple(float(v) for v in a.word_window.split(':')) if a.word_window else win
            words = [{**w, 'start': w['start'] - win[0], 'end': w['end'] - win[0]} for w in words if w['start'] >= ww[0] and w['end'] <= ww[1]]
    plan = json.load(open(a.plan))['cues'] if a.plan else None
    res = analyse(a.voice, a.music, words, plan, win, a.fps, a.tol, offset=a.offset)
    json.dump(res, open(a.out, 'w'), indent=1)
    if a.words_out and res.get('words'):
        json.dump({'words': [{**w, 'type': 'word'} for w in res['words']], 'aligned_by': 'mds_audio_sync.py',
                   'alignment': {k: res['meta'].get(k) for k in ('word_scale', 'word_offset_s', 'word_alignment_jaccard', 'aligned_jaccard', 'phrase_alignment')},
                   'source': a.words, 'audio': a.voice}, open(a.words_out, 'w'), indent=1)
    r = res['report']
    print(f"dur={res['meta']['duration']} offset={res['meta'].get('word_offset_s')} scale={res['meta'].get('word_scale')} jac={res['meta'].get('word_alignment_jaccard')} aligned_jac={res['meta'].get('aligned_jaccard')} speech={r['speech_segments']} "
          f"flags={r['pauses_flagged']} tempo={r['tempo_bpm']} snapped={r['cues_snapped']}")
    print('stressed:', ', '.join(r['stressed']))
    for c in res['cues']:
        print(f"  {c['type']:12s} t={c.get('t')} f={c.get('frame')} word={c.get('word')} snap={c.get('snapped_to')} {c.get('snap_delta_ms')}ms  {c.get('why') or c.get('error')}")
    for f in res['flags']:
        print('  FLAG', f)
    return res


if __name__ == '__main__':
    main()
