#!/usr/bin/env python3
"""Genera docs/e2a-learn/pilot-resources/out/: <ID>.json (datos para la plataforma), <ID>.md (lectura) y diagramas SVG. Valida la estructura."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pilots_data import PILOTS
from court_svg import render

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
os.makedirs(OUT, exist_ok=True)
errs = []
def inside(p): return -7.6 <= p[0] <= 7.6 and -0.2 <= p[1] <= 14.1
for P in PILOTS:
    i = P['id']
    if len(P['drills']) != 3: errs.append(f'{i}: {len(P["drills"])} drills')
    if len(P['quiz']) != 5: errs.append(f'{i}: {len(P["quiz"])} quiz')
    for q in P['quiz']:
        if not 0 <= q['answer'] < len(q['options']): errs.append(f'{i}: bad answer index')
    for k, d in enumerate(P['drills'], 1):
        for f in ('objective', 'players', 'space', 'organization', 'development', 'rules', 'corrections', 'progressions', 'diagram'):
            if not d.get(f): errs.append(f'{i} drill {k}: missing {f}')
        sp = d['diagram']
        pts = [p['at'] for p in sp.get('players', [])] + [list(c) for c in sp.get('cones', [])] + [list(q) for a in sp.get('arrows', []) for q in a['pts']]
        bad = [p for p in pts if not inside(p)]
        if bad: errs.append(f'{i} drill {k}: points outside court {bad}')
        fn = f'{i}_drill{k}.svg'
        open(os.path.join(OUT, fn), 'w').write(render(sp))
        d['diagram_file'] = fn
    json.dump(P, open(os.path.join(OUT, f'{i}.json'), 'w'), indent=1, ensure_ascii=False)
    S = P['summary']
    L = [f"# {i} · {P['title']} ({P['version']}) · coach & player resources", '',
         f"Level: **{P['level']}** · Category: **{P['category']}** · Learning paths: {', '.join(P['paths'])}", '',
         '## Tactical summary', '', '**Key principles**'] + [f'- {x}' for x in S['principles']] + ['', '**Objectives of the action**'] + [f'- {x}' for x in S['objectives']] + \
        ['', '**Player reads**'] + [f'- {x}' for x in S['player_reads']] + ['', '**Responsibilities**'] + [f'- **{k}:** {v}' for k, v in S['responsibilities'].items()] + \
        ['', '**Common mistakes**'] + [f'- {x}' for x in S['common_mistakes']] + ['', '**Possible defensive (or offensive) responses**'] + [f'- {x}' for x in S['defensive_responses']] + \
        ['', '**Coaching points**'] + [f'- {x}' for x in S['coaching_points']] + ['', '## Practice drills', '']
    for k, d in enumerate(P['drills'], 1):
        L += [f"### {k}. {d['name']} ({d['stage']})", '', f"![diagram]({d['diagram_file']})", '',
              f"- **Objective:** {d['objective']}", f"- **Players:** {d['players']}", f"- **Court space:** {d['space']}", f"- **Organization:** {d['organization']}",
              f"- **Development:** {d['development']}", '- **Rules:** ' + ' · '.join(d['rules']), '- **Coach corrections:** ' + ' · '.join(d['corrections']),
              '- **Progressions:** ' + ' · '.join(d['progressions']), '']
    L += ['## Basketball IQ quiz', '']
    for k, q in enumerate(P['quiz'], 1):
        L += [f"**{k}. {q['situation']}**", ''] + [f"   {'ABC'[j]}) {o}" for j, o in enumerate(q['options'])] + ['', f"   ✔ **{'ABC'[q['answer']]}.** {q['why']}", '']
    open(os.path.join(OUT, f'{i}.md'), 'w').write('\n'.join(L) + '\n')
json.dump([{'id': P['id'], 'title': P['title'], 'level': P['level'], 'category': P['category'], 'paths': P['paths']} for P in PILOTS],
          open(os.path.join(OUT, 'index.json'), 'w'), indent=1)
print('errors:', errs or 'none'); sys.exit(1 if errs else 0)
