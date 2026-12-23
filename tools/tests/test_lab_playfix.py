"""Innovation Lab playfix (2026-12-20): qc2 dribble gate, FIBA one-foot standing catch, re-authored *-v2 plays.
  python3 -m pytest -q tools/tests/test_lab_playfix.py"""
import json
import os
import shutil
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
LAB = os.path.join(REPO, 'tools', 'lab')
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
sys.path[:0] = [os.path.join(LAB, 'qc'), os.path.join(LAB, 'qc', 'regressions'), os.path.join(LAB, 'ball'), LAB]
import motion_checks as MC  # noqa: E402
import cases  # noqa: E402
import ball_state as bs  # noqa: E402
import fixtures_v2 as fx  # noqa: E402


def P(pid):
    return json.load(open(os.path.join(PLAYS, f'{pid}.json')))


def gap_errors(res):
    return [r for r in res if r['cls'] == 'ERROR' and r['check'] in ('BALL_PALM_GAP', 'DRIBBLE_DETACHED')]


# ---------------------------------------------------------------- 1. qc2 BALL_PALM_GAP vs dribble
@pytest.mark.parametrize('mode,expect', [('legal_drib', None), ('legal_old_dump', None), ('end_frame', None),
                                         ('float_hold', 'BALL_PALM_GAP'), ('float_drib', 'DRIBBLE_DETACHED')])
def test_palm_gap_gate(mode, expect):
    md, play = cases.dribble_skeleton(mode)
    errs = gap_errors(MC.feet(md, play))
    if expect is None:
        assert not errs, errs[:2]
    else:
        assert any(e['check'] == expect for e in errs), errs[:2]


def test_dribble_holder_mirrors_play_ts_gather():
    ev = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 2.0, 'dribble': True},
          {'type': 'layup', 'player': 'O1', 't0': 2.0, 't1': 2.4}]
    assert MC.dribble_holder(ev, 1.5) == 'O1'
    assert MC.dribble_holder(ev, 1.8) is None          # gather window (0.3 s before the layup): ball in the hands
    ev2 = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 2.0, 'dribble': True},
           {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 2.0, 't1': 2.4}]
    assert MC.dribble_holder(ev2, 1.95) == 'O1'        # no gather before a pass
    assert MC.dribble_holder(ev2, 2.0) is None


def test_v33_state_wins_over_play_events():
    """a V3.3-solved handler whose clip holds the ball (st CONTROLLED) is checked even if the play says dribble"""
    md, _ = cases.dribble_skeleton('float_hold')
    for f in md['players']['O1']['frames']:
        f['st'] = 'CONTROLLED'
    for b in md['ball']:
        b['drib'] = 'O1'
    assert any(e['check'] == 'BALL_PALM_GAP' for e in gap_errors(MC.feet(md)))


@pytest.mark.skipif(shutil.which('npx') is None, reason='needs npx tsx')
def test_dump_writes_drib(tmp_path):
    out = tmp_path / 'm.json'
    p = subprocess.run(['npx', 'tsx', 'scripts/lab-qc-motion-dump.mts', os.path.join(PLAYS, 'onemore-b-commit.json'), str(out), '15'],
                       cwd=os.path.join(REPO, 'template'), capture_output=True, text=True)
    if p.returncode:
        pytest.skip(p.stderr[-200:])
    M = json.load(open(out))
    assert sum(1 for b in M['ball'] if b.get('drib') == 'O4') > 30
    assert not gap_errors(MC.feet(M))                  # was 8 BALL_PALM_GAP ERROR spans before playfix


# ---------------------------------------------------------------- 2. FIBA travel: one foot planted at a standing catch
def test_one_foot_catch_fixtures():
    got = {fid: (play, dump, feet, e) for fid, play, dump, feet, e in fx.fixtures()}
    play, dump, feet, _ = got['FX20_one_foot_catch_pivot_relands']
    assert 'TRAVEL' in bs.run(play, dump, feet)['fail']
    play, dump, feet, _ = got['FX21_one_foot_catch_free_step']
    assert bs.run(play, dump, feet)['fail'] == []


# ---------------------------------------------------------------- 3. re-authored plays (new ids, originals untouched)
def test_lm_v2_single_dribble():
    for pid in ('lab-lm-right', 'lab-lm-wrong'):
        o, v = P(pid), P(pid + '-v2')
        assert v['id'] == pid + '-v2' and v['playfixOf'] == pid
        o2 = [e for e in o['ball'] if e['type'] == 'hold' and e['player'] == 'O2']
        v2 = [e for e in v['ball'] if e['type'] == 'hold' and e['player'] == 'O2']
        assert [e.get('dribble', False) for e in o2[:3]] == [True, False, True]       # the original defect is still there
        assert v2[0]['dribble'] and v2[0]['from'] == 0.0 and v2[0]['to'] == o2[2]['to'] and not v2[1].get('dribble')
        assert [e for e in v['ball'] if e['type'] != 'hold'] == [e for e in o['ball'] if e['type'] != 'hold']


def test_b_stay_v2_roll_arrives_before_catch():
    v = P('horns-rp-b-stay-v2')
    tr = v['tracks']['O5']
    catch = next(e for e in v['ball'] if e['type'] == 'pass' and e['to'] == 'O5')['t1']
    after = [k for k in tr if k[0] >= catch - 0.15]
    assert all(k[1:] == [-0.36, 2.85] for k in after)               # standing from before the catch to the end
    assert next(e for e in v['ball'] if e['type'] == 'layup')['t0'] == next(e for e in P('horns-rp-b-stay')['ball'] if e['type'] == 'layup')['t0']


def test_a_help_v2_same_ball_events():
    o, v = P('horns-rp-a-help'), P('horns-rp-a-help-v2')
    assert o['ball'] == v['ball'] and o['marks'] == v['marks']
    assert v['tracks']['X4'] != o['tracks']['X4']
    assert {k: t for k, t in v['tracks'].items() if k != 'X4'} == {k: t for k, t in o['tracks'].items() if k != 'X4'}
