#!/usr/bin/env python3
"""E2A LAB — compare real narration-style takes of ONE script against their style targets (numpy + ffmpeg, no API call).

Input: a manifest JSON {"takes": [{"style": "tactical_authority", "audio": "...mp3", "words": "...words.json"}, ...],
"emphasis_word": "LOW"}. Per take it runs take_metrics.measure() and adds:
  emphasis   the emphasis word vs the other words of the take: level (dB, speech-band RMS), F0 (st vs take median),
             duration ratio (word duration / syllable-expected duration at the take's own rate)
  contour    level (dB) and median F0 (st vs take median) per sentence = energy / pitch contour
  lufs       integrated loudness of the RAW take (ebur128)
  targets    style targets from direction_templates.json: WPM range and pause ranges per punctuation -> in / out
Then a pairwise distinguishability check on perceptual-ish thresholds (just noticeable differences, conservative):
  tempo (artic. WPM) >= 6 %, WPM >= 6 %, F0 median >= 1.0 st, F0 range >= 1.5 st, F0 std >= 0.5 st,
  pause share >= 0.05, full-stop pause >= 60 ms, word contrast >= 2 dB, emphasis level >= 2 dB, raw LUFS >= 1.5 LU
A pair whose features differ on < 3 of these is reported "HARD TO TELL APART BY THE NUMBERS" (a listener may still hear
timbre / attitude differences: the numbers cannot measure intent). This is a measurement, not a listening test.

  python3 tools/lab/audio/style_compare.py manifest.json --json out.json --md out.md
"""
import argparse
import itertools
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
import take_metrics as TM  # noqa: E402
from script_align import syllables  # noqa: E402

JND = {'artic_wpm_rel': 0.06, 'wpm_rel': 0.06, 'f0_median_st': 1.0, 'f0_range_st': 1.5, 'f0_std_st': 0.5,
       'pause_share': 0.05, 'full_stop_s': 0.06, 'word_contrast_db': 2.0, 'emph_level_db': 2.0, 'lufs_raw': 1.5}
MIN_DIFFS = 3


def resolve(p):
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def lufs(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    s = r[r.rfind('Summary:'):]
    g = lambda k: float(re.search(k + r':\s+(-?[\d.]+|-inf)', s).group(1).replace('-inf', '-99'))
    return {'lufs': g('I'), 'tp_dbtp': g('Peak'), 'lra': g('LRA')}


def norm(t):
    return re.sub(r'[^a-z0-9]', '', t.lower())


def word_stats(x, W):
    f0, edb = TM.f0_track(x)
    v = f0[f0 > 0]
    med = float(np.median(v)) if v.size else 1.0
    s0 = TM.st(np.maximum(f0, 1e-6), med)
    f0 = np.where(f0 > 0, np.where(s0 > 9, f0 / 2, np.where(s0 < -9, f0 * 2, f0)), 0.0)
    out = []
    for w in W:
        a, b = int(w['start'] / TM.HOP), int(np.ceil(w['end'] / TM.HOP))
        seg = edb[a:b]
        fs = f0[a:b][f0[a:b] > 0]
        out.append({'text': w['text'], 'start': w['start'], 'end': w['end'],
                    'db': float(10 * np.log10(np.mean(10 ** (seg / 10)) + 1e-14)) if seg.size else None,
                    'f0_st': float(TM.st(np.median(fs), med)) if fs.size >= 3 else None,
                    'f0_max_st': float(TM.st(np.percentile(fs, 90), med)) if fs.size >= 3 else None})
    return out, med


def emphasis(ws, word):
    idx = [i for i, w in enumerate(ws) if norm(w['text']) == norm(word)]
    if not idx:
        return None
    i = idx[0]
    others = [w for j, w in enumerate(ws) if j != i and w['db'] is not None]
    syl = np.array([syllables(w['text']) for w in ws], float)
    dur = np.array([w['end'] - w['start'] for w in ws])
    rate = dur.sum() / syl.sum()
    sent = []        # words of the same sentence
    for j in range(i, -1, -1):
        if j < i and TM.gap_kind(ws[j]['text']) in ('full_stop', 'question', 'exclaim'):
            break
        sent.append(ws[j])
    w = ws[i]
    return {'word': w['text'], 'start': w['start'],
            'level_vs_take_db': round(w['db'] - float(np.median([o['db'] for o in others])), 2),
            'level_vs_sentence_db': round(w['db'] - float(np.median([o['db'] for o in sent if o is not w and o['db'] is not None] or [w['db']])), 2),
            'f0_vs_take_st': round(w['f0_st'], 2) if w['f0_st'] is not None else None,
            'f0_peak_vs_take_st': round(w['f0_max_st'], 2) if w['f0_max_st'] is not None else None,
            'duration_ratio': round(float(dur[i] / (syl[i] * rate)), 2),
            'level_rank': int(1 + sum(1 for o in others if o['db'] > w['db']))}


def contour(ws):
    out, cur = [], []
    for w in ws:
        cur.append(w)
        if TM.gap_kind(w['text']) in ('full_stop', 'question', 'exclaim'):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    res = []
    for s in out:
        lv = [w['db'] for w in s if w['db'] is not None]
        f = [w['f0_st'] for w in s if w['f0_st'] is not None]
        res.append({'text': ' '.join(w['text'] for w in s)[:40],
                    'level_db': round(float(10 * np.log10(np.mean(10 ** (np.array(lv) / 10)))), 1) if lv else None,
                    'f0_st': round(float(np.median(f)), 2) if f else None,
                    'wpm': round(60 * len(s) / max(s[-1]['end'] - s[0]['start'], 1e-3), 1)})
    lv = [c['level_db'] for c in res if c['level_db'] is not None]
    for c in res:
        c['level_rel_db'] = round(c['level_db'] - max(lv), 1) if c['level_db'] is not None else None
    return res


def targets_check(style, m, templates):
    T = templates.get('styles', {}).get(style)
    if not T:
        return {'style_known': False}
    lo, hi = T['wpm']
    out = {'style_known': True, 'wpm_target': [lo, hi], 'wpm_in': lo <= m['wpm'] <= hi,
           'wpm_dev': round(m['wpm'] - (lo if m['wpm'] < lo else hi if m['wpm'] > hi else m['wpm']), 1), 'pauses': {}}
    for k, (a, b) in T.get('pause_targets_s', {}).items():
        got = m['pauses'].get(k, {}).get('median_s')
        if got is not None:
            out['pauses'][k] = {'target': [a, b], 'median_s': got, 'in': a - 0.02 <= got <= b + 0.02}
    return out


def features(r):
    m = r['metrics']
    return {'artic_wpm': m['artic_wpm'], 'wpm': m['wpm'], 'f0_median_hz': m['pitch']['median_hz'],
            'f0_range_st': m['pitch']['range_p10_p90_st'], 'f0_std_st': m['pitch']['std_st'],
            'pause_share': m['pause_share'], 'full_stop_s': m['pauses'].get('full_stop', {}).get('median_s'),
            'word_contrast_db': m['word_level']['contrast_p90_p10_db'],
            'emph_level_db': (r.get('emphasis') or {}).get('level_vs_take_db'), 'lufs_raw': r['raw']['lufs']}


def pair_diffs(fa, fb):
    d = {}
    rel = lambda a, b: abs(a - b) / ((a + b) / 2)
    d['artic_wpm_rel'] = rel(fa['artic_wpm'], fb['artic_wpm'])
    d['wpm_rel'] = rel(fa['wpm'], fb['wpm'])
    d['f0_median_st'] = abs(12 * np.log2(fa['f0_median_hz'] / fb['f0_median_hz']))
    for k in ('f0_range_st', 'f0_std_st', 'pause_share', 'full_stop_s', 'word_contrast_db', 'emph_level_db', 'lufs_raw'):
        d[k] = abs(fa[k] - fb[k]) if fa[k] is not None and fb[k] is not None else 0.0
    above = sorted(k for k, v in d.items() if v >= JND[k])
    return {k: round(float(v), 3) for k, v in d.items()}, above


def compare(manifest):
    M = json.load(open(manifest)) if isinstance(manifest, str) else manifest
    templates = json.load(open(os.path.join(HERE, 'direction_templates.json')))
    rows = []
    for t in M['takes']:
        a = resolve(t['audio'])
        W = TM.clean_words(json.load(open(resolve(t['words']))))
        x = TM.load16(a)
        m = TM.measure(x, W)
        ws, _ = word_stats(x, W)
        r = {'style': t['style'], 'audio': t['audio'], 'words_source': json.load(open(resolve(t['words']))).get('align_source', 'tts_or_stt'),
             'metrics': m, 'raw': lufs(a), 'emphasis': emphasis(ws, M.get('emphasis_word', 'LOW')),
             'contour': contour(ws), 'duration_s': round(len(x) / TM.SR, 2)}
        r['targets'] = targets_check(t['style'], m, templates)
        r['features'] = features(r)
        rows.append(r)
    pairs = []
    for ra, rb in itertools.combinations(rows, 2):
        d, above = pair_diffs(ra['features'], rb['features'])
        pairs.append({'a': ra['style'], 'b': rb['style'], 'diffs': d, 'above_jnd': above, 'n_above': len(above),
                      'verdict': 'DISTINGUISHABLE BY THE NUMBERS' if len(above) >= MIN_DIFFS else 'HARD TO TELL APART BY THE NUMBERS'})
    return {'emphasis_word': M.get('emphasis_word', 'LOW'), 'jnd': JND, 'min_diffs': MIN_DIFFS, 'takes': rows,
            'pairs': sorted(pairs, key=lambda p: p['n_above'])}


def to_md(rep):
    L = ['| Estilo | Dur s | WPM | Objetivo WPM | Artic. WPM | Pausa punto (med s) | Pausa coma | Pause share | F0 med Hz | F0 std st | F0 p10-p90 st | Contraste palabras dB | LOW nivel vs toma dB | LOW F0 st | LOW dur ratio | LUFS bruto |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in rep['takes']:
        m, e, tg = r['metrics'], r['emphasis'] or {}, r['targets']
        p = lambda k: m['pauses'].get(k, {}).get('median_s', '')
        ok = 'OK' if tg.get('wpm_in') else f"FUERA ({tg.get('wpm_dev'):+})"
        L.append(f"| {r['style']} | {r['duration_s']} | {m['wpm']} | {tg.get('wpm_target')} {ok} | {m['artic_wpm']} | {p('full_stop')} | {p('comma')} | "
                 f"{m['pause_share']} | {m['pitch']['median_hz']} | {m['pitch']['std_st']} | {m['pitch']['range_p10_p90_st']} | "
                 f"{m['word_level']['contrast_p90_p10_db']} | {e.get('level_vs_take_db')} | {e.get('f0_vs_take_st')} | {e.get('duration_ratio')} | {r['raw']['lufs']} |")
    L += ['', '| Par | Rasgos sobre umbral | Veredicto |', '|---|---|---|']
    for p in rep['pairs']:
        L.append(f"| {p['a']} vs {p['b']} | {p['n_above']}: {', '.join(p['above_jnd'])} | {p['verdict']} |")
    return '\n'.join(L) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('manifest'); ap.add_argument('--json'); ap.add_argument('--md')
    a = ap.parse_args(argv)
    rep = compare(a.manifest)
    if a.json:
        json.dump(rep, open(a.json, 'w'), indent=1)
    if a.md:
        open(a.md, 'w').write(to_md(rep))
    print(to_md(rep))
    return 0


if __name__ == '__main__':
    sys.exit(main())
