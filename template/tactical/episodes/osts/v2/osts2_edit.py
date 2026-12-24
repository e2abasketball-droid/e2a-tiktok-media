#!/usr/bin/env python3
"""ONE SCREEN. TWO WAYS TO SCORE. V002 - voice timeline of take A from REAL STT (Scribe on the uploaded take,
voice/words-stt-A.json, gen NkoDY0PseJXIsRE0QGzR, transcript identical to the owner script V002 §4).
ONE continuous Nathaniel take A (flow J8810CZ1tXlez6XMqhaG, gen GbzQoPMoo3FahSanXC2R, 26.24 s, 278 cr; chosen among A/B/C,
see voice/voice-candidates-v2.json). Never regenerated, never time-stretched.
Cuts ONLY at the midpoint of a real silence of the raw take (16 kHz RMS < -45 dBFS for >= 0.08 s: SIL). Each phrase is placed
on the beat of the play it describes (owner V002 §5/§7). The only gaps added between phrases are editorial (documented in GAPS):
the brief's pauses (after "late...", the both-commit suspension, the recap match cut)."""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, 'voice', 'words-stt-A.json')))['words']
SIL = [(0.00, 0.09), (0.99, 1.33), (2.54, 3.03), (3.69, 4.17), (4.99, 5.57), (6.83, 6.96), (8.33, 8.57), (9.96, 10.26),
       (11.19, 11.51), (12.55, 12.68), (13.87, 14.16), (14.99, 15.36), (16.59, 16.83), (17.76, 18.04), (18.39, 18.58),
       (20.17, 20.46), (21.37, 21.60), (22.84, 23.10), (23.89, 24.10), (24.80, 25.14), (26.05, 26.23)]
mid = lambda a, b: round((a + b) / 2, 3)
S = {k: mid(*SIL[i]) for k, i in (('hook', 2), ('key', 4), ('side', 6), ('recv', 7), ('four', 8), ('free3', 10), ('him', 11),
                                    ('late', 12), ('shot', 13), ('jump', 15), ('free4', 16), ('pass', 17), ('action', 18),
                                    ('read', 19))}
# (raw_from, raw_to, edit_at, name)
CH = [
    (0.00, S['hook'], 0.00, 'hook'),          # One screen. Two ways to score.
    (S['hook'], S['key'], 3.25, 'key'),       # But the key... isn't the ball.
    (S['key'], S['side'], 6.10, 'setup'),     # Three passes to two, then cuts to the weak side.
    (S['side'], S['recv'], 9.31, 'lift'),     # One lifts to receive.
    (S['recv'], S['four'], 11.10, 'watch'),   # Now watch four.
    (S['four'], S['free3'], 13.00, 'screen'), # He sets the screen, and three breaks free.
    (S['free3'], S['him'], 15.70, 'finds'),   # One finds him.
    (S['him'], S['late'], 17.00, 'late'),     # If the defender is late,
    (S['late'], S['shot'], 18.65, 'yshot'),   # that's your shot.
    (S['shot'], S['jump'], 21.65, 'whatif'),  # But what if both defenders jump to three?
    (S['jump'], S['free4'], 24.12, 'free'),   # Four is free.
    (S['free4'], S['pass'], 25.30, 'extra'),  # Make the extra pass.
    (S['pass'], S['action'], 28.85, 'same'),  # Same action,
    (S['action'], S['read'], 31.25, 'diff'),  # different read.
    (S['read'], 26.24, 33.05, 'how'),         # How would you guard it?
]
DUR = 37.0
TRIAL = os.environ.get('OSTS2_TRIAL') == '1'
if TRIAL:   # TRIAL REEL (owner rule 20 Dec "mucho mas distintos"): same take A, different ORDER - read 02 question as the hook,
    # its payoff, then "One screen. Two ways to score.", setup, read 01, recap on other shots (_gen-osts2-trial.py)
    AT = {'whatif': 0.15, 'free': 2.62, 'extra': 3.80, 'hook': 7.35, 'key': 10.60, 'setup': 13.45, 'lift': 16.66, 'watch': 18.45,
          'screen': 20.35, 'finds': 23.05, 'late': 24.35, 'yshot': 26.00, 'same': 28.85, 'diff': 31.25, 'how': 33.05}
    CH = [(a, b, AT[n], n) for a, b, _, n in CH]
    DUR = 36.2
GAPS = 'see check(): every gap between consecutive phrases (word end -> next word start) is printed with --gaps'


def edit_t(raw):
    for a, b, at, _ in CH:
        if a - 1e-6 <= raw <= b + 1e-6:
            return round(at + raw - a, 3)
    return None


def check():
    """every word inside one chunk with >= 50 ms margins; chunks do not overlap on the timeline"""
    for w in WORDS:
        ch = [c for c in CH if c[0] + 0.05 <= w['start'] and w['end'] <= c[1] - 0.05]
        assert len(ch) == 1, ('word not safely inside one chunk', w)
    srt = sorted(CH, key=lambda c: c[2])
    for (a, b, at, n), (a2, b2, at2, n2) in zip(srt, srt[1:]):
        assert at + (b - a) <= at2 + 1e-6, ('overlap', n, n2, at + b - a, at2)
    assert CH[-1][2] + CH[-1][1] - CH[-1][0] <= DUR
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
        if w['text'].strip('.,:;?!').lower().replace('’', "'") == word.lower():
            k += 1
            if k == nth:
                return w['end'] if end else w['start']
    raise KeyError(word)


if __name__ == '__main__':
    import sys
    check()
    ew = edit_words()
    json.dump({'words': ew}, open('/tmp/os2/edit-words%s.json' % ('-trial' if TRIAL else ''), 'w'), indent=0)
    for a, b, at, n in CH:
        print(f'{n:7s} raw {a:6.3f}-{b:6.3f} -> edit {at:6.2f}-{at + b - a:6.2f}')
    if '--gaps' in sys.argv:
        for w0, w1 in zip(ew, ew[1:]):
            g = w1['start'] - w0['end']
            raw = [x for x in WORDS if x['text'] == w1['text']]
            print(f"  {w0['end']:6.2f} -> {w1['start']:6.2f}  gap {g:4.2f}  {w0['text']} | {w1['text']}")
