#!/usr/bin/env python3
"""E2AL-026 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; 4,775 cr, 9 Dec 2026 ~18:42Z; flow PVfiAMpOZy8Fi0WUBHOp, node DtZUN4mFDQvIrWVTUJmx,
generation 5H68qtzhQwLYmKaarlc1, 304.2 s). Never regenerate. Word timings: Scribe from the TTS node (0 cr).

Same method as E2AL-004/006: the take stays one file; the ONLY edit is inserting silence at line boundaries / inside a
line, cut at the quietest 20 ms inside a silence measured by ffmpeg in the take itself. The long pause after line 37
("Watch it at game speed.") is the game-speed possession of chapter 11 (the picture plays, the narrator waits).

  python3 learn/episodes/E2AL-026/_voice.py      (from template/)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al026/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al026/voice.wav')
LEAD = 3.2          # intro card before the first word
TAIL = 3.6          # end card after "More than a game."
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {0: 1.0, 1: 0.5, 2: 1.1, 3: 1.1, 4: 0.5, 5: 1.1, 6: 1.1, 7: 1.1, 8: 0.5, 9: 1.1, 10: 1.1, 11: 0.5, 12: 1.8, 13: 1.1, 14: 0.5, 15: 1.1, 16: 2.0, 17: 0.5, 18: 1.1, 19: 1.8, 20: 0.5, 21: 1.1, 22: 1.1, 23: 2.0, 24: 0.5, 25: 1.1, 26: 2.0, 27: 0.5, 28: 1.1, 29: 2.0, 30: 0.5, 31: 1.1, 32: 2.2, 33: 0.5, 34: 1.1, 35: 2.4, 36: 1.5, 37: 14.0, 38: 1.2, 39: 1.5, 40: 0.5, 41: 1.0, 42: 1.0, 43: 1.0, 44: 1.0, 45: 1.0, 46: 1.0, 47: 0.5, 48: 0.8}
# extra silence INSIDE a line, after the given word: the incorrect clip plays out before the correction
MID = {(41, 'trap.'): 1.6, (42, 'spacing.'): 1.6, (43, 'middle.'): 1.6, (44, 'passes.'): 1.6, (45, 'scanning.'): 1.6, (46, 'press.'): 1.6}
# V2 (13 Dec 2026, owner QA C-026-2 / SYS-11): words REMOVED from the take, (line, number of leading words). Line 2 starts
# "In E2A Learn twenty-five, we built the 1-2-2 press": the episode number is not quoted any more, the narrator says
# "We built the 1-2-2 press. Now we attack it." Cut from the quietest point of the silence before "In" to the quietest
# point of the breath before "we" (5 ms fades); the same take, no new voice.
DROP = {2: 4}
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
    words = json.load(open(os.path.join(D, 'e2al026.words.json')))
    x = load(RAW)
    # words per line
    L, i = [], 0
    for tag, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['w']) for w in seg] == [norm(t) for t in text.split()], (len(L), [w['w'] for w in seg])
        L.append(seg)
        i += n
    assert i == len(words)
    # V2 drop: cut the take, shift the later words, keep script.json as the record of what the take says
    for k, n in DROP.items():
        prev_end = L[k - 1][-1]['e']
        gap = [(a, b) for a, b in silences(RAW, d=0.15) if b > prev_end - 0.6 and a < L[k][0]['s'] + 0.2]
        a0, b0 = max(gap, key=lambda ab: ab[1] - ab[0])
        A = quietest(x, a0 + (b0 - a0) / 4, b0 - (b0 - a0) / 4)
        # alignment runs ~0.1-0.3 s late here: search the breath between the last dropped word and the first kept one
        # in the measured envelope (lowest 20 ms window), 0.25 s either side of the aligned boundary
        B = quietest(x, L[k][n - 1]['e'] - 0.25, L[k][n]['s'] + 0.1)
        f = int(0.005 * SR)
        ia, ib = int(round(A * SR)), int(round(B * SR))
        x[ia - f:ia] *= np.linspace(1, 0, f, dtype=np.float32)
        x[ib:ib + f] *= np.linspace(0, 1, f, dtype=np.float32)
        x = np.concatenate([x[:ia], x[ib:]])
        cutlen = (ib - ia) / SR
        for seg in L:
            for w in seg:
                for key in ('s', 'e'):
                    if w[key] >= B - 1e-6:
                        w[key] = round(w[key] - cutlen, 3)
        L[k] = L[k][n:]
        print(f'drop line {k}: {n} words, take {A:.3f}-{B:.3f} s removed ({cutlen:.3f} s)')
    edited = '/tmp/e2al26-take-edited.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', edited],
                   input=x.tobytes(), check=True)
    sil = silences(edited)
    sil_short = silences(edited, d=0.1)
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
    json.dump(fit, open(os.path.join(D, 'e2al026.fit.words.json'), 'w'))
    rep = {'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': fit[sum(len(s) for s in L[:k])]['start'], 'end': fit[sum(len(s) for s in L[:k + 1]) - 1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
