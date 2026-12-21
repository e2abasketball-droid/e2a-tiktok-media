"""Look up master narration (props `words`) to ground lesson/rule items: returns master time + the quoted sentence.
Uses /tmp/learnreg/props_latest (current versions, written by the inventory agent) when present, else props_cur (19 Dec)."""
import os
import re

from . import lib
from .textsim import tokens

_W = {}


def words(ep):
    n = ep.split('-')[1]
    if ep not in _W:
        _W[ep] = (None, None)
        for d in lib.PROPS_DIRS:
            p = os.path.join(d, n + '.json')
            if os.path.exists(p):
                e = lib.jload(p)
                e = e.get('episode', e)
                if e.get('words'):
                    _W[ep] = (e['words'], os.path.basename(d))
                    break
    return _W[ep]


def find_phrase(ep, phrase):
    """exact (normalised) phrase search -> (t_start, snippet, props_set) or None"""
    w, src = words(ep)
    if not w:
        return None
    norm = [re.sub(r'[^a-z0-9]', '', x['text'].lower()) for x in w]
    target = [re.sub(r'[^a-z0-9]', '', x.lower()) for x in phrase.split()]
    target = [t for t in target if t]
    for i in range(len(norm) - len(target) + 1):
        if norm[i:i + len(target)] == target:
            a, b = max(0, i - 6), min(len(w), i + len(target) + 10)
            return w[i]['start'], ' '.join(x['text'] for x in w[a:b]), src
    return None


def best_window(ep, text, win_s=14.0, min_cov=0.55, min_run=4):
    """fuzzy grounding: the window of narration that covers most content tokens of `text`, plus the longest exact run of
    consecutive tokens. Returns dict or None when below thresholds."""
    w, src = words(ep)
    if not w:
        return None
    want = tokens(text)
    if len(want) < 4:
        return None
    toks = [(tokens(x['text']) or [''])[0] for x in w]
    best = None
    j = 0
    for i in range(len(w)):
        while j < len(w) and w[j]['start'] - w[i]['start'] <= win_s:
            j += 1
        bag = set(toks[i:j])
        cov = sum(1 for t in set(want) if t in bag) / len(set(want))
        if best is None or cov > best[0]:
            best = (cov, i, j)
    cov, i, j = best
    # longest run of the item's token sequence found contiguously (ignoring stopwords) in the narration window
    seq = [t for t in toks[i:j] if t]
    run = 0
    for a in range(len(want)):
        for b in range(len(seq)):
            k = 0
            while a + k < len(want) and b + k < len(seq) and want[a + k] == seq[b + k]:
                k += 1
            run = max(run, k)
    if cov < min_cov or run < min_run:
        return None
    return {'t': w[i]['start'], 'coverage': round(cov, 2), 'run': run, 'props': src,
            'quote': ' '.join(x['text'] for x in w[i:j])[:260]}
