#!/usr/bin/env python3
"""OFF-BALL SCREEN TO SEAL narration fit. ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4, generations_count 1, no voice
settings, direction tags per line; 2,480 cr, owner OK on the card 2026-12-05 21:02Z; flow KMzRZU7wqdSDgQ3hQGi0, generation
9OLXItcrasoWsDJCdOVM, 136.3 s). Never regenerate. No time-stretch, no pitch change: the take is cut only in the quietest
20 ms between two script lines and only silence is inserted (teaching pauses that let the animation breathe).
  python3 tactical/episodes/offball-seal/_voice-offball.py   (from template/)
  -> public/offball-seal/voice.wav + tactical/episodes/offball-seal/offball.words.json"""
import json, os, subprocess, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.dirname(D))
SR = 48000
RAW = os.path.join(T, 'public/offball-seal/nathaniel-offball-take-raw.mp3')
WORDS = json.load(open(os.path.join(D, 'offball.words-raw.json')))['words']
LEAD = 0.30
# extra silence (s) inserted AFTER each line id: the action plays while the narrator waits
GAPS = {'hook': 0.9, 'title': 0.6, 'setup': 0.5, 'cut': 1.4, 'advance': 1.3, 'fill': 1.2, 'ret': 1.6, 'clear2': 0.8, 'decision': 1.6,
        'opt1': 0.5, 'sw1': 1.2, 'sw2': 0.6, 'seal': 1.0, 'feed': 1.6, 'cutrole': 1.0, 'replay': 1.8, 'opt2': 0.5, 'ns1': 0.6,
        'ns2': 1.0, 'ns3': 1.6, 'ns4': 0.6, 'ns5': 1.2, 'cmp1': 0.4, 'cmp2': 0.9, 'cmp3': 0.8, 'cmp4': 0.8, 'cmp5': 1.2, 'key': 0.9}
TAIL = 4.0
F = int(0.008 * SR)


def lines():
    src = open(os.path.join(os.path.dirname(D), '_gen-offball-seal.py')).read()
    ns = {}
    exec('LINES = ' + src.split('LINES = ')[1].split('\nnorm = lambda')[0], ns)
    return ns['LINES']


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
    L = lines()
    idx, bounds = 0, []
    for k, _, text in L:
        n = len(text.split())
        bounds.append((k, idx, idx + n - 1))
        idx += n
    assert idx == len(WORDS), (idx, len(WORDS))
    cuts = [0.0]
    for (k, a, b), (_, a2, _) in zip(bounds, bounds[1:]):
        cuts.append(quietest(x, WORDS[b]['end'], WORDS[a2]['start']))
    cuts.append(len(x) / SR)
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
    out = os.path.join(T, 'public/offball-seal/voice.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', out], input=y.tobytes(), check=True)
    json.dump(words, open(os.path.join(D, 'offball.words.json'), 'w'), indent=0)
    print(json.dumps({'voice': out, 'duration': round(len(y) / SR, 3), 'take': round(len(x) / SR, 3), 'inserted': round(sum(GAPS.values()) + TAIL + LEAD, 2)}))


main()
