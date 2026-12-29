#!/usr/bin/env python3
"""E2AL-008 V8 narration fit (owner review 29 Dec 2026: overload with the elbow, three corner passes, cut and skip-wait; high-low
right after the overload; corner drift; reversal rise; possession 3 at full game speed). Was: E2AL-008 V7 narration fit (owner brief 28 Dec 2026, deep tactical rebuild). Four sources, none ever regenerated:
  orig   public/e2al008/take-raw.mp3    8 Dec ONE Nathaniel take (script.json, words e2al008.words.json)      ids 0-42
  patch  public/e2al008/patch-v4.mp3   20 Dec ONE Nathaniel take (patch_v4.json, e2al008.patch-v4.words.json) ids 43-55
  outro  public/e2al001/take-raw.mp3   E2AL-001 closing line "E2A Learn. More than a game."                    id 56
  v7     public/e2al008/patch-v7.mp3   28 Dec ONE Nathaniel take (1,647 cr, flow bdcDXw7ltMsnesPlF9PW, gen
         OZELIFvBrs5VwnjjMx5B; patch_v7.json, words e2al008.patch-v7.words.json = Scribe STT of the take)    ids 57-78
Method = _voice_v4.py: each line is cut at the quietest 20 ms inside a silence MEASURED (ffmpeg silencedetect) in its own
take, never at alignment times; gate every cut <= -50 dBFS. Only silence is inserted (no stretch, no pitch change).
SEQ = the order of the whole V7 lesson: (source, line index in that source, extra silence after the line).

  python3 learn/episodes/E2AL-008/_voice_v7.py   (from template/) -> public/e2al008/voice.wav, e2al008.fit.words.json, voice-fit.json
"""
import json, os, sys, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, D)
from _voice import load, silences, quietest, SR, LEAD, norm, OUT, RAW  # noqa: E402
from _voice_v4 import lvl, split_lines, cut_in, OUTRO_SRC, OUTRO_WIN  # noqa: E402

SRC = {'orig': (RAW, 'script.json', 'e2al008.words.json', 0),
       'patch': (os.path.join(T, 'public/e2al008/patch-v4.mp3'), 'patch_v4.json', 'e2al008.patch-v4.words.json', 43),
       'v7': (os.path.join(T, 'public/e2al008/patch-v7.mp3'), 'patch_v7.json', 'e2al008.patch-v7.words.json', 57),
       # MASTER PROMPT v2 §18 (28 Dec): every chapter card has a spoken introduction (232 cr take, same flow)
       'ch': (os.path.join(T, 'public/e2al008/patch-ch.mp3'), 'patch_ch.json', 'e2al008.patch-ch.words.json', 79),
       # V8 (owner review 29 Dec): ONE new Nathaniel take (854 cr, flow AUeKRgMglu597fSvKiko), never regenerate
       'v8': (os.path.join(T, 'public/e2al008/patch-v8.mp3'), 'patch_v8.json', 'e2al008.patch-v8.words.json', 90)}
CH = 1.0      # chapter card gap (the card comes up here, then the spoken title)
HOLD = 1.0    # after the spoken title, before the first explanation (§18: 0.8-1.2 s)
SEQ = [('orig', 0, 1.2),
       # ch1 understanding the 3-2 (kept)
       ('ch', 0, HOLD), ('orig', 1, 0.4), ('orig', 2, 0.4), ('orig', 3, 0.7), ('orig', 4, 0.5), ('orig', 5, 1.1), ('orig', 6, 1.1), ('orig', 7, CH),
       # ch2 weaknesses (kept) + the two low defenders' jobs
       ('ch', 1, HOLD), ('orig', 8, 0.8), ('orig', 9, 0.8), ('v7', 0, CH),
       # ch3 the overload (V8): bad alignment, the overload with the elbow, three corner passes, the low two, the cut, skip-wait-rebuild
       ('ch', 2, HOLD), ('orig', 10, 0.9), ('v8', 0, 1.2), ('v8', 1, 1.4), ('v8', 2, 1.0), ('v8', 3, 1.6), ('v8', 4, 2.6),
       # ch4 the high-low game (V8: right after the overload)
       ('v8', 7, HOLD), ('v7', 12, 1.8), ('v7', 13, 1.8), ('v8', 5, 1.6), ('v8', 6, 2.6),
       # ch5 attacking through the corners: why + example 1 + example 2
       ('v8', 8, HOLD), ('v7', 4, 1.2), ('v7', 5, 1.6), ('v7', 6, 1.4), ('v7', 7, 2.0), ('v7', 8, 1.2), ('v7', 9, 1.0), ('v7', 10, CH),
       # ch6 screening the bottom defender (kept)
       ('ch', 5, HOLD), ('patch', 5, 0.6), ('v7', 15, 1.2), ('patch', 7, 1.6), ('patch', 8, 0.9), ('patch', 9, 0.9), ('patch', 10, 1.4),
       ('patch', 11, 1.6), ('patch', 12, CH),
       # ch7 high-post occupation (kept)
       ('ch', 6, HOLD), ('orig', 25, 0.6), ('v7', 16, 1.4), ('orig', 27, CH),
       # ch8 reversal and skip (V8: after the reversal the short corner rises)
       ('ch', 7, HOLD), ('orig', 28, 1.0), ('v8', 9, 2.0), ('orig', 29, CH),
       # ch9 common mistakes (kept)
       ('ch', 8, HOLD), ('orig', 30, 0.6), ('orig', 31, 0.6), ('orig', 32, 0.6), ('orig', 33, 0.6), ('orig', 34, 0.6), ('orig', 35, 0.6),
       ('orig', 36, 0.6), ('orig', 37, CH),
       # ch10 complete game situations (V8: possession 2 corner drift; possession 3 at full game speed, then the replay)
       ('ch', 9, HOLD), ('orig', 38, 7.2), ('v7', 17, 1.0), ('v8', 10, 2.0), ('v8', 11, 10.4), ('v8', 12, 1.0), ('v7', 20, 2.0),
       # summary
       ('ch', 10, HOLD), ('v7', 21, 0.8), ('orig', 42, 0.0)]
# (source, line, word index) -> extra silence after that word (mistakes: wrong version, then the fix; V4 patch pauses)
WP = {('orig', 30, 4): 1.1, ('orig', 31, 1): 1.1, ('orig', 32, 2): 1.1, ('orig', 33, 6): 1.1, ('orig', 34, 4): 1.1,
      ('orig', 35, 3): 1.1, ('orig', 36, 3): 1.1, ('orig', 37, 4): 1.1, ('patch', 8, 12): 0.6, ('patch', 9, 16): 0.6,
      ('v7', 7, 11): 0.8, ('v7', 12, 18): 1.0, ('v8', 1, 4): 0.7, ('v8', 1, 9): 0.4}
OUTRO_GAP, OUTRO_TAIL = 0.9, 2.6


def prep(name):
    raw, lines_f, words_f, base = SRC[name]
    lines = json.load(open(os.path.join(D, lines_f)))['lines']
    x = load(raw)
    sil = silences(raw)
    L = split_lines(json.load(open(os.path.join(D, words_f))), lines)
    cuts = [0.0]
    for k in range(len(lines) - 1):
        c, _ = cut_in(x, sil, L[k][-1]['e'], L[k + 1][0]['s'])
        cuts.append(c)
    cuts.append(len(x) / SR)
    ssil = silences(raw, d=0.12)
    wc = {}
    for (s, k, j), p in WP.items():
        if s == name:
            c, _ = cut_in(x, ssil, L[k][j]['e'], L[k][j + 1]['s'], 0.12)
            wc[(k, j)] = (c, p)
    return {'x': x, 'L': L, 'cuts': cuts, 'wc': wc, 'base': base}


def main():
    S = {n: prep(n) for n in SRC}
    out, t, fit, joins = [np.zeros(int(LEAD * SR), np.float32)], LEAD, [], []

    def put(arr, a, b):
        nonlocal t
        i0, i1 = int(round(a * SR)), int(round(b * SR))
        out.append(arr[i0:i1])
        base = t - i0 / SR
        t += (i1 - i0) / SR
        return base

    def gap(s):
        nonlocal t
        n = int(round(s * SR))
        out.append(np.zeros(n, np.float32))
        t += n / SR

    for name, k, pause in SEQ:
        s = S[name]
        a0, b0 = s['cuts'][k], s['cuts'][k + 1]
        inner = sorted(v for (kk, j), v in s['wc'].items() if kk == k)
        segs = []
        a = a0
        for c, p in inner:
            segs.append((a, c, p))
            a = c
        segs.append((a, b0, pause))
        for a, b, p in segs:
            base = put(s['x'], a, b)
            for w in s['L'][k]:
                if a - 1e-6 <= w['s'] < b:
                    fit.append({'text': w['w'], 'start': round(base + w['s'], 3), 'end': round(base + min(w['e'], b), 3), 'line': s['base'] + k})
            for c in (a, b):
                if 0.05 < c < len(s['x']) / SR - 0.05:
                    joins.append({'src': name, 'line': k, 'at': round(c, 4), 'rms_db': lvl(s['x'], c)})
            gap(p)
    # outro: E2AL-001 closing line
    z = load(OUTRO_SRC)
    zsil = silences(OUTRO_SRC, d=0.2)
    za = [(a, b) for a, b in zsil if a >= OUTRO_WIN[0] - 0.2 and b <= OUTRO_WIN[0] + 0.9]
    a, b = za[-1]
    z0 = quietest(z, a + (b - a) / 4, b - (b - a) / 4)
    gap(OUTRO_GAP)
    t_outro = t
    base = put(z, z0, len(z) / SR)
    for wtxt, ws, we in (('E2A', 250.88, 251.92), ('Learn.', 251.98, 252.30), ('More', 252.33, 252.72), ('than', 252.8, 252.88),
                         ('a', 252.96, 253.0), ('game.', 253.04, 253.26)):
        fit.append({'text': wtxt, 'start': round(base + ws, 3), 'end': round(base + we, 3), 'line': 56})
    gap(OUTRO_TAIL)
    v = np.concatenate(out)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', OUT],
                   input=v.astype(np.float32).tobytes(), check=True)
    fit.sort(key=lambda w: w['start'])
    loud = [j for j in joins if j['rms_db'] > -50]
    json.dump(fit, open(os.path.join(D, 'e2al008.fit.words.json'), 'w'))
    nl = sorted({w['line'] for w in fit})
    rep = {'voice_s': round(len(v) / SR, 3), 'outro_line_at': round(t_outro, 3), 'joins': joins, 'loud_joins(>-50dB)': loud,
           'seq': [[n, k, p] for n, k, p in SEQ],
           'lines': [{'k': k, 'start': min(w['start'] for w in fit if w['line'] == k), 'end': max(w['end'] for w in fit if w['line'] == k)} for k in nl]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {len(v) / SR:.2f} s, lines {len(nl)}, joins {len(joins)}, loud {len(loud)}, outro at {t_outro:.2f}")
    assert not loud, loud


if __name__ == '__main__':
    main()
