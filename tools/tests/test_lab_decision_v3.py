"""E2A Innovation Lab (Wave F, 2026-12-20): tests for decision simulator v3 (drive-and-kick credit, behind-the-shooter
term), the frozen held-out set 2 and the default-model rule. Synthetic frames for the unit rules; the regression test
dumps real plays (needs node)."""
import copy
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lab", "research"))
import decision_sim as DS  # noqa: E402

PLAYS = os.path.join(DS.TEMPLATE, 'tactical', 'plays')


def frame(P, h, t=0.0):
    return {'t': t, 'h': h, 'P': {k: [v[0], v[1], v[2] if len(v) > 2 else 0, v[3] if len(v) > 3 else 0, 0, 0]
                                  for k, v in P.items()}}


PLAY = {'players': [{'id': i, 'team': i[0]} for i in ('O1', 'O2', 'O3', 'X1', 'X2', 'X3')]}


@pytest.fixture(autouse=True)
def v3():
    keep = DS.MODEL
    DS.MODEL = DS.MODEL_NAMES['v3']
    yield
    DS.MODEL = keep
    DS.BEHIND = False


# ---------------------------------------------------------------- (b) behind the shooter
def test_behind_weight_geometry():
    q = (0.0, 7.0)                                     # shooter at the top, rim below him (y = 1.575)
    assert DS.behind_weight(q, (0.0, 8.0)) == pytest.approx(1.0)    # directly behind (farther from the rim)
    assert DS.behind_weight(q, (0.0, 6.0)) == 0.0                   # in front, between shooter and rim
    assert DS.behind_weight(q, (1.0, 7.0)) == pytest.approx(0.0, abs=1e-9)   # level / beside


def test_trailing_defender_contests_less_in_v3_only():
    # X1 1.3 m directly behind the shooter: v2 = tight, v3 = his distance counts double (2.6 m) -> open
    f = frame({'O1': (0, 7.5), 'O2': (6.9, 1.0), 'O3': (-6.9, 1.0), 'X1': (0, 8.8), 'X2': (6.0, 2.0), 'X3': (-6, 2)}, 'O1')
    s = DS.State(PLAY, f)
    DS.BEHIND = False; w2 = DS.shot_window(s, 'O1')
    DS.BEHIND = True; w3 = DS.shot_window(s, 'O1')
    assert w2['status'] != 'open' and w3['status'] == 'open'
    assert w3['behind'] == pytest.approx(1.0) and w3['d_eff'] == pytest.approx(2.6)
    # the same defender IN FRONT of the shooter is unchanged by the term
    f2 = frame({'O1': (0, 7.5), 'O2': (6.9, 1.0), 'O3': (-6.9, 1.0), 'X1': (0, 6.2), 'X2': (6.0, 2.0), 'X3': (-6, 2)}, 'O1')
    s2 = DS.State(PLAY, f2)
    DS.BEHIND = False; a = DS.shot_window(s2, 'O1')['status']
    DS.BEHIND = True; b = DS.shot_window(s2, 'O1')['status']
    assert a == b


# ---------------------------------------------------------------- (a) drive and kick
def kick_frame():
    # O1 drives from the top; X3 sits at the rim (help) and leaves O3 alone in the corner
    return frame({'O1': (0, 8.0), 'O2': (-6.6, 6.8), 'O3': (6.9, 1.0),
                  'X1': (0.4, 9.2), 'X2': (-6.0, 6.8), 'X3': (0.8, 2.4)}, 'O1')


def test_drive_and_kick_targets_the_helpers_man():
    f = kick_frame(); s = DS.State(PLAY, f)
    v2, w2 = DS.drive_value_v2(s, 'O1')
    v3, w3 = DS.drive_value_v3(PLAY, s, 'O1')
    assert 'X3' in w2['helpers']
    assert w3['kick']['helper'] == w3['helpers'][0] == 'X3'
    assert w3['kick']['to'] == 'O3'                     # the helper's man (nearest-defender rule)
    assert v3 >= v2 and w3['best'] == 'kick' and v3 == pytest.approx(w3['kick']['value'], abs=1e-3)


def test_helper_man_prefers_play_guards():
    play = {'players': [{'id': 'O1', 'team': 'O'}, {'id': 'O2', 'team': 'O'}, {'id': 'O3', 'team': 'O'},
                        {'id': 'X1', 'team': 'X'}, {'id': 'X2', 'team': 'X'}, {'id': 'X3', 'team': 'X', 'guards': 'O2'}]}
    s = DS.State(play, kick_frame())
    assert DS.helper_man(play, s, 'X3', 'O1') == 'O2'
    assert DS.helper_man(PLAY, s, 'X3', 'O1') == 'O3'


def test_no_help_means_no_kick_and_v2_receivers_are_not_recursive():
    f = frame({'O1': (0, 8.0), 'O2': (-6.9, 1.0), 'O3': (6.9, 1.0),
               'X1': (0.4, 9.2), 'X2': (-6.5, 1.2), 'X3': (6.5, 1.2)}, 'O1')
    s = DS.State(PLAY, f)
    v, w = DS.drive_value_v3(PLAY, s, 'O1')
    if not w['helpers']:
        assert 'kick' not in w and w['best'] == 'finish'
    opts = DS.options(PLAY, kick_frame())
    for o in opts:
        if o['id'].startswith('pass:'):
            assert 'kick' not in o['why']['receiver_drive']


def test_v3_deterministic_sorted_and_explained():
    f = kick_frame()
    a = DS.options(PLAY, copy.deepcopy(f)); b = DS.options(PLAY, copy.deepcopy(f))
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    assert all(o['explain'] for o in a)
    drive = next(o for o in a if o['id'] == 'drive')
    assert 'Kick:' in drive['explain']
    assert [o['value'] for o in a] == sorted((o['value'] for o in a), reverse=True)


def test_previous_models_still_selectable():
    for name in ('v0', 'v1', 'v1c', 'v2', 'v2a', 'v3', 'v3dk', 'v3bh'):
        DS.MODEL = DS.MODEL_NAMES[name]
        assert DS.options(PLAY, kick_frame())


# ---------------------------------------------------------------- frozen held-out set 2
def test_heldout2_is_frozen_disjoint_and_quoted():
    assert len(DS.HELDOUT2) >= 8
    plays2 = {h[0] for h in DS.HELDOUT2}
    assert not plays2 & ({c[0] for c in DS.CASES} | {h[0] for h in DS.HELDOUT})
    for pid, mark, exp, src in DS.HELDOUT2:
        assert pid.startswith('e2al')
        play = json.load(open(os.path.join(PLAYS, f'{pid}.json')))
        assert mark in play['marks']
        quoted = src.split('"')[1]
        assert quoted in play['title'], (pid, quoted)
        assert exp in ('shoot', 'drive', 'keep') or exp.startswith('pass:O')


# ---------------------------------------------------------------- regression on real plays (node dump)
def test_regression_and_default_rule():
    res = DS.compare(verbose=False, models=('v1', 'v2', 'v3'))
    # measured 2026-12-20 (Wave F): v1 7/10 4/12 6/16 | v2 6/10 6/12 7/16 | v3 7/10 6/12 7/16
    assert res['v1/original']['ok'] >= 7 and res['v1/heldout']['ok'] >= 4 and res['v1/heldout2']['ok'] >= 6
    assert res['v2/original']['ok'] >= 6 and res['v2/heldout']['ok'] >= 6 and res['v2/heldout2']['ok'] >= 7
    assert res['v3/original']['ok'] >= 7 and res['v3/heldout']['ok'] >= 6 and res['v3/heldout2']['ok'] >= 7
    # the default rule: v3 is the default only while it is >= v1 on every set
    assert all(res[f'v3/{k}']['ok'] >= res[f'v1/{k}']['ok'] for k in ('original', 'heldout', 'heldout2'))
    import importlib
    assert importlib.reload(DS).MODEL == DS.MODEL_NAMES['v3']
