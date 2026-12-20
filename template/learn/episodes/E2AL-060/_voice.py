#!/usr/bin/env python3
"""E2AL-060 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; ids recorded in learn/episodes/E2AL-060/README / ENTREGA once generated). Never regenerate.
Word timings: Scribe (0 cr) on the take, checked line by line against script.json (repeated / missing lines fail).

No time-stretch, no pitch change, no line-by-line re-join. The take stays one file; the ONLY edit is inserting silence
(teaching pauses) at line boundaries, and each cut point is the quietest 20 ms INSIDE a silence that ffmpeg silencedetect
measured in the take itself (not the TTS alignment). A boundary without a measured silence next to it gets no pause.

  python3 learn/episodes/E2AL-060/_voice.py      (from template/)
  -> public/e2al060/voice.wav, learn/episodes/E2AL-050/e2al060.fit.words.json, .../voice-fit.json (cuts + checks)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al060/take-raw.v3.wav')     # V3: 10 Dec take + patch-v3 (see _v3_take.py)
OUT = os.path.join(T, 'public/e2al060/voice.wav')
LEAD = 4.0          # intro card before the first word
TAIL = 4.0          # end card after "More than a game."
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
FIRST = [3, 10, 17, 22, 28, 34, 41, 51, 56, 63, 70, 86]         # V3: +5 lines after 44         # first line of chapters 1-12 (0-2 = intro)
PAUSES = {}
for k in range(93):
    p = 0.75
    if k in (0, 1) or k in FIRST:
        p = 0.5
    if k + 1 in FIRST:
        p = 1.0
    if 70 <= k <= 85:
        p = 1.25 if k % 2 == 0 else 0.85      # mistake lines (even since V3) hold longer: the verdict lands
    if k == 86:
        p = 0.5
    if k == 87:
        p = 10.0                              # possession 1 at game speed + replay
    if k == 88:
        p = 8.0
    if k == 89:
        p = 7.0
    if k == 90:
        p = 4.5                               # the corrected possession finishes
    p += {58: 0.9, 64: 0.9, 65: 1.9, 68: 1.9, 72: 1.5, 77: 0.9, 78: 1.2,
          45: 0.25, 47: 0.3, 48: 0.5, 49: 0.6}.get(k, 0.0)   # the action needs the time
    if k == 91:
        p = 0.62
    if k == 92:
        p = 0.62
    PAUSES[k] = p
del PAUSES[92]
# extra silence INSIDE a line, after the given word (sentence end)
MID = {(90, 'scores.'): 8.0, (91, 'threat.'): 0.45, (91, 'early.'): 0.45, (91, 'moment.'): 0.45, (91, 'pass.'): 0.45,
       (91, 'balanced.'): 0.45, (50, 'screen.'): 0.4, (13, 'yes.'): 0.3, (45, 'ball.'): 0.35}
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
    words = json.load(open(os.path.join(D, 'e2al060.v3.words.json')))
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
        for wi, w in enumerate(seg):
            # Scribe pads word ends into the silence: a word never ends after a cut that follows its start
            e = min([w['e']] + [c['cut'] - 0.001 for c in cuts if w['s'] < c['cut'] < w['e']])
            # ...and Scribe sometimes starts a line's first word inside the measured silence (E2AL-032 fix):
            # the word really begins where that silence ends (after the inserted pause)
            st = w['s']
            for c in cuts:
                if wi == 0 and k > 0 and st < c['cut'] < w['e'] and st >= c['silence'][0] - 0.12:
                    st = max(st, c['silence'][1])
            e = max(e, st + 0.05) if st > w['s'] else e
            fit.append({'text': w['w'], 'start': round(shift(st), 3), 'end': round(shift(w['e'] if st > w['s'] else e), 3), 'line': k})
    # checks: no word straddles a cut (alignment), each cut lies inside a measured silence, words in order
    def lvl(c, w=0.04):
        seg = x[max(0, int((c - w) * SR)):int((c + w) * SR)]
        return round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1)
    for c in cuts:
        c['rms_db_pm40ms'] = lvl(c['cut'])
    bad = [c['cut'] for c in cuts if c['rms_db_pm40ms'] > -50]
    order = all(fit[j]['start'] <= fit[j + 1]['start'] + 1e-6 for j in range(len(fit) - 1))
    dur = len(y) / SR
    json.dump(fit, open(os.path.join(D, 'e2al060.fit.words.json'), 'w'))
    rep = {'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': fit[sum(len(s) for s in L[:k])]['start'], 'end': fit[sum(len(s) for s in L[:k + 1]) - 1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
