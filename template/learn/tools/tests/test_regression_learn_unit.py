"""Tests for tools/learn_unit (lesson -> educational unit, V005 PROJECT 11).

Guards: answers of FACT questions come from the play data (never invented), mistake questions stay COACH_REVIEW,
diagrams are computed from the play (start positions at the window start, passes = passer -> receiver), the catalog
item keeps contract-2 shape and is never marked published.
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'learn_unit'), os.path.join(ROOT, 'template', 'learn', 'tools')]

import build_unit as U  # noqa: E402
import diagram as D  # noqa: E402

CATALOG_KEYS = {'id', 'title', 'description', 'category', 'level', 'duration_s', 'language', 'thumbnail', 'objectives', 'order',
                'related', 'resources', 'questions', 'video_location', 'publication_status', 'access'}


def _play():
    # engine coords (x = -coach x): O1 top with ball passes to O2 on the right wing (engine x -5), O2 drives and lays up.
    tr = {'O1': [[0, 0, 8], [4, 0, 8]], 'O2': [[0, -5, 5], [1, -5, 5], [3, -1, 2], [4, -0.5, 1.8]],
          'O3': [[0, 5, 5], [4, 5, 5]], 'X1': [[0, 0, 7], [4, 0, 7]], 'X2': [[0, -4, 4.5], [1, -4, 4.5], [3, -1.2, 2.6], [4, -1, 2.4]]}
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 0.8, 'dribble': False},
            {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 0.8, 't1': 1.4},
            {'type': 'hold', 'player': 'O2', 'from': 1.4, 'to': 3.2, 'dribble': True},
            {'type': 'layup', 'player': 'O2', 't0': 3.3, 't1': 3.7, 'make': True}]
    players = [{'id': p, 'team': p[0]} for p in tr]
    return {'duration': 4, 'players': players, 'tracks': tr, 'ball': ball, 'actions': {}}


def _props():
    words, t = [], 0.2
    for s in ('The drive. Attack the gap.', 'Mistake one. Standing still.', 'Summary time.'):
        for w in s.split():
            words.append({'text': w, 'start': t, 'end': t + 0.3})
            t += 0.4
    learn = [{'type': 'chapter', 'from': 0.0, 'to': 1.0, 'n': 1, 'title': 'THE DRIVE'},
             {'type': 'chapter', 'from': 2.0, 'to': 2.5, 'n': 2, 'title': 'COMMON MISTAKES'},
             {'type': 'caption', 'from': 0.5, 'to': 1.5, 'text': 'ATTACK THE GAP'},
             {'type': 'verdict', 'from': 2.2, 'to': 2.6, 'kind': 'mistake', 'label': 'MISTAKE #1'},
             {'type': 'caption', 'from': 2.2, 'to': 2.6, 'text': 'STANDING STILL'},
             {'type': 'verdict', 'from': 2.7, 'to': 3.0, 'kind': 'correct', 'label': 'THE RIGHT WAY'},
             {'type': 'caption', 'from': 2.7, 'to': 3.0, 'text': 'MOVE ON THE PASS'},
             {'type': 'verdict', 'from': 3.1, 'to': 3.3, 'kind': 'mistake', 'label': 'MISTAKE #2'},
             {'type': 'caption', 'from': 3.1, 'to': 3.3, 'text': 'SLOW HELP'},
             {'type': 'verdict', 'from': 3.4, 'to': 3.6, 'kind': 'mistake', 'label': 'MISTAKE #3'},
             {'type': 'caption', 'from': 3.4, 'to': 3.6, 'text': 'NO BOX-OUT'},
             {'type': 'summary', 'from': 4.0, 'to': 5.0, 'items': [{'text': 'ATTACK THE GAP'}]}]
    shots = [{'id': 's1', 'at': 0.0, 'play': 'drive', 'remap': [[0, 0], [2, 4]]}]
    return {'episode': {'id': 'e2al-999', 'title': 'Test lesson', 'words': words, 'shots': shots, 'plays': {'drive': _play()}}, 'learn': learn}


def test_diagram_facts_from_play():
    spec, f = D.spec_from_play(_play(), 'x')
    assert f['passes'] == [('O1', 'O2', 0.8)]
    assert f['shots'][0][0] == 'O2'
    assert ('X2' in [r[0] for r in f['rotations']])
    p2 = next(p for p in spec['players'] if p['id'] == '2')
    assert p2['at'] == [5.0, 5.0]                      # engine x -5 -> coach x +5
    assert next(p for p in spec['players'] if p['id'] == '1')['ball']
    assert not spec['full']


def test_diagram_window_start():
    spec, f = D.spec_from_play(_play(), 'x', t0=1.5, t_end=4)
    assert f['passes'] == []                          # the pass happened before the window
    assert next(p for p in spec['players'] if p['id'] == '2')['ball']


def test_diagram_svg_brand():
    spec, _ = D.spec_from_play(_play(), 'x')
    svg = D.render(spec, 'footer text ' * 12)
    assert svg.startswith('<svg') and 'E2A LEARN' in svg and '#C9A24D' in svg.upper()


def test_unit_built_from_props(tmp_path):
    u = U.build(_props(), 'E2AL-999', str(tmp_path / 'E2AL-999'), video=None)
    assert u['status'] == 'PENDING_HUMAN_REVIEW'
    assert [c['title'] for c in u['chapters']] == ['The Drive', 'Common Mistakes']
    assert u['summary'][0]['key_sentences'][0] == 'The drive.'
    ex = u['examples'][0]
    assert os.path.isfile(tmp_path / 'E2AL-999' / ex['diagram'])
    fact = [q for q in u['questions'] if q['review'] == 'AUTO_VALIDATED']
    assert fact and next(o for o in fact[0]['options'] if o['correct'])['text'] == '2'   # O2 finishes
    mq = [q for q in u['questions'] if q['type'] == 'error_spot']
    assert len(mq) == 3 and all(q['review'] == 'COACH_REVIEW' for q in mq)
    assert next(o for o in mq[0]['options'] if o['correct'])['text'] == 'STANDING STILL'
    m = u['common_mistakes']
    assert m[0]['right_way'] and m[0]['fix_text'] == 'MOVE ON THE PASS' and not m[1]['right_way']
    assert u['conclusions'] == ['ATTACK THE GAP']
    item = u['catalog_item']
    assert CATALOG_KEYS <= set(item) and item['publication_status'] == 'UNPUBLISHED' and item['video_location'] == 'NOT_RENDERED'
    assert set(item['questions']) == {q['id'] for q in u['questions']}
    md = (tmp_path / 'E2AL-999' / 'UNIT.md').read_text()
    assert 'PENDING_HUMAN_REVIEW' in md and '## Comprehension questions' in md


def test_question_ids_unique_and_options_distinct(tmp_path):
    u = U.build(_props(), 'E2AL-999', str(tmp_path / 'u'))
    ids = [q['id'] for q in u['questions']]
    assert len(ids) == len(set(ids))
    for q in u['questions']:
        texts = [o['text'] for o in q['options']]
        assert len(texts) == len(set(texts)) == 3 and sum(o['correct'] for o in q['options']) == 1
        assert re.match(r'Q-UNIT-E2AL-999-', q['id'])


def test_real_units_if_present():
    """The three committed units (010, 012, 017) stay consistent with their diagrams."""
    base = os.path.join(ROOT, 'docs', 'e2a-learn', 'automation', 'units')
    for eid in ('E2AL-010', 'E2AL-012', 'E2AL-017'):
        p = os.path.join(base, eid, 'unit.json')
        if not os.path.isfile(p):
            continue
        u = json.load(open(p))
        assert u['status'] == 'PENDING_HUMAN_REVIEW' and u['catalog_item']['publication_status'] == 'UNPUBLISHED'
        assert len(u['examples']) >= 5 and len(u['questions']) >= 10
        for e in u['examples']:
            assert os.path.isfile(os.path.join(base, eid, e['diagram']))
