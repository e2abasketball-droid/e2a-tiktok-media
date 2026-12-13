#!/usr/bin/env python3
"""E2AL-046 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; 4,876 cr, 10 Dec 2026 ~04:50Z; flow 4fUrzaggNBkM7kA160AJ, node OVBgRgrYRgfzw67O6lAt,
session Ti7CB9qFR0z3DJ9sCdgT, 305.1 s). Never regenerate. Word timings: Scribe from the TTS node (0 cr).

Same method as E2AL-026/038: the take stays one file; the ONLY edit is inserting silence at line boundaries / inside a
line, cut at the quietest 20 ms inside a silence measured by ffmpeg in the take itself. The long pause after line 48
("Watch them at game speed.") is the three possessions of chapter 10 at game speed (the picture plays, the narrator
waits); the tactical replay follows under lines 49 / 50 / 51. Chapter 9: a pause inside each mistake line, after the
mistake's name, so the incorrect clip plays out before the correction.

  python3 learn/episodes/E2AL-046/_voice.py      (from template/)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al046/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al046/voice.wav')
LEAD = 3.2          # intro card before the first word
TAIL = 3.6          # end card after "More than a game."
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {0: 0.8, 1: 0.5, 3: 0.3, 4: 0.3, 5: 0.4, 6: 0.5, 8: 0.3, 9: 0.4, 10: 0.5, 12: 0.3, 13: 0.4, 14: 0.5, 16: 0.3,
          17: 0.4, 18: 0.5, 20: 0.3, 21: 0.3, 22: 0.3, 23: 0.3, 24: 0.4, 25: 0.5, 26: 0.3, 27: 0.3, 28: 0.4, 29: 0.5,
          31: 0.3, 33: 0.3, 34: 0.4, 35: 0.5, 37: 0.4, 38: 0.4, 39: 0.5, 46: 0.6, 47: 0.5, 48: 21.0,
          49: 0.5, 50: 0.5, 51: 0.8, 52: 0.5}
# extra silence INSIDE a line, after the given word: the incorrect clip plays out before the correction
MID = {(40, 'dribbling.'): 1.5, (41, 'defender.'): 1.5, (42, 'teammates.'): 1.5, (43, 'court.'): 1.5,
       (44, 'passes.'): 1.5, (45, 'width.'): 1.5, (46, 'escape.'): 1.5}
# V2 (13 Dec 2026, audit C-046-1 / SYS-11, no new voice): take intervals REMOVED (raw seconds, measured on the take's own
# envelope): "In E2A Learn eighteen," (silence before 'In' at 14.50 s, -90 dB, to the dip before 'we' at 16.41 s, -62 dB).
# Words inside are dropped; the first kept word is re-cased ('we' -> 'We').
REMOVE = [(14.50, 16.41, 'We')]
FADE = 0.005        # 5 ms fades at each removal edge (no click)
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
    words = json.load(open(os.path.join(D, 'e2al046.words.json')))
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
    nf = int(FADE * SR)
    ev = sorted([(c['cut'], 'cut', c) for c in cuts] + [(r[0], 'rm', r) for r in REMOVE], key=lambda e: e[0])
    for t, kind, c in ev:
        ci = int(round(t * SR))
        if kind == 'cut':
            parts += [x[last:ci], np.zeros(int(round(c['pause'] * SR)), np.float32)]
            last = ci
        else:
            seg = x[last:ci].copy()
            seg[-nf:] *= np.linspace(1, 0, nf, dtype=np.float32)
            parts.append(seg)
            last = int(round(c[1] * SR))
            x = x.copy()
            x[last:last + nf] *= np.linspace(0, 1, nf, dtype=np.float32)
    parts += [x[last:], np.zeros(int(TAIL * SR), np.float32)]
    y = np.concatenate(parts)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', OUT],
                   input=y.tobytes(), check=True)

    def shift(t):
        return LEAD + t + sum(c['pause'] for c in cuts if c['cut'] <= t) - sum(b - a for a, b, _ in REMOVE if b <= t)

    fit, recase = [], None
    for k, seg in enumerate(L):
        for w in seg:
            r = [r for r in REMOVE if r[0] <= (w['s'] + w['e']) / 2 <= r[1]]
            if r:
                recase = r[0][2]
                continue
            txt = w['w']
            if recase:
                txt, recase = recase + txt[len(recase):], None
            fit.append({'text': txt, 'start': round(shift(max(w['s'], max([b for a, b, _ in REMOVE if a < w['s'] < b + 0.1] or [0]))), 3),
                        'end': round(shift(w['e']), 3), 'line': k})
    # checks: no word straddles a cut (alignment), each cut lies inside a measured silence, words in order
    def lvl(c, w=0.04):
        seg = x[max(0, int((c - w) * SR)):int((c + w) * SR)]
        return round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1)
    for c in cuts:
        c['rms_db_pm40ms'] = lvl(c['cut'])
    bad = [c['cut'] for c in cuts if c['rms_db_pm40ms'] > -50]
    order = all(fit[j]['start'] <= fit[j + 1]['start'] + 1e-6 for j in range(len(fit) - 1))
    dur = len(y) / SR
    json.dump(fit, open(os.path.join(D, 'e2al046.fit.words.json'), 'w'))
    rep = {'take_s': round(len(x) / SR, 3), 'removed': [[a, b] for a, b, _ in REMOVE], 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': min(w['start'] for w in fit if w['line'] == k), 'end': max(w['end'] for w in fit if w['line'] == k)} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
