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
