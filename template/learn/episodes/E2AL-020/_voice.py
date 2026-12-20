#!/usr/bin/env python3
"""E2AL-020 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; prompt 4,397 chars; 9 Dec 2026, flow pqR2WkJfkKKxtf3DWYw3 node 4gurEYaCYlq6T7rxMrkn, owner
permission 11:06Z). Never regenerate it. Before the take existed the edit ran on e2al020.est.words.json (_estwords.py).

No time-stretch, no pitch change, no line-by-line re-join. The take stays one file; the ONLY edit is inserting silence
at line boundaries (pauses.json: the same plan the estimate uses, incl. >= 2.4 s before each chapter for the silent
chapter card), each cut at the quietest 20 ms INSIDE a silence that ffmpeg silencedetect measured in the take itself.
A boundary without a measured silence >= 0.22 s next to it gets no pause (reported).

  take: public/e2al020/take-raw.mp3, Scribe words: learn/episodes/E2AL-020/e2al020.words.json [{w, s, e}]
  python3 learn/episodes/E2AL-020/_voice.py      (from template/)
  -> public/e2al020/voice.wav, learn/episodes/E2AL-020/e2al020.fit.words.json, .../voice-fit.json (cuts + checks)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al020/take-raw.v3.flac')   # V3: take + patch-v3 + 001 outro (_v3_take.py)
OUT = os.path.join(T, 'public/e2al020/voice.wav')
_P = json.load(open(os.path.join(D, 'pauses.json')))
LEAD, TAIL = _P['lead'], _P['tail']
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {int(k): v for k, v in _P['after_line'].items()}
MID = {}            # no in-line pauses: the incorrect clips land on the correction word inside the line
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
# SYS-11 (owner 2026-12-13: other videos are cited by TITLE, never by number): the first N words of a line are cut from
# the take (clean cut between words, 15 ms fades) and are no longer in script.json; the title is shown on screen.
# V2 line 1 "In lesson sixteen, we taught..." -> "We taught..." (caption 'CLOSEOUTS AND DEFENSIVE FOOTWORK'). The removed
# time is added to the pause after that line, so every later word keeps its V1 time (anchors, cuts and music unchanged).
# Same method as E2AL-014 V3 (14e8c111).
DROP = {1: 3}
DROP_REPORT = []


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


def drop_words(x, L, drops, fade=0.015):
    """Remove dropped words from the take: from the quietest point of the gap before the first dropped word to the
    quietest point of the gap before the first kept word. Later word times shift back; the pause after the line grows
    by the same amount (exact in samples)."""
    add = {}
    for k, prev, gone, keep in sorted(drops, key=lambda d: -d[1]['e']):
        a = quietest(x, prev['e'] + 0.05, gone[0]['s'] - 0.05)
        b = quietest(x, gone[-1]['e'] - 0.08, keep['s'] - 0.01, win=0.01)
        ai, bi, nf = int(round(a * SR)), int(round(b * SR)), int(fade * SR)
        head, tail = x[:ai].copy(), x[bi:].copy()
        head[-nf:] *= np.linspace(1, 0, nf, dtype=np.float32)
        tail[:nf] *= np.linspace(0, 1, nf, dtype=np.float32)
        x = np.concatenate([head, tail])
        d = (bi - ai) / SR
        for seg in L:
            for w in seg:
                if w['s'] >= b:
                    w['s'], w['e'] = round(w['s'] - d, 4), round(w['e'] - d, 4)
        add[k] = PAUSES.get(k, 0) + d
        DROP_REPORT.append({'line': k, 'words': ' '.join(w['w'] for w in gone), 'take_cut': [round(a, 4), round(b, 4)],
                            'removed_s': round(d, 4), 'pause_after_line': round(add[k], 4)})
    return x, L, add


def main():
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    words = json.load(open(os.path.join(D, 'e2al020.words.v3.json')))   # V3 (_v3_take.py)
    x = load(RAW)
    sil = silences(RAW)
    sil_short = silences(RAW, d=0.1)
    # words per line
    L, i = [], 0
    drops = []
    for tag, text in lines:
        k, dn = len(L), DROP.get(len(L), 0)
        n = len(text.split()) + dn
        seg = words[i:i + n]
        assert [norm(w['w']) for w in seg[dn:]] == [norm(t) for t in text.split()], (len(L), [w['w'] for w in seg])
        if dn:
            drops.append((k, words[i - 1], seg[:dn], seg[dn]))
            seg = [dict(w) for w in seg[dn:]]
            seg[0]['w'] = text.split()[0]               # capitalized first kept word (SRT / script)
        L.append(seg)
        i += n
    assert i == len(words)
    if drops:
        x, L, add = drop_words(x, L, drops)
        PAUSES.update(add)
        tmp = '/tmp/e2al020-take-dropped.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_f32le', tmp],
                       input=x.tobytes(), check=True)
        sil, sil_short = silences(tmp), silences(tmp, d=0.1)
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
    json.dump(fit, open(os.path.join(D, 'e2al020.fit.words.json'), 'w'))
    rep = {'sys11_drops': DROP_REPORT, 'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': fit[sum(len(s) for s in L[:k])]['start'], 'end': fit[sum(len(s) for s in L[:k + 1]) - 1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
