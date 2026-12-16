#!/usr/bin/env python3
"""E2AL-058 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; 2,499 cr, 10 Dec 2026 ~20:39Z; flow 1nNgO6OsJqELVJO08RZn, node aWaB3XUIV6rg7Cfh1F4d,
session KhFlOnpkhKbnuaLrtj1v, generation u1ooJxTnCCyWTRICkxCy, 308.5 s). Never regenerate. Word timings: Scribe from the
TTS node (node A90SjTICdTDhqeIFMwht, 0 cr, 778 words exact). Independent ASR check of the audio file (Scribe on the
uploaded take, node eSRpfqx50ukMm9qzLXBs): 799/799 normalised tokens identical to the script, no repeated or missing lines.

Same method as E2AL-004/006/026: the take stays one file; the ONLY edit is inserting silence at line boundaries / inside a
line, cut at the quietest 20 ms inside a silence measured by ffmpeg in the take itself. The longer pauses after lines 51,
53 and 55 ("Situation one/two/three ...") let the game-speed possession play before the tactical replay.

  python3 learn/episodes/E2AL-058/_voice.py      (from template/)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al058/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al058/voice.wav')
LEAD = 2.6          # intro card before the first word
TAIL = 3.6          # end card after "More than a game."
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {0: 0.45, 1: 0.2, 2: 0.25, 3: 0.25, 4: 0.25, 5: 0.45, 6: 0.2, 7: 0.25, 8: 0.25, 9: 0.25, 10: 0.45, 11: 0.2, 12: 0.25, 13: 0.25, 14: 0.25, 15: 0.45, 16: 0.2, 17: 0.25, 18: 0.25, 19: 0.25, 20: 0.45, 21: 0.2, 22: 0.25, 23: 0.25, 24: 0.25, 25: 0.25, 26: 0.25, 27: 0.45, 28: 0.2, 29: 0.25, 30: 0.25, 31: 0.25, 32: 0.45, 33: 0.2, 34: 0.25, 35: 0.25, 36: 0.25, 37: 0.45, 38: 0.2, 39: 0.25, 40: 0.25, 41: 0.25, 42: 0.45, 43: 0.2, 44: 0.25, 45: 0.25, 46: 0.25, 47: 0.25, 48: 0.25, 49: 0.45, 50: 0.2, 51: 6.0, 52: 0.45, 53: 7.0, 54: 0.45, 55: 9.6, 56: 0.55, 57: 0.45, 58: 0.5}
# extra silence INSIDE a line, after the given word: the mistake clip plays out before the correction
MID = {(44, 'them.'): 1.0, (45, 'press.'): 1.0, (46, 'line.'): 1.0, (47, 'layup.'): 1.0, (48, 'numbers.'): 1.0, (49, 'jogs.'): 1.0}
# V3 (16 Dec 2026, owner audio audit): Scribe word times run ~0.2-0.3 s late, so for (48, 'numbers.') the nearest
# measured silence to the aligned boundary was the 0.11 s gap AFTER "Go" (take 246.65-246.75) and the 1.0 s pause fell
# in "...numbers. Go -- only when sure.". Measured in the take itself (10 ms RMS): "numbers." ends 246.28, silence
# 246.30-246.43 at -84..-90 dB, "Go" 246.45-246.65. For these boundaries the cut is searched ONLY inside the given take
# window (measured, not aligned). All other cuts are unchanged (checked: 62/63 cut times identical to V2).
GAP_WINDOW = {(48, 'numbers.'): (246.25, 246.45)}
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
    words = json.load(open(os.path.join(D, 'e2al058.words.json')))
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
        gw = GAP_WINDOW.get((k, L[k][j]['w'] if j >= 0 else None))
        if gw:
            cand = [(max(a, gw[0]), min(b, gw[1])) for a, b in sil_short if b > gw[0] and a < gw[1]]
            assert cand, ('no measured silence in', k, gw)
        else:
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
    json.dump(fit, open(os.path.join(D, 'e2al058.fit.words.json'), 'w'))
    rep = {'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': fit[sum(len(s) for s in L[:k])]['start'], 'end': fit[sum(len(s) for s in L[:k + 1]) - 1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
