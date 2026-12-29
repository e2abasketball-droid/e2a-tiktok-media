#!/usr/bin/env python3
"""E2AL-017 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; 4,995 cr, owner OK 2026-12-09 11:06Z "permiso para generar todas las tomas"; flow EEmOkjDqgI9kgRTRGNQi,
node HPwfoMZcEizZmtOeFD43, generation PyBxwrRCQN2vDxManDDP, 293.2 s). Never regenerate. Word timings: TTS alignment of the
same node (transcribe node vgE8FCfWwsm4ZWAnYfm1, 0 cr), direction tags removed -> e2al017.words.json.

No time-stretch, no pitch change, no line-by-line re-join. The take stays one file; the ONLY edit is inserting silence
(teaching pauses) at line boundaries, and each cut point is the quietest 20 ms INSIDE a silence that ffmpeg silencedetect
measured in the take itself (not the TTS alignment). A boundary without a measured silence next to it gets no pause.

  python3 learn/episodes/E2AL-017/_voice.py      (from template/)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al017/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al017/voice.wav')
LEAD = 4.0          # intro card before the first word
TAIL = 4.0          # end card after "More than a game."
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {0: 1.8, 1: 1.0, 2: 1.2, 3: 2.2, 4: 1.3, 5: 1.3, 6: 3.6, 7: 3.6, 8: 4.2, 9: 2.2, 10: 1.3, 11: 1.3, 12: 2.0, 13: 2.2, 14: 1.0, 15: 1.5, 16: 3.0, 17: 2.2, 18: 1.0, 19: 2.6, 20: 2.2, 21: 2.2, 22: 1.3, 23: 1.6, 24: 2.6, 25: 2.2, 26: 1.0, 27: 1.3, 28: 1.3, 29: 1.3, 30: 2.2, 31: 1.0, 32: 1.9, 33: 1.0, 34: 2.2, 35: 1.0, 36: 1.6, 37: 2.6, 38: 2.2, 39: 9.0, 40: 1.5, 41: 1.5, 42: 1.5, 43: 2.0, 44: 2.2, 45: 1.0, 46: 2.0, 47: 2.0, 48: 2.0, 49: 2.0, 50: 2.4, 51: 1.5, 52: 1.2}
# extra silence INSIDE a mistake line, after the mistake sentence: the incorrect clip plays out before the correction
MID = {(46, 'defender.'): 1.6, (47, 'both.'): 1.6, (48, 'recovers.'): 1.6, (49, 'defenders.'): 1.6, (50, 'stolen.'): 1.4}
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
# V3 (owner 20 Dec 2026): ONE new Nathaniel take for the inserted option (wing-corner exchange), eleven_v4, one generation,
# no voice settings; flow gjlBeuOz0zqhbfR5iGVw node e5dap55RGLKnbMKcWKAw generation kpfPDiLKwqdT3zvegu6E (363 cr, 38.5 s).
# Never regenerate. It is inserted, unchanged, in the pause after line 30 (end of chapter 7); its lines are 100-106
# (script-v3-insert.json), words from the TTS alignment of the same node (e2al017-v3-insert.words.json).
RAW_X = os.path.join(T, 'public/e2al017/take-v3-insert.mp3')
X_AFTER = 30          # the insert goes after this line of the main script
X_PRE, X_POST = 1.6, 2.4
X_PAUSES = {0: 1.0, 1: 1.6, 2: 1.8, 3: 1.4, 4: 1.4, 5: 1.6}
X_BASE = 100
# V5 (owner 29 Dec 2026, standing ElevenLabs permission 16 Dec): ONE new Nathaniel take, eleven_v4, one generation, no voice
# settings; flow Ld4Op41325XzxQT8qSe9 node sz5i3ZFrIIFRbXOTh5hx generation tP8fqijO6SgTRvRWBy4W (211 cr, 26.7 s). Never regenerate.
# Its line 0 REPLACES main line 1 (owner: audio error at 0:20); its lines 1-4 are a new drive-and-kick example (help from the
# corner) inserted after main line 34 as lines 110-113. Every added length is a whole number of frames (1/30 s), so the picture
# of the unchanged shots only moves by whole frames.
RAW_P = os.path.join(T, 'public/e2al017/take-v5-patch.mp3')
P_REPLACES = 1
P_AFTER = 34
P_PRE, P_POST = 1.4, 2.2
P_PAUSES = {1: 1.2, 2: 1.0, 3: 1.4}       # after patch line k (relative to the patch script)
P_BASE = 109                              # patch line k -> edit line P_BASE + k (lines 110-113)
FRAME = SR // 30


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


def split_lines(lines, words):
    L, i = [], 0
    for tag, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['w']) for w in seg] == [norm(t) for t in text.split()], (len(L), [w['w'] for w in seg])
        L.append(seg)
        i += n
    assert i == len(words)
    return L


def insert_take():
    """the V3 insert take with its own teaching pauses (same rule: cuts only inside measured silences).
    Returns (samples, fitted words relative to the insert start, report)"""
    lines = json.load(open(os.path.join(D, 'script-v3-insert.json')))['lines']
    L = split_lines(lines, json.load(open(os.path.join(D, 'e2al017-v3-insert.words.json'))))
    x = load(RAW_X)
    sil = silences(RAW_X)
    cuts, skipped = [], []
    for k, pause in sorted(X_PAUSES.items()):
        e, s_ = L[k][-1]['e'], L[k + 1][0]['s']
        cand = [(a, b) for a, b in sil if b > e - 0.45 and a < s_ + 0.45 and b - a >= 0.22]
        if not cand:
            skipped.append(k)
            continue
        a, b = min(cand, key=lambda ab: abs((ab[0] + ab[1]) / 2 - (e + s_) / 2))
        q = (b - a) / 4
        cuts.append({'after_line': X_BASE + k, 'silence': [round(a, 3), round(b, 3)], 'cut': round(quietest(x, a + q, b - q), 4), 'pause': pause})
    parts, last = [], 0
    for c in cuts:
        ci = int(round(c['cut'] * SR))
        parts += [x[last:ci], np.zeros(int(round(c['pause'] * SR)), np.float32)]
        last = ci
    parts.append(x[last:])
    y = np.concatenate(parts)
    sh = lambda t: t + sum(c['pause'] for c in cuts if c['cut'] <= t)
    fit = []
    for k, seg in enumerate(L):
        for w in seg:
            e = w['e']
            for c in cuts:
                if w['s'] < c['cut'] < e:
                    e = c['cut'] - 0.001
            fit.append({'text': w['w'], 'start': sh(w['s']), 'end': sh(e), 'line': X_BASE + k})
    return y, fit, {'take_s': round(len(x) / SR, 3), 'insert_s': round(len(y) / SR, 3), 'cuts': cuts, 'skipped': skipped}


def patch_take():
    """V5 take: (line-1 replacement samples, its words), (insert samples, fitted words relative to the insert start), report"""
    lines = json.load(open(os.path.join(D, 'script-v5-patch.json')))['lines']
    L = split_lines(lines, json.load(open(os.path.join(D, 'e2al017-v5-patch.words.json'))))
    x = load(RAW_P)
    sil = silences(RAW_P, d=0.1)
    cuts = []
    for k in [0] + sorted(P_PAUSES):
        e, s_ = L[k][-1]['e'], L[k + 1][0]['s']
        cand = [(a, b) for a, b in sil if b > e - 0.45 and a < s_ + 0.45 and b - a >= 0.15]
        assert cand, ('no silence after patch line', k)
        a, b = min(cand, key=lambda ab: abs((ab[0] + ab[1]) / 2 - (e + s_) / 2))
        q = (b - a) / 4
        cuts.append({'after': k, 'silence': [round(a, 3), round(b, 3)], 'cut': round(quietest(x, a + q, b - q), 4), 'pause': P_PAUSES.get(k, 0.0)})
    c0 = cuts[0]['cut']
    first = x[:int(round(c0 * SR))]
    w0 = [{'text': w['w'], 'start': w['s'], 'end': min(w['e'], c0 - 0.001), 'line': P_REPLACES} for w in L[0]]
    parts, last = [], int(round(c0 * SR))
    for c in cuts[1:]:
        ci = int(round(c['cut'] * SR))
        parts += [x[last:ci], np.zeros(int(round(c['pause'] * SR)), np.float32)]
        last = ci
    parts.append(x[last:])
    y = np.concatenate(parts)
    sh = lambda t: t - c0 + sum(c['pause'] for c in cuts[1:] if c['cut'] <= t)
    fit = []
    for k in range(1, len(L)):
        for w in L[k]:
            e = w['e']
            for c in cuts:
                if w['s'] < c['cut'] < e:
                    e = c['cut'] - 0.001
            fit.append({'text': w['w'], 'start': sh(w['s']), 'end': sh(e), 'line': P_BASE + k})
    return (first, w0), (y, fit), {'take_s': round(len(x) / SR, 3), 'line1_s': round(len(first) / SR, 3), 'insert_s': round(len(y) / SR, 3), 'cuts': cuts}


def main():
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    words = json.load(open(os.path.join(D, 'e2al017.words.json')))
    x = load(RAW)
    sil = silences(RAW)
    sil_short = silences(RAW, d=0.1)
    yx, fitx, repx = insert_take()
    (yp1, w1), (yp, fitp), repp = patch_take()
    L = split_lines(lines, words)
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
    # V3: the insert replaces the pause after line X_AFTER: pre-silence + insert take + post-silence
    xc = [c for c in cuts if c['after_line'] == X_AFTER and c['after_word'] is None]
    assert len(xc) == 1, 'no measured silence after the insert line'
    xc = xc[0]
    xc['pause_v2'] = xc['pause']
    xc['pause'] = round(X_PRE + len(yx) / SR + X_POST, 6)
    # V5: the patch insert replaces the pause after line P_AFTER (whole frames longer than the old pause)
    pc = [c for c in cuts if c['after_line'] == P_AFTER and c['after_word'] is None]
    assert len(pc) == 1, 'no measured silence after the V5 insert line'
    pc = pc[0]
    pc['pause_v4'] = pc['pause']
    need = int(round(P_PRE * SR)) + len(yp) + int(round(P_POST * SR))
    old = int(round(pc['pause'] * SR))
    pc['pause'] = (old + -(-(need - old) // FRAME) * FRAME) / SR
    # V5: main line 1 (from the cut after line 0 to the cut after line 1) is replaced by the patch line, padded with
    # silence at its end so that the length change is a whole number of frames
    c_a = [c for c in cuts if c['after_line'] == P_REPLACES - 1 and c['after_word'] is None][0]['cut']
    c_b = [c for c in cuts if c['after_line'] == P_REPLACES and c['after_word'] is None][0]['cut']
    seg_old = int(round(c_b * SR)) - int(round(c_a * SR))
    pad = (-(len(yp1) - seg_old)) % FRAME
    yp1 = np.concatenate([yp1, np.zeros(pad, np.float32)])
    d1 = (len(yp1) - seg_old) / SR                      # whole frames
    # assemble: lead + take with inserted silence + tail
    parts, last = [np.zeros(int(LEAD * SR), np.float32)], 0
    for c in cuts:
        ci = int(round(c['cut'] * SR))
        if c['after_line'] == P_REPLACES and c['after_word'] is None:
            parts += [yp1, np.zeros(int(round(c['pause'] * SR)), np.float32)]
            last = ci
            continue
        if c is pc:
            gap = [np.zeros(int(round(P_PRE * SR)), np.float32), yp, np.zeros(int(round(P_POST * SR)), np.float32)]
            n = sum(len(g) for g in gap)
            gap.append(np.zeros(int(round(c['pause'] * SR)) - n, np.float32))
            parts += [x[last:ci]] + gap
            last = ci
            continue
        if c is xc:
            gap = [np.zeros(int(round(X_PRE * SR)), np.float32), yx, np.zeros(int(round(X_POST * SR)), np.float32)]
            n = sum(len(g) for g in gap)
            gap.append(np.zeros(int(round(c['pause'] * SR)) - n, np.float32))
            parts += [x[last:ci]] + gap
        else:
            parts += [x[last:ci], np.zeros(int(round(c['pause'] * SR)), np.float32)]
        last = ci
    parts += [x[last:], np.zeros(int(TAIL * SR), np.float32)]
    y = np.concatenate(parts)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', OUT],
                   input=y.tobytes(), check=True)

    def shift(t):
        return LEAD + t + sum(c['pause'] for c in cuts if c['cut'] <= t) + (d1 if t >= c_b else 0.0)

    fit = []
    for k, seg in enumerate(L):
        if k == P_REPLACES:          # V5: the words of the patch line (its own timing, from the cut after line 0)
            p0 = LEAD + c_a + sum(c['pause'] for c in cuts if c['cut'] <= c_a)
            fit += [{**w, 'start': round(p0 + w['start'], 3), 'end': round(p0 + w['end'], 3)} for w in w1]
            continue
        for w in seg:
            e = w['e']
            for c in cuts:   # the TTS alignment stretches a sentence-final word over the following silence: end it at the cut
                if w['s'] < c['cut'] < e:
                    e = c['cut'] - 0.001
            fit.append({'text': w['w'], 'start': round(shift(w['s']), 3), 'end': round(shift(e), 3), 'line': k})
        if k == P_AFTER:
            x0 = shift(pc['cut'] - 1e-6) + 1e-6 + P_PRE
            fit += [{**w, 'start': round(x0 + w['start'], 3), 'end': round(x0 + w['end'], 3)} for w in fitp]
        if k == X_AFTER:
            x0 = shift(xc['cut'] - 1e-6) + 1e-6 + X_PRE      # V5: includes the line-1 length change
            fit += [{**w, 'start': round(x0 + w['start'], 3), 'end': round(x0 + w['end'], 3)} for w in fitx]
    # checks: no word straddles a cut (alignment), each cut lies inside a measured silence, words in order
    def lvl(c, w=0.04):
        seg = x[max(0, int((c - w) * SR)):int((c + w) * SR)]
        return round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1)
    for c in cuts:
        c['rms_db_pm40ms'] = lvl(c['cut'])
    bad = [c['cut'] for c in cuts if c['rms_db_pm40ms'] > -50]
    order = all(fit[j]['start'] <= fit[j + 1]['start'] + 1e-6 for j in range(len(fit) - 1))
    dur = len(y) / SR
    json.dump(fit, open(os.path.join(D, 'e2al017.fit.words.json'), 'w'))
    rep = {'v5_patch': {**repp, 'line1_delta_s': round(d1, 6), 'insert_pause_s': pc['pause']}, 'v3_insert': repx, 'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': min(w['start'] for w in fit if w['line'] == k), 'end': max(w['end'] for w in fit if w['line'] == k)}
                     for k in sorted({w['line'] for w in fit})]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
