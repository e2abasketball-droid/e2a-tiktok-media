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
from lessons_batch3 import BATCH3
from lessons_batch4 import BATCH4
from lessons_meta import META
from court_svg import render

OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
REG = {v['id']: v for v in json.load(open(os.path.join(HERE, '..', 'E2A_LEARN_REGISTRY.json')))}
CH = json.load(open(os.path.join(HERE, 'chapters.json')))
LEVELS = ('Beginner', 'Foundation', 'Intermediate', 'Advanced')
POSITIONS = {'guards', 'wings', 'bigs'}
STATUS = 'REVIEW_REQUIRED (coach)'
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
    for B, name in ((BATCH3, 'batch 3 (V004)'), (BATCH4, 'batch 4 (V004)')):
        for P in B:
            P = json.loads(json.dumps(P))
            P['batch'] = name
            lessons.append(P)
    for P in lessons:
        for k, v in META.get(P['id'], {}).items():
            P.setdefault(k, v)
        P['prereq_ids'] = prereq_ids(P)
    return lessons


def prereq_ids(P):
    """Lesson/episode ids a lesson really depends on (taken from its prerequisite lines; 'pairs well' / 'None' lines skipped)."""
    out = []
    for line in P.get('prerequisites', []):
        if re.search(r'pairs well|^none', line, re.I):
            continue
        for m in re.findall(r'E2AL-\d{3}', line):
            if m != P['id'] and m not in out:
                out.append(m)
    return out


def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px_, py_ = p
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy or 1e-9
    t = max(0.0, min(1.0, ((px_ - ax) * dx + (py_ - ay) * dy) / L2))
    return ((ax + t * dx - px_) ** 2 + (ay + t * dy - py_) ** 2) ** 0.5


def diagram_issues(sp):
    """Geometry checks for a drill diagram: overlapping players and arrows drawn through a player who is not at
    either end of that arrow segment (0.45 m clearance; markers are ~0.35 m radius at 34 px/m)."""
    out = []
    pl = sp.get('players', [])
    for a in range(len(pl)):
        for b in range(a + 1, len(pl)):
            d = ((pl[a]['at'][0] - pl[b]['at'][0]) ** 2 + (pl[a]['at'][1] - pl[b]['at'][1]) ** 2) ** 0.5
            if d < 0.75:
                out.append(f'players {pl[a].get("team","O")}{pl[a]["id"]} and {pl[b].get("team","O")}{pl[b]["id"]} overlap ({d:.2f} m)')
    for k, ar in enumerate(sp.get('arrows', [])):
        pts = [tuple(q) for q in ar['pts']]
        for s, (a, b) in enumerate(zip(pts, pts[1:])):
            for p in pl:
                c = tuple(p['at'])
                if min(abs(c[0] - e[0]) + abs(c[1] - e[1]) for e in (a, b)) < 0.05:
                    continue      # the player is this segment's start or end
                if ar.get('from_ghost') and s == 0:
                    pass
                if seg_dist(c, a, b) < 0.45:
                    out.append(f'arrow {k + 1} ({ar.get("type", "cut")}) passes through {p.get("team","O")}{p["id"]}')
    return out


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
        if P.get('level') not in LEVELS:
            errs.append(f'{i}: level "{P.get("level")}" not in {LEVELS}')
        if 'age' in P and not re.fullmatch(r'U\d{2}\+|Senior', str(P['age'])):
            errs.append(f'{i}: age "{P["age"]}" must look like U14+ or Senior')
        if not set(P.get('positions', [])) <= POSITIONS or ('positions' in P and not P['positions']):
            errs.append(f'{i}: positions must be a non-empty subset of {sorted(POSITIONS)}')
        if 'concepts' in P and (not P['concepts'] or not all(re.fullmatch(r'[a-z0-9-]+', c) for c in P['concepts'])):
            errs.append(f'{i}: concepts must be a non-empty list of concept ids')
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
            if len(sp.get('title', '')) > 64:
                errs.append(f'{i} drill {k}: diagram title longer than 64 characters (it would overflow the SVG)')
            for msg in diagram_issues(sp):
                (errs if P.get('batch', '').startswith('batch 3') or P.get('batch', '').startswith('batch 4') else warns).append(f'{i} drill {k}: {msg}')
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
        P['review_notes'] = [t for t in texts if DEBATE.search(t)] + list(P.get('review_notes_extra', []))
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
        P['status'] = STATUS
        json.dump(P, open(os.path.join(OUT, f"{P['id']}.json"), 'w'), indent=1, ensure_ascii=False)
        open(os.path.join(OUT, f"{P['id']}.md"), 'w').write(sheet(P))
    idx = [{'id': P['id'], 'title': P['title'], 'version': P['version'], 'level': P['level'], 'category': P['category'],
            'paths': P['paths'], 'batch': P['batch'], 'age': P.get('age'), 'positions': P.get('positions'),
            'concepts': P.get('concepts'), 'prereq_ids': P['prereq_ids'], 'n_drills': len(P['drills']), 'n_quiz': len(P['quiz'])} for P in L]
    json.dump(idx, open(os.path.join(OUT, 'index.json'), 'w'), indent=1)
    json.dump({'schema': 'e2a.learn.lesson/v2', 'lessons': L}, open(os.path.join(OUT, 'lessons.json'), 'w'), ensure_ascii=False)
    nd, nq = sum(len(P['drills']) for P in L), sum(len(P['quiz']) for P in L)
    print(f'{len(L)} lessons, {nd} drills, {nq} quiz items, {sum(len(P["review_notes"]) for P in L)} review notes')
    if warns:
        print('warnings (older batches, diagrams unchanged):', len(warns))
        for w in warns:
            print('  -', w)
    print('errors:', errs or 'none')
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
