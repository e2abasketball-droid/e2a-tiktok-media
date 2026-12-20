#!/usr/bin/env python3
"""E2AL-004 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; 4,908 cr, owner pre-approved the take in the brief 2026-12-08 10:47Z; flow wQOX32b5EB1kuymWjqsW,
node HtsYgux5UVtzMK5m8XoS, generation iMdXxXLAEdSYTA4VkBYb, 306.5 s). Never regenerate.

No time-stretch, no pitch change, no line-by-line re-join. The take stays one file; the ONLY edit is inserting silence
(teaching pauses) at a few line boundaries, and each cut point is the quietest 20 ms INSIDE a silence that ffmpeg
silencedetect measured in the take itself (not the TTS alignment, which can be 0.1-0.4 s off: the z23 V1 defect).
A boundary without a measured silence >= 0.22 s next to it gets no pause (reported).

  python3 learn/episodes/E2AL-004/_voice.py      (from template/)
  -> public/e2al004/voice.wav, learn/episodes/E2AL-004/e2al004.fit.words.json, .../voice-fit.json (cuts + checks)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al004/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al004/voice.wav')
LEAD = 3.2          # intro card before the first word
TAIL = 4.0          # end card after "More than a game."
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {0: 1.2, 1: 0.8, 2: 0.6, 3: 1.0, 4: 1.0, 5: 0.8, 6: 0.8, 7: 1.2, 8: 1.5, 9: 1.4, 10: 1.6, 11: 1.0,
          12: 0.8, 13: 0.6, 14: 1.4, 15: 1.2, 16: 1.8, 17: 0.8, 18: 1.2, 19: 0.8, 20: 1.0, 21: 1.8, 22: 1.6,
          23: 0.8, 24: 1.2, 25: 1.4, 26: 2.0, 27: 1.2, 28: 0.8, 29: 1.2, 30: 1.6, 31: 2.2, 32: 0.8, 33: 1.5,
          34: 1.2, 35: 0.8, 36: 1.4, 37: 1.4, 38: 1.4, 39: 1.4, 40: 1.4, 41: 1.0, 42: 0.8, 43: 1.3, 44: 1.3,
          45: 1.3, 46: 1.3, 47: 1.3, 48: 1.3, 49: 1.3, 50: 1.3, 51: 1.3, 52: 0.8, 53: 1.4}
# extra silence INSIDE a line, after the given word (sentence end): the incorrect clip plays out before the correction
MID = {(8, 'paint.'): 0.8, (15, 'penetration.'): 0.8, (25, 'decisions.'): 0.8, (31, 'collapses.'): 1.0,
       (43, 'communication.'): 1.6, (44, 'angle.'): 1.6, (45, 'recovery.'): 1.6, (46, 'switch.'): 1.6, (47, 'hedge.'): 1.6,
       (48, 'blitz.'): 1.6, (49, 'roller.'): 1.6, (50, 'rotation.'): 1.6, (51, 'coverages.'): 1.6}
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())


# ---- V3 (corrections batch 01, 2026-12-11): patched take (learn/tools/v3_splice.py) + V3 script.json; PAUSES / MID
# above stay in V2 line indexes and are remapped through script.json "v3_map" (learn/tools/v3map.py).
import sys as _sys  # noqa: E402
_sys.path.insert(0, os.path.join(T, 'learn', 'tools'))
from v3map import remap_pauses  # noqa: E402
_S3 = json.load(open(os.path.join(D, 'script.json')))
WORDS = 'e2al004.words.json'
if _S3.get('v3_map'):
    RAW = os.path.join(T, 'public/e2al004/take-raw.v3.flac')     # lossless copy of v3_splice.py's take-raw.v3.wav (tracked in git)
    if not os.path.exists(RAW):
        RAW = os.path.join(T, 'public/e2al004/take-raw.v3.wav')
    WORDS = 'e2al004.words.v3.json'
    if _S3.get('v6'):
        # V6 (owner 16 Dec, Errors 09/10): V3 take + localized patch (_v6_take.py). The summary keeps its 1.4 s pause
        # before the new principles intro; a short beat after the intro, a breath before "E two A Learn" and between
        # "Learn." and "More than a game." (natural pause of the brand close)
        RAW = os.path.join(T, _S3['v6']['take'])
        WORDS = _S3['v6']['words']
        MID = {**MID, (54, 'adapt.'): 0.55, (54, 'Learn.'): 0.3}
    PAUSES, MID, V3_DROPPED_MID = remap_pauses(PAUSES, globals().get('MID', {}), _S3)
    if _S3.get('v6'):
        _i = [k for k, (kind, j) in enumerate(_S3['v3_map']) if kind == 'new'][-1]   # the principles intro
        PAUSES[_i - 1], PAUSES[_i] = 1.4, 0.5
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
    json.dump(fit, open(os.path.join(D, 'e2al004.fit.words.json'), 'w'))
    rep = {'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': fit[sum(len(s) for s in L[:k])]['start'], 'end': fit[sum(len(s) for s in L[:k + 1]) - 1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
