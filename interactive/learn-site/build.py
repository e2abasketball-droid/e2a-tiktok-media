#!/usr/bin/env python3
"""E2A Learn SITE (V005): the 2-section commercial prototype (LEARN + CERTIFICATIONS) as ONE offline HTML file.

Reads the data contracts of the V005 session (docs: /tmp/v005/CONTRACTS.md, copied in README.md) with graceful
fallback: a missing source is a warning and a LABELLED empty state / fallback in the UI, never a silent gap.
Every cross-reference (lesson ids, concept ids, question ids, situation ids, glossary ids, exam pools) is validated and
the build FAILS (exit 1) on any broken link.

Sources (all paths are arguments; defaults are relative to the repository root):
  --registry    docs/e2a-learn/E2A_LEARN_REGISTRY.json          60 masters (V004 registry, versions may be stale)
  --inventory   docs/e2a-learn/inventory/inventory.json          contract 1 (current versions, durations, issues)
  --academy     docs/e2a-learn/academy/academy.json              contract 2 (levels, modules, lessons)
  --catalog     docs/e2a-learn/academy/catalog.json              contract 2 (platform catalog, owner brief 9.1)
  --bank        docs/e2a-learn/assessments/bank.json             contract 3 (question bank)
  --exams       docs/e2a-learn/assessments/exams.json            contract 3 (3 certification blueprints)
  --situations  interactive/learn-situations/situations.json     contract 4
  --lessons     docs/e2a-learn/pilot-resources/out/lessons.json  lesson packs (schema e2a.learn.lesson/v2) + drill SVGs
  --chapters    docs/e2a-learn/pilot-resources/chapters.json     chapter cards (real timecodes of the V004 masters)
  --content     docs/e2a-learn/content/                          glossary / concepts / assessments (practice) .json
  --media-probe docs/e2a-learn/platform/media_probe.json         ffprobe of current masters (real durations)

Reused from interactive/learn-platform/build.py (V2 platform): load_json, scope_svg, the V validator and the logo
downscaler are imported from there (single source of truth). The certification form rules (pass %, retakes,
anti-guessing) mirror the Innovation Lab tools/lab/learnlab/certify.py (owner decision pending).

Usage:
  python3 -I interactive/learn-site/build.py                       # validate + dist/e2a-learn-site.html + site.json
  python3 -I interactive/learn-site/build.py --check               # validate only
  python3 -I interactive/learn-site/build.py --academy X --bank Y ... --out FILE
"""
import argparse, importlib.util, json, re, sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_spec = importlib.util.spec_from_file_location('learn_platform_build', ROOT / 'interactive' / 'learn-platform' / 'build.py')
LP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LP)  # reuse: V, load_json, scope_svg, logo_data_uri, THEMES, IQ_CONCEPT_ALIASES

MAX_BYTES = 4 * 1024 * 1024
LEVELS = [('L1', 'Foundation'), ('L2', 'Intermediate'), ('L3', 'Advanced')]
LEVEL_IDS = [l for l, _ in LEVELS]
CATEGORIES = [('A', 'IQ fundamentals'), ('B', 'Individual offense'), ('C', 'Team offense'),
              ('D', 'Individual defense'), ('E', 'Team defense'), ('F', 'Positions'),
              ('G', 'Collective intelligence & mindset')]
CAT_IDS = [c for c, _ in CATEGORIES]
PACK_LEVEL = {'Beginner': 'L1', 'Foundation': 'L1', 'Intermediate': 'L2', 'Advanced': 'L3'}
THEME_CATEGORY = {  # FALLBACK only (labelled "provisional") until academy.json maps every lesson
    'Ataque: acciones y principios': 'C', 'Ataque a zonas y mixtas': 'C', 'Defensas zonales y mixtas': 'E',
    'Presión / trampas (defensa)': 'E', 'Press break (ataque a presión)': 'C',
    'Defensa individual y principios': 'E', 'Pick and roll / handoff': 'C'}
LESSON_RE = re.compile(r'^E2AL-(\d{3}|N\d{2})$')
STATUSES = {'MASTER', 'CANDIDATE', 'PLANNED'}
ACCESS = {'FREE_DEMO', 'MEMBERS'}
QTYPES = {'mcq', 'multi', 'order', 'hotspot', 'error_spot', 'decision', 'diagram', 'animation'}
# Fallback certification rules = Innovation Lab certify.py PASS_RULES (owner decision pending)
LAB_RULES = {'L1': {'n_items': 8, 'pass_pct': 80, 'requires': None},
             'L2': {'n_items': 10, 'pass_pct': 75, 'requires': 'L1'},
             'L3': {'n_items': 10, 'pass_pct': 70, 'requires': 'L2'}}
CERT_RULES = {'min_s_per_item': 4.0, 'retake_wait_h': 24, 'retake_max_30d': 3,
              'disclaimer': 'Internal E2A Basketball learning certificate. Not an official, federation, FIBA or '
                            'coaching-licence qualification. Paying never guarantees a certificate.'}
# DEMO plans for the entitlement model (prices are OWNER DECISIONS: always "TBD"). See docs/e2a-learn/platform/.
PLANS = [
    {'id': 'free', 'name': 'Free demo', 'price': 'TBD (free)', 'entitlements': [
        {'product': 'LEARN', 'scope': 'FREE_DEMO'}, {'product': 'PRACTICE', 'scope': 'FREE_DEMO'}]},
    {'id': 'learn_monthly', 'name': 'Learn monthly', 'price': 'TBD / month', 'entitlements': [
        {'product': 'LEARN', 'scope': 'ALL'}, {'product': 'PRACTICE', 'scope': 'ALL'}]},
    {'id': 'learn_annual', 'name': 'Learn annual', 'price': 'TBD / year', 'entitlements': [
        {'product': 'LEARN', 'scope': 'ALL'}, {'product': 'PRACTICE', 'scope': 'ALL'},
        {'product': 'CERT_ATTEMPT', 'level': 'L1', 'attempts': 1}]},
    {'id': 'cert_pack', 'name': 'Certification attempt (per level)', 'price': 'TBD / attempt', 'entitlements': [
        {'product': 'CERT_ATTEMPT', 'level': 'ANY', 'attempts': 1}]},
]


def load(path, v, label):
    if path is None:
        return None
    return LP.load_json(Path(path), v, label)


def schema_list(doc, schema, key, v, label):
    """Return the list under key if the doc has the expected schema, else None (+ error)."""
    if doc is None:
        return None
    if not isinstance(doc, dict) or not isinstance(doc.get(key), list):
        v.err(f'{label}: expected an object with a "{key}" list'); return None
    if doc.get('schema') != schema:
        v.err(f'{label}: schema must be {schema!r} (got {doc.get("schema")!r})'); return None
    return doc[key]


def txt(x):
    return x.strip() if isinstance(x, str) else ''


def build(src, svg_dir, bank_dir=None):
    """src: dict of loaded documents (None = missing). Returns (site, errors, warnings)."""
    v = LP.V()
    srcs = {}

    def st(name, state, count=None, note=''):
        srcs[name] = {'state': state, 'count': count, 'note': note}

    # ---------------- base lists ----------------
    registry = src.get('registry') or []
    reg = {e['id']: e for e in registry if isinstance(e, dict) and isinstance(e.get('id'), str)}
    st('registry', 'loaded' if reg else 'missing', len(reg), 'V004 registry; versions may be older than the current masters')
    inv_list = schema_list(src.get('inventory'), 'e2a.learn.inventory/v1', 'videos', v, 'inventory')
    inv = {x['id']: x for x in v.unique(inv_list, 'inventory')} if inv_list is not None else {}
    st('inventory', 'loaded' if inv_list is not None else 'missing', len(inv) if inv_list is not None else None)
    ac = src.get('academy')
    ac_levels = schema_list(ac, 'e2a.learn.academy/v1', 'levels', v, 'academy')
    ac_lessons = {x['id']: x for x in v.unique(ac.get('lessons', []), 'academy.lessons')} if ac_levels is not None else {}
    st('academy', 'loaded' if ac_levels is not None else 'missing', len(ac_lessons) if ac_levels is not None else None)
    cat_list = schema_list(src.get('catalog'), 'e2a.learn.catalog/v1', 'items', v, 'catalog')
    cat = {x['id']: x for x in v.unique(cat_list, 'catalog')} if cat_list is not None else {}
    st('catalog', 'loaded' if cat_list is not None else 'missing', len(cat) if cat_list is not None else None)
    packs_doc = src.get('lessons')
    packs = {}
    if packs_doc is not None:
        if packs_doc.get('schema') != 'e2a.learn.lesson/v2':
            v.err('lessons: schema must be e2a.learn.lesson/v2')
        else:
            packs = {x['id']: x for x in v.unique(packs_doc.get('lessons', []), 'lessons')}
    st('lesson_packs', 'loaded' if packs_doc is not None else 'missing', len(packs))
    chapters = src.get('chapters') or {}
    st('chapters', 'loaded' if chapters else 'missing', sum(len(c) for c in chapters.values()) if chapters else None,
       'V004 chapter cards (real timecodes of those masters)')
    probe = {e['id']: e for e in (src.get('media_probe') or {}).get('episodes', [])}
    st('media_probe', 'loaded' if probe else 'missing', len(probe))
    content = src.get('content') or {}
    gl_list = schema_list(content.get('glossary'), 'e2a.learn.glossary/v1', 'terms', v, 'glossary')
    co_list = schema_list(content.get('concepts'), 'e2a.learn.concepts/v1', 'concepts', v, 'concepts')
    pa_list = schema_list(content.get('assessments'), 'e2a.learn.assessments/v1', 'assessments', v, 'practice')
    gl = {t['id']: t for t in v.unique(gl_list or [], 'glossary')}
    if co_list is not None and isinstance(content['concepts'].get('academy_concepts'), list):
        co_list = co_list + [dict(c, academy=True) for c in content['concepts']['academy_concepts']]  # V005 academy extension
    co = {c['id']: c for c in v.unique(co_list or [], 'concepts')}
    st('glossary', 'loaded' if gl_list is not None else 'missing', len(gl) if gl_list is not None else None)
    st('concepts', 'loaded' if co_list is not None else 'missing', len(co) if co_list is not None else None)
    bank_list = schema_list(src.get('bank'), 'e2a.learn.qbank/v1', 'questions', v, 'bank')
    bank = {q['id']: q for q in v.unique(bank_list or [], 'bank')}
    st('bank', 'loaded' if bank_list is not None else 'missing', len(bank) if bank_list is not None else None)
    ex_doc = src.get('exams')
    ex_list = None
    if ex_doc is not None:
        if not isinstance(ex_doc, dict) or not isinstance(ex_doc.get('exams'), list):
            v.err('exams: expected an object with an "exams" list')
        else:
            ex_list = v.unique(ex_doc['exams'], 'exams')
    sit_list = schema_list(src.get('situations'), 'e2a.learn.situation/v1', 'situations', v, 'situations')
    sits = {s['id']: s for s in v.unique(sit_list or [], 'situations')}
    st('situations', 'loaded' if sit_list is not None else 'missing', len(sits) if sit_list is not None else None)

    # ---------------- lesson universe ----------------
    ids = set(cat) | set(ac_lessons) | set(inv) | set(reg)
    for lid in sorted(ids):
        if not LESSON_RE.match(lid):
            v.err(f'lesson id {lid!r}: must be E2AL-NNN or E2AL-Nnn')
    known = {i for i in ids if LESSON_RE.match(i)}
    for lid in packs:
        if lid not in known:
            v.err(f'lesson pack {lid}: no catalog/academy/inventory/registry entry')

    def ref_lessons(where, lst):
        if not isinstance(lst, list):
            v.err(f'{where}: must be a list of lesson ids'); return []
        bad = [x for x in lst if x not in known]
        for x in bad:
            v.err(f'{where}: unknown lesson {x!r}')
        return [x for x in lst if x in known]

    def ref_concepts(where, lst):
        if not isinstance(lst, list):
            v.err(f'{where}: concepts must be a list'); return []
        if co_list is None:
            if lst:
                v.warn(f'{where}: concepts not checked (concepts.json missing)')
            return list(lst)
        for c in lst:
            if c not in co:
                v.err(f'{where}: unknown concept {c!r}')
        return [c for c in lst if c in co]

    # ---------------- levels (academy or fallback) ----------------
    levels = []
    if ac_levels is not None:
        seen = set()
        for i, L in enumerate(ac_levels):
            if not isinstance(L, dict) or L.get('id') not in LEVEL_IDS:
                v.err(f'academy.levels[{i}]: id must be one of {LEVEL_IDS}'); continue
            if L['id'] in seen:
                v.err(f'academy.levels: duplicate {L["id"]}'); continue
            seen.add(L['id'])
            mods = []
            for m in L.get('modules', []):
                mods.append({'id': txt(m.get('id')), 'name': txt(m.get('name')) or m.get('id'),
                             'lessons': ref_lessons(f'academy {L["id"]} module {m.get("id")}', m.get('lessons', []))})
            comps = []
            for c in L.get('competencies', []):
                comps.append({'id': c.get('id'), 'name': txt(c.get('name')), 'description': txt(c.get('description')),
                              'concepts': ref_concepts(f'academy {L["id"]} competency {c.get("id")}', c.get('concepts', []))})
            levels.append({'id': L['id'], 'name': txt(L.get('name')) or dict(LEVELS)[L['id']],
                           'objective': txt(L.get('objective')), 'prerequisites': L.get('prerequisites', []),
                           'est_hours': L.get('est_hours'), 'modules': mods, 'competencies': comps,
                           'final_assessment': L.get('final_assessment'), 'source': 'academy'})
    if not levels:
        levels = [{'id': l, 'name': n, 'objective': '', 'prerequisites': [], 'est_hours': None, 'modules': [],
                   'competencies': [], 'final_assessment': None, 'source': 'fallback'} for l, n in LEVELS]
    levels.sort(key=lambda L: L['id'])

    # ---------------- lessons ----------------
    lessons = []
    for lid in sorted(known):
        c, a, i, r, p = cat.get(lid, {}), ac_lessons.get(lid, {}), inv.get(lid, {}), reg.get(lid, {}), packs.get(lid)
        prov = {}

        def pick(field, *cands):
            for name, val in cands:
                if val not in (None, '', []):
                    prov[field] = name
                    return val
            prov[field] = None
            return None
        title = pick('title', ('catalog', c.get('title')), ('academy', a.get('title')), ('inventory', i.get('title')),
                     ('registry', r.get('title')), ('lesson pack', (p or {}).get('title')))
        if not title:
            v.err(f'{lid}: no title in any source'); continue
        level = pick('level', ('catalog', c.get('level')), ('academy', a.get('level')), ('inventory', i.get('level')),
                     ('lesson pack (provisional)', PACK_LEVEL.get((p or {}).get('level'))))
        if level is not None and level not in LEVEL_IDS:
            v.err(f'{lid}: level {level!r} must be one of {LEVEL_IDS}'); level = None
        category = pick('category', ('catalog', c.get('category')), ('academy', a.get('category')),
                        ('registry theme (provisional)', THEME_CATEGORY.get(r.get('theme'))))
        if category is not None and category not in CAT_IDS:
            v.err(f'{lid}: category {category!r} must be one of {CAT_IDS}'); category = None
        pr = probe.get(lid, {}).get('probe') or {}
        duration = pick('duration_s', ('media probe (current master)', pr.get('duration_s')),
                        ('inventory', i.get('duration_s')), ('catalog', c.get('duration_s')),
                        ('registry (V004)', r.get('duration_s')))
        version = pick('version', ('inventory', i.get('current_version')), ('catalog', c.get('current_version')), ('media probe', probe.get(lid, {}).get('current_version')),
                       ('registry (V004)', r.get('version')))
        status = a.get('status') or c.get('status') or ('MASTER' if (r or i) else 'PLANNED')
        if status not in STATUSES:
            v.err(f'{lid}: status {status!r} must be one of {sorted(STATUSES)}')
        access = c.get('access')
        if access is not None and access not in ACCESS:
            v.err(f'{lid}: access {access!r} must be one of {sorted(ACCESS)}'); access = None
        prov['access'] = 'catalog' if access else 'fallback (members)'
        prereq = ref_lessons(f'{lid} prerequisites', a.get('prerequisites') or (p or {}).get('prereq_ids') or [])
        if lid in prereq:
            v.err(f'{lid}: lists itself as a prerequisite')
        related = ref_lessons(f'{lid} related', c.get('related', []))
        concepts = ref_concepts(f'lesson {lid}', a.get('concepts') or (p or {}).get('concepts') or [])
        questions = c.get('questions', [])
        if not isinstance(questions, list):
            v.err(f'{lid}: questions must be a list'); questions = []
        for q in questions:
            if bank_list is None:
                v.warn(f'{lid}: question {q!r} not checked (bank.json missing)'); break
            if q not in bank:
                v.err(f'{lid}: unknown question {q!r}')
        questions = [q for q in questions if q in bank]
        # chapters: chapter cards are V004 timecodes; flag when the current version is newer
        chs = chapters.get(lid) or (p or {}).get('chapters') or []
        chs = [{'t': float(x['t']), 'title': txt(x.get('title'))} for x in chs if isinstance(x, dict) and 't' in x]
        for k in range(1, len(chs)):
            if chs[k]['t'] <= chs[k - 1]['t']:
                v.err(f'{lid}: chapters not in time order')
        if duration and chs and chs[-1]['t'] >= duration:
            v.warn(f'{lid}: last chapter at {chs[-1]["t"]}s is past the duration {duration}s (chapters from an older cut)')
        ch_note = ''
        if chs and r.get('version') and version and version != r.get('version'):
            ch_note = f'Chapter times are from {r.get("version")}; the current master is {version}: re-time before launch.'
        loc = c.get('video_location')
        video_state = 'NOT_RENDERED' if (loc == 'NOT_RENDERED' or status == 'PLANNED') else 'PRIVATE_MASTER_NOT_HOSTED'
        pack = None
        if p:
            drills = []
            for k, d in enumerate(p.get('drills', []), 1):
                f = svg_dir / f'{lid}_drill{k}.svg'
                if not f.exists():
                    v.err(f'{lid}: missing {f.name}'); continue
                drills.append({'name': d.get('name'), 'stage': d.get('stage'), 'objective': d.get('objective'),
                               'players': d.get('players'), 'space': d.get('space'),
                               'organization': d.get('organization'), 'development': d.get('development'),
                               'rules': d.get('rules', []), 'coaching': d.get('coaching_points', d.get('coaching', [])),
                               'svg': LP.scope_svg(f.read_text(encoding='utf-8'), f'{lid}d{k}-')})
            quiz = []
            for k, q in enumerate(p.get('quiz', []), 1):
                if not isinstance(q.get('answer'), int) or not 0 <= q['answer'] < len(q.get('options', [])):
                    v.err(f'{lid} quiz {k}: answer index out of range'); continue
                quiz.append({'situation': q['situation'], 'options': q['options'], 'answer': q['answer'], 'why': q.get('why', '')})
            pack = {'summary': p.get('summary', {}), 'drills': drills, 'quiz': quiz, 'status': p.get('status')}
        glossary_links = sorted({g for g, t in gl.items() if lid in t.get('episodes', [])})
        thumb = c.get('thumbnail')
        lessons.append({
            'id': lid, 'title': title, 'description': txt(c.get('description')) or txt(c.get('summary')),
            'level': level, 'category': category, 'module': a.get('module'), 'order': c.get('order'),
            'duration_s': duration, 'version': version, 'status': status, 'access': access or 'MEMBERS',
            'objectives': c.get('objectives') or a.get('objectives') or ((p or {}).get('summary') or {}).get('objectives') or [],
            'prerequisites': prereq, 'related': related, 'concepts': concepts, 'questions': questions,
            'competencies': a.get('competencies', []), 'glossary': glossary_links,
            'video': {'state': video_state, 'chapters': chs, 'chapters_note': ch_note,
                      'captions': bool((probe.get(lid) or {}).get('srt_in_version') or (probe.get(lid) or {}).get('srt_in_root'))},
            'thumbnail': bool(thumb), 'pack': pack, 'provenance': prov,
            'known_issues': [{'code': k.get('code'), 'severity': k.get('severity')} for k in i.get('known_issues', [])
                             if isinstance(k, dict)],
            'publication_status': c.get('publication_status', 'UNPUBLISHED'),
        })
    les_by_id = {l['id']: l for l in lessons}
    if not lessons:
        v.warn('no lessons in any source (empty LEARN library shown)')
    # free demo fallback (labelled): without catalog access data, the first lesson of each level is the free demo
    if not cat:
        for L in LEVEL_IDS:
            cand = sorted((l for l in lessons if l['level'] == L and l['status'] == 'MASTER' and l['pack']),
                          key=lambda l: l['id'])
            if cand:
                cand[0]['access'] = 'FREE_DEMO'; cand[0]['provenance']['access'] = 'fallback (first lesson pack of the level)'
    # modules fallback: per level, lessons grouped by category
    for L in levels:
        if not L['modules']:
            for cid, cname in CATEGORIES:
                ls = [l['id'] for l in lessons if l['level'] == L['id'] and l['category'] == cid]
                if ls:
                    L['modules'].append({'id': f'{L["id"]}-{cid}', 'name': cname, 'lessons': ls, 'fallback': True})

    # ---------------- glossary / concepts cross refs ----------------
    for t in gl.values():
        for x in t.get('related', []):
            if x not in gl and x not in co:
                v.err(f'glossary {t["id"]}: related {x!r} is not a glossary term or concept')
        for x in t.get('episodes', []):
            if x not in known:
                v.err(f'glossary {t["id"]}: unknown lesson {x!r}')
    for c in co.values():
        for x in c.get('lessons', []) + c.get('episodes', []):
            if x not in known:
                v.err(f'concept {c["id"]}: unknown lesson {x!r}')
        for g in c.get('glossary', []):
            if gl_list is not None and g not in gl:
                v.err(f'concept {c["id"]}: unknown glossary term {g!r}')

    # ---------------- situations ----------------
    situations = []
    for s in sits.values():
        w = f'situation {s["id"]}'
        if s.get('level') is not None and s['level'] not in LEVEL_IDS:
            v.err(f'{w}: level must be one of {LEVEL_IDS}')
        s_lessons = [x.get('lesson') if isinstance(x, dict) else x for x in s.get('lessons', [])]
        ref_lessons(f'{w} lessons', s_lessons)
        s_con = s.get('concepts', [])
        gl_as_concept = [c for c in s_con if c not in co and c in gl]
        for c in gl_as_concept:
            v.warn(f'{w}: {c!r} is a glossary term id used as a concept (contract 4 expects concept ids)')
        ref_concepts(w, [c for c in s_con if c not in gl_as_concept])
        ch = s.get('choices', [])
        if not ch or not any(x.get('quality') == 'best' for x in ch):
            v.err(f'{w}: needs choices with one "best"')
        situations.append({'id': s['id'], 'title': txt(s.get('title')), 'level': s.get('level'),
                           'prompt': txt(s.get('prompt')), 'lessons': s_lessons,
                           'concepts': s.get('concepts', []),
                           'choices': [{'id': x.get('id'), 'label': x.get('label'), 'quality': x.get('quality'),
                                        'why': x.get('why'), 'result': x.get('result')} for x in ch],
                           'source': s.get('source')})
    sit_by_id = {s['id']: s for s in situations}

    # ---------------- question bank ----------------
    questions = {}
    bank_doc = src.get('bank') if isinstance(src.get('bank'), dict) else {}
    proposed = bank_doc.get('proposed_concepts') or {}
    if isinstance(proposed, list):
        proposed = {(c.get('id') if isinstance(c, dict) else c): (c.get('name', '') if isinstance(c, dict) else '') for c in proposed}
    competencies = bank_doc.get('competencies') if isinstance(bank_doc.get('competencies'), dict) else {}
    for q in bank.values():
        w = f'question {q["id"]}'
        if q.get('level') not in LEVEL_IDS:
            v.err(f'{w}: level must be one of {LEVEL_IDS}')
        if q.get('type') not in QTYPES:
            v.err(f'{w}: type {q.get("type")!r} must be one of {sorted(QTYPES)}')
        ref_lessons(f'{w} lessons', q.get('lessons', []))
        q_prop = [c for c in q.get('concepts', []) if c in proposed and c not in co]
        for c in q_prop:
            v.warn(f'{w}: concept {c!r} is only PROPOSED by the bank (not yet in concepts.json)')
        ref_concepts(w, [c for c in q.get('concepts', []) if c not in q_prop])
        opts = q.get('options', [])
        if q.get('type') == 'order' and opts and all(isinstance(o.get('position'), int) for o in opts):
            if sorted(o['position'] for o in opts) != list(range(1, len(opts) + 1)):
                v.err(f'{w}: order positions must be 1..{len(opts)}')
            opts = sorted(opts, key=lambda o: o['position'])   # array order = correct sequence (UI contract)
        if len(opts) < 2 or not any(o.get('correct') is True for o in opts):
            v.err(f'{w}: needs >= 2 options and at least one correct')
        if q.get('type') in ('mcq', 'decision', 'error_spot', 'hotspot', 'diagram', 'animation') and \
                sum(1 for o in opts if o.get('correct') is True) != 1:
            v.err(f'{w}: single-answer type needs exactly one correct option')
        media = q.get('media') or {'kind': 'none'}
        svg = None

        def load_svg(ref):
            if ref.lstrip().startswith('<svg'):
                return LP.scope_svg(ref, f'q{len(questions)}-')
            for base in (bank_dir, svg_dir):
                f = (base / ref) if base and ref else None
                if f is not None and f.is_file():
                    return LP.scope_svg(f.read_text(encoding='utf-8'), f'q{len(questions)}-')
            v.err(f'{w}: svg media {ref!r} not found')
            return None
        ref = media.get('ref')
        if media.get('kind') == 'situation':
            if isinstance(ref, str) and ':' in ref:   # external source (e.g. IQV03:, LAB:): needs its own rendering
                if not media.get('svg'):
                    v.err(f'{w}: external situation {ref!r} has no "svg" rendering')
            elif sit_list is None:
                v.warn(f'{w}: situation {ref!r} not checked (situations.json missing)')
            elif ref not in sit_by_id:
                v.err(f'{w}: unknown situation {ref!r}')
            if media.get('svg'):
                svg = load_svg(media['svg'])
        elif media.get('kind') == 'svg':
            svg = load_svg(ref or '')
        elif media.get('kind') not in (None, 'none'):
            v.err(f'{w}: media kind {media.get("kind")!r} must be svg|situation|none')
        questions[q['id']] = {'id': q['id'], 'level': q.get('level'), 'type': q.get('type'), 'stem': txt(q.get('stem')),
                              'context': txt(q.get('context')), 'difficulty': q.get('difficulty'),
                              'lessons': q.get('lessons', []), 'concepts': q.get('concepts', []),
                              'competency': q.get('competency'),
                              'media': {'kind': media.get('kind', 'none'), 'ref': media.get('ref'), 'svg': svg},
                              'options': [{'id': o.get('id'), 'text': o.get('text') or o.get('target'), 'correct': bool(o.get('correct')),
                                           'why': o.get('why', '')} for o in opts],
                              'explanation': txt(q.get('explanation')), 'source': q.get('source'),
                              'review': q.get('review')}

    # ---------------- practice sets (V004 content assessments; LEARN-side checks) ----------------
    practice = []
    for a in v.unique(pa_list or [], 'practice'):
        lv = PACK_LEVEL.get(a.get('level'))
        items = []
        for k, it in enumerate(a.get('items', []), 1):
            if not isinstance(it.get('answer'), int) or not 0 <= it['answer'] < len(it.get('options', [])):
                v.err(f'practice {a["id"]} item {k}: answer index out of range'); continue
            if it.get('source') and it['source'] not in known:
                v.err(f'practice {a["id"]} item {k}: unknown source lesson {it["source"]!r}')
            items.append({'situation': it['situation'], 'options': it['options'], 'answer': it['answer'],
                          'why': it.get('why', ''), 'source': it.get('source')})
        practice.append({'id': a['id'], 'title': a.get('title'), 'level': lv, 'pass_mark': a.get('pass_mark', 0.7),
                         'concepts': ref_concepts(f'practice {a["id"]}', a.get('concepts', [])), 'items': items})
    st('practice', 'loaded' if pa_list is not None else 'missing', len(practice))

    # ---------------- certification exams ----------------
    exams = []
    if ex_list is not None:
        for e in ex_list:
            w = f'exam {e["id"]}'
            lv = e.get('level')
            if lv not in LEVEL_IDS:
                v.err(f'{w}: level must be one of {LEVEL_IDS}'); continue
            pool = list(e.get('questions') or e.get('pool') or [])
            lf = e.get('levels_from') if isinstance(e.get('levels_from'), dict) else None
            if not pool and lf:
                bad = [k for k in lf if k not in LEVEL_IDS]
                if bad:
                    v.err(f'{w}: levels_from has unknown levels {bad}')
                pool = [q for q in questions if questions[q]['level'] in lf]
            for sec in e.get('sections', []) or []:
                pool += list(sec.get('questions', []))
            if not pool and isinstance(e.get('pool_levels'), list):
                pool = [q for q in questions if questions[q]['level'] in e['pool_levels']]
            if not pool:
                pool = [q for q in questions if questions[q]['level'] == lv]
            for q in pool:
                if q not in questions:
                    v.err(f'{w}: unknown question {q!r}')
            pool = [q for q in dict.fromkeys(pool) if q in questions]
            n = e.get('n_items') or e.get('num_questions') or (e['items'] if isinstance(e.get('items'), int) else None) or len(pool)
            pp = e.get('pass_pct')
            if pp is None and isinstance(e.get('pass_mark'), (int, float)):
                pp = e['pass_mark'] * 100 if e['pass_mark'] <= 1 else e['pass_mark']
            if pp is None and isinstance(e.get('pass'), dict):
                pv = next((e['pass'][k] for k in ('overall_pct', 'overall', 'score_pct', 'pass_pct') if k in e['pass']), None)
                pp = pv * 100 if isinstance(pv, (int, float)) and pv <= 1 else pv
            if not isinstance(pp, (int, float)) or not 0 < pp <= 100:
                v.err(f'{w}: pass criteria missing (pass_pct / pass_mark / pass.overall)'); pp = LAB_RULES[lv]['pass_pct']
            if len(pool) < n:
                v.err(f'{w}: pool has {len(pool)} questions but the exam needs {n}')
            req = e.get('requires', e.get('prerequisite'))
            if req is not None and req not in LEVEL_IDS:
                req_ex = next((x for x in ex_list if x.get('id') == req), None)
                if req_ex is None:
                    v.err(f'{w}: requires/prerequisite {req!r} is neither a level id nor an exam id')
                req = req_ex.get('level') if req_ex else None
            crit = e.get('criteria') or (e.get('pass') if isinstance(e.get('pass'), dict) else None) or {}
            exams.append({'id': e['id'], 'level': lv,
                          'title': txt(e.get('title')) or txt(e.get('name')) or f'{dict(LEVELS)[lv]} certification',
                          'n_items': n, 'pass_pct': pp, 'requires': req, 'pool': pool, 'levels_from': lf,
                          'time_limit_min': e.get('time_limit_min') or e.get('minutes'),
                          'competency_min_pct': crit.get('competency_min_pct'),
                          'competency_rule_min_items': crit.get('competency_rule_min_items', 3),
                          'source': 'exams.json'})
        st('exams', 'loaded', len(exams))
    else:
        for lv, rule in LAB_RULES.items():
            pool = [q for q in questions if questions[q]['level'] == lv]
            exams.append({'id': f'FALLBACK-{lv}', 'level': lv, 'title': f'{dict(LEVELS)[lv]} certification',
                          'n_items': min(rule['n_items'], len(pool)), 'pass_pct': rule['pass_pct'],
                          'requires': rule['requires'], 'pool': pool, 'time_limit_min': None, 'levels_from': None,
                          'competency_min_pct': None, 'competency_rule_min_items': 3,
                          'source': 'fallback blueprint (Innovation Lab certify.py rules; owner decision pending)'})
        st('exams', 'missing', None, 'fallback blueprints from the lab rules')
    for L in levels:
        fa = L.get('final_assessment')
        if fa and ex_list is not None and fa not in {e['id'] for e in exams}:
            v.err(f'academy level {L["id"]}: final_assessment {fa!r} is not an exam id')

    site = {
        'schema': 'e2a.learn.site/v1', 'built': date.today().isoformat(),
        'positioning': 'Develop your Basketball IQ. Understand the game. Make better decisions.',
        'levels': levels, 'categories': [{'id': c, 'name': n} for c, n in CATEGORIES],
        'lessons': lessons, 'concepts': [{'id': c['id'], 'name': c.get('name'), 'summary': c.get('summary'),
                                          'key_points': c.get('key_points', []), 'lessons': c.get('lessons', []),
                                          'glossary': c.get('glossary', []), 'category': c.get('category')}
                                         for c in co.values()],
        'glossary': [{'id': t['id'], 'term': t.get('term'), 'definition': t.get('definition'),
                      'related': t.get('related', []), 'episodes': t.get('episodes', [])} for t in gl.values()],
        'questions': questions, 'exams': exams, 'competencies': competencies,
        'proposed_concepts': [{'id': k, 'name': n} for k, n in sorted(proposed.items())], 'practice': practice, 'situations': situations,
        'cert_rules': dict(CERT_RULES, exams_disclaimer=(ex_doc or {}).get('disclaimer') if isinstance(ex_doc, dict) else None), 'plans': PLANS, 'sources': srcs,
    }
    for l in lessons:  # gaps are visible: lesson ids referenced by levels but missing would have errored above
        assert l['id'] in les_by_id
    return site, v.errors, v.warnings


def render_html(site, logo=''):
    tpl = (HERE / 'index.html').read_text(encoding='utf-8')
    css = (HERE / 'src' / 'app.css').read_text(encoding='utf-8')
    js = (HERE / 'src' / 'app.js').read_text(encoding='utf-8')
    data = json.dumps(site, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return (tpl.replace('/*__CSS__*/', css).replace('__LOGO__', logo)
            .replace('/*__JS__*/', js.replace('</script', '<\\/script')).replace('__DATA__', data))


def strip_svg(o):
    """site.json (reviewable merged data) without inline SVG markup (kept only in the HTML)."""
    if isinstance(o, dict):
        return {k: ('(svg omitted)' if k == 'svg' and isinstance(v, str) else strip_svg(v)) for k, v in o.items()}
    if isinstance(o, list):
        return [strip_svg(x) for x in o]
    return o


def arg_parser():
    d = ROOT / 'docs' / 'e2a-learn'
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--registry', default=d / 'E2A_LEARN_REGISTRY.json')
    ap.add_argument('--inventory', default=d / 'inventory' / 'inventory.json')
    ap.add_argument('--academy', default=d / 'academy' / 'academy.json')
    ap.add_argument('--catalog', default=d / 'academy' / 'catalog.json')
    ap.add_argument('--bank', default=d / 'assessments' / 'bank.json')
    ap.add_argument('--exams', default=d / 'assessments' / 'exams.json')
    ap.add_argument('--situations', default=ROOT / 'interactive' / 'learn-situations' / 'situations.json')
    ap.add_argument('--lessons', default=d / 'pilot-resources' / 'out' / 'lessons.json')
    ap.add_argument('--svg-dir', default=None, help='drill/question SVG folder (default: next to --lessons)')
    ap.add_argument('--chapters', default=d / 'pilot-resources' / 'chapters.json')
    ap.add_argument('--content', default=d / 'content', help='folder with glossary/concepts/assessments.json')
    ap.add_argument('--concepts', default=None, help='override concepts.json (e.g. the academy-extended file)')
    ap.add_argument('--media-probe', default=d / 'platform' / 'media_probe.json')
    ap.add_argument('--out', default=HERE / 'dist' / 'e2a-learn-site.html')
    ap.add_argument('--site-json', default=HERE / 'site.json', help='merged JSON ("-" = skip)')
    ap.add_argument('--check', action='store_true')
    return ap


def main(argv=None):
    a = arg_parser().parse_args(argv)
    v = LP.V()
    cdir = Path(a.content)
    src = {k: load(getattr(a, k), v, k) for k in ('registry', 'inventory', 'academy', 'catalog', 'bank', 'exams',
                                                   'situations', 'lessons', 'chapters')}
    src['media_probe'] = load(a.media_probe, v, 'media_probe')
    src['content'] = {k: load(cdir / f'{k}.json', v, k) for k in ('glossary', 'concepts', 'assessments')}
    if a.concepts:
        src['content']['concepts'] = load(a.concepts, v, 'concepts')
    site, errors, warnings = build(src, Path(a.svg_dir) if a.svg_dir else Path(a.lessons).parent, Path(a.bank).parent)
    errors = v.errors + errors
    for w in v.warnings + warnings:
        print('warning:', w)
    if errors:
        print(f'VALIDATION ERRORS ({len(errors)}):\n  ' + '\n  '.join(errors))
        return 1
    s = site['sources']
    summary = (f"{len(site['lessons'])} lessons ({sum(1 for l in site['lessons'] if l['pack'])} with packs), "
               f"{len(site['questions'])} bank questions, {len(site['exams'])} exams, {len(site['practice'])} practice sets, "
               f"{len(site['situations'])} situations · sources: "
               + ', '.join(f'{k}={x["state"]}' for k, x in s.items()))
    if a.check:
        print('OK (check only)', summary); return 0
    html = render_html(site, LP.logo_data_uri())
    size = len(html.encode('utf-8'))
    if size > MAX_BYTES:
        print(f'VALIDATION ERRORS:\n  dist would be {size // 1024} KB > {MAX_BYTES // 1024} KB'); return 1
    low = html.lower()
    if '.mp4' in low or 'lfs_sha256' in low or re.search(r'https?://[^"\s]*\.(m3u8|mpd)', low):
        print('VALIDATION ERRORS:\n  master media URL/reference found in the output'); return 1
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding='utf-8')
    if str(a.site_json) != '-':
        Path(a.site_json).write_text(json.dumps(strip_svg({k: x for k, x in site.items() if k != 'built'}),
                                                ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'OK {summary} -> {out} {size // 1024} KB')
    return 0


if __name__ == '__main__':
    sys.exit(main())
