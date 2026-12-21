#!/usr/bin/env python3
"""Build + validate the E2A Learn academy structure (V005, academy agent).

Inputs : academy_src.py (editorial structure), ../E2A_LEARN_REGISTRY.json, ../pilot-resources/chapters.json,
         ../pilot-resources/out/lessons.json (lesson packs), locations.json (project-folder scan of current versions),
         optional ../inventory/inventory.json (inventory agent: current durations/versions),
         optional ../assessments/bank.json (assess agent: question ids per lesson),
         optional props dir (narration words) for the evidence scan.
Outputs: academy.json (e2a.learn.academy/v1), catalog.json (e2a.learn.catalog/v1), academy_evidence.json,
         academy_graph.svg, and the `academy_concepts` block of ../content/concepts.json.

  python3 build_academy.py build [--props DIR]   validate + write everything (refuses on error)
  python3 build_academy.py check                 validate the committed academy.json/catalog.json against the source
Status of every item: REVIEW_REQUIRED (coach). Automatic validation is not coach or owner approval.
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LEARN = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import academy_src as S  # noqa: E402

REGISTRY = os.path.join(LEARN, 'E2A_LEARN_REGISTRY.json')
CHAPTERS = os.path.join(LEARN, 'pilot-resources', 'chapters.json')
PACKS = os.path.join(LEARN, 'pilot-resources', 'out', 'lessons.json')
CONCEPTS = os.path.join(LEARN, 'content', 'concepts.json')
LOCATIONS = os.path.join(HERE, 'locations.json')
NEW_JSON = os.path.join(HERE, 'lessons_new.json')
QUESTIONS = os.path.join(HERE, 'questions_by_lesson.json')
OUT_ACADEMY = os.path.join(HERE, 'academy.json')
OUT_CATALOG = os.path.join(HERE, 'catalog.json')
OUT_EVIDENCE = os.path.join(HERE, 'academy_evidence.json')
OUT_SVG = os.path.join(HERE, 'academy_graph.svg')
OUT_MD = os.path.join(HERE, 'ACADEMY.md')
STATUS = 'REVIEW_REQUIRED (coach)'
LEVEL_RANK = {'L1': 1, 'L2': 2, 'L3': 3}
RE_MASTER = re.compile(r'^E2AL-\d{3}$')
RE_NEW = re.compile(r'^E2AL-N\d{2}$')
RE_SLUG = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
GENERIC_CH = re.compile(r'^(INTRO|INTRODUCTION|COMMON( DEFENSIVE)? MISTAKES|TEN COMMON MISTAKES|KEY (TAKEAWAYS|PRINCIPLES)|'
                        r'SUMMARY|FINAL SUMMARY|COMPLETE .*|.*POSSESSIONS?( AND SUMMARY)?|GAME SITUATIONS|'
                        r'PRACTICAL GAME SITUATIONS|THE SIX PRINCIPLES)$')
EVIDENCE_TERMS = {
    'pick-and-roll': r'pick and roll|ball screen', 'help': r'\bhelp', 'rotation': r'rotat', 'closeout': r'close ?out',
    'zone': r'\bzone', 'trap': r'\btrap', 'press': r'\bpress\b', 'screen': r'screen', 'low-man': r'low man',
    'switch': r'switch', 'spacing': r'spacing', 'backdoor': r'backdoor|back door', 'drive-and-kick': r'drive and kick|kick out',
    'extra-pass': r'extra pass', 'high-post': r'high post', 'short-corner': r'short corner', 'overload': r'overload',
    'hedge-show': r'hedge|\bshow', 'box-out': r'box.?out', 'mismatch': r'mismatch', 'denial': r'\bden(y|ial)',
    'give-and-go': r'give.and.go|pass and cut', 'advantage': r'advantage', 'post': r'\bpost\b',
}


def load(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path) as f:
        return json.load(f)


def title_case(s):
    small = {'and', 'or', 'the', 'a', 'of', 'vs', 'to', 'in', 'on', 'with', 'after', 'into', 'as'}
    w = s.lower().split()
    return ' '.join(x if (i and x in small) else (x.upper() if x in ('pnr', 'dho') else x[:1].upper() + x[1:])
                    for i, x in enumerate(w))


def objectives_from_chapters(chs):
    topics = [c['title'] for c in chs if not GENERIC_CH.match(c['title'].strip())]
    objs = []
    for i, t in enumerate(topics[:4]):
        verb = 'Explain' if i == 0 else 'Recognise and apply'
        objs.append('%s: %s' % (verb, title_case(t)))
    return objs


def lesson_level_map():
    lv = {}
    for mid, level, _name, lessons in S.MODULES:
        for l in lessons:
            lv[l] = (level, mid)
    return lv


def evidence(props_dir, registry):
    out = {'schema': 'e2a.learn.academy-evidence/v1',
           'source': 'term counts in episode.words of the master props (narration text); chapters.json titles',
           'props_dir': props_dir, 'episodes': {}}
    for f in sorted(glob.glob(os.path.join(props_dir, '[0-9][0-9][0-9].json'))):
        ep = 'E2AL-' + os.path.basename(f)[:3]
        with open(f) as fh:
            d = json.load(fh)
        t = ' '.join(w['text'] for w in d['episode']['words']).lower()
        out['episodes'][ep] = {'words': len(t.split()),
                               'version': registry.get(ep, {}).get('version'),
                               'terms': {k: len(re.findall(v, t)) for k, v in EVIDENCE_TERMS.items()
                                         if re.search(v, t)}}
    return out


# ------------------------------------------------------------------------------------------------------- assemble
def assemble():
    registry = {e['id']: e for e in load(REGISTRY, [])}
    chapters = load(CHAPTERS, {})
    packs = {l['id']: l for l in (lambda d: d['lessons'] if isinstance(d, dict) else d)(load(PACKS, []))}
    locs = load(LOCATIONS, {})
    inv = {k: v for k, v in locs.items() if isinstance(v, dict)}
    qmap = (load(QUESTIONS, {}) or {}).get('by_lesson', {})
    lv = lesson_level_map()
    spec_objs = {x['id']: x['objectives'] for x in (load(NEW_JSON, {}) or {}).get('lessons', [])}

    lessons = []
    for mid, level, _name, ids in S.MODULES:
        for lid in ids:
            if RE_MASTER.match(lid):
                cat, pre, concepts, ev = S.MASTERS[lid]
                pack = packs.get(lid)
                objs = list(pack['summary']['objectives']) if pack and pack.get('summary', {}).get('objectives') \
                    else objectives_from_chapters(chapters.get(lid, []))
                lessons.append({'id': lid, 'title': registry[lid]['title'], 'level': level, 'category': cat,
                                'module': mid, 'prerequisites': list(pre), 'concepts': list(concepts),
                                'competencies': [], 'objectives': objs, 'status': 'MASTER',
                                'objectives_source': 'lesson pack' if pack else 'chapters.json (auto-phrased)',
                                'prerequisite_evidence': ev, 'review': STATUS})
            else:
                n = S.NEW[lid]
                objs = spec_objs.get(lid) or list(n['objectives'])
                lessons.append({'id': lid, 'title': n['title'], 'level': level, 'category': n['category'],
                                'module': mid, 'prerequisites': list(n['prerequisites']),
                                'concepts': list(n['concepts']), 'competencies': [], 'objectives': objs,
                                'status': 'PLANNED', 'spec': 'docs/e2a-learn/academy/lessons/%s.md' % lid[5:],
                                'review': STATUS})
    # lesson status overrides: specs that are production candidates
    for l in lessons:
        if l['id'] in ('E2AL-N01', 'E2AL-N02'):
            l['status'] = 'CANDIDATE'
            l['note'] = 'Narrated pilot in production by the V005 lessons agent (spec %s)' % l['spec']
    # competencies per lesson: level competencies sharing a concept
    comp_by_level = {k: v for k, v in S.COMPETENCIES.items()}
    for l in lessons:
        l['competencies'] = [c[0] for c in comp_by_level[l['level']] if set(c[3]) & set(l['concepts'])]

    durations = {}
    for lid in S.MASTERS:
        d = inv.get(lid, {}).get('duration_s') or registry[lid].get('duration_s')
        durations[lid] = round(float(d), 1) if d else None
    for lid in S.NEW:
        durations[lid] = 240.0  # planned 3:30-5:00

    levels = []
    for L in S.LEVELS:
        mods = [{'id': m, 'name': name, 'lessons': list(ids)} for m, lev, name, ids in S.MODULES if lev == L['id']]
        ids = [x for m in mods for x in m['lessons']]
        watch_h = sum(durations[x] or 0 for x in ids) / 3600.0
        est = round((watch_h * 3.0 + 1.0) * 2) / 2  # watch x3 (rewatch, quiz, reflection) + 1 h final exam
        levels.append({'id': L['id'], 'name': L['name'], 'objective': L['objective'],
                       'prerequisites': list(L['prerequisites']),
                       'competencies': [{'id': c[0], 'name': c[1], 'description': c[2], 'concepts': list(c[3])}
                                        for c in S.COMPETENCIES[L['id']]],
                       'modules': mods, 'est_hours': est,
                       'est_hours_formula': 'video minutes x3 (watch, rewatch, quiz) + 1 h final assessment; '
                                            'planned lessons counted at 4:00',
                       'masters': sum(1 for x in ids if RE_MASTER.match(x)),
                       'new_lessons': sum(1 for x in ids if RE_NEW.match(x)),
                       'final_assessment': L['final_assessment']})

    gaps = []
    for lid, n in S.NEW.items():
        gaps.append({'level': n['level'], 'topic': n['title'], 'category': n['category'], 'why': n['why'],
                     'proposed_lesson': lid})
    for lvl, cat, topic, why in getattr(S, 'EXTRA_GAPS', []):
        gaps.append({'level': lvl, 'topic': topic, 'category': cat, 'why': why, 'proposed_lesson': None,
                     'status': 'BACKLOG'})
    gaps.append({'level': 'L1', 'topic': 'Category coverage', 'category': 'A,F,G',
                 'why': 'Of the 60 masters 0 are category A (IQ fundamentals), 0 F (positions) and 0 G (mindset); '
                        '28 are zone or press lessons.', 'proposed_lesson': None})

    academy = {'schema': 'e2a.learn.academy/v1', 'status': STATUS,
               'classification_rule': 'Level by knowledge required (see academy_src.py docstring); prerequisites = '
                                      'lessons whose knowledge the narration assumes without teaching it.',
               'levels': levels, 'lessons': sorted(lessons, key=lambda l: l['id']), 'gaps': gaps}

    # catalog
    order = {x: i + 1 for i, x in enumerate(x for _m, _l, _n, ids in S.MODULES for x in ids)}
    needed_by = {}
    for l in lessons:
        for p in l['prerequisites']:
            needed_by.setdefault(p, []).append(l['id'])
    qs = qmap
    items = []
    for l in sorted(lessons, key=lambda l: order[l['id']]):
        lid = l['id']
        pack = packs.get(lid)
        if RE_MASTER.match(lid):
            loc = locs.get(lid, {})
            chs = [c['title'] for c in chapters.get(lid, []) if not GENERIC_CH.match(c['title'])]
            desc = (' '.join(pack['summary']['principles'][:2]) if pack and pack.get('summary', {}).get('principles')
                    else 'Masterclass: ' + ', '.join(title_case(c) for c in chs[:5]) + '.')
            video = loc.get('master') or loc.get('version_folder') or 'NOT_RENDERED'
            resources = {'chapters': 'docs/e2a-learn/pilot-resources/chapters.json#%s' % lid}
            if pack:
                resources['lesson_pack'] = 'docs/e2a-learn/pilot-resources/out/%s.json' % lid
                resources['diagrams'] = ['docs/e2a-learn/pilot-resources/out/%s_drill%d.svg' % (lid, i + 1)
                                         for i in range(len(pack.get('drills', [])))]
            thumb = loc.get('thumbnail')
            version = loc.get('version')
        else:
            n = S.NEW[lid]
            desc = n['why'] + ' ' + n['differs']
            video, thumb, version = 'NOT_RENDERED', None, None
            resources = {'spec': 'docs/e2a-learn/academy/lessons/%s.md' % lid[5:]}
        items.append({'id': lid, 'title': l['title'], 'description': desc, 'category': l['category'],
                      'level': l['level'], 'module': l['module'], 'duration_s': durations[lid]
                      if RE_MASTER.match(lid) else None, 'planned_duration_s': None if RE_MASTER.match(lid) else
                      [210, 300], 'language': 'en', 'thumbnail': thumb, 'objectives': l['objectives'],
                      'order': order[lid], 'related': sorted(set(l['prerequisites']) | set(needed_by.get(lid, []))),
                      'resources': resources, 'questions': sorted(qs.get(lid, [])), 'video_location': video,
                      'current_version': version,
                      'master_in_project_folder': bool(RE_MASTER.match(lid) and locs.get(lid, {}).get('master')),
                      'master_note': (None if not RE_MASTER.match(lid) or locs.get(lid, {}).get('master') else
                                      locs.get(lid, {}).get('inventory_master_location') or
                                      'master file not in the version folder (see ENTREGA)'),
                      'publication_status': 'UNPUBLISHED',
                      'access': 'FREE_DEMO' if lid in S.FREE_DEMO else 'MEMBERS',
                      'access_note': 'FREE_DEMO is a PROPOSAL for the owner' if lid in S.FREE_DEMO else None,
                      'status': l['status']})
    catalog = {'schema': 'e2a.learn.catalog/v1', 'status': STATUS,
               'note': 'All items UNPUBLISHED; FREE_DEMO = proposal only (owner decides); no prices (TBD).',
               'items': items}
    return academy, catalog, registry, chapters


# ------------------------------------------------------------------------------------------------------- validate
def validate(academy, catalog, registry, chapters, concept_ids):
    E = []
    lessons = {l['id']: l for l in academy['lessons']}
    masters = [x for x in lessons if RE_MASTER.match(x)]
    if sorted(masters) != sorted(registry):
        E.append('masters mapped %d != registry %d (missing %s)' % (len(masters), len(registry),
                                                                 sorted(set(registry) - set(masters))))
    seen = {}
    for L in academy['levels']:
        for m in L['modules']:
            for x in m['lessons']:
                if x in seen:
                    E.append('%s listed twice (%s, %s)' % (x, seen[x], m['id']))
                seen[x] = m['id']
    if set(seen) != set(lessons):
        E.append('modules and lessons differ: %s' % sorted(set(seen) ^ set(lessons)))
    pos = {x: i for i, x in enumerate(x for L in academy['levels'] for m in L['modules'] for x in m['lessons'])}
    for l in lessons.values():
        w = 'lesson %s' % l['id']
        if l['category'] not in 'ABCDEFG' or len(l['category']) != 1:
            E.append('%s: category %r' % (w, l['category']))
        if not l['objectives']:
            E.append('%s: no objectives' % w)
        if not l['concepts']:
            E.append('%s: no concepts' % w)
        if not l['competencies']:
            E.append('%s: no competency' % w)
        for c in l['concepts']:
            if c not in concept_ids:
                E.append('%s: unknown concept %s' % (w, c))
        for p in l['prerequisites']:
            if p not in lessons:
                E.append('%s: prerequisite %s does not exist' % (w, p))
                continue
            if p == l['id']:
                E.append('%s: self prerequisite' % w)
            if LEVEL_RANK[lessons[p]['level']] > LEVEL_RANK[l['level']]:
                E.append('%s (%s): prerequisite %s is %s' % (w, l['level'], p, lessons[p]['level']))
            if pos[p] > pos[l['id']]:
                E.append('%s: prerequisite %s comes later in the recommended order' % (w, p))
    # cycles
    state = {}

    def dfs(n, stack):
        state[n] = 1
        for p in lessons[n]['prerequisites']:
            if p not in lessons:
                continue
            if state.get(p) == 1:
                E.append('cycle: %s' % ' -> '.join(stack + [p]))
            elif not state.get(p):
                dfs(p, stack + [p])
        state[n] = 2
    for n in lessons:
        if not state.get(n):
            dfs(n, [n])
    for L in academy['levels']:
        for c in L['competencies']:
            for k in c['concepts']:
                if k not in concept_ids:
                    E.append('competency %s: unknown concept %s' % (c['id'], k))
        if L['final_assessment'] != 'EXAM-' + L['id']:
            E.append('level %s: final assessment %s' % (L['id'], L['final_assessment']))
    # new lessons: overlap chapters must exist; titles must not duplicate a master title
    titles = {registry[m]['title'].lower() for m in registry}
    for lid, n in S.NEW.items():
        if n['title'].lower() in titles:
            E.append('%s duplicates a master title' % lid)
        for ep, ch in n['overlap']:
            if ch not in [c['title'] for c in chapters.get(ep, [])]:
                E.append('%s: overlap chapter %r not in %s' % (lid, ch, ep))
        if lessons[lid]['level'] != n['level'] or lessons[lid]['module'] != n['module']:
            E.append('%s: level/module in NEW (%s/%s) differs from MODULES (%s/%s)' % (
                lid, n['level'], n['module'], lessons[lid]['level'], lessons[lid]['module']))
    # catalog
    ids = [i['id'] for i in catalog['items']]
    if sorted(ids) != sorted(lessons):
        E.append('catalog ids differ from academy lessons')
    demo = [i['id'] for i in catalog['items'] if i['access'] == 'FREE_DEMO']
    if not 5 <= len(demo) <= 10:
        E.append('FREE_DEMO proposal must hold 5-10 lessons (%d)' % len(demo))
    for i in catalog['items']:
        if i['publication_status'] != 'UNPUBLISHED':
            E.append('catalog %s: must stay UNPUBLISHED' % i['id'])
        if i['access'] not in ('FREE_DEMO', 'MEMBERS'):
            E.append('catalog %s: access %r' % (i['id'], i['access']))
        if RE_NEW.match(i['id']) and i['video_location'] != 'NOT_RENDERED':
            E.append('catalog %s: new lesson must be NOT_RENDERED' % i['id'])
        if RE_MASTER.match(i['id']) and not i['video_location'].startswith('/mnt/project-files/'):
            E.append('catalog %s: master location must be a private project-folder path' % i['id'])
    return E


def all_concept_ids():
    c = load(CONCEPTS, {})
    return {x['id'] for x in c.get('concepts', [])} | {x[0] for x in S.ACADEMY_CONCEPTS}


def academy_concepts_block(academy):
    teach = {}
    for l in academy['lessons']:
        for c in l['concepts']:
            teach.setdefault(c, []).append(l['id'])
    lv = {'Foundation', 'Intermediate', 'Advanced'}
    out = []
    for cid, name, cat, level, summary, kps, gl in S.ACADEMY_CONCEPTS:
        assert RE_SLUG.match(cid) and level in lv, cid
        out.append({'id': cid, 'name': name, 'category': cat, 'level': level, 'summary': summary,
                    'key_points': list(kps), 'glossary': list(gl),
                    'episodes': sorted(x for x in teach.get(cid, []) if RE_MASTER.match(x)),
                    'planned_lessons': sorted(x for x in teach.get(cid, []) if RE_NEW.match(x)),
                    'source': 'academy (V005)', 'status': STATUS})
    return out


ACADEMY_CONCEPTS_NOTE = ('Concepts added by the V005 academy agent for the E2A Learn academic structure. Kept in a '
                         'separate array because content_build.py requires every entry of `concepts` to be taught by '
                         'an existing pilot lesson pack; consumers should use concepts + academy_concepts. '
                         'Source: docs/e2a-learn/academy/academy_src.py.')
OUT_AC = os.path.join(HERE, 'academy_concepts.json')


def write_concepts(academy):
    """academy_concepts.json (read by content_build.py build) + the same block in content/concepts.json."""
    c = load(CONCEPTS)
    existing = {x['id'] for x in c['concepts']}
    block = academy_concepts_block(academy)
    clash = existing & {x['id'] for x in block}
    if clash:
        raise SystemExit('academy concept ids clash with existing ones: %s' % sorted(clash))
    dump(OUT_AC, {'schema': 'e2a.learn.academy-concepts/v1', 'note': ACADEMY_CONCEPTS_NOTE, 'concepts': block})
    c['academy_concepts'] = block
    c['academy_concepts_note'] = ACADEMY_CONCEPTS_NOTE
    with open(CONCEPTS, 'w') as f:  # same format as content_build.write_json
        json.dump(c, f, indent=1, ensure_ascii=False)
        f.write('\n')


def lint_new_json():
    """lessons_new.json (if present) must agree with academy_src.NEW."""
    d = load(NEW_JSON)
    if not d:
        return []
    E = []
    got = {x['id']: x for x in d.get('lessons', [])}
    for lid, n in S.NEW.items():
        if lid in got:
            g = got[lid]
            for k in ('level', 'category', 'title'):
                if g.get(k) != n[k]:
                    E.append('lessons_new.json %s: %s %r != %r' % (lid, k, g.get(k), n[k]))
    return E


# ------------------------------------------------------------------------------------------------------- svg
def svg(academy):
    import graph_svg
    return graph_svg.render(academy)


def dump(path, obj):
    with open(path, 'w') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write('\n')


def import_inputs(argv):
    """Snapshot other agents' data into this folder (provenance recorded), so build stays reproducible:
    --inventory inventory.json (durations, versions, master locations) and --bank bank.json (question ids)."""
    locs = load(LOCATIONS, {})
    if '--inventory' in argv:
        p = argv[argv.index('--inventory') + 1]
        inv = load(p)
        for v in inv['videos']:
            e = locs.setdefault(v['id'], {})
            e['duration_s'] = v.get('duration_s')
            e['inventory_version'] = v.get('current_version')
            e['inventory_master_location'] = v.get('master_location')
        locs['_inventory_source'] = {'path': 'docs/e2a-learn/inventory/inventory.json (V005 inventory agent)',
                                     'generated': inv.get('generated')}
        dump(LOCATIONS, locs)
    if '--bank' in argv:
        p = argv[argv.index('--bank') + 1]
        bank = load(p)
        by = {}
        for q in bank['questions']:
            for lid in q.get('lessons', []):
                by.setdefault(lid, []).append(q['id'])
        dump(QUESTIONS, {'schema': 'e2a.learn.questions-by-lesson/v1',
                         'source': 'docs/e2a-learn/assessments/bank.json (V005 assess agent), %d questions'
                                   % len(bank['questions']),
                         'by_lesson': {k: sorted(v) for k, v in sorted(by.items())}})


def main(argv):
    cmd = argv[1] if len(argv) > 1 else 'check'
    if cmd == 'import':
        import_inputs(argv)
        cmd = 'build'
    academy, catalog, registry, chapters = assemble()
    concept_ids = all_concept_ids()
    E = validate(academy, catalog, registry, chapters, concept_ids) + lint_new_json()
    if cmd == 'build':
        if E:
            print('\n'.join('ERROR ' + e for e in E))
            raise SystemExit('build refused: %d errors' % len(E))
        props = argv[argv.index('--props') + 1] if '--props' in argv else ('/tmp/learnreg/props_latest' if os.path.isdir('/tmp/learnreg/props_latest') else '/tmp/learnreg/props_cur')
        if os.path.isdir(props):
            dump(OUT_EVIDENCE, evidence(props, registry))
        dump(OUT_ACADEMY, academy)
        dump(OUT_CATALOG, catalog)
        write_concepts(academy)
        with open(OUT_SVG, 'w') as f:
            f.write(svg(academy))
        import academy_md
        with open(OUT_MD, 'w') as f:
            f.write(academy_md.render(academy, catalog))
    elif cmd == 'check':
        for path, built in ((OUT_ACADEMY, academy), (OUT_CATALOG, catalog)):
            if load(path) != json.loads(json.dumps(built)):
                E.append('%s is stale: rerun `build_academy.py build`' % os.path.basename(path))
        import academy_md
        for path, txt in ((OUT_SVG, svg(academy)), (OUT_MD, academy_md.render(academy, catalog))):
            if not os.path.exists(path) or open(path).read() != txt:
                E.append('%s is stale: rerun build' % os.path.basename(path))
        c = load(CONCEPTS, {})
        if c.get('academy_concepts') != json.loads(json.dumps(academy_concepts_block(academy))):
            E.append('concepts.json academy_concepts is stale: rerun build')
        if E:
            print('\n'.join('ERROR ' + e for e in E))
            raise SystemExit(1)
    n_new = sum(1 for l in academy['lessons'] if RE_NEW.match(l['id']))
    print('%s: %d lessons (%d masters + %d new), %d modules, levels %s, %d academy concepts, catalog %d items '
          '(%d FREE_DEMO proposal); errors: none' % (
              cmd, len(academy['lessons']), len(academy['lessons']) - n_new, n_new,
              sum(len(L['modules']) for L in academy['levels']),
              ' '.join('%s=%d+%d/%sh' % (L['id'], L['masters'], L['new_lessons'], L['est_hours'])
                       for L in academy['levels']),
              len(S.ACADEMY_CONCEPTS), len(catalog['items']),
              sum(1 for i in catalog['items'] if i['access'] == 'FREE_DEMO')))


if __name__ == '__main__':
    main(sys.argv)
