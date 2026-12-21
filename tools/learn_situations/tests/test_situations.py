"""Tests for the E2A Learn V005 situations (data validator, branch divergence, ball rules, branch builder).
    python3 -m pytest -q tools/learn_situations/tests"""
import copy
import json
import math
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import sitlib as sl  # noqa: E402
import sit_validate as V  # noqa: E402

DOC = json.load(open(V.SIT))
PLAYS = {}
for s in DOC['situations']:
    for pid in [s['play']] + [c['outcome_play'] for c in s['choices']]:
        PLAYS[pid] = V.load_play(pid)
HAVE_PROPS = any(os.path.exists(d) for d in sl.PROPS_DIRS)


def sit(i=0):
    return copy.deepcopy(DOC['situations'][i])


# ------------------------------------------------------------------ data contract
def test_real_data_passes():
    assert V.check_data(DOC) == []
    assert len(DOC['situations']) >= 8
    for s in DOC['situations']:
        assert V.check_diverge(s, PLAYS) == []
        assert V.check_react(s, PLAYS) == []


REQUIRED_TOPICS = {'pnr-drop', 'pnr-blitz', 'low-man', 'weakside-help', 'attack-closeout', 'x-out', 'three-on-two', 'stagger-read'}


def test_required_topics_present():
    assert REQUIRED_TOPICS <= {s['id'] for s in DOC['situations']}


@pytest.mark.parametrize('mut,msg', [
    (lambda s: s['choices'][1].__setitem__('quality', 'best'), 'exactly one best'),
    (lambda s: s['choices'][0].__setitem__('quality', 'poor'), 'exactly one best'),
    (lambda s: s['choices'][0].__setitem__('quality', 'great'), 'bad quality'),
    (lambda s: s['choices'][0].__setitem__('why', ''), 'missing why'),
    (lambda s: s['choices'][0].pop('outcome_play'), 'missing outcome_play'),
    (lambda s: s.__setitem__('level', 'L9'), 'bad level'),
    (lambda s: s.__setitem__('review', 'APPROVED'), 'review flag'),
    (lambda s: s['lessons'][0].__setitem__('lesson', 'E2AL-4'), 'bad lesson link'),
    (lambda s: s['choices'][0].__setitem__('why', s['choices'][0]['why'] + ' (E2AL-004 9:59)'), 'cites 9:59'),
    (lambda s: s.__setitem__('choices', s['choices'][:1]), 'choices (2-4)'),
    (lambda s: s['choices'][1].__setitem__('id', s['choices'][0]['id']), 'duplicate choice ids'),
])
def test_data_corruptions_are_caught(mut, msg):
    d = {'schema': 'e2a.learn.situation/v1', 'situations': [sit(0)]}
    mut(d['situations'][0])
    errs = V.check_data(d)
    assert any(msg in e for e in errs), errs


def test_schema_name_checked():
    assert any('schema' in e for e in V.check_data({'schema': 'x', 'situations': []}))


# ------------------------------------------------------------------ branch divergence
def _with_play(s, cid, play):
    plays = dict(PLAYS)
    c = next(x for x in s['choices'] if x['id'] == cid)
    c['outcome_play'] = play['id'] = 'tmp-' + cid
    plays[play['id']] = play
    return plays


def test_divergence_detects_a_change_before_the_pause():
    s = sit(0)
    p = copy.deepcopy(PLAYS[s['choices'][1]['outcome_play']])
    T = s['pause_t']
    for w in p['tracks']['X3']:
        if T - 0.6 < w[0] < T:
            w[1] += 0.2
    errs = V.check_diverge(s, _with_play(s, s['choices'][1]['id'], p))
    assert any('not identical before the pause' in e for e in errs), errs


def test_divergence_ignores_changes_after_the_pause():
    s = sit(0)
    p = copy.deepcopy(PLAYS[s['choices'][1]['outcome_play']])
    T = s['pause_t']
    for w in p['tracks']['X3']:
        if w[0] > T + 0.05:
            w[1] += 0.2
    assert V.check_diverge(s, _with_play(s, s['choices'][1]['id'], p)) == []


def test_divergence_detects_changed_ball_holder_at_pause():
    s = sit(0)
    p = copy.deepcopy(PLAYS[s['choices'][1]['outcome_play']])
    for e in p['ball']:
        if e['type'] == 'hold' and e['from'] <= s['pause_t'] <= e['to']:
            e['player'] = 'O3'
    errs = V.check_diverge(s, _with_play(s, s['choices'][1]['id'], p))
    assert any('holder at pause' in e or 'ball events' in e for e in errs), errs


def test_identical_outcomes_are_rejected():
    s = sit(0)
    s['choices'][1]['outcome_play'] = s['choices'][0]['outcome_play']
    errs = V.check_diverge(s, PLAYS)
    assert any('do not diverge' in e for e in errs), errs


def test_every_branch_identical_before_pause_exactly():
    """positions of every player in every branch == the situation play for t <= pause_t (1 mm), sampled at 100 Hz"""
    for s in DOC['situations']:
        ref = PLAYS[s['play']]
        for c in s['choices']:
            p = PLAYS[c['outcome_play']]
            t = 0.0
            while t <= s['pause_t']:
                for k in ref['tracks']:
                    assert math.dist(sl.ppos(ref['tracks'][k], t), sl.ppos(p['tracks'][k], t)) < 1e-3, (s['id'], c['id'], k, t)
                t = round(t + 0.01, 3)


# ------------------------------------------------------------------ ball rules / FIBA
def test_ball_rules_real_plays():
    for p in PLAYS.values():
        assert V.check_ball(p) == [], p['id']
        assert V.check_three_seconds(p) == [], p['id']


def test_travel_is_caught():
    p = copy.deepcopy(PLAYS['learn-sit-pnr-drop-a'])
    for e in p['ball']:
        if e['type'] == 'hold' and e.get('dribble'):
            e.pop('dribble')
    assert any('travel' in e for e in V.check_ball(p))


def test_pass_from_non_holder_is_caught():
    p = copy.deepcopy(PLAYS['learn-sit-x-out-a'])
    next(e for e in p['ball'] if e['type'] == 'pass')['from'] = 'O5'
    assert any('holder is' in e for e in V.check_ball(p))


def test_three_seconds_is_caught():
    p = copy.deepcopy(PLAYS['learn-sit-pnr-blitz-a'])
    p['ball'] = [e for e in p['ball'] if e['type'] != 'shot']
    p['tracks']['O3'] = [[0, 0.5, 3.0], [p['duration'], 0.5, 3.0]]
    assert any('Art. 26' in e for e in V.check_three_seconds(p))


def test_defenders_must_react():
    s = sit(0)
    p = copy.deepcopy(PLAYS[s['choices'][1]['outcome_play']])
    T = s['pause_t']
    for x in [q['id'] for q in p['players'] if q['team'] == 'X']:
        p['tracks'][x] = sl.cut_track(p['tracks'][x], T) + [[p['duration'], *sl.ppos(p['tracks'][x], T)]]
    errs = V.check_react(s, _with_play(s, s['choices'][1]['id'], p))
    assert any('no defender reacts' in e for e in errs), errs


# ------------------------------------------------------------------ branch builder (needs the master props cache)
@pytest.mark.skipif(not HAVE_PROPS, reason='no master props cache')
def test_branch_prefix_and_velocity_continuity():
    base, _ = sl.load_master('044', 'drop')
    T = 2.6
    b = sl.Branch(base, T, 'tmp', 'tmp')
    b.keep('O2', 'O3', 'O4', 'X2', 'X3', 'X4', 'O5', 'X5', 'X1')
    b.drive('O1', [(1.0, 7.5)], speed=3.0)
    d = b.finalize()
    tr, tb = d['tracks']['O1'], base['tracks']['O1']
    t = 0.0
    while t <= T:
        assert math.dist(sl.ppos(tr, t), sl.ppos(tb, t)) < 1e-3
        t += 0.01
    # bounded acceleration across the pause (finite differences at 1/120 s, as test-play)
    DT = 1 / 120
    vs = []
    t = T - 0.2
    while t < T + 1.0:
        a, c = sl.ppos(tr, t), sl.ppos(tr, t + DT)
        vs.append(((c[0] - a[0]) / DT, (c[1] - a[1]) / DT))
        t += DT
    acc = max(math.hypot(v2[0] - v1[0], v2[1] - v1[1]) / DT for v1, v2 in zip(vs, vs[1:]))
    assert acc < 22, acc


@pytest.mark.skipif(not HAVE_PROPS, reason='no master props cache')
def test_graft_matches_base_then_sibling():
    base, _ = sl.load_master('044', 'lowman')
    sib, _ = sl.load_master('044', 'late')
    T, bl = 1.6, 0.6
    g = sl.graft(base, sib, T, 'tmp', 'tmp', bl)
    for k in base['tracks']:
        for t in (0.0, 0.8, T):
            assert math.dist(sl.ppos(g['tracks'][k], t), sl.ppos(base['tracks'][k], t)) < 1e-3
        for t in (T + bl + 0.1, sib['duration'] - 0.1):
            assert math.dist(sl.ppos(g['tracks'][k], t), sl.ppos(sib['tracks'][k], t)) < 1e-3
    assert g['learnMeta']['sibling'] == sib['id']


@pytest.mark.skipif(not HAVE_PROPS, reason='no master props cache')
def test_pause_inside_a_pass_is_refused():
    base, _ = sl.load_master('044', 'blitz')
    p = next(e for e in base['ball'] if e['type'] == 'pass')
    with pytest.raises(ValueError):
        sl.Branch(base, (p['t0'] + p['t1']) / 2, 'tmp', 'tmp')


@pytest.mark.skipif(not HAVE_PROPS, reason='no master props cache')
def test_quotes_grounded_in_master_narration():
    errs, n, skipped = V.check_grounding(DOC)
    assert errs == [] and n >= 40


# ------------------------------------------------------------------ exports
def test_exam_items_contract():
    f = os.path.join(sl.REPO, 'interactive', 'learn-situations', 'exam_items.json')
    d = json.load(open(f))
    assert d['schema'] == 'e2a.learn.qbank/v1'
    assert len(d['questions']) == len(DOC['situations'])
    for q in d['questions']:
        assert q['media']['kind'] == 'situation' and q['media']['ref'] in {s['id'] for s in DOC['situations']}
        assert sum(o['correct'] for o in q['options']) == 1
        assert q['level'] in ('L1', 'L2', 'L3') and 1 <= q['difficulty'] <= 5
        assert q['review'] == 'COACH_REVIEW'
