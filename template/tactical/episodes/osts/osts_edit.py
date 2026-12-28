#!/usr/bin/env python3
"""ONE SCREEN. TWO WAYS TO SCORE. V001 - voice timeline from REAL STT (Scribe on the uploaded take, voice/words-stt.json).
ONE continuous Nathaniel take (flow J8810CZ1tXlez6XMqhaG, gen GqXkS7uDbrOaXfkmf0pk, 21.55 s, 188 cr). Never regenerated.
Cuts ONLY at the midpoint of a real silence of the raw take (RMS < -45 dBFS for >= 0.08 s, 10 ms frames: SIL). Nothing is
time-stretched, nothing padded inside a phrase; each chunk is placed on the beat of the play it describes (owner §7/§8).
The master ends on "How would you guard it?"; the take's last line ("This screen forces a choice.", raw 19.45-21.46) is the
owner's alternative hook and is used ONLY by the trial (OSTS_TRIAL=1)."""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, 'voice', 'words-stt.json')))['words']
SIL = [(0.92, 1.12), (2.20, 2.42), (4.91, 5.15), (6.44, 6.66), (7.88, 8.09), (9.23, 9.48), (10.46, 10.64), (11.48, 11.69),
       (13.45, 13.60), (14.75, 14.97), (16.18, 16.54), (17.26, 17.43), (18.19, 18.43), (19.27, 19.63), (21.41, 21.52)]
mid = lambda i: round((SIL[i][0] + SIL[i][1]) / 2, 3)
# (raw_from, raw_to, edit_at, name)
CH = [
    (0.00, mid(1), 0.00, 'hook'),          # One screen. Two ways to score.
    (mid(1), mid(2), 2.45, 'pass_cut'),    # Three passes to two and cuts to the weak side.
    (mid(2), mid(3), 5.20, 'lift'),        # One lifts to receive.
    (mid(3), mid(4), 6.74, 'screen'),      # Four screens for three.
    (mid(4), mid(5), 8.20, 'finds'),       # One finds three.
    (mid(5), mid(6), 9.60, 'if_open'),     # If three gets open,
    (mid(6), mid(7), 10.82, 'shoot'),      # catch and shoot.
    (mid(7), mid(8), 12.85, 'commit'),     # But if both defenders commit to three,
    (mid(8), mid(9), 14.83, 'cuts'),       # four cuts to the rim.
    (mid(9), mid(10), 16.20, 'extra'),     # Make the extra pass.
    (mid(10), mid(13), 18.25, 'recap'),    # One action, two reads. How would you guard it?
]
DUR = 23.3
TRIAL = os.environ.get('OSTS_TRIAL') == '1'
if TRIAL:   # trial reel: the alternative hook line of the SAME take replaces the hook chunk; the rest is identical
    CH[0] = (mid(13), 21.52, 0.10, 'hook-alt')    # This screen forces a choice.


def edit_t(raw):
    for a, b, at, _ in CH:
        if a - 1e-6 <= raw <= b + 1e-6:
            return round(at + raw - a, 3)
    return None


def check():
    """every used word inside one chunk with >= 60 ms margins; chunks do not overlap on the timeline"""
    used = WORDS if TRIAL else WORDS[:-5]
    for w in (used[6:] if TRIAL else used):
        ch = [c for c in CH if c[0] + 0.06 <= w['start'] and w['end'] <= c[1] - 0.06]
        assert len(ch) == 1, ('word not safely inside one chunk', w)
    srt = sorted(CH, key=lambda c: c[2])
    for (a, b, at, n), (a2, b2, at2, n2) in zip(srt, srt[1:]):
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
    os.makedirs('/tmp/os', exist_ok=True)
    json.dump({'words': ew}, open('/tmp/os/edit-words%s.json' % ('-trial' if TRIAL else ''), 'w'), indent=0)
    if TRIAL:   # the trial has a 1.2 s cold open in front of the voice (_gen-osts-cinematic.py COLD)
        json.dump({'words': [dict(w, start=round(w['start'] + 1.2, 3), end=round(w['end'] + 1.2, 3)) for w in ew]}, open('/tmp/os/edit-words-trial-shift.json', 'w'), indent=0)
    for a, b, at, n in CH:
        print(f'{n:9s} raw {a:6.3f}-{b:6.3f} -> edit {at:6.2f}-{at + b - a:6.2f}')
    for w in ew:
        print(f"  {w['start']:6.2f}-{w['end']:6.2f} {w['text']}")
