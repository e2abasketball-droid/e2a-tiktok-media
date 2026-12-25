#!/usr/bin/env python3
"""E2AL-038 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; 4,974 cr, 10 Dec 2026 ~01:00Z; flow 6vNtrv6wlbtMyVNcZEsc, node dGnm9MzAEqrLBZBBVBCR,
generation 0vSJ8qHgNCN7UeFRre0Q, 320.4 s). Never regenerate. Word timings: Scribe from the TTS node (0 cr).

Same method as E2AL-004/006: the take stays one file; the ONLY edit is inserting silence at line boundaries / inside a
line, cut at the quietest 20 ms inside a silence measured by ffmpeg in the take itself. The long pauses after lines 60 / 62 / 64
("Possession one / two / three ...") are the three possessions of chapter 11 at game speed (the picture plays, the narrator
waits); the tactical replay follows under lines 61 / 63 / 65. Chapter 10: a pause inside each mistake line, after the
mistake, so the incorrect clip plays out before the correction.

  python3 learn/episodes/E2AL-038/_voice.py      (from template/)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al038/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al038/voice.wav')
LEAD = 3.2          # intro card before the first word
TAIL = 3.6          # end card after "More than a game."
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {0: 1.0, 1: 0.5, 2: 0.7, 3: 0.7, 4: 0.7, 5: 1.6, 6: 1.6, 7: 0.5, 8: 0.9, 9: 1.0, 10: 1.0, 11: 1.4, 12: 1.0, 13: 0.5, 14: 1.0, 15: 0.7, 16: 0.7, 17: 0.7, 18: 1.0, 19: 0.5, 20: 0.5, 21: 0.5, 22: 1.5, 23: 2.3, 24: 1.0, 25: 0.5, 26: 0.5, 27: 0.5, 28: 0.5, 29: 0.7, 30: 1.6, 31: 0.5, 32: 0.5, 33: 0.5, 34: 0.7, 35: 1.8, 36: 0.5, 37: 0.5, 38: 0.5, 39: 0.5, 40: 0.7, 41: 1.0, 42: 0.5, 43: 0.5, 44: 0.5, 45: 1.0, 46: 0.5, 47: 0.5, 48: 0.5, 49: 1.6, 50: 0.5, 51: 0.5, 52: 0.5, 53: 0.5, 54: 0.5, 55: 0.5, 56: 0.5, 57: 0.5, 58: 1.0, 59: 0.5, 60: 6.6, 61: 1.6, 62: 6.2, 63: 1.4, 64: 10.8, 65: 3.0, 66: 1.0}
# extra silence INSIDE a line, after the given word: the incorrect clip plays out before the correction
MID = {(51, 'referee.'): 1.8, (52, 'turnover.'): 1.8, (53, 'ball.'): 1.8, (54, 'basket.'): 1.8, (55, 'early.'): 1.8,
       (56, 'trailer.'): 1.8, (57, 'closeouts.'): 1.8, (58, 'balance.'): 1.8}
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())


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
    words = json.load(open(os.path.join(D, 'e2al038.words.json')))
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
        if not cand:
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
    json.dump(fit, open(os.path.join(D, 'e2al038.fit.words.json'), 'w'))
    rep = {'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': fit[sum(len(s) for s in L[:k])]['start'], 'end': fit[sum(len(s) for s in L[:k + 1]) - 1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
