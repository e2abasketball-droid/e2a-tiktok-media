"""qcfix (Lab S2 wave 7): template/scripts/qc-floor-flicker.py lists only the first 50 bad frames; the report now carries
bad_first / bad_last / *_t / bad_runs over ALL frames, qc2 uses them for the finding's end time, pass/fail unchanged.
  python3 -m pytest -q tools/tests/test_lab_floor_flicker_report.py"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
QC = os.path.join(REPO, 'tools', 'lab', 'qc')
sys.path[:0] = [QC, os.path.join(QC, 'regressions'), os.path.join(REPO, 'tools', 'lab')]
import cases_qa3 as CQ  # noqa: E402
import qc2  # noqa: E402
import spans as SP  # noqa: E402

GATE = os.path.join(REPO, 'template', 'scripts', 'qc-floor-flicker.py')


def _mp4(tmp_path, n, dark):
    fr = CQ.scene(n)
    for i in dark:
        fr[i] = 3
    return CQ.write_mp4(str(tmp_path / 'v.mp4'), fr)


def _gate(tmp_path, mp4):
    sp = tmp_path / 's.json'
    json.dump({'fps': 30, 'frozen': [], 'shots': [], 'cuts': []}, open(sp, 'w'))
    p = subprocess.run([sys.executable, '-I', GATE, '--spans', str(sp), '--out', str(tmp_path / 'g.json'), f'v={mp4}'],
                       check=True, capture_output=True, text=True)
    return json.load(open(tmp_path / 'g.json'))['v'], p.stdout


def test_long_run_end_time_over_all_frames(tmp_path):
    dark = list(range(10, 80)) + list(range(100, 112))          # 82 bad frames in 2 runs: the 50-frame list stops at frame 59
    mp4 = _mp4(tmp_path, 130, dark)
    g, out = _gate(tmp_path, mp4)
    full = SP.floor_bad_frames(mp4)
    assert g['bad_frames'] == len(full) == 82                    # count (pass/fail input) unchanged
    assert g['bad_list'] == full[:50] and len(g['bad_list']) == 50    # listing cap kept
    assert g['bad_first'] == 10 and g['bad_last'] == 111 == full[-1] and g['bad_list'][-1] == 59
    assert g['bad_first_t'] == round(10 / 30, 3) and g['bad_last_t'] == round(111 / 30, 3) and g['bad_runs'] == 2
    assert 'last 3.7 s' in out and '2 runs' in out


def test_clean_video_fields_empty(tmp_path):
    g, out = _gate(tmp_path, _mp4(tmp_path, 40, []))
    assert g['bad_frames'] == 0 and g['bad_list'] == [] and g['bad_first'] is None and g['bad_last'] is None and g['bad_runs'] == 0
    assert 'first' not in out


def test_qc2_finding_end_uses_bad_last(tmp_path):
    mp4 = _mp4(tmp_path, 130, list(range(10, 80)) + list(range(100, 112)))
    td = tmp_path / 'td'
    td.mkdir()
    res, _ = qc2.existing_floor_flicker(mp4, None, str(td))
    f = [x for x in res if x['check'] == 'FLOOR_BAD_FRAMES']
    assert len(f) == 1 and f[0]['cls'] == 'ERROR' and f[0]['value'] == 82
    assert f[0]['t0'] == round(10 / 30, 3) and f[0]['t1'] == round(111 / 30, 3)      # was 59/30 = 1.967 (truncated list)
