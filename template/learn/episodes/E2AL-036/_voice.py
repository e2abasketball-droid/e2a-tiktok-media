#!/usr/bin/env python3
"""E2AL-036 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; 4,986 cr, 10 Dec 2026 ~00:51Z; flow vBmRF74HJRmYn8dslcS6, node 0eibvuyWAIpYlXOcCZzI,
generation xkacoRGJlidPoQ3wKIRg, 316.1 s). Never regenerate. Word timings: Scribe from the TTS node (0 cr, node
DSHcRYF5iUAhqoq6Oi2x).

Same method as E2AL-004/006: the take stays one file; the ONLY edit is inserting silence at line boundaries / inside a
line, cut at the quietest 20 ms inside a silence measured by ffmpeg in the take itself. Chapter 10: after line 50
("Three possessions at game speed.") each possession plays at game speed in a long pause, then its tactical replay under
lines 51 / 52 / 53.

  python3 learn/episodes/E2AL-036/_voice.py      (from template/)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al036/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al036/voice.wav')
LEAD = 2.8          # intro card before the first word
TAIL = 3.0          # end card after "More than a game."
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {0: 0.6, 3: 0.4, 5: 0.4, 9: 0.4, 10: 0.4, 13: 0.4, 14: 0.4, 15: 0.4, 18: 0.4, 19: 0.4, 20: 0.4, 23: 0.5, 24: 0.4, 26: 0.5,
          27: 0.5, 28: 0.5, 29: 0.4, 32: 0.6, 33: 0.4, 34: 0.4, 37: 0.4, 38: 0.6, 39: 0.5, 47: 0.4,
          # chapter 10: each possession = game speed, then the tactical replay; the line plays over the live run
          50: 1.2, 51: 7.1, 52: 7.3, 53: 7.6}
# extra silence INSIDE a line, after the given word: the incorrect clip plays out before the correction
MID = {(41, 'corner.'): 0.45, (42, 'early.'): 0.45, (43, 'pass.'): 0.45, (44, 'teammates.'): 0.45, (45, 'outlet.'): 0.45,
       (46, 'pass.'): 0.45, (47, 'line.'): 0.45, (48, 'shot.'): 0.45}
# V2 (13 Dec 2026, owner QA C-036-3 / SYS-11: cite other videos by title, never by number): words REMOVED from the take,
# (line, first word index, number of words). The take is cut at the quietest 20 ms of the measured silence before the
# first and after the last removed word (no new voice). Line 36 "In E2A Learn thirty-five, the 1-3-1 traps ..." ->
# "The 1-3-1 traps ..." (the chapter title on screen already names the trap). Extra pause after line 35 (0.35 s) keeps
# a sentence break after "Breaking a 1-3-1 half-court trap."
REMOVE = [(36, 0, 4)]
RECAP = {(36, 4): 'The'}          # first kept word, capitalised in the fitted words / SRT
PAUSES[35] = 0.35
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
    words = json.load(open(os.path.join(D, 'e2al036.words.json')))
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
    # V2 removals: [r0, r1] of the take, both ends inside measured silences
    removed, gone = [], set()
    for k, j0, n in REMOVE:
        seg = L[k][j0:j0 + n]
        prev_e = L[k][j0 - 1]['e'] if j0 > 0 else L[k - 1][-1]['e']
        nxt_s = L[k][j0 + n]['s'] if j0 + n < len(L[k]) else L[k + 1][0]['s']
        def pick(lo, hi):
            cand = [(a, b) for a, b in sil_short if b > lo and a < hi and b - a >= 0.08]
            a, b = min(cand, key=lambda ab: abs((ab[0] + ab[1]) / 2 - (lo + hi) / 2))
            q = (b - a) / 4
            return quietest(x, a + q, b - q), (a, b)
        r0, s0 = pick(prev_e - 0.2, seg[0]['s'] + 0.3)
        r1, s1 = pick(seg[-1]['e'] - 0.3, nxt_s + 0.3)
        removed.append({'line': k, 'words': [w['w'] for w in seg], 'cut': [round(r0, 4), round(r1, 4)], 'silences': [s0, s1],
                        'removed_s': round(r1 - r0, 3)})
        gone |= {id(w) for w in seg}
    for r in removed:                      # a pause that falls inside a removed span is inserted at its start
        for c in cuts:
            if r['cut'][0] < c['cut'] < r['cut'][1]:
                c['cut'] = r['cut'][0]
    # assemble: lead + take with inserted silence (pauses) and removed spans + tail
    ev = [(c['cut'], 'pause', c) for c in cuts] + [(r['cut'][0], 'remove', r) for r in removed]
    parts, last = [np.zeros(int(LEAD * SR), np.float32)], 0
    for t, kind, c in sorted(ev, key=lambda e: (e[0], e[1] == 'remove')):
        ci = int(round(t * SR))
        parts.append(x[last:ci])
        if kind == 'pause':
            parts.append(np.zeros(int(round(c['pause'] * SR)), np.float32))
            last = ci
        else:
            last = int(round(c['cut'][1] * SR))
    parts += [x[last:], np.zeros(int(TAIL * SR), np.float32)]
    y = np.concatenate(parts)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', OUT],
                   input=y.tobytes(), check=True)

    def shift(t):
        return LEAD + t + sum(c['pause'] for c in cuts if c['cut'] <= t) - sum(r['removed_s'] for r in removed if r['cut'][1] <= t)

    fit = []
    for k, seg in enumerate(L):
        for j, w in enumerate(seg):
            if id(w) in gone:
                continue
            fit.append({'text': RECAP.get((k, j), w['w']), 'start': round(shift(w['s']), 3), 'end': round(shift(w['e']), 3), 'line': k})
    # checks: no word straddles a cut (alignment), each cut lies inside a measured silence, words in order
    def lvl(c, w=0.04):
        seg = x[max(0, int((c - w) * SR)):int((c + w) * SR)]
        return round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1)
    for c in cuts:
        c['rms_db_pm40ms'] = lvl(c['cut'])
    bad = [c['cut'] for c in cuts if c['rms_db_pm40ms'] > -50]
    order = all(fit[j]['start'] <= fit[j + 1]['start'] + 1e-6 for j in range(len(fit) - 1))
    dur = len(y) / SR
    json.dump(fit, open(os.path.join(D, 'e2al036.fit.words.json'), 'w'))
    rep = {'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'removed': removed, 'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': [w for w in fit if w['line'] == k][0]['start'], 'end': [w for w in fit if w['line'] == k][-1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
