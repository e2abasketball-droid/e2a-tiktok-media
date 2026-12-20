#!/usr/bin/env python3
"""E2AL-019 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; 4,812 cr, 9 Dec 2026 ~10:58Z; flow GWCLRJosvNSIyP8jf7Vz, node VjOpuZHCsKalQc0y22UL,
generation xAgpiAuJlqRCHkvIRx0d, 314.1 s). Never regenerate. Word timings: Scribe from the TTS node (0 cr).

Same method as E2AL-004/006: the take stays one file; the ONLY edit is inserting silence at line boundaries / inside a
line, cut at the quietest 20 ms inside a silence measured by ffmpeg in the take itself. The long pause after line 40
("Watch it at game speed.") is the game-speed possession of chapter 11 (the picture plays, the narrator waits).

  python3 learn/episodes/E2AL-019/_voice.py      (from template/)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, os.environ.get('E2AL19_RAW', 'public/e2al019/take-raw.mp3'))
OUT = os.path.join(T, 'public/e2al019/voice.wav')
LEAD = 3.2          # intro card before the first word
TAIL = 3.6          # end card after "More than a game."
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {0: 0.6, 1: 0.35, 2: 0.45, 3: 0.6, 4: 0.35, 5: 0.45, 6: 0.6, 7: 0.35, 8: 0.45, 9: 0.45, 10: 0.6, 11: 0.35, 12: 0.45, 13: 0.45, 14: 0.6, 15: 0.35, 16: 0.45, 17: 0.45, 18: 0.6, 19: 0.35, 20: 0.45, 21: 0.45, 22: 0.6, 23: 0.35, 24: 0.45, 25: 0.6, 26: 0.35, 27: 0.45, 28: 0.6, 29: 0.35, 30: 0.45, 31: 0.45, 32: 0.6, 33: 0.35, 34: 0.45, 35: 0.45, 36: 0.6, 37: 0.35, 38: 0.45, 39: 1.6, 40: 9.0, 41: 0.8, 42: 0.6, 43: 0.35, 44: 0.5, 45: 0.5, 46: 0.5, 47: 0.5, 48: 0.6, 49: 0.35, 50: 0.7}
# extra silence INSIDE a line, after the given word: the incorrect clip plays out before the correction
# V3 (20 Dec 2026): line 39 is the 3 v 2 spacing lesson (patch take); pauses let each read play out under the picture.
# key (line, word[, n]) = after the n-th occurrence of word in that line
MID = {(39, 'basket.'): 0.3, (39, 'problems.'): 0.6, (39, 'corner.', 1): 1.5, (39, 'inside.', 2): 1.5,
       (44, 'early.'): 1.3, (45, 'escape.'): 1.3, (46, 'defender.'): 1.3, (47, 'angles.'): 1.3, (48, 'pressure.'): 1.3}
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
    words = json.load(open(os.path.join(D, os.environ.get('E2AL19_WORDS', 'e2al019.words.json'))))
    x = load(RAW)
    sil = silences(RAW)
    sil_short = silences(RAW, d=0.1)
    # words per line
    L, i = [], 0
    for tag, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        mt = lambda u: norm(u).replace('meter', 'metre')      # SYS-10 respelled the caption only: the take says metre
        assert [mt(w['w']) for w in seg] == [mt(t) for t in text.split()], (len(L), [w['w'] for w in seg])
        L.append(seg)
        i += n
    assert i == len(words)
    cuts, skipped = [], []
    bounds = [(k, -1, p) for k, p in PAUSES.items()]
    for key_, p in MID.items():
        k, word, nth = key_[0], key_[1], (key_[2] if len(key_) > 2 else 0)
        j = [i for i, w in enumerate(L[k]) if norm(w['w']) == norm(word)][nth]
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
    json.dump(fit, open(os.path.join(D, 'e2al019.fit.words.json'), 'w'))
    rep = {'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': fit[sum(len(s) for s in L[:k])]['start'], 'end': fit[sum(len(s) for s in L[:k + 1]) - 1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
