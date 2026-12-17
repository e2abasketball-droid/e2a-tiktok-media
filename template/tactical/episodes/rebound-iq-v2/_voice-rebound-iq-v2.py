#!/usr/bin/env python3
"""REBOUNDING IQ V2 narration fit (V1 body take + the V2 hooks B / C take). V1 notes follow.
V2: hook A = V1 take 0.06-2.14 ("STOP waiting for the miss."); hook B / C = NEW take (150 cr, owner OK 2026-12-04 17:10Z,
flow zLfsLJPVSxzUuzbQvLol, generation B2L47P3NRZKjnLspIxS1): "How did Dennis Rodman beat players taller than him?" /
"The rebound isn't won when you jump. It starts earlier." Never regenerate. Longer beat after the hook (the opening
payoff), longer beat after "two hands." (catch replay).
  python3 tactical/episodes/rebound-iq-v2/_voice-rebound-iq-v2.py  -> public/rebound-iq-v2/voice-{A,B,C}.wav + words
--- V1 ---
REBOUND IQ narration fit. ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, generations_count 1, no voice settings,
direction tags per line; 920 cr, owner OK on the card 2026-12-04 13:55Z; flow zLfsLJPVSxzUuzbQvLol, generation
BSQcNrycI6LrpzrNLILK). The take holds the 9 script lines + the alternative hooks B and C at the end. Never regenerate.
No time-stretch, no pitch change: the take is cut only inside its own silences (silencedetect -38 dB) and only silence
is inserted. Variant A uses the recorded hook A; B / C swap in the alt-hook segment, the rest is identical.
  python3 tactical/episodes/rebound-iq/_voice-rebound-iq.py   (from template/)
  -> public/rebound-iq/voice-{A,B,C}.wav + tactical/episodes/rebound-iq/rebound-iq-{A,B,C}.words.json"""
import json, os, subprocess
import numpy as np
SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
RAW2 = os.path.join(T, 'public/rebound-iq-v2/nathaniel-rebound-v2-hooksBC-raw.mp3')
W2 = [{'text': a, 'start': b, 'end': c} for a, b, c in json.load(open(os.path.join(D, 'hooksBC.words-raw.json')))['words']]
RAW = os.path.join(T, 'public/rebound-iq/nathaniel-rebound-iq-take-raw.mp3')
OUT = os.path.join(T, 'public/rebound-iq-v2')
WORDS = json.load(open(os.path.join(T, 'tactical/episodes/rebound-iq/rebound-iq.words-raw.json')))['words']
HOOKS = {'A': (0.06, 2.14), 'B': (0.22, 3.42), 'C': (3.46, 7.39)}     # A in the V1 take, B / C in the V2 take
BODY = (2.14, 42.25)
GAPS = [(2.14, 0.95),    # after the hook: the opening payoff (the late rebounder loses his man)
        (8.14, 0.15),    # after "seven seasons in a row."
        (11.46, 0.20),   # after "before everyone else."
        (17.84, 0.35),   # after "might go.": the freeze on the likely area
        (24.00, 0.30),   # after "No grabbing.": NO PUSH. NO HOLD. lands
        (31.46, 0.85),   # after "two hands.": landing + chin + SECURE IT before the comparison
        (36.18, 0.25),   # after "space first."
        (40.22, 0.30)]   # after "change the battle." (the takeaway title holds)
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
    src, ws = (x, WORDS) if hook == 'A' else (x2, W2)
    hw = [w for w in ws if h0 <= w['start'] < h1]
    parts.append(seg(src, h0, h1))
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
    x2 = load(RAW2)
    for hook in 'ABC':
        y, w = build(x, hook)
        wav = os.path.join(OUT, f'voice-{hook}.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', wav],
                       input=y.tobytes(), check=True)
        json.dump(w, open(os.path.join(D, f'rebound-iq-v2-{hook}.words.json'), 'w'), indent=0)
        print(hook, round(len(y) / SR, 3), len(w), w[0]['text'], w[-1])
