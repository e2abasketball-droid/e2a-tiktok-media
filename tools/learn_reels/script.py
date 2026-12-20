"""Reel script adaptation + checks (English, short phrases, Nathaniel continuous take).

A reel script is the narrator script format of tools/narrator.py:
  {"title", "flow": "continuous", "source": {...}, "hook": "...", "lines": [["tag:<= 12 words", "Hook."], ["tag:same", "..."], ...]}
Audio System V2 (CLAUDE.md rule 8): ONE continuous paragraph, max 2 direction tags, each <= 12 words, no pause tags,
no ellipses, no line breaks; never pad to a length -> the reel length follows the take (audio first).
"""
import importlib.util
import os
import re

from . import hooks as H
from . import masters as M

MAX_WORDS = 90
MIN_WORDS = 55          # ~25 s reel at Nathaniel's ~2.7 w/s incl. lead-in and end card
MAX_SENTENCE = 16
WPS = 2.7               # Nathaniel continuous delivery (tools/e2a_script_integrity.py expects 2.2-3.4 w/s)
LEAD, END_CARD = 0.25, 2.6
CHAPTER_SENT = re.compile(r'^chapter \w+\.?$', re.I)
STOP = set(("the a an and of to in on at for with is it his her their its this that be by as from or vs he she they you "
            "your we our not no so if but then when what why how one two now just only can will must are was has have do does "
            "out up down over under into same here there every each").split())


def _narrator():
    p = os.path.join(M.REPO, 'tools', 'narrator.py')
    spec = importlib.util.spec_from_file_location('e2a_narrator', p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def spoken_text(script):
    return ' '.join(t for _, t in script['lines'])


def word_count(text):
    return len([w for w in text.split() if re.search(r'[A-Za-z0-9]', w)])


def est_duration(script):
    """estimated reel length (s): lead-in + words / WPS + end card"""
    return round(LEAD + word_count(spoken_text(script)) / WPS + END_CARD, 1)


def content_words(text):
    return [w for w in M.norm_words(text) if w not in STOP and len(w) > 2]


def support(script_text, master_text):
    """share of the reel's content words that the master narration of the segment also uses (truthfulness guard:
    a reel must not teach what the master does not say). < 0.6 -> REVIEW_REQUIRED (coach)."""
    cw = content_words(script_text)
    mw = set(content_words(master_text))
    stem = lambda w: w[:5]
    ms = {stem(w) for w in mw}
    hit = [w for w in cw if w in mw or stem(w) in ms]
    return round(len(hit) / max(1, len(cw)), 3), sorted(set(cw) - set(hit))


def check(script, master_text=None):
    """returns {'ok': bool, 'errors': [...], 'warnings': [...], 'words': n, 'est_duration': s, 'prompt': str}"""
    errs, warns = [], []
    lines = script.get('lines') or []
    if not lines:
        return {'ok': False, 'errors': ['no lines'], 'warnings': [], 'words': 0, 'est_duration': 0, 'prompt': ''}
    text = spoken_text(script)
    n = word_count(text)
    if n > MAX_WORDS:
        errs.append(f'{n} words > {MAX_WORDS}')
    if n < MIN_WORDS:
        errs.append(f'{n} words < {MIN_WORDS} (reel would be < 25 s; write more, never pad)')
    for s in re.split(r'(?<=[.?!])\s+', text.strip()):
        k = word_count(s)
        if k > MAX_SENTENCE:
            errs.append(f'sentence of {k} words > {MAX_SENTENCE}: {s[:60]!r}')
    hook = lines[0][1].strip()
    if script.get('hook') and script['hook'].strip() != hook:
        errs.append('first line is not the declared hook')
    errs += [f'hook: {e}' for e in H.check(hook)]
    last = lines[-1][1].strip()
    if not (last.endswith('?') or re.search(r'\b(follow|save|try|remember)\b', last, re.I)):
        warns.append('close is neither a question nor a clear takeaway/CTA')
    for _, t in lines:
        for w in t.split():
            w2 = w.strip('.,?!;:')
            if any(c.isdigit() for c in w2) and not H.FORMATION.match(w2):
                errs.append(f'digits in narration {w2!r}: spell numbers out')
    prompt = ''
    try:
        prompt = _narrator().build_prompt(lines, script.get('flow', 'continuous'))
    except SystemExit as e:
        errs.append(f'narrator.py: {e}')
    sup = None
    if master_text:
        sup, missing = support(text, master_text)
        if sup < 0.6:
            warns.append(f'support {sup} < 0.6 vs master narration -> REVIEW_REQUIRED (coach); unsupported: {missing[:10]}')
    est = est_duration(script)
    if not 25 <= est <= 45:
        errs.append(f'estimated reel {est} s outside 25-45 s')
    return {'ok': not errs, 'errors': errs, 'warnings': warns, 'words': n, 'est_duration': est, 'prompt': prompt, 'support': sup}


def auto_draft(seg, hook, close, budget=MAX_WORDS - 8, tag='confident coach, warm and clear, one flowing explanation'):
    """first draft from the master narration of the segment: hook + the highest-information sentences in master order
    (chapter announcements dropped) + close. A human curates the final script; the draft is never generated as audio."""
    sents = [s for s in M.sentences(seg['_words']) if not CHAPTER_SENT.match(s['text'].strip())] if '_words' in seg else \
        [{'text': t} for t in re.split(r'(?<=[.?!])\s+', seg.get('text', '')) if t and not CHAPTER_SENT.match(t.strip())]
    room = budget - word_count(hook) - word_count(close)
    scored = []
    for i, s in enumerate(sents):
        cw = content_words(s['text'])
        k = word_count(s['text'])
        if k > MAX_SENTENCE or k < 3:
            continue
        val = len(set(cw)) / k + (0.4 if re.search(r'\b(if|but|when|so)\b', s['text'], re.I) else 0)
        scored.append((val, i, s['text']))
    keep, used = set(), 0
    for val, i, t in sorted(scored, reverse=True):
        k = word_count(t)
        if used + k <= room:
            keep.add(i)
            used += k
    body = [sents[i]['text'] for i in sorted(keep)]
    lines = [[f'tag:{tag}', hook]] + [['tag:same', t] for t in body] + [['tag:same', close]]
    return {'title': f"{seg['episode']} reel draft: {seg['chapter_title'].title()}", 'flow': 'continuous', 'hook': hook,
            'source': {'episode': seg['episode'], 'from': seg['from'], 'to': seg['to'], 'shots': seg['shots']}, 'lines': lines,
            'status': 'DRAFT (auto) - REVIEW_REQUIRED (coach)'}
