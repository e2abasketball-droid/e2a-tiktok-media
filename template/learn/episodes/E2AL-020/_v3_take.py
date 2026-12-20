#!/usr/bin/env python3
"""E2AL-020 V3 (owner review 20 Dec 2026): two audio changes spliced into the ONE V1 take, nothing else touched.

  1  3:06 strong-side help: the side-step lines (29 "So take the space he gives you. One dribble, a side step, and a
     pull-up before the help arrives." + 30 "The defense decides the side. You decide the finish.") are replaced by
     29 "See the helper, and drive anyway. Make him commit to the ball. His man in the corner stays open."
     30 "Pass to the corner. Open three. The drive created the help, and the pass created the shot."
     ONE Nathaniel generation (9rR45HW0vcBmpCbkc4m9, eleven_v4, no voice settings, tags per line, 116 cr, 20 Dec):
     flow vhTwojaa5RebbjSUyZRQ node 1YC7DA9Zjrfspkt5CCpp generation SkOjt1bn0Y2tHR2A3ius -> public/e2al020/patch-v3.mp3
     (12.75 s). Never regenerate.
  2  outro: the 020 "E2A Learn. More than a game." is removed and the E2AL-001 outro voice is reused exactly as it
     plays in the 001 master (owner order): public/e2al020/outro-e2al001.flac = E2AL-001 public/e2al001/take-raw.v3.flac
     from 264.224 s to its end (3.24 s; cross-correlation with the 001 V7 mix at 301.705 s = 0.85 with the music bed).

Every cut is the quietest 20 ms of a silence MEASURED in the audio (silencedetect), never the TTS alignment (the
alignment runs ~0.2-0.3 s late). Both sides of every join get a 6 ms equal-power fade. Levels: the patch and the 001
clip are matched to the active speech level of the neighbouring take lines (reported).

  python3 learn/episodes/E2AL-020/_v3_take.py   (from template/)
  -> public/e2al020/take-raw.v3.flac + learn/episodes/E2AL-020/e2al020.words.v3.json + v3-take.json (report)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
TAKE = os.path.join(T, 'public/e2al020/take-raw.mp3')
PATCH = os.path.join(T, 'public/e2al020/patch-v3.mp3')
OUTRO = os.path.join(T, 'public/e2al020/outro-e2al001.flac')
OUT = os.path.join(T, 'public/e2al020/take-raw.v3.flac')
WORDS_IN = os.path.join(D, 'e2al020.words.json')
WORDS_OUT = os.path.join(D, 'e2al020.words.v3.json')
FADE = 0.006
GAP_B = 0.2      # digital silence between the patch tail and the take at B: the patch ends 0.08 s after "shot.", the
                 # take silence before "When" adds 0.13 s; _voice.py needs a measured silence >= 0.22 s there for the
                 # 3.0 s chapter-card pause (without it the boundary was skipped)
# patch words (Scribe on the TTS node, 0 cr; labels only, cuts come from measured silences)
PW = [('See', 0.24, 0.4), ('the', 0.44, 0.48), ('helper,', 0.56, 1.08), ('and', 1.2, 1.36), ('drive', 1.44, 1.84),
      ('anyway.', 2.0, 2.68), ('Make', 2.88, 3.04), ('him', 3.12, 3.2), ('commit', 3.28, 3.68), ('to', 3.72, 3.76),
      ('the', 3.84, 3.92), ('ball.', 4.08, 4.44), ('His', 4.64, 4.8), ('man', 4.88, 4.96), ('in', 5.04, 5.12),
      ('the', 5.16, 5.2), ('corner', 5.28, 5.68), ('stays', 5.76, 6.08), ('open.', 6.16, 6.68), ('Pass', 6.96, 7.12),
      ('to', 7.2, 7.28), ('the', 7.32, 7.36), ('corner.', 7.44, 8.12), ('Open', 8.16, 8.48), ('three.', 8.56, 9.24),
      ('The', 9.28, 9.36), ('drive', 9.56, 9.76), ('created', 9.96, 10.16), ('the', 10.24, 10.32), ('help,', 10.6, 10.907),
      ('and', 10.933, 10.96), ('the', 11.04, 11.2), ('pass', 11.4, 11.6), ('created', 11.68, 12.08), ('the', 12.16, 12.24),
      ('shot.', 12.4, 12.8)]
# 001 outro words in the clip (E2AL-001 e2al001.words.v3.json minus 264.224)
OW = [('E2A', 0.521, 1.161), ('Learn.', 1.321, 2.121), ('More', 2.241, 2.361), ('than', 2.441, 2.521), ('a', 2.601, 2.641),
      ('game.', 2.681, 3.2)]


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def silences(p, db=-38, d=0.12):
    err = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', f'silencedetect=n={db}dB:d={d}', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    return list(zip([float(x) for x in re.findall(r'silence_start: ([\d.]+)', err)],
                    [float(x) for x in re.findall(r'silence_end: ([\d.]+)', err)]))


def quietest(x, a, b, win=0.02):
    q = (b - a) / 4
    a, b = a + q, b - q
    i0, i1, n = int(a * SR), int(b * SR), int(win * SR)
    e = np.convolve(x[i0:i1] ** 2, np.ones(n), 'valid')
    return (i0 + int(np.argmin(e)) + n // 2) / SR


def sil_between(sil, t0, t1):
    c = [(a, b) for a, b in sil if b > t0 and a < t1]
    assert c, (t0, t1)
    return max(c, key=lambda ab: ab[1] - ab[0])


def piece(x, a, b):
    y = x[int(round(a * SR)):int(round(b * SR))].copy()
    n = int(FADE * SR)
    r = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
    y[:n] *= r
    y[-n:] *= r[::-1]
    return y


def active_db(y, thr=-40):
    n = int(0.02 * SR)
    f = y[:len(y) // n * n].reshape(-1, n)
    r = 10 * np.log10((f ** 2).mean(1) + 1e-12)
    return float(10 * np.log10((10 ** (r[r > thr] / 10)).mean()))


def main():
    t, p, o = load(TAKE), load(PATCH), load(OUTRO)
    st = silences(TAKE)
    words = json.load(open(WORDS_IN))
    idx = lambda w, after=0: next(i for i, x in enumerate(words) if x['w'] == w and i >= after)
    i_there = idx('there.', 400)              # end of line 28 "...the help is waiting there."
    i_finish = idx('finish.', i_there)         # end of line 30 "...You decide the finish."
    i_pass = len(words) - 7                    # end of line 48 "...Make the extra pass."
    assert words[i_finish + 1]['w'] == 'When' and words[i_pass]['w'] == 'pass.', (words[i_finish + 1], words[i_pass])
    assert [w['w'] for w in words[i_pass + 1:]] == ['E2A', 'Learn.', 'More', 'than', 'a', 'game.']
    # measured silences (the alignment is late: the silence lies around the aligned end of the last word)
    sA = sil_between(st, words[i_there]['s'], words[i_there + 1]['e'])
    sB = sil_between(st, words[i_finish]['s'], words[i_finish + 1]['e'])
    sC = sil_between(st, words[i_pass]['s'], words[i_pass + 1]['e'])
    A, B, C = quietest(t, *sA), quietest(t, *sB), quietest(t, *sC)
    # patch: from the quietest point before its first word onset to the quietest point of its tail silence
    env = np.abs(p)
    on = int(np.argmax(env > 10 ** (-40 / 20))) / SR
    ps = max(0.0, on - 0.06)
    sp = silences(PATCH, d=0.1)
    tail = [s for s in sp if s[0] > 12.3]
    pe = quietest(p, tail[0][0], tail[0][1]) if tail else len(p) / SR
    # level match: patch vs take lines 27-28 + 31-32, 001 outro vs take lines 47-48
    ref_mid = active_db(np.concatenate([t[int((A - 9.5) * SR):int(A * SR)], t[int(B * SR):int((B + 9.5) * SR)]]))
    ref_end = active_db(t[int((C - 14) * SR):int(C * SR)])
    g_p = ref_mid - active_db(p[int(ps * SR):int(pe * SR)])
    g_o = ref_end - active_db(o)
    parts = [piece(t, 0, A), piece(p, ps, pe) * 10 ** (g_p / 20), np.zeros(int(round(GAP_B * SR)), np.float32), piece(t, B, C), piece(o, 0, len(o) / SR) * 10 ** (g_o / 20)]
    y = np.concatenate(parts)
    pk = float(np.abs(y).max())
    assert pk < 0.99, pk
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'flac',
                    '-sample_fmt', 's32', OUT], input=y.astype(np.float32).tobytes(), check=True)
    # words: take up to line 28, patch, take lines 31-48 (shifted), 001 outro
    lp, lm = pe - ps + int(round(GAP_B * SR)) / SR, C - B
    d_mid = A + lp - B
    out = [dict(w) for w in words[:i_there + 1]]
    out += [{'w': w, 's': round(A + s - ps, 3), 'e': round(A + min(e, pe) - ps, 3)} for w, s, e in PW]
    out += [{'w': w['w'], 's': round(w['s'] + d_mid, 3), 'e': round(w['e'] + d_mid, 3)} for w in words[i_finish + 1:i_pass + 1]]
    o0 = A + lp + lm
    out += [{'w': w, 's': round(o0 + s, 3), 'e': round(o0 + e, 3)} for w, s, e in OW]
    json.dump(out, open(WORDS_OUT, 'w'))
    rep = {'cuts_take': {'A_after_there': round(A, 4), 'B_before_When': round(B, 4), 'C_before_E2A': round(C, 4)},
           'silences': {'A': sA, 'B': sB, 'C': sC}, 'patch': {'in': round(ps, 4), 'out': round(pe, 4), 'gain_db': round(g_p, 2)},
           'gap_b_s': GAP_B, 'outro001': {'dur': round(len(o) / SR, 4), 'gain_db': round(g_o, 2)}, 'shift_after_patch_s': round(d_mid, 4),
           'duration': round(len(y) / SR, 4), 'peak': round(pk, 4), 'words': len(out)}
    json.dump(rep, open(os.path.join(D, 'v3-take.json'), 'w'), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main()
