#!/usr/bin/env python3
"""E2A LAB — measure narration takes (numpy + ffmpeg only, no API call) to derive narration-style targets from data.

Per take (audio + words JSON with take-time word timings):
  wpm               words / (last word end - first word start) * 60 (tags excluded)
  artic_wpm         words / speaking time without gaps >= 0.25 s (articulation rate)
  pauses            inter-word gaps by the punctuation before them (comma / full_stop / question / exclaim / none):
                    count, median, p90 (s); share of in-phrase gaps > 0.18 s (interruptions)
  pitch             F0 by normalised autocorrelation (16 kHz, 40 ms / 10 ms, 60-400 Hz): median Hz, std and p10-p90 range
                    in semitones (= melodic variation), on voiced frames only
  endings           per sentence: median F0 of the last 35 % of the final word minus the sentence median (st);
                    negative = falling (authoritative close), positive = rising (question / suspense)
  word_level        per-word RMS (dB, speech band) p90-p10 = emphasis contrast; std of phrase level = energy shifts

  python3 tools/lab/audio/take_metrics.py --take a.mp3 --words a.words.json [--json out.json]
  python3 tools/lab/audio/take_metrics.py --corpus tools/lab/audio/take_corpus.json --json out.json --md out.md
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
WIN = 0.04


def load16(path):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, dtype=np.float32).astype(np.float64)


def clean_words(W):
    """Spoken words only: drops spacing items, zero-length items and eleven_v4 direction tags aligned as words
    ('[calm,' 'clear' 'tone]' -> dropped)."""
    W = W['words'] if isinstance(W, dict) else W
    out, in_tag = [], False
    for w in W:
        if isinstance(w, list):           # [text, start, end]
            w = {'text': w[0], 'start': w[1], 'end': w[2]}
        t = str(w.get('text', w.get('w', w.get('word', '')))).strip()
        if w.get('type', 'word') != 'word' or not t:
            continue
        if t.startswith('['):
            in_tag = True
        if in_tag:
            if ']' in t:
                in_tag = False
            continue
        s = float(w.get('start', w.get('s', 0)))
        e = float(w.get('end', w.get('e', s)))
        if e <= s:
            continue
        out.append({'text': t, 'start': s, 'end': e})
    return out


def f0_track(x, sr=SR, fmin=60.0, fmax=400.0, thr=0.45):
    """F0 per 10 ms frame (Hz, 0 = unvoiced) by normalised autocorrelation with parabolic peak refinement."""
    h, w = int(HOP * sr), int(WIN * sr)
    n = max(0, (len(x) - w) // h)
    if n == 0:
        return np.zeros(0), np.zeros(0)
    idx = np.arange(n)[:, None] * h + np.arange(w)[None, :]
    fr = x[idx] * np.hanning(w)[None, :]
    fr = fr - fr.mean(axis=1, keepdims=True)
    e = np.sum(fr ** 2, axis=1)
    N = 1 << int(np.ceil(np.log2(2 * w)))
    F = np.fft.rfft(fr, N, axis=1)
    ac = np.fft.irfft(np.abs(F) ** 2, N, axis=1)[:, :w]
    ac = ac / (ac[:, :1] + 1e-12)
    lo, hi = int(sr / fmax), min(int(sr / fmin), w - 2)
    seg = ac[:, lo:hi]
    k = np.argmax(seg, axis=1)
    pk = seg[np.arange(n), k]
    lag = (k + lo).astype(float)
    # parabolic refinement
    i = (k + lo).clip(1, w - 2)
    a, b, c = ac[np.arange(n), i - 1], ac[np.arange(n), i], ac[np.arange(n), i + 1]
    den = a - 2 * b + c
    ok = np.abs(den) > 1e-9
    lag = lag + np.divide(0.5 * (a - c), den, out=np.zeros_like(den), where=ok)
    edb = 10 * np.log10(e + 1e-14)
    voiced = (pk > thr) & (edb > np.percentile(edb, 95) - 30)
    f0 = np.where(voiced, sr / np.maximum(lag, 1), 0.0)
    return f0, edb


def st(x, ref):
    return 12 * np.log2(np.maximum(x, 1e-6) / ref)


def gap_kind(word_text):
    t = word_text.rstrip('"\u201d\'')
    if t.endswith('?'):
        return 'question'
    if t.endswith('!'):
        return 'exclaim'
    if t.endswith('.'):
        return 'full_stop'
    if t.endswith((',', ';', ':', '\u2014', '-')):
        return 'comma'
    return 'none'


def measure(audio, words):
    x = load16(audio) if isinstance(audio, str) else audio
    W = clean_words(words) if not (isinstance(words, list) and words and set(words[0]) == {'text', 'start', 'end'}) else words
    if len(W) < 5:
        raise ValueError('need >= 5 spoken words')
    span = W[-1]['end'] - W[0]['start']
    gaps = [(a, b['start'] - a['end']) for a, b in zip(W, W[1:])]
    speak = span - sum(g for _, g in gaps if g >= 0.25)
    pauses = {}
    for a, g in gaps:
        pauses.setdefault(gap_kind(a['text']), []).append(max(g, 0.0))
    pst = {k: {'n': len(v), 'median_s': round(float(np.median(v)), 3), 'p90_s': round(float(np.percentile(v, 90)), 3)}
           for k, v in pauses.items()}
    inphrase = pauses.get('none', [])
    interrupt = float(np.mean(np.array(inphrase) > 0.18)) if inphrase else 0.0
    f0, edb = f0_track(x)
    v = f0[f0 > 0]
    med = float(np.median(v)) if v.size else float('nan')
    if v.size:   # octave-error folding: autocorrelation jumps to 2x / 0.5x F0 at weak word ends
        s0 = st(np.maximum(f0, 1e-6), med)
        f0 = np.where(f0 > 0, np.where(s0 > 9, f0 / 2, np.where(s0 < -9, f0 * 2, f0)), 0.0)
        v = f0[f0 > 0]
    sv = st(v, med) if v.size else np.zeros(0)
    # sentence endings
    ends, sent = [], []
    for w in W:
        sent.append(w)
        if gap_kind(w['text']) in ('full_stop', 'question', 'exclaim'):
            a, b = int(sent[0]['start'] / HOP), int(sent[-1]['end'] / HOP)
            fa = f0[a:b][f0[a:b] > 0]
            lw = sent[-1]
            la = int((lw['start'] + 0.65 * (lw['end'] - lw['start'])) / HOP)
            fl = f0[la:int(lw['end'] / HOP) + 1]
            fl = fl[fl > 0]
            if fa.size >= 5 and fl.size >= 2:
                ends.append({'kind': gap_kind(lw['text']), 'st': float(st(np.median(fl), np.median(fa)))})
            sent = []
    # word level contrast
    wl = []
    for w in W:
        a, b = int(w['start'] / HOP), int(np.ceil(w['end'] / HOP))
        seg = edb[a:b]
        if seg.size:
            wl.append(float(10 * np.log10(np.mean(10 ** (seg / 10)) + 1e-14)))
    wl = np.array(wl)
    endk = lambda k: [e['st'] for e in ends if e['kind'] == k]
    nsent = sum(1 for w in W if gap_kind(w['text']) in ('full_stop', 'question', 'exclaim'))
    return {
        'words': len(W), 'span_s': round(span, 2), 'wpm': round(60 * len(W) / span, 1),
        'artic_wpm': round(60 * len(W) / max(speak, 1e-6), 1),
        'words_per_sentence': round(len(W) / max(nsent, 1), 1),
        'pauses': pst, 'interrupt_frac': round(interrupt, 3),
        'pause_share': round(sum(g for _, g in gaps if g >= 0.25) / span, 3),
        'pitch': {'median_hz': round(med, 1), 'std_st': round(float(np.std(sv)), 2) if sv.size else None,
                  'range_p10_p90_st': round(float(np.percentile(sv, 90) - np.percentile(sv, 10)), 2) if sv.size else None,
                  'voiced_frames': int(v.size)},
        'endings': {'n': len(ends),
                    'statement_median_st': round(float(np.median(endk('full_stop'))), 2) if endk('full_stop') else None,
                    'question_median_st': round(float(np.median(endk('question'))), 2) if endk('question') else None,
                    'exclaim_median_st': round(float(np.median(endk('exclaim'))), 2) if endk('exclaim') else None,
                    'falling_frac': round(float(np.mean([e['st'] < -0.5 for e in ends])), 2) if ends else None},
        'word_level': {'contrast_p90_p10_db': round(float(np.percentile(wl, 90) - np.percentile(wl, 10)), 2) if wl.size else None,
                       'std_db': round(float(np.std(wl)), 2) if wl.size else None},
        'questions': sum(1 for w in W if w['text'].rstrip('"\'').endswith('?')),
        'exclaims': sum(1 for w in W if w['text'].rstrip('"\'').endswith('!')),
    }


def resolve(p):
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def run_corpus(path):
    C = json.load(open(path))
    rows = []
    for t in C['takes']:
        a, w = resolve(t['audio']), resolve(t['words'])
        if not (os.path.exists(a) and os.path.exists(w)):
            rows.append({**t, 'error': 'missing file'})
            continue
        try:
            m = measure(a, json.load(open(w)))
        except Exception as e:  # keep going: one bad take must not hide the others
            rows.append({**t, 'error': str(e)})
            continue
        rows.append({**t, 'metrics': m})
    return {'corpus': os.path.relpath(path, ROOT), 'takes': rows, 'styles': aggregate(rows)}


def aggregate(rows):
    out = {}
    for r in rows:
        if 'metrics' not in r or r.get('use_for_targets') is False:   # directed demo takes: reported, not targets
            continue
        for s in r['styles']:
            out.setdefault(s, []).append(r)
    agg = {}
    for s, rs in out.items():
        M = [r['metrics'] for r in rs]
        g = lambda f: [f(m) for m in M if f(m) is not None]
        q = lambda v: [round(float(np.min(v)), 2), round(float(np.median(v)), 2), round(float(np.max(v)), 2)] if v else None
        agg[s] = {'n_takes': len(rs), 'takes': [r['id'] for r in rs],
                  'wpm_min_med_max': q(g(lambda m: m['wpm'])),
                  'artic_wpm_min_med_max': q(g(lambda m: m['artic_wpm'])),
                  'words_per_sentence': q(g(lambda m: m['words_per_sentence'])),
                  'full_stop_pause_median_s': q(g(lambda m: m['pauses'].get('full_stop', {}).get('median_s'))),
                  'comma_pause_median_s': q(g(lambda m: m['pauses'].get('comma', {}).get('median_s'))),
                  'question_pause_median_s': q(g(lambda m: m['pauses'].get('question', {}).get('median_s'))),
                  'pitch_std_st': q(g(lambda m: m['pitch']['std_st'])),
                  'pitch_range_st': q(g(lambda m: m['pitch']['range_p10_p90_st'])),
                  'statement_ending_st': q(g(lambda m: m['endings']['statement_median_st'])),
                  'question_ending_st': q(g(lambda m: m['endings']['question_median_st'])),
                  'word_contrast_db': q(g(lambda m: m['word_level']['contrast_p90_p10_db'])),
                  'pause_share': q(g(lambda m: m['pause_share']))}
    return agg


def to_md(rep):
    L = ['# E2A narration takes — measured (take_metrics.py)', '',
         'Raw Nathaniel takes (eleven_v4) with take-time word timings; no API call. Pitch = autocorrelation F0 on voiced frames.',
         'Endings: F0 of the last 35 % of the sentence-final word minus the sentence median (st); negative = falling.', '',
         '| Take | Status | Styles | Words | WPM | Artic. WPM | W/sent | Stop pause med | Comma med | ? med | F0 med Hz | F0 std st | F0 p10-p90 st | Stmt end st | ? end st | Word contrast dB |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in rep['takes']:
        if 'metrics' not in r:
            L.append(f"| {r['id']} | {r.get('status', '')} | {', '.join(r['styles'])} | ERROR: {r['error']} |||||||||||||")
            continue
        m = r['metrics']
        p = lambda k: m['pauses'].get(k, {}).get('median_s', '')
        L.append(f"| {r['id']} | {r.get('status', '')} | {', '.join(r['styles'])} | {m['words']} | {m['wpm']} | {m['artic_wpm']} | "
                 f"{m['words_per_sentence']} | {p('full_stop')} | {p('comma')} | {p('question')} | {m['pitch']['median_hz']} | "
                 f"{m['pitch']['std_st']} | {m['pitch']['range_p10_p90_st']} | {m['endings']['statement_median_st']} | "
                 f"{m['endings']['question_median_st']} | {m['word_level']['contrast_p90_p10_db']} |")
    L += ['', 'Rows with real=True / use_for_targets=False (e.g. styles21_*) are REAL directed takes measured with an energy',
          'alignment (script_align.py, not TTS / STT); they are listed but NOT used for the per-style targets below.']
    L += ['', '## Per style (min / median / max over the takes assigned to it)', '']
    for s, a in rep['styles'].items():
        L.append(f"### {s} ({a['n_takes']} takes: {', '.join(a['takes'])})")
        L += [f"- {k}: {v}" for k, v in a.items() if k not in ('n_takes', 'takes')]
        L.append('')
    return '\n'.join(L) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--take'); ap.add_argument('--words'); ap.add_argument('--corpus')
    ap.add_argument('--json'); ap.add_argument('--md')
    a = ap.parse_args(argv)
    if a.corpus:
        rep = run_corpus(a.corpus)
    elif a.take and a.words:
        rep = measure(a.take, json.load(open(a.words)))
    else:
        ap.error('give --corpus or --take + --words')
    if a.json:
        json.dump(rep, open(a.json, 'w'), indent=1)
    if a.md and a.corpus:
        open(a.md, 'w').write(to_md(rep))
    print(json.dumps(rep.get('styles', rep), indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
