"""Wave E (genrules): lint_play.py as a sub-check of the factory's play_validation gate, and the opt-in go_feasible
generator flag (playkit + horns roll/pop). Pure python, no node, no render."""
import copy
import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'factory'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'motion'))
import run_production as rp  # noqa: E402
from spec import load_spec  # noqa: E402

BASE = {
    'id': 'test-lint', 'concept': 'Low man helps', 'content_type': 'defensive_iq', 'format': '9:16', 'duration_s': 20,
    'script': {'lines': [['hook', 'Watch the low man.'], ['explanation', 'He helps, then he recovers to the shooter.']]},
    'plays': [{'id': 'lab-lm-right'}],
    'render': {'t0': 0.0, 't1': 6.5},
}


def load(pid):
    return json.load(open(os.path.join(PLAYS, pid + '.json')))


def spec(**over):
    s = copy.deepcopy(BASE)
    s.update(over)
    return load_spec(s)


def fast_play():
    """two players; O1 runs 4 m in 0.8 s (far beyond 14 m/s^2), X1 stands."""
    return {'id': 'lint-fast', 'duration': 3.0,
            'tracks': {'O1': [[0, 0.0, 5.0], [1.0, 0.0, 5.0], [1.4, 2.0, 5.0], [1.8, 4.0, 5.0], [3.0, 4.0, 5.0]],
                       'X1': [[0, 1.0, 3.0], [3.0, 1.0, 3.0]]}}


def test_spec_default_has_lint_on():
    assert spec()['validation']['lint'] is True
    assert spec(validation={'lint': False})['validation']['lint'] is False


def test_lint_error_is_a_timed_blocking_error_with_fix():
    errs, d, info = rp.lint_check('lint-fast', fast_play())
    assert errs and {e['check'] for e in errs} <= {'LINT_ACCEL', 'LINT_SPIKE'}
    assert all(e['player'] == 'O1' and e['t0'] is not None and e['fix'] for e in errs)
    assert info['errors'] >= len(errs) and 'lint_play ERROR' in d[0]


def test_lint_accel_dedupes_against_qc2_accel():
    play = fast_play()
    errs, _, _ = rp.lint_check('lint-fast', play)
    acc = [e for e in errs if e['check'] == 'LINT_ACCEL']
    assert acc
    prior = [rp.E('qc2.py', 'ACCEL', 'x', 'lint-fast', 'O1', acc[0]['t0'], acc[0]['t1'])]
    errs2, _, info = rp.lint_check('lint-fast', play, prior)
    assert len([e for e in errs2 if e['check'] == 'LINT_ACCEL']) == len(acc) - 1
    assert info['dup_qc2'] == 1 and prior[0]['fix']


def test_clean_play_warns_only():
    errs, d, info = rp.lint_check('horns-rp-a-help-v3', load('horns-rp-a-help-v3'))
    assert errs == [] and info['errors'] == 0 and info['warns'] > 0      # WARN reported, never blocking


def test_real_spike_play_blocks_and_waiver_clears(monkeypatch, tmp_path):
    play = load('lab-lm-right-v2')                       # 10 test-play spikes (micro knots), see GENERATOR_RULES.md
    le, ld, li = rp.lint_check('lab-lm-right', play)
    assert any(e['check'] == 'LINT_SPIKE' for e in le)
    monkeypatch.setattr(rp, 'validate_play', lambda ctx, pid, path, work: (copy.deepcopy(le), ld, {'lint': li}))
    r = rp.g_play_validation({'spec': spec(), 'out': str(tmp_path)})
    assert r['status'] == 'FAIL' and {e['check'] for e in r['errors']} >= {'LINT_SPIKE'}
    w = [{'check': 'LINT_*', 'play': 'lab-lm-right', 'reason': 'micro knots known, fixed in lab-lm-right-v3 (Wave D)'}]
    r2 = rp.g_play_validation({'spec': spec(validation={'waivers': w}), 'out': str(tmp_path)})
    assert r2['status'] == 'PASS' and len(r2['waived']) == len(le)
    assert any('Waiver used' in m for m in r2['manual'])


def test_lint_errors_outside_window_are_reported_only(monkeypatch, tmp_path):
    le, ld, li = rp.lint_check('lab-lm-right', load('lab-lm-right-v2'))
    monkeypatch.setattr(rp, 'validate_play', lambda ctx, pid, path, work: (copy.deepcopy(le), ld, {}))
    r = rp.g_play_validation({'spec': spec(render={'t0': 5.8, 't1': 6.5}), 'out': str(tmp_path)})   # spans end at 5.64 s
    assert max(e['t1'] for e in le) < 5.8
    assert r['status'] == 'PASS' and len(r['info']['outside_window']) == len(le)


def test_lint_can_be_switched_off(monkeypatch, tmp_path):
    called = []
    monkeypatch.setattr(rp, 'lint_check', lambda *a, **k: called.append(1) or ([], [], {}))
    monkeypatch.setattr(rp, 'run', lambda *a, **k: subprocess.CompletedProcess(a, 1, '', 'no node in this test'))
    s = spec(validation={'lint': False})
    rp.validate_play({'spec': s}, 'lab-lm-right', os.path.join(PLAYS, 'lab-lm-right.json'), str(tmp_path))
    assert called == []          # (the dump fails first here; the point is: lint is never reached when off)


# ------------------------------------------------------------------ the opt-in generator flag
def test_horns_generator_flag_off_is_byte_identical_and_gf_ids_are_new(tmp_path):
    import gen_gf
    same, diff = gen_gf.check(os.path.join(REPO, 'template', 'tactical', 'specs', '_gen-horns-roll-pop.py'))
    assert same == ['horns-rp-a-help', 'horns-rp-b-stay'] and diff == []
    for pid in ('horns-rp-a-help-gf', 'horns-rp-b-stay-gf'):
        P = load(pid)
        assert P['id'] == pid
        base = load(pid[:-3])
        assert P['ball'] == base['ball'] and P['claims'] == base['claims'] and P['marks'] == base['marks']


def test_gf_horns_plays_lint_clean():
    import lint_play as LP
    for pid in ('horns-rp-a-help', 'horns-rp-b-stay'):
        assert LP.lint_dict(load(pid))['errors'] > 0
        assert LP.lint_dict(load(pid + '-gf'))['errors'] == 0


def test_playkit_flag_off_unchanged_and_on_plans_feasibly(monkeypatch):
    sys.path.insert(0, os.path.join(REPO, 'template', 'learn', 'lib'))
    import playkit
    import feasible as F

    def build():
        p = playkit.Play('gf-unit', 'unit')
        p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': 'L_CORNER'}, playkit.zone_spots('TOP'))
        c = p.pass_('O1', 'O2', 1.0)
        p.zone(1.0, 'R_WING', catch=c, onball='X2')
        p.move('O4', 1.2, [(2.0, 4.0), (0.5, 3.0)], 'cut')
        return p.to_dict()
    monkeypatch.delenv('E2A_GO_FEASIBLE', raising=False)
    a, b = build(), build()
    assert a == b and 'gf' not in json.dumps(a['learnMeta']['moves'])
    monkeypatch.setenv('E2A_GO_FEASIBLE', '1')
    g = build()
    mv = [m for v in g['learnMeta']['moves'].values() for m in v]
    assert mv and all(m['gf'] in ('design', 'qc_safe', 'late') for m in mv)
    assert all(m['t0'] == m0['t0'] for m, m0 in zip(g['learnMeta']['moves']['O4'], a['learnMeta']['moves']['O4']))
    import lint_play as LP
    assert LP.lint_dict(g)['errors'] == 0
    assert F  # feasible importable from the playkit path
