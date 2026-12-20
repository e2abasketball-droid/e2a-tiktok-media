"""Tests for the generator-side feasibility helper (tools/lab/motion/feasible.py) and the play linter (lint_play.py).
Pure python except test_engine_port_matches_node_dump (runs the real engine sampler once)."""
import json
import math
import os
import subprocess
import sys
import tempfile

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
TEMPLATE = os.path.join(REPO, 'template')
PLAYS = os.path.join(TEMPLATE, 'tactical', 'plays')
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'motion'))
import feasible as F  # noqa: E402
import lint_play as LP  # noqa: E402


def load(pid):
    return json.load(open(os.path.join(PLAYS, f'{pid}.json')))


def test_straight_min_time_matches_closed_form():
    # 1 m from rest to rest with constant 7 m/s^2 both ways would take 2*sqrt(1/7) = 0.756 s; the start profile fades
    # with speed (7*(1-v/9)) so the real minimum is a little longer, but never shorter
    t = F.min_time(F.make_path((0, 0), (1, 0)))
    assert 0.756 <= t <= 0.80


def test_feasible_plan_respects_limits_and_arrives_on_time():
    pl = F.plan_move((0, 0), (4, 0), t_arrive=3.0, t_start=1.0)
    assert pl.feasible and pl.lead_needed == 0
    assert pl.keys[0][0] == 1.0 and abs(pl.keys[-1][0] - 3.0) < 1e-3
    assert math.dist(pl.keys[-1][1:], (4, 0)) < 1e-3 and math.dist(pl.keys[0][1:], (0, 0)) < 1e-3
    assert pl.stats['peak_tan'] <= 7.0 + 0.05
    assert all(b[0] - a[0] >= 0.5 * F.STEP - 1e-9 for a, b in zip(pl.keys, pl.keys[1:]))   # no micro intervals


def test_infeasible_report_numbers_are_consistent():
    pl = F.plan_move((2.3, 5.35), (0.4, 4.35), t_arrive=7.75, t_start=6.8, who='X4')
    assert not pl.feasible and not pl.keys
    assert abs(pl.lead_needed - (pl.t_min - 0.95)) < 1e-9 and abs(pl.latest_start - (7.75 - pl.t_min)) < 1e-9
    assert 0 < pl.reach_m < pl.length and abs(pl.shortfall_m - (pl.length - pl.reach_m)) < 1e-9
    # the reachable prefix really fits in the given time, a bit more does not
    assert F.min_time(F.make_path((2.3, 5.35), (0.4, 4.35)).truncated(pl.reach_m)) <= 0.95 + 0.01
    txt = pl.explain()
    assert 'INFEASIBLE' in txt and 'earlier' in txt and 'X4' in txt
    # and starting at latest_start is feasible
    assert F.plan_move((2.3, 5.35), (0.4, 4.35), t_arrive=7.75, t_start=pl.latest_start - 1e-6).feasible


def test_turn_cap_slows_tight_turns():
    straight = F.make_path((0, 0), (6, 0))
    hook = F.make_path((0, 0), (0, 0.01), via=[(3, 0), (3, 0.8)])     # a tight hook back
    assert F.min_time(hook) > F.min_time(straight) * 0.9
    v = F.speed_profile(hook)
    for vi, k in zip(v, hook.kappa):
        if k > 1e-3:
            assert vi <= math.sqrt(F.LIMITS['a_lat'] / k) + 1e-6


def test_cusp_is_written_as_a_stop():
    # jab 0.25 m out and back, then drive: the plan must contain two equal keys (a stop) so play.ts splits the run
    pl = F.plan_path(F.Path([(0, 0), (0.25, 0), (-3, 0)]), 2.5, 0.0)
    assert pl.feasible
    same = [(a, b) for a, b in zip(pl.keys, pl.keys[1:]) if a[1:] == b[1:]]
    assert len(same) == 1 and abs(same[0][0][1] - 0.25) < 0.03


def test_engine_port_matches_node_dump():
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, 'd.json')
        p = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', 'scripts/dump-play-frames.mts',
                            os.path.join(PLAYS, 'horns-rp-a-help-v2.json'), out, '30'], cwd=TEMPLATE, capture_output=True)
        if p.returncode != 0:
            pytest.skip('node dump unavailable')
        D = json.load(open(out))
    P = load('horns-rp-a-help-v2')
    err = 0.0
    for pid, wp in P['tracks'].items():
        E = F.EngineTrack(wp)
        for f in D['frames']:
            x, y = E.pos(f['t'])
            err = max(err, abs(x - f['P'][pid][0]), abs(y - f['P'][pid][1]))
    assert err < 1e-3      # dump times are rounded to 1e-4 s


def test_retime_run_keeps_path_ends_and_other_keys():
    P = load('horns-rp-b-stay-v2')
    wp = P['tracks']['X4']
    new, pl = F.retime_run(wp, 7.2, 6.8, 7.95, who='X4')
    assert pl.feasible
    assert new[-1] == wp[-1]                                  # end of play key unchanged
    assert [w for w in new if w[0] <= 6.8] == [w for w in wp if w[0] <= 6.8]
    E0, E1 = F.EngineTrack(wp), F.EngineTrack(new)
    assert math.dist(E0.pos(7.55), E1.pos(7.95)) < 1e-3      # same arrival spot, later
    # too short a window is refused and leaves the track unchanged
    same, bad = F.retime_run(wp, 7.2, 6.8, 7.2, who='X4')
    assert not bad.feasible and same is wp


def test_linter_matches_qc2_on_known_errors():
    rep = LP.lint(os.path.join(PLAYS, 'horns-rp-b-stay-v2.json'))
    acc = sorted((f['player'], round(f['t0'], 2), f['value']) for f in rep['findings'] if f['check'] == 'ACCEL(qc2)')
    # qc2 (2026-12-20): X1 16.5 at 5.867 / 6.15 (turn), X4 17.7 at 6.833 / 7.433
    assert acc == [('X1', 5.87, 16.5), ('X1', 6.15, 16.5), ('X4', 6.83, 17.7), ('X4', 7.43, 17.7)]
    assert all(f['fix'] for f in rep['findings'])


def test_linter_finds_the_micro_knot_spike():
    rep = LP.lint(os.path.join(PLAYS, 'lab-lm-right-v2.json'))
    worst = max((f for f in rep['findings'] if f['check'] == 'SPIKE(test-play)'), key=lambda f: f['value'])
    assert worst['player'] == 'X4' and abs(worst['t0'] - 2.28) < 0.01 and abs(worst['value'] - 37.6) < 0.2
    assert 'drop the key at 2.2845' in worst['fix']


@pytest.mark.parametrize('pid', ['horns-rp-a-help-v3', 'horns-rp-b-stay-v3', 'lab-lm-right-v3'])
def test_v3_fixes_lint_clean_and_keep_ball_events(pid):
    P = load(pid)
    src = load(P['feasibleOf'])
    assert P['ball'] == src['ball'] and P['marks'] == src['marks'] and P.get('claims') == src.get('claims')
    assert P.get('actions') == src.get('actions') and P['duration'] == src['duration']
    rep = LP.lint(os.path.join(PLAYS, f'{pid}.json'))
    assert rep['errors'] == 0, rep['findings'][:3]


def test_playkit_mover_adapter():
    sys.path.insert(0, os.path.join(TEMPLATE, 'learn', 'lib'))
    import playkit
    m = playkit.Mover('X4', (2.3, 5.35))
    with pytest.raises(ValueError, match='INFEASIBLE'):
        F.go_feasible(m, 7.75, [(0.4, 4.35)], t_start=6.8)
    assert m.wp == [[0.0, 2.3, 5.35]]                         # nothing written on failure
    F.go_feasible(m, 7.75, [(0.4, 4.35)], t_start=6.5)
    assert m.t == 7.75 and m.pos == (0.4, 4.35) and m.wp[1] == [6.5, 2.3, 5.35]
    E = F.EngineTrack(m.wp)
    assert math.dist(E.pos(7.75), (0.4, 4.35)) < 1e-3
