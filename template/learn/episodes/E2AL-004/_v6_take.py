#!/usr/bin/env python3
"""E2AL-004 V6 (owner review 16 Dec, Errors 09 + 10): localized Nathaniel patch spliced into the V3 take.

  09  the closing principles card had no spoken intro (the original script never had one): new line
      "Five principles make every coverage work." between the summary (V2 line 53) and the principles (V2 line 54).
  10  the close said only "More than a game.": it now says "E two A Learn. More than a game." (E2A Learn).

ONE short generation (63 cr, owner allowed small localized generations in the 16 Dec brief): Nathaniel
9rR45HW0vcBmpCbkc4m9, eleven_v4, no voice settings, same tags as the take, flow wQOX32b5EB1kuymWjqsW,
node 6BDCbdIaj9wtVgTylc6S, generation XSQi6Y6uLohmYhYTw0S8 -> public/e2al004/patch-v6.mp3 (6.69 s).
Never regenerate. The rest of the take is untouched (no stretch, no pitch, no level change: the patch speech is
measured at the same active level as the last lines of the take, -23.1 vs -23.1 dB on "More than a game").

Every cut is the quietest 20 ms of a silence MEASURED in the audio (silencedetect), never the TTS alignment
(ElevenLabs words come ~0.3 s late: that is what left the V3 remnants). Both sides get a 6 ms equal-power fade.

  python3 learn/episodes/E2AL-004/_v6_take.py   (from template/)
  -> public/e2al004/take-raw.v6.flac + learn/episodes/E2AL-004/e2al004.words.v6.json + v6-take.json (report)
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
TAKE = os.path.join(T, 'public/e2al004/take-raw.v3.flac')
PATCH = os.path.join(T, 'public/e2al004/patch-v6.mp3')
OUT = os.path.join(T, 'public/e2al004/take-raw.v6.flac')
WORDS_IN = os.path.join(D, 'e2al004.words.v3.json')
WORDS_OUT = os.path.join(D, 'e2al004.words.v6.json')
FADE = 0.006
# patch words as the TTS aligned them (late, used only for labels; cuts come from measured silences)
PW = [('Five', 0.16, 0.4), ('principles', 0.48, 1.12), ('make', 1.2, 1.52), ('every', 1.6, 1.92), ('coverage', 2.0, 2.4),
      ('work.', 2.48, 2.827), ('E', 3.52, 3.68), ('two', 3.8, 3.92), ('A', 4.0, 4.24), ('Learn.', 4.72, 5.36),
      ('More', 5.6, 5.76), ('than', 5.84, 5.92), ('a', 6.0, 6.04), ('game.', 6.08, 6.64)]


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


def main():
    t, p = load(TAKE), load(PATCH)
    st, sp = silences(TAKE), silences(PATCH)
    words = json.load(open(WORDS_IN))
    # take: the summary ends "...out of the middle." / the principles end "...Know the personnel, and adapt."
    i_mid = max(i for i, w in enumerate(words) if w['w'] == 'middle.')
    i_adapt = max(i for i, w in enumerate(words) if w['w'] == 'adapt.')
    assert [w['w'] for w in words[i_adapt + 1:]] == ['More', 'than', 'a', 'game.'], words[i_adapt + 1:]
    sA = sil_between(st, words[i_mid]['e'] - 0.4, words[i_mid + 1]['s'] + 0.3)      # after "middle."
    sB = sil_between(st, words[i_adapt]['e'] - 0.6, words[i_adapt + 1]['s'] + 0.3)  # after "adapt."
    cA, cB = quietest(t, *sA), quietest(t, *sB)
    # patch: "Five ... work." | "E two A Learn. More than a game."
    sP = sil_between(sp, 2.6, 3.4)
    cP = quietest(p, *sP)
    pend = len(p) / SR
    parts = [piece(t, 0, cA), piece(p, 0.0, cP), piece(t, cA, cB), piece(p, cP, pend)]
    y = np.concatenate(parts)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'flac', OUT],
                   input=y.tobytes(), check=True)
    # words: take words keep their times up to cA, shift by the intro after it, the patch words are placed by the
    # measured onset of each patch section (alignment offset removed: first voiced sample of each section)
    def onset(a, b, thr=-40):
        f = p[int(a * SR):int(b * SR)]
        n = 240
        r = [20 * np.log10(np.sqrt(np.mean(f[i:i + n] ** 2)) + 1e-9) for i in range(0, len(f) - n, n)]
        k = next(i for i, v in enumerate(r) if v > thr)
        return a + k * n / SR
    o1, o2 = onset(0.0, cP), onset(cP, pend)
    d1 = o1 - PW[0][1]
    d2 = o2 - PW[6][1]
    intro_len = cP
    out = []
    for w in words[:i_mid + 1]:
        out.append(dict(w))
    for name, s, e in PW[:6]:
        out.append({'w': name, 's': round(cA + s + d1, 3), 'e': round(cA + e + d1, 3)})
    for w in words[i_mid + 1:i_adapt + 1]:
        out.append({'w': w['w'], 's': round(w['s'] + intro_len, 3), 'e': round(w['e'] + intro_len, 3)})
    base = cA + intro_len + (cB - cA) - cP
    for name, s, e in PW[6:]:
        out.append({'w': name, 's': round(base + s + d2, 3), 'e': round(base + e + d2, 3)})
    json.dump(out, open(WORDS_OUT, 'w'))
    rep = {'take_cut_after_middle': round(cA, 4), 'take_silence_after_middle': sA, 'take_cut_after_adapt': round(cB, 4),
           'take_silence_after_adapt': sB, 'patch_cut': round(cP, 4), 'patch_silence': sP, 'patch_onsets': [round(o1, 3), round(o2, 3)],
           'dropped_take_tail_s': round(len(t) / SR - cB, 3), 'v3_take_s': round(len(t) / SR, 3), 'v6_take_s': round(len(y) / SR, 3),
           'words': len(out)}
    json.dump(rep, open(os.path.join(D, 'v6-take.json'), 'w'), indent=1)
    print(json.dumps(rep))


if __name__ == '__main__':
    main()
