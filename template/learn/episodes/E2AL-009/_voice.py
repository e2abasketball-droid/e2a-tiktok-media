#!/usr/bin/env python3
"""E2AL-009 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; prompt 4,704 chars). VOICE ON HOLD (credits): the take is generated only when the owner /
coordinator gives the go. Never regenerate it. Until then the edit runs on e2al009.est.words.json (_estwords.py).

No time-stretch, no pitch change, no line-by-line re-join. The take stays one file; the ONLY edit is inserting silence
at line boundaries (pauses.json: the same plan the estimate uses, incl. >= 2.4 s before each chapter for the silent
chapter card), each cut at the quietest 20 ms INSIDE a silence that ffmpeg silencedetect measured in the take itself.
A boundary without a measured silence >= 0.22 s next to it gets no pause (reported).

  take: public/e2al009/take-raw.mp3, Scribe words: learn/episodes/E2AL-009/e2al009.words.json [{w, s, e}]
  python3 learn/episodes/E2AL-009/_voice.py      (from template/)
  -> public/e2al009/voice.wav, learn/episodes/E2AL-009/e2al009.fit.words.json, .../voice-fit.json (cuts + checks)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al009/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al009/voice.wav')
_P = json.load(open(os.path.join(D, 'pauses.json')))
LEAD, TAIL = _P['lead'], _P['tail']
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {int(k): v for k, v in _P['after_line'].items()}
MID = {}            # no in-line pauses: the incorrect clips land on the correction word inside the line
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())


# ---- V3 (corrections batch 01, 2026-12-11): patched take (learn/tools/v3_splice.py) + V3 script.json; PAUSES / MID
# above stay in V2 line indexes and are remapped through script.json "v3_map" (learn/tools/v3map.py).
import sys as _sys  # noqa: E402
_sys.path.insert(0, os.path.join(T, 'learn', 'tools'))
from v3map import remap_pauses  # noqa: E402
_S3 = json.load(open(os.path.join(D, 'script.json')))
WORDS = 'e2al009.words.json'
# V6 (owner tactical review 20 Dec): NEW full take (flow 7mhM0xdiPIWJyJgorRPE), Scribe words without the leading tag
if _S3.get('version') == 'V6' or not _S3.get('v3_map'):
    RAW = os.path.join(T, 'public/e2al009/take-raw.v6.mp3')
    WORDS = 'e2al009.words.v6.json'
elif _S3.get('v3_map'):
    RAW = os.path.join(T, 'public/e2al009/take-raw.v3.flac')     # lossless copy of v3_splice.py's take-raw.v3.wav (tracked in git)
    if not os.path.exists(RAW):
        RAW = os.path.join(T, 'public/e2al009/take-raw.v3.wav')
    WORDS = 'e2al009.words.v3.json'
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
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    words = json.load(open(os.path.join(D, WORDS)))
    x = load(RAW)
    sil = silences(RAW)
    sil_short = silences(RAW, d=0.1)
    # words per line
    L, i = [], 0
    for ln in lines:
        tag, text = ln[0], ln[1]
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
            # Scribe pads a word's end up to the next word: a word must not swallow an inserted pause (end <= the cut)
            e = min([w['e']] + [c['cut'] for c in cuts if w['s'] < c['cut'] < w['e']])
            fit.append({'text': w['w'], 'start': round(shift(w['s']), 3), 'end': round(shift(e - 1e-4), 3), 'line': k})
    # checks: no word straddles a cut (alignment), each cut lies inside a measured silence, words in order
    def lvl(c, w=0.04):
        seg = x[max(0, int((c - w) * SR)):int((c + w) * SR)]
        return round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1)
    for c in cuts:
        c['rms_db_pm40ms'] = lvl(c['cut'])
    bad = [c['cut'] for c in cuts if c['rms_db_pm40ms'] > -50]
    order = all(fit[j]['start'] <= fit[j + 1]['start'] + 1e-6 for j in range(len(fit) - 1))
    dur = len(y) / SR
    json.dump(fit, open(os.path.join(D, 'e2al009.fit.words.json'), 'w'))
    rep = {'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': fit[sum(len(s) for s in L[:k])]['start'], 'end': fit[sum(len(s) for s in L[:k + 1]) - 1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
