"""E2A Innovation Lab S2 / learnlab: tests for 7.1 items, 7.2 certificates and the 7.3 player data (fast: no node, except
the one test marked deep that re-derives a read item through the engine dump)."""
import copy
import datetime as dt
import hashlib
import json
import os
import shutil
import sys
import tempfile

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'learnlab'))
import certify as CF  # noqa: E402
import validate_items as VI  # noqa: E402

ITEMS = os.path.join(REPO, 'tools', 'lab', 'learnlab', 'items.json')


@pytest.fixture(scope='module')
def doc():
    return json.load(open(ITEMS))


def errs(d):
    return VI.validate(d)


# ---------------------------------------------------------------- 7.1 items
def test_items_validate(doc):
    assert errs(doc) == []
    assert 30 <= len(doc['items']) <= 120
    assert {'read', 'who_left', 'coach_eye'} <= {i['kind'] for i in doc['items']}


def test_every_item_is_on_a_validated_play(doc):
    for it in doc['items']:
        pv = it['checks']['play_validator']
        assert pv['ok'] and pv['failed'] == 0, it['id']


def test_disagreements_are_visible_not_hidden(doc):
    flagged = [i for i in doc['items'] if any(f.endswith('DISAGREE') for f in i['flags'])]
    assert flagged, 'the sim disagrees on some items: they must be listed'
    assert all(i['status'] == 'COACH_REVIEW' for i in flagged)


def _first(doc, kind):
    d = copy.deepcopy(doc)
    return d, next(i for i in d['items'] if i['kind'] == kind)


def test_flipped_answer_is_caught(doc):
    d, it = _first(doc, 'read')
    wrong = next(o for o in it['options'] if not o['correct'])
    for o in it['options']:
        o['correct'] = o is wrong
    it['answer'], it['answer_act'] = wrong['id'], wrong['act']
    assert any('what the validated play does' in e for e in errs(d))


def test_hidden_sim_disagreement_is_caught(doc):
    d = copy.deepcopy(doc)
    it = next(i for i in d['items'] if 'SIM_DISAGREE' in i['flags'])
    it['flags'].remove('SIM_DISAGREE')
    assert any('SIM_DISAGREE flag does not match' in e for e in errs(d))


def test_flagged_item_marked_auto_agree_is_caught(doc):
    d = copy.deepcopy(doc)
    it = next(i for i in d['items'] if i['status'] == 'COACH_REVIEW')
    it['status'] = 'AUTO_AGREE'
    assert any('status is not COACH_REVIEW' in e for e in errs(d))


def test_prompt_leak_is_caught(doc):
    d = copy.deepcopy(doc)
    it = next(i for i in d['items'] if i['answer_act'].startswith('pass:'))
    it['prompt'] += ' Hint: ' + it['answer_act'].split(':')[1]
    assert any('leaks the answer' in e for e in errs(d))


def test_changed_play_invalidates_item(doc):
    d, it = _first(doc, 'read')
    it['checks']['play_sha256'] = '0' * 64
    assert any('changed since the item was generated' in e for e in errs(d))


def test_unvalidated_play_is_caught(doc):
    d, it = _first(doc, 'coach_eye')
    it['checks']['play_validator'] = dict(it['checks']['play_validator'], ok=False, failed=2)
    assert any('not validated' in e for e in errs(d))


def test_wrong_who_left_defender_is_caught(doc):
    d, it = _first(doc, 'who_left')
    other = next(o for o in it['options'] if not o['correct'])
    for o in it['options']:
        o['correct'] = o is other
    it['answer'], it['answer_act'] = other['id'], other['act']
    assert any("is not" in e and "defender" in e for e in errs(d))


def test_bad_level_and_too_many_overlays_are_caught(doc):
    d, it = _first(doc, 'read')
    it['level'] = 'expert'
    it['visual_explanation']['vi_layers'] = ['lanes', 'roles', 'shot']
    e = errs(d)
    assert any('level expert' in x for x in e) and any('2 overlays' in x for x in e)


def test_learn_link_must_match_e2al_family(doc):
    d = copy.deepcopy(doc)
    it = next(i for i in d['items'] if i['situation']['play'].startswith('e2al3-'))
    it['linked_learn']['e2al'] = 'E2AL-004'
    assert any("not the play's own master" in e for e in errs(d))


def test_no_overlap_with_rtd_or_learn_iq(doc):
    assert not doc['dedupe']['rtd'] and not doc['dedupe']['learn_iq_v03']


@pytest.mark.skipif(shutil.which('node') is None, reason='node not available')
def test_deep_rederive_one_read_from_engine_dump(doc):
    sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'research'))
    import gen_items as G
    it = next(i for i in doc['items'] if i['kind'] == 'read' and i['situation']['play'] == 'ddrag-a-pop')
    play, frames = G.DS.cached_dump('ddrag-a-pop')
    ans, _ = G.answer_from_play(play, frames, it['situation']['t'], it['situation']['mark'], None)
    assert ans == it['answer_act'] == 'pass:O4'


# ---------------------------------------------------------------- 7.2 certificates
@pytest.fixture()
def items(doc):
    return doc['items']


def test_forms_only_use_auto_agree_items(items):
    for lv in CF.PASS_RULES:
        f = CF.make_form(lv, 's1', items)
        by = {i['id']: i for i in items}
        assert len(f['items']) == CF.PASS_RULES[lv]['n_items']
        assert all(by[x['item_id']]['status'] == 'AUTO_AGREE' for x in f['items'])


def test_form_is_deterministic_and_randomised(items):
    a, b, c = CF.make_form('intermediate', 's1', items), CF.make_form('intermediate', 's1', items), CF.make_form('intermediate', 's2', items)
    assert a == b and a['form_id'] != c['form_id']


def test_retake_overlap_limit(items):
    a = CF.make_form('intermediate', 's1', items)
    b = CF.make_form('intermediate', 's9', items, previous=[x['item_id'] for x in a['items']])
    assert len({x['item_id'] for x in a['items']} & {x['item_id'] for x in b['items']}) <= 5


def test_grade_pass_fail_and_anti_guessing(items):
    f = CF.make_form('foundation', 's1', items)
    right = CF.simulate_answers(f, items, 1.0, 'x')
    assert CF.grade(f, right, seconds=200, items=items)['passed']
    assert 'TOO_FAST' in CF.grade(f, right, seconds=8, items=items)['flags']
    allA = {x['item_id']: 'A' for x in f['items']}
    g = CF.grade(f, allA, seconds=200, items=items)
    assert not g['passed'] and 'SAME_KEY_PATTERN' in g['flags']
    wrong = CF.simulate_answers(f, items, 0.0, 'x')
    g = CF.grade(f, wrong, seconds=200, items=items)
    assert g['pct'] == 0 and not g['passed'] and all(r['explanation'] for r in g['rows'])


def test_retake_rules():
    now = dt.datetime(2026, 12, 20, 12)
    assert CF.can_retake([], now)[0]
    assert not CF.can_retake([(now - dt.timedelta(hours=2)).isoformat()], now)[0]
    three = [(now - dt.timedelta(days=d)).isoformat() for d in (2, 5, 9)]
    assert not CF.can_retake(three, now)[0]
    assert CF.can_retake([(now - dt.timedelta(days=d)).isoformat() for d in (2, 40, 50)], now)[0]


def test_certificate_hmac_verify_and_tamper(items, monkeypatch):
    monkeypatch.delenv(CF.ENV_SECRET, raising=False)
    f = CF.make_form('foundation', 's1', items)
    res = CF.grade(f, CF.simulate_answers(f, items, 1.0, 'x'), seconds=200, items=items)
    rec = CF.issue(res, ' Alex   Example ', date='2026-12-20')
    assert rec['demo'] and rec['name'] == 'Alex Example' and 'Not an official' in rec['disclaimer']
    assert CF.verify(rec)
    assert not CF.verify(dict(rec, level='advanced'))
    assert not CF.verify(dict(rec, pct=80.0))
    # with a real secret the demo record no longer verifies, and a record issued with it does
    monkeypatch.setenv(CF.ENV_SECRET, 'unit-test-secret')
    assert not CF.verify(rec)
    rec2 = CF.issue(res, 'Alex Example', date='2026-12-20')
    assert not rec2['demo'] and CF.verify(rec2) and rec2['code'] != rec['code']


def test_no_certificate_without_pass(items):
    f = CF.make_form('foundation', 's1', items)
    res = CF.grade(f, CF.simulate_answers(f, items, 0.0, 'x'), seconds=200, items=items)
    with pytest.raises(ValueError):
        CF.issue(res, 'X')


def test_certificate_png_pdf(items, monkeypatch):
    monkeypatch.delenv(CF.ENV_SECRET, raising=False)
    f = CF.make_form('advanced', 's1', items)
    res = CF.grade(f, CF.simulate_answers(f, items, 1.0, 'x'), seconds=300, items=items)
    rec = CF.issue(res, 'Alex Example', date='2026-12-20')
    td = tempfile.mkdtemp()
    png = CF.render_png(rec, os.path.join(td, 'c.png'))
    pdf = CF.render_pdf(rec, png, os.path.join(td, 'c.pdf'))
    from PIL import Image
    assert Image.open(png).size == (1754, 1240)
    assert open(pdf, 'rb').read(4) == b'%PDF'


def test_no_secret_in_repo_files():
    for root in ('tools/lab/learnlab', 'interactive/learnlab-cert/src'):
        for fn in os.listdir(os.path.join(REPO, root)):
            p = os.path.join(REPO, root, fn)
            if os.path.isfile(p):
                txt = open(p, errors='ignore').read()
                assert 'E2A_CERT_SECRET=' not in txt


# ---------------------------------------------------------------- 7.3 player data (built file)
def test_player_dist_embeds_validated_dumps():
    p = os.path.join(REPO, 'interactive', 'learnlab-player', 'dist', 'e2a-playbook-player.html')
    html = open(p, encoding='utf-8').read()
    start = html.index('window.E2A_PLAYER_DATA = ') + len('window.E2A_PLAYER_DATA = ')
    data = json.loads(html[start:html.index(';</script>', start)])
    assert data['groups'] and not data['refused']
    for g in data['groups']:
        for pl in g['plays']:
            assert pl['validator']['ok']
            src = os.path.join(REPO, 'template', 'tactical', 'plays', f"{pl['id']}.json")
            assert hashlib.sha256(open(src, 'rb').read()).hexdigest() == pl['sha256']
            assert abs(pl['frames'][-1]['t'] - pl['duration']) < 0.1
        if len(g['plays']) > 1:
            assert 0 < g['fork'] < min(p['duration'] for p in g['plays'])
