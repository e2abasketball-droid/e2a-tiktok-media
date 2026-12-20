"""Tests for tools/lab/playbook/pb2v.py (Innovation Lab Wave D, Playbook to Video phases 1-5). No render.
    python3 -m pytest -q tools/tests/test_lab_pb2v.py
"""
import copy
import json
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'playbook'))
import pb2v  # noqa: E402

BOARDS = os.path.join(REPO, 'tools', 'lab', 'playbook', 'boards')
VALID = os.path.join(BOARDS, 'pb2v-high-pnr-corner-lift.playbook.json')
BROKEN = os.path.join(BOARDS, 'pb2v-broken-pass-and-travel.playbook.json')
HAS_ENGINE = shutil.which('node') and os.path.isdir(os.path.join(REPO, 'template', 'node_modules'))
engine = pytest.mark.skipif(not HAS_ENGINE, reason='needs node + template/node_modules (engine dump)')


def load(p):
    return json.load(open(p))


# ------------------------------------------------------------------ pure units
def test_boards_are_generated_files():
    sys.path.insert(0, BOARDS)
    import _gen_boards as g
    assert load(VALID) == json.loads(json.dumps(g.board_valid()))
    assert load(BROKEN) == json.loads(json.dumps(g.board_broken()))


def test_locate_points_at_arrow_step_and_ball_event():
    b = load(VALID)['branches'][0]
    w = pb2v.locate(b, 'X3', 2.0)
    assert "X3's arrow #1 ('help'" in w and "step 'Drive + lift'" in w and 'dribble by O1' in w
    w = pb2v.locate(b, 'O3', 3.9)
    assert 'pass O1 -> O3' in w
    w = pb2v.locate(b, 'O2', 1.0)
    assert 'start spot' in w


def test_fix_hints_name_the_player():
    assert 'X5' in pb2v.fix_for('PASS_THROUGH_DEFENDER', 'X5', pass_txt='O1 -> O3')
    assert 'O1 -> O3' in pb2v.fix_for('PASS_THROUGH_DEFENDER', 'X5', pass_txt='O1 -> O3')
    assert 'holding the ball' in pb2v.fix_for('TRAVEL', 'O5')
    assert pb2v.fix_for('UNKNOWN_CODE')


def _dump(paths, dur=2.0, fps=10):
    """paths: pid -> f(t) -> (x, y)"""
    fr = []
    for i in range(int(dur * fps) + 1):
        t = i / fps
        fr.append({'t': t, 'P': {p: [*f(t), 0, 0, 0, 0] for p, f in paths.items()}, 'B': [0, 0, 1], 'h': 'O1', 'fl': False})
    return {'fps': fps, 'frames': fr}


def test_divergence_finds_the_defender_who_decides():
    still = lambda t: (0.0, 5.0)   # noqa: E731
    a = _dump({'O1': still, 'X3': lambda t: (3.0, 2.0)})
    b = _dump({'O1': still, 'X3': lambda t: (3.0, 2.0 + max(0.0, t - 1.0) * 2)})
    t, movers = pb2v.divergence(a, b)
    assert 1.1 <= t <= 1.3 and movers[0]['player'] == 'X3'
    assert pb2v.divergence(a, a) == (None, [])


def test_answer_kinds():
    dump = _dump({'O1': lambda t: (0.0, 8.0), 'O3': lambda t: (6.1, 6.6), 'O5': lambda t: (0.0, 2.5)}, dur=3)
    kick = {'ball': [{'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': 1.0, 't1': 1.4}, {'type': 'shot', 'player': 'O3', 't0': 1.8, 't1': 2.8}],
            'screens': [{'screener': 'O5'}]}
    roll = {'ball': [{'type': 'pass', 'from': 'O1', 'to': 'O5', 't0': 1.0, 't1': 1.4}, {'type': 'layup', 'player': 'O5', 't0': 1.8, 't1': 2.2}],
            'screens': [{'screener': 'O5'}]}
    pull = {'ball': [{'type': 'shot', 'player': 'O1', 't0': 1.8, 't1': 2.8}], 'screens': []}
    assert pb2v.answer_of(kick, dump, 0.5)['kind'] == 'kick-out'
    assert pb2v.answer_of(roll, dump, 0.5)['kind'] == 'roll'
    assert pb2v.answer_of(pull, dump, 0.5)['kind'] == 'pull-up'
    for k in ('kick-out', 'roll', 'pull-up'):
        assert len(pb2v.OVERLAY_FOR[k][0]) <= 2   # Visual Standard v1: max 2 tactical overlays


def test_merge_same_keeps_one_entry_per_problem():
    e1 = pb2v.err('play', 'LANE_OPEN', 'm', 'f', 'A', 'X5', 3.96, source='template/scripts/test-play.mts')
    e2 = pb2v.err('play', 'PASS_THROUGH_DEFENDER', 'm', 'f', 'A', 'X5', 3.97, source='tools/lab/ball/ball_state.py')
    e3 = pb2v.err('play', 'TRAVEL', 'm', 'f', 'B', 'O5', 4.3, source='tools/lab/ball/ball_state.py')
    out = pb2v.merge_same([e1, e2, e3])
    assert [e['code'] for e in out] == ['PASS_THROUGH_DEFENDER', 'TRAVEL']
    assert out[0]['also_found_by'][0].startswith('LANE_OPEN')


def test_board_phase_points_at_the_bad_element():
    pb = load(VALID)
    bad = copy.deepcopy(pb)
    del bad['branches'][1]['start']['O4']
    st, errs, _ = pb2v.phase_board(bad)
    assert st == 'FAIL' and any(e['player'] == 'O4' and e['branch'] == 'B' for e in errs)
    bad = copy.deepcopy(pb)
    bad['branches'][0]['movements']['O3'][0]['to'] = [9.5, 6.6]
    st, errs, _ = pb2v.phase_board(bad)
    assert st == 'FAIL' and any(e['player'] == 'O3' and 'arrow #1' in e['where'] for e in errs)
    one = copy.deepcopy(pb)
    one['branches'] = one['branches'][:1]
    st, errs, _ = pb2v.phase_board(one)
    assert st == 'WARN' and errs[0]['code'] == 'ONE_READ'
    st, errs, _ = pb2v.phase_board({'schema': 'other'})
    assert st == 'FAIL'


def test_spec_matches_factory_schema(tmp_path):
    """make_spec output is accepted by the factory's own spec loader (no engine needed: fake plays)"""
    sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'factory'))
    from spec import load_spec
    pb = load(VALID)
    plays = {}
    for b in pb['branches']:
        p = tmp_path / f"lab-board-x-{b['id'].lower()}.json"
        p.write_text(json.dumps({'id': p.stem, 'duration': b['duration'], 'ball': b['ball']}))
        plays[b['id']] = {'play': str(p)}
    ans = {'kind': 'kick-out', 'finisher': 'O3', 'catch_t': 4.16, 'finish_t': 4.56}
    reads = {'cue': 'X3', 'summary': 'Read X3', 'branches': {b['id']: {'answer_detected': ans, 'overlay': {
        'vi_layers': ['lanes', 'closeout'], 'focus': ['X3', 'O3'], 'why': ''}} for b in pb['branches']}}
    edit = {'branch': 'A', 't0': 0.0, 't1': 5.96, 'candidate_s': 5.96, 'camera': {'mode': 'smart', 'action': 'kickout', 'source': 'x'}}
    spec = pb2v.make_spec(pb, {'branches': plays}, reads, edit, str(tmp_path / 'f'), 'A')
    sp = tmp_path / 'f' / 'spec.json'
    sp.write_text(json.dumps(spec))
    s = load_spec(str(sp))
    assert s['render']['renderer'] == 'vi3d' and s['render']['candidate_s'] <= 6
    assert s['overlays']['vi_layers'] == ['lanes', 'closeout'] and s['narrator']['audio'] == 'off'
    assert [p['role'] for p in s['plays']] == ['main', 'branch']


# ------------------------------------------------------------------ end to end (engine dumps, factory without render)
@engine
def test_valid_board_runs_all_five_phases(tmp_path):
    res = pb2v.run(VALID, str(tmp_path), render=False)
    st = {p['phase']: p['status'] for p in res['phases']}
    assert res['verdict'] == 'PASS', res['errors']
    assert st['board'] == st['play'] == st['reads'] == 'PASS' and st['factory'] in ('PASS', 'WARN')
    reads = res['phases'][2]['info']
    assert reads['cue'] == 'X3'
    assert reads['branches']['A']['answer_detected']['kind'] == 'kick-out'
    assert reads['branches']['B']['answer_detected']['kind'] == 'roll'
    edit = res['phases'][3]['info']
    assert edit['candidate_s'] <= 6.0 and edit['camera']['source'] == 'cut_planner' and edit['checks']['pass']
    fac = res['phases'][4]['info']
    assert {g['gate']: g['status'] for g in fac['gates']}['play_validation'] == 'PASS'
    assert {g['gate']: g['status'] for g in fac['gates']}['render'] == 'SKIP'
    assert (tmp_path / 'PB2V_REPORT.md').exists() and (tmp_path / 'PB2V_REPORT.json').exists()


@engine
def test_broken_board_stops_at_phase_2_with_board_pointers(tmp_path):
    res = pb2v.run(BROKEN, str(tmp_path), render=False)
    assert res['verdict'] == 'FAIL at phase play'
    assert [p['status'] for p in res['phases']][2:] == ['NOT_RUN'] * 3
    fails = [e for e in res['errors'] if e['level'] == 'FAIL']
    thr = next(e for e in fails if e['code'] == 'PASS_THROUGH_DEFENDER')
    assert thr['branch'] == 'A' and thr['player'] == 'X5' and "X5's arrow #2" in thr['where'] and 'O1 -> O3' in thr['fix']
    tr = next(e for e in fails if e['code'] == 'TRAVEL')
    assert tr['branch'] == 'B' and tr['player'] == 'O5' and "O5's arrow #4" in tr['where']
    md = (tmp_path / 'PB2V_REPORT.md').read_text()
    assert 'What to fix on the board' in md and 'X5' in md and 'O5' in md
