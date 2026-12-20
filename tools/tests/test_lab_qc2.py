"""Innovation Lab QC V2 (tools/lab/qc): every regression case must FAIL the right check with the right class, every clean
control must raise no ERROR, and the runner must write JSON + Markdown with the three classes.
  python3 -m pytest -q tools/tests/test_lab_qc2.py"""
import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
QC = os.path.join(REPO, 'tools', 'lab', 'qc')
sys.path[:0] = [QC, os.path.join(QC, 'regressions'), os.path.join(REPO, 'tools', 'lab')]
import cases  # noqa: E402

CASES = cases.CASES()


@pytest.mark.parametrize('c', CASES, ids=[c['id'] for c in CASES])
def test_regression_case(c):
    ok, ev = cases.run_case(c)
    if c['clean']:
        assert ok, f'clean control raised ERROR: {ev[:3]}'
    else:
        assert ok, f'{c["id"]} expected {c["expect"]} but got {[(e["cls"], e["check"]) for e in ev][:6]}'


def test_every_lesson_class_is_covered():
    checks = {c['expect'][1] for c in CASES if c['expect']}
    for need in ('FOOT_SKATE', 'DRIBBLE_POCKET', 'BODY_INTERPENETRATION', 'PASS_LANE_CLEAR', 'HOLDER_DISTANCE', 'BRIGHT_DISC',
                 'DARK_FLOOR', 'DOUBLE_LOOP', 'VOICE_TAIL', 'FLAT_OCCLUDER', 'ACCEL', 'BLACK_FRAMES'):
        assert need in checks


def test_runner_end_to_end(tmp_path):
    play, dump = cases.fixture('F05', str(tmp_path))          # pass through a defender
    mp4 = cases.write_mp4(str(tmp_path / 'v.mp4'), cases.court_video(90))
    out = tmp_path / 'rep'
    p = subprocess.run([sys.executable, '-I', os.path.join(QC, 'qc2.py'), '--play', play, '--dump', dump, '--no-skeleton',
                        '--mp4', mp4, '--target-duration', '3.0', '--out', str(out)], capture_output=True, text=True)
    assert p.returncode == 1, p.stderr[-800:]                  # ERROR present -> exit 1
    rep = json.load(open(out / 'qc2.json'))
    classes = {f['cls'] for f in rep['findings']}
    assert classes == {'ERROR', 'HEURISTIC', 'HUMAN'} or classes >= {'ERROR', 'HUMAN'}
    assert any(f['check'] == 'PASS_LANE_CLEAR' and f['cls'] == 'ERROR' for f in rep['findings'])
    assert not any(f['check'] == 'DURATION' for f in rep['findings'])   # 90 frames at 30 fps = 3.0 s
    md = open(out / 'qc2.md').read()
    assert '## ERROR' in md and '## HUMAN' in md


def test_accel_retime_keeps_run_ends_and_lowers_peaks():
    import accel_retime as R
    play = json.load(open(os.path.join(R.PLAYS, 'horns-rp-a-help.json')))
    new, log = R.retime(play)
    assert new['id'] == 'horns-rp-a-help--qcaccel' and log
    for pid, wp in play['tracks'].items():
        nw = new['tracks'][pid]
        assert [w[0] for w in wp] == [w[0] for w in nw]                     # same key times
        for i0, i1 in R.split_runs(wp):                                     # same run start / end spots
            assert nw[i0][1:3] == wp[i0][1:3] and nw[i1][1:3] == wp[i1][1:3]
    for r in log:
        assert r['spline_peak_acc_after'] <= 0.9 * r['spline_peak_acc_before'] and r['sync_dev_m'] <= 0.25


# ---------------------------------------------------------------- integration wave (Wave A tools wired into qc2)
def test_integration_checks_are_covered():
    checks = {c['expect'][1] for c in CASES if c['expect']}
    for need in ('OVERLAY_KEY_REUSE', 'OVERLAY_BLINK', 'OVERLAY_DROPOUT', 'BALL_DOUBLE_DRIBBLE', 'BALL_TRAVEL', 'FLOOR_BAD_FRAMES', 'AUDIO_VMR'):
        assert need in checks
    lm = [c for c in CASES if c['id'].startswith(('R29', 'R30', 'R31', 'R32'))]
    assert len(lm) == 4                                          # the 4 measured THE LAST MAN flicker defects


def test_last_man_audit_finds_exactly_the_four_measured_defects():
    found = []
    for v in ('v1', 'v2'):
        for f in cases.qc2.existing_overlay_keys(cases.lm_props(v))[0]:
            if f['cls'] == 'ERROR':
                found.append((v, f['note'].split(' ')[1], f['player']))
    assert sorted(found) == sorted([('v1', 's2', 'O3'), ('v2', 'h1', 'O3'), ('v2', 's2', 'O3'), ('v2', 'w1', 'X3')])


def test_runner_wires_wave_a_tools(tmp_path):
    play, dump = cases.fixture('F01', str(tmp_path))            # clean ball fixture
    mp4, track = cases.ring_video(str(tmp_path), [k < 20 or k % 4 == 3 for k in range(80)])
    voice, music = cases.stems(str(tmp_path), -20.0)
    props = tmp_path / 'props.json'
    props.write_text(json.dumps(cases.lm_props('v2')))
    out = tmp_path / 'rep'
    p = subprocess.run([sys.executable, '-I', os.path.join(QC, 'qc2.py'), '--play', play, '--dump', dump, '--no-skeleton', '--mp4', mp4,
                        '--ring-track', track, '--props', str(props), '--voice', voice, '--music', music, '--out', str(out)],
                       capture_output=True, text=True)
    assert p.returncode == 1, p.stderr[-800:]
    rep = json.load(open(out / 'qc2.json'))
    ran = ' '.join(rep['ran'])
    for tool in ('ball_state.py', 'fiba_travel.py', 'overlay_key_audit.py', 'overlay_flicker.py', 'qc-floor-flicker.py', 'audio_qc2.py'):
        assert tool in ran, tool
    got = {(f['cls'], f['check']) for f in rep['findings']}
    assert ('ERROR', 'OVERLAY_BLINK') in got and ('ERROR', 'OVERLAY_KEY_REUSE') in got
    assert not any(f['source'] == 'ball_state.py' and f['cls'] == 'ERROR' for f in rep['findings'])
    assert {f['cls'] for f in rep['findings']} >= {'ERROR', 'HUMAN'}
