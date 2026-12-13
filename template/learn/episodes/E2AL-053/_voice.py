#!/usr/bin/env python3
"""E2AL-053 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; prompt 4,708 chars; 9 Dec 2026, flow NP8yrjsShBkivNqyAc79 node CHYL9CYEbDdYUlzjaOMp, owner
permission 18:34Z). Never regenerate it.

No time-stretch, no pitch change, no line-by-line re-join. The take stays one file; the ONLY edit is inserting silence
at line boundaries (pauses.json: the same plan the estimate uses, incl. >= 2.4 s before each chapter for the silent
chapter card), each cut at the quietest 20 ms INSIDE a silence that ffmpeg silencedetect measured in the take itself.
A boundary without a measured silence >= 0.22 s next to it gets no pause (reported).

  take: public/e2al053/take-raw.mp3, Scribe words: learn/episodes/E2AL-053/e2al053.words.json [{w, s, e}]
  python3 learn/episodes/E2AL-053/_voice.py      (from template/)
  -> public/e2al053/voice.wav, learn/episodes/E2AL-053/e2al053.fit.words.json, .../voice-fit.json (cuts + checks)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al053/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al053/voice.wav')
_P = json.load(open(os.path.join(D, 'pauses.json')))
LEAD, TAIL = _P['lead'], _P['tail']
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {int(k): v for k, v in _P['after_line'].items()}
MID = {}            # no in-line pauses: the incorrect clips land on the correction word inside the line
# V2 (audit C-053-3 / SYS-11, no new voice): words REMOVED from the take, (line, first word, first word kept). The cut
# runs from the pause cut before the first word (or the quietest point of the measured silence before it) to the
# quietest point of the measured silence before the kept word; the dropped words leave fit.words entirely.
DROP = [(1, 'Lesson', 'This')]   # "Lesson twenty-four built the idea." -> the line starts at "This is the playbook"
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
    words = json.load(open(os.path.join(D, 'e2al053.words.json')))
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
    drops = []
    for k, w0, w1 in DROP:
        nl = [norm(w['w']) for w in L[k]]
        i0, i1 = nl.index(norm(w0)), nl.index(norm(w1))
        prev_e = L[k][i0 - 1]['e'] if i0 > 0 else L[k - 1][-1]['e']
        before = [c['cut'] for c in cuts if prev_e - 0.05 <= c['cut'] <= L[k][i0]['s'] + 0.05]
        if before:
            a = before[0]
        else:
            ss = [(p, q) for p, q in sil_short if q > prev_e - 0.3 and p < L[k][i0]['s'] + 0.3]
            assert ss, ('no silence before', w0)
            a = quietest(x, max(ss[0][0], prev_e), min(ss[0][1], L[k][i0]['s']))
        e, s_ = L[k][i1 - 1]['e'], L[k][i1]['s']
        ss = [(p, q) for p, q in sil_short if q > e - 0.3 and p < s_ + 0.3 and q - p >= 0.1]
        assert ss, ('no silence before', w1)
        p, q = min(ss, key=lambda pq: abs((pq[0] + pq[1]) / 2 - (e + s_) / 2))
        b = quietest(x, p + (q - p) / 4, q - (q - p) / 4)
        drops.append({'line': k, 'words': [w['w'] for w in L[k][i0:i1]], 'take': [round(a, 4), round(b, 4)], 'silence_after': [round(p, 3), round(q, 3)]})
    # assemble: lead + take with inserted silence (and V2 drops) + tail
    ev = sorted([(c['cut'], 0, c) for c in cuts] + [(d['take'][0], 1, d) for d in drops], key=lambda e: (e[0], e[1]))
    parts, last = [np.zeros(int(LEAD * SR), np.float32)], 0
    for t, kind, o in ev:
        ci = int(round(t * SR))
        parts.append(x[last:ci])
        if kind == 0:
            parts.append(np.zeros(int(round(o['pause'] * SR)), np.float32))
            last = ci
        else:
            last = int(round(o['take'][1] * SR))
    parts += [x[last:], np.zeros(int(TAIL * SR), np.float32)]
    y = np.concatenate(parts)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', OUT],
                   input=y.tobytes(), check=True)

    def shift(t):
        return LEAD + t + sum(c['pause'] for c in cuts if c['cut'] <= t) - sum(d['take'][1] - d['take'][0] for d in drops if d['take'][1] <= t)

    dropped = lambda w: any(d['take'][0] <= w['s'] < d['take'][1] for d in drops)
    fit = []
    for k, seg in enumerate(L):
        for w in seg:
            if dropped(w):
                continue
            # Scribe pads a word's end up to the next word: a word must not swallow an inserted pause (end <= the cut)
            e = min([w['e']] + [c['cut'] for c in cuts if w['s'] < c['cut'] < w['e']])
            fit.append({'text': w['w'], 'start': round(shift(w['s']), 3), 'end': round(shift(e - 1e-4), 3), 'line': k})
    # checks: no word straddles a cut (alignment), each cut lies inside a measured silence, words in order
    def lvl(c, w=0.04):
        seg = x[max(0, int((c - w) * SR)):int((c + w) * SR)]
        return round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1)
    for c in cuts:
        c['rms_db_pm40ms'] = lvl(c['cut'])
    bad = [c['cut'] for c in cuts if c['rms_db_pm40ms'] > -50]
    order = all(fit[j]['start'] <= fit[j + 1]['start'] + 1e-6 for j in range(len(fit) - 1))
    dur = len(y) / SR
    json.dump(fit, open(os.path.join(D, 'e2al053.fit.words.json'), 'w'))
    rep = {'drops': drops, 'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': min(f['start'] for f in fit if f['line'] == k), 'end': max(f['end'] for f in fit if f['line'] == k)} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
