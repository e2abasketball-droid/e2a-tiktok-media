#!/usr/bin/env python3
"""THE POINT GUARD (Master Your Position EP01) - edit timeline of the ONE Nathaniel take (flow oV485RhTuz45J3sctrxS, TTS node
N9UCrcc8FzOYUCKemHkK, gen p6ZbNZCevEg3MMHrL3pO, 51.23 s, 451 cr; voice/words-raw.json = its Scribe alignment, 0 cr).
Never re-spoken, padded inside a phrase or stretched: cut AT its own pauses (silencedetect -38 dB, cut at the middle of the
silence between two phrases) and placed with fixed offsets (edit = raw + off): the gaps between phrases are the basketball at
real speed. Raw 46.36-50.45 = the alternative hook line (trial only); raw 50.45-51.23 'Because.' (not used: see ENTREGA)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
# (first word index, last word index, edit start of the chunk's first word) - word indices into WORDS (tags excluded)
PLAN = [  # id, first word, n words, edit time of the first word
    ('hook', 'The', 8, 0.30),
    ('scan', 'Before', 20, 4.55),
    ('push', 'Control', 8, 11.25),
    ('organize', 'When', 5, 16.95),
    ('pnr', 'In', 9, 19.95),
    ('drop', 'If', 8, 23.0),
    ('show', 'If', 8, 26.55),
    ('help', 'If', 9, 30.45),
    ('threat', 'But', 9, 35.0),
    ('skills', 'Master', 14, 40.0),
    ('defense', 'On', 13, 45.35),
    ('lead', 'A', 27, 51.25),
]
DUR = 64.0
RAW = 'pg/nathaniel-pg-raw.mp3'
_ALL = [w for w in json.load(open(os.path.join(HERE, 'voice', 'words-raw.json')))['words'] if w.get('type', 'word') == 'word']
WORDS = [w for w in _ALL if not w['text'].startswith('[') and not w['text'].endswith(']')]
r3 = lambda x: round(x, 3)
SIL = json.load(open(os.path.join(HERE, 'voice', 'silences.json')))


def _cut(t0, t1):
    """the middle of the detected silence between a word end t0 and the next word start t1 (fallback: midpoint)"""
    best = None
    for a, b in SIL:
        if b >= t0 - 0.35 and a <= t1 + 0.12:
            if best is None or (b - a) > (best[1] - best[0]):
                best = (a, b)
    return r3((best[0] + best[1]) / 2) if best else r3((t0 + t1) / 2)


def chunks():
    out, i = [], 0
    for cid, first, n, et in PLAN:
        assert WORDS[i]['text'].strip('.,') == first, (cid, WORDS[i]['text'], first)
        ws = WORDS[i:i + n]
        prev_end = WORDS[i - 1]['end'] if i else 0.0
        a = 0.0 if i == 0 else _cut(prev_end, ws[0]['start'])
        nxt = WORDS[i + n]['start'] if i + n < len(WORDS) else ws[-1]['end'] + 0.3
        b = _cut(ws[-1]['end'], nxt)
        out.append({'id': cid, 'raw': [a, b], 'off': r3(et - ws[0]['start']), 'words': ws, 'text': ' '.join(w['text'] for w in ws)})
        i += n
    return out, WORDS[i:]


CH, TAIL = chunks()
EXTRA = TAIL                      # trial hook line + 'Because.'


def edit_t(t, ref=None):
    r = t if ref is None else ref
    for c in CH:
        if c['raw'][0] - 1e-6 <= r < c['raw'][1] + 1e-6:
            return r3(min(t, c['raw'][1]) + c['off'])
    return None


def wt(word, nth=1, end=False):
    k = 0
    for c in CH:
        for w in c['words']:
            if w['text'].strip('.,?:!').lower() == word.lower():
                k += 1
                if k == nth:
                    return r3(w['end'] + c['off']) if end else r3(w['start'] + c['off'])
    raise KeyError(f'{word} #{nth}')


def edit_words():
    return [{'text': w['text'], 'start': r3(w['start'] + c['off']), 'end': r3(w['end'] + c['off'])} for c in CH for w in c['words']]


if __name__ == '__main__':
    for c in CH:
        e0, e1 = r3(c['raw'][0] + c['off']), r3(c['raw'][1] + c['off'])
        print(f"{c['id']:9s} raw {c['raw'][0]:6.2f}-{c['raw'][1]:6.2f} edit {e0:6.2f}-{e1:6.2f}  first word {c['words'][0]['start'] + c['off']:6.2f} last end {c['words'][-1]['end'] + c['off']:6.2f} | {c['text'][:60]}")
    for a, b in zip(CH, CH[1:]):
        assert a['raw'][1] <= b['raw'][0] + 1e-6 and a['raw'][1] + a['off'] <= b['raw'][0] + b['off'] + 1e-6, (a['id'], b['id'])
    print('tail', ' '.join(w['text'] for w in TAIL), TAIL[0]['start'] if TAIL else None)
