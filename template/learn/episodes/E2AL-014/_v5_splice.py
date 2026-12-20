#!/usr/bin/env python3
"""E2AL-014 V5 (owner review 2026-12-20, items 2 and 3): re-voice script lines 13 and 14 only.

  2:02 (line 13, version A: the baseline defender runs out): high post open -> pass inside; if the CHASER sinks to close
       that pass, the weak-side wing is wide open -> skip pass.
  2:15 (line 14, version B: the wing defender takes the corner): the old line said "the wing and the short corner open
       up" (WRONG: the baseline defender stays home and covers the short corner). New line: the open spots are the high
       post and the weak-side wing; middle defender sinks -> high post, steps up -> skip to the weak-side wing.

ONE Nathaniel patch generation (9rR45HW0vcBmpCbkc4m9, eleven_v4, one take, no voice settings, same per-line tag
'[calm, clear coaching tone]'), 286 cr, owner standing permission for ElevenLabs (2026-12-16 11:05Z). ElevenLabs flow
hKKIXMG9JVAs7VrjuUT7, TTS node 8XEulIi6OyE7RX0Bs9PO, generation WuQg4qqhaVauC7IAzTDS, Scribe node ZlCd6ScewwtwPMamG3JP.
Files: public/e2al014/patch-v5.mp3 + learn/episodes/E2AL-014/patch-v5.words.json. Never regenerate.

Every other line keeps the V3 take (take-raw.v3.flac) sample for sample: the V3 take is cut in the middle of the digital
silence pad that v3_splice.py left before line 13 and before line 15, the two new pieces are cut in the middle of the
measured pause of the patch take, faded 12 ms, gain-matched to the active-speech RMS of the V3 lines 13-14 they replace,
and padded with 0.30 s of digital silence (so _voice.py finds a measured silence at every boundary).

  python3 learn/episodes/E2AL-014/_v5_splice.py      (from template/)
  -> public/e2al014/take-raw.v5.flac, learn/episodes/E2AL-014/e2al014.words.v5.json, .../v5-splice.json
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
LINES = (13, 14)
DROPN = {1: 3}            # SYS-11: the V3 words of line 1 still contain the 3 dropped words ("In lesson thirteen,")


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def zero_mid(x, a, b):
    """middle of the longest run of (near) digital silence in [a, b] s, else the quietest 20 ms"""
    i0, i1 = int(a * SR), int(b * SR)
    z = np.abs(x[i0:i1]) < 1e-5
    best, st = None, None
    for k, v in enumerate(list(z) + [False]):
        if v and st is None:
            st = k
        if not v and st is not None:
            if best is None or k - st > best[1] - best[0]:
                best = (st, k)
            st = None
    if best and best[1] - best[0] > 0.05 * SR:
        return (i0 + (best[0] + best[1]) // 2) / SR, (best[1] - best[0]) / SR
    n = int(0.02 * SR)
    e = np.convolve(x[i0:i1] ** 2, np.ones(n), 'valid')
    return (i0 + int(np.argmin(e)) + n // 2) / SR, 0.0


def quiet_run_mid(x, a, b, thr_db=-50.0, win=0.01):
    i0, i1, n = int(a * SR), int(b * SR), int(win * SR)
    fr = x[i0:i1][:(i1 - i0) // n * n].reshape(-1, n)
    db = 20 * np.log10(np.sqrt(np.mean(fr ** 2, axis=1)) + 1e-9)
    best, st = None, None
    for k, v in enumerate(list(db < thr_db) + [False]):
        if v and st is None:
            st = k
        if not v and st is not None:
            if best is None or k - st > best[1] - best[0]:
                best = (st, k)
            st = None
    assert best, (a, b)
    return a + (best[0] + best[1]) / 2 * win


def active_rms(y):
    n = int(0.05 * SR)
    fr = y[:len(y) // n * n].reshape(-1, n)
    r = np.sqrt(np.mean(fr ** 2, axis=1))
    thr = r.max() * 10 ** (-30 / 20)
    return float(np.sqrt(np.mean(r[r > thr] ** 2)))


def main():
    S = json.load(open(os.path.join(D, 'script.json')))['lines']
    W3 = json.load(open(os.path.join(D, 'e2al014.words.v3.json')))
    S3 = json.loads(subprocess.check_output(['git', 'show', 'ba062cf6:template/learn/episodes/E2AL-014/script.json'], cwd=T))['lines']
    seg, i = [], 0
    for k, (_, txt) in enumerate(S3):     # the V3 take is segmented with the V3 script (lines 13-14 = old text)
        n = len(txt.split()) + DROPN.get(k, 0)
        seg.append(W3[i:i + n])
        i += n
    assert i == len(W3)
    x = load(os.path.join(T, 'public/e2al014/take-raw.v3.flac'))
    a, za = zero_mid(x, seg[12][-1]['e'], seg[13][0]['s'])
    b, zb = zero_mid(x, seg[14][-1]['e'], seg[15][0]['s'])
    old_rms = active_rms(x[int(a * SR):int(b * SR)])
    # patch take
    px = load(os.path.join(T, 'public/e2al014/patch-v5.mp3'))
    pw = json.load(open(os.path.join(D, 'patch-v5.words.json')))['words']
    toks, intag = [], False
    for w in pw:
        t = w['text']
        if t.startswith('['):
            intag = True
        if not intag:
            toks.append({'w': t, 's': float(w['start']), 'e': float(w['end'])})
        if intag and t.endswith(']'):
            intag = False
    P, j = [], 0
    for k in LINES:
        n = len(S[k][1].split())
        got = [norm(w['w']) for w in toks[j:j + n]]
        assert got == [norm(t) for t in S[k][1].split()], (k, got)
        P.append(toks[j:j + n])
        j += n
    assert j == len(toks)
    # piece cuts: before line 13 = start of the take (leading silence), between = middle of the measured pause, end = EOF
    mid = quiet_run_mid(px, P[0][-1]['e'] - 0.4, P[1][0]['s'] + 0.1)
    p0 = max(0.0, quiet_run_mid(px, 0.0, P[0][0]['s'] + 0.05) if P[0][0]['s'] > 0.06 else 0.0)
    cuts = [(p0, mid), (mid, len(px) / SR)]
    pieces = [px[int(c0 * SR):int(c1 * SR)].copy() for c0, c1 in cuts]
    new_rms = active_rms(np.concatenate(pieces))
    g = old_rms / new_rms
    fade = int(0.012 * SR)
    for y in pieces:
        y *= g
        y[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
        y[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    pad = np.zeros(int(0.30 * SR), np.float32)
    head, tail = x[:int(round(a * SR))], x[int(round(b * SR)):]
    out = [head, pad, pieces[0], pad, pieces[1], pad, tail]
    y = np.concatenate(out)
    # words
    words = []
    for k in range(13):
        words += seg[k]
    t = len(head) / SR + 0.30
    for (c0, c1), pl in zip(cuts, P):
        for w in pl:
            words.append({'w': w['w'], 's': round(w['s'] - c0 + t, 3), 'e': round(min(w['e'], c1) - c0 + t, 3)})
        t += (c1 - c0) + 0.30
    d = t - b                                   # every later V3 word moves by d
    for k in range(15, len(S)):
        for w in seg[k]:
            words.append({'w': w['w'], 's': round(w['s'] + d, 3), 'e': round(w['e'] + d, 3)})
    assert all(words[i]['s'] <= words[i + 1]['s'] for i in range(len(words) - 1))
    flac = os.path.join(T, 'public/e2al014/take-raw.v5.flac')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'flac',
                    '-sample_fmt', 's32', flac], input=y.tobytes(), check=True)
    json.dump(words, open(os.path.join(D, 'e2al014.words.v5.json'), 'w'))
    rep = {'v3_take_cut': [round(a, 4), round(b, 4)], 'v3_zero_runs_s': [round(za, 3), round(zb, 3)],
           'patch_cuts': [[round(c0, 4), round(c1, 4)] for c0, c1 in cuts], 'gain_db': round(20 * np.log10(g), 2),
           'shift_after_line14_s': round(d, 4), 'take_v3_s': round(len(x) / SR, 3), 'take_v5_s': round(len(y) / SR, 3),
           'lines_replaced': list(LINES), 'patch': 'public/e2al014/patch-v5.mp3 (generation WuQg4qqhaVauC7IAzTDS, 286 cr)'}
    json.dump(rep, open(os.path.join(D, 'v5-splice.json'), 'w'), indent=1)
    print(rep)


if __name__ == '__main__':
    main()
