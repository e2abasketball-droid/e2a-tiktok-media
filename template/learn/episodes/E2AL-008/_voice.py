#!/usr/bin/env python3
"""E2AL-008 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; 4,961 cr, owner OK 2026-12-08 18:50Z; flow sd0iMECcmd9MoCAPUyEp, node 28QAW3YB1iTpPaz9OjPv,
session FfAeI4lJHI1i8u6oCNDn, 299.15 s). Never regenerate. Same method as E2AL-008 (silence inserted only inside measured
silences); WORD_PAUSES: the mistakes of chapter 9 show the wrong version, then the fix. Long pauses after lines 37-39
= the three game-speed possessions of chapter 10 (shown live before their narrated replay).

No time-stretch, no pitch change, no line-by-line re-join. The take stays one file; the ONLY edit is inserting silence
(teaching pauses) at a few line boundaries, and each cut point is the quietest 20 ms INSIDE a silence that ffmpeg
silencedetect measured in the take itself (not the TTS alignment, which can be 0.1-0.4 s off: the z23 V1 defect).
A boundary without a measured silence >= 0.22 s next to it gets no pause (reported).

  python3 learn/episodes/E2AL-008/_voice.py      (from template/)
  -> public/e2al008/voice.wav, learn/episodes/E2AL-008/e2al008.fit.words.json, .../voice-fit.json (cuts + checks)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al008/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al008/voice.wav')
LEAD = 3.2          # intro card before the first word
TAIL = 3.8          # end card after the last line
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {0: 1.6, 1: 0.4, 2: 0.4, 3: 0.7, 4: 0.5, 5: 1.1, 6: 1.1, 7: 1.5, 8: 0.8, 9: 1.5, 10: 0.9, 11: 0.9, 12: 1.5,
          13: 0.3, 14: 1.0, 15: 1.0, 16: 0.8, 17: 1.5, 18: 0.4, 19: 0.8, 20: 0.9, 21: 1.5, 22: 0.6, 23: 0.8, 24: 1.5,
          25: 0.6, 26: 1.0, 27: 1.5, 28: 1.0, 29: 1.5, 30: 0.6, 31: 0.6, 32: 0.6, 33: 0.6, 34: 0.6, 35: 0.6, 36: 0.6,
          37: 7.8, 38: 7.2, 39: 6.4, 40: 1.2, 41: 0.8}
# (line, index of the word inside the line) -> extra silence after that word (chapter 7: wrong version, then the fix)
WORD_PAUSES = {(30, 4): 1.1, (31, 1): 1.1, (32, 2): 1.1, (33, 6): 1.1, (34, 4): 1.1, (35, 3): 1.1, (36, 3): 1.1, (37, 4): 1.1}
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
    words = json.load(open(os.path.join(D, 'e2al008.words.json')))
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
    json.dump(fit, open(os.path.join(D, 'e2al008.fit.words.json'), 'w'))
    rep = {'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': fit[sum(len(s) for s in L[:k])]['start'], 'end': fit[sum(len(s) for s in L[:k + 1]) - 1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
