#!/usr/bin/env python3
"""THE LAST MAN V002 - voice timeline of the NEW take (challenge hook) from REAL STT (Scribe on the uploaded take,
voice/words-stt-v2.json, gen wUTLR9p3btOwMJtvevVi = owner script V002 §3 exact).
ONE continuous Nathaniel take (flow 7I9hcydgJDpaHV3wIoqL, TTS gen s5B1JzpPkxGTahGByOSW, 34.88 s, 349 cr). Never regenerated,
never time-stretched. Cuts ONLY at the midpoint of a real silence of the raw take (48 kHz RMS < -45 dBFS >= 0.08 s: SIL).
Editorial pauses only where the picture teaches: the hook question (the viewer chooses), the dilemma, the shot of the mistake
+ the match cut, the closeout brake, the real-speed replay."""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, 'voice', 'words-stt-v2.json')))['words']
WORDS = [w for w in WORDS if w.get('type', 'word') == 'word']
SIL = [(2.49, 2.7), (4.16, 4.57), (5.41, 5.75), (6.59, 6.94), (7.68, 8.13), (9.31, 9.46), (11.91, 12.35), (13.87, 14.23), (15.29, 15.38),
       (16.28, 16.74), (17.74, 17.96), (19.59, 20.05), (20.64, 20.81), (21.83, 22.13), (23.1, 23.19), (23.58, 23.66), (23.72, 24.04),
       (25.35, 25.56), (26.16, 26.27), (27.07, 27.5), (28.41, 28.5), (30.25, 30.61), (31.95, 32.33), (34.68, 34.87)]
mid = lambda a, b: round((a + b) / 2, 3)
B = [mid(*SIL[i]) for i in (1, 2, 3, 4, 6, 7, 9, 10, 11, 13, 16, 19, 21, 22)]
RAW_END = 34.88
NAMES = ['hook', 'one', 'two', 'move', 'drive', 'watch', 'resp', 'guess', 'open', 'instead', 'make', 'ball', 'same', 'both', 'close']
EDIT_AT = {'hook': 0.10, 'one': 4.465, 'two': 5.68, 'move': 6.865, 'drive': 8.75, 'watch': 13.25, 'resp': 15.17, 'guess': 18.15,
           'open': 19.6, 'instead': 23.2, 'make': 25.36, 'ball': 27.35, 'same': 31.0, 'both': 34.145, 'close': 40.2}
TRIAL = os.environ.get('LM2_TRIAL') == '1'
if TRIAL:   # TRIAL REEL (owner rule 20 Dec "mucho mas distintos"; owner order 20 Dec 22:54Z): same take, different ORDER -
    # cold open on the mistake ("Guess too early... and the wing is wide open."), THEN the challenge hook, setup, solution; ending
    # = "That's how five defenders move as one." on the final state, then a short real-speed replay (_gen-lm3-trial.py)
    EDIT_AT = {'guess': 0.15, 'open': 1.60, 'hook': 5.10, 'one': 9.55, 'two': 10.80, 'move': 12.05, 'drive': 13.80, 'watch': 18.30,
               'resp': 20.22, 'instead': 23.2, 'make': 25.36, 'ball': 27.35, 'same': 31.0, 'both': 34.15, 'close': 36.30}
bounds = [0.0] + B + [RAW_END]
CH = [(bounds[i], bounds[i + 1], EDIT_AT[n], n) for i, n in enumerate(NAMES)]
DUR = 43.133 if TRIAL else 45.8


def edit_t(raw):
    for a, b, at, _ in CH:
        if a - 1e-6 <= raw <= b + 1e-6:
            return round(at + raw - a, 3)
    return None


def check():
    for w in WORDS:
        ch = [c for c in CH if c[0] + 0.05 <= w['start'] and w['end'] <= c[1] - 0.05]
        assert len(ch) == 1, ('word not safely inside one chunk', w)
    srt = sorted(CH, key=lambda c: c[2])
    for (a, b, at, n), (a2, b2, at2, n2) in zip(srt, srt[1:]):
        assert at + (b - a) <= at2 + 1e-6, ('overlap', n, n2, at + b - a, at2)
    assert CH[-1][2] + CH[-1][1] - CH[-1][0] <= DUR
    return True


def edit_words():
    out = []
    for w in WORDS:
        s, e = edit_t(w['start']), edit_t(w['end'])
        if s is not None and e is not None:
            out.append({'text': w['text'], 'start': s, 'end': e})
    return sorted(out, key=lambda w: w['start'])


def wt(word, nth=1, end=False):
    k = 0
    for w in edit_words():
        if w['text'].strip('.,:;?!').lower().replace('’', "'") == word.lower():
            k += 1
            if k == nth:
                return w['end'] if end else w['start']
    raise KeyError(word)


if __name__ == '__main__':
    import sys
    check()
    ew = edit_words()
    os.makedirs('/tmp/lm2', exist_ok=True)
    json.dump({'words': ew}, open('/tmp/lm2/edit-words%s.json' % ('-trial' if TRIAL else ''), 'w'), indent=0)
    for a, b, at, n in CH:
        print(f'{n:8s} raw {a:6.3f}-{b:6.3f} -> edit {at:6.2f}-{at + b - a:6.2f}')
    for w0, w1 in zip(ew, ew[1:]):
        g = w1['start'] - w0['end']
        if g > 0.6:
            print(f"  {w0['end']:6.2f} -> {w1['start']:6.2f}  gap {g:4.2f}  {w0['text']} | {w1['text']}")
