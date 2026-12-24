"""E2A Innovation Lab S2 / learn5: new visual items (who_open / coverage / wrong_right / def_read + reads on the wave-4 lab
plays), certificate pool rebalance by difficulty, and the playbook player data (branch views + Last Man toggle).
Fast (no node) except the tests marked with node."""
import copy
import hashlib
import json
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'learnlab'))
import certify as CF  # noqa: E402
import s2_kinds as S2K  # noqa: E402
import validate_items as VI  # noqa: E402

ITEMS = os.path.join(REPO, 'tools', 'lab', 'learnlab', 'items.json')
NEW_KINDS = {'who_open', 'coverage', 'wrong_right', 'def_read'}


@pytest.fixture(scope='module')
def doc():
    return json.load(open(ITEMS))


def l5(d):
    return [i for i in d['items'] if i['id'].startswith('L5-')]


def first(d, kind, pred=lambda i: True):
    d = copy.deepcopy(d)
    return d, next(i for i in l5(d) if i['kind'] == kind and pred(i))


# ---------------------------------------------------------------- items
def test_l5_items_count_kinds_and_validation(doc):
    new = l5(doc)
    assert 20 <= len(new) <= 30
    assert NEW_KINDS | {'read', 'who_left'} == {i['kind'] for i in new}
    assert VI.validate(doc) == []
    assert sum(i['id'].startswith('LL-') for i in doc['items']) == 51       # wave-1 items kept
    for i in new:
        assert i['checks']['play_validator']['ok'] and i['situation']['play'].startswith('lab-')
        assert 'SOURCE_LAB_BOARD' in i['flags'] and 'REVIEW_REQUIRED' in i['review']


def test_coaching_judgement_is_never_auto_agree(doc):
    judged = {(i['kind'], i['answer_act']) for i in l5(doc) if 'COACH_JUDGEMENT' in i['flags']}
    assert {('coverage', 'hedge'), ('coverage', 'ice'), ('def_read', 'help')} <= judged
    assert all(i['status'] == 'COACH_REVIEW' for i in l5(doc) if 'COACH_JUDGEMENT' in i['flags'])
    d, it = first(doc, 'coverage', lambda i: 'COACH_JUDGEMENT' in i['flags'])
    it['status'] = 'AUTO_AGREE'
    assert any('status is not COACH_REVIEW' in e for e in VI.validate(d))


def test_coverage_answers_come_from_the_board(doc):
    for i in l5(doc):
        if i['kind'] == 'coverage':
            play = json.load(open(os.path.join(REPO, 'template', 'tactical', 'plays', i['situation']['play'] + '.json')))
            assert S2K.coverage_answer(play) == i['answer_act']
    covered = {i['answer_act'] for i in l5(doc) if i['kind'] == 'coverage'}
    assert covered == set(S2K.COVERAGES)


def test_flipped_coverage_is_caught(doc):
    d, it = first(doc, 'coverage')
    wrong = next(o for o in it['options'] if not o['correct'])
    for o in it['options']:
        o['correct'] = o is wrong
    it['answer'], it['answer_act'] = wrong['id'], wrong['act']
    assert any('board branch' in e for e in VI.validate(d))


def test_hidden_geometry_disagreement_is_caught(doc):
    d, it = first(doc, 'coverage', lambda i: not i['flags'] or 'GEOM_DISAGREE' not in i['flags'])
    it['checks']['geometry']['classes'] = ['unknown']
    assert any('GEOM_DISAGREE flag does not match' in e for e in VI.validate(d))


def test_coverage_prompt_leak_and_ambiguous_pair_are_caught(doc):
    d, it = first(doc, 'coverage')
    it['prompt'] += f" Hint: {it['answer_act']}."
    assert any('leaks the coverage' in e for e in VI.validate(d))
    d, it = first(doc, 'coverage', lambda i: i['answer_act'] == 'blitz')
    it['options'][-1 if not it['options'][-1]['correct'] else 0]['act'] = 'hedge'
    assert any('cannot separate' in e for e in VI.validate(d))


def test_who_open_flip_and_hidden_vi_disagreement(doc):
    d, it = first(doc, 'who_open')
    wrong = next(o for o in it['options'] if not o['correct'])
    for o in it['options']:
        o['correct'] = o is wrong
    it['answer'], it['answer_act'] = wrong['id'], wrong['act']
    assert any('receiver of the next pass' in e for e in VI.validate(d))
    d, it = first(doc, 'who_open', lambda i: 'VI_SEP_DISAGREE' in i['flags'])
    it['flags'].remove('VI_SEP_DISAGREE')
    assert any('VI_SEP_DISAGREE flag does not match' in e for e in VI.validate(d))


def test_wrong_right_pair(doc):
    wr = {i['situation']['play']: i for i in l5(doc) if i['kind'] == 'wrong_right'}
    assert wr[S2K.LM_PAIR['wrong']]['answer_act'] == 'wrong_guess' and wr[S2K.LM_PAIR['right']]['answer_act'] == 'right'
    m = wr[S2K.LM_PAIR['wrong']]['checks']['vi']['pair_measure']
    assert m['wrong']['O3_sep_m'] > m['right']['O3_sep_m'] + 0.5            # measured: the guess leaves the wing open
    d, it = first(doc, 'wrong_right')
    other = next(o for o in it['options'] if not o['correct'])
    for o in it['options']:
        o['correct'] = o is other
    it['answer'], it['answer_act'] = other['id'], other['act']
    assert any('clip label' in e for e in VI.validate(d))


def test_def_read_what_should_x3_do(doc):
    dr = [i for i in l5(doc) if i['kind'] == 'def_read']
    lm = next(i for i in dr if i['situation']['play'] == S2K.LM_PAIR['right'])
    assert lm['answer_act'] == 'stay_between' and 'X3' in lm['prompt'] and lm['situation']['t'] <= 2.429
    d, it = first(doc, 'def_read', lambda i: 'measured_action' in i['checks']['answer_evidence'])
    it['checks']['answer_evidence']['measured_action'] = 'stay_home'
    assert any('MEASURE_DISAGREE flag does not match' in e for e in VI.validate(d))


# ---------------------------------------------------------------- certificates (rebalance + grading + anti-repeat)
def test_pools_are_large_enough_and_balanced(doc):
    rep = CF.pool_report(doc['items'])
    for lv, r in rep.items():
        assert r['ok'], (lv, r)
    assert rep['foundation']['own'] >= 2 * CF.PASS_RULES['foundation']['n_items']
    assert rep['foundation']['mean_difficulty'] < rep['intermediate']['mean_difficulty'] < rep['advanced']['mean_difficulty']
    assert {'coverage', 'who_open'} <= set(rep['foundation']['kinds'])
    assert {'def_read', 'wrong_right'} <= set(rep['advanced']['kinds'])


def test_forms_draw_new_items_and_mix_difficulty(doc):
    items = doc['items']
    for lv, rule in CF.PASS_RULES.items():
        own = CF.eligible(items, lv)
        med = sorted(map(CF.difficulty, own))[len(own) // 2]
        seen_new = 0
        for s in range(12):
            f = CF.make_form(lv, f'seed{s}', items)
            by = {i['id']: i for i in items}
            assert len(f['items']) == rule['n_items']
            assert all(by[x['item_id']]['status'] == 'AUTO_AGREE' for x in f['items'])
            assert sum(by[x['item_id']]['level'] == lv for x in f['items']) >= rule['min_own_level']
            ds = [CF.difficulty(by[x['item_id']]) for x in f['items'] if by[x['item_id']]['level'] == lv]
            assert min(ds) < med <= max(ds) or len(set(ds)) == 1
            seen_new += sum(x['item_id'].startswith('L5-') for x in f['items'])
        assert seen_new > 0, lv


def test_anti_repeat_all_levels(doc):
    items = doc['items']
    for lv, rule in CF.PASS_RULES.items():
        for s in range(6):
            a = CF.make_form(lv, f'a{s}', items)
            b = CF.make_form(lv, f'b{s}', items, previous=[x['item_id'] for x in a['items']])
            ov = len({x['item_id'] for x in a['items']} & {x['item_id'] for x in b['items']})
            assert ov <= int(rule['n_items'] * CF.RETAKE_MAX_OVERLAP), (lv, s, ov)


def test_grading_with_new_kinds(doc):
    items = doc['items']
    for lv in CF.PASS_RULES:
        f = CF.make_form(lv, 'grade', items)
        full = CF.grade(f, CF.simulate_answers(f, items, 1.0, 'g'), seconds=30 * len(f['items']), items=items)
        zero = CF.grade(f, CF.simulate_answers(f, items, 0.0, 'g'), seconds=30 * len(f['items']), items=items)
        assert full['passed'] and full['pct'] == 100.0 and not zero['passed'] and zero['pct'] == 0.0


def test_difficulty_is_deterministic_and_bounded(doc):
    for i in doc['items']:
        d = CF.difficulty(i)
        assert 0 < d <= 1 and d == CF.difficulty(copy.deepcopy(i))


# ---------------------------------------------------------------- built pages
def player_data():
    p = os.path.join(REPO, 'interactive', 'learnlab-player', 'dist', 'e2a-playbook-player.html')
    html = open(p, encoding='utf-8').read()
    st = html.index('window.E2A_PLAYER_DATA = ') + len('window.E2A_PLAYER_DATA = ')
    return json.loads(html[st:html.index(';</script>', st)])


def test_player_has_branch_views_and_lm_toggle():
    data = player_data()
    ids = {pl['id'] for g in data['groups'] for pl in g['plays']}
    for pid in ('lab-lm-wrong-v4', 'lab-lm-right-v4', 'lab-s2-pnr-drop', 'lab-s2-pnr-switch', 'lab-s2-pnr-blitz', 'lab-s2-pnr-hedge',
                'lab-s2-pnr-ice', 'lab-s2-pnr-low-man-help-out', 'lab-s2-wing-pnr-drop-tb', 'lab-s2-wing-pnr-switch',
                'lab-s2-flare', 'lab-s2-split', 'lab-s2-backdoor-text', 'lab-s2-zoom-tb'):
        assert pid in ids or f'{pid}-v33c' in ids, pid
    bv = {g['name']: g for g in data['groups'] if g.get('view') == 'branch'}
    assert len(bv) >= 2
    for g in bv.values():
        assert len(g['plays']) >= 2 and all(pl.get('branch_label') and pl.get('outcome') for pl in g['plays'])
        assert 0 < g['fork'] < min(p['duration'] for p in g['plays'])
    pnr = next(g for g in bv.values() if any(p['id'].startswith('lab-s2-pnr-drop') for p in g['plays']))
    assert len(pnr['plays']) >= 5
    lm = next(g for g in data['groups'] if g.get('view') == 'wrongright')
    assert {p['wr'] for p in lm['plays']} == {'wrong', 'right'} and abs(lm['fork'] - 2.429) < 1e-6
    assert lm['fork_measured'] >= lm['fork'] - 1e-6        # no visible divergence before the authored fork
    for g in data['groups']:
        for pl in g['plays']:
            src = os.path.join(REPO, 'template', 'tactical', 'plays', f"{pl['id']}.json")
            assert pl['validator']['ok'] and hashlib.sha256(open(src, 'rb').read()).hexdigest() == pl['sha256']


def test_v33c_copies_have_identical_tracks_and_ball():
    import glob
    for f in glob.glob(os.path.join(REPO, 'template', 'tactical', 'plays', 'lab-s2-*-v33c.json')):
        a, b = json.load(open(f)), json.load(open(f.replace('-v33c', '')))
        assert a['tracks'] == b['tracks'] and a['ball'] == b['ball'], f


def test_cert_page_embeds_new_pool_and_disclaimer():
    p = os.path.join(REPO, 'interactive', 'learnlab-cert', 'dist', 'e2a-iq-certificates.html')
    html = open(p, encoding='utf-8').read()
    st = html.index('window.E2A_CERT_DATA = ') + len('window.E2A_CERT_DATA = ')
    data = json.loads(html[st:html.index(';</script>', st)])
    assert 'Not an official' in data['disclaimer']
    assert any(p['id'].startswith('L5-') for p in data['pool'])
    assert all('difficulty' in p for p in data['pool'])
    app = open(os.path.join(REPO, 'interactive', 'learnlab-cert', 'src', 'app.js')).read()
    assert '${p.play} @' not in app          # play ids (lab-lm-wrong-v4 ...) are not shown during the quiz
    assert {p['kind'] for p in data['pool']} >= {'coverage', 'who_open', 'wrong_right', 'def_read'}


@pytest.mark.skipif(shutil.which('node') is None, reason='node not available')
def test_deep_coverage_geometry_rederived(doc):
    sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'research'))
    import decision_sim as DS
    it = next(i for i in l5(doc) if i['kind'] == 'coverage' and i['answer_act'] == 'switch')
    play, frames = DS.cached_dump(it['situation']['play'])
    r = it['checks']['answer_evidence']['roles']
    g = S2K.classify_coverage(frames, r['handler'], r['screener'], r['ball_defender'], r['screener_defender'],
                              it['checks']['geometry']['window'][0], it['situation']['t'])
    assert g['classes'] == it['checks']['geometry']['classes'] == ['switch']
