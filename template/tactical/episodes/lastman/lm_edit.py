#!/usr/bin/env python3
"""THE LAST MAN · ONE DEFENDER. TWO SHOOTERS. V001 - voice timeline of take B from REAL STT (Scribe on the uploaded take file,
voice/words-stt-B.json, gen BTjxzCT70s7V8mjPHlYL, transcript = owner script V001 §4).
ONE continuous Nathaniel take B (flow 7I9hcydgJDpaHV3wIoqL, gen dCDOfniddykdhHRAWPox, 30.72 s, 315.5 cr; chosen among A/B/C,
voice/voice-candidates.json). Never regenerated, never time-stretched, never padded inside a phrase.
Cuts ONLY at the midpoint of a real silence of the raw take (48 kHz RMS < -45 dBFS for >= 0.08 s: SIL). Each phrase sits on the
beat of the play it describes; the gaps between phrases are editorial (owner §4: 0.25-0.6 s pauses to watch a decision; the
longer ones are the hook question, the reset to the common state and the closeout detail)."""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, 'voice', 'words-stt-B.json')))['words']
SIL = [(0.0, 0.09), (1.01, 1.35), (2.28, 2.6), (3.93, 4.3), (5.48, 5.62), (7.61, 7.71), (8.16, 8.62), (10.21, 10.52), (11.55, 11.67),
       (12.6, 12.99), (14.16, 14.42), (15.97, 16.35), (18.0, 18.29), (19.28, 19.37), (19.75, 19.85), (19.9, 20.22), (21.53, 21.69),
       (22.27, 22.36), (23.14, 23.51), (26.25, 26.56), (27.86, 28.18), (30.57, 30.71)]
mid = lambda a, b: round((a + b) / 2, 3)
B = [mid(*SIL[i]) for i in (2, 3, 6, 7, 9, 10, 11, 12, 15, 18, 19, 20)]
RAW_END = 30.72
NAMES = ['hook', 'how', 'drive', 'watch', 'resp', 'guess', 'open', 'instead', 'make', 'ball', 'same', 'both', 'one']
EDIT_AT = {'hook': 0.15, 'how': 2.85, 'drive': 5.0, 'watch': 9.75, 'resp': 12.0, 'guess': 15.1, 'open': 16.85, 'instead': 20.3,
           'make': 22.5, 'ball': 24.75, 'same': 29.8, 'both': 33.15, 'one': 35.2}
bounds = [0.0] + B + [RAW_END]
CH = [(bounds[i], bounds[i + 1], EDIT_AT[n], n) for i, n in enumerate(NAMES)]
DUR = 43.8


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
    os.makedirs('/tmp/lm', exist_ok=True)
    json.dump({'words': ew}, open('/tmp/lm/edit-words.json', 'w'), indent=0)
    for a, b, at, n in CH:
        print(f'{n:8s} raw {a:6.3f}-{b:6.3f} -> edit {at:6.2f}-{at + b - a:6.2f}')
    if '--gaps' in sys.argv:
        for w0, w1 in zip(ew, ew[1:]):
            g = w1['start'] - w0['end']
            if g > 0.3:
                print(f"  {w0['end']:6.2f} -> {w1['start']:6.2f}  gap {g:4.2f}  {w0['text']} | {w1['text']}")
