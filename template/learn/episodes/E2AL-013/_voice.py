#!/usr/bin/env python3
"""E2AL-013 narration fit (audio-first), same method as E2AL-001/002. ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4,
one generation, no voice settings, tags per line; prompt 4,532 chars, 4,531 cr). Never regenerate.

No time-stretch, no pitch change. The take stays one file; the ONLY edit is inserting silence (teaching pauses, and the
game-speed sequences) at line ends / after a word, at the quietest 20 ms inside a silence that
ffmpeg silencedetect measured in the take itself.

  python3 learn/episodes/E2AL-013/_voice.py      (from template/)
  -> public/e2al013/voice.wav, learn/episodes/E2AL-013/e2al013.fit.words.json, .../voice-fit.json (cuts + checks)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al013/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al013/voice.wav')
LEAD = 3.2          # intro card before the first word
TAIL = 3.6          # end card after "More than a game."
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {0: 0.6, 1: 2.6, 2: 0.8, 3: 0.8, 4: 0.8, 5: 2.6,
          6: 0.8, 7: 0.8, 8: 0.8, 9: 0.8, 10: 2.6,
          11: 1.0, 12: 1.4, 13: 1.4, 14: 1.0, 15: 2.6,
          16: 0.8, 17: 0.8, 18: 1.0, 19: 1.4, 20: 2.6,
          21: 0.8, 22: 0.8, 23: 1.0, 24: 1.6, 25: 2.6,
          26: 0.6, 27: 1.2, 28: 1.6, 29: 2.6,
          30: 0.6, 31: 1.2, 32: 1.2, 33: 1.4, 34: 2.6,
          35: 0.8, 36: 1.4, 37: 0.6, 38: 2.6,
          39: 2.2, 40: 2.2, 41: 2.2, 42: 2.2, 43: 2.6,
          44: 1.2}
# (line, index of the word inside the line) -> extra silence after that word: the five mistakes (wrong version, then the fix)
WORD_PAUSES = {(39, 10): 2.4, (40, 14): 2.4, (41, 11): 2.4, (42, 11): 2.6, (43, 7): 3.2}
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())


# ---- V3 (corrections batch 01, 2026-12-11): patched take (learn/tools/v3_splice.py) + V3 script.json; PAUSES / MID
# above stay in V2 line indexes and are remapped through script.json "v3_map" (learn/tools/v3map.py).
import sys as _sys  # noqa: E402
_sys.path.insert(0, os.path.join(T, 'learn', 'tools'))
from v3map import remap_pauses  # noqa: E402
_S3 = json.load(open(os.path.join(D, 'script.V4.json')))   # V5: the V4 lines of the take; the V5 lines are inserted after the fit (_v5_insert.py)
WORDS = 'e2al013.words.json'
if _S3.get('v3_map'):
    RAW = os.path.join(T, 'public/e2al013/take-raw.v3.flac')     # lossless copy of v3_splice.py's take-raw.v3.wav (tracked in git)
    if not os.path.exists(RAW):
        RAW = os.path.join(T, 'public/e2al013/take-raw.v3.wav')
    WORDS = 'e2al013.words.v3.json'
    PAUSES, MID, V3_DROPPED_MID = remap_pauses(PAUSES, globals().get('MID', {}), _S3)
    if V3_DROPPED_MID:
        print('V3: in-line pauses dropped (word reworded):', V3_DROPPED_MID)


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
    lines = json.load(open(os.path.join(D, 'script.V4.json')))['lines']
    words = json.load(open(os.path.join(D, WORDS)))
    x = load(RAW)
    sil = silences(RAW)
    sil2 = silences(RAW, db=-45, d=0.1)          # fallback: short breaths between fast lines (mistake list, possession calls)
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
    bounds = [(L[k][-1]['e'], L[k + 1][0]['s'], p, k) for k, p in PAUSES.items()]
    bounds += [(L[k][j]['e'], L[k][j + 1]['s'], p, f'{k}.{j}') for (k, j), p in WORD_PAUSES.items()]
    for e, s, pause, k in sorted(bounds):
        cand = [(a, b) for a, b in sil if b > e - 0.45 and a < s + 0.45 and b - a >= 0.22]
        if not cand:
            cand = [(a, b) for a, b in sil2 if b > e - 0.45 and a < s + 0.45 and b - a >= 0.12]
        if not cand:
            skipped.append(k)
            continue
        a, b = min(cand, key=lambda ab: abs((ab[0] + ab[1]) / 2 - (e + s) / 2))
        q = (b - a) / 4
        c = quietest(x, a + q, b - q)          # middle half of the measured silence: farthest from both words
        cuts.append({'after_line': k, 'silence': [round(a, 3), round(b, 3)], 'cut': round(c, 4), 'pause': pause})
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

    fit = []
    for k, seg in enumerate(L):
        for w in seg:
            # a cut can fall inside a word's Scribe end (the aligner often runs 0.2-0.5 s long into the silence):
            # the word really ended before the measured silence, so its end is clamped to the cut
            e = min([w['e']] + [c['cut'] for c in cuts if w['s'] < c['cut'] < w['e']])
            fit.append({'text': w['w'], 'start': round(shift(w['s']), 3), 'end': round(shift(w['s']) + (e - w['s']), 3), 'line': k})
    # checks: no word straddles a cut (alignment), each cut lies inside a measured silence, words in order
    def lvl(c, w=0.04):
        seg = x[max(0, int((c - w) * SR)):int((c + w) * SR)]
        return round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1)
    for c in cuts:
        c['rms_db_pm40ms'] = lvl(c['cut'])
    bad = [c['cut'] for c in cuts if c['rms_db_pm40ms'] > -50]
    order = all(fit[j]['start'] <= fit[j + 1]['start'] + 1e-6 for j in range(len(fit) - 1))
    dur = len(y) / SR
    json.dump(fit, open(os.path.join(D, 'e2al013.fit.words.json'), 'w'))
    rep = {'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': fit[sum(len(s) for s in L[:k])]['start'], 'end': fit[sum(len(s) for s in L[:k + 1]) - 1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
