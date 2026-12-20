#!/usr/bin/env python3
"""E2A Learn lesson resources, schema v2 (e2a.learn.lesson/v2). Builds out/<ID>.json (platform data), out/<ID>.md
(readable sheet), out/<ID>_drillK.svg (diagrams), out/index.json and out/lessons.json (all lessons in one file).

  python3 docs/e2a-learn/pilot-resources/build.py

Validation (exit 1 on any error): required fields, 3 drills (introductory -> decision -> competitive) with time and
success criterion, 5 quiz items with 3 distinct options and a valid answer, no duplicated quiz situation or drill name
across lessons, diagram points inside the half court, lesson id + title + version match the registry
(E2A_LEARN_REGISTRY.json), chapter links taken from the master's own chapter cards (chapters.json, extracted from the
props of each current master's source branch).
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pilots_data import PILOTS
from pilots_extra import EXTRA
from lessons_batch2 import BATCH2
from court_svg import render

OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
REG = {v['id']: v for v in json.load(open(os.path.join(HERE, '..', 'E2A_LEARN_REGISTRY.json')))}
CH = json.load(open(os.path.join(HERE, 'chapters.json')))
STAGES = ['Introductory', 'Decision making', 'Competitive / game situation']
DEBATE = re.compile(r'\b(this system|some teams|depends|philosophy|scouting|common version|others force|know your team)\b', re.I)
errs, warns = [], []


def mmss(t):
    return f'{int(t // 60)}:{int(t % 60):02d}'


def inside(p):
    return -7.6 <= p[0] <= 7.6 and -0.2 <= p[1] <= 14.1


def merge():
    lessons = []
    for P in PILOTS:
        P = json.loads(json.dumps(P))
        x = EXTRA[P['id']]
        P['prerequisites'], P['coach_guide'] = x['prerequisites'], x['coach_guide']
        for d, (tm, ok) in zip(P['drills'], x['drills']):
            d['time'], d['success'] = tm, ok
        P['batch'] = 'pilot (CP-02)'
        lessons.append(P)
    for P in BATCH2:
        P = json.loads(json.dumps(P))
        P['batch'] = 'batch 2 (night V002)'
        lessons.append(P)
    return lessons


def validate(L):
    seen_q, seen_d, ids = {}, {}, set()
    for P in L:
        i = P['id']
        if i in ids:
            errs.append(f'{i}: duplicated lesson id')
        ids.add(i)
        r = REG.get(i)
        if not r:
            errs.append(f'{i}: not in the registry')
        else:
            if r['title'].lower() != P['title'].lower():
                errs.append(f'{i}: title "{P["title"]}" != registry "{r["title"]}"')
            if r['version'] != P['version']:
                errs.append(f'{i}: version {P["version"]} != current master {r["version"]}')
        for f in ('level', 'category', 'paths', 'prerequisites', 'coach_guide', 'summary', 'drills', 'quiz'):
            if not P.get(f):
                errs.append(f'{i}: missing {f}')
        for f in ('when', 'simplify', 'harder'):
            if not P.get('coach_guide', {}).get(f):
                errs.append(f'{i}: coach_guide.{f} missing')
        for f in ('principles', 'objectives', 'player_reads', 'responsibilities', 'common_mistakes', 'defensive_responses', 'coaching_points'):
            if not P['summary'].get(f):
                errs.append(f'{i}: summary.{f} missing')
        if [d['stage'] for d in P['drills']] != STAGES:
            errs.append(f'{i}: drills must progress {STAGES}')
        for k, d in enumerate(P['drills'], 1):
            for f in ('name', 'objective', 'players', 'space', 'time', 'organization', 'development', 'rules', 'corrections', 'progressions', 'success', 'diagram'):
                if not d.get(f):
                    errs.append(f'{i} drill {k}: missing {f}')
            key = d['name'].lower()
            if key in seen_d:
                errs.append(f'{i} drill {k}: name duplicated with {seen_d[key]}')
            seen_d[key] = i
            sp = d['diagram']
            pts = [p['at'] for p in sp.get('players', [])] + [list(c) for c in sp.get('cones', [])] + \
                  [list(q) for a in sp.get('arrows', []) for q in a['pts']] + [list(z['at']) for z in sp.get('zones', [])]
            bad = [p for p in pts if not inside(p)]
            if bad:
                errs.append(f'{i} drill {k}: points outside the half court {bad}')
            pid = [(p.get('team', 'O'), p['id']) for p in sp.get('players', [])]
            if len(pid) != len(set(pid)):
                errs.append(f'{i} drill {k}: the same player drawn twice')
        if len(P['quiz']) != 5:
            errs.append(f'{i}: {len(P["quiz"])} quiz items (need 5)')
        for k, q in enumerate(P['quiz'], 1):
            if len(q['options']) != 3 or len({o.strip().lower() for o in q['options']}) != 3:
                errs.append(f'{i} quiz {k}: needs 3 distinct options')
            if not (isinstance(q['answer'], int) and 0 <= q['answer'] < len(q['options'])):
                errs.append(f'{i} quiz {k}: bad answer index')
            if len(q.get('why', '')) < 30:
                errs.append(f'{i} quiz {k}: explanation too short')
            key = q['situation'].strip().lower()
            if key in seen_q:
                errs.append(f'{i} quiz {k}: situation duplicated with {seen_q[key]}')
            seen_q[key] = i
        if not CH.get(i):
            errs.append(f'{i}: no chapter cards found for chapter links')
        P['chapters'] = [dict(c, tc=mmss(c['t'])) for c in CH.get(i, [])]
        texts = [t for t in P['summary']['coaching_points'] + P['summary']['defensive_responses'] + P['summary']['principles']]
        P['review_notes'] = [t for t in texts if DEBATE.search(t)]
        if r:
            dur = r['duration_s']
            for c in P['chapters']:
                if not 0 <= c['t'] < dur:
                    errs.append(f'{i}: chapter {c["title"]} at {c["t"]} outside the master ({dur} s)')


def sheet(P):
    S, G = P['summary'], P['coach_guide']
    L = [f"# {P['id']} · {P['title']} ({P['version']}) · learning sheet", '',
         f"Level: **{P['level']}** · Category: **{P['category']}** · Learning paths: {', '.join(P['paths'])}", '',
         '**Before this lesson:** ' + '; '.join(P['prerequisites']), '',
         '## Chapters of the masterclass', ''] + [f"- {c['tc']} · {c['title'].title()}" for c in P['chapters']] + \
        ['', '## Tactical summary', '', '**Key principles**'] + [f'- {x}' for x in S['principles']] + ['', '**Objectives**'] + [f'- {x}' for x in S['objectives']] + \
        ['', '**Player reads (alternatives)**'] + [f'- {x}' for x in S['player_reads']] + ['', '**Responsibilities**'] + [f'- **{k}:** {v}' for k, v in S['responsibilities'].items()] + \
        ['', '**Common mistakes**'] + [f'- {x}' for x in S['common_mistakes']] + ['', '**Possible responses of the other team**'] + [f'- {x}' for x in S['defensive_responses']] + \
        ['', '**Coaching points**'] + [f'- {x}' for x in S['coaching_points']] + \
        ['', '## Coach guide', '', f"- **When to introduce it:** {G['when']}", f"- **How to simplify:** {G['simplify']}", f"- **How to make it harder:** {G['harder']}"]
    if P['review_notes']:
        L += ['', '> **Context-dependent points (coach review):** ' + ' · '.join(P['review_notes'])]
    L += ['', '## Practice drills', '']
    for k, d in enumerate(P['drills'], 1):
        L += [f"### {k}. {d['name']} ({d['stage']}, {d['time']})", '', f"![diagram]({d['diagram_file']})", '',
              f"- **Objective:** {d['objective']}", f"- **Players:** {d['players']}", f"- **Court space:** {d['space']}", f"- **Organization:** {d['organization']}",
              f"- **Development:** {d['development']}", '- **Rules:** ' + ' · '.join(d['rules']), '- **Coach corrections:** ' + ' · '.join(d['corrections']),
              '- **Progressions:** ' + ' · '.join(d['progressions']), f"- **Success criterion:** {d['success']}", '']
    L += ['## Basketball IQ quiz', '']
    for k, q in enumerate(P['quiz'], 1):
        L += [f"**{k}. {q['situation']}**", ''] + [f"   {'ABC'[j]}) {o}" for j, o in enumerate(q['options'])] + ['', f"   ✔ **{'ABC'[q['answer']]}.** {q['why']}", '']
    return '\n'.join(L) + '\n'


def main():
    L = merge()
    validate(L)
    for P in L:
        for k, d in enumerate(P['drills'], 1):
            fn = f"{P['id']}_drill{k}.svg"
            open(os.path.join(OUT, fn), 'w').write(render(d['diagram']))
            d['diagram_file'] = fn
        P['schema'] = 'e2a.learn.lesson/v2'
        P['status'] = 'REVIEW_REQUIRED (coach review pending)'
        json.dump(P, open(os.path.join(OUT, f"{P['id']}.json"), 'w'), indent=1, ensure_ascii=False)
        open(os.path.join(OUT, f"{P['id']}.md"), 'w').write(sheet(P))
    idx = [{'id': P['id'], 'title': P['title'], 'version': P['version'], 'level': P['level'], 'category': P['category'],
            'paths': P['paths'], 'batch': P['batch'], 'n_drills': len(P['drills']), 'n_quiz': len(P['quiz'])} for P in L]
    json.dump(idx, open(os.path.join(OUT, 'index.json'), 'w'), indent=1)
    json.dump({'schema': 'e2a.learn.lesson/v2', 'lessons': L}, open(os.path.join(OUT, 'lessons.json'), 'w'), ensure_ascii=False)
    nd, nq = sum(len(P['drills']) for P in L), sum(len(P['quiz']) for P in L)
    print(f'{len(L)} lessons, {nd} drills, {nq} quiz items, {sum(len(P["review_notes"]) for P in L)} review notes')
    print('errors:', errs or 'none')
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
