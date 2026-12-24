"""Tests for tools/lab/playbook/pb2v.py (Innovation Lab Wave D, Playbook to Video phases 1-5; Wave E pb2v2: --two-reads and the
Board editor round trip through tools/lab/playbook/board_editor.mjs). No render.
    python3 -m pytest -q tools/tests/test_lab_pb2v.py
"""
import copy
import json
import os
import shutil
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'playbook'))
import pb2v  # noqa: E402

BOARDS = os.path.join(REPO, 'tools', 'lab', 'playbook', 'boards')
VALID = os.path.join(BOARDS, 'pb2v-high-pnr-corner-lift.playbook.json')
BROKEN = os.path.join(BOARDS, 'pb2v-broken-pass-and-travel.playbook.json')
EDITOR = os.path.join(BOARDS, 'pb2v-high-pnr-corner-lift-editor.playbook.json')
BRIDGE = os.path.join(REPO, 'tools', 'lab', 'playbook', 'board_editor.mjs')
HAS_ENGINE = shutil.which('node') and os.path.isdir(os.path.join(REPO, 'template', 'node_modules'))
engine = pytest.mark.skipif(not HAS_ENGINE, reason='needs node + template/node_modules (engine dump)')
needs_node = pytest.mark.skipif(not shutil.which('node'), reason='needs node (runs the Board editor code headless)')


def load(p):
    return json.load(open(p))


# ------------------------------------------------------------------ pure units
def _gen():
    sys.path.insert(0, BOARDS)
    import _gen_boards as g
    return g


def test_boards_are_generated_files():
    g = _gen()
    for path, fn in ((VALID, g.board_valid), (BROKEN, g.board_broken)):
        pb = load(path)
        meta = pb.pop('meta')
        assert pb == json.loads(json.dumps(fn()))          # the hand-authored e2a.playbook fields are unchanged
        assert meta['court']['doc']['branches'] and meta['court']['version'] == 1   # + the Board editor model (Wave E)
    assert load(EDITOR)['meta']['court']['doc']['name'].endswith('(editor)')


def editor(cmd, pb, tmp_path):
    a, b = tmp_path / f'{cmd}.in.json', tmp_path / f'{cmd}.out.json'
    a.write_text(json.dumps(pb))
    p = subprocess.run(['node', BRIDGE, cmd, str(a), str(b)], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return json.loads(b.read_text())


# ------------------------------------------------------------------ Board editor round trip (court.js run headless in node)
@needs_node
def test_editor_reopens_every_board_from_meta_court_doc(tmp_path):
    """interactive/playbook importPlaybook returns meta.court.doc as is: the editor re-opens the boards step by step"""
    for path in (VALID, BROKEN, EDITOR):
        pb = load(path)
        doc = editor('import', pb, tmp_path)
        assert doc == pb['meta']['court']['doc'], path
        assert all(len(b['steps']) >= 3 for b in doc['branches'])


@needs_node
def test_editor_native_board_round_trip_is_identity(tmp_path):
    """open the editor-native board in the editor and press Export: the very same file comes out"""
    pb = load(EDITOR)
    assert editor('export', pb, tmp_path) == pb


@needs_node
def test_editor_reports_meaningful_errors():
    p = subprocess.run(['node', BRIDGE, 'import', VALID], capture_output=True, text=True)
    assert p.returncode == 2 and 'usage' in p.stderr


@engine
def test_editor_export_passes_pb2v_phases_1_to_4(tmp_path):
    """the editor's OWN export (exportDoc, the Export button) of the editor-native board goes through pb2v phases 1-4"""
    exp = editor('export', load(EDITOR), tmp_path)
    assert exp['source']['kind'] == 'interactive-court' and exp['meta']['court']['doc']
    bp = tmp_path / 'exported.playbook.json'
    bp.write_text(json.dumps(exp))
    res = pb2v.run(str(bp), str(tmp_path / 'run'), render=False, until='edit')
    st = {p['phase']: p['status'] for p in res['phases']}
    assert res['verdict'] == 'PASS', [e for e in res['errors'] if e['level'] == 'FAIL']
    assert st['board'] == st['play'] == 'PASS' and st['reads'] in ('PASS', 'WARN') and st['edit'] in ('PASS', 'WARN')
    reads = res['phases'][2]['info']
    assert reads['cue'] == 'X3' and {b: v['answer_detected']['kind'] for b, v in reads['branches'].items()} == {'A': 'kick-out', 'B': 'roll'}


@engine
def test_editor_reexport_of_hand_authored_board_is_a_known_gap(tmp_path):
    """KNOWN GAP (documented in PB2V.md): the editor's importer rebuilds a hand-authored board on a 0.6 s step grid; its re-export
    has zero-length via legs (repeated track times) and O1 passing mid-dribble. pb2v must stop it at phase 2 with board pointers
    (if this starts passing, the importer was improved: update PB2V.md and turn this into a PASS test)."""
    exp = editor('export', load(VALID), tmp_path)
    bp = tmp_path / 'reexport.playbook.json'
    bp.write_text(json.dumps(exp))
    res = pb2v.run(str(bp), str(tmp_path / 'run'), render=False, until='edit')
    codes = {e['code'] for e in res['errors'] if e['level'] == 'FAIL'}
    assert res['verdict'] == 'FAIL at phase play' and 'STRUCTURE' in codes


def test_clean_doc_drops_zero_length_legs_and_parks_the_passer():
    g = _gen()
    doc = {'branches': [{'id': 'A', 'steps': [
        {'dur': 1, 'pos': {'O1': [0, 8], 'O3': [6, 1]}, 'moves': {'O3': {'type': 'cut', 'via': [[6, 1], [6.5, 3], [6.5, 3]]},
                                                                  'O1': {'type': 'dribble', 'via': []}}, 'pass': {'from': 'O1', 'to': 'O3'}},
        {'dur': 1, 'pos': {'O1': [1, 7], 'O3': [6, 6]}, 'moves': {}, 'pass': None, 'shot': True}]}]}
    out = g.clean_doc(copy.deepcopy(doc))
    s0 = out['branches'][0]['steps'][0]
    assert s0['moves']['O3']['via'] == [[6.5, 3]] and 'O1' not in s0['moves']
    assert out['branches'][0]['steps'][1]['pos']['O1'] == [0, 8]


# ------------------------------------------------------------------ two-reads mode (plan + shared camera; no render)
def _reads(t_div=1.85, fin_a=5.66, fin_b=5.133):
    return {'cue': 'X3', 't_diverge': t_div, 'summary': 'Read X3', 'branches': {
        'A': {'answer_detected': {'kind': 'kick-out', 'finisher': 'O3', 'finish_end': fin_a}, 'overlay': {'vi_layers': ['lanes', 'closeout'], 'focus': ['X3', 'O3']}},
        'B': {'answer_detected': {'kind': 'roll', 'finisher': 'O5', 'finish_end': fin_b}, 'overlay': {'vi_layers': ['roles', 'lanes'], 'focus': ['X3', 'O5']}}}}


def test_cue_phrase_uses_the_board_read_text():
    assert pb2v.cue_phrase('X3', 'X3 sinks into the lane to tag the roller O5') == 'X3 SINKS'
    assert pb2v.cue_phrase('X3', 'X3 follows O3 up to the wing') == 'X3 FOLLOWS'
    assert pb2v.cue_phrase('X3', 'the helper sinks') == 'READ X3'


def test_two_reads_plan_shows_setup_once_and_fits_12_s():
    pb = load(VALID)
    plan = pb2v.two_reads_plan(pb, _reads(), {'A': 6.1, 'B': 5.933})
    setup, a, b = plan['parts']
    assert setup['part'] == 'setup' and setup['card'] is None and setup['t1'] == plan['t_cut'] <= 1.85
    assert a['t0'] == b['t0'] == plan['t_cut']                       # both cases start at the same instant (no repeated setup)
    assert a['card']['props']['label'] == 'IF X3 SINKS' and b['card']['props']['label'] == 'IF X3 FOLLOWS'
    assert a['card']['component'] in pb2v.CARD_COMPONENT and a['title'] == 'If X3 sinks' and b['sub'] == 'B: roll to O5'
    assert plan['planned_s'] <= pb2v.TWO_BUDGET_S <= pb2v.TWO_MAX_S
    assert abs(plan['planned_s'] - (sum(p['s'] for p in plan['parts']) + 2 * plan['card_s'])) < 1e-6
    # long branches: trims setup, tails, cards (in that order) but never below the minimums
    long = pb2v.two_reads_plan(pb, _reads(t_div=1.85, fin_a=6.2, fin_b=5.9), {'A': 7.5, 'B': 7.5})
    assert long['planned_s'] <= pb2v.TWO_BUDGET_S and long['setup_s'] >= pb2v.SETUP_S[1] - 1e-6 and long['card_s'] >= pb2v.CARD_S[1]
    with pytest.raises(ValueError):
        pb2v.two_reads_plan(pb, _reads(fin_a=12, fin_b=12), {'A': 13, 'B': 13})
    one = copy.deepcopy(pb)
    one['branches'] = one['branches'][:1]
    with pytest.raises(ValueError):
        pb2v.two_reads_plan(one, _reads(), {'A': 6.1})


@engine
def test_two_reads_end_to_end_without_render(tmp_path):
    res = pb2v.run(VALID, str(tmp_path), render=False, two_reads=True)
    assert res['verdict'] == 'PASS', [e for e in res['errors'] if e['level'] == 'FAIL']
    assert [p['phase'] for p in res['phases']] == pb2v.PHASES_TWO
    info = res['phases'][3]['info']
    plan = info['plan']
    assert plan['planned_s'] <= 12 and [p['part'] for p in plan['parts']] == ['setup', 'a', 'b']
    assert all(v['pct_out_safe'] == 0 for v in plan['camera']['verify'].values())
    keys, mgs = [], []
    sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'factory'))
    from spec import load_spec
    for r in info['runs']:
        assert r['verdict'].startswith('PLANNED') and r['rc'] == 0
        s = load_spec(r['spec'])                                     # accepted by the factory's own loader
        keys.append(s['camera']['keys'])
        mgs.append((s.get('mg') or {}).get('intro'))
        assert s['narrator']['audio'] == 'off' and s['render']['concurrency'] == 2 and len(s['overlays']['vi_layers']) <= 2
    assert keys[0] == keys[1] == keys[2] and len(keys[0]) == 1        # same framing for setup, case A and case B
    assert mgs[0] is None and mgs[1]['component'] == mgs[2]['component'] == 'ConceptReveal'
    md = (tmp_path / 'PB2V_REPORT.md').read_text()
    assert '## Two reads' in md and 'IF X3 SINKS' in md and 'IF X3 FOLLOWS' in md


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
