#!/usr/bin/env python3
"""E2AL-002 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; 4,994 cr, owner OK on the card 2026-12-08 10:45Z; flow JPGHju6EyBmbxHEB2kXr, generation
eFYnNvqKHWJ5yicTNlFO, 296.6 s). Never regenerate. Same method as E2AL-001, plus pauses after a WORD inside a line
(WORD_PAUSES: the mistakes of chapter 7 show the wrong version, then the right one).

No time-stretch, no pitch change, no line-by-line re-join. The take stays one file; the ONLY edit is inserting silence
(teaching pauses) at a few line boundaries, and each cut point is the quietest 20 ms INSIDE a silence that ffmpeg
silencedetect measured in the take itself (not the TTS alignment, which can be 0.1-0.4 s off: the z23 V1 defect).
A boundary without a measured silence >= 0.22 s next to it gets no pause (reported).

  python3 learn/episodes/E2AL-002/_voice.py      (from template/)
  -> public/e2al002/voice.wav, learn/episodes/E2AL-002/e2al002.fit.words.json, .../voice-fit.json (cuts + checks)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al002/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al002/voice.wav')
LEAD = 3.2          # intro card before the first word
TAIL = 3.6          # end card after "More than a game."
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {0: 1.2, 1: 0.7, 3: 0.6, 4: 1.2, 5: 0.6, 6: 0.5, 7: 0.5, 8: 1.2, 9: 0.6, 10: 0.9, 11: 0.9, 12: 1.0, 13: 1.0,
          14: 1.0, 15: 1.2, 16: 1.3, 17: 0.6, 18: 1.0, 19: 0.8, 20: 1.0, 21: 1.0, 22: 1.3, 23: 0.6, 24: 1.0, 25: 1.2, 26: 1.3,
          27: 0.6, 28: 0.6, 29: 1.0, 30: 1.4, 31: 0.6, 32: 1.6, 33: 1.6, 34: 1.6, 35: 1.6, 36: 1.6, 37: 1.6, 38: 1.6,
          39: 15.0, 40: 0.3, 41: 1.0, 42: 1.2, 43: 1.2, 44: 1.4, 45: 1.4, 46: 0.6}
# (line, index of the word inside the line) -> extra silence after that word (chapter 7: wrong version, then the fix)
WORD_PAUSES = {(32, 5): 2.4, (33, 5): 2.4, (34, 3): 2.2, (35, 3): 2.2, (36, 3): 2.2, (37, 3): 2.2, (38, 1): 2.6}
# V8 (owner 25 Dec 11:34Z): each wrong clip plays to its end before the fix is spoken (longer pauses, silence is fine)
WORD_PAUSES = {(32, 5): 3.5, (33, 5): 4.8, (34, 3): 3.9, (35, 3): 4.5, (36, 3): 5.0, (37, 3): 4.2, (38, 1): 4.8}
# V8: the RIGHT clip keeps its V7 length too (the fix used to start inside the old pause): +1.0 s after lines 32-37, +1.5 after 38
for _k in range(32, 38):
    PAUSES[_k] += 1.0
PAUSES[38] += 1.5
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())


# ---- V3 (corrections batch 01, 2026-12-11): patched take (learn/tools/v3_splice.py) + V3 script.json; PAUSES / MID
# above stay in V2 line indexes and are remapped through script.json "v3_map" (learn/tools/v3map.py).
import sys as _sys  # noqa: E402
_sys.path.insert(0, os.path.join(T, 'learn', 'tools'))
from v3map import remap_pauses  # noqa: E402
_S3 = json.load(open(os.path.join(D, 'script.json')))
WORDS = 'e2al002.words.json'
if _S3.get('v3_map'):
    RAW = os.path.join(T, 'public/e2al002/take-raw.v3.flac')     # lossless copy of v3_splice.py's take-raw.v3.wav (tracked in git)
    if not os.path.exists(RAW):
        RAW = os.path.join(T, 'public/e2al002/take-raw.v3.wav')
    WORDS = 'e2al002.words.v3.json'
    PAUSES, MID, V3_DROPPED_MID = remap_pauses(PAUSES, globals().get('MID', {}), _S3)
    if V3_DROPPED_MID:
        print('V3: in-line pauses dropped (word reworded):', V3_DROPPED_MID)
    # line 33 reworded: '...same player, by accident.' -> the mistake / fix pause moves from 'player.' (5) to 'accident.' (7)
    WORD_PAUSES = {(k, 7 if k == 33 else j): v for (k, j), v in WORD_PAUSES.items()}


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
    json.dump(fit, open(os.path.join(D, 'e2al002.fit.words.json'), 'w'))
    rep = {'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': fit[sum(len(s) for s in L[:k])]['start'], 'end': fit[sum(len(s) for s in L[:k + 1]) - 1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
