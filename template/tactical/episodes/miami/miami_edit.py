#!/usr/bin/env python3
"""MIAMI ACTION - edit timeline of the ONE Nathaniel take (flow ynBq6F9br3X1vlOdQwWu, TTS node 3bRJNGPT8MpwyUgZ7ynu,
gen Wtcr48iRWtiefi8wmNtK, 30.43 s, 270 cr; voice/words-raw.json = its alignment). Never re-spoken, padded inside a phrase or
stretched: cut AT its own pauses (silencedetect -38 dB >= 70 ms; boundaries at the pause midpoints) and placed with fixed
offsets (edit = raw + off): the gaps between phrases are the action at real speed (each read needs its finish on screen).
Raw 27.08-30.43 = the alternative hook line "One handoff. One ball screen. Three ways to score." (trial version only)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CHUNKS = [(0.00, 3.60, 0.25),     # HOOK "Make the defense fight through two screens before they can even recover."
          (3.60, 5.64, 0.55),     # "This is Miami Action."
          (5.64, 8.90, 0.75),     # "A dribble handoff, immediately followed by a ball screen."
          (8.90, 11.08, 1.05),    # "The first action creates the advantage."
          (11.08, 13.25, 1.35),   # "The second makes it even bigger."
          (13.25, 15.46, 1.75),   # READ 1 "Defense trailing? Attack the rim."
          (15.46, 17.49, 3.30),   # READ 2 "The big steps up? Hit the roller."
          (17.49, 20.29, 5.10),   # READ 3 "Help comes from the corner? Find the open shooter."
          (20.29, 23.39, 6.90),   # "Two actions. Three ways to punish the defense."
          (23.39, 26.90, 7.10)]   # "How would you guard it? Follow for more European basketball."
DUR = 35.2
RAW = 'miami/nathaniel-miami-raw.mp3'
HOOK_ALT = (26.90, 30.43)         # "One handoff. One ball screen. Three ways to score." (trial opening)
_ALL = [w for w in json.load(open(os.path.join(HERE, 'voice', 'words-raw.json')))['words'] if w.get('type', 'word') == 'word']
WORDS = [w for w in _ALL if not w['text'].startswith('[') and not w['text'].endswith(']') and w['start'] < 26.9]
ALT_WORDS = [w for w in _ALL if w['start'] >= 27.0]
r3 = lambda x: round(x, 3)


def chunk_of(t):
    for a, b, off in CHUNKS:
        if a - 1e-6 <= t < b - 1e-6 or (b == CHUNKS[-1][1] and a <= t <= b + 1e-6):
            return a, b, off
    return None


def edit_t(t, ref=None):
    c = chunk_of(t if ref is None else ref)
    if c is None:
        return None
    a, b, off = c
    return r3(min(t, b) + off)


def wt(word, nth=1, end=False):
    k = 0
    for w in WORDS:
        if w['text'].strip('.,?:!').lower() == word.lower():
            k += 1
            if k == nth:
                return edit_t(w['end'], w['start']) if end else edit_t(w['start'])
    raise KeyError(f'{word} #{nth}')


def edit_words():
    return [{'text': w['text'], 'start': edit_t(w['start']), 'end': edit_t(w['end'], w['start'])} for w in WORDS]


if __name__ == '__main__':
    for w in edit_words():
        print(f"{w['start']:6.2f} {w['end']:6.2f}  {w['text']}")
