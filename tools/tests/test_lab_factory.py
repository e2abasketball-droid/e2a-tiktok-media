"""Tests for the Lab Automated Video Factory (tools/lab/factory): spec loader + gate ordering / stop rules.
No render, no node: the gates that call engine tools are replaced by fakes; script + narrator gates run for real."""
import copy
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
FACTORY = os.path.join(REPO, 'tools', 'lab', 'factory')
sys.path.insert(0, FACTORY)

import run_production as rp  # noqa: E402
from spec import SpecError, load_spec  # noqa: E402

SPECS = os.path.join(FACTORY, 'specs')

BASE = {
    'id': 'test-spec', 'concept': 'Low man helps', 'content_type': 'defensive_iq', 'format': '9:16', 'duration_s': 20,
    'script': {'lines': [['hook', 'Watch the low man.'], ['explanation', 'He helps, then he recovers to the shooter.']]},
    'plays': [{'id': 'lab-lm-right'}],
    'render': {'t0': 0.6, 't1': 5.6},
}


def spec(**over):
    s = copy.deepcopy(BASE)
    for k, v in over.items():
        s[k] = v
    return s


@pytest.mark.parametrize('name', sorted(f for f in os.listdir(SPECS) if f.endswith('.json')))
def test_shipped_specs_load(name):
    s = load_spec(os.path.join(SPECS, name))
    assert s['render']['renderer'] in ('brand3d', 'vi3d')
    assert s['render']['candidate_s'] <= 9
    assert s['narrator']['audio'] == 'off'


def test_defaults_and_derived_fields():
    s = load_spec(spec())
    assert s['identity']['kind'] == 'e2a' and s['render']['renderer'] == 'vi3d'
    assert s['render']['play'] == 'lab-lm-right' and s['render']['candidate_s'] == 5.0
    assert s['narrator'] == {'voice': 'nathaniel', 'audio': 'off'}
    assert s['camera']['title_until'] == -1          # VILab3D title stays on the whole clip
    assert s['hook'] == 'Watch the low man.'
    assert s['_play_paths']['lab-lm-right'].endswith('template/tactical/plays/lab-lm-right.json')


@pytest.mark.parametrize('bad,needle', [
    ({'format': '4:5'}, 'format'),
    ({'render': {'t0': 0.0, 't1': 6.5, 'candidate_s': 9.5}}, 'candidate_s'),
    ({'render': {'t0': 3.0, 't1': 2.0}}, 't1'),
    ({'render': {'t0': 0.0, 't1': 30.0, 'candidate_s': 5}}, 'beyond the play duration'),
    ({'plays': [{'id': 'no-such-play-xyz'}]}, 'not found'),
    ({'identity': {'kind': 'lab_brand'}}, 'brand_json'),
    ({'narrator': {'audio': 'existing'}}, 'take file'),
    ({'narrator': {'audio': 'generate'}}, 'audio'),
    ({'narrator': {'voice': 'deuce'}}, 'voice'),
    ({'overlays': {'vi_layers': ['roles', 'lanes', 'shot']}}, 'vi_layers'),
    ({'surprise': 1}, 'surprise'),
])
def test_invalid_specs_are_refused(bad, needle):
    with pytest.raises(SpecError) as ex:
        load_spec(spec(**bad))
    assert any(needle in p for p in ex.value.problems), ex.value.problems


def test_brand3d_needs_lab_brand_and_vi_layers_need_vi3d():
    with pytest.raises(SpecError) as ex:
        load_spec(spec(render={'t0': 0.6, 't1': 5.6, 'renderer': 'brand3d'}))
    assert any('brand3d needs' in p for p in ex.value.problems)
    s = spec(identity={'kind': 'lab_brand', 'brand_json': 'template/src/lab/brands/DEMO_P10_A_CLUB.json',
                       'crest': 'lab/brands/DEMO_P10_A_CLUB_crest.png'}, overlays={'vi_layers': ['roles']})
    with pytest.raises(SpecError) as ex:
        load_spec(s)
    assert any('vi3d renderer only' in p for p in ex.value.problems)


def test_lab_brand_resolves_to_brand3d():
    s = load_spec(spec(identity={'kind': 'lab_brand', 'brand_json': 'template/src/lab/brands/DEMO_P10_A_CLUB.json',
                                 'crest': 'lab/brands/DEMO_P10_A_CLUB_crest.png'}))
    assert s['render']['renderer'] == 'brand3d' and s['camera']['title_until'] == 3.9


def test_waivers_match_check_player_play_and_prefix():
    errs = [rp.E('qc2.py', 'ACCEL', 'x', 'p1', 'X4', 1, 2), rp.E('qc2.py', 'ACCEL', 'x', 'p2', 'X4', 1, 2),
            rp.E('ball_state.py', 'TRAVEL', 'x', 'p1', 'O5', 3, 3), rp.E('qc2.py', 'BALL_PALM_GAP', 'x', 'p1', 'O4', 1, 1)]
    blocking, waived = rp.apply_waivers(errs, [{'check': 'ACCEL', 'play': 'p1', 'reason': 'known finding'},
                                               {'check': 'BALL_*', 'player': 'O4', 'reason': 'prefix waiver'}])
    assert [(e['check'], e['play']) for e in blocking] == [('ACCEL', 'p2'), ('TRAVEL', 'p1')]
    assert {e['waiver'] for e in waived} == {'known finding', 'prefix waiver'}


def _fake(status, log, name):
    def g(ctx):
        log.append(name)
        if status == 'RAISE':
            raise RuntimeError('tool crashed')
        return rp.G(status, [name])
    return g


def test_gates_run_in_order_and_stop_on_first_fail():
    log = []
    plan = {'spec': 'PASS', 'script': 'WARN', 'narrator': 'PASS', 'subtitles': 'PASS', 'play_validation': 'FAIL', 'camera': 'PASS',
            'props': 'PASS', 'overlay_audit': 'PASS', 'render': 'PASS', 'post_qc': 'PASS', 'mg': 'PASS', 'package': 'PASS'}
    gates = {k: _fake(v, log, k) for k, v in plan.items()}
    res = rp.run_gates({}, gates=gates)
    assert log == ['spec', 'script', 'narrator', 'subtitles', 'play_validation']
    assert [r['gate'] for r in res] == rp.GATE_ORDER
    assert [r['status'] for r in res][4:] == ['FAIL'] + ['NOT_RUN'] * 7
    assert all(isinstance(r['seconds'], float) or r['seconds'] == 0 for r in res)


def test_validation_gates_come_before_render():
    o = rp.GATE_ORDER
    for g in ('script', 'narrator', 'play_validation', 'camera', 'props', 'overlay_audit'):
        assert o.index(g) < o.index('render')
    assert o.index('render') < o.index('post_qc') < o.index('package')


def test_exception_is_a_fail_and_skip_is_not():
    log = []
    gates = {k: _fake('PASS', log, k) for k in rp.GATE_ORDER}
    gates['camera'] = _fake('RAISE', log, 'camera')
    res = rp.run_gates({}, gates=gates, skip=('narrator',))
    by = {r['gate']: r for r in res}
    assert by['narrator']['status'] == 'SKIP' and 'narrator' not in log
    assert by['camera']['status'] == 'FAIL' and by['camera']['errors'][0]['check'] == 'GATE_EXCEPTION'
    assert by['props']['status'] == 'NOT_RUN'


def test_until_stops_after_named_gate():
    log = []
    res = rp.run_gates({}, gates={k: _fake('PASS', log, k) for k in rp.GATE_ORDER}, until='camera')
    assert log[-1] == 'camera' and res[-1]['status'] == 'NOT_RUN'


def test_play_validation_window_and_waivers(monkeypatch, tmp_path):
    s = load_spec(spec(validation={'waivers': [{'check': 'DOUBLE_DRIBBLE', 'reason': 'data artifact, person checks'}]}))
    errs = [rp.E('qc2.py', 'ACCEL', 'outside', 'lab-lm-right', 'X1', 6.0, 6.2),      # after t1 5.6 -> reported only
            rp.E('ball_state.py', 'DOUBLE_DRIBBLE', 'w', 'lab-lm-right', 'O2', 0.66, 0.66),
            rp.E('run_ball_suite.py', 'NO_TRAVEL', 'untimed', 'lab-lm-right')]           # untimed -> always blocking
    monkeypatch.setattr(rp, 'validate_play', lambda ctx, pid, path, work: (list(errs), [pid], {}))
    r = rp.g_play_validation({'spec': s, 'out': str(tmp_path)})
    assert r['status'] == 'FAIL'
    assert [e['check'] for e in r['errors']] == ['NO_TRAVEL']
    assert [e['check'] for e in r['waived']] == ['DOUBLE_DRIBBLE']
    assert [e['check'] for e in r['info']['outside_window']] == ['ACCEL']
    assert any('Waiver used' in m for m in r['manual'])


def test_script_and_narrator_gates_run_for_real_without_generation(tmp_path):
    s = load_spec(spec())
    ctx = {'spec': s, 'out': str(tmp_path)}
    r1 = rp.g_script(ctx)
    assert r1['status'] in ('PASS', 'WARN')
    r2 = rp.g_narrator(ctx)
    assert r2['status'] == 'PASS', r2
    p = json.load(open(tmp_path / 'narrator' / 'params.json'))
    assert p['voice_id'] == '9rR45HW0vcBmpCbkc4m9' and p['generations_count'] == 1
    assert any('AUDIO OFF' in d for d in r2['details'])


def test_cli_invalid_spec_exit_2(tmp_path):
    bad = tmp_path / 'bad.json'
    bad.write_text(json.dumps(spec(format='square')))
    assert rp.main([str(bad), '--out', str(tmp_path / 'o')]) == 2
    assert json.load(open(tmp_path / 'o' / 'report.json'))['verdict'] == 'INVALID SPEC'


def test_cover_title_fits_the_frame():
    for t in ('THE SPLIT', 'ONE MORE DRIBBLE', 'READ THE HELP DEFENDER NOW'):
        size = rp.cover_title_size(t)
        assert 80 <= size <= 200
        assert size == 80 or rp.cover_text_width(t, size) <= 960
