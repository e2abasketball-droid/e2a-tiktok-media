#!/usr/bin/env python3
"""E2A Learn product chooser + onboarding + pricing mock: private prototype (V004 WS12).

Embeds products.json (product definitions, every feature cites a repo path that must exist), the real lessons
(docs/e2a-learn/pilot-resources/out/lessons.json), Basketball IQ links and optional docs/e2a-learn/content/paths.json into
one offline HTML (dist/e2a-learn-product.html).

Hard rules checked here: no amounts or currencies in the pricing mock (tiers say TBD), no payment/checkout code,
no testimonials/metrics fields, every evidence path exists in this repo.

Usage: python3 -I interactive/learn-product/build.py   (exit 1 on any validation error)
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEARN = ROOT / 'docs' / 'e2a-learn'
OUT = LEARN / 'pilot-resources' / 'out'
DIST = HERE / 'dist' / 'e2a-learn-product.html'
LEVELS = ['Beginner', 'Foundation', 'Intermediate', 'Advanced']
MONEY = re.compile(r'[$€£¥]|\b(AUD|EUR|USD|GBP)\b|\d+([.,]\d+)?\s*(/|per)\s*(month|year|mo|yr)', re.I)
FORBIDDEN_KEYS = {'testimonials', 'customers', 'revenue', 'mrr', 'arr', 'users_count', 'rating'}
FORBIDDEN_HTML = re.compile(r'stripe|paypal|checkout\.|payment_intent|<form[^>]+action=', re.I)
LESSON_REF = re.compile(r'E2AL-\d{3}')


def walk_keys(o):
    if isinstance(o, dict):
        for k, v in o.items():
            yield k
            yield from walk_keys(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk_keys(v)


def build(products, lessons, iq, paths, root=ROOT):
    errors = []
    if products.get('schema') != 'e2a.learn.products/v1':
        errors.append('products.json: wrong schema')
    bad = FORBIDDEN_KEYS & set(walk_keys(products))
    if bad:
        errors.append(f'products.json: forbidden fields (no invented customers/metrics): {sorted(bad)}')
    ids = [p['id'] for p in products.get('products', [])]
    if sorted(ids) != ['coaches', 'iq', 'players', 'teams']:
        errors.append(f'products.json: expected the 4 products players/coaches/iq/teams, got {ids}')
    for p in products.get('products', []):
        for k in ('name', 'target_user', 'problem', 'value', 'essentials', 'premium', 'dependencies', 'cost', 'mvp', 'pending'):
            if not p.get(k):
                errors.append(f"product {p['id']}: missing {k}")
        for f in p.get('essentials', []):
            for ev in f.get('evidence', []):
                if not (root / ev).exists():
                    errors.append(f"product {p['id']}: evidence path does not exist: {ev}")
    for t in products.get('tiers', []):
        if MONEY.search(json.dumps(t)) or re.search(r'\d', t.get('price', '')):
            errors.append(f"tier {t['id']}: the pricing mock must not contain amounts or currencies ({t.get('price')})")
        if 'TBD' not in t.get('price', ''):
            errors.append(f"tier {t['id']}: price must say TBD")
    les = []
    for l in lessons:
        if l.get('level') not in LEVELS:
            errors.append(f"{l.get('id')}: unknown level")
            continue
        les.append({'id': l['id'], 'title': l['title'], 'level': l['level'], 'category': l['category'],
                    'paths': l.get('paths', []), 'positions': l.get('positions', []),
                    'objective': (l['summary'].get('objectives') or [''])[0],
                    'prerequisites': sorted({m for x in l.get('prerequisites', []) for m in LESSON_REF.findall(x)} - {l['id']}),
                    'drills': [d['name'] for d in l.get('drills', [])], 'quiz': len(l.get('quiz', [])),
                    'status': l.get('status', 'REVIEW_REQUIRED (coach)')})
    iq_links = {}
    for q in (iq or {}).get('questions', []):
        iq_links.setdefault('E2AL-' + str(q['episode']), []).append({'id': q['scenario_id'], 'situation': q['situation'],
                                                                      'difficulty': q.get('difficulty')})
    doc = {'schema': 'e2a.learn.product-proto/v1', 'levels': LEVELS, 'products': products['products'],
           'roles': products['roles'], 'goals': products['goals'], 'tiers': products['tiers'], 'lessons': les,
           'iq': iq_links, 'paths': paths, 'status': products.get('status', '')}
    return doc, errors


def main():
    products = json.loads((HERE / 'products.json').read_text(encoding='utf-8'))
    lp = OUT / 'lessons.json'
    lessons = json.loads(lp.read_text())['lessons'] if lp.exists() else []
    iqp = ROOT / 'interactive' / 'learn-iq' / 'scenarios.json'
    iq = json.loads(iqp.read_text()) if iqp.exists() else {}
    pp = LEARN / 'content' / 'paths.json'
    paths = json.loads(pp.read_text()).get('paths', []) if pp.exists() else []
    doc, errors = build(products, lessons, iq, paths)
    html = (HERE / 'index.html').read_text(encoding='utf-8')
    if FORBIDDEN_HTML.search(html):
        errors.append('index.html contains payment/checkout code')
    if errors:
        print('VALIDATION ERRORS:\n  ' + '\n  '.join(errors))
        sys.exit(1)
    DIST.parent.mkdir(exist_ok=True)
    DIST.write_text(html.replace('__DATA__', json.dumps(doc, ensure_ascii=False).replace('</', '<\\/')), encoding='utf-8')
    print(f"OK {len(doc['products'])} products, {len(doc['tiers'])} tiers (all TBD), {len(doc['lessons'])} lessons, "
          f"{sum(len(v) for v in doc['iq'].values())} IQ links, {len(doc['paths'])} content paths "
          f"-> {DIST.relative_to(ROOT)} {DIST.stat().st_size // 1024} KB")


if __name__ == '__main__':
    main()
