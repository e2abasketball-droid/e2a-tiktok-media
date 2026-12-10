#!/usr/bin/env python3
"""E2AL-056 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; Nathaniel eleven_v4 ONE take 2,499.5 cr, 298.16 s: flow zfqEDOY8ls3OqzZNqVMN node dPoFvU9YLhfkc7gt2D0K session Ui2oyVOD9OQvIKXhxqnL gen ujHAHMRHkmeFoVqlEybd. Scribe 0 cr node 3AF2CzXLC68WBs2jEgi8 session pd5Pp7KyA5bphMSFzlFq gen c9DUuopGBqdoJFhYUo2x (787/787 words, no repeats). NEVER regenerate.). Never regenerate. Word timings: Scribe (0 cr) on the take.

No time-stretch, no pitch change, no line-by-line re-join. The take stays one file; the ONLY edit is inserting silence
(teaching pauses) at line boundaries, and each cut point is the quietest 20 ms INSIDE a silence that ffmpeg silencedetect
measured in the take itself (not the TTS alignment). A boundary without a measured silence next to it gets no pause.

  python3 learn/episodes/E2AL-056/_voice.py      (from template/)
  -> public/e2al056/voice.wav, learn/episodes/E2AL-056/e2al056.fit.words.json, .../voice-fit.json (cuts + checks)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al056/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al056/voice.wav')
LEAD = 3.5          # intro card before the first word
TAIL = 4.0          # end card after "More than a game."
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {0: 0.5, 1: 1.0, 2: 0.8, 3: 1.2, 4: 1.4, 5: 1.4, 6: 1.3, 7: 1.2, 8: 1.2, 9: 1.1, 10: 1.3, 11: 1.2, 12: 1.2, 13: 1.4, 14: 1.3, 15: 1.6, 16: 1.6, 17: 1.2, 18: 1.4, 19: 1.2, 20: 1.3, 21: 1.8, 22: 1.2, 23: 1.3, 24: 1.4, 25: 1.3, 26: 2.0, 27: 1.2, 28: 1.4, 29: 1.3, 30: 1.3, 31: 1.9, 32: 1.2, 33: 1.3, 34: 1.4, 35: 1.6, 36: 1.6, 37: 1.2, 38: 1.8, 39: 1.4, 40: 1.6, 41: 1.4, 42: 0.8, 43: 2.2, 44: 2.2, 45: 2.4, 46: 2.4, 47: 0.6, 48: 0.9, 49: 0.9, 50: 0.9, 51: 0.9, 52: 0.9, 53: 1.4, 54: 1.3, 55: 1.1, 56: 1.3, 57: 1.1, 58: 1.3, 59: 1.1, 60: 1.3, 61: 1.1, 62: 1.3, 63: 1.1, 64: 1.3, 65: 1.1, 66: 1.3, 67: 1.4, 68: 0.5, 69: 6.5, 70: 6.5, 71: 6.5, 72: 7.0, 73: 0.62}
# brief 4-6 min: teaching pauses scaled to 40% (min 0.3 s), game possessions 4.0-4.5 s (game speed + replay)
PAUSES = {k: (v if k in (69, 70, 71, 72) else max(0.3, round(v * 0.4, 2))) for k, v in PAUSES.items()}
PAUSES.update({69: 4.0, 70: 5.0, 71: 4.3, 72: 3.2})   # replays ~3.5 s each, same total
# extra silence INSIDE a line, after the given word (sentence end)
MID = {(73, 'early.'): 0.35, (73, 'exchange.'): 0.35, (73, 'fake.'): 0.35}
# Scribe runs ~0.5 s late at these two line breaks ("replay." and "contested." stretched over the silence): force the
# measured silence that really sits between the lines (checked against the take's silencedetect speech segments)
FORCE = {68: 268.35, 69: 273.3}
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
    words = json.load(open(os.path.join(D, 'e2al056.words.json')))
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
    for key_, p in MID.items():
        k, word, nth = (key_ + (0,))[:3]
        j = [i for i, w in enumerate(L[k]) if norm(w['w']) == norm(word)][nth]
        bounds.append((k, j, p))
    for k, j, pause in sorted(bounds, key=lambda b: (b[0], b[1] if b[1] >= 0 else 999)):
        e, s = (L[k][-1]['e'], L[k + 1][0]['s']) if j < 0 else (L[k][j]['e'], L[k][j + 1]['s'])
        cand = [(a, b) for a, b in sil if b > e - 0.45 and a < s + 0.45 and b - a >= 0.22]
        if j < 0 and k in FORCE:
            cand = [(a, b) for a, b in sil if a <= FORCE[k] <= b]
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
            # Scribe pads word ends into the silence: a word never ends after a cut that follows its start
            e = min([w['e']] + [c['cut'] - 0.001 for c in cuts if w['s'] < c['cut'] < w['e']])
            fit.append({'text': w['w'], 'start': round(shift(w['s']), 3), 'end': round(shift(e), 3), 'line': k})
    # checks: no word straddles a cut (alignment), each cut lies inside a measured silence, words in order
    def lvl(c, w=0.04):
        seg = x[max(0, int((c - w) * SR)):int((c + w) * SR)]
        return round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1)
    for c in cuts:
        c['rms_db_pm40ms'] = lvl(c['cut'])
    bad = [c['cut'] for c in cuts if c['rms_db_pm40ms'] > -50]
    order = all(fit[j]['start'] <= fit[j + 1]['start'] + 1e-6 for j in range(len(fit) - 1))
    dur = len(y) / SR
    json.dump(fit, open(os.path.join(D, 'e2al056.fit.words.json'), 'w'))
    rep = {'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': fit[sum(len(s) for s in L[:k])]['start'], 'end': fit[sum(len(s) for s in L[:k + 1]) - 1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
