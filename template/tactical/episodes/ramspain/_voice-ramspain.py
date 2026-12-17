#!/usr/bin/env python3
"""RAM SPAIN PnR SKIP narration fit. ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, generations_count 1, no voice settings,
direction tags per line; 773 cr, owner OK on the card 2026-12-05 17:10Z; flow zcaoDuAsIPQ2OsD86nA9, generation
BDm4J18BhDyuOKNpImbX). The take holds the 11 script lines + the alternative hooks B and C at the end. Never regenerate.
No time-stretch, no pitch change: the take is cut only inside its own silences (silencedetect -38 dB) and only silence
is inserted. Variant A uses the recorded hook A; B / C swap in the alt-hook segment, the rest is identical.
  python3 tactical/episodes/ramspain/_voice-ramspain.py   (from template/)
  -> public/ramspain/voice-{A,B,C}.wav + tactical/episodes/ramspain/ramspain-{A,B,C}.words.json"""
import json, os, subprocess
import numpy as np
SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
RAW = os.path.join(T, 'public/ramspain/nathaniel-ramspain-take-raw.mp3')
OUT = os.path.join(T, 'public/ramspain')
WORDS = json.load(open(os.path.join(D, 'ramspain.words-raw.json')))['words']
HOOKS = {'A': (0.02, 3.06), 'B': (31.63, 33.81), 'C': (33.81, 36.96)}     # segment bounds inside silences
BODY = (3.06, 31.63)
GAPS = [(3.06, 0.30),    # after the hook: the fork holds
        (8.70, 0.25),    # after "set the pick.": O5 arrives at the ball screen
        (13.29, 0.35),   # after "the roller's defender.": the roll
        (15.07, 0.45),   # after "WEAK SIDE.": the decision beat
        (21.38, 0.60),   # after "Three.": ball flight + net before the rewind
        (27.38, 0.50),   # after "Finish at the rim.": layup lands
        (29.56, 0.20)]   # after "TWO reads."
TAIL = 1.6
F = int(0.012 * SR)


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def seg(x, a, b):
    y = x[int(a * SR):int(b * SR)].copy()
    y[:F] *= np.linspace(0, 1, F)
    y[-F:] *= np.linspace(1, 0, F)
    return y


def build(x, hook):
    h0, h1 = HOOKS[hook]
    parts, words, t = [], [], 0.0
    hw = [w for w in WORDS if h0 <= w['start'] < h1]
    parts.append(seg(x, h0, h1))
    words += [{'text': w['text'], 'start': round(w['start'] - h0 + t, 3), 'end': round(min(w['end'], h1) - h0 + t, 3)} for w in hw]
    t += h1 - h0
    cuts = sorted({BODY[0], *[g[0] for g in GAPS], BODY[1]})
    gap = dict(GAPS)
    for a, b in zip(cuts, cuts[1:]):
        if a in gap:
            parts.append(np.zeros(int(gap[a] * SR), np.float32)); t += gap[a]
        parts.append(seg(x, a, b))
        words += [{'text': w['text'], 'start': round(w['start'] - a + t, 3), 'end': round(min(w['end'], b) - a + t, 3)}
                  for w in WORDS if a <= w['start'] < b]
        t += b - a
    parts.append(np.zeros(int(TAIL * SR), np.float32))
    return np.concatenate(parts), words


if __name__ == '__main__':
    x = load(RAW)
    for hook in 'ABC':
        y, w = build(x, hook)
        wav = os.path.join(OUT, f'voice-{hook}.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', wav],
                       input=y.tobytes(), check=True)
        json.dump(w, open(os.path.join(D, f'ramspain-{hook}.words.json'), 'w'), indent=0)
        print(hook, round(len(y) / SR, 3), len(w), w[0]['text'], w[-1])
