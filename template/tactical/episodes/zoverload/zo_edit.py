#!/usr/bin/env python3
"""ZONE OVERLOAD V001 - voice timeline from REAL STT (Scribe on the uploaded take, voice/words-stt.json, gen MXY21ymnA9DWakeGV0XU =
owner script §9 exact + hook B + hook C).
ONE continuous Nathaniel take (flow lhsy4LByT0cQa4Mh9hG3, TTS gen hVAwfF1Wf4F8kO2eGPSf, 41.2 s, 347 cr). Never regenerated,
never time-stretched, never padded inside a phrase. Cuts ONLY at the midpoint of a real silence of the raw take (48 kHz RMS
< -45 dBFS >= 0.08 s: SIL). Editorial pauses only where the picture teaches: the double pin lands, the intrigue beat, the pass,
the WIDE OPEN freeze + finish, the second read, the before/after comparison; a short tail that loops into frame 0.
HOOK (env ZO_HOOK=A|B|C): A = owner hook (master); B / C = the alternative hooks of the same take (owner §18) put at the head,
the body keeps the same picture: the body is shifted by the hook-length difference in the cinematic layer (same plates)."""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, 'voice', 'words-stt.json')))['words']
WORDS = [w for w in WORDS if w.get('type', 'word') == 'word']
SIL = [(2.54, 2.75), (4.6, 5.09), (5.57, 5.73), (8.02, 8.1), (9.17, 9.58), (9.82, 9.96), (11.09, 11.46), (13.06, 13.25),
       (15.95, 16.43), (17.43, 17.75), (20.74, 21.12), (21.66, 21.94), (23.26, 23.72), (24.85, 24.93), (25.23, 25.43),
       (26.94, 27.42), (27.76, 27.85), (28.96, 29.13), (30.03, 30.29), (31.45, 31.54), (32.56, 33.01), (33.94, 34.12),
       (35.11, 35.29), (36.77, 37.14), (39.3, 39.47)]
mid = lambda a, b: round((a + b) / 2, 3)
RAW_END = 41.25
# chunk boundaries (raw): hook | first | now | as | detail | weak | result | if | dont | follow || hookB | hookC
B = [mid(*SIL[i]) for i in (1, 4, 6, 8, 9, 10, 12, 15, 18, 20, 23)]
NAMES = ['hook', 'first', 'now', 'as', 'detail', 'weak', 'result', 'if', 'dont', 'follow', 'hookB', 'hookC']
bounds = [0.0] + B + [RAW_END]
RAWCH = {n: (bounds[i], bounds[i + 1]) for i, n in enumerate(NAMES)}
HOOK = os.environ.get('ZO_HOOK', 'A').upper()
HOOK_CH = {'A': 'hook', 'B': 'hookB', 'C': 'hookC'}[HOOK]
# the master (hook A) timeline; edit time of each body chunk
BODY_AT = {'first': 5.25, 'now': 9.78, 'as': 11.68, 'detail': 17.6, 'weak': 19.3, 'result': 23.2, 'if': 27.3, 'dont': 31.8,
           'follow': 34.78}
DUR_A = 38.6
HOOK_A_LEN = 5.25                      # hook A chunk (4.845 s) + 0.405 s of picture before "First"
LEAD = {'hook': 0.0, 'hookB': -0.18, 'hookC': -0.12}   # B/C: trim the silence before the first word (start on the voice)


def hook_len(h=None):
    h = h or HOOK_CH
    a, b = RAWCH[h]
    return round(b - a + LEAD[h] + 0.405, 3) if h != 'hook' else HOOK_A_LEN


SHIFT = round(hook_len() - HOOK_A_LEN, 3)      # body shift of the B / C variants (negative = shorter hook)
DUR = round(DUR_A + SHIFT, 3)
CH = [(RAWCH[HOOK_CH][0] - LEAD[HOOK_CH], RAWCH[HOOK_CH][1], 0.0, HOOK_CH)] + \
     [(RAWCH[n][0], RAWCH[n][1], round(BODY_AT[n] + SHIFT, 3), n) for n in BODY_AT]


def edit_t(raw):
    for a, b, at, _ in CH:
        if a - 1e-6 <= raw <= b + 1e-6:
            return round(at + raw - a, 3)
    return None


def check():
    for a, b, at, n in CH:
        ws = [w for w in WORDS if a <= w['start'] < b]
        for w in ws:
            assert w['end'] <= b - 0.03, ('word cut at a chunk end', n, w)
    srt = sorted(CH, key=lambda c: c[2])
    for (a, b, at, n), (a2, b2, at2, n2) in zip(srt, srt[1:]):
        assert at + (b - a) <= at2 + 1e-6, ('overlap', n, n2, at + b - a, at2)
    assert CH[-1][2] + CH[-1][1] - CH[-1][0] <= DUR
    return True


def edit_words():
    out = []
    for a, b, at, n in CH:
        for w in WORDS:
            if a - 1e-6 <= w['start'] and w['end'] <= b + 1e-6:
                out.append({'text': w['text'], 'start': round(at + w['start'] - a, 3), 'end': round(at + w['end'] - a, 3)})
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
    check()
    ew = edit_words()
    os.makedirs('/tmp/zo', exist_ok=True)
    json.dump({'words': ew}, open('/tmp/zo/edit-words-%s.json' % HOOK, 'w'), indent=0)
    print('hook', HOOK, 'shift', SHIFT, 'dur', DUR)
    for a, b, at, n in CH:
        print(f'{n:7s} raw {a:6.3f}-{b:6.3f} -> edit {at:6.2f}-{at + b - a:6.2f}')
    for w0, w1 in zip(ew, ew[1:]):
        g = w1['start'] - w0['end']
        if g > 0.6:
            print(f"  {w0['end']:6.2f} -> {w1['start']:6.2f}  gap {g:4.2f}  {w0['text']} | {w1['text']}")
