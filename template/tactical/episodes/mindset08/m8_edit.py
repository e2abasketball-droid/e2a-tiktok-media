#!/usr/bin/env python3
"""E2A MINDSET EP08 - edit timeline = the ONE Nathaniel take, continuous and untouched (flow zRiI64P5l07eN4reiI4A, TTS node
ZIoXzVH8VHXrInqtCG69, gen R7yxJWRhUqNO2ijF4ZrK, 61.23 s, 527 cr). No cuts, no padding: edit time = raw time + LEAD.
voice/words-raw.json = its alignment (Scribe node UGJSVuRgtrOvGy1urHJl), direction tags removed."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
LEAD = 0.0
DUR = 63.0                      # 61.29 s of voice + logo / close hold
RAW = 'mindset08/nathaniel-m8-raw.mp3'
WORDS = [dict(w, start=round(w['start'] + LEAD, 3), end=round(w['end'] + LEAD, 3))
         for w in json.load(open(os.path.join(HERE, 'voice', 'words-raw.json')))['words']]


def wt(word, nth=1, end=False):
    k = 0
    for w in WORDS:
        if w['text'].strip('.,?:!').lower() == word.lower():
            k += 1
            if k == nth:
                return w['end'] if end else w['start']
    raise KeyError(f'{word} #{nth}')
