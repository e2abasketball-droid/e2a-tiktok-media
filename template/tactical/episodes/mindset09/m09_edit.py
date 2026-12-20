#!/usr/bin/env python3
"""E2A MINDSET EP09 - edit clock of the ONE Nathaniel take (flow TGdRIRSDwa0CgBTHlMMn, TTS node EyIkhu9OfsUfWd86M6Q1,
gen tm0iMx6i64yNxa8YVudk, 67.40 s, 486 cr; voice/words-raw.json = its word timings). AUDIO SYSTEM V2: the take is
continuous and is never cut, padded or stretched: edit = raw + OFF (a fixed lead-in), then a short musical tail."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OFF = 0.3
TAIL = 1.9
RAW = 'm09/nathaniel-m09-raw.mp3'
WORDS = json.load(open(os.path.join(HERE, 'voice', 'words-raw.json')))['words']
VOICE_END = WORDS[-1]['end'] + OFF
DUR = round(VOICE_END + TAIL, 2)
r3 = lambda x: round(x, 3)


def wt(word, nth=1, end=False):
    k = 0
    for w in WORDS:
        if w['text'].strip(".,?:!'").lower() == word.lower():
            k += 1
            if k == nth:
                return r3((w['end'] if end else w['start']) + OFF)
    raise KeyError(f'{word} #{nth}')


def edit_words():
    return [{'text': w['text'], 'start': r3(w['start'] + OFF), 'end': r3(w['end'] + OFF)} for w in WORDS]


if __name__ == '__main__':
    print(DUR, len(WORDS))
    for w in edit_words():
        print(f"{w['start']:6.2f} {w['end']:6.2f}  {w['text']}")
