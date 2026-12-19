#!/usr/bin/env python3
"""THE POINT GUARD V002 - voice timeline (ONE Nathaniel take, flow fASEstEZcPmutvaVOPdp, gen hhzBX7E5zWzqrkup7YZH, 32.32 s).
The take is continuous and is NEVER regenerated. The edit places sentence groups of that take on the owner's V002
structure (hook 0-3.5 / scan / push+organize / three PnR reads of 3-4.5 s each / skills / defense / payoff / CTA): every cut
is inside a natural pause of the take (silencedetect -40 dB), no phoneme is spliced, nothing is time-stretched. The gaps
between sections are editorial room for the reads (owner: 3-4.5 s per read), all under 2 s; the music carries them.
The master ends on "better." (raw 29.87). The alternative first line ("The best point guards see what you don't.", raw
29.88-32.32) is only for an internal hook test."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, 'voice', 'words-raw.json')))['words']
WORDS = [w for w in WORDS if w['type'] == 'word' and not w['text'].startswith('[') and not w['text'].endswith(']')]

# (raw_from, raw_to, edit_at, name): cuts in the take's pauses
CH = [
    (0.00, 4.28, 0.15, 'hook'),          # Everyone sees the ball. Great point guards see the next play.
    (4.28, 7.95, 4.45, 'scan'),          # Scan the floor: the help, the spacing, the clock.
    (7.95, 9.30, 8.30, 'push'),          # Numbers? Push.
    (9.30, 11.31, 10.30, 'organize'),    # No advantage? Organize.
    (11.31, 14.51, 12.50, 'read1'),      # Off a ball screen: big drops? Attack the space.
    (14.51, 16.66, 16.55, 'read2'),      # Big steps up? Find the roller.
    (16.66, 18.84, 20.40, 'read3'),      # Help commits? Find the shooter.
    (18.84, 22.64, 24.30, 'skills'),     # Be a threat. Both hands. Change pace. Pull up.
    (22.64, 25.74, 28.40, 'defense'),    # On defense, contain the ball and communicate.
    (25.74, 29.87, 32.00, 'payoff'),     # Your job isn't just to get assists. It's to make everyone better.
]
ALT = (29.88, 32.32)
DUR = 37.50


def edit_t(raw):
    for a, b, at, _ in CH:
        if a - 1e-6 <= raw <= b + 1e-6:
            return round(at + raw - a, 3)
    return None


def edit_words():
    out = []
    for w in WORDS:
        s = edit_t(w['start'])
        e = edit_t(w['end'])
        if s is None or e is None:
            continue
        out.append({'text': w['text'], 'start': s, 'end': e})
    return out


def wt(word, nth=1, end=False):
    """edit time of the nth occurrence of a word (punctuation ignored)"""
    k = 0
    for w in edit_words():
        if w['text'].strip('.,:?!').lower() == word.lower():
            k += 1
            if k == nth:
                return w['end'] if end else w['start']
    raise KeyError(word)


if __name__ == '__main__':
    for a, b, at, n in CH:
        print(f'{n:9s} raw {a:6.2f}-{b:6.2f}  edit {at:6.2f}-{at + b - a:6.2f}')
    json.dump(edit_words(), open('/tmp/pg2/edit-words.json', 'w'), indent=0)
    print(len(edit_words()), 'words; last', edit_words()[-1])
