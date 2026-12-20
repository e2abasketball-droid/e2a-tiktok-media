#!/usr/bin/env python3
"""E2A Learn platform prototype: merge registry + lessons + chapters + IQ links into one validated catalog
and embed it in a single offline HTML (dist/e2a-learn-platform.html).

Sources (all in this repo, nothing private):
  docs/e2a-learn/E2A_LEARN_REGISTRY.json            60 masters (title, theme, duration, version, approval)
  docs/e2a-learn/pilot-resources/out/lessons.json   lessons with drills, quiz, coach guide (schema e2a.learn.lesson/v2)
  docs/e2a-learn/pilot-resources/out/*.svg          drill diagrams
  docs/e2a-learn/pilot-resources/chapters.json      chapter cards of the 60 masters
  interactive/learn-iq/scenarios.json               Basketball IQ questions (episode links only)
Masters are NOT embedded: the lesson view shows a clearly marked placeholder.

Usage: python3 -I interactive/learn-platform/build.py   (exit 1 on any validation error)
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEARN = ROOT / 'docs' / 'e2a-learn'
OUT = LEARN / 'pilot-resources' / 'out'

THEMES = {  # registry (Spanish, internal) -> catalog label (English, product)
    'Ataque: acciones y principios': 'Offense: actions & principles',
    'Ataque a zonas y mixtas': 'Attacking zones',
    'Defensas zonales y mixtas': 'Zone & combination defense',
    'Presión / trampas (defensa)': 'Press & traps',
    'Press break (ataque a presión)': 'Press break',
    'Defensa individual y principios': 'Man-to-man defense',
    'Pick and roll / handoff': 'Pick and roll & handoffs',
}
LEVELS = ['Beginner', 'Foundation', 'Intermediate', 'Advanced']
PATHS = {  # learning paths = audience tags used in the lesson files, ordered by level
    'young players': 'Young players', 'point guards': 'Point guards', 'advanced players': 'Advanced players',
    'youth coaches': 'Youth coaches', 'advanced coaches': 'Advanced coaches',
}
IQ_URL = 'https://claude.ai/artifact/5pXxXoPGn3gVYgTJ5icGZS'


def build(registry, lessons, chapters, iq, svg_dir):
    errors = []
    ids = [e['id'] for e in registry]
    if len(ids) != len(set(ids)):
        errors.append('duplicate episode ids in registry')
    reg = {e['id']: e for e in registry}
    les = {}
    for l in lessons:
        if l['id'] in les:
            errors.append(f"{l['id']}: duplicate lesson")
        if l['id'] not in reg:
            errors.append(f"{l['id']}: lesson has no registry entry")
            continue
        if l['version'] != reg[l['id']]['version']:
            errors.append(f"{l['id']}: lesson built from {l['version']} but current master is {reg[l['id']]['version']}")
        if l['level'] not in LEVELS:
            errors.append(f"{l['id']}: unknown level {l['level']}")
        for p in l['paths']:
            if p not in PATHS:
                errors.append(f"{l['id']}: unknown path {p}")
        if len(l['drills']) != 3 or len(l['quiz']) != 5:
            errors.append(f"{l['id']}: needs 3 drills and 5 quiz items")
        for k, d in enumerate(l['drills'], 1):
            svg = svg_dir / f"{l['id']}_drill{k}.svg"
            if not svg.exists():
                errors.append(f"{l['id']}: missing {svg.name}")
        les[l['id']] = l
    iq_by_ep = {}
    for q in iq.get('questions', []):
        ep = 'E2AL-' + q['episode']
        if ep not in reg:
            errors.append(f"{q['scenario_id']}: IQ episode {ep} not in registry")
        iq_by_ep.setdefault(ep, []).append({'id': q['scenario_id'], 'situation': q['situation'], 'level': q['difficulty']})
    cat = []
    for e in registry:
        if e['theme'] not in THEMES:
            errors.append(f"{e['id']}: unknown theme {e['theme']}")
        ch = []
        for c in chapters.get(e['id'], []):
            if not (0 <= c['t'] < e['duration_s']):
                errors.append(f"{e['id']}: chapter at {c['t']} outside 0..{e['duration_s']}")
            ch.append({'t': c['t'], 'tc': f"{int(c['t'] // 60)}:{int(c['t'] % 60):02d}", 'title': c['title'].strip()})
        item = {
            'id': e['id'], 'title': e['title'], 'theme': THEMES.get(e['theme'], e['theme']), 'duration': e['duration'],
            'duration_s': e['duration_s'], 'version': e['version'], 'chapters': ch,
            'status': 'Unpublished · no final owner approval' if 'NO publicado' in e['approval'] else e['approval'],
            'iq': iq_by_ep.get(e['id'], []),
        }
        if e['id'] in les:
            l = les[e['id']]
            item['lesson'] = {k: l[k] for k in ('level', 'category', 'paths', 'summary', 'drills', 'quiz', 'prerequisites',
                                                'coach_guide', 'review_notes', 'status')}
            item['lesson']['svgs'] = [(svg_dir / f"{e['id']}_drill{k}.svg").read_text(encoding='utf-8')
                                      for k in range(1, 4) if (svg_dir / f"{e['id']}_drill{k}.svg").exists()]
            for d in item['lesson']['drills']:
                d.pop('diagram', None)          # the SVG already carries it
        cat.append(item)
    doc = {'schema': 'e2a.learn.platform/v1', 'themes': sorted(set(THEMES.values())), 'levels': LEVELS,
           'paths': PATHS, 'iq_url': IQ_URL, 'episodes': cat}
    return doc, errors


def main():
    registry = json.loads((LEARN / 'E2A_LEARN_REGISTRY.json').read_text())
    lessons = json.loads((OUT / 'lessons.json').read_text())['lessons']
    chapters = json.loads((LEARN / 'pilot-resources' / 'chapters.json').read_text())
    iq = json.loads((ROOT / 'interactive' / 'learn-iq' / 'scenarios.json').read_text())
    doc, errors = build(registry, lessons, chapters, iq, OUT)
    if errors:
        print('VALIDATION ERRORS:\n  ' + '\n  '.join(errors))
        sys.exit(1)
    (HERE / 'catalog.json').write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    html = (HERE / 'index.html').read_text(encoding='utf-8')
    data = json.dumps(doc, ensure_ascii=False).replace('</', '<\\/')
    (HERE / 'dist').mkdir(exist_ok=True)
    out = HERE / 'dist' / 'e2a-learn-platform.html'
    out.write_text(html.replace('__CATALOG__', data), encoding='utf-8')
    n_l = sum('lesson' in e for e in doc['episodes'])
    print(f"OK {len(doc['episodes'])} episodes, {n_l} with lessons, "
          f"{sum(len(e['chapters']) for e in doc['episodes'])} chapters, "
          f"{sum(len(e['iq']) for e in doc['episodes'])} IQ links -> {out.relative_to(ROOT)} {out.stat().st_size // 1024} KB")


if __name__ == '__main__':
    main()
