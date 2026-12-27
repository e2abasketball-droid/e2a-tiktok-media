"""Regression tests for the Zoom Rip V002 rebuild (27 Dec 2026): motion gate, opt-in coverage `apart`, opt-in flag `handoffShare`.

    python3 -m pytest -q tools/gev2/qc/test_motion_gate.py                 # fast: scenario + unit checks (~10 s)
    GEV2_SLOW=1 python3 -m pytest -q tools/gev2/qc/test_motion_gate.py     # + bake gev2-zr2 and run the gate on it (~2 min)
    GEV2_V001_ANIM=/path/gev2-zr.anim.json ...                             # + the V001 bake must FAIL the gate (41 findings on 27 Dec)

Nothing here changes an engine default: every feature under test is opt-in per scenario.
"""
import json
import os
import subprocess
import sys
import tempfile

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2', 'tactics'), os.path.join(ROOT, 'tools', 'gev2')]
SCN = os.path.join(ROOT, 'tools/gev2/tactics/scenarios/zr/gev2-zr2.json')
PLAY = os.path.join(ROOT, 'template/tactical/plays/gev2-zr2.json')


def run(*a, **k):
    return subprocess.run([sys.executable, *a], capture_output=True, text=True, cwd=ROOT, **k)


def test_zr2_scenario_both_screens_legal_and_in_order():
    out = run('tools/gev2/tactics/scenario.py', SCN, '--out', tempfile.mkdtemp()).stdout if '--out' in run('tools/gev2/tactics/scenario.py', '-h').stdout \
        else run('tools/gev2/tactics/scenario.py', SCN).stdout
    assert 'gev2-zr2: PASS' in out and '0 ERROR' in out, out[-2000:]
    assert 'screen O5 on X2 (down): LEGAL' in out and 'screen O4 on X5 (back): LEGAL' in out
    assert out.count('expect ok') == 3 and 'expect FAIL' not in out


def test_apart_pushes_only_the_defender_and_smoothly():
    import defense as D
    n = int(2.0 / D.DT)

    class Ctx:
        P = {}
    Ctx.n = n
    rec = {'O5': [complex(0, 0)] * n, 'X5': [complex(0.3, 0)] * n}
    got = D.apart(rec, Ctx, [{'d': 'X5', 'o': 'O5', 'from': 0.8, 'to': 1.2, 'min': 0.85}])
    assert got and got[0][0] == 'X5' and got[0][3] == pytest.approx(0.55, abs=0.02)
    assert all(z == 0 for z in rec['O5'])                                  # the attacker never moves
    k = int(1.0 / D.DT)
    assert abs(rec['X5'][k]) > 0.75                                        # inside the window he keeps (about) his distance
    steps = [abs(rec['X5'][i + 1] - rec['X5'][i]) for i in range(n - 1)]
    assert max(steps) < 0.05                                               # no jump: the push is ramped and low-passed
    assert abs(rec['X5'][0] - 0.3) < 1e-9 and abs(rec['X5'][-1] - 0.3) < 1e-9


def test_handoff_share_is_opt_in():
    play = json.load(open(PLAY))
    assert play.get('handoffShare') == pytest.approx(0.08)                # V002 asks for it
    src = open(os.path.join(ROOT, 'tools/gev2/ball/refit.py')).read()
    assert "get('handoffShare', 0.0)" in src                               # default 0: every other play is unchanged


@pytest.mark.skipif(not os.environ.get('GEV2_SLOW'), reason='bakes the play (~2 min): set GEV2_SLOW=1')
def test_zr2_bake_passes_the_gate():
    out = tempfile.mkdtemp()
    r = subprocess.run(['python3', 'tools/gev2/intel.py', PLAY], capture_output=True, text=True, cwd=ROOT)
    r = subprocess.run(['python3', 'tools/gev2/bodies.py', PLAY, '--out', out], capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stderr[-2000:]
    rep = os.path.join(out, 'gate.json')
    g = run('tools/gev2/qc/motion_gate.py', os.path.join(out, 'gev2-zr2.anim.json'), PLAY, '--json', rep)
    assert g.returncode == 0, g.stdout[-3000:]
    J = json.load(open(rep))
    assert J['verdict'] == 'PASS' and J['fails'] == 0
    assert not [f for f in J['findings'] if f['cat'] == 'handoff' and f['level'] == 'FAIL']


@pytest.mark.skipif(not os.environ.get('GEV2_V001_ANIM'), reason='needs the V001 bake: set GEV2_V001_ANIM')
def test_v001_bake_fails_the_gate():
    g = run('tools/gev2/qc/motion_gate.py', os.environ['GEV2_V001_ANIM'], os.path.join(ROOT, 'template/tactical/plays/gev2-zr.json'))
    assert g.returncode == 1
