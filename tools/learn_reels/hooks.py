"""Hook proposals for a concept segment: rule/template based, with variety and hard constraints.

Evidence used for the templates (docs/e2a-video-memory/02-editing-retention.md sec. 3): relatable / challenge /
common-mistake / useful-list hooks hold the 3-s view best; generic claims, context-free questions and vague teasers are the
worst. So every template names the concept or the decision, and no template claims a statistic.
The generator proposes; a human (or the curating agent) picks the final hook and records it in the reel plan.
"""
import re

from . import masters as M

CATEGORIES = ('mistake', 'question', 'contrast', 'challenge', 'pov', 'rule')
GENERIC_CHAPTERS = re.compile(r'^(common mistakes|reading the defen[cs]e|complete game situations|key takeaways|introduction|'
                              r'vulnerabilities|defensive counters|alternative offensive solutions)$', re.I)
DEFENCE_THEMES = re.compile(r'defens|presi[oó]n|trampa', re.I)

TEMPLATES = {
    'mistake': ['Most teams get {c} wrong.', 'One late step breaks {c}.', 'This {c} mistake gives up easy points.'],
    'question': ['What does {c} give up?', 'Why does {c} work?', 'Where is the weak spot in {c}?'],
    'contrast': ['Same play. One read changes everything.', 'Right on time, or one step late?', 'Same {c}. Two different endings.'],
    'challenge': ['Spot the open player before the pass.', 'Can you see the read before it happens?', 'Find the gap before the defense does.'],
    'pov': ["You're the {role}. What do you do?", "You're the {role}. Read this.", "Coach, what's your call here?"],
    'rule': ['One rule makes {c} work.', 'The one read every {role} needs.', 'Learn this read once. Use it forever.'],
}
BANNED = [r'\bAI\b', r'in this video', r'\d+\s*%', r'\bpercent\b', r'\bNBA\b', r'\bEuroLeague\b', r'\bguaranteed?\b',
          r'\bsecret\b', r'^hey\b', r'\bsubscribe\b', r'\blink in bio\b']
FORMATION = re.compile(r'^\d(-\d){1,3}$')


def concept_phrase(seg, ep_title=''):
    """short spoken name of the concept: the chapter title unless it is generic, else the episode subject"""
    ch = seg.get('chapter_title', '').strip()
    if ch and not GENERIC_CHAPTERS.match(ch):
        name = ch
    else:
        name = (ep_title or seg.get('episode_title', '')).split(' - ', 1)[-1]
    name = re.sub(r'^(the|understanding|using|defending|executing)\s+', '', name.strip(), flags=re.I)
    name = re.sub(r'\s*&\s*', ' and ', name)
    return name.lower()


def role_for(seg, theme=''):
    return 'defender' if DEFENCE_THEMES.search(theme or seg.get('theme', '')) else 'ball handler'


def check(hook):
    """hard constraints for a hook line; returns a list of problems (empty = OK)"""
    errs = []
    words = hook.split()
    if not 3 <= len(words) <= 10:
        errs.append(f'{len(words)} words (3-10)')
    if hook[-1:] not in '.?!':
        errs.append('must end with . ? or !')
    for b in BANNED:
        if re.search(b, hook, re.I):
            errs.append(f'banned pattern {b}')
    for w in words:
        t = w.strip('.,?!')
        if any(ch.isdigit() for ch in t) and not FORMATION.match(t):
            errs.append(f'number {t!r} (only formation names like 2-3)')
    if len(hook) > 60:
        errs.append(f'{len(hook)} chars (max 60, must read at 360 px)')
    return errs


def propose(seg, ep_title='', theme='', n=6):
    """>= n hooks from distinct categories first, all passing check(); deterministic (seeded by the segment)"""
    c = concept_phrase(seg, ep_title)
    role = role_for(seg, theme)
    seed = sum(map(ord, seg.get('episode', '') + str(seg.get('chapter', ''))))
    cats = list(CATEGORIES)
    # put the categories the segment actually supports first
    det = seg.get('detail', {})
    pri = []
    if det.get('contrast_pair'):
        pri += ['contrast', 'mistake']
    if det.get('counter_badges'):
        pri += ['question']
    cats = list(dict.fromkeys(pri + cats[seed % len(cats):] + cats[:seed % len(cats)]))
    out, seen_first = [], set()
    for rnd in range(3):
        for cat in cats:
            tpl = TEMPLATES[cat][(seed + rnd) % len(TEMPLATES[cat])]
            h = tpl.format(c=c, role=role)
            h = h[0].upper() + h[1:]
            first = h.split()[0].lower()
            if check(h) or first in seen_first and rnd == 0:
                continue
            if any(h == o['hook'] for o in out):
                continue
            out.append({'hook': h, 'category': cat})
            seen_first.add(first)
            if len(out) >= n:
                return out
    return out


def variety_ok(hooks, min_categories=3):
    return len({h['category'] for h in hooks}) >= min_categories
