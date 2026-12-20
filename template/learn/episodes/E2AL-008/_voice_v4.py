#!/usr/bin/env python3
"""E2AL-008 V4 narration fit (owner review 20 Dec 2026). Three sources, none ever regenerated:
  orig   public/e2al008/take-raw.mp3   8 Dec ONE Nathaniel take (4,961 cr, flow sd0iMECcmd9MoCAPUyEp, gen B8Nur5nU7N4W0pnGouB8)
         words e2al008.words.json; fitted exactly as V3 (_voice.py: PAUSES / WORD_PAUSES at measured silences)
  patch  public/e2al008/patch-v4.mp3   20 Dec ONE Nathaniel take (706 cr, flow YNKBITHQQOCHV93OgKFN, gen qG2VvquKnhdh3zUWoSyR)
         words e2al008.patch-v4.words.json (TTS alignment), lines patch_v4.json:
         0-4 = the corners (opening of chapter 4), 5-12 = new chapter 8 "Screening the low defender"
  outro  public/e2al001/take-raw.mp3 (E2AL-001 take, 8 Dec, gen pbPl8brdaZdsixIfbK9N): its last line
         "E2A Learn. More than a game." (owner: reuse the VIDEO 1 closing track), synced with the end card.

Method = _voice.py / E2AL-007 V4: every piece is cut at the quietest 20 ms inside a silence that ffmpeg silencedetect
MEASURED in its own take (never at TTS alignment times), so no clipped onset or remnant; gate: every cut <= -50 dBFS
(+-40 ms). Only silence is inserted between pieces; no time-stretch, no pitch change.
Line ids in the fitted words: orig 0-42, patch 43-55, outro 56.

  python3 learn/episodes/E2AL-008/_voice_v4.py   (from template/)
  -> public/e2al008/voice.wav, e2al008.fit.words.json, voice-fit.json
"""
import json, os, sys
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, D)
from _voice import load, silences, quietest, SR, LEAD, PAUSES, WORD_PAUSES, norm, OUT, RAW  # noqa: E402

PATCH = os.path.join(T, 'public/e2al008/patch-v4.mp3')
OUTRO_SRC = os.path.join(T, 'public/e2al001/take-raw.mp3')
OUTRO_WIN = (250.0, 253.65)      # E2AL-001 take: "E2A Learn. More than a game." (measured silences 250.36-250.71 before it)
NP = 43                          # patch lines start at id 43
INS = {12: (1.5, list(range(0, 5)), 1.0),     # after orig line 12 (end of ch3): ch4 card gap, corners block, gap
       27: (1.5, list(range(5, 13)), 1.5)}    # after orig line 27 (end of ch7): ch8 card gap, screen block, ch9 card gap
# pause after each patch line (picture keeps playing) and inside lines after a word (line, word index)
PP = {0: 0.6, 1: 1.0, 2: 0.8, 3: 1.0, 5: 0.6, 6: 1.2, 7: 1.4, 8: 0.9, 9: 0.9, 10: 1.4, 11: 1.6}
PWP = {(4, 5): 0.5, (4, 19): 1.6, (8, 12): 0.6, (9, 16): 0.6}
OUTRO_GAP = 0.9                  # after the last orig word: end card in, then the closing line
OUTRO_TAIL = 2.6


def lvl(x, c, w=0.04):
    seg = x[max(0, int((c - w) * SR)):int((c + w) * SR)]
    return round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1)


def split_lines(words, lines):
    L, i = [], 0
    for _, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['w']) for w in seg] == [norm(t) for t in text.split()], (len(L), [w['w'] for w in seg])
        L.append(seg)
        i += n
    assert i == len(words)
    return L


def cut_in(x, sil, e, s, minlen=0.22):
    cand = [(a, b) for a, b in sil if b > e - 0.45 and a < s + 0.45 and b - a >= minlen]
    assert cand, ('no measured silence', e, s)
    a, b = min(cand, key=lambda ab: abs((ab[0] + ab[1]) / 2 - (e + s) / 2))
    q = (b - a) / 4
    return quietest(x, a + q, b - q), (round(a, 3), round(b, 3))


def main():
    # ---------------------------------------------------------------- orig take: the V3 fit (same cuts as _voice.py)
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    x = load(RAW)
    sil = silences(RAW)
    L = split_lines(json.load(open(os.path.join(D, 'e2al008.words.json'))), lines)
    bounds = [(L[k][-1]['e'], L[k + 1][0]['s'], p, k) for k, p in PAUSES.items()]
    bounds += [(L[k][j]['e'], L[k][j + 1]['s'], p, f'{k}.{j}') for (k, j), p in WORD_PAUSES.items()]
    ocuts = []
    for e, s, pause, k in sorted(bounds):
        c, ab = cut_in(x, sil, e, s)
        ocuts.append({'src': 'orig', 'after': k, 'silence': ab, 'cut': round(c, 4), 'pause': pause})
    # ---------------------------------------------------------------- patch take: one piece per line (+ word pauses)
    pl = json.load(open(os.path.join(D, 'patch_v4.json')))['lines']
    y = load(PATCH)
    psil = silences(PATCH)
    PLw = split_lines(json.load(open(os.path.join(D, 'e2al008.patch-v4.words.json'))), pl)
    pcuts = [0.0]
    for k in range(len(pl) - 1):
        c, _ = cut_in(y, psil, PLw[k][-1]['e'], PLw[k + 1][0]['s'])
        pcuts.append(c)
    pcuts.append(len(y) / SR)
    pwc = {}
    psil_s = silences(PATCH, d=0.12)
    for (k, j), p in PWP.items():
        c, _ = cut_in(y, psil_s, PLw[k][j]['e'], PLw[k][j + 1]['s'], 0.12)
        pwc[(k, j)] = (c, p)
    # ---------------------------------------------------------------- outro (E2AL-001 take)
    z = load(OUTRO_SRC)
    zsil = silences(OUTRO_SRC, d=0.2)
    za = [(a, b) for a, b in zsil if a >= OUTRO_WIN[0] - 0.2 and b <= OUTRO_WIN[0] + 0.9]
    assert za, zsil[-5:]
    a, b = za[-1]
    z0 = quietest(z, a + (b - a) / 4, b - (b - a) / 4)
    zseg = z[int(z0 * SR):]

    # ---------------------------------------------------------------- assemble
    out, t, fit, joins = [np.zeros(int(LEAD * SR), np.float32)], LEAD, [], []

    def put(arr, a, b, src):
        nonlocal t
        out.append(arr[int(round(a * SR)):int(round(b * SR))])
        base = t - a
        t += (int(round(b * SR)) - int(round(a * SR))) / SR
        return base

    def gap(s):
        nonlocal t
        out.append(np.zeros(int(round(s * SR)), np.float32))
        t += int(round(s * SR)) / SR

    def words_in(Lines, ids, a, b, base, cutlist):
        for k, seg in zip(ids, Lines):
            for w in seg:
                if a - 1e-6 <= w['s'] < b:
                    e = min([w['e'], b] + [c for c in cutlist if w['s'] < c < w['e']])
                    fit.append({'text': w['w'], 'start': round(base + w['s'], 3), 'end': round(base + e, 3), 'line': k})

    ocut_t = [c['cut'] for c in ocuts]
    last = 0.0
    for c in ocuts:
        base = put(x, last, c['cut'], 'orig')
        words_in(L, range(len(L)), last, c['cut'], base, ocut_t)
        joins.append({'src': 'orig', 'at': round(c['cut'], 4), 'rms_db': lvl(x, c['cut'])})
        if c['after'] in INS:
            g0, ids, g1 = INS[c['after']]
            gap(g0)
            for k in ids:
                inner = sorted([(cc, p) for (kk, j), (cc, p) in pwc.items() if kk == k])
                a0 = pcuts[k]
                for cc, p in inner + [(pcuts[k + 1], PP.get(k, 0.0) if k != ids[-1] else 0.0)]:
                    base = put(y, a0, cc, 'patch')
                    words_in(PLw, [NP + q for q in range(len(pl))], a0, cc, base, pcuts + [v[0] for v in pwc.values()])
                    joins.append({'src': 'patch', 'at': round(cc, 4), 'rms_db': lvl(y, cc) if cc < len(y) / SR - 0.05 else None})
                    gap(p)
                    a0 = cc
            gap(g1)
        else:
            gap(c['pause'])
        last = c['cut']
    base = put(x, last, len(x) / SR, 'orig')
    words_in(L, range(len(L)), last, len(x) / SR, base, ocut_t)
    gap(OUTRO_GAP)
    t_outro = t
    base = put(z, z0, len(z) / SR, 'outro')
    for wtxt, ws, we in (('E2A', 250.88, 251.92), ('Learn.', 251.98, 252.30), ('More', 252.33, 252.72), ('than', 252.8, 252.88),
                         ('a', 252.96, 253.0), ('game.', 253.04, 253.26)):
        fit.append({'text': wtxt, 'start': round(base + ws, 3), 'end': round(base + we, 3), 'line': 56})
    gap(OUTRO_TAIL)
    v = np.concatenate(out)
    import subprocess
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', OUT],
                   input=v.astype(np.float32).tobytes(), check=True)
    fit.sort(key=lambda w: w['start'])
    loud = [j for j in joins if j['rms_db'] is not None and j['rms_db'] > -50]
    nlines = sorted({w['line'] for w in fit})
    assert nlines == list(range(57)), nlines
    json.dump(fit, open(os.path.join(D, 'e2al008.fit.words.json'), 'w'))
    rep = {'voice_s': round(len(v) / SR, 3), 'outro_line_at': round(t_outro, 3), 'outro_src_cut': round(z0, 4),
           'joins': joins, 'loud_joins(>-50dB)': loud, 'patch_cuts': [round(c, 4) for c in pcuts],
           'lines': [{'k': k, 'start': min(w['start'] for w in fit if w['line'] == k), 'end': max(w['end'] for w in fit if w['line'] == k)} for k in nlines]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {len(v) / SR:.2f} s, joins {len(joins)}, loud {len(loud)}, outro at {t_outro:.2f}")
    assert not loud, loud


if __name__ == '__main__':
    main()
