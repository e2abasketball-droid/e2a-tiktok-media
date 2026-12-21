#!/usr/bin/env python3
"""E2A Learn lesson-spec linter (V005, academy agent).

Checks a lesson spec written to the E2A LEARN EDUCATIONAL STANDARD (docs/e2a-learn/standard/
E2A_LEARN_EDUCATIONAL_STANDARD.md) against the machine-checkable rules in lesson_checklist.json:
meta fields, the 10 script sections, objectives, words / duration / words-per-minute, sentence length, storyboard
(sections covered, <= 2 overlays per scene, caption length), quiz and mistakes counts, review marker, banned phrases
and UNDEFINED JARGON for the lesson's level.

  python3 lesson_lint.py SPEC.md [SPEC.md ...]     lint (exit 1 on any error)
  python3 lesson_lint.py --json SPEC.md            print the parsed spec + report as JSON

Passing the linter is VALIDATED_AUTO only: the human review items of the checklist (narration vs picture, basketball
correctness, mix) still need coach/owner review.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKLIST = os.path.join(HERE, 'lesson_checklist.json')
LEVEL_RANK = {'L1': 1, 'L2': 2, 'L3': 3}


def load_checklist(path=CHECKLIST):
    with open(path) as f:
        return json.load(f)


# ------------------------------------------------------------------------------------------------------- parse
def parse(text):
    """Parse a spec markdown into a dict. Tolerant: missing parts are simply absent (the linter reports them)."""
    spec = {'title': None, 'id': None, 'meta': {}, 'sections': {}, 'script': {}, 'storyboard': [], 'quiz': [],
            'mistakes': [], 'objectives': [], 'terms': {}}
    m = re.search(r'^# (E2AL-[N\d]+)\s*[—-]\s*(.+)$', text, re.M)
    if m:
        spec['id'], spec['title'] = m.group(1), m.group(2).strip()
    head = text.split('\n## ', 1)[0]
    for k, v in re.findall(r'^- ([A-Za-z ]+):\s*(.+)$', head, re.M):
        spec['meta'][k.strip()] = v.strip()
    parts = re.split(r'^## ', text, flags=re.M)[1:]
    for p in parts:
        name, _, body = p.partition('\n')
        spec['sections'][name.strip()] = body
    sec = spec['sections']
    spec['objectives'] = bullets(sec.get('Learning objectives', ''))
    spec['mistakes'] = bullets(sec.get('Common mistakes', ''))
    spec['quiz'] = re.findall(r'^\d+\.\s+(.+)$', sec.get('Quiz', ''), re.M)
    for line in bullets(sec.get('Terms introduced', '')):
        k, _, v = line.partition(':')
        for kk in k.split('/'):
            if kk.strip():
                spec['terms'][kk.strip().lower()] = v.strip()
    script = sec.get('Narration script', '')
    for num, name, body in re.findall(r'^### (\d+)\.\s*([^\n]+)\n(.*?)(?=^### |\Z)', script, re.M | re.S):
        spec['script'][num] = {'name': name.strip(), 'text': ' '.join(body.split())}
    rows = [r for r in sec.get('Storyboard', '').splitlines() if r.startswith('|')]
    if len(rows) > 2:
        hdr = [c.strip().lower() for c in rows[0].strip('|').split('|')]
        for r in rows[2:]:
            cells = [c.strip() for c in r.strip('|').split('|')]
            spec['storyboard'].append(dict(zip(hdr, cells)))
    return spec


def bullets(body):
    return [b.strip() for b in re.findall(r'^- (.+)$', body, re.M)]


def duration_s(meta):
    m = re.search(r'(\d+):(\d{2})', meta.get('Target duration', ''))
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def level_of(meta):
    m = re.search(r'\b(L[123])\b', meta.get('Level', ''))
    return m.group(1) if m else None


def script_text(spec):
    return ' '.join(spec['script'][k]['text'] for k in sorted(spec['script'], key=int))


def sentences(text):
    return [s for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]


def term_rx(term):
    t = re.escape(term.lower()).replace(r'\ ', r'[\s-]+').replace(r'\-', r'[\s-]+')
    return re.compile(r'(?<![a-z])' + t + r'(s|es|ed|ing)?(?![a-z])')


def undefined_jargon(spec, cl, extra_known=()):
    """Terms used in the script that are not allowed undefined at this level and are not in 'Terms introduced'."""
    lvl = LEVEL_RANK.get(level_of(spec['meta']) or 'L1', 1)
    text = script_text(spec).lower()
    known = set(t.lower() for t in extra_known) | set(spec['terms'])
    for k in sorted(known, key=len, reverse=True):  # a defined multi-word term hides its parts ("safety outlet")
        text = term_rx(k).sub(' ', text)
    out = []
    for band, terms in cl['jargon'].items():
        if not band.startswith('L'):
            continue
        need_def = int(band[1:]) > lvl
        if not need_def:
            continue
        for t in terms:
            if t.lower() in known:
                continue
            if term_rx(t).search(text):
                out.append(t)
    return sorted(set(out))


# ------------------------------------------------------------------------------------------------------- lint
def lint(spec, cl=None, extra_known=()):
    cl = cl or load_checklist()
    E, W = [], []
    meta = spec['meta']
    for k in cl['meta_required']:
        if not meta.get(k):
            E.append('meta: missing "%s"' % k)
    if not spec['id']:
        E.append('title line must be "# E2AL-Nxx — Title"')
    if level_of(meta) is None:
        E.append('meta: Level must name L1, L2 or L3')
    cat = meta.get('Category', '')[:1]
    if cat and cat not in 'ABCDEFG':
        E.append('meta: Category must start with A..G')
    if cl['review_marker'] not in meta.get('Review', ''):
        E.append('meta: Review must carry %s' % cl['review_marker'])
    for s in cl['sections_required']:
        if s not in spec['sections']:
            E.append('missing section "## %s"' % s)
    # objectives
    n = len(spec['objectives'])
    if not cl['objectives']['min'] <= n <= cl['objectives']['max']:
        E.append('objectives: %d (need %d-%d)' % (n, cl['objectives']['min'], cl['objectives']['max']))
    for o in spec['objectives']:
        if o.split()[0] not in cl['objectives']['verbs_preferred']:
            W.append('objective does not start with an observable verb: %r' % o[:50])
    # script sections
    for num in cl['script_sections_mandatory']:
        if num not in spec['script']:
            E.append('script: missing section %s (%s)' % (num, cl['script_sections'][num]))
        elif cl['script_sections'][num].lower() not in spec['script'][num]['name'].lower():
            E.append('script: section %s must be "%s" (got %r)' % (num, cl['script_sections'][num],
                                                                    spec['script'][num]['name']))
        elif len(spec['script'][num]['text'].split()) < 15:
            E.append('script: section %s is too thin (<15 words)' % num)
    if '10' not in spec['script'] and 'check question: not useful' not in spec['sections'].get('Narration script', '').lower():
        E.append('script: no section 10 Check question (or "Check question: not useful" with a reason)')
    elif '10' in spec['script'] and '?' not in spec['script']['10']['text']:
        E.append('script: section 10 has no question mark')
    # words, duration, wpm
    text = script_text(spec)
    words = len(text.split())
    dur = duration_s(meta)
    spec['_words'] = words
    if not cl['words']['min'] <= words <= cl['words']['max']:
        E.append('script: %d words (need %d-%d)' % (words, cl['words']['min'], cl['words']['max']))
    if dur is None:
        E.append('meta: Target duration must be m:ss')
    else:
        if not cl['duration_s']['min'] <= dur <= cl['duration_s']['max']:
            E.append('duration %ds outside %d-%ds' % (dur, cl['duration_s']['min'], cl['duration_s']['max']))
        wpm = words / (dur / 60.0)
        spec['_wpm'] = round(wpm, 1)
        if not cl['wpm']['min'] <= wpm <= cl['wpm']['max']:
            E.append('pace %.0f wpm outside %d-%d (adjust words or target duration)' % (wpm, cl['wpm']['min'],
                                                                                       cl['wpm']['max']))
    sents = sentences(text)
    if sents:
        lens = [len(s.split()) for s in sents]
        avg = sum(lens) / len(lens)
        spec['_avg_sentence'] = round(avg, 1)
        if avg > cl['sentence_words']['avg_max']:
            E.append('sentences average %.1f words (max %.1f): shorten' % (avg, cl['sentence_words']['avg_max']))
        long_ = [s for s in sents if len(s.split()) > cl['sentence_words']['max']]
        for s in long_:
            E.append('sentence over %d words: %r' % (cl['sentence_words']['max'], s[:70]))
    low = (text + ' ' + spec['sections'].get('Storyboard', '')).lower()
    for b in cl['banned_phrases']:
        if b.lower() in low:
            E.append('banned phrase: %r' % b)
    # storyboard
    sb = spec['storyboard']
    if not sb:
        E.append('storyboard: no scenes table')
    covered = set()
    for i, sc in enumerate(sb, 1):
        secs = re.findall(r'\d+', sc.get('section', ''))
        covered |= set(secs)
        ov = [o for o in sc.get('overlays (max 2)', sc.get('overlays', '')).split(cl['storyboard']['overlay_separator'])
              if o.strip() and o.strip().lower() not in ('none', '-')]
        if len(ov) > cl['storyboard']['max_overlays_per_scene']:
            E.append('storyboard scene %d: %d overlays (max %d)' % (i, len(ov),
                                                                    cl['storyboard']['max_overlays_per_scene']))
        cap = sc.get('caption', '')
        if not cap:
            E.append('storyboard scene %d: no caption' % i)
        elif len(cap) > cl['storyboard']['caption_max_chars']:
            E.append('storyboard scene %d: caption over %d chars' % (i, cl['storyboard']['caption_max_chars']))
        if not sc.get('camera'):
            E.append('storyboard scene %d: no camera' % i)
        for bad in ('split', 'picture-in-picture', 'pip'):
            if re.search(r'\b%s\b' % bad, (sc.get('camera', '') + ' ' + sc.get('players / play', '')).lower()):
                E.append('storyboard scene %d: %s breaks ONE SCREEN, ONE FOCUS' % (i, bad))
    if cl['storyboard']['every_section_covered']:
        missing = [s for s in cl['script_sections_mandatory'] if s not in covered]
        if missing:
            E.append('storyboard: script sections without a scene: %s' % ', '.join(missing))
    if len(spec['quiz']) < cl['quiz_min']:
        E.append('quiz: %d items (min %d)' % (len(spec['quiz']), cl['quiz_min']))
    if len(spec['mistakes']) < cl['mistakes_min']:
        E.append('common mistakes: %d (min %d)' % (len(spec['mistakes']), cl['mistakes_min']))
    jar = undefined_jargon(spec, cl, extra_known)
    for t in jar:
        E.append('undefined jargon for %s: "%s" (define it in the script and list it in Terms introduced)'
                 % (level_of(meta), t))
    return E, W


def known_from_prereqs(spec, spec_dir, cl=None):
    """Terms defined by prerequisite specs (E2AL-Nxx, same folder) or taught by prerequisite masters (checklist)."""
    cl = cl or load_checklist()
    out = set()
    for m in re.findall(r'E2AL-\d{3}', spec['meta'].get('Prerequisites', '')):
        out |= set(t.lower() for t in cl.get('taught_by_masters', {}).get(m, []))
    for p in re.findall(r'E2AL-N(\d{2})', spec['meta'].get('Prerequisites', '')):
        f = os.path.join(spec_dir, 'N%s.md' % p)
        if os.path.exists(f):
            with open(f) as fh:
                ps = parse(fh.read())
            out |= set(ps['terms'])
            out |= known_from_prereqs(ps, spec_dir, cl)
    return out


def lint_file(path, cl=None):
    with open(path) as f:
        spec = parse(f.read())
    E, W = lint(spec, cl, known_from_prereqs(spec, os.path.dirname(os.path.abspath(path)), cl))
    return spec, E, W


def main(argv):
    as_json = '--json' in argv
    files = [a for a in argv[1:] if not a.startswith('--')]
    if not files:
        print(__doc__)
        return 2
    cl = load_checklist()
    bad = 0
    out = []
    for f in files:
        spec, E, W = lint_file(f, cl)
        bad += bool(E)
        if as_json:
            out.append({'file': f, 'id': spec['id'], 'words': spec.get('_words'), 'wpm': spec.get('_wpm'),
                        'avg_sentence': spec.get('_avg_sentence'), 'errors': E, 'warnings': W})
            continue
        status = 'PASS' if not E else 'FAIL'
        print('%s %s  %s words, %s wpm, avg sentence %s  (%d errors, %d warnings)' % (
            status, os.path.basename(f), spec.get('_words'), spec.get('_wpm'), spec.get('_avg_sentence'), len(E), len(W)))
        for e in E:
            print('  ERROR', e)
        for w in W:
            print('  warn ', w)
    if as_json:
        print(json.dumps(out, indent=2))
    print('lint: %d specs, %d failing' % (len(files), bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
