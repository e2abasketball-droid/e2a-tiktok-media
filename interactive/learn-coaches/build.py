#!/usr/bin/env python3
"""E2A Learn Coaches & Teams: private prototype (V004 WS11).

Builds one validated data document and embeds it in a single offline HTML (dist/e2a-learn-coaches.html).

Real content (read from this repo, nothing private):
  docs/e2a-learn/E2A_LEARN_REGISTRY.json            60 masters (ids/titles only: videos are NOT embedded)
  docs/e2a-learn/pilot-resources/out/lessons.json   lessons, drills, quizzes (schema e2a.learn.lesson/v2)
  docs/e2a-learn/pilot-resources/out/*_drill<k>.svg drill diagrams
  docs/e2a-learn/content/{concepts,assessments,glossary,paths}.json   OPTIONAL (contract V004; empty state if absent)
  interactive/learn-iq/scenarios.json               Basketball IQ question links (optional)
DEMO content (generated here, deterministic, visibly labelled DEMO DATA in the UI):
  clubs/*.json + crests: 3 fictional clubs + the E2A default theme (white-label BrandConfig shape from
  template/src/lab/brandkit.ts on branch claude/project-thread-r27ykq, extended with app_name, crest, kit).
  Teams, players, groups, assignments and assessment results: fictional, generated with a fixed seed.

Usage: python3 -I interactive/learn-coaches/build.py   (exit 1 on any validation error)
"""
import json, random, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEARN = ROOT / 'docs' / 'e2a-learn'
OUT = LEARN / 'pilot-resources' / 'out'
CONTENT = LEARN / 'content'
CLUBS = HERE / 'clubs'
DIST = HERE / 'dist' / 'e2a-learn-coaches.html'

LEVELS = ['Beginner', 'Foundation', 'Intermediate', 'Advanced']
STAGES = ['Introductory', 'Decision making', 'Competitive / game situation']
DEMO_STATUS = 'DEMO DATA (fictional)'
REVIEW = 'REVIEW_REQUIRED (coach)'
BRAND_FIELDS = ['client_id', 'is_demo', 'name', 'short', 'primary', 'secondary', 'ink', 'defence', 'error', 'display',
                'body', 'language', 'producer_credit']
HEX = re.compile(r'^#[0-9A-Fa-f]{6}$')
LESSON_REF = re.compile(r'E2AL-\d{3}')


# ---------------------------------------------------------------- colour helpers (same formula as brandkit.ts contrast)
def _lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    x, y = sorted([_lum(a), _lum(b)], reverse=True)
    return (x + 0.05) / (y + 0.05)


def mix(a, b, t):
    """a*(1-t) + b*t in sRGB."""
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x * (1 - t) + y * t):02X}' for x, y in zip(ca, cb))


def parse_minutes(s):
    """'8-10 min' -> 10 (plan with the upper bound), '6 min' -> 6. None if unparseable."""
    m = re.findall(r'\d+', str(s or ''))
    return int(m[-1]) if m else None


# ---------------------------------------------------------------- clubs (white-label themes)
def load_clubs(clubs_dir, errors):
    clubs = []
    for f in sorted(clubs_dir.glob('*.json')):
        b = json.loads(f.read_text(encoding='utf-8'))
        cid = b.get('client_id', f.stem)
        for k in BRAND_FIELDS + ['app_name', 'kit']:
            if k not in b:
                errors.append(f'club {cid}: missing field {k}')
        if errors and any(e.startswith(f'club {cid}: missing') for e in errors):
            continue
        for k in ('primary', 'secondary', 'ink', 'defence', 'error'):
            if not HEX.match(b[k]):
                errors.append(f'club {cid}: {k} is not #RRGGBB')
        for side in ('home', 'away'):
            for k in ('shirt', 'shorts', 'trim', 'number'):
                if not HEX.match(b['kit'].get(side, {}).get(k, '')):
                    errors.append(f'club {cid}: kit.{side}.{k} is not #RRGGBB')
        if any('is not #RRGGBB' in e and e.startswith(f'club {cid}') for e in errors):
            continue
        if cid != 'E2A' and not b['is_demo']:
            errors.append(f'club {cid}: only demo clubs are allowed in the prototype (is_demo must be true)')
        if b.get('logo'):
            errors.append(f'club {cid}: third-party logos are not allowed in the prototype (use an original crest)')
        # derived UI tokens
        dark = _lum(b['primary']) < 0.4
        theme = {
            'bg': b['primary'], 'ink': b['ink'], 'accent': b['secondary'], 'error': b['error'],
            'surface': mix(b['primary'], b['ink'], 0.07), 'surface2': mix(b['primary'], b['ink'], 0.14),
            'line': mix(b['primary'], b['ink'], 0.22), 'mute': mix(b['ink'], b['primary'], 0.28),
            'accent_ink': b['primary'] if contrast(b['primary'], b['secondary']) >= contrast(b['ink'], b['secondary']) else b['ink'],
            'ok': '#5FBF8F' if dark else '#1E7A4F', 'mode': 'dark' if dark else 'light',
        }
        # accent used as text (links, labels) must also read on the background; darken/lighten until it does
        acc_text = b['secondary']
        for _ in range(20):
            if contrast(acc_text, b['primary']) >= 4.5:
                break
            acc_text = mix(acc_text, b['ink'], 0.12)
        theme['accent_text'] = acc_text
        checks = {
            'ink on background': contrast(theme['ink'], theme['bg']),
            'muted text on background': contrast(theme['mute'], theme['bg']),
            'muted text on cards': contrast(theme['mute'], theme['surface']),
            'button text on accent': contrast(theme['accent_ink'], theme['accent']),
            'accent text on background': contrast(theme['accent_text'], theme['bg']),
            'ok text on background': contrast(theme['ok'], theme['bg']),
        }
        for name, v in checks.items():
            if v < 4.5:
                errors.append(f'club {cid}: contrast {name} {v:.2f} < 4.5 (WCAG AA)')
        crest_svg = None
        if b.get('crest'):
            p = clubs_dir / b['crest']
            if not p.exists():
                errors.append(f'club {cid}: crest file {b["crest"]} missing')
            else:
                crest_svg = p.read_text(encoding='utf-8').strip()
                low = crest_svg.lower()
                if '<script' in low or 'href=' in low or 'url(' in low or 'on' + 'load' in low:
                    errors.append(f'club {cid}: crest SVG must be self-contained, no script/links')
                if not crest_svg.startswith('<svg') or 'aria-label' not in crest_svg:
                    errors.append(f'club {cid}: crest must be an <svg> with an aria-label')
        elif b['is_demo']:
            errors.append(f'club {cid}: demo clubs need an original crest')
        clubs.append({**b, 'theme': theme, 'contrast': {k: round(v, 2) for k, v in checks.items()}, 'crest_svg': crest_svg})
    ids = [c['client_id'] for c in clubs]
    if len(ids) != len(set(ids)):
        errors.append('duplicate club ids')
    if 'E2A' not in ids:
        errors.append('E2A default theme missing')
    if sum(c['is_demo'] for c in clubs) < 3:
        errors.append('need at least 3 demo clubs')
    clubs.sort(key=lambda c: (c['is_demo'], c['client_id']))
    return clubs


# ---------------------------------------------------------------- real content
def load_optional(name, schema, key, errors, content_dir):
    p = content_dir / f'{name}.json'
    if not p.exists():
        return [], 'missing'
    try:
        d = json.loads(p.read_text(encoding='utf-8'))
    except json.JSONDecodeError as e:
        errors.append(f'{name}.json: invalid JSON ({e})')
        return [], 'invalid'
    if d.get('schema') != schema:
        errors.append(f'{name}.json: schema {d.get("schema")!r} != {schema!r}')
        return [], 'invalid'
    items = d.get(key, [])
    ids = [x.get('id') for x in items]
    if len(ids) != len(set(ids)) or None in ids:
        errors.append(f'{name}.json: missing or duplicate ids')
    return items, 'loaded'


def build_content(registry, lessons, svg_dir, iq, content_dir, errors):
    reg = {e['id']: e for e in registry}
    les = []
    for l in lessons:
        if l['id'] not in reg:
            errors.append(f"{l['id']}: lesson has no registry entry")
            continue
        if l.get('level') not in LEVELS:
            errors.append(f"{l['id']}: unknown level {l.get('level')}")
        if len(l.get('drills', [])) != 3 or len(l.get('quiz', [])) != 5:
            errors.append(f"{l['id']}: needs 3 drills and 5 quiz items")
            continue
        drills = []
        for k, d in enumerate(l['drills'], 1):
            mins = parse_minutes(d.get('time'))
            if mins is None:
                errors.append(f"{l['id']} drill {k}: time {d.get('time')!r} has no minutes")
            svg = svg_dir / f"{l['id']}_drill{k}.svg"
            drills.append({
                'key': f"{l['id']}#{k}", 'lesson': l['id'], 'n': k, 'minutes': mins or 10,
                'svg': svg.read_text(encoding='utf-8') if svg.exists() else None,
                **{f: d.get(f) for f in ('name', 'stage', 'objective', 'players', 'space', 'time', 'organization',
                                         'development', 'rules', 'corrections', 'progressions', 'success')}})
        for q in l['quiz']:
            if not (len(q.get('options', [])) == 3 and 0 <= q.get('answer', -1) < 3):
                errors.append(f"{l['id']}: quiz item needs 3 options and a valid answer")
        prereq = sorted({m for p in l.get('prerequisites', []) for m in LESSON_REF.findall(p)} - {l['id']})
        les.append({
            'id': l['id'], 'title': l['title'], 'level': l['level'], 'category': l['category'], 'paths': l.get('paths', []),
            'age': l.get('age'), 'positions': l.get('positions', []), 'concepts': l.get('concepts', []),
            'objectives': l['summary'].get('objectives', []), 'coaching_points': l['summary'].get('coaching_points', []),
            'common_mistakes': l['summary'].get('common_mistakes', []), 'prerequisites_text': l.get('prerequisites', []),
            'prerequisites': prereq, 'coach_guide': l.get('coach_guide', {}), 'quiz': l['quiz'], 'drills': drills,
            'duration': reg[l['id']].get('duration'), 'status': l.get('status') or REVIEW,
        })
    les_ids = {l['id'] for l in les}

    concepts, c_src = load_optional('concepts', 'e2a.learn.concepts/v1', 'concepts', errors, content_dir)
    assessments, a_src = load_optional('assessments', 'e2a.learn.assessments/v1', 'assessments', errors, content_dir)
    glossary, g_src = load_optional('glossary', 'e2a.learn.glossary/v1', 'terms', errors, content_dir)
    paths, p_src = load_optional('paths', 'e2a.learn.paths/v1', 'paths', errors, content_dir)

    out_concepts = []
    for c in concepts:
        if c.get('level') and c['level'] not in LEVELS:
            errors.append(f"concept {c.get('id')}: unknown level {c['level']}")
        for ep in c.get('lessons', []) + c.get('episodes', []):
            if ep not in reg:
                errors.append(f"concept {c.get('id')}: unknown episode {ep}")
        out_concepts.append({'id': c['id'], 'name': c.get('name', c['id']), 'category': c.get('category', ''),
                             'level': c.get('level', 'Intermediate'), 'summary': c.get('summary', ''),
                             'key_points': c.get('key_points', []),
                             'lessons': [x for x in c.get('lessons', []) if x in les_ids],
                             'episodes': c.get('episodes', []), 'source': 'content/concepts.json',
                             'status': c.get('status', REVIEW)})
    # lessons that no content concept covers become one derived concept each (so the dashboard always works)
    covered = {x for c in out_concepts for x in c['lessons']}
    for l in les:
        for cid in l['concepts']:
            if cid in {c['id'] for c in out_concepts}:
                covered.add(l['id'])
                tgt = next(c for c in out_concepts if c['id'] == cid)
                if l['id'] not in tgt['lessons']:
                    tgt['lessons'].append(l['id'])
        if l['id'] not in covered:
            out_concepts.append({'id': 'lc-' + l['id'].lower(), 'name': l['title'], 'category': l['category'],
                                 'level': l['level'], 'summary': (l['objectives'] or [''])[0], 'key_points': l['coaching_points'][:3],
                                 'lessons': [l['id']], 'episodes': [l['id']], 'source': 'derived from lesson',
                                 'status': l['status']})
    cids = {c['id'] for c in out_concepts}
    if len(cids) != len(out_concepts):
        errors.append('duplicate concept ids')

    out_assess = []
    for a in assessments:
        for c in a.get('concepts', []):
            if c not in cids:
                errors.append(f"assessment {a.get('id')}: unknown concept {c}")
        items = []
        for i, it in enumerate(a.get('items', [])):
            if not (len(it.get('options', [])) >= 2 and 0 <= it.get('answer', -1) < len(it.get('options', []))):
                errors.append(f"assessment {a.get('id')} item {i}: invalid options/answer")
                continue
            if it.get('source') and it['source'] not in reg:
                errors.append(f"assessment {a.get('id')} item {i}: unknown source {it['source']}")
            items.append({**it, 'key': f"{a['id']}#{i}"})
        out_assess.append({'id': a['id'], 'title': a.get('title', a['id']), 'concepts': a.get('concepts', []),
                           'level': a.get('level', ''), 'pass_mark': a.get('pass_mark', 0.7), 'items': items,
                           'source': 'content/assessments.json', 'status': a.get('status', REVIEW)})
    # every lesson quiz is also available as an assessment (the item bank for the builder)
    for l in les:
        concs = [c['id'] for c in out_concepts if l['id'] in c['lessons']]
        out_assess.append({'id': 'LQ-' + l['id'], 'title': f"Lesson check: {l['title']}", 'concepts': concs,
                           'level': l['level'], 'pass_mark': 0.7,
                           'items': [{**q, 'source': l['id'], 'key': f"LQ-{l['id']}#{i}"} for i, q in enumerate(l['quiz'])],
                           'source': 'lesson quiz', 'status': l['status']})

    out_paths = []
    for p in paths:
        steps = []
        for s in p.get('steps', []):
            if 'lesson' in s and s['lesson'] not in reg:
                errors.append(f"path {p.get('id')}: unknown lesson {s['lesson']}")
            steps.append(s)
        out_paths.append({'id': p['id'], 'name': p.get('name', p['id']), 'audience': p.get('audience', ''),
                          'steps': steps, 'status': p.get('status', REVIEW)})

    iq_links = {}
    for q in (iq or {}).get('questions', []):
        ep = 'E2AL-' + str(q.get('episode', ''))
        if ep in reg:
            iq_links.setdefault(ep, []).append({'id': q['scenario_id'], 'situation': q['situation'],
                                                'difficulty': q.get('difficulty')})
    videos = [{'id': e['id'], 'title': e['title'], 'duration': e.get('duration'), 'has_lesson': e['id'] in les_ids}
              for e in registry]
    sources = {'concepts': c_src, 'assessments': a_src, 'glossary': g_src, 'paths': p_src}
    return {'lessons': les, 'concepts': out_concepts, 'assessments': out_assess, 'paths': out_paths,
            'glossary': [{'id': g['id'], 'term': g.get('term', g['id'])} for g in glossary],
            'iq': iq_links, 'videos': videos, 'sources': sources}


# ---------------------------------------------------------------- fictional demo roster
FIRST = ['Ari', 'Bex', 'Cato', 'Dara', 'Elio', 'Fen', 'Gaia', 'Hux', 'Ines', 'Joss', 'Kip', 'Lumi', 'Milo', 'Nell', 'Oren',
         'Pax', 'Quin', 'Rumi', 'Sage', 'Teo', 'Uli', 'Vesna', 'Wynn', 'Xavi', 'Yoli', 'Zuri', 'Ansel', 'Bryn', 'Cove', 'Dex']
LAST = ['Thornvale', 'Mistbrook', 'Quillfield', 'Embergate', 'Larkholt', 'Fernwhistle', 'Cobblemere', 'Starling-Voss',
        'Driftwick', 'Halloway-Pike', 'Brackenridge', 'Moonfallow', 'Pebblestone', 'Wrenhaven', 'Ashwhistle', 'Tidemoor']
TEAM_TEMPLATES = [('U14 Girls', 9), ('U16 Boys', 10)]
POSITIONS = ['guards', 'guards', 'wings', 'wings', 'wings', 'bigs', 'bigs', 'guards', 'wings', 'bigs']
LEVEL_DIFF = {'Beginner': 0.0, 'Foundation': 0.04, 'Intermediate': 0.1, 'Advanced': 0.18}


def build_demo(clubs, content, seed=4004):
    """Deterministic fictional teams per demo club (the E2A theme gets its own demo academy roster too)."""
    lessons = content['lessons']
    by_level = sorted(lessons, key=lambda l: (LEVELS.index(l['level']), l['id']))
    lq = {a['id']: a for a in content['assessments']}
    demo = {}
    for ci, club in enumerate(clubs):
        rng = random.Random(seed + ci * 101)
        teams, players, groups, assignments, results = [], [], [], [], []
        used = set()
        for ti, (tname, n) in enumerate(TEAM_TEMPLATES):
            tid = f"{club['client_id']}-T{ti + 1}"
            teams.append({'id': tid, 'name': f"{club['short']} {tname}", 'age': tname.split()[0],
                          'season_week': 6 + ti, 'status': DEMO_STATUS})
            pids = []
            for k in range(n):
                while True:
                    nm = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
                    if nm not in used:
                        used.add(nm)
                        break
                pid = f"{tid}-P{k + 1:02d}"
                ability = round(rng.uniform(0.38, 0.95), 2)
                players.append({'id': pid, 'team': tid, 'name': nm, 'number': rng.randint(4, 30), 'position': POSITIONS[k % len(POSITIONS)],
                                'ability': ability, 'fictional': True})
                pids.append(pid)
            for pos in ('guards', 'wings', 'bigs'):
                groups.append({'id': f'{tid}-G-{pos}', 'team': tid, 'name': pos.capitalize(),
                               'players': [p['id'] for p in players if p['team'] == tid and p['position'] == pos]})
            groups.append({'id': f'{tid}-G-dev', 'team': tid, 'name': 'Development group',
                           'players': sorted(pids, key=lambda p: next(x['ability'] for x in players if x['id'] == p))[:4]})
            # assignments: younger team gets the foundation end of the library, older team the advanced end
            pool = by_level[:6] if ti == 0 else by_level[4:]
            chosen = pool[:4] if len(pool) >= 4 else pool
            for ai, l in enumerate(chosen):
                assignments.append({'id': f'{tid}-A{ai + 1}', 'team': tid, 'group': None, 'kind': 'lesson', 'ref': l['id'],
                                    'week': ai + 2, 'note': '', 'origin': 'demo'})
            for ai, l in enumerate(chosen[:3]):  # the last assignment is not assessed yet (pending)
                a = lq.get('LQ-' + l['id'])
                if not a:
                    continue
                answers = {}
                for p in players:
                    if p['team'] != tid:
                        continue
                    if rng.random() < 0.08:
                        continue  # absent: not attempted
                    pr = max(0.05, min(0.97, p['ability'] - LEVEL_DIFF.get(l['level'], 0.1) + 0.12))
                    answers[p['id']] = [1 if rng.random() < pr else 0 for _ in a['items']]
                results.append({'assessment': a['id'], 'team': tid, 'week': ai + 3, 'answers': answers, 'origin': 'demo'})
        demo[club['client_id']] = {'teams': teams, 'players': players, 'groups': groups, 'assignments': assignments,
                                   'results': results, 'status': DEMO_STATUS}
    return demo


PII = [re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+'), re.compile(r'\+?\d[\d ()-]{8,}\d'), re.compile(r'\.mp4\b', re.I)]


def validate_demo(demo, content, errors):
    akeys = {a['id']: a for a in content['assessments']}
    lessons = {l['id'] for l in content['lessons']}
    videos = {v['id'] for v in content['videos']}
    for cid, d in demo.items():
        tids = {t['id'] for t in d['teams']}
        pids = {p['id'] for p in d['players']}
        if len(pids) != len(d['players']):
            errors.append(f'{cid}: duplicate player ids')
        for p in d['players']:
            if not p.get('fictional') or p['team'] not in tids:
                errors.append(f"{cid}: player {p['id']} must be fictional and belong to a team")
        for g in d['groups']:
            if not set(g['players']) <= pids:
                errors.append(f"{cid}: group {g['id']} has unknown players")
        for a in d['assignments']:
            if a['team'] not in tids or (a['ref'] not in lessons and a['ref'] not in videos):
                errors.append(f"{cid}: assignment {a['id']} has unknown team or lesson")
        for r in d['results']:
            a = akeys.get(r['assessment'])
            if not a:
                errors.append(f"{cid}: results for unknown assessment {r['assessment']}")
                continue
            for pid, ans in r['answers'].items():
                if pid not in pids or len(ans) != len(a['items']):
                    errors.append(f"{cid}: bad answers for {pid} in {r['assessment']}")
    blob = json.dumps(demo)
    for rx in PII:
        if rx.search(blob):
            errors.append(f'demo data matches a forbidden pattern ({rx.pattern})')


def summary(demo, content):
    """Per club: concept mastery counts (same rule as the UI: mean score on assessments covering the concept >= pass)."""
    akeys = {a['id']: a for a in content['assessments']}
    out = {}
    for cid, d in demo.items():
        m = p = 0
        for pl in d['players']:
            per = {}
            for r in d['results']:
                if r['team'] != pl['team'] or pl['id'] not in r['answers']:
                    continue
                a = akeys[r['assessment']]
                sc = sum(r['answers'][pl['id']]) / len(a['items'])
                for c in a['concepts']:
                    per.setdefault(c, []).append((sc, a['pass_mark']))
            for v in per.values():
                if sum(s for s, _ in v) / len(v) >= v[0][1]:
                    m += 1
                else:
                    p += 1
        out[cid] = {'players': len(d['players']), 'teams': len(d['teams']), 'mastered': m, 'developing': p}
    return out


def build(registry, lessons, svg_dir, iq, content_dir, clubs_dir):
    errors = []
    clubs = load_clubs(clubs_dir, errors)
    content = build_content(registry, lessons, svg_dir, iq, content_dir, errors)
    demo = build_demo(clubs, content) if not errors else {}
    if demo:
        validate_demo(demo, content, errors)
    doc = {'schema': 'e2a.learn.coaches/v1', 'demo_label': 'DEMO DATA', 'levels': LEVELS, 'stages': STAGES,
           'clubs': clubs, 'content': content, 'demo': demo,
           'notice': 'Private prototype. All clubs, teams, players and results are fictional demo data. '
                     'Lessons and drills are real E2A Learn content pending coach review. Videos are not embedded.'}
    return doc, errors


def main():
    registry = json.loads((LEARN / 'E2A_LEARN_REGISTRY.json').read_text())
    lp = OUT / 'lessons.json'
    lessons = json.loads(lp.read_text())['lessons'] if lp.exists() else []
    iqp = ROOT / 'interactive' / 'learn-iq' / 'scenarios.json'
    iq = json.loads(iqp.read_text()) if iqp.exists() else {}
    doc, errors = build(registry, lessons, OUT, iq, CONTENT, CLUBS)
    if errors:
        print('VALIDATION ERRORS:\n  ' + '\n  '.join(errors))
        sys.exit(1)
    html = (HERE / 'index.html').read_text(encoding='utf-8')
    data = json.dumps(doc, ensure_ascii=False).replace('</', '<\\/')
    DIST.parent.mkdir(exist_ok=True)
    DIST.write_text(html.replace('__DATA__', data), encoding='utf-8')
    c = doc['content']
    s = summary(doc['demo'], c)
    print(f"OK {len(c['lessons'])} lessons, {sum(len(l['drills']) for l in c['lessons'])} drills, {len(c['concepts'])} concepts, "
          f"{len(c['assessments'])} assessments (sources {c['sources']}), {len(doc['clubs'])} themes "
          f"({sum(k['is_demo'] for k in doc['clubs'])} demo clubs)")
    for cid, v in s.items():
        print(f"  {cid}: {v['teams']} teams, {v['players']} players, concept results mastered {v['mastered']} / developing {v['developing']}")
    print(f"-> {DIST.relative_to(ROOT)} {DIST.stat().st_size // 1024} KB")


if __name__ == '__main__':
    main()
