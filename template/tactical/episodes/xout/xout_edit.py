#!/usr/bin/env python3
"""THE X-OUT - edit timeline of the ONE Nathaniel take (voice/stt-words-raw.json = Scribe alignment of the take,
flow Qw5ELbx2H7HrK9KwIBdX, gen f83FY2h5EyAEHq5bdaoH, 48.1 s, 453 cr). The take is never re-spoken, padded or stretched: it
is cut into chunks AT its own pauses (>= 0.2 s below -35 dB) and each chunk sits on the edit with a fixed offset
(edit = raw + off). The gaps are editorial beats (the corner three going in, the title, the decision, the full-speed
replay), not silence added for length. Direction tags in the alignment are not spoken (0.1 s at 0.0 and 11.2 s)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CHUNKS = [(0.00, 1.295, 0.60),    # "I stopped the layup!"           (over the trap: the low man walls the drive)
          (1.295, 3.355, 3.00),    # "So how is that corner three on me?"  (after the swish)
          (3.355, 6.755, 3.30),    # "Nobody's blaming you. Look at your teammate on the wing."
          (6.755, 9.235, 3.45),    # "Hold on, he's supposed to leave his man?"
          (9.235, 11.0, 3.60),   # "Yep. That's the X-out."
          (11.0, 13.745, 4.90),  # "Rewind. You start on the corner shooter."   (title beat before)
          (13.745, 18.115, 4.90),  # "The drive gets past us on the baseline, so you slide over and stop the ball."
          (18.115, 22.175, 4.90),  # "Now your wing defender is guarding two shooters. So where does he stand?"
          (22.175, 23.445, 5.25),  # "Right in the middle of them?"  (decision beat)
          (23.445, 27.14, 5.30),  # "Exactly. He sinks while the driver still has the ball."
          (27.14, 30.275, 5.30),  # "The second that pass is thrown, he flies to the corner."
          (30.275, 31.565, 5.30),  # "And I pick up his man?"
          (31.565, 34.285, 5.30),  # "You got it. Call it out and sprint to the wing."
          (34.285, 38.335, 5.30),  # "Don't wait for the catch. Move while the ball is in the air. See the X?"
          (38.335, 39.76, 5.75),  # "Now at game speed."
          (39.76, 40.42, 7.45),  # "Corner."   (X3 lands on the corner)
          (40.42, 41.005, 7.70),  # "Wing."     (X4 lands on the wing)
          (41.005, 41.94, 8.00),  # "Already there." (swing catch)
          (41.94, 46.08, 8.25),  # "Now flip it. You're the driver, and the low man steps up. What's your read?"
          (46.08, 48.20, 8.55)]  # "Comment A, B or C."
DUR = 59.0
RAW = 'xout/nathaniel-xout-raw.mp3'
_ALL = [w for w in json.load(open(os.path.join(HERE, 'voice', 'stt-words-raw.json')))['words'] if w.get('type', 'word') == 'word']
TAGS = ((0.0, 0.09), (11.2, 11.38))      # the two direction tags (aligned, not spoken)
WORDS = [w for w in _ALL if not any(a - 1e-6 <= w['start'] and w['end'] <= b + 1e-6 for a, b in TAGS)]
r3 = lambda x: round(x, 3)


def chunk_of(t):
    for a, b, off in CHUNKS:
        if a - 1e-6 <= t < b - 1e-6 or (b == CHUNKS[-1][1] and a <= t <= b + 1e-6):
            return a, b, off
    return None


def edit_t(t, ref=None):
    """edit time of raw time t; ref = the raw time whose chunk decides (word ends: the word's own start, because the
    alignment pads word ends ~0.15 s past the audio and the chunk cut sits in the real (RMS) pause)"""
    c = chunk_of(t if ref is None else ref)
    if c is None:
        return None
    a, b, off = c
    return r3(min(t, b) + off)


def wt(word, nth=1, end=False):
    """edit time of the nth occurrence of a word (punctuation and case ignored)"""
    k = 0
    for w in WORDS:
        if w['text'].strip('.,?:!').lower() == word.lower():
            k += 1
            if k == nth:
                v = edit_t(w['end'], w['start']) if end else edit_t(w['start'])
                if v is None:
                    raise KeyError(f'{word} #{nth} not in the edit')
                return v
    raise KeyError(word)


def edit_words():
    return [{'text': w['text'], 'start': edit_t(w['start']), 'end': edit_t(w['end'], w['start'])} for w in WORDS
            if edit_t(w['start']) is not None]


if __name__ == '__main__':
    ws = edit_words()
    assert len(ws) == len(WORDS), (len(ws), len(WORDS))
    print(len(WORDS), 'words')
    for w in ws:
        print(f"{w['start']:6.2f} {w['end']:6.2f}  {w['text']}")
