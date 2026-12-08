#!/usr/bin/env python3
"""E2AL-012 narration fit (audio-first), same method as E2AL-001/002. ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4,
one generation, no voice settings, tags per line; prompt 4,959 chars). Never regenerate.

No time-stretch, no pitch change. The take stays one file; the ONLY edit is inserting silence (teaching pauses, and the
game-speed possessions of chapters 1 and 12) at line ends / after a word, at the quietest 20 ms inside a silence that
ffmpeg silencedetect measured in the take itself.

  python3 learn/episodes/E2AL-012/_voice.py      (from template/)
  -> public/e2al012/voice.wav, learn/episodes/E2AL-012/e2al012.fit.words.json, .../voice-fit.json (cuts + checks)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al012/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al012/voice.wav')
LEAD = 3.2          # intro card before the first word
TAIL = 3.6          # end card after "More than a game."
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {0: 2.0, 1: 0.5, 2: 0.5, 3: 0.6, 4: 8.5, 5: 0.6, 6: 0.6, 7: 0.6, 8: 2.0, 9: 0.8, 10: 1.0, 11: 1.4, 12: 1.0,
          13: 1.2, 14: 2.0, 15: 0.6, 16: 0.8, 17: 1.0, 18: 2.0, 19: 1.4, 20: 2.0, 21: 0.6, 22: 1.0, 23: 1.0, 24: 2.2,
          25: 0.8, 26: 0.8, 27: 1.0, 28: 2.0, 29: 0.6, 30: 1.2, 31: 1.6, 32: 2.0, 33: 0.5, 34: 1.4, 35: 1.2, 36: 2.0,
          37: 0.5, 38: 1.0, 39: 0.8, 40: 2.0, 41: 0.8, 42: 0.8, 43: 0.6, 44: 0.6, 45: 2.0,
          46: 1.2, 47: 1.2, 48: 1.2, 49: 1.2, 50: 1.2, 51: 1.2, 52: 1.2, 53: 1.2, 54: 1.2, 55: 1.2, 56: 2.2,
          57: 11.5, 58: 11.5, 59: 2.0, 60: 0.8}
# (line, index of the word inside the line) -> extra silence after that word: the four high-post reads, the mistakes of
# chapter 11 (wrong version, then the fix), the game-speed possession 1 and the corrected possession 3
WORD_PAUSES = {(27, 2): 0.9, (27, 8): 0.9, (27, 11): 0.9,
               (46, 2): 1.8, (47, 2): 1.8, (48, 3): 1.8, (49, 4): 1.8, (50, 2): 1.8, (51, 3): 1.8, (52, 1): 2.0, (53, 2): 1.8,
               (54, 1): 2.0, (55, 0): 1.8, (56, 1): 2.0,
               (57, 1): 11.5, (59, 10): 10.5}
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
    words = json.load(open(os.path.join(D, 'e2al012.words.json')))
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
    json.dump(fit, open(os.path.join(D, 'e2al012.fit.words.json'), 'w'))
    rep = {'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': fit[sum(len(s) for s in L[:k])]['start'], 'end': fit[sum(len(s) for s in L[:k + 1]) - 1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
