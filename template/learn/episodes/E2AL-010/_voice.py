#!/usr/bin/env python3
"""E2AL-010 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; 4,998 cr, owner pre-approved 2026-12-08 18:50Z; flow kZEChymbdSR1J2Ovq5DG, node
Y9csyB7mXNe1R2Fvu8Dh, generation cp4jvKJTrOWrLC6FBXFK, 335.6 s). Never regenerate.

Same method as E2AL-004/006: the take stays one file; the ONLY edit is inserting silence at line boundaries, cut at the
quietest 20 ms inside a silence measured by ffmpeg in the take itself. Pauses are short (target <= 6:00 total): 0.7 s
before each chapter card, ~3.2 s after each "Possession ..." line of chapter 11 (the possession plays at game speed).

  python3 learn/episodes/E2AL-010/_voice.py      (from template/)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al010/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al010/voice.wav')
LEAD = 2.6          # intro card before the first word
TAIL = 3.4          # end card after "More than a game."
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {**{k: 0.7 for k in (4, 8, 12, 18, 24, 30, 35, 39, 48, 52)}, 53: 3.2, 55: 3.2, 57: 3.2, 58: 0.8}
# extra silence INSIDE a line, after the given word: the incorrect clip plays out before the correction
MID = {}
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())


# ---- V3 (corrections batch 01, 2026-12-11): patched take (learn/tools/v3_splice.py) + V3 script.json; PAUSES / MID
# above stay in V2 line indexes and are remapped through script.json "v3_map" (learn/tools/v3map.py).
import sys as _sys  # noqa: E402
_sys.path.insert(0, os.path.join(T, 'learn', 'tools'))
from v3map import remap_pauses  # noqa: E402
_S3 = json.load(open(os.path.join(D, 'script.json')))
WORDS = 'e2al010.words.json'
if _S3.get('v3_map'):
    RAW = os.path.join(T, 'public/e2al010/take-raw.v3.flac')     # lossless copy of v3_splice.py's take-raw.v3.wav (tracked in git)
    if not os.path.exists(RAW):
        RAW = os.path.join(T, 'public/e2al010/take-raw.v3.wav')
    WORDS = 'e2al010.words.v3.json'
    PAUSES, MID, V3_DROPPED_MID = remap_pauses(PAUSES, globals().get('MID', {}), _S3)
    if V3_DROPPED_MID:
        print('V3: in-line pauses dropped (word reworded):', V3_DROPPED_MID)


# ---- V9 (owner review 28 Dec): take rebuilt from its sources by _v9_take.py (orig + V3 patch + V9 patch, measured-pause
# cuts). 'Common mistakes.' (new line after V2 line 39): 0.7 s before it (chapter card), ~1 s after it (owner: 0.8-1.2 s
# to read the card before the first example).
if _S3.get('v9_src'):
    RAW = os.path.join(T, 'public/e2al010/take-raw.v9.flac')
    WORDS = 'e2al010.words.v9.json'
    for _i, (_k, _j) in enumerate(_S3['v3_map']):
        if _k == 'new':
            PAUSES[_i - 1] = 0.7
            PAUSES[_i] = 0.0   # the two 0.30 s pads + the take's own breath already give ~1.0 s (measured)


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
        if len(L) == 58:   # V6: script says 'D three'; the take says 'D five' until v6_patch.py replaces the word
            text = text.replace('D three stops', 'D five stops')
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

    fit = []
    for k, seg in enumerate(L):
        for w in seg:
            fit.append({'text': w['w'], 'start': round(shift(w['s']), 3), 'end': round(shift(w['e']), 3), 'line': k})
    # checks: no word straddles a cut (alignment), each cut lies inside a measured silence, words in order
    def lvl(c, w=0.04):
        seg = x[max(0, int((c - w) * SR)):int((c + w) * SR)]
        return round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1)
    for c in cuts:
        c['rms_db_pm40ms'] = lvl(c['cut'])
    bad = [c['cut'] for c in cuts if c['rms_db_pm40ms'] > -50]
    order = all(fit[j]['start'] <= fit[j + 1]['start'] + 1e-6 for j in range(len(fit) - 1))
    dur = len(y) / SR
    json.dump(fit, open(os.path.join(D, 'e2al010.fit.words.json'), 'w'))
    rep = {'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': fit[sum(len(s) for s in L[:k])]['start'], 'end': fit[sum(len(s) for s in L[:k + 1]) - 1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
