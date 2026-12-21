"""Tests for the continuous-learning tooling itself (tools/learn_knowledge): the error library must stay
valid, a correction cannot enter without evidence, and a pre-render check never reports PASS for a rule
it could not evaluate (no audio / SRT / external tool given).

Run: python3 -m pytest -q template/learn/tools/tests/test_regression_tooling.py
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
LK = os.path.join(ROOT, 'tools', 'learn_knowledge')
sys.path[:0] = [LK, os.path.join(ROOT, 'template', 'learn', 'tools')]

import build as B  # noqa: E402
import learn_knowledge as K  # noqa: E402


def _props():
    """Minimal props: one 3-player play shown in one shot, no v33legs (legs gate must fire)."""
    tr = {'O1': [[0, 0, 8], [2, 0, 6]], 'O2': [[0, 5, 5], [2, 5, 5]], 'X1': [[0, 0, 7], [2, 0, 5.5]]}
    play = {'duration': 2, 'players': [{'id': 'O1', 'team': 'O'}, {'id': 'O2', 'team': 'O'}, {'id': 'X1', 'team': 'X', 'guards': 'O1'}],
            'tracks': tr, 'ball': [{'type': 'hold', 'from': 0, 'to': 2, 'player': 'O1', 'dribble': True}], 'actions': {}, 'v33': True}
    return {'episode': {'id': 'e2al-test', 'title': 'Test', 'fps': 30, 'words': [{'text': 'Hello', 'start': 0.1, 'end': 0.4}],
                        'shots': [{'id': 's1', 'at': 0, 'play': 'p1', 'remap': [[0, 0], [2, 2]]}], 'plays': {'p1': play}},
            'learn': []}


def test_err_proc_library_valid():
    """ERR-PROC-STALE-REGISTRY family: the built library validates (ids, evidence, tests exist by AST)."""
    errs, idx = B.build(write=False)
    assert errs == []
    assert idx['counts']['errors'] >= 40
    assert idx['counts']['errors_with_test'] >= 40


def test_add_error_requires_evidence(tmp_path):
    e = dict(K.TEMPLATE)
    e.update(id='ERR-TEST-NO-EVIDENCE', title='t', category='process', severity='P3', description='d', root_cause='r',
             affected=['E2AL-000 V1'], fix='f', prevention_rule='p', test=None, detector=None, detector_limits='none',
             validation='PENDING_HUMAN_REVIEW', evidence=[])
    assert any('evidence' in x for x in K.validate_new(e, K.load_errors()))


def test_add_error_store_roundtrip(tmp_path):
    e = dict(K.TEMPLATE)
    e.update(id='ERR-TEST-ROUNDTRIP', title='t', category='process', severity='P3', description='d', root_cause='r',
             affected=['E2AL-000 V1'], fix='f', prevention_rule='p', test=None, detector=None, detector_limits='none',
             validation='PENDING_HUMAN_REVIEW', evidence=['unit test fixture'])
    src, store = tmp_path / 'e.json', tmp_path / 'store.json'
    src.write_text(json.dumps(e))
    assert K.main(['add-error', '--from', str(src), '--store', str(store), '--no-build']) == 0
    assert json.loads(store.read_text())['errors'][0]['id'] == 'ERR-TEST-ROUNDTRIP'
    dup = dict(e, id=K.load_errors()[0]['id'])
    src.write_text(json.dumps(dup))
    assert K.main(['add-error', '--from', str(src), '--store', str(store), '--no-build']) == 1


def test_check_never_passes_unchecked_rules(tmp_path):
    p = tmp_path / 'props.json'
    p.write_text(json.dumps(_props()))
    md, js = tmp_path / 'c.md', tmp_path / 'c.json'
    rc = K.main(['check', str(p), '--md', str(md), '--json', str(js), '--quiet'])
    text = md.read_text()
    assert rc == 1                                   # K-LEGS-FLAG gate (no v33legs)
    assert '| ERR-ANIM-LEGS-LUNGE | FAIL (gate)' in text
    assert '| ERR-AV-LOUDNESS | NOT_CHECKED' in text  # no master given -> never PASS
    assert '| ERR-SRT-LIMITS | NOT_CHECKED' in text
    assert json.loads(js.read_text())['gate'] == 'FAIL'


def test_checklist_topics(tmp_path):
    out = tmp_path / 'cl.md'
    assert K.main(['checklist', '--title', 'zone test', '--topics', 'zone', '--out', str(out)]) == 0
    t = out.read_text()
    assert t.startswith('# Pre-production checklist') and '- [ ]' in t and 'zone' in t.lower()
