#!/usr/bin/env python3
"""BREAK THE ZONE FROM WITHIN (9:16 reel) narration fit. ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4,
generations_count 1, no voice settings, direction tags per line; 677 cr, owner OK on the card 2026-12-06 11:27Z; flow
q1AmoLpnRgeXFzRKbjey, generation Oy4p1czxK138fAso7LNI, 30.2 s). Never regenerate. No stretch, no pitch change: cut in the
quietest 20 ms between two lines, only silence inserted (the action plays while the narrator waits). Word timings = the TTS
timings (checked against silencedetect: line ends within 0.1 s).
  python3 tactical/episodes/btz/_voice-btz.py   (from template/)
  -> public/btz/voice.wav + tactical/episodes/btz/btz.words.json"""
import json, os, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/btz/nathaniel-btz-take-raw.mp3')
WORDS = json.load(open(os.path.join(D, 'btz.words-raw.json')))['words']
LINES = [('stop', 'STOP attacking the zone from the outside.'),
         ('within', 'Break it from within.'),
         ('a1', 'One passes to the wing, while two screens the first defender.'),
         ('a2', 'Then he changes the screening angle, targets the next defender, and opens a path into the middle.'),
         ('a3', 'The ball goes inside, forcing the defence to react.'),
         ('a4', 'As the low defender steps up, four cuts behind him. One more pass, and the offence has an advantage at the rim.'),
         ('a5', 'Two screens. Three passes. Break the structure, attack the space.'),
         ('close', 'Follow for more European basketball.')]
LEAD = 0.04
GAPS = {'stop': 0.0, 'within': 0.75, 'a1': 0.7, 'a2': 0.35, 'a3': 0.45, 'a4': 1.0, 'a5': 0.35}   # tuned on the take
TAIL = 1.7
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
    out = os.path.join(T, 'public/btz/voice.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', out], input=y.tobytes(), check=True)
    json.dump(words, open(os.path.join(D, 'btz.words.json'), 'w'), indent=0)
    print(json.dumps({'duration': round(len(y) / SR, 3), 'take': round(len(x) / SR, 3)}))


main()
