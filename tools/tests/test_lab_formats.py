"""Tests for tools/lab/formats/build_format.py (Lab S2 formatsA). No renders: pure functions on synthetic frames + real builds
(engine frame dumps via node, decision_sim v3) of the three prototype episodes."""
import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'formats'))
import build_format as bf  # noqa: E402


def fr(t, **P):
    return {'t': t, 'P': {k: list(v) + [0, 0, 0, 0] for k, v in P.items()}}


def track(T, f):
    return [fr(round(i / 30, 4), **f(i / 30)) for i in range(int(T * 30) + 1)]


# ------------------------------------------------------------------ pure analysis
def test_divergence_and_prefix():
    a = track(2, lambda t: {'O1': (0, 5), 'X1': (0, 4)})
    b = track(2, lambda t: {'O1': (0, 5), 'X1': (0, 4) if t < 1 else (1.0, 4)})
    assert bf.divergence(a, a) is None
    assert abs(bf.divergence(a, b) - 1.0) < 0.04
    assert bf.prefix_max_diff([a, b], 1.0) == 0.0
    assert bf.prefix_max_diff([a, b], 2.0) == pytest.approx(1.0)


def test_first_faulty_defender_ignores_later_rotation():
    # X3 leaves first (t=1), X4 rotates more but later (t=1.5): the fault is X3
    a = track(3, lambda t: {'O1': (0, 6), 'X3': (0 if t < 1 else 2 * (t - 1), 3), 'X4': (0 if t < 1.5 else 4 * (t - 1.5), 2)})
    b = track(3, lambda t: {'O1': (0, 6), 'X3': (0, 3), 'X4': (0, 2)})
    who, t = bf.first_faulty_defender(a, b, 0.8)
    assert who == 'X3' and 1.3 < t < 1.5
    mean_who, _, _ = bf.fault_defender(a, b, 0, 3)
    assert mean_who == 'X4'           # the mean-deviation heuristic would blame the wrong man


def test_sync_point():
    a = track(3, lambda t: {'O2': (0, 5), 'X3': (0, 3)})
    b = track(3, lambda t: {'O2': (0.5 if 0.5 < t < 1.2 else 0, 5), 'X3': (0, 3) if t < 2 else (1, 3)})
    s, worst = bf.sync_point(a, b, 1.9)
    assert 1.2 <= s <= 1.9 and worst == pytest.approx(0.5)


def test_view_window_clamped_and_time_limited():
    a = track(2, lambda t: {'O1': (0, 6 if t < 1 else 13)})
    assert bf.view_window([a], t0=0, t1=0.9) == pytest.approx(8.5)     # floor
    assert bf.view_window([a]) == pytest.approx(12.0)                   # ceiling


def test_overlay_peak():
    ov = [{'k': 'ring', 'start': 0, 'end': 4}, {'k': 'lane', 'start': 1, 'end': 2}, {'k': 'tape', 'start': 2, 'end': 3},
          {'k': 'title', 'start': 0, 'end': 9}]
    assert bf.overlay_peak(ov) == 2
    ov.append({'k': 'arrow', 'start': 1.5, 'end': 2.5})
    assert bf.overlay_peak(ov) == 3


def _minimal(**kw):
    p = {'duration': 15, 'titles': [{'start': 0, 'end': 3, 'role': 'hook', 'text': 'H'}, {'start': 12, 'end': 15, 'role': 'question', 'text': 'Q?'}],
         'overlays': [], 'captions': [], 'compare': None, 'meta': {'fault': None}}
    p.update(kw)
    return p


def test_check_rules():
    assert bf.check_rules(_minimal()) == []
    assert any('DURATION' in e for e in bf.check_rules(_minimal(duration=30)))
    assert any('HOOK' in e for e in bf.check_rules(_minimal(titles=[{'start': 0, 'end': 5, 'role': 'hook', 'text': 'H'},
                                                                    {'start': 12, 'end': 15, 'role': 'question', 'text': 'Q'}])))
    assert any('QUESTION' in e for e in bf.check_rules(_minimal(titles=[{'start': 0, 'end': 3, 'role': 'hook', 'text': 'H'}])))
    red = [{'k': 'ring', 'who': 'O2', 'tone': 'red', 'start': 0, 'end': 1}]
    assert any('RED' in e for e in bf.check_rules(_minimal(overlays=red)))
    ok_red = [{'k': 'ring', 'who': 'X3', 'tone': 'red', 'start': 0, 'end': 1}]
    assert bf.check_rules(_minimal(overlays=ok_red, meta={'fault': 'X3'})) == []
    assert any('RED' in e for e in bf.check_rules(_minimal(overlays=ok_red, meta={'fault': 'X4'})))
    assert any('SPLIT' in e for e in bf.check_rules(_minimal(split=True)))


def test_text_helpers():
    assert bf.outcome_text('1 has the ball. — coverage branches — blitz: X5 and X1 trap O1 -> kick-out') == ('BLITZ', 'X5 and X1 trap O1', 'KICK-OUT THREE')
    assert bf.x_ids('X5 and X1 trap O1, X5 again') == ['X5', 'X1']
    tag, line = bf.short_reason({'id': 'pass:O4', 'why': {'lane': 'interceptable', 'by': 'X4', 'receiver_best': 'shoot',
                                                         'receiver_shot': {'zone': 'three', 'status': 'contested'}}})
    assert tag == 'CAN BE PICKED OFF' and 'X4' in line and 'contested three' in line
    assert bf.short_reason({'id': 'shoot', 'why': {'zone': 'three', 'status': 'open', 'nearest': 'X2', 'd': 2.3}})[0] == 'OPEN'
    assert bf.default_label('pass:O5') == 'PASS TO 5'


# ------------------------------------------------------------------ real builds (node frame dumps, no render)
node = pytest.mark.skipif(subprocess.run(['node', '--version'], capture_output=True).returncode != 0, reason='node missing')


@node
def test_build_iq_horns():
    p = bf.build_iq('horns-rp-b-stay-v3', 7.4, ['pass:O5', 'pass:O4', 'shoot'], expect='pass:O5')
    assert p['meta']['best'] == 'pass:O5' and bf.check_rules(p) == []
    assert len(p['cards'][0]['items']) == 3 and p['countdown'][0]['n'] == 3
    assert p['cards'][0]['highlight'][-1]['tone'] == 'best'           # the best read is revealed last
    with pytest.raises(SystemExit):
        bf.build_iq('horns-rp-b-stay-v3', 7.4, expect='pass:O4')     # coached answer disagrees with the model -> refuse


@node
def test_build_wrongright_lm():
    p = bf.build_wrongright('lab-lm-wrong-v2', 'lab-lm-right-v3')
    m = p['meta']
    assert m['fault'] == 'X3' and m['open_man'] == 'O3' and bf.check_rules(p) == []
    reds = [o for o in p['compare']['wrong']['overlays'] + p['compare']['right']['overlays'] if o.get('tone') == 'red']
    assert reds and all(o['who'] == 'X3' for o in reds)
    assert p['compare']['wrong']['plates'][0]['t0'] == p['compare']['right']['plates'][0]['t0'] == m['sync_t']


@node
def test_build_three_pnr():
    p = bf.build_three(['lab-s2-pnr-drop', 'lab-s2-pnr-switch', 'lab-s2-pnr-blitz'])
    assert p['meta']['prefix_max_diff_m'] <= 1e-3 and bf.check_rules(p) == []
    assert [b['coverage'] for b in p['meta']['branches']] == ['DROP', 'SWITCH', 'BLITZ']
    assert sum(1 for pl in p['plates'] if pl['t0'] == 0) == 1            # shared setup shown once
    assert len(p['fx']) == 2                                              # rewinds between branches


@node
def test_cli_writes_props(tmp_path):
    out = tmp_path / 'e.json'
    rc = bf.main(['--format', 'three', '--plays', 'lab-s2-pnr-drop,lab-s2-pnr-switch,lab-s2-pnr-blitz', '--out', str(out)])
    assert rc == 0
    d = json.load(open(out))
    assert set(d['plays']) == {'lab-s2-pnr-drop', 'lab-s2-pnr-switch', 'lab-s2-pnr-blitz'} and 12 <= d['duration'] <= 25
