#!/usr/bin/env python3
"""THE TWIRL ACTION - edit timeline of the ONE Nathaniel take (voice/stt-words-raw.json = real Scribe STT of the take,
gen B9FXIw5GbOq5T263jWdw). The take is never re-spoken, padded or stretched: it is cut into chunks AT its own pauses and
each chunk sits on the edit with a fixed offset (edit = raw + off). The gaps are editorial beats (the curl, the decision,
the three going in, the match cut, the playbook-to-reality cut), not silence added for length.

MODE 'master' (INTERNAL PREVIEW with the real NBA section) and MODE 'public' (3D only: the chunk "Now watch it happen in a
real NBA game." is left out and "One player cuts inside..." plays over a 3D replay instead)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
# raw chunk boundaries sit in the pauses of the take (STT gaps >= 0.2 s)
CHUNKS_MASTER = [(0.0, 1.93, 0.25),      # "Everyone watches the shooter."
                 (1.93, 3.42, 0.45),     # "That's the mistake."  (the curl happens in the gap before it)
                 (3.42, 11.54, 0.65),    # title + "It starts like a regular stagger screen... curls toward the basket."
                 (11.54, 13.38, 0.85),   # "Watch the first screener's defender."
                 (13.38, 19.02, 1.25),   # HELP read (decision beat before "If he helps inside")
                 (19.02, 21.82, 2.45),   # STAY read (the three goes in + match cut back to the decision frame)
                 (21.82, 24.30, 2.85),   # "Now watch it happen in a real NBA game."
                 (24.30, 28.90, 2.95),   # real section: "One player cuts inside. The other uses the second screen..."
                 (28.90, 32.94, 3.35),   # "Two screens. Two threats. The real weapon is deception."
                 (32.94, 35.00, 3.55)]   # "Watch it one more time from above."
CHUNKS_PUBLIC = [c for c in CHUNKS_MASTER[:6]] + [(24.30, 28.90, 0.95), (28.90, 32.94, 1.35), (32.94, 35.00, 1.55)]
DUR = {'master': 42.6, 'public': 40.6}
RAW = 'twirl/nathaniel-twirl-raw.mp3'
WORDS = [w for w in json.load(open(os.path.join(HERE, 'voice', 'stt-words-raw.json')))['words'] if w.get('type', 'word') == 'word']
r3 = lambda x: round(x, 3)
MODE = os.environ.get('TWIRL_MODE', 'master')


def chunks(mode=None):
    return CHUNKS_PUBLIC if (mode or MODE) == 'public' else CHUNKS_MASTER


def edit_t(t, mode=None):
    for a, b, off in chunks(mode):
        if a - 1e-6 <= t <= b + 1e-6:
            return r3(t + off)
    return None


def wt(word, nth=1, end=False, mode=None):
    """edit time of the nth occurrence of a word (punctuation and case ignored)"""
    k = 0
    for w in WORDS:
        if w['text'].strip('.,?:').lower() == word.lower():
            k += 1
            if k == nth:
                v = edit_t(w['end'] if end else w['start'], mode)
                if v is None:
                    raise KeyError(f'{word} #{nth} not in the {mode or MODE} edit')
                return v
    raise KeyError(word)


def edit_words(mode=None):
    out = []
    for w in WORDS:
        s, e = edit_t(w['start'], mode), edit_t(w['end'], mode)
        if s is not None and e is not None:
            out.append({'text': w['text'], 'start': s, 'end': e})
    return out


if __name__ == '__main__':
    import sys
    m = sys.argv[1] if len(sys.argv) > 1 else MODE
    for w in edit_words(m):
        print(f"{w['start']:6.2f} {w['end']:6.2f}  {w['text']}")
