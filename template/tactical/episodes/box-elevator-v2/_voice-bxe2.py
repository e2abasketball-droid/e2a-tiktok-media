#!/usr/bin/env python3
"""BOX ELEVATOR V2 narration fit (V2 take: flow CTaURiiv8W3IAI522lX7, generation Mzk2jBDr4yDb8X6Jo9Wy, 873 cr, owner OK
on the card 2026-12-06 20:42Z, 34.4 s). Same method as V1 (_voice-bxe.py). V1 header follows.
BOX ELEVATOR, TWO OPTIONS (9:16 reel) narration fit. ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4,
generations_count 1, no voice settings, direction tags per line; 840 cr, owner OK on the card 2026-12-06 17:18Z; flow
CTaURiiv8W3IAI522lX7, generation f6ohWvgeHJuXvxglSGlM, 32.3 s). Never regenerate. No stretch, no pitch change: cut in the
quietest 20 ms between two lines, only silence inserted (the action plays while the narrator waits). Word timings = the TTS
timings (checked against silencedetect: line ends within 0.1 s).
  python3 tactical/episodes/box-elevator/_voice-bxe.py   (from template/)
  -> public/box-elevator-v2/voice.wav + tactical/episodes/box-elevator/bxe.words.json"""
import json, os, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/box-elevator-v2/nathaniel-bxe2-take-raw.mp3')
WORDS = json.load(open(os.path.join(D, 'bxe2.words-raw.json')))['words']
LINES = [('hook', 'Two screens. One defender. No easy way through.'),
         ('switch', 'But what if they switch?'),
         ('box', 'Start in a box. Three uses a stagger screen from four and five, clearing out to the opposite wing.'),
         ('elev', 'Now watch the screeners. They open a gap for two.'),
         ('cut', 'Two cuts through, and the screeners close the gap behind him, forcing the defender to go around.'),
         ('opt1', 'If the defender trails, find the shooter before the defence recovers.'),
         ('opt2', 'But if a defender switches out to the shooter, four slips inside and attacks the space.'),
         ('take', 'Same setup. Two threats. Make the defence choose.'),
         ('close', 'Follow for more European basketball.')]
LEAD = 0.04
GAPS = {'hook': 0.2, 'switch': 0.45, 'box': 0.75, 'elev': 0.25, 'cut': 0.55, 'opt1': 0.55, 'opt2': 0.6, 'take': 0.3}   # V2: target 36-40 s
TAIL = 0.6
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
    cuts = [0.0] + [quietest(x, WORDS[b]['end'] - 0.35, WORDS[a2]['start']) for (k, a, b), (_, a2, _) in zip(bounds, bounds[1:])] + [len(x) / SR]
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
    print('cuts', [round(c, 3) for c in cuts])
    y = np.concatenate(parts)
    out = os.path.join(T, 'public/box-elevator-v2/voice.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', out], input=y.tobytes(), check=True)
    json.dump(words, open(os.path.join(D, 'bxe2.words.json'), 'w'), indent=0)
    print(json.dumps({'duration': round(len(y) / SR, 3), 'take': round(len(x) / SR, 3)}))


main()
