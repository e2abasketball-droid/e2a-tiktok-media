#!/usr/bin/env python3
"""E2A Learn content builder + cross-file validator (V004).

Produces, from the *_src.py modules in this folder and the lessons in ../pilot-resources:
  glossary.json     e2a.learn.glossary/v1
  concepts.json     e2a.learn.concepts/v1
  assessments.json  e2a.learn.assessments/v1
  paths.json        e2a.learn.paths/v1
(contracts: /tmp/v004/CONTRACTS.md; consumers: platform, coaches, IQ).

Commands
  python3 content_build.py scan <props_dir>   recompute glossary episodes from the CURRENT master narration
                                              (props_cur/NNN.json words) -> glossary_scan.json
  python3 content_build.py build              assemble + validate + write the four JSON files (refuses on error)
  python3 content_build.py check              validate the four committed JSON files against lessons + registry

Every item carries status "REVIEW_REQUIRED (coach)". Automatic validation is not coach or owner approval.
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LEARN = os.path.dirname(HERE)
PILOT = os.path.join(LEARN, 'pilot-resources')
REGISTRY = os.path.join(LEARN, 'E2A_LEARN_REGISTRY.json')
SCAN = os.path.join(HERE, 'glossary_scan.json')
ACADEMY_CONCEPTS = os.path.join(LEARN, 'academy', 'academy_concepts.json')
OUT = {k: os.path.join(HERE, k + '.json') for k in ('glossary', 'concepts', 'assessments', 'paths')}
sys.path.insert(0, HERE)
sys.path.insert(0, PILOT)

STATUS = 'REVIEW_REQUIRED (coach)'
LEVELS = ('Beginner', 'Foundation', 'Intermediate', 'Advanced')
SCHEMAS = {'glossary': 'e2a.learn.glossary/v1', 'concepts': 'e2a.learn.concepts/v1',
           'assessments': 'e2a.learn.assessments/v1', 'paths': 'e2a.learn.paths/v1'}
RE_EP = re.compile(r'^E2AL-\d{3}$')
RE_SLUG = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
RE_AID = re.compile(r'^A-[A-Z0-9]+(-[A-Z0-9]+)*$')
RE_PID = re.compile(r'^P-[A-Z0-9]+(-[A-Z0-9]+)*$')
RE_AGE = re.compile(r'^(U\d{2}\+|Senior)$')
MIN_ITEMS = 6


# ---------------------------------------------------------------------------------------------------------- inputs
def load_registry(path=REGISTRY):
    with open(path) as f:
        return {e['id']: e for e in json.load(f)}


def load_lessons():
    import build as B  # pilot-resources/build.py (the lesson builder/validator)
    return B.merge()


def norm_text(t):
    """Normalise narration for term search: lowercase, hyphens -> spaces, sentence punctuation -> ' # '."""
    t = t.lower().replace('-', ' ').replace("'", '').replace('\u2019', '')
    t = re.sub(r'[.,;:!?()"\u201c\u201d]+', ' # ', t)
    t = re.sub(r'[^a-z0-9# ]+', ' ', t)
    return ' ' + re.sub(r'\s+', ' ', t).strip() + ' '


def norm_sit(s):
    return re.sub(r'[^a-z0-9]+', ' ', s.lower()).strip()


def load_academy_concepts(path=ACADEMY_CONCEPTS):
    """V005 academy concepts (docs/e2a-learn/academy/academy_concepts.json, written by build_academy.py). They live in
    a separate `academy_concepts` array because `concepts` entries must be taught by an existing lesson pack."""
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        d = json.load(f)
    return {'academy_concepts': d['concepts'], 'academy_concepts_note': d['note']}


# ---------------------------------------------------------------------------------------------------------- scan
def scan(props_dir, terms=None, registry=None):
    """Episodes whose current narration matches each term's regex."""
    import glossary_src
    terms = terms if terms is not None else glossary_src.TERMS
    registry = registry if registry is not None else load_registry()
    texts = {}
    for f in sorted(glob.glob(os.path.join(props_dir, '[0-9][0-9][0-9].json'))):
        ep = 'E2AL-' + os.path.basename(f)[:3]
        with open(f) as fh:
            d = json.load(fh)
        texts[ep] = norm_text(' '.join(w['text'] for w in d['episode']['words']))
    if not texts:
        raise SystemExit('scan: no NNN.json props in %s' % props_dir)
    res = {}
    for t in terms:
        rx = re.compile(t['match'])
        res[t['id']] = {'match': t['match'], 'episodes': [e for e, tx in texts.items() if rx.search(tx)]}
    return {'schema': 'e2a.learn.glossary-scan/v1',
            'source': 'episode.words of the current master props (narration text), one file per episode',
            'episodes_scanned': len(texts),
            'versions': {e: registry.get(e, {}).get('version', '?') for e in texts},
            'terms': res}


# ---------------------------------------------------------------------------------------------------------- assemble
def balance(item, target):
    """Put the correct option at `target`; distractors keep their order. Text unchanged."""
    opts = item['options']
    right = opts[item['answer']]
    others = [o for i, o in enumerate(opts) if i != item['answer']]
    others.insert(target, right)
    return dict(item, options=others, answer=target)


def assemble(lessons, scan_data):
    import glossary_src
    import concepts_src
    import assessments_src
    import paths_src
    errors = []
    by_id = {l['id']: l for l in lessons}

    terms = []
    for t in glossary_src.TERMS:
        s = scan_data.get('terms', {}).get(t['id'])
        if s is None or s['match'] != t['match']:
            errors.append('glossary %s: scan missing or stale (match changed): rerun `content_build.py scan`' % t['id'])
            eps = []
        else:
            eps = list(s['episodes'])
        terms.append({'id': t['id'], 'term': t['term'], 'definition': t['definition'], 'related': list(t['related']),
                      'episodes': eps, 'status': STATUS})

    concepts = []
    for c in concepts_src.CONCEPTS:
        ls = [l['id'] for l in lessons if c['id'] in (l.get('concepts') or [])]
        eps = sorted(set(ls) | set(c['extra_episodes']))
        concepts.append({'id': c['id'], 'name': c['name'], 'category': c['category'], 'level': c['level'],
                         'summary': c['summary'], 'key_points': c['key_points'], 'episodes': eps, 'lessons': ls,
                         'glossary': c['glossary'], 'status': STATUS})

    assessments = []
    for ai, a in enumerate(assessments_src.ASSESSMENTS):
        items = []
        for lid, idxs in a['from_lessons']:
            if lid not in by_id:
                errors.append('assessment %s: lesson %s does not exist' % (a['id'], lid))
                continue
            quiz = by_id[lid]['quiz']
            for i in idxs:
                if not 0 <= i < len(quiz):
                    errors.append('assessment %s: %s has no quiz item %d' % (a['id'], lid, i))
                    continue
                q = quiz[i]
                items.append({'situation': q['situation'], 'options': list(q['options']), 'answer': q['answer'],
                              'why': q['why'], 'source': lid})
        for n in a['new']:
            items.append({'situation': n['situation'], 'options': list(n['options']), 'answer': n['answer'],
                          'why': n['why'], 'source': n['source']})
        items = [balance(it, (k + ai) % 3) if len(it['options']) == 3 and isinstance(it['answer'], int)
                 and 0 <= it['answer'] < 3 else it for k, it in enumerate(items)]
        assessments.append({'id': a['id'], 'title': a['title'], 'concepts': a['concepts'], 'level': a['level'],
                            'pass_mark': a['pass_mark'], 'items': items, 'status': STATUS})

    paths = []
    for p in paths_src.PATHS:
        steps = [{'assessment': s} if s.startswith('A-') else {'lesson': s} for s in p['steps']]
        paths.append({'id': p['id'], 'name': p['name'], 'audience': p['audience'], 'age': p['age'],
                      'position': p['position'], 'description': p['description'], 'steps': steps, 'status': STATUS})

    concepts_doc = {'schema': SCHEMAS['concepts'], 'concepts': concepts}
    concepts_doc.update(load_academy_concepts())
    docs = {'glossary': {'schema': SCHEMAS['glossary'], 'terms': terms},
            'concepts': concepts_doc,
            'assessments': {'schema': SCHEMAS['assessments'], 'assessments': assessments},
            'paths': {'schema': SCHEMAS['paths'], 'paths': paths}}
    return docs, errors


# ---------------------------------------------------------------------------------------------------------- validate
def find_cycle(graph):
    """Return one cycle (list of ids) in {node: [deps]} or None."""
    WHITE, GREY, BLACK = 0, 1, 2
    color = {n: WHITE for n in graph}
    stack = []

    def visit(n):
        color[n] = GREY
        stack.append(n)
        for m in graph.get(n, []):
            if color.get(m, BLACK) == GREY:
                return stack[stack.index(m):] + [m]
            if color.get(m) == WHITE:
                c = visit(m)
                if c:
                    return c
        stack.pop()
        color[n] = BLACK
        return None

    for n in graph:
        if color[n] == WHITE:
            c = visit(n)
            if c:
                return c
    return None


def check_item(where, q, errors):
    opts = q.get('options')
    if not isinstance(opts, list) or len(opts) != 3 or any(not isinstance(o, str) or not o.strip() for o in opts):
        errors.append('%s: needs exactly 3 non-empty options' % where)
        return
    if len({norm_sit(o) for o in opts}) != 3:
        errors.append('%s: options must be distinct' % where)
    if not isinstance(q.get('answer'), int) or isinstance(q.get('answer'), bool) or not 0 <= q['answer'] <= 2:
        errors.append('%s: answer must be 0, 1 or 2' % where)
    if len(q.get('why', '')) < 30:
        errors.append('%s: why must explain the answer (>= 30 chars)' % where)
    if len(q.get('situation', '')) < 15:
        errors.append('%s: situation too short' % where)


def validate(docs, lessons, registry):
    """Cross-file validation. Returns (errors, warnings)."""
    E, W = [], []
    episodes = set(registry)
    lesson_by = {l['id']: l for l in lessons}

    for k, schema in SCHEMAS.items():
        if docs.get(k, {}).get('schema') != schema:
            E.append('%s: schema must be %s' % (k, schema))
    terms = docs.get('glossary', {}).get('terms', [])
    concepts = docs.get('concepts', {}).get('concepts', [])
    assessments = docs.get('assessments', {}).get('assessments', [])
    paths = docs.get('paths', {}).get('paths', [])

    def uniq(kind, items, rx):
        seen = set()
        for it in items:
            i = it.get('id', '')
            if not rx.match(i):
                E.append('%s %r: invalid id' % (kind, i))
            if i in seen:
                E.append('%s %s: duplicate id' % (kind, i))
            seen.add(i)
            if it.get('status') != STATUS:
                E.append('%s %s: status must be %r' % (kind, i, STATUS))
        return seen

    tids = uniq('glossary', terms, RE_SLUG)
    cids = uniq('concept', concepts, RE_SLUG)
    aids = uniq('assessment', assessments, RE_AID)
    pids = uniq('path', paths, RE_PID)

    # glossary
    names = set()
    for t in terms:
        w = 'glossary %s' % t.get('id')
        if not t.get('term'):
            E.append('%s: empty term' % w)
        if norm_sit(t.get('term', '')) in names:
            E.append('%s: duplicate term name %r' % (w, t.get('term')))
        names.add(norm_sit(t.get('term', '')))
        if len(t.get('definition', '')) < 40:
            E.append('%s: definition too short (>= 40 chars)' % w)
        for r in t.get('related', []):
            if r not in tids:
                E.append('%s: related %r is not a glossary id' % (w, r))
            if r == t.get('id'):
                E.append('%s: related to itself' % w)
        eps = t.get('episodes', [])
        if not eps:
            E.append('%s: no episode uses this term (scan found none)' % w)
        for e in eps:
            if e not in episodes:
                E.append('%s: episode %s not in registry' % (w, e))
        if eps != sorted(set(eps)):
            E.append('%s: episodes must be sorted and unique' % w)

    # concepts
    term_eps = {t['id']: set(t.get('episodes', [])) for t in terms}
    for c in concepts:
        w = 'concept %s' % c.get('id')
        if c.get('level') not in LEVELS:
            E.append('%s: level %r not in %s' % (w, c.get('level'), LEVELS))
        for f in ('name', 'category', 'summary'):
            if not c.get(f):
                E.append('%s: empty %s' % (w, f))
        if len(c.get('key_points', [])) < 3:
            E.append('%s: needs >= 3 key points' % w)
        for l in c.get('lessons', []):
            if l not in lesson_by:
                E.append('%s: lesson %s does not exist' % (w, l))
            elif c['id'] not in (lesson_by[l].get('concepts') or []):
                E.append('%s: lesson %s does not list this concept' % (w, l))
        for e in c.get('episodes', []):
            if e not in episodes:
                E.append('%s: episode %s not in registry' % (w, e))
        if not set(c.get('lessons', [])) <= set(c.get('episodes', [])):
            E.append('%s: every lesson must also be in episodes' % w)
        if not c.get('lessons'):
            E.append('%s: no lesson teaches this concept' % w)
        if not c.get('glossary'):
            E.append('%s: needs glossary terms' % w)
        for g in c.get('glossary', []):
            if g not in tids:
                E.append('%s: glossary %r does not exist' % (w, g))
            elif not term_eps.get(g, set()) & set(c.get('episodes', [])):
                W.append('%s: term %s is not spoken in any of its episodes' % (w, g))

    # academy concepts (V005): unique slugs, no clash with `concepts`, valid level, glossary terms exist
    seen_ac = set()
    for c in docs.get('concepts', {}).get('academy_concepts', []):
        w = 'academy concept %s' % c.get('id')
        if not RE_SLUG.match(c.get('id') or '') or c['id'] in seen_ac or c['id'] in cids:
            E.append('%s: id must be a unique kebab slug not used by `concepts`' % w)
        seen_ac.add(c.get('id'))
        if c.get('level') not in LEVELS:
            E.append('%s: level %r not in %s' % (w, c.get('level'), LEVELS))
        if len(c.get('key_points', [])) < 3:
            E.append('%s: needs >= 3 key points' % w)
        for g in c.get('glossary', []):
            if g not in tids:
                E.append('%s: glossary %r does not exist' % (w, g))
        for e in c.get('episodes', []):
            if e not in episodes:
                E.append('%s: episode %s not in registry' % (w, e))
        if not (c.get('episodes') or c.get('planned_lessons')):
            E.append('%s: no master or planned lesson teaches it' % w)

    # lessons <-> concepts, prerequisites
    for l in lessons:
        for c in l.get('concepts') or []:
            if c not in cids:
                E.append('lesson %s: concept %r has no concept card' % (l['id'], c))
        if l.get('level') not in LEVELS:
            E.append('lesson %s: invalid level %r' % (l['id'], l.get('level')))
        for p in l.get('prereq_ids', []):
            if p not in episodes:
                E.append('lesson %s: prerequisite %s not in registry' % (l['id'], p))
    graph = {l['id']: [p for p in l.get('prereq_ids', []) if p in lesson_by] for l in lessons}
    cyc = find_cycle(graph)
    if cyc:
        E.append('lessons: prerequisite cycle %s' % ' -> '.join(cyc))

    # assessments
    seen_sit = {}
    for a in assessments:
        w = 'assessment %s' % a.get('id')
        if a.get('level') not in LEVELS:
            E.append('%s: level %r not in %s' % (w, a.get('level'), LEVELS))
        pm = a.get('pass_mark')
        if not isinstance(pm, (int, float)) or isinstance(pm, bool) or not 0.5 <= pm <= 1:
            E.append('%s: pass_mark must be a fraction between 0.5 and 1' % w)
        if not a.get('title'):
            E.append('%s: empty title' % w)
        if not a.get('concepts'):
            E.append('%s: needs concepts' % w)
        for c in a.get('concepts', []):
            if c not in cids:
                E.append('%s: concept %r does not exist' % (w, c))
        items = a.get('items', [])
        if len(items) < MIN_ITEMS:
            E.append('%s: needs >= %d items' % (w, MIN_ITEMS))
        for k, q in enumerate(items):
            iw = '%s item %d' % (w, k + 1)
            check_item(iw, q, E)
            if q.get('source') not in episodes:
                E.append('%s: source %r not in registry' % (iw, q.get('source')))
            s = norm_sit(q.get('situation', ''))
            if s in seen_sit:
                E.append('%s: duplicate situation (also %s)' % (iw, seen_sit[s]))
            seen_sit[s] = iw
        if items:
            counts = [sum(1 for q in items if q.get('answer') == i) for i in range(3)]
            if max(counts) > 0.6 * len(items):
                W.append('%s: answers concentrated on one position %s' % (w, counts))

    # paths
    used_a, used_l = set(), set()
    covered_by = {c['id']: set(c.get('lessons', [])) for c in concepts}
    for p in paths:
        w = 'path %s' % p.get('id')
        if p.get('audience') not in ('players', 'coaches'):
            E.append('%s: audience must be players or coaches' % w)
        if p.get('position') not in ('guards', 'wings', 'bigs', 'all'):
            E.append('%s: position must be guards, wings, bigs or all' % w)
        if not RE_AGE.match(p.get('age', '')):
            E.append('%s: age must look like U14+ or Senior' % w)
        if not p.get('name') or not p.get('description'):
            E.append('%s: needs name and description' % w)
        done, seen = [], set()
        n_l = n_a = 0
        for k, st in enumerate(p.get('steps', [])):
            sw = '%s step %d' % (w, k + 1)
            if not isinstance(st, dict) or len(st) != 1 or next(iter(st)) not in ('lesson', 'assessment'):
                E.append('%s: must be {"lesson": id} or {"assessment": id}' % sw)
                continue
            kind, ref = next(iter(st.items()))
            if ref in seen:
                E.append('%s: %s repeated' % (sw, ref))
            seen.add(ref)
            if kind == 'lesson':
                n_l += 1
                used_l.add(ref)
                if ref not in lesson_by:
                    E.append('%s: lesson %s does not exist' % (sw, ref))
                    continue
                in_path = [s.get('lesson') for s in p['steps']]
                for pre in lesson_by[ref].get('prereq_ids', []):
                    if pre in in_path and pre not in done:
                        E.append('%s: %s comes before its prerequisite %s' % (sw, ref, pre))
                done.append(ref)
            else:
                n_a += 1
                used_a.add(ref)
                a = next((x for x in assessments if x.get('id') == ref), None)
                if a is None:
                    E.append('%s: assessment %s does not exist' % (sw, ref))
                    continue
                for c in a.get('concepts', []):
                    if not covered_by.get(c, set()) & set(done):
                        E.append('%s: %s tests %s before any lesson of the path teaches it' % (sw, ref, c))
        if n_l < 4 or n_a < 1:
            E.append('%s: needs >= 4 lessons and >= 1 assessment' % w)
    for a in sorted(aids - used_a):
        W.append('assessment %s: not used by any path' % a)
    for l in sorted(set(lesson_by) - used_l):
        W.append('lesson %s: not in any path' % l)
    return E, W


# ---------------------------------------------------------------------------------------------------------- cli
def write_json(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write('\n')


def main(argv):
    cmd = argv[1] if len(argv) > 1 else 'build'
    registry = load_registry()
    if cmd == 'scan':
        if len(argv) < 3:
            raise SystemExit('usage: content_build.py scan <props_dir>')
        data = scan(argv[2], registry=registry)
        write_json(SCAN, data)
        print('scan: %d terms over %d episodes -> %s' % (len(data['terms']), data['episodes_scanned'], SCAN))
        return 0
    lessons = load_lessons()
    if cmd == 'build':
        with open(SCAN) as f:
            scan_data = json.load(f)
        docs, errs = assemble(lessons, scan_data)
    elif cmd == 'check':
        docs, errs = {}, []
        for k, p in OUT.items():
            with open(p) as f:
                docs[k] = json.load(f)
    else:
        raise SystemExit('unknown command %r (scan|build|check)' % cmd)
    E, W = validate(docs, lessons, registry)
    E = errs + E
    for w in W:
        print('warning:', w)
    if E:
        for e in E:
            print('ERROR:', e)
        print('%d errors: nothing written' % len(E) if cmd == 'build' else '%d errors' % len(E))
        return 1
    if cmd == 'build':
        for k, p in OUT.items():
            write_json(p, docs[k])
    a = docs['assessments']['assessments']
    quiz_sits = {norm_sit(q['situation']) for l in lessons for q in l['quiz']}
    new = sum(1 for x in a for q in x['items'] if norm_sit(q['situation']) not in quiz_sits)
    print('%s: %d glossary terms, %d concepts, %d assessments (%d items: %d from lesson quizzes, %d new), %d paths; '
          'question bank %d (lesson quizzes %d + new %d); errors: none' % (
              cmd, len(docs['glossary']['terms']), len(docs['concepts']['concepts']), len(a),
              sum(len(x['items']) for x in a), sum(len(x['items']) for x in a) - new, new, len(docs['paths']['paths']),
              len(quiz_sits) + new, len(quiz_sits), new))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
