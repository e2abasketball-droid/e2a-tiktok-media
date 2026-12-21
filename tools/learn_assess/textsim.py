"""Near-duplicate detection for assessment items (stdlib only).

Two items are near-duplicates when they ask the same thing with reworded stems. We compare a normalised
"signature" text = stem + context + the correct option(s), using two measures:
  * cosine similarity of content-word bags (light stemming, stopwords removed)
  * Jaccard similarity of word 2-shingles (catches reordered but copied phrasing)
plus a structural rule: same play + same freeze time (+-0.35 s) + same question type = duplicate.
Thresholds are calibrated by tests/test_textsim.py on real reworded pairs from the E2A sources.
"""
import functools
import math
import re
from collections import Counter

STOP = set('''a an the and or but if then so of to in on at by for with from into onto over under up down out off
is are was were be been being do does did has have had it its this that these those there here he him his she her they
them their you your we our i me my what which who whom whose when where why how than as not no yes can could should would
will just only very more most less one two three right now best read'''.split())
SYN = {'defence': 'defense', 'defender': 'defender', 'centre': 'center', 'o1': 'o1'}
CUT_COS = 0.82          # signature cosine above this = near-duplicate
CUT_STEM_COS = 0.72     # ...or stem cosine above this AND correct-answer cosine above CUT_ANS
CUT_ANS = 0.6
SAME_T = 0.35
CROSS_ANS, CROSS_SIG, CROSS_EXP = 0.55, 0.6, 0.7   # text item vs situation item on the same read


NUM = {'forty five': '45', 'forty-five': '45', 'twenty four': '24', 'fourteen': '14', 'eight': '8', 'five': '5', 'three': '3',
       'two': '2', 'four': '4', 'six': '6', 'ten': '10', 'twelve': '12'}
COMPOUND = {'close out': 'closeout', 'closing out': 'closeout', 'kick out': 'kickout', 'back door': 'backdoor',
            'pick and roll': 'pnr', 'pick-and-roll': 'pnr', 'ball screen': 'pnr', 'hand off': 'handoff', 'hand-off': 'handoff',
            'free throw': 'freethrow', 'free-throw': 'freethrow', 'very good': 'excellent', 'great': 'excellent'}
CUT_LOOSE = (0.55, 0.45, 0.7)  # sig, stem, answer: reworded stem, same answer


def stem_word(w):
    w = SYN.get(w, w)
    for suf in ('ing', 'ers', 'ies', 'ed', 'es', 's'):
        if len(w) > 4 and w.endswith(suf):
            w = w[: -len(suf)] + ('y' if suf == 'ies' else '')
            break
    if len(w) > 3 and w.endswith('e'):
        w = w[:-1]
    return w


def tokens(text):
    return list(_tokens(text or ''))


@functools.lru_cache(maxsize=20000)
def _tokens(text):
    t = (text or '').lower()
    for k, v in list(COMPOUND.items()) + list(NUM.items()):
        t = re.sub(r'\b%s\b' % re.escape(k), v, t)
    words = re.findall(r"[a-z0-9]+", t.replace('-', ' '))
    return tuple(stem_word(w) for w in words if w not in STOP)


def cosine(a, b):
    ca, cb = Counter(tokens(a)), Counter(tokens(b))
    if not ca or not cb:
        return 0.0
    num = sum(ca[k] * cb[k] for k in ca if k in cb)
    return num / (math.sqrt(sum(v * v for v in ca.values())) * math.sqrt(sum(v * v for v in cb.values())))


def shingles(text, k=2):
    t = tokens(text)
    return {tuple(t[i:i + k]) for i in range(max(0, len(t) - k + 1))}


def jaccard(a, b):
    sa, sb = shingles(a), shingles(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def correct_text(q):
    return ' '.join(o['text'] for o in q.get('options', []) if o.get('correct'))


def signature(q):
    return ' '.join([q.get('stem', ''), q.get('context', ''), correct_text(q)])


def media_key(q):
    m = q.get('media') or {}
    if m.get('play') is None or m.get('t') is None:
        return None
    return (m['play'], float(m['t']))


def has_play(q):
    return media_key(q) is not None


def compare(q1, q2):
    """returns (is_duplicate, reason, scores).
    Situation items built from one template (same stem, e.g. "Which coverage is the defense playing?") on DIFFERENT plays
    are different questions (different picture, the learner must read it): they are only duplicates when stem, answer and
    explanation all match almost exactly. They are grouped into a `family` instead (see families())."""
    s = {'sig_cos': round(cosine(signature(q1), signature(q2)), 3),
         'stem_cos': round(cosine(q1.get('stem', '') + ' ' + q1.get('context', ''),
                                  q2.get('stem', '') + ' ' + q2.get('context', '')), 3),
         'ans_cos': round(cosine(correct_text(q1), correct_text(q2)), 3),
         'exp_cos': round(cosine(q1.get('explanation', ''), q2.get('explanation', '')), 3),
         'jac': round(jaccard(signature(q1), signature(q2)), 3)}
    k1, k2 = media_key(q1), media_key(q2)
    if k1 and k2:
        if k1[0] == k2[0] and abs(k1[1] - k2[1]) <= SAME_T and q1.get('type') == q2.get('type') and s['ans_cos'] >= 0.5:
            return True, 'same play moment, same type, same answer', s
        if k1[0] != k2[0]:
            if s['stem_cos'] >= 0.95 and s['ans_cos'] >= 0.95 and s['exp_cos'] >= 0.85:
                return True, 'same question, same answer, same explanation on another play', s
            return False, '', s
        # same play, another moment or another question type: duplicate only if (almost) the same text
        if s['sig_cos'] >= 0.92:
            return True, 'same play, signature cosine %.2f' % s['sig_cos'], s
        return False, '', s
    if bool(k1) != bool(k2):
        # a text question and a situation question that teach the same read with the same answer
        if s['ans_cos'] >= CROSS_ANS and (s['sig_cos'] >= CROSS_SIG or s['exp_cos'] >= CROSS_EXP):
            return True, 'text vs situation: answer %.2f, signature %.2f, explanation %.2f' % (s['ans_cos'], s['sig_cos'], s['exp_cos']), s
    if s['sig_cos'] >= CUT_COS:
        return True, 'signature cosine %.2f' % s['sig_cos'], s
    if s['stem_cos'] >= CUT_STEM_COS and s['ans_cos'] >= CUT_ANS:
        return True, 'stem %.2f + answer %.2f' % (s['stem_cos'], s['ans_cos']), s
    if s['jac'] >= 0.6:
        return True, 'shingle jaccard %.2f' % s['jac'], s
    if not k1 and not k2 and min(len(tokens(correct_text(q1))), len(tokens(correct_text(q2)))) >= 3 \
            and s['sig_cos'] >= CUT_LOOSE[0] and s['stem_cos'] >= CUT_LOOSE[1] and s['ans_cos'] >= CUT_LOOSE[2]:
        return True, 'reworded stem %.2f, same answer %.2f' % (s['stem_cos'], s['ans_cos']), s
    return False, '', s


def families(questions, cut=0.85):
    """group template siblings (same type, stem cosine >= cut): an exam form takes at most one item per family"""
    parent = {q['id']: q['id'] for q in questions}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    stems = {q['id']: q.get('stem', '') for q in questions}
    for i, a in enumerate(questions):
        for b in questions[i + 1:]:
            if a.get('type') == b.get('type') and cosine(stems[a['id']], stems[b['id']]) >= cut:
                parent[find(a['id'])] = find(b['id'])
    groups = {}
    for q in questions:
        groups.setdefault(find(q['id']), []).append(q['id'])
    return {qid: 'F-' + sorted(g)[0] for g in groups.values() for qid in g if len(g) > 1}


def find_duplicates(questions):
    """all duplicate pairs (i<j) as (id_i, id_j, reason, scores). O(n^2) - fine for < 2000 items."""
    out = []
    for i in range(len(questions)):
        for j in range(i + 1, len(questions)):
            d, why, s = compare(questions[i], questions[j])
            if d:
                out.append((questions[i]['id'], questions[j]['id'], why, s))
    return out
