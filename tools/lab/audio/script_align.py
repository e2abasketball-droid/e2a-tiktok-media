#!/usr/bin/env python3
"""E2A LAB — known-script word alignment from the audio alone (numpy + ffmpeg, 0 credits, no API call).

Use when a take exists but its TTS alignment / Scribe words were not saved. The script is KNOWN (the prompt minus the
[tags]); only the word timings are estimated. This is NOT speech recognition: it cannot tell whether the voice really said
the script (that still needs real STT, CLAUDE.md rule 8). The output is labelled `"align_source": "energy_dp_estimate"` so
nothing downstream can mistake it for TTS alignment or STT.

Method (10 ms frames, 16 kHz mono):
  1 speech envelope: RMS dB after an 80 Hz high-pass, 30 ms smoothing; speech mask = dB > max(p97 - 24, p10 + 10)
    (gaps < 60 ms closed, blips < 40 ms dropped)
  2 every word = one chunk [onset, next onset) = the word plus the silence after it; chunks tile the speech span
  3 dynamic programming over the chunk boundaries minimises
       duration   (log(voiced frames / expected))^2, expected = syllables * (speech frames / script syllables)
       boundary   a boundary should sit on a speech onset or an energy dip (local level vs +-60 ms max)
       punctuation  a word ending in . ! ? (or ,) should be followed by silence; a silence after an unpunctuated
                  word is allowed but costs a little; a chunk must not START in silence
  4 word start = first speech frame of the chunk, word end = last speech frame of the chunk

Validated against real ElevenLabs TTS alignment of corpus takes (`--validate`): median |start error| is reported per take.

  python3 tools/lab/audio/script_align.py --audio take.mp3 --text "The defense traps the ball. ..." --out take.words.json
  python3 tools/lab/audio/script_align.py --audio take.mp3 --prompt "[calm] The defense ..." --out w.json   # strips tags
  python3 tools/lab/audio/script_align.py --validate tools/lab/audio/take_corpus.json [--max-words 120]
"""
import argparse
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
SR = 16000
HOP = 0.01
SOURCE_LABEL = 'energy_dp_estimate'


def load16(path):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, dtype=np.float32).astype(np.float64)


def strip_tags(prompt):
    return re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', ' ', prompt)).strip()


def tokenize(text):
    return [t for t in re.split(r'\s+', strip_tags(text)) if re.search(r'[A-Za-z0-9]', t)]


def syllables(word):
    w = re.sub(r'[^a-z0-9]', '', word.lower())
    if not w:
        return 1
    if w.isdigit():
        return max(1, len(w))          # rough: "3" -> 1, "23" -> 2
    groups = re.findall(r'[aeiouy]+', re.sub(r'(?<=[aeiou])y(?=[aeiou])', '_', w))   # 'players' = pla-yers
    n = len(groups)
    if w.endswith('e') and n > 1 and not w.endswith(('le', 'ee', 'ye')):
        n -= 1
    if w.endswith(('ed',)) and n > 1 and not w.endswith(('ted', 'ded')):
        n -= 1
    return max(1, n)


def punct(word):
    t = word.rstrip('"\u201d\')')
    if t.endswith(('.', '!', '?')):
        return 2
    if t.endswith((',', ';', ':', '\u2014')):
        return 1
    return 0


def envelope(x):
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X[f < 80] = 0
    y = np.fft.irfft(X, n)
    h = int(HOP * SR)
    m = n // h
    fr = y[:m * h].reshape(m, h)
    db = 10 * np.log10(np.mean(fr ** 2, axis=1) + 1e-12)
    k = np.ones(3) / 3
    return np.convolve(db, k, mode='same')


def runs(mask):
    """[(start, end_exclusive, value)] of a boolean array."""
    if mask.size == 0:
        return []
    d = np.flatnonzero(np.diff(mask.astype(np.int8))) + 1
    edges = np.concatenate([[0], d, [mask.size]])
    return [(int(a), int(b), bool(mask[a])) for a, b in zip(edges[:-1], edges[1:])]


def speech_mask(db, drop_db=24.0):
    thr = max(np.percentile(db, 97) - drop_db, np.percentile(db, 10) + 10)
    m = db > thr
    for a, b, v in runs(m):            # close gaps < 60 ms
        if not v and b - a < 6 and a > 0 and b < m.size:
            m[a:b] = True
    for a, b, v in runs(m):            # drop blips < 40 ms
        if v and b - a < 4:
            m[a:b] = False
    return m, float(thr)


def align(x, text, drop_db=24.0, w_dur=1.0, w_bound=1.2, w_punct=2.5, w_lead=3.0, w_silnp=0.6, max_chunk_s=2.6):
    words = tokenize(text)
    N = len(words)
    if N == 0:
        raise ValueError('empty script')
    db = envelope(x)
    m, thr = speech_mask(db, drop_db)
    sp = np.flatnonzero(m)
    if sp.size == 0:
        raise ValueError('no speech detected')
    b0, bN = int(sp[0]), int(sp[-1]) + 1
    F = bN - b0
    mm = m[b0:bN]
    dd = db[b0:bN]
    cs = np.concatenate([[0], np.cumsum(mm)])
    # silence run ending just before index e (frames e-1, e-2, ... silent) and starting at s
    sil_end = np.zeros(F + 1, int)
    for i in range(1, F + 1):
        sil_end[i] = sil_end[i - 1] + 1 if not mm[i - 1] else 0
    sil_start = np.zeros(F + 1, int)
    for i in range(F - 1, -1, -1):
        sil_start[i] = sil_start[i + 1] + 1 if not mm[i] else 0
    # boundary cost: 0 on an onset after silence, else the local level vs the +-60 ms max (dip = cheap)
    pad = np.pad(dd, 6, mode='edge')
    locmax = np.max(np.lib.stride_tricks.sliding_window_view(pad, 13), axis=1)
    locmin = np.min(np.lib.stride_tricks.sliding_window_view(pad, 13), axis=1)
    dip = np.clip((dd - locmin) / np.maximum(locmax - locmin, 1.0), 0, 1)
    onset = np.zeros(F, bool)
    onset[1:] = mm[1:] & ~mm[:-1]
    bcost = np.where(onset, 0.0, np.where(mm, 0.3 + 0.7 * dip, 0.5))
    syl = np.array([syllables(w) for w in words], float)
    rate = cs[-1] / syl.sum()                              # speech frames per syllable
    exp = np.maximum(syl * rate, 4.0)
    pk = [punct(w) for w in words]
    Lmax = min(F, int(max_chunk_s / HOP))
    INF = 1e18
    D = np.full((N + 1, F + 1), INF)
    B = np.zeros((N + 1, F + 1), int)
    D[0, 0] = 0.0
    for k in range(N):
        prev = D[k]
        Lmin = 3
        for L in range(Lmin, Lmax + 1):
            s = np.arange(0, F + 1 - L)
            e = s + L
            base = prev[s]
            ok = base < INF
            if not ok.any():
                continue
            v = cs[e] - cs[s]
            c = w_dur * np.log((v + 1.0) / exp[k]) ** 2
            if k > 0:
                c = c + w_bound * bcost[s]
            c = c + w_lead * (np.minimum(sil_start[s], L) >= 3)
            tsil = np.minimum(sil_end[e], L)
            if k < N - 1:
                if pk[k] == 2:   # graded: a full stop prefers the longest available pause (up to 0.3 s)
                    c = c + w_punct * (0.5 * (tsil < 8) + 0.5 * (1 - np.minimum(tsil, 30) / 30.0))
                elif pk[k] == 1:
                    c = c + 0.5 * w_punct * (tsil < 4)
                else:
                    c = c + w_silnp * np.clip((tsil - 12) / 20.0, 0, 1)
            tot = base + c
            cur = D[k + 1, e]
            better = ok & (tot < cur)
            D[k + 1, e[better]] = tot[better]
            B[k + 1, e[better]] = s[better]
    if D[N, F] >= INF:
        raise ValueError('alignment failed (script too long for the audio?)')
    bounds = [F]
    e = F
    for k in range(N, 0, -1):
        e = B[k, e]
        bounds.append(e)
    bounds = bounds[::-1]
    out = []
    for k in range(N):
        s, e = bounds[k], bounds[k + 1]
        idx = np.flatnonzero(mm[s:e])
        a = s + (idx[0] if idx.size else 0)
        z = s + (idx[-1] + 1 if idx.size else e - s)
        out.append({'text': words[k], 'type': 'word', 'start': round((b0 + a) * HOP, 3), 'end': round((b0 + z) * HOP, 3)})
    return {'align_source': SOURCE_LABEL,
            'note': 'Known-script energy alignment (script_align.py). NOT TTS alignment, NOT STT: it does not prove what was spoken.',
            'speech_threshold_db': round(thr, 1), 'cost': round(float(D[N, F]), 2), 'words': out}


def validate(corpus_path, max_words=120, **kw):
    sys.path.insert(0, HERE)
    from take_metrics import clean_words
    C = json.load(open(corpus_path))
    res = []
    for t in C['takes']:
        if t.get('align_source') == SOURCE_LABEL:
            continue                                    # never validate the aligner against itself
        a = t['audio'] if os.path.isabs(t['audio']) else os.path.join(ROOT, t['audio'])
        w = t['words'] if os.path.isabs(t['words']) else os.path.join(ROOT, t['words'])
        if not (os.path.exists(a) and os.path.exists(w)):
            continue
        ref = clean_words(json.load(open(w)))
        if len(ref) > max_words:
            continue
        x = load16(a)
        est = align(x, ' '.join(r['text'] for r in ref), **kw)['words']
        if len(est) != len(ref):
            res.append({'id': t['id'], 'error': f'token mismatch {len(est)} vs {len(ref)}'})
            continue
        ds = np.array([e['start'] - r['start'] for e, r in zip(est, ref)])
        de = np.array([e['end'] - r['end'] for e, r in zip(est, ref)])
        res.append({'id': t['id'], 'words': len(ref), 'median_abs_start_ms': round(float(np.median(np.abs(ds))) * 1000),
                    'p90_abs_start_ms': round(float(np.percentile(np.abs(ds), 90)) * 1000),
                    'median_abs_end_ms': round(float(np.median(np.abs(de))) * 1000),
                    'within_100ms': round(float(np.mean(np.abs(ds) <= 0.1)), 2)})
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--audio'); ap.add_argument('--text'); ap.add_argument('--prompt'); ap.add_argument('--out')
    ap.add_argument('--validate'); ap.add_argument('--max-words', type=int, default=120); ap.add_argument('--json')
    a = ap.parse_args(argv)
    if a.validate:
        r = validate(a.validate, a.max_words)
        if a.json:
            json.dump(r, open(a.json, 'w'), indent=1)
        print(json.dumps(r, indent=1))
        return 0
    if not a.audio or not (a.text or a.prompt):
        ap.error('give --audio and --text/--prompt, or --validate corpus.json')
    r = align(load16(a.audio), a.text or a.prompt)
    if a.out:
        json.dump(r, open(a.out, 'w'), indent=1)
    print(' '.join(f"{w['text']}@{w['start']:.2f}-{w['end']:.2f}" for w in r['words']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
