#!/usr/bin/env python3
"""Write the FICTIONAL fixture files of the 4 other V005 contracts (academy, catalog, bank, exams, situations,
inventory) into tests/fixtures/. They reference REAL lesson ids / concept ids of the repo so the full site can be built
and tested end to end before the other agents finish. Every text is tagged [FIXTURE]; never used by the real build.

Usage: python3 -I interactive/learn-site/tests/make_fixtures.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / 'fixtures'
LV = {'L1': ['E2AL-007', 'E2AL-015', 'E2AL-016', 'E2AL-020'], 'L2': ['E2AL-001', 'E2AL-004', 'E2AL-009', 'E2AL-047'],
      'L3': ['E2AL-003', 'E2AL-044', 'E2AL-050']}
CONCEPTS = {'L1': ['spacing-drive-kick', 'off-ball-cuts', 'closeouts'], 'L2': ['zone-attack-principles', 'pnr-coverages', 'help-rotation'],
            'L3': ['spain-pnr', 'horns', 'pnr-offense-reads']}
CAT = {'E2AL-007': 'C', 'E2AL-015': 'B', 'E2AL-016': 'D', 'E2AL-020': 'B', 'E2AL-001': 'C', 'E2AL-004': 'E',
       'E2AL-009': 'E', 'E2AL-047': 'C', 'E2AL-003': 'C', 'E2AL-044': 'E', 'E2AL-050': 'C'}


def dump(name, doc):
    (FX / name).write_text(json.dumps(doc, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def main():
    FX.mkdir(exist_ok=True)
    levels, lessons = [], []
    names = {'L1': 'Foundation', 'L2': 'Intermediate', 'L3': 'Advanced'}
    for L, ids in LV.items():
        levels.append({'id': L, 'name': names[L], 'objective': f'[FIXTURE] objective of {names[L]}',
                       'prerequisites': [] if L == 'L1' else [f'L{int(L[1]) - 1}'],
                       'competencies': [{'id': f'{L}-C1', 'name': f'[FIXTURE] competency {L}', 'description': '[FIXTURE]',
                                         'concepts': CONCEPTS[L][:2]}],
                       'modules': [{'id': f'{L}-M1', 'name': f'[FIXTURE] module {L}-1', 'lessons': ids[:2]},
                                   {'id': f'{L}-M2', 'name': f'[FIXTURE] module {L}-2', 'lessons': ids[2:]}],
                       'est_hours': 2, 'final_assessment': f'EX-{L}'})
        for k, lid in enumerate(ids):
            lessons.append({'id': lid, 'title': None, 'level': L, 'category': CAT[lid], 'module': f'{L}-M{1 + (k >= 2)}',
                            'prerequisites': [ids[k - 1]] if k else [], 'concepts': CONCEPTS[L][:1],
                            'competencies': [f'{L}-C1'], 'objectives': ['[FIXTURE] objective'], 'status': 'MASTER'})
    lessons.append({'id': 'E2AL-N01', 'title': '[FIXTURE] Planned lesson', 'level': 'L1', 'category': 'A', 'module': 'L1-M1',
                    'prerequisites': [], 'concepts': [], 'competencies': [], 'objectives': [], 'status': 'PLANNED'})
    levels[0]['modules'][0]['lessons'].append('E2AL-N01')
    for l in lessons:
        if l['title'] is None:
            del l['title']
    dump('academy.json', {'schema': 'e2a.learn.academy/v1', 'levels': levels, 'lessons': lessons,
                          'gaps': [{'level': 'L1', 'topic': '[FIXTURE]', 'why': '[FIXTURE]'}]})
    items = []
    for o, l in enumerate(lessons, 1):
        items.append({'id': l['id'], 'title': l.get('title') or f'[FIXTURE] {l["id"]}', 'description': f'[FIXTURE] description {l["id"]}',
                      'category': l['category'], 'level': l['level'], 'duration_s': None, 'language': 'en', 'thumbnail': None,
                      'objectives': ['[FIXTURE] objective'], 'order': o, 'related': [], 'resources': {},
                      'questions': [f'Q-{l["level"]}-01'] if l['status'] == 'MASTER' else [],
                      'video_location': 'NOT_RENDERED' if l['status'] == 'PLANNED' else 'private (project folder)',
                      'publication_status': 'UNPUBLISHED',
                      'access': 'FREE_DEMO' if l['id'] in ('E2AL-007', 'E2AL-001', 'E2AL-003') else 'MEMBERS'})
    dump('catalog.json', {'schema': 'e2a.learn.catalog/v1', 'items': items})
    qs = []
    types = ['mcq', 'decision', 'multi', 'order', 'diagram', 'mcq']
    for L, ids in LV.items():
        for n in range(1, 13):
            t = types[n % len(types)]
            q = {'id': f'Q-{L}-{n:02d}', 'level': L, 'concepts': CONCEPTS[L][n % 3:n % 3 + 1], 'competency': f'{L}-C1',
                 'difficulty': 1 + n % 5, 'lessons': [ids[n % len(ids)]], 'type': t,
                 'stem': f'[FIXTURE] {L} question {n} ({t})', 'context': '[FIXTURE] context', 'media': {'kind': 'none'},
                 'explanation': '[FIXTURE] explanation', 'source': f'{ids[n % len(ids)]} [FIXTURE]', 'review': 'COACH_REVIEW'}
            if t == 'multi':
                q['options'] = [{'id': 'a', 'text': 'Right A', 'correct': True, 'why': 'x'}, {'id': 'b', 'text': 'Right B', 'correct': True, 'why': 'x'},
                                {'id': 'c', 'text': 'Wrong C', 'correct': False, 'why': 'x'}]
            elif t == 'order':
                q['options'] = [{'id': 'a', 'text': 'First', 'correct': True, 'why': ''}, {'id': 'b', 'text': 'Second', 'correct': True, 'why': ''},
                                {'id': 'c', 'text': 'Third', 'correct': True, 'why': ''}]
            else:
                q['options'] = [{'id': 'a', 'text': 'Right answer', 'correct': True, 'why': 'x'},
                                {'id': 'b', 'text': 'Wrong answer 1', 'correct': False, 'why': 'x'},
                                {'id': 'c', 'text': 'Wrong answer 2', 'correct': False, 'why': 'x'}]
            if t == 'decision':
                q['media'] = {'kind': 'situation', 'ref': f'S-{L}-1'}
            if t == 'diagram':
                q['media'] = {'kind': 'svg', 'ref': 'E2AL-001_drill1.svg'}
            qs.append(q)
    dump('bank.json', {'schema': 'e2a.learn.qbank/v1', 'questions': qs})
    dump('exams.json', {'schema': 'e2a.learn.exams/v1', 'exams': [
        {'id': 'EX-L1', 'level': 'L1', 'title': '[FIXTURE] Foundation certification', 'n_items': 6, 'pass_pct': 80,
         'pool_levels': ['L1'], 'requires': None},
        {'id': 'EX-L2', 'level': 'L2', 'title': '[FIXTURE] Intermediate certification', 'n_items': 6,
         'pass_mark': 0.75, 'questions': [f'Q-L2-{n:02d}' for n in range(1, 13)], 'requires': 'L1'},
        {'id': 'EX-L3', 'level': 'L3', 'title': '[FIXTURE] Advanced certification', 'n_items': 6,
         'pass': {'overall': 0.7}, 'sections': [{'questions': [f'Q-L3-{n:02d}' for n in range(1, 13)]}], 'requires': 'L2'}]})
    sits = [{'id': f'S-{L}-1', 'title': f'[FIXTURE] situation {L}', 'level': L, 'concepts': CONCEPTS[L][:1], 'lessons': ids[:1],
             'play': 'fixture-play', 'pause_t': 2.0, 'prompt': '[FIXTURE] What is the best read?',
             'choices': [{'id': 'a', 'label': 'Best', 'outcome_play': 'x', 'result': 'open shot', 'why': 'x', 'quality': 'best'},
                         {'id': 'b', 'label': 'Poor', 'outcome_play': 'y', 'result': 'turnover', 'why': 'y', 'quality': 'poor'}],
             'source': '[FIXTURE]'} for L, ids in LV.items()]
    dump('situations.json', {'schema': 'e2a.learn.situation/v1', 'situations': sits})
    dump('inventory.json', {'schema': 'e2a.learn.inventory/v1', 'generated': '2026-12-21T00:00:00Z', 'videos': [
        {'id': 'E2AL-001', 'title': '[FIXTURE] inventory title 001', 'category': 'C', 'level': 'L2', 'current_version': 'V7',
         'master_location': 'private', 'duration_s': 300.0, 'sha256': None, 'audio_status': 'x', 'graphics_status': 'x',
         'tactical_status': 'x', 'rules_status': 'x', 'human_review': 'pending',
         'known_issues': [{'code': 'FX-1', 'severity': 'P2', 'desc': '[FIXTURE]', 'evidence': '[FIXTURE]'}],
         'dependencies': [], 'next_action': '[FIXTURE]'}]})
    print('fixtures written to', FX)


if __name__ == '__main__':
    main()
