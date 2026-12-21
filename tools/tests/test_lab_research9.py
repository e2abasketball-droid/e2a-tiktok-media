"""research9 (S2 tech radar) tests. Pure-python parts always run; the Node / throwaway-package parts are skipped when
the scratch install (/tmp/lab/research9/js) or node is missing."""
import importlib.util
import json
import math
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
R9 = os.path.join(ROOT, 'tools', 'lab', 'research9')
MODS = os.environ.get('R9_MODULES', '/tmp/lab/research9/js/node_modules')


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(R9, name + '.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_gravity_arc_hits_target_and_matches_g():
    sa = load('shot_arc')
    r0, aim, d, T = 2.6, 3.10, 6.5, 1.07
    g = sa.gravity_arc(r0, aim, d, T)
    z_end = r0 + g['vz0'] * T - 0.5 * 9.81 * T * T
    assert abs(z_end - aim) < 0.02
    assert 4.0 < g['apex'] < 4.5 and 30 < g['entry_deg'] < 45
    # engine fixed-apex arc implies a much stronger "gravity" for the same T
    assert sa.engine_az(r0, aim, 4.75, T) < -12.5


def test_shot_arc_scans_catalogue():
    sa = load('shot_arc')
    rows = sa.scan(os.path.join(ROOT, 'template', 'tactical', 'plays'))
    shots = [r for r in rows if r['type'] == 'shot']
    assert len(shots) > 50
    az = sorted(r['engine_az'] for r in shots)
    assert az[len(az) // 2] < -12  # median: fixed apex -> much stronger than g (a few T = 1.3 s shots are at -8.8)


def test_audit_fit_recovers_gravity_and_bounce_interval():
    au = load('analytic_ball_audit')
    seg = [{'t': i / 120, 'B': [0, 0, 3 + 5 * (i / 120) - 4.905 * (i / 120) ** 2], 'fl': 'shot'} for i in range(100)]
    r = au.fit_az(seg)
    assert abs(r['az'] + 9.81) < 0.02 and r['max_resid_m'] < 1e-3
    # free ball with two real bounces (e = 0.8): intervals must shrink and match 2 sqrt(2h/g)
    fr, t, z, vz = [], 0.0, 1.0, 0.0
    for _ in range(400):
        fr.append({'t': t, 'B': [0, 0, z]})
        vz -= 9.81 / 120
        z += vz / 120
        if z < au.R:
            z, vz = au.R, -vz * 0.8
        t += 1 / 120
    b = au.bounces(fr)
    assert b['contacts'] >= 2
    for x in b['bounces']:
        assert abs(x['interval_s'] - x['physical_interval_s']) < 0.05


def test_split_kinks_separates_shot_and_rebound():
    au = load('analytic_ball_audit')
    seg = [{'t': i / 60, 'B': [0, 0, 3 - 2 * (i / 60)], 'fl': 'shot'} for i in range(30)]
    seg += [{'t': (30 + i) / 60, 'B': [0, 0, seg[-1]['B'][2] + 3 * (i + 1) / 60], 'fl': 'shot'} for i in range(30)]
    assert len(au.split_kinks(seg)) == 2


def test_radar_data_is_consistent():
    d = json.load(open(os.path.join(R9, 'radar_data.json')))
    ids = [it['id'] for it in d['items']]
    assert len(ids) == len(set(ids))
    assert all(it['ring'] in d['rings'] and 0 <= it['q'] < len(d['quadrants']) for it in d['items'])
    doc = open(os.path.join(ROOT, 'docs', 'innovation-lab', 'research', 'S2_TECH_RADAR.md')).read()
    for it in d['items']:
        assert f"| {it['id']} |" in doc, it['name']


def test_tracking_iou_and_greedy_baseline():
    np = pytest.importorskip('numpy')
    tb = load('tracking_bench')
    a = np.array([[0, 0, 10, 10.0]])
    assert abs(tb.iou_mat(a, a)[0, 0] - 1) < 1e-9
    g = tb.GreedyIoU()
    ids1 = g.update(np.array([[0, 0, 10, 10.0], [50, 50, 60, 60.0]]), np.array([0.9, 0.9]))
    ids2 = g.update(np.array([[51, 50, 61, 60.0], [1, 0, 11, 10.0]]), np.array([0.9, 0.9]))
    assert ids2 == [ids1[1], ids1[0]]


node = shutil.which('node')


@pytest.mark.skipif(not node, reason='node missing')
def test_e2a_ik2_exact_vs_ccd():
    out = subprocess.run([node, '--experimental-strip-types', os.path.join(R9, 'ik_bench.mts')], cwd=ROOT,
                         capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr[-500:]
    d = json.loads(out.stdout[out.stdout.index('{'):])
    e = d['E2A ik2 (analytic)']
    assert e['err_mm_p99'] < 0.01 and e['knee_on_pole_side_pct'] == 100
    assert d['three CCD it=20']['knee_on_pole_side_pct'] < 90


@pytest.mark.skipif(not (node and os.path.isdir(os.path.join(MODS, '@dimforge/rapier3d-compat'))), reason='scratch install missing')
def test_physics_quick_deterministic_and_calibrated(tmp_path):
    out = subprocess.run([node, os.path.join(R9, 'ball_physics_bench.mjs'), '--modules', MODS, '--out', str(tmp_path), '--quick'],
                         capture_output=True, text=True, timeout=300)
    assert out.returncode == 0, out.stderr[-500:]
    rep = json.load(open(tmp_path / 'physics_report.json'))
    assert rep['rapier']['deterministic'] is True
    c = subprocess.run([node, os.path.join(R9, 'ball_physics_calib.mjs'), '--modules', MODS], capture_output=True, text=True, timeout=120)
    cal = json.loads(c.stdout)
    assert all(abs(v['rapier_err_pct']) < 2 for v in cal.values())
    assert all(v['cannon_err_pct'] > 20 for v in cal.values())   # documented cannon-es energy gain
