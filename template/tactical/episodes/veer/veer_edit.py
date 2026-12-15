#!/usr/bin/env python3
"""THE VEER ACTION - the edit timeline of the ONE Nathaniel take (voice/veer-main.stt.words.json = real Scribe STT).
The take is never re-spoken, padded or stretched: it is cut into 5 sentence chunks AT the take's own pauses and each chunk is
placed on the edit with a fixed offset (edit = raw + off). The 4 gaps are editorial beats (title, the three going in, the
layup, the recap), not silence added to reach a length."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
# raw a, raw b, offset (cut points inside the take's natural pauses)
CHUNKS = [(0.0, 3.905, 0.30), (3.905, 14.595, 0.70), (14.595, 18.58, 1.00), (18.58, 21.985, 2.40), (21.985, 28.03, 3.30)]   # edges = RMS minima (<= -90 dBFS)
DUR = 33.6
RAW = 'veer/nathaniel-veer-raw.mp3'
WORDS = [w for w in json.load(open(os.path.join(HERE, 'voice', 'veer-main.stt.words.json')))['words'] if w.get('type', 'word') == 'word']
r3 = lambda x: round(x, 3)


def edit_t(t):
    for a, b, off in CHUNKS:
        if a - 1e-6 <= t <= b + 1e-6:
            return r3(t + off)
    raise ValueError(t)


def wt(word, nth=1, end=False):
    """edit time of the nth occurrence of a word (punctuation and case ignored)"""
    k = 0
    for w in WORDS:
        if w['text'].strip('.,?:').lower() == word.lower():
            k += 1
            if k == nth:
                return edit_t(w['end'] if end else w['start'])
    raise KeyError(word)


if __name__ == '__main__':
    for w in WORDS:
        print(f"{edit_t(w['start']):6.2f} {edit_t(w['end']):6.2f}  {w['text']}")
