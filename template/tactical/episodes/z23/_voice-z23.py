#!/usr/bin/env python3
"""HOW THE 2-3 ZONE REALLY WORKS (9:16 reel) narration fit. ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4,
generations_count 1, no voice settings, direction tags per line; 923 cr, owner approved credits in the thread 2026-12-07
00:14Z; flow 574ERdSubJYvrwAv5YCQ, generation RczGfEfwheoOfGzxKCz1, 42.9 s). Never regenerate.
KNOWN TAKE DEFECT: the first (long) direction tag was spoken aloud by the model (0.0-5.1 s): it is never used (the fit starts
at the hook's first word). The last line is the HOOK B test ("Think you know the two-three zone? ..."): cut into its own file.
No stretch, no pitch change: cut in the quietest 20 ms between two lines, only silence inserted.
  python3 tactical/episodes/z23/_voice-z23.py   (from template/)
  -> public/z23/voice.wav + z23.words.json (hook A master) and public/z23/voice-hookB.wav + z23.hookB.words.json"""
import json, os, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
RAW = os.path.join(T, 'public/z23/nathaniel-z23-take-raw.mp3')
WORDS = json.load(open(os.path.join(D, 'z23.words-raw.json')))['words']
LINES = [('hook', 'If only ONE defender moves, your two-three zone is already in trouble.'),
         ('form', 'Two defenders up top. Three behind.'),
         ('wing', 'When the ball moves to the wing, the nearest top defender steps out. The other four adjust to protect the space behind him.'),
         ('corner', 'In the corner, the low defender takes the ball, while the rest shift to protect the middle and the rim.'),
         ('rev', 'Reverse the ball, and the entire defence adjusts again.'),
         ('watch', 'Watch all five defenders. Every pass changes their positions.'),
         ('five', 'Five defenders. One connected defence.'),
         ('close', 'Follow for more European basketball.'),
         ('hookB', 'Think you know the two-three zone? Watch all five defenders.')]
LEAD = 0.03
# silences after each line (s), tuned on the edit: the action plays while the narrator waits
GAPS = json.loads(os.environ.get('Z23_GAPS', 'null')) or {"hook": 0.1, "form": 0.2, "wing": 0.25, "corner": 0.2, "rev": 1.6, "watch": 1.2, "five": 0.1}
TAIL = 0.8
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


def enc(y, out):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', out], input=y.tobytes(), check=True)


def main():
    x = load(RAW)
    idx, bounds = 0, []
    for k, text in LINES:
        n = len(text.split())
        assert [w['text'] for w in WORDS[idx:idx + n]] == text.split(), (k, [w['text'] for w in WORDS[idx:idx + n]])
        bounds.append((k, idx, idx + n - 1)); idx += n
    assert idx == len(WORDS)
    # first cut: quietest point between the spoken tag and the hook's first word (tag ends 5.12 s, hook starts 5.28 s)
    c_first = quietest(x, WORDS[0]['start'] - 0.2, WORDS[0]['start'] - 0.02)
    cuts = [c_first] + [quietest(x, WORDS[b]['end'], WORDS[a2]['start']) for (k, a, b), (_, a2, _) in zip(bounds, bounds[1:])] + [len(x) / SR]
    seg = {k: (cuts[i], cuts[i + 1]) for i, (k, a, b) in enumerate(bounds)}
    rng = {k: (a, b) for k, a, b in bounds}

    def build(keys, gaps, tail):
        parts, words, t = [np.zeros(int(LEAD * SR), np.float32)], [], LEAD
        for i, k in enumerate(keys):
            c0, c1 = seg[k]
            y = x[int(c0 * SR):int(c1 * SR)].copy()
            y[:F] *= np.linspace(0, 1, F); y[-F:] *= np.linspace(1, 0, F)
            parts.append(y)
            a, b = rng[k]
            words += [{'text': w['text'], 'start': round(w['start'] - c0 + t, 3), 'end': round(w['end'] - c0 + t, 3)} for w in WORDS[a:b + 1]]
            t += c1 - c0
            g = gaps.get(k, 0) if i + 1 < len(keys) else tail
            parts.append(np.zeros(int(g * SR), np.float32)); t += g
        return np.concatenate(parts), words

    keysA = [k for k, _ in LINES if k != 'hookB']
    y, words = build(keysA, GAPS, TAIL)
    enc(y, os.path.join(T, 'public/z23/voice.wav'))
    json.dump(words, open(os.path.join(D, 'z23.words.json'), 'w'), indent=0)
    yb, wb = build(['hookB'], {}, 0.4)
    enc(yb, os.path.join(T, 'public/z23/voice-hookB.wav'))
    json.dump(wb, open(os.path.join(D, 'z23.hookB.words.json'), 'w'), indent=0)
    print(json.dumps({'duration': round(len(y) / SR, 3), 'hookB': round(len(yb) / SR, 3), 'take': round(len(x) / SR, 3),
                      'lines': {k: [round(seg[k][0], 2), round(seg[k][1], 2)] for k in seg}}))


main()
