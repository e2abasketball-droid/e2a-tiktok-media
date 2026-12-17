#!/usr/bin/env python3
"""THE X-OUT V2 - edit timeline of the ONE V2 Nathaniel take (flow Fc8R6ifbiOiGtJ2JYq4r, TTS node tf2FCa3nuCHSCo8AuRYm,
gen hBKWYnUNwmBob4TojugT, 43.96 s, 422 cr; voice/words-raw.json = its alignment). Never re-spoken, padded or stretched:
cut AT its own pauses (silencedetect -38 dB >= 70 ms; boundaries at the pause midpoints) and placed with fixed offsets
(edit = raw + off). Raw 37.51-44.0 = the alternative hook lines B / C (internal hook comparison only, not in the master)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CHUNKS = [(0.00, 4.08, 0.13),     # P "You stopped the layup. So why did they get a wide-open three?"  (fail play: help, skip, open three)
          (4.08, 6.48, 0.40),     # C "Because the rotation wasn't finished."    (the wing defender still on the wing)
          (6.48, 8.12, 0.45),     # C "This is the X-Out."                       (top view, the two routes cross)
          (8.12, 11.91, 0.80),    # C "Watch the low man. He leaves the corner to stop the baseline drive."
          (11.91, 14.53, 0.95),   # C "Now the wing defender has two shooters to cover."
          (14.53, 15.54, 1.00),   # P "So what does he do?"
          (15.54, 16.82, 1.10),   # C "Sink early."
          (16.82, 20.55, 1.30),   # C "As soon as the pass leaves the driver's hands, he sprints to the corner."
          (20.55, 22.35, 1.45),   # C "The low man recovers to the wing."
          (22.35, 25.00, 1.75),   # C "Two defenders. Two crossing rotations."   (top view: the X)
          (25.00, 28.26, 2.15),   # C "Don't wait for the catch. Move while the ball is in the air."  (ball-in-the-air replay)
          (28.26, 29.91, 2.50),   # C "Now watch it at game speed."
          (29.91, 32.27, 3.82),   # C "Corner. Wing. Already there."  ("Already there." = the swing catch at real speed)
          (32.27, 34.85, 4.15),   # P "Now you're the driver. The low man steps up."
          (34.85, 37.51, 4.30)]   # P "What's your read? Finish, corner or wing?"
DUR = 43.7
# Trial reel (owner 17 Dec): XOUT2_HOOK=B swaps the opening line for hook B of the SAME take (raw 37.51-41.0, cut before the onset of 'One' at 41.07), same slot.
HOOK = os.environ.get('XOUT2_HOOK', 'A')
if HOOK == 'B':
    CHUNKS = [(37.51, 41.0, 0.13 - 37.51)] + CHUNKS[1:]
RAW = 'xout/nathaniel-xout-v2-raw.mp3'
HOOK_ALT = {'B': (37.51, 41.13), 'C': (41.13, 44.0)}    # "You saved two points. But you just gave up three." / "One of the smartest ...?"
_ALL = [w for w in json.load(open(os.path.join(HERE, 'voice', 'words-raw.json')))['words'] if w.get('type', 'word') == 'word']
TAGS = ((0.0, 0.172), (15.69, 15.9))
WORDS = [w for w in _ALL if not any(a - 1e-6 <= w['start'] and w['end'] <= b + 1e-6 for a, b in TAGS) and (w['start'] < 37.51 if HOOK == 'A' else (4.08 <= w['start'] < 37.51 or 37.51 <= w['start'] < 41.15))]
if HOOK == 'B':
    WORDS = [w for w in WORDS if w['start'] >= 37.51] + [w for w in WORDS if w['start'] < 37.51]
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
    ws = edit_words()
    print(len(ws), 'words')
    for w in ws:
        print(f"{w['start']:6.2f} {w['end']:6.2f}  {w['text']}")
