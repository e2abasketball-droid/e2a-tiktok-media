#!/usr/bin/env python3
"""E2A MINDSET EP10 - edit timeline of the ONE Nathaniel take (flow YY4NJeDLhkMWc0R2qEOw, TTS node Iwnsp2dyqymcxJ06YNds,
gen 72oeAejRAv3TsaxCRQA3, 57.39 s, 443 cr; voice/words-raw.json = its alignment). AUDIO SYSTEM V2: the take is used
CONTINUOUS and untouched (no cut, no pad, no stretch): edit time = raw time + OFF. The end card holds after the last word."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OFF = 0.12
TAIL = 1.65
WORDS = json.load(open(os.path.join(HERE, 'voice', 'words-raw.json')))['words']
DUR = round(WORDS[-1]['end'] + OFF + TAIL, 2)          # 59.21
RAW = 'mindset10/nathaniel-ep10-raw.mp3'
r3 = lambda x: round(x, 3)


def edit_t(t):
    return r3(t + OFF)


def wt(word, nth=1, end=False):
    k = 0
    for w in WORDS:
        if w['text'].strip('.,?:!').lower() == word.lower():
            k += 1
            if k == nth:
                return edit_t(w['end'] if end else w['start'])
    raise KeyError(f'{word} #{nth}')


def edit_words():
    return [{'text': w['text'], 'start': edit_t(w['start']), 'end': edit_t(w['end'])} for w in WORDS]


if __name__ == '__main__':
    print(DUR, len(WORDS))
