#!/usr/bin/env python3
"""BOX ELEVATOR V3 narration fit: ZERO new credits. Re-cuts the V2 Nathaniel take (flow CTaURiiv8W3IAI522lX7, generation
Mzk2jBDr4yDb8X6Jo9Wy, 873 cr, 34.4 s) in silences only (no stretch, no pitch): the hook drops "No easy way through."
(owner V3 brief sec. 23: "Two screens. One defender. But what if they switch?"). Each kept line is cut at the quietest
20 ms between its own words and the neighbouring raw words, so dropped words never leak in.
  python3 tactical/episodes/box-elevator-v3/_voice-bxe3.py   (from template/)
  -> public/box-elevator-v3/voice.wav + tactical/episodes/box-elevator-v3/bxe3.words.json"""
import json, os, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/box-elevator-v2/nathaniel-bxe2-take-raw.mp3')
WORDS = json.load(open(os.path.join(T, 'tactical/episodes/box-elevator-v2/bxe2.words-raw.json')))['words']
LINES = [('hook', 'Two screens. One defender.'),
         ('switch', 'But what if they switch?'),
         ('box', 'Start in a box. Three uses a stagger screen from four and five, clearing out to the opposite wing.'),
         ('elev', 'Now watch the screeners. They open a gap for two.'),
         ('cut', 'Two cuts through, and the screeners close the gap behind him, forcing the defender to go around.'),
         ('opt1', 'If the defender trails, find the shooter before the defence recovers.'),
         ('opt2', 'But if a defender switches out to the shooter, four slips inside and attacks the space.'),
         ('take', 'Same setup. Two threats. Make the defence choose.'),
         ('close', 'Follow for more European basketball.')]
LEAD = 0.04
GAPS = {'hook': 0.32, 'switch': 0.4, 'box': 0.6, 'elev': 0.2, 'cut': 0.45, 'opt1': 0.6, 'opt2': 0.55, 'take': 0.25}
TAIL = 0.5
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
    dur = len(x) / SR
    texts = [w['text'] for w in WORDS]
    pos, spans = 0, []
    for k, text in LINES:
        tok = text.split()
        while texts[pos:pos + len(tok)] != tok:
            pos += 1
            assert pos < len(texts), k
        spans.append((k, pos, pos + len(tok) - 1)); pos += len(tok)
    parts, words, t = [np.zeros(int(LEAD * SR), np.float32)], [], LEAD
    for i, (k, a, b) in enumerate(spans):
        prev_end = WORDS[a - 1]['end'] if a > 0 else 0.0
        next_start = WORDS[b + 1]['start'] if b + 1 < len(WORDS) else dur
        c0 = 0.0 if a == 0 else quietest(x, max(prev_end, WORDS[a]['start'] - 0.45), WORDS[a]['start'])
        c1 = dur if b + 1 == len(WORDS) else quietest(x, WORDS[b]['end'] - 0.05, min(next_start, WORDS[b]['end'] + 0.45))
        y = x[int(c0 * SR):int(c1 * SR)].copy()
        y[:F] *= np.linspace(0, 1, F); y[-F:] *= np.linspace(1, 0, F)
        parts.append(y)
        words += [{'text': w['text'], 'start': round(w['start'] - c0 + t, 3), 'end': round(w['end'] - c0 + t, 3)} for w in WORDS[a:b + 1]]
        t += c1 - c0
        g = GAPS.get(k, 0) if i + 1 < len(spans) else TAIL
        parts.append(np.zeros(int(g * SR), np.float32)); t += g
        print(k, round(c0, 3), round(c1, 3))
    y = np.concatenate(parts)
    out = os.path.join(T, 'public/box-elevator-v3/voice.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', out], input=y.tobytes(), check=True)
    json.dump(words, open(os.path.join(D, 'bxe3.words.json'), 'w'), indent=0)
    print(json.dumps({'duration': round(len(y) / SR, 3)}))


main()
