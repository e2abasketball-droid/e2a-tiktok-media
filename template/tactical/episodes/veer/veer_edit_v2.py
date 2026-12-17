#!/usr/bin/env python3
"""THE VEER ACTION V2 - edit timeline of the ONE definitive Nathaniel take (voice/veer-v2.stt.words.json = real Scribe STT,
gen veKto95zFIlJ3XkYOYZV). The take is never re-spoken, padded or stretched: it is cut into chunks AT its own pauses
(RMS minima <= -84 dBFS) and each chunk sits on the edit with a fixed offset (edit = raw + off). The gaps are editorial beats
(the decision pause, the three going in, the match cut, the playbook-to-reality cut, the real shot), not silence for length."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CHUNKS = [(0.0, 4.065, 0.30),        # hook + title
          (4.065, 11.425, 0.45),     # ball screen + exit + "decision to make."
          (11.425, 16.254, 0.80),    # SWITCH (decision pause 0.35 s before "Switch onto the ball?")
          (16.254, 20.535, 3.20),    # STAY (the three goes in + match cut back to the decision frame)
          (20.535, 27.38, 3.25),     # playbook to reality + real ball screen + veer + "Another screen."
          (27.38, 28.95, 3.55),      # "And a shooting opportunity." (the real pass travels in the gap)
          (28.95, 33.23, 3.95)]      # payoff + close
DUR = 39.4
RAW = 'veer/nathaniel-v2-raw.mp3'
WORDS = [w for w in json.load(open(os.path.join(HERE, 'voice', 'veer-v2.stt.words.json')))['words'] if w.get('type', 'word') == 'word']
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
