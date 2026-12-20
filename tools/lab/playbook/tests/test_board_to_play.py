"""Tests for tools/lab/playbook/board_to_play.py (Innovation Lab, Project 09 Playbook to Video).
    python3 -m pytest -q tools/lab/playbook/tests
"""
import copy
import json
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.dirname(HERE))
import board_to_play as b2p  # noqa: E402
from compiler import compile_branch  # noqa: E402

EXAMPLE = os.path.join(REPO, 'docs', 'innovation-lab', 'playbook', 'examples', 'lab-board-pnr-switch-or-drop.playbook.json')
HAS_ENGINE = shutil.which('node') and os.path.isdir(os.path.join(REPO, 'template', 'node_modules'))


@pytest.fixture
def pb():
    return json.load(open(EXAMPLE))


@pytest.fixture
def play(pb):
    return compile_branch(pb, 'A')


def test_example_is_a_board_export(pb):
    assert pb['schema'] == 'e2a.playbook/v1'
    assert pb['meta']['court']['doc']['branches'], 'board export keeps the editor model (exact re-import)'
    assert [b['id'] for b in pb['branches']] == ['A', 'B']


def test_schema_valid_and_invalid(pb):
    assert b2p.validate_playbook(pb) == []
    bad = copy.deepcopy(pb)
    bad['schema'] = 'e2a.playbook/v0'
    assert b2p.validate_playbook(bad)
    bad = copy.deepcopy(pb)
    del bad['branches'][0]['start']['O3']
    rep = b2p.convert(bad, '/tmp/lab/playbook/pytest-bad', run_engine=False)
    assert not rep['ok'] and (rep['schema_errors'] or any(not r['ok'] for r in rep['branches']))


def test_ids_and_branches(pb, tmp_path):
    rep = b2p.convert(pb, str(tmp_path), run_engine=False)
    assert rep['ok'], rep
    ids = [r['id'] for r in rep['branches']]
    assert ids == ['lab-board-pnr-switch-or-drop-a', 'lab-board-pnr-switch-or-drop-b']
    for r in rep['branches']:
        p = json.load(open(r['path']))
        assert p['id'] == r['id'] and p['mirrored_x'] is True
        assert set(p) >= {'id', 'title', 'duration', 'players', 'tracks', 'ball', 'actions', 'marks', 'screens'}


def test_lab_id_prefixes():
    assert b2p.lab_id({'id': 'court-my-play'}, {'id': 'A'}) == 'lab-board-my-play-a'
    assert b2p.lab_id({'id': 'lab-board-x'}, {'id': 'B'}) == 'lab-board-x-b'
    assert b2p.lab_id({'id': 'Zoom Action'}, {'id': 'A'}) == 'lab-board-zoom-action-a'


def test_timing_monotonic(play):
    assert b2p.check_tracks(play) == []
    bad = copy.deepcopy(play)
    tr = bad['tracks']['O1']
    tr[2][0] = tr[1][0]            # repeated time
    assert any('strictly increasing' in e for e in b2p.check_tracks(bad))
    bad = copy.deepcopy(play)
    bad['tracks']['O2'][-1][0] = bad['duration'] - 1
    assert any('ends at' in e for e in b2p.check_tracks(bad))
    bad = copy.deepcopy(play)
    del bad['tracks']['X5']
    assert any('X5: no track' in e for e in b2p.check_tracks(bad))
    bad = copy.deepcopy(play)
    bad['marks']['late'] = bad['duration'] + 3
    assert any('mark late' in e for e in b2p.check_tracks(bad))


def test_ball_owner_continuity(play):
    assert b2p.check_ball(play) == []
    bad = copy.deepcopy(play)
    i = next(k for k, e in enumerate(bad['ball']) if e['type'] == 'pass')
    bad['ball'][i + 1]['player'] = 'O2'                # receiver is O5, but O2 holds next
    assert any('ball is with O5' in e for e in b2p.check_ball(bad))
    bad = copy.deepcopy(play)
    bad['ball'][i]['to'] = 'X5'                        # pass to a defender
    assert any('not an offensive player' in e for e in b2p.check_ball(bad))
    bad = copy.deepcopy(play)
    bad['ball'][1]['from'] += 0.2                      # gap in possession
    assert any('gap' in e for e in b2p.check_ball(bad))
    bad = copy.deepcopy(play)
    bad['ball'][1]['from'] -= 0.2                      # overlap
    assert any('overlap' in e for e in b2p.check_ball(bad))
    bad = copy.deepcopy(play)
    bad['ball'].append({'type': 'pass', 'from': 'O5', 'to': 'O1', 't0': bad['ball'][-1]['t1'], 't1': bad['ball'][-1]['t1'] + 0.3})
    assert any('after a shot' in e for e in b2p.check_ball(bad))


def test_mirror_is_an_involution(play):
    a = copy.deepcopy(play)
    b2p.mirror_x(a)
    assert a['tracks']['O2'][0][1] == -play['tracks']['O2'][0][1]
    b2p.mirror_x(a)
    assert all(abs(p[1] - q[1]) < 1e-9 and p[0] == q[0] for k in play['tracks'] for p, q in zip(a['tracks'][k], play['tracks'][k]))


def _dump(xs, fps=60):
    frames = []
    for i in range(len(xs)):
        v = (xs[min(i + 1, len(xs) - 1)] - xs[max(i - 1, 0)]) * fps / (2 if 0 < i < len(xs) - 1 else 1)
        frames.append({'t': i / fps, 'P': {'O1': [xs[i], 5, v, 0, 0, 0]}})
    return {'fps': fps, 'frames': frames}


def test_human_limits_levels():
    walk = [i * 2.0 / 60 for i in range(120)]                     # 2 m/s constant
    assert b2p.human_limits(_dump(walk))['O1']['level'] == 'OK'
    sprint = [i * 11.0 / 60 for i in range(120)]                  # 11 m/s: faster than any player in a half court
    r = b2p.human_limits(_dump(sprint))['O1']
    assert r['level'] == 'FAIL' and r['peak_speed'] > 9
    jog = [i * 7.5 / 60 for i in range(120)]                      # 7.5 m/s: possible but unusual -> WARN
    assert b2p.human_limits(_dump(jog))['O1']['level'] == 'WARN'
    stop = [min(i, 30) * 5.0 / 60 for i in range(120)]            # 5 m/s to 0 in one frame: impossible deceleration
    assert b2p.human_limits(_dump(stop))['O1']['level'] == 'FAIL'


@pytest.mark.skipif(not HAS_ENGINE, reason='needs node + template/node_modules')
def test_engine_gates_pass_on_example(pb, tmp_path):
    rep = b2p.convert(pb, str(tmp_path), run_engine=True)
    for r in rep['branches']:
        assert r['test_play']['rc'] == 0, r['test_play']
        assert r['ball_suite']['rc'] == 0, r['ball_suite']
        assert not r['human_fail']
    assert rep['ok']


@pytest.mark.skipif(not HAS_ENGINE, reason='needs node + template/node_modules')
def test_engine_gate_catches_a_bad_drawing(pb, tmp_path):
    """The first drawing of this play walked the screener through X1: the gate must refuse such a board."""
    bad = copy.deepcopy(pb)
    bad['branches'] = [bad['branches'][1]]
    bad['default_branch'] = 'B'
    br = bad['branches'][0]
    br['movements']['O5'][0]['via'] = [[-1.0, 7.2]]        # path through X1 (0, 7.4)
    br['start']['O5'] = [-2.6, 5.6]
    rep = b2p.convert(bad, str(tmp_path), run_engine=True)
    assert not rep['ok'] and not rep['schema_errors'], rep['schema_errors']
    r = rep['branches'][0]
    assert r['test_play']['rc'] != 0 or r['ball_suite']['rc'] != 0


def test_install_refuses_overwrite(pb, tmp_path, monkeypatch):
    plays = tmp_path / 'plays'
    plays.mkdir()
    monkeypatch.setattr(b2p, 'PLAYS_DIR', str(plays))
    (plays / 'lab-board-pnr-switch-or-drop-a.json').write_text('{}')
    rep = b2p.convert(pb, str(tmp_path / 'out'), run_engine=False, install=True)
    a, b = rep['branches']
    assert a['install'].startswith('REFUSED') and (plays / 'lab-board-pnr-switch-or-drop-a.json').read_text() == '{}'
    assert b['install'].endswith('lab-board-pnr-switch-or-drop-b.json')
