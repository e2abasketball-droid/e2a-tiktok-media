#!/usr/bin/env python3
"""ONE SCREEN. TWO READS. (9:16 reel) narration fit. ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, generations_count 1,
no voice settings, direction tags per line; 660 cr, owner OK on the card 2026-12-06 00:07Z; flow KMzRZU7wqdSDgQ3hQGi0,
generation x1cJCrPOARqUS2ELXuRs, 32.4 s). Never regenerate. No stretch, no pitch change: cut in the quietest 20 ms
between two lines, only silence inserted (the action plays while the narrator waits).
  python3 tactical/episodes/offball-reel/_voice-reel.py   (from template/)
  -> public/offball-reel/voice.wav + tactical/episodes/offball-reel/reel.words.json"""
import json, os, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/offball-reel/nathaniel-reel-take-raw.mp3')
WORDS = json.load(open(os.path.join(D, 'reel.words-raw.json')))['words']
LINES = [('hook', 'One screen. Two ways to punish the defence.'),
         ('space', 'First, two cuts to the basket, clearing the side. One passes to four and relocates towards the baseline.'),
         ('screen', 'Four passes it back and immediately sets an off-ball screen for three. Now, the defence has a decision to make.'),
         ('sw', 'If they switch, three takes the defender away.'),
         ('seal', 'Four seals inside, creating an easy passing window to the rim.'),
         ('ns', "If they stay with their players and three's defender gets caught behind, hit the cutter instead."),
         ('close', 'Same action. Different read. Follow for more European basketball.')]
LEAD = 0.10
GAPS = {'hook': 0.5, 'space': 0.7, 'screen': 0.9, 'sw': 0.3, 'seal': 2.3, 'ns': 1.5}
TAIL = 2.6
F = int(0.008 * SR)


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def quietest(x, a, b, win=0.02):
    i0, i1, n = int(a * SR), int(b * SR), int(win * SR)
    if i1 - i0 <= n:
        return (a + b) / 2
    e = np.convolve(x[i0:i1] ** 2, np.ones(n), 'valid')
    return (i0 + int(np.argmin(e)) + n // 2) / SR


def main():
    x = load(RAW)
    idx, bounds = 0, []
    for k, text in LINES:
        n = len(text.split())
        assert [w['text'] for w in WORDS[idx:idx + n]] == text.split(), (k, [w['text'] for w in WORDS[idx:idx + n]])
        bounds.append((k, idx, idx + n - 1)); idx += n
    assert idx == len(WORDS)
    cuts = [0.0] + [quietest(x, WORDS[b]['end'], WORDS[a2]['start']) for (k, a, b), (_, a2, _) in zip(bounds, bounds[1:])] + [len(x) / SR]
    parts, words, t = [np.zeros(int(LEAD * SR), np.float32)], [], LEAD
    for i, (k, a, b) in enumerate(bounds):
        c0, c1 = cuts[i], cuts[i + 1]
        y = x[int(c0 * SR):int(c1 * SR)].copy()
        y[:F] *= np.linspace(0, 1, F); y[-F:] *= np.linspace(1, 0, F)
        parts.append(y)
        words += [{'text': w['text'], 'start': round(w['start'] - c0 + t, 3), 'end': round(w['end'] - c0 + t, 3)} for w in WORDS[a:b + 1]]
        t += c1 - c0
        g = GAPS.get(k, 0) if i + 1 < len(bounds) else TAIL
        parts.append(np.zeros(int(g * SR), np.float32)); t += g
    y = np.concatenate(parts)
    out = os.path.join(T, 'public/offball-reel/voice.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', out], input=y.tobytes(), check=True)
    json.dump(words, open(os.path.join(D, 'reel.words.json'), 'w'), indent=0)
    print(json.dumps({'duration': round(len(y) / SR, 3), 'take': round(len(x) / SR, 3)}))


main()
