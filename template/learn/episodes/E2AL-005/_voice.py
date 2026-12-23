#!/usr/bin/env python3
"""E2AL-005 narration fit (audio-first, same method as E2AL-005). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4,
one generation, no voice settings, tags per line; 4,986 cr, pre-approved in the brief 2026-12-08; flow
b8NQ8MunixnR1ly34ppG, node BwzDNhFbHZR5zC8NNOww, 337.6 s). Never regenerate.

No time-stretch, no pitch change, no line-by-line re-join. The take stays one file; the ONLY edit is inserting silence
(teaching pauses) at a few line boundaries, and each cut point is the quietest 20 ms INSIDE a silence that ffmpeg
silencedetect measured in the take itself (not the TTS alignment, which can be 0.1-0.4 s off: the z23 V1 defect).
A boundary without a measured silence >= 0.22 s next to it gets no pause (reported).

  python3 learn/episodes/E2AL-005/_voice.py      (from template/)
  -> public/e2al005/voice.wav, learn/episodes/E2AL-005/e2al005.fit.words.json, .../voice-fit.json (cuts + checks)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al005/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al005/voice.wav')
LEAD = 3.2          # intro card before the first word
TAIL = 4.0          # end card after "More than a game."
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
CH_END = [0, 3, 8, 12, 15, 18, 24, 28, 39, 41]            # the next line opens a chapter: room for the chapter card
PAUSES = {k: 1.25 for k in CH_END}
PAUSES.update({1: 0.5, 2: 0.4, 4: 0.5, 5: 0.5, 6: 0.5, 7: 0.6, 9: 0.6, 10: 0.5, 11: 0.6, 13: 0.9, 14: 0.7, 16: 0.5, 17: 0.7,
               19: 0.8, 20: 1.0, 21: 1.1, 22: 1.0, 23: 1.0, 25: 0.6, 26: 0.6, 27: 0.6, 40: 0.6,
               **{k: 0.5 for k in range(29, 39)},
               42: 3.0, 43: 0.6, 44: 3.6, 45: 0.8, 46: 3.6, 47: 1.0, 48: 1.0})
# extra silence INSIDE a line after the given word: the incorrect clip plays out before "Fix:" (Chapter 8, 11 mistakes)
MID = {(29, 'middle.'): 0.9, (30, 'early.'): 0.9, (31, 'support.'): 0.9, (32, 'angles.'): 0.9, (33, 'trap.'): 0.9,
       (34, 'middle.'): 0.9, (35, 'steals.'): 0.9, (36, 'high.'): 0.9, (37, 'rotations.'): 0.9, (38, 'press.'): 0.9,
       (39, 'fouls.'): 0.9, (11, 'floor.'): 0.6}
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())


# ---- V3 (corrections batch 01, 2026-12-11): patched take (learn/tools/v3_splice.py) + V3 script.json; PAUSES / MID
# above stay in V2 line indexes and are remapped through script.json "v3_map" (learn/tools/v3map.py).
import sys as _sys  # noqa: E402
_sys.path.insert(0, os.path.join(T, 'learn', 'tools'))
from v3map import remap_pauses  # noqa: E402
_S3 = json.load(open(os.path.join(D, 'script.json')))
WORDS = 'e2al005.words.json'
if _S3.get('v3_map'):
    RAW = os.path.join(T, 'public/e2al005/take-raw.v3.flac')     # lossless copy of v3_splice.py's take-raw.v3.wav (tracked in git)
    if not os.path.exists(RAW):
        RAW = os.path.join(T, 'public/e2al005/take-raw.v3.wav')
    WORDS = 'e2al005.words.v3.json'
    PAUSES, MID, V3_DROPPED_MID = remap_pauses(PAUSES, globals().get('MID', {}), _S3)
    if V3_DROPPED_MID:
        print('V3: in-line pauses dropped (word reworded):', V3_DROPPED_MID)
# ---- V5 (owner review 16 Dec): take rebuilt from its sources by _v5_take.py (measured-pause cuts, no remnants) + spoken
# chapter intros: the chapter pause is split around the intro line (card in, "Chapter N. Title.", card out, content)
if _S3.get('v5_src'):
    RAW = os.path.join(T, 'public/e2al005/take-raw.v5.flac')
    WORDS = 'e2al005.words.v5.json'
    for _i, (_k, _j) in enumerate(_S3['v3_map']):
        if _k == 'new':
            PAUSES[_i - 1] = 0.8      # previous content -> chapter card + intro
            PAUSES[_i] = 0.7          # intro -> chapter content
        elif _k == 'add':
            PAUSES[_i - 1] = 0.75     # V5 delayed trap: content -> option 2 (new picture), and between its two lines
            PAUSES.setdefault(_i, 0.6)


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def silences(p, db=-38, d=0.22):
    err = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', f'silencedetect=n={db}dB:d={d}', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', err)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', err)]
    return list(zip(st, en))


def quietest(x, a, b, win=0.02):
    i0, i1, n = int(a * SR), int(b * SR), int(win * SR)
    if i1 - i0 <= n:
        return (a + b) / 2
    e = np.convolve(x[i0:i1] ** 2, np.ones(n), 'valid')
    return (i0 + int(np.argmin(e)) + n // 2) / SR


def main():
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    words = json.load(open(os.path.join(D, WORDS)))
    x = load(RAW)
    sil = silences(RAW)
    sil_short = silences(RAW, d=0.1)
    # words per line
    L, i = [], 0
    for tag, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['w']) for w in seg] == [norm(t) for t in text.split()], (len(L), [w['w'] for w in seg])
        L.append(seg)
        i += n
    assert i == len(words)
    cuts, skipped = [], []
    bounds = [(k, -1, p) for k, p in PAUSES.items()]
    for (k, word), p in MID.items():
        j = [norm(w['w']) for w in L[k]].index(norm(word))
        bounds.append((k, j, p))
    for k, j, pause in sorted(bounds, key=lambda b: (b[0], b[1] if b[1] >= 0 else 999)):
        e, s = (L[k][-1]['e'], L[k + 1][0]['s']) if j < 0 else (L[k][j]['e'], L[k][j + 1]['s'])
        cand = [(a, b) for a, b in sil if b > e - 0.45 and a < s + 0.45 and b - a >= 0.22]
        if not cand and j >= 0:
            # inside a line the narrator sometimes breathes shorter: accept a measured silence >= 0.1 s (cut level is
            # still checked below, -50 dB max)
            cand = [(a, b) for a, b in sil_short if b > e - 0.3 and a < s + 0.3 and b - a >= 0.1]
        if not cand:
            skipped.append((k, j))
            continue
        a, b = min(cand, key=lambda ab: abs((ab[0] + ab[1]) / 2 - (e + s) / 2))
        q = (b - a) / 4
        c = quietest(x, a + q, b - q)          # middle half of the measured silence: farthest from both words
        cuts.append({'after_line': k, 'after_word': None if j < 0 else L[k][j]['w'], 'silence': [round(a, 3), round(b, 3)], 'cut': round(c, 4), 'pause': pause})
    # assemble: lead + take with inserted silence + tail
    parts, last = [np.zeros(int(LEAD * SR), np.float32)], 0
    for c in cuts:
        ci = int(round(c['cut'] * SR))
        parts += [x[last:ci], np.zeros(int(round(c['pause'] * SR)), np.float32)]
        last = ci
    parts += [x[last:], np.zeros(int(TAIL * SR), np.float32)]
    y = np.concatenate(parts)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', OUT],
                   input=y.tobytes(), check=True)

    def shift(t):
        return LEAD + t + sum(c['pause'] for c in cuts if c['cut'] <= t)

    # V5 ROOT FIX (owner Errors 07-09, chapter cards of 0.28 s): the TTS alignment runs ~0.3 s late, so the last word of a
    # line often ENDED after the cut placed in the measured pause, and shift() then added the whole teaching pause to that
    # word ('court.' lasted 1.97 s). Every chapter card is timed from that end, so 8 of 10 cards collapsed to a flash.
    # A word can never straddle a cut (the cut is measured silence): clamp it to the side that holds most of it.
    def clamp(s, e):
        for c in cuts:
            if s < c['cut'] < e:
                if c['cut'] - s >= e - c['cut']:
                    e = c['cut'] - 0.005
                else:
                    s = c['cut'] + 0.005
        return s, e

    fit, clamped = [], 0
    for k, seg in enumerate(L):
        for w in seg:
            s0, e0 = clamp(w['s'], w['e'])
            clamped += (s0, e0) != (w['s'], w['e'])
            fit.append({'text': w['w'], 'start': round(shift(s0), 3), 'end': round(shift(e0), 3), 'line': k})
    print('words clamped to a cut:', clamped)
    # checks: no word straddles a cut (alignment), each cut lies inside a measured silence, words in order
    def lvl(c, w=0.04):
        seg = x[max(0, int((c - w) * SR)):int((c + w) * SR)]
        return round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1)
    for c in cuts:
        c['rms_db_pm40ms'] = lvl(c['cut'])
    bad = [c['cut'] for c in cuts if c['rms_db_pm40ms'] > -50]
    order = all(fit[j]['start'] <= fit[j + 1]['start'] + 1e-6 for j in range(len(fit) - 1))
    dur = len(y) / SR
    json.dump(fit, open(os.path.join(D, 'e2al005.fit.words.json'), 'w'))
    rep = {'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': fit[sum(len(s) for s in L[:k])]['start'], 'end': fit[sum(len(s) for s in L[:k + 1]) - 1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
