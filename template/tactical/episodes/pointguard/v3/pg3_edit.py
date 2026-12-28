#!/usr/bin/env python3
"""THE POINT GUARD V003 - voice timeline from REAL STT (owner V003 P0 audio repair).
V002 cut its sentence groups at times taken from the TTS ALIGNMENT, which runs up to 0.3 s late against the audio: the
scan/push cut at raw 7.95 s fell inside "Numbers?" (real word 7.90-8.30) and the edit opened a 0.18 s gap in the word
(V002 8.07-8.30 s). V003 cuts ONLY at the midpoint of a real silence of the raw take (waveform < -45 dBFS for >= 0.2 s,
`SIL`), checked against Scribe words of the actual file (voice/words-stt.json). Each chunk keeps >= 80 ms of silence on
both sides of its words; nothing is time-stretched; the take is the V002 take (never regenerated)."""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, 'voice', 'words-stt.json')))['words']
# real silences of the raw take (start, end), waveform -45 dBFS, 10 ms frames (see QC)
SIL = [(3.97, 4.32), (7.53, 7.85), (8.36, 8.59), (9.01, 9.26), (10.97, 11.32), (14.28, 14.53), (16.34, 16.65), (18.52, 18.84),
       (22.26, 22.64), (25.43, 25.75), (29.57, 29.88)]
mid = lambda i: round((SIL[i][0] + SIL[i][1]) / 2, 3)
# (raw_from, raw_to, edit_at, name)
CH = [
    (0.00, mid(0), 0.05, 'hook'),          # Everyone sees the ball. Great point guards see the next play.
    (mid(0), mid(1), 4.25, 'scan'),        # Scan the floor: the help, the spacing, the clock.
    (mid(1), mid(3), 8.05, 'push'),        # Numbers? Push.
    (mid(3), mid(4), 9.75, 'organize'),    # No advantage? Organize.
    (mid(4), mid(5), 12.15, 'read1'),      # Off a ball screen: big drops? Attack the space.
    (mid(5), mid(6), 16.05, 'read2'),      # Big steps up? Find the roller.
    (mid(6), mid(7), 19.75, 'read3'),      # Help commits? Find the shooter.
    (mid(7), mid(8), 23.45, 'skills'),     # Be a threat. Both hands. Change pace. Pull up.
    (mid(8), mid(9), 27.75, 'defense'),    # On defense, contain the ball and communicate.
    (mid(9), mid(10), 31.45, 'payoff'),    # Your job isn't just to get assists. It's to make everyone better.
]
DUR = 37.0
TRIAL = os.environ.get('PG3_TRIAL') == '1'
if TRIAL:   # trial reel: the alternative hook line of the SAME take (raw 29.9-32.1) replaces the hook chunk; the rest is identical
    CH[0] = (mid(10), 32.32, 0.40, 'hook-alt')    # The best point guards see what you don't.


def edit_t(raw):
    for a, b, at, _ in CH:
        if a - 1e-6 <= raw <= b + 1e-6:
            return round(at + raw - a, 3)
    return None


def check():
    """every word inside one chunk with >= 80 ms margins; chunks do not overlap on the timeline"""
    for w in WORDS[:-8]:  # the alternative hook line (raw 29.9-32.1) is not used
        ch = [c for c in CH if c[0] + 0.08 <= w['start'] and w['end'] <= c[1] - 0.08]
        assert len(ch) == 1, ('word not safely inside one chunk', w)
    for (a, b, at, n), (a2, b2, at2, n2) in zip(CH, CH[1:]):
        assert at + (b - a) <= at2 - 0.02, ('overlap', n, n2)
    return True


def edit_words():
    out = []
    for w in WORDS:
        s, e = edit_t(w['start']), edit_t(w['end'])
        if s is not None and e is not None:
            out.append({'text': w['text'], 'start': s, 'end': e})
    return sorted(out, key=lambda w: w['start'])


def wt(word, nth=1, end=False):
    k = 0
    for w in edit_words():
        if w['text'].strip('.,:;?!').lower() == word.lower():
            k += 1
            if k == nth:
                return w['end'] if end else w['start']
    raise KeyError(word)


if __name__ == '__main__':
    check()
    ew = edit_words()
    json.dump({'words': ew}, open('/tmp/pg3/edit-words.json', 'w'), indent=0)
    for a, b, at, n in CH:
        print(f'{n:9s} raw {a:6.3f}-{b:6.3f} -> edit {at:6.2f}-{at + b - a:6.2f}')
    print('last word', ew[-1])
