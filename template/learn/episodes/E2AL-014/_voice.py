#!/usr/bin/env python3
"""E2AL-014 narration fit (audio-first). ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, tags per line; 4,219 cr, owner OK 2026-12-09 11:06Z; flow attZoSkcENZhuqPVs9nc, node cRm3LLwgp2l6hgT3zhB6,
generation RaD6gI8ulL6Djp22FCLr, 252.37 s). Never regenerate. Same method as E2AL-008: silence inserted only inside
silences measured by ffmpeg in the take itself; WORD_PAUSES give the plays time between the reads of one sentence
and separate each mistake from its fix (chapter 11).

  python3 learn/episodes/E2AL-014/_voice.py      (from template/)
  -> public/e2al014/voice.wav, learn/episodes/E2AL-014/e2al014.fit.words.json, .../voice-fit.json (cuts + checks)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/e2al014/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al014/voice.wav')
LEAD = 3.4          # intro card before the first word
TAIL = 4.8          # end card after the last line (V5: 3.8 -> 4.8, room for the spoken sign-off, _outro.py)
# extra silence (s) AFTER script line index k (see script.json): the picture keeps playing while the narrator waits
PAUSES = {0: 0.6, 1: 1.4, 2: 0.6, 3: 0.6, 4: 1.2, 5: 1.4, 6: 1.2, 7: 1.4, 8: 1.6,
          9: 1.6, 10: 2.6, 11: 1.4, 12: 1.6, 13: 3.2, 14: 3.0, 15: 0.8, 16: 2.4, 17: 2.6,
          18: 0.8, 19: 2.4, 20: 1.4, 21: 2.6, 22: 1.0, 23: 2.6, 24: 0.6, 25: 1.6, 26: 3.4,
          27: 1.2, 28: 2.6, 29: 2.6, 30: 2.8, 31: 2.8, 32: 2.8, 33: 3.0, 34: 2.8, 35: 0.8}
# (line, word, occurrence) -> extra silence after that word: reads inside one sentence; mistake -> fix (chapter 11)
WORD_PAUSES_W = {(10, 'help.', 0): 1.6, (10, 'wing', 1): 0.9, (17, 'layup,', 0): 2.6, (17, 'dump-off,', 0): 2.6,
                 (19, 'rim.', 0): 0.6, (19, 'him.', 0): 2.4, (19, 'shooter.', 0): 2.2, (29, 'closeout.', 0): 0.6,
                 (29, 'him.', 0): 2.8, (29, 'it.', 0): 2.2,
                 (30, 'traps.', 0): 3.2, (31, 'two.', 0): 3.2, (32, 'recover.', 0): 3.6, (33, 'it.', 0): 3.2, (34, 'closed.', 0): 3.2}
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
# SYS-11 (owner 2026-12-13: other videos are cited by TITLE, never by number): the first N words of a line are cut from
# the take (clean cut between words, 15 ms fades) and are no longer in script.json; the title is shown on screen.
# V3 line 1 "In lesson thirteen, we built..." -> "We built..." (caption 'THE 1-3-1 ZONE DEFENSE'). The removed time is
# added to the pause after that line, so every later word keeps its V3 time (anchors, cuts and music unchanged).
DROP = {1: 3}


# ---- V3 (corrections batch 01, 2026-12-11): patched take (learn/tools/v3_splice.py) + V3 script.json; PAUSES / MID
# above stay in V2 line indexes and are remapped through script.json "v3_map" (learn/tools/v3map.py).
import sys as _sys  # noqa: E402
_sys.path.insert(0, os.path.join(T, 'learn', 'tools'))
from v3map import remap_pauses  # noqa: E402
_S3 = json.load(open(os.path.join(D, 'script.json')))
WORDS = 'e2al014.words.json'
if _S3.get('v3_map'):
    RAW = os.path.join(T, 'public/e2al014/take-raw.v3.flac')     # lossless copy of v3_splice.py's take-raw.v3.wav (tracked in git)
    if not os.path.exists(RAW):
        RAW = os.path.join(T, 'public/e2al014/take-raw.v3.wav')
    WORDS = 'e2al014.words.v3.json'
    PAUSES, MID, V3_DROPPED_MID = remap_pauses(PAUSES, globals().get('MID', {}), _S3)
    if V3_DROPPED_MID:
        print('V3: in-line pauses dropped (word reworded):', V3_DROPPED_MID)
    # V3 line 25 (before / after the trap closes): the retreat-dribble pass plays out before 'Once it closes'
    WORD_PAUSES_W = {**WORD_PAUSES_W, (25, 'angle.', 0): 1.4}
# ---- V5 (owner review 2026-12-20): lines 13-14 re-voiced (one patch take spliced by _v5_splice.py into the V3 take;
# every other line keeps its V3 samples). Reads inside the new lines get their own picture time:
#   13: 'pass inside.' -> read 1 (pass to the high post) plays; end of line 13 -> read 2 (the chaser sinks, skip)
#   14: 'covered.' -> the version-B shape is shown; 'pass to the high post.' -> read 1; end of line 14 -> read 2 (skip)
if os.path.exists(os.path.join(T, 'public/e2al014/take-raw.v5.flac')):
    RAW = os.path.join(T, 'public/e2al014/take-raw.v5.flac')
    WORDS = 'e2al014.words.v5.json'
    PAUSES = {**PAUSES, 13: 3.6, 14: 3.4}
    WORD_PAUSES_W = {**WORD_PAUSES_W, (13, 'inside.', 0): 2.6, (13, 'opens.', 0): 0.4, (14, 'covered.', 0): 1.0,
                     (14, 'wing.', 0): 0.5, (14, 'post.', 1): 2.4}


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
    by the same amount."""
    global DROP_REPORT
    DROP_REPORT = []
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
        add[k] = PAUSES.get(k, 0) + d                 # exact (samples): later audio keeps its V3 sample position
        DROP_REPORT.append({'line': k, 'words': ' '.join(w['w'] for w in gone), 'take_cut': [round(a, 4), round(b, 4)],
                            'removed_s': round(d, 4), 'pause_after_line': round(add[k], 4)})
    return x, L, add


DROP_REPORT = []


def main():
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    words = json.load(open(os.path.join(D, WORDS)))
    x = load(RAW)
    sil = silences(RAW)
    sil2 = silences(RAW, db=-45, d=0.1)          # fallback (E2AL-012): short breaths between fast phrases
    # words per line
    L, i = [], 0
    drops = []
    for tag, text in lines:
        k, dn = len(L), DROP.get(len(L), 0)
        n = len(text.split()) + dn
        seg = words[i:i + n]
        assert [norm(w['w']) for w in seg[dn:]] == [norm(t) for t in text.split()], (len(L), [w['w'] for w in seg])
        if dn:
            prev = words[i - 1]
            drops.append((k, prev, seg[:dn], seg[dn]))
            seg = [dict(w) for w in seg[dn:]]
            seg[0]['w'] = text.split()[0]               # capitalised first kept word (SRT / script)
        L.append(seg)
        i += n
    assert i == len(words)
    if drops:
        x, L, PAUSES_ = drop_words(x, L, drops)
        PAUSES.update(PAUSES_)
        tmp = '/tmp/e2al014-take-dropped.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_f32le', tmp],
                       input=x.tobytes(), check=True)
        sil, sil2 = silences(tmp), silences(tmp, db=-45, d=0.1)
    WORD_PAUSES = {}
    for (k, wd, n), p in WORD_PAUSES_W.items():
        idx = [j for j, w in enumerate(L[k]) if norm(w['w']) == norm(wd)]
        assert len(idx) > n, (k, wd)
        WORD_PAUSES[(k, idx[n])] = p
    cuts, skipped = [], []
    bounds = [(L[k][-1]['e'], L[k + 1][0]['s'], p, k) for k, p in PAUSES.items()]
    bounds += [(L[k][j]['e'], L[k][j + 1]['s'], p, f'{k}.{j}') for (k, j), p in WORD_PAUSES.items()]
    assert len(set(round(b[0], 3) for b in bounds)) == len(bounds)
    for e, s, pause, k in sorted(bounds):
        cand = [(a, b) for a, b in sil if b > e - 0.45 and a < s + 0.45 and b - a >= 0.22]
        if not cand:
            cand = [(a, b) for a, b in sil2 if b > e - 0.45 and a < s + 0.45 and b - a >= 0.12]
        if not cand:
            skipped.append(k)
            continue
        a, b = min(cand, key=lambda ab: abs((ab[0] + ab[1]) / 2 - (e + s) / 2))
        q = (b - a) / 4
        c = quietest(x, a + q, b - q)          # middle half of the measured silence: farthest from both words
        cuts.append({'after_line': k, 'silence': [round(a, 3), round(b, 3)], 'cut': round(c, 4), 'pause': pause})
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
            # a cut can fall inside a word's Scribe end (the aligner often runs 0.2-0.5 s long into the silence):
            # the word really ended before the measured silence, so its end is clamped to the cut
            e = min([w['e']] + [c['cut'] for c in cuts if w['s'] < c['cut'] < w['e']])
            fit.append({'text': w['w'], 'start': round(shift(w['s']), 3), 'end': round(shift(w['s']) + (e - w['s']), 3), 'line': k})
    # checks: no word straddles a cut (alignment), each cut lies inside a measured silence, words in order
    def lvl(c, w=0.04):
        seg = x[max(0, int((c - w) * SR)):int((c + w) * SR)]
        return round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1)
    for c in cuts:
        c['rms_db_pm40ms'] = lvl(c['cut'])
    bad = [c['cut'] for c in cuts if c['rms_db_pm40ms'] > -50]
    order = all(fit[j]['start'] <= fit[j + 1]['start'] + 1e-6 for j in range(len(fit) - 1))
    dur = len(y) / SR
    json.dump(fit, open(os.path.join(D, 'e2al014.fit.words.json'), 'w'))
    rep = {'sys11_drops': DROP_REPORT, 'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'tail': TAIL, 'cuts': cuts,
           'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'lines': [{'k': k, 'start': fit[sum(len(s) for s in L[:k])]['start'], 'end': fit[sum(len(s) for s in L[:k + 1]) - 1]['end']} for k in range(len(L))]}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")


if __name__ == '__main__':
    main()
