#!/usr/bin/env python3
"""E2AL-009 V9 audio (owner review 28 Dec 2026). Built on the V6/V7/V8 audio, never a new full take.

  1. X-out: a NEW line after x3 ("If the pass goes to the wing, the original on-ball defender must sprint to the corner.
     If it goes to the corner, he recovers to the wing."). INSERTED in the pause x3 -> x4: the voice gets D seconds, the
     music bed gets the 4 bars that precede the insert again (D = 4 bars at 92 bpm, so the groove and the chord cycle carry on).
  2. Closeout (c4): the old line ended "and the next pass is open"; the owner wants the layup -> "Out of control, he drives
     past you. Nobody helps. Easy layup." in the same slot (no timing change).
  3. Outro: the E2A Learn standard closing line (E2AL-001 audio, public/learn/outro/e2a-learn-outro-ref.wav, reused, never
     regenerated) starts 0.40 s after the end-card cut, once the logo is on screen (the logo fades in from 0.2 s).
  Patch take (lines 1 + 2): ONE Nathaniel generation, eleven_v4, 122 cr, flow 1BvH3B7Wu6IStfUEliOk session mAV6BIJLvrFcEw3TjdOr
  -> public/e2al009/patch-v9.mp3.

Inputs: public/e2al009/voice.wav + e2al009.fit.words.json (run _voice.py first: the V6 fit, identical to V8), music.mp3.
Outputs: public/e2al009/voice.v9.wav, music.v9.wav, e2al009.fit.words.v9.json, script.v9.json, curve.v9.json, v9-audio.json.
Then (from template/): voice-dynamics + limiter as _audio.sh, and the first part of the film is taken from the V8 source mix
(identical audio for the first example), see v9-audio.json 'splice'.
"""
import json, os, subprocess, copy
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
BAR = 4 * 60 / 92
DINS = round(4 * BAR, 4)                              # 10.4348 s
LAG_OUTRO = 0.40                                      # voice after the end-card cut (logo opacity starts at 0.2 s)
REF_ONSET = 0.07
REF_WORDS = [('E2A', 0.06, 0.70), ('Learn.', 0.86, 1.66), ('More', 1.78, 1.90), ('than', 1.98, 2.06), ('a', 2.14, 2.18), ('game.', 2.22, 2.84)]
NEW_X = "If the pass goes to the wing, the original on-ball defender must sprint to the corner. If it goes to the corner, he recovers to the wing."
NEW_C4 = "Out of control, he drives past you. Nobody helps. Easy layup."
# patch take: TTS alignment (checked by STT on the master afterwards); cut in the 8.22-8.69 s silence
PATCH_CUT = 8.45
PATCH_WORDS = [("If", 0.08, 0.16), ("the", 0.24, 0.32), ("pass", 0.4, 0.64), ("goes", 0.72, 0.88), ("to", 0.96, 1.04), ("the", 1.08, 1.12),
               ("wing,", 1.28, 1.72), ("the", 1.84, 1.92), ("original", 2.2, 2.48), ("on-ball", 2.56, 2.88), ("defender", 2.96, 3.44),
               ("must", 3.68, 4.0), ("sprint", 4.08, 4.4), ("to", 4.44, 4.48), ("the", 4.56, 4.64), ("corner.", 4.72, 5.12), ("If", 5.6, 5.68),
               ("it", 5.72, 5.76), ("goes", 5.8, 6.0), ("to", 6.04, 6.08), ("the", 6.16, 6.24), ("corner,", 6.32, 6.75), ("he", 6.96, 7.04),
               ("recovers", 7.16, 7.6), ("to", 7.64, 7.68), ("the", 7.76, 7.84), ("wing.", 7.92, 8.22),
               ("Out", 8.72, 8.88), ("of", 8.92, 8.96), ("control,", 9.04, 9.58), ("he", 9.84, 9.92), ("drives", 10.0, 10.4), ("past", 10.48, 10.8),
               ("you.", 10.88, 11.02), ("Nobody", 11.36, 11.76), ("helps.", 11.84, 12.18), ("Easy", 12.613, 12.72), ("layup.", 12.8, 13.2)]
# level match with the take's lines after voice-dynamics (measured: patch +1.6 / +1.3 dB, reference +0.9 dB)
GAIN = {'x3b': -1.5, 'c4': -1.2, 'outro': -0.8}
X_LEAD = 0.9                                          # silence after x3 before the new line


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def save(p, x):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', p],
                   input=x.astype(np.float32).tobytes(), check=True)


def quietest(x, a, b, win=0.02):
    i0, i1, n = int(a * SR), int(b * SR), int(win * SR)
    e = np.convolve(x[i0:i1] ** 2, np.ones(n), 'valid')
    return (i0 + int(np.argmin(e)) + n // 2) / SR


def fade_clear(v, a, b, f=0.02):
    i0, i1, n = int(round(a * SR)), int(round(b * SR)), int(f * SR)
    v[i0:i0 + n] *= np.linspace(1, 0, n, dtype=np.float32)
    v[i0 + n:i1] = 0.0


def main():
    sc = json.load(open(os.path.join(D, 'script.json')))
    K = sc['keys']
    words = json.load(open(os.path.join(D, 'e2al009.fit.words.json')))
    voice = load(os.path.join(T, 'public/e2al009/voice.wav'))
    music = load(os.path.join(T, 'public/e2al009/music.mp3'))
    patch = load(os.path.join(T, 'public/e2al009/patch-v9.mp3'))
    ref = load(os.path.join(T, 'public/learn/outro/e2a-learn-outro-ref.wav'))
    LN = lambda k: [w for w in words if w['line'] == K.index(k)]
    x3, x4, c4, c5, sm, ou = LN('x3'), LN('x4'), LN('c4'), LN('c5'), LN('sum'), LN('outro')
    # ---- 1. insert after x3
    tc = quietest(voice, x3[-1]['end'] + 0.1, x4[0]['start'] - 0.1)
    ic, nd = int(round(tc * SR)), int(round(DINS * SR))
    pa = patch[:int(PATCH_CUT * SR)].copy() * 10 ** (GAIN['x3b'] / 20)
    ins = np.zeros(nd, np.float32)
    j = int(X_LEAD * SR)
    ins[j:j + len(pa)] += pa
    voice = np.concatenate([voice[:ic], ins, voice[ic:]])
    if len(music) < ic:
        raise SystemExit('music shorter than the insert point')
    music = np.concatenate([music[:ic], music[ic - nd:ic], music[ic:]])
    sh = lambda t: t + DINS if t >= tc else t
    # ---- 2. c4 in place
    c4a, c4b = sh(c4[0]['start']), sh(c4[-1]['end'])
    fade_clear(voice, c4a - 0.06, c4b + 0.12)
    pb = patch[int(PATCH_CUT * SR):] * 10 ** (GAIN['c4'] / 20)
    at_b = c4a - (8.72 - PATCH_CUT)                  # first word of the new line where the old one started
    jb = int(round(at_b * SR))
    voice[jb:jb + len(pb)] += pb
    assert at_b + (13.2 - PATCH_CUT) < sh(c5[0]['start']) - 0.3, 'new c4 runs into c5'
    # ---- 3. outro
    end_old = sh(words[-1]['end']) + 3.6                 # = film end, unchanged after the insert
    card = round(end_old - 3.6 - (LAG_OUTRO - REF_ONSET + 2.84), 3)
    fade_clear(voice, sh(sm[-1]['end']) + 0.25, len(voice) / SR)
    at_r = card + LAG_OUTRO - REF_ONSET
    jr = int(round(at_r * SR))
    need = jr + len(ref)
    if need > len(voice):
        voice = np.concatenate([voice, np.zeros(need - len(voice), np.float32)])
    voice[jr:jr + len(ref)] += ref * 10 ** (GAIN['outro'] / 20)
    # ---- words / script / curve (new line index ix = after x3)
    ix = K.index('x3') + 1
    nw = []
    for w in words:
        k = w['line']
        if k == K.index('c4') or k == K.index('outro'):
            continue
        q = dict(w, start=round(sh(w['start']), 3), end=round(sh(w['end']), 3), line=k + (1 if k >= ix else 0))
        nw.append(q)
    xa = tc + X_LEAD
    nw += [{'text': t, 'start': round(xa + s, 3), 'end': round(xa + e, 3), 'line': ix} for t, s, e in PATCH_WORDS[:27]]
    nw += [{'text': t, 'start': round(at_b + s - PATCH_CUT, 3), 'end': round(at_b + e - PATCH_CUT, 3), 'line': K.index('c4') + 1} for t, s, e in PATCH_WORDS[27:]]
    nw += [{'text': t, 'start': round(at_r + s, 3), 'end': round(at_r + e, 3), 'line': K.index('outro') + 1} for t, s, e in REF_WORDS]
    nw.sort(key=lambda w: w['start'])
    lines = copy.deepcopy(sc['lines'])
    lines[K.index('c4')][1] = NEW_C4
    lines.insert(ix, ['tag:calm, clear coaching tone', NEW_X])
    keys = K[:ix] + ['x3b'] + K[ix:]
    sc9 = dict(sc, version='V9', lines=lines, keys=keys, note='V9 (owner 28 Dec): x3b inserted (patch take), c4 reworded (patch take), outro = E2AL-001 standard')
    json.dump(sc9, open(os.path.join(D, 'script.v9.json'), 'w'), indent=1)
    cv = json.load(open(os.path.join(D, 'curve.json')))
    cl = cv['lines']
    cl[K.index('c4')] = [NEW_C4, cl[K.index('c4')][1], cl[K.index('c4')][2]]
    cl.insert(ix, [NEW_X, cl[ix - 1][1], cl[ix - 1][2]])
    json.dump(dict(cv, lines=cl), open(os.path.join(D, 'curve.v9.json'), 'w'), indent=1)
    json.dump(nw, open(os.path.join(D, 'e2al009.fit.words.v9.json'), 'w'))
    total = round(end_old, 3)
    n = int(round(total * SR))
    voice = np.concatenate([voice, np.zeros(max(0, n - len(voice)), np.float32)])[:n]
    save(os.path.join(T, 'public/e2al009/voice.v9.wav'), voice)
    save(os.path.join(T, 'public/e2al009/music.v9.wav'), music[:n + SR])
    rep = {'insert_at': round(tc, 4), 'insert_s': DINS, 'new_line_start': round(xa + 0.08, 3), 'c4_new_start': round(at_b + 8.72 - PATCH_CUT, 3),
           'card': card, 'outro_voice_onset': round(card + LAG_OUTRO, 3), 'duration': total, 'splice': round(tc - 0.25, 3)}
    json.dump(rep, open(os.path.join(D, 'v9-audio.json'), 'w'), indent=1)
    print(json.dumps(rep))


if __name__ == '__main__':
    main()
