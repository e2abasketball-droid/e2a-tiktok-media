"""E2A Innovation Lab (Wave C, 2026-12-20): tests for decision simulator v2 (pass types, help recovery, determinism)
and the Read the Defense check. Synthetic frames for the unit rules; the regression tests dump real plays (needs node)."""
import copy
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lab", "research"))
import decision_sim as DS  # noqa: E402
import rtd_check as RC  # noqa: E402


def frame(P, h, t=0.0):
    return {'t': t, 'h': h, 'P': {k: [v[0], v[1], v[2] if len(v) > 2 else 0, v[3] if len(v) > 3 else 0, 0, 0]
                                  for k, v in P.items()}}


PLAY = {'players': [{'id': i, 'team': i[0]} for i in ('O1', 'O2', 'O3', 'X1', 'X2', 'X3')]}


@pytest.fixture(autouse=True)
def v2():
    keep = DS.MODEL
    DS.MODEL = DS.MODEL_NAMES['v2']; DS.LEAD_PASS = True
    yield
    DS.MODEL = keep


# ---------------------------------------------------------------- pass types
def test_chest_only_without_near_defender():
    s = DS.State(PLAY, frame({'O1': (0, 8), 'O2': (5, 7), 'O3': (-5, 2), 'X1': (0, 4), 'X2': (6, 3), 'X3': (-6, 6)}, 'O1'))
    assert DS.pass_types_for(s, 'O1', 'O2') == (['chest'], [])


def test_near_passer_defender_offers_bounce_and_overhead():
    # X1 1.7 m along the line, 0.5 m off it: chest is closed (past the 1.5 m on-ball skip), the overhead goes over him
    s = DS.State(PLAY, frame({'O1': (0, 8), 'O2': (5, 8), 'O3': (-5, 2), 'X1': (1.7, 8.5), 'X2': (6, 3), 'X3': (-6, 6)}, 'O1'))
    types, near = DS.pass_types_for(s, 'O1', 'O2')
    assert types == ['chest', 'bounce', 'overhead'] and near == ['X1']
    assert DS.lane_status_typed(s, 'O1', 'O2', 'chest')[0] == 'closed'
    st, by, L, cleared = DS.lane_status_typed(s, 'O1', 'O2', 'overhead')
    assert cleared == ['X1'] and st == 'available'
    opt = [o for o in DS.options(PLAY, frame({'O1': (0, 8), 'O2': (5, 8), 'O3': (-5, 2), 'X1': (1.7, 8.5), 'X2': (6, 3),
                                              'X3': (-6, 6)}, 'O1')) if o['id'] == 'pass:O2'][0]
    assert opt['why']['type'] == 'overhead'


def test_bounce_beats_a_defender_in_your_face(monkeypatch):
    # with the v1 on-ball skip off for the chest pass, a defender 1.0 m out closes the chest lane; the bounce goes under
    monkeypatch.setattr(DS, 'CHEST_ONBALL_SKIP', False)
    s = DS.State(PLAY, frame({'O1': (0, 8), 'O2': (5, 8), 'O3': (-5, 2), 'X1': (1.0, 8.5), 'X2': (6, 3), 'X3': (-6, 6)}, 'O1'))
    assert DS.lane_status_typed(s, 'O1', 'O2', 'chest')[0] == 'closed'
    st, by, L, cleared = DS.lane_status_typed(s, 'O1', 'O2', 'bounce')
    assert cleared == ['X1'] and st == 'available'


def test_defender_on_the_line_beats_every_type():
    s = DS.State(PLAY, frame({'O1': (0, 8), 'O2': (5, 8), 'O3': (-5, 2), 'X1': (1.7, 8.1), 'X2': (6, 3), 'X3': (-6, 6)}, 'O1'))
    for pt in ('chest', 'bounce', 'overhead'):
        assert DS.lane_status_typed(s, 'O1', 'O2', pt)[0] == 'closed', pt


def test_overhead_clears_a_step_away_not_in_your_face():
    base = {'O1': (0, 8), 'O2': (6, 8), 'O3': (-5, 2), 'X2': (6, 3), 'X3': (-6, 6)}
    s_far = DS.State(PLAY, frame({**base, 'X1': (1.8, 8.5)}, 'O1'))
    s_face = DS.State(PLAY, frame({**base, 'X1': (0.5, 8.5)}, 'O1'))
    assert 'X1' in DS.lane_status_typed(s_far, 'O1', 'O2', 'overhead')[3]
    assert 'X1' not in DS.lane_status_typed(s_face, 'O1', 'O2', 'overhead')[3]


def test_skip_pass_is_slower_and_gives_more_recovery():
    s = DS.State(PLAY, frame({'O1': (5, 7), 'O2': (-6.6, 1.0), 'O3': (0, 3), 'X1': (4.5, 6.4), 'X2': (-1.0, 4.5),
                              'X3': (0.5, 2.5)}, 'O1'))
    assert DS.pass_types_for(s, 'O1', 'O2')[0] == ['skip']
    L = DS.dist(s.pos['O1'], s.pos['O2'])
    t_chest, t_skip = L / DS.PASS_TYPES['chest']['speed'], L / DS.PASS_TYPES['skip']['speed']
    assert t_skip > t_chest
    _, a = DS.recover_during_flight(s.project(t_chest), 'O2', t_chest)
    _, b = DS.recover_during_flight(s.project(t_skip), 'O2', t_skip)
    assert b['run_m'] > a['run_m'] and b['to_m'] <= a['to_m']


# ---------------------------------------------------------------- recovery
def test_recovery_limits_come_from_qc_limits():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lab", "qc"))
    from limits import LIMITS
    assert DS.REC_ACCEL <= LIMITS['acc_warn'] and DS.REC_VMAX <= LIMITS['speed_warn']
    assert DS.REC_ACCEL <= DS.TH['defAccel'] and DS.REC_VMAX <= DS.TH['defVmax']
    # capped: after a long time the distance grows at exactly REC_VMAX
    assert DS.reach_rec(5.0, 0) - DS.reach_rec(4.0, 0) == pytest.approx(DS.REC_VMAX)
    for d in (0.5, 2.0, 7.0):
        assert DS.reach_rec(DS.time_to_cover(d, 1.0), 1.0) == pytest.approx(d)


def test_recovery_picks_the_defender_who_gets_closest_not_the_nearest():
    # X2 is nearer to O2 but runs AWAY; X3 is farther but already sprinting at O2
    s = DS.State(PLAY, frame({'O1': (0, 9), 'O2': (-6, 2), 'O3': (5, 5), 'X1': (0, 8.3),
                              'X2': (-4.0, 2.0, 4.0, 0.0), 'X3': (-2.5, 4.0, -5.0, -2.5)}, 'O1'))
    _, info = DS.recover_during_flight(s, 'O2', 1.0)
    assert info['recovering'] == 'X3'


def test_recovery_never_runs_through_the_receiver_and_needs_time():
    s = DS.State(PLAY, frame({'O1': (0, 9), 'O2': (-6, 2), 'O3': (5, 5), 'X1': (0, 8.3), 'X2': (-3, 2), 'X3': (4, 4)}, 'O1'))
    _, info = DS.recover_during_flight(s, 'O2', 2.0)
    assert info['to_m'] == pytest.approx(DS.CONTEST_STOP)
    _, none = DS.recover_during_flight(s, 'O2', 0.3)   # shorter than reaction + read: nobody moves
    assert none['run_m'] == 0


def test_drive_help_arrives_before_driver():
    base = {'O1': (0, 8), 'O2': (6, 6), 'O3': (-6, 6), 'X1': (0, 9.2), 'X2': (6.5, 9)}
    far = DS.drive_value_v2(DS.State(PLAY, frame({**base, 'X3': (-6.5, 9)}, 'O1')), 'O1')
    near = DS.drive_value_v2(DS.State(PLAY, frame({**base, 'X3': (-3.5, 3.0)}, 'O1')), 'O1')
    assert 'X3' not in far[1]['helpers'] and 'X3' in near[1]['helpers'] and near[0] < far[0]


def test_inbounder_cannot_shoot_or_drive():
    s = DS.State(PLAY, frame({'O1': (2, -0.6), 'O2': (1, 2.5), 'O3': (-3, 3), 'X1': (2, 0.6), 'X2': (1.5, 3), 'X3': (-3, 4)}, 'O1'))
    assert DS.shoot_value_v2(s, 'O1')[0] == 0 and DS.drive_value_v2(s, 'O1')[0] == 0


def test_lead_pass_stays_on_the_court():
    s = DS.State(PLAY, frame({'O1': (-3, 8), 'O2': (-3, 2, 3.0, -6.0), 'O3': (5, 5), 'X1': (-2.5, 7), 'X2': (-3.5, 3),
                              'X3': (5, 4)}, 'O1'))
    c, tc = DS.catch_point(s, 'O1', 'O2', 8.5)
    assert c[1] >= 0.3 and -7.2 <= c[0] <= 7.2 and tc > 0


# ---------------------------------------------------------------- determinism / explain
def test_deterministic_and_explained():
    f = frame({'O1': (0, 8), 'O2': (5, 8), 'O3': (-6.6, 1), 'X1': (1.0, 8.6), 'X2': (5.5, 6.5), 'X3': (-4, 3)}, 'O1')
    a = DS.options(PLAY, copy.deepcopy(f)); b = DS.options(PLAY, copy.deepcopy(f))
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    assert all(o['explain'] for o in a)
    vals = [o['value'] for o in a]
    assert vals == sorted(vals, reverse=True)


def test_v3_is_the_default_model():
    # Wave F: v3 became the default because it is >= v1 on every case set (see test_lab_decision_v3.py)
    import importlib
    assert importlib.reload(DS).MODEL == DS.MODEL_NAMES['v3']


# ---------------------------------------------------------------- RTD check mapping
def test_rtd_option_mapping():
    assert RC.sim_id({'target': 'O4', 'label': 'Kick it out'}, 'O1') == 'pass:O4'
    assert RC.sim_id({'target': 'O1', 'label': 'Keep it and pull up'}, 'O1') == 'shoot'
    assert RC.sim_id({'target': 'O1', 'label': 'Keep it and attack the rim'}, 'O1') == 'drive'


# ---------------------------------------------------------------- regression on real plays (node dump)
def test_regression_case_sets():
    res = DS.compare(verbose=False)
    # measured 2026-12-20: v1 7/10 + 4/12, v2 6/10 + 6/12 (v2 NOT strictly better on the original set -> v1 stays default)
    assert res['v1/original']['ok'] >= 7 and res['v1/heldout']['ok'] >= 4
    assert res['v2/original']['ok'] >= 6 and res['v2/heldout']['ok'] >= 6
    assert len(DS.HELDOUT) >= 6 and not ({h[0] for h in DS.HELDOUT} & {c[0] for c in DS.CASES})


def test_rtd_check_runs_and_never_edits_answers():
    before = open(RC.SCEN).read()
    res = RC.run()
    assert open(RC.SCEN).read() == before
    assert len(res['rows']) == 3 * len(json.loads(before)['questions'])
