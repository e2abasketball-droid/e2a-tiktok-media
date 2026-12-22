#!/usr/bin/env python3
"""E2A COACHING LAB 001 - voice timeline from REAL STT (Scribe on the uploaded take, voice/words-stt.json, gen bRJmWYOeqtvph05gEOQR
= script exact, no tag spoken). ONE continuous Nathaniel take (flow 7dUlrlTgtzuXcb7tqKiR, TTS gen alibME6k1CoL9yffN6cx, 53.44 s,
471 cr). Never regenerated, never time-stretched, never padded inside a phrase. Cuts ONLY at the midpoint of a real silence of the
raw take (ffmpeg silencedetect -45 dB >= 0.08 s: SIL). Editorial pauses only where the picture teaches: the MISSED ADVANTAGE
freeze, the solution title, the finish, each coaching freeze, the 2-on-1 reveal, the CTA."""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, 'voice', 'words-stt.json')))['words']
WORDS = [w for w in WORDS if w.get('type', 'word') == 'word']
SIL = [(2.838, 3.163), (5.673, 5.791), (6.623, 7.062), (9.775, 10.012), (10.714, 10.898), (11.592, 11.855), (15.136, 15.508),
       (18.71, 18.969), (19.434, 19.687), (21.869, 22.119), (22.92, 23.16), (23.532, 23.613), (23.669, 24.036), (25.208, 25.429),
       (26.081, 26.358), (29.496, 29.737), (30.713, 30.914), (32.377, 32.52), (33.268, 33.524), (34.792, 35.014), (36.056, 36.186),
       (36.884, 37.097), (37.901, 38.067), (39.188, 39.462), (41.003, 41.197), (42.562, 42.703), (44.429, 44.55), (46.382, 46.64),
       (47.912, 48.072), (48.787, 48.999), (49.716, 49.872), (51.128, 51.323)]
mid = lambda a, b: round((a + b) / 2, 3)
RAW_END = 53.44
CUTS = [mid(*SIL[i]) for i in (0, 2, 6, 12, 13, 15, 17, 18, 21, 23, 27, 28, 31)]
NAMES = ['hook', 'solution', 'setup', 'demo', 'coach3', 'spacing', 'fix', 'fix2', 'read', 'read2', 'prog', 'twoone', 'same', 'cta']
bounds = [0.0] + CUTS + [RAW_END]
RAWCH = {n: (bounds[i], bounds[i + 1]) for i, n in enumerate(NAMES)}
AT = {'hook': 0.0, 'solution': 4.05, 'setup': 8.25, 'demo': 16.95, 'coach3': 25.95, 'spacing': 27.7, 'fix': 32.35, 'fix2': 35.5,
      'read': 36.85, 'read2': 40.85, 'prog': 43.6, 'twoone': 50.95, 'same': 52.75, 'cta': 56.4}
DUR = 59.8
CH = [(RAWCH[n][0], RAWCH[n][1], AT[n], n) for n in NAMES]


def edit_t(raw):
    for a, b, at, _ in CH:
        if a - 1e-6 <= raw <= b + 1e-6:
            return round(at + raw - a, 3)
    return None


def check():
    for a, b, at, n in CH:
        for w in [w for w in WORDS if a <= w['start'] < b]:
            assert w['end'] <= b - 0.03, ('word cut at a chunk end', n, w)
    for (a, b, at, n), (a2, b2, at2, n2) in zip(CH, CH[1:]):
        assert at + (b - a) <= at2 + 1e-6, ('overlap', n, n2, at + b - a, at2)
    assert CH[-1][2] + CH[-1][1] - CH[-1][0] <= DUR
    return True


def edit_words():
    out = []
    for a, b, at, n in CH:
        for w in WORDS:
            if a - 1e-6 <= w['start'] and w['end'] <= b + 1e-6:
                out.append({'text': w['text'], 'start': round(at + w['start'] - a, 3), 'end': round(at + w['end'] - a, 3)})
    return sorted(out, key=lambda w: w['start'])


_EW = None


def wt(word, nth=1, end=False):
    global _EW
    _EW = _EW or edit_words()
    k = 0
    for w in _EW:
        if w['text'].strip('.,:;?!').lower().replace('’', "'") == word.lower():
            k += 1
            if k == nth:
                return w['end'] if end else w['start']
    raise KeyError((word, nth))


def chunk(n):
    a, b = RAWCH[n]
    return AT[n], round(AT[n] + b - a, 3)


if __name__ == '__main__':
    check()
    ew = edit_words()
    json.dump({'words': ew}, open('/tmp/cl/edit-words.json', 'w'), indent=0)
    print('dur', DUR)
    for a, b, at, n in CH:
        print(f'{n:9s} raw {a:6.3f}-{b:6.3f} -> edit {at:6.2f}-{at + b - a:6.2f}')
    for w0, w1 in zip(ew, ew[1:]):
        g = w1['start'] - w0['end']
        if g > 0.6:
            print(f"  {w0['end']:6.2f} -> {w1['start']:6.2f}  gap {g:4.2f}  {w0['text']} | {w1['text']}")
