"""Innovation Lab S2 team H (qa3): basketball QA, visual QA, audio hook and video score.
Every positive case must fire its check with its class; every control must fire no ERROR and none of its forbidden checks.
Real cases (delivered Last Man masters, read only) run only with E2A_QA3_REAL=1 (about 3 min of decoding).
  python3 -m pytest -q tools/tests/test_lab_qa3.py
  E2A_QA3_REAL=1 python3 -m pytest -q tools/tests/test_lab_qa3.py"""
import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
QC = os.path.join(REPO, 'tools', 'lab', 'qc')
sys.path[:0] = [QC, os.path.join(QC, 'regressions'), os.path.join(REPO, 'tools', 'lab')]
import cases_qa3 as CQ  # noqa: E402

REAL = os.environ.get('E2A_QA3_REAL') == '1' and os.path.isdir(CQ.LM)
CASES = CQ.CASES()


@pytest.mark.parametrize('c', CASES, ids=[c['id'] for c in CASES])
def test_case(c):
    if c['real'] and not REAL:
        pytest.skip('real master case: set E2A_QA3_REAL=1')
    ok, ev = CQ.run_case(c)
    if c['clean']:
        assert ok, f'control fired: {[(e["cls"], e["check"], e["note"][:80]) for e in ev][:4]}'
    else:
        assert ok, f'{c["id"]} expected {c["expect"]} got {[(e["cls"], e["check"]) for e in ev][:6]}'


def test_penalty_formula_is_monotonic():
    import video_score as VS
    f = lambda cls, i: {'cls': cls, 'check': f'C{i}', 'player': None, 't0': i}
    assert VS.penalty_score([])[0] == 100.0
    assert VS.penalty_score([f('HEURISTIC', 1)])[0] == 96.0
    assert VS.penalty_score([f('ERROR', 1)])[0] == 75.0
    assert VS.penalty_score([f('ERROR', i) for i in range(5)])[0] == 0.0
    assert VS.penalty_score([f('HEURISTIC', i) for i in range(30)])[0] == 60.0      # heuristics alone never sink a reel


def test_video_score_human_pending_has_no_number(tmp_path):
    """synthetic MP4 without plays / words / audio: tactical, realism, narration-mix stay HUMAN-PENDING with no number,
    the total reports the covered weight only"""
    mp4 = CQ.write_mp4(str(tmp_path / 'v.mp4'), CQ.scene(60))
    p = subprocess.run([sys.executable, '-I', os.path.join(QC, 'video_score.py'), '--name', 'synthetic', '--mp4', mp4, '--out', str(tmp_path / 'o')],
                       capture_output=True, text=True)
    assert p.returncode == 0, p.stderr[-600:]
    rep = json.load(open(tmp_path / 'o' / 'video_score.json'))
    for k in ('tactical_accuracy', 'animation_realism', 'educational_clarity'):
        assert rep['subscores'][k]['tag'] == 'HUMAN-PENDING' and rep['subscores'][k]['score'] is None
    assert rep['covered_weight'] == sum(rep['weights'][k] for k, v in rep['subscores'].items() if v['score'] is not None)
    assert rep['covered_weight'] < 100
    for v in rep['subscores'].values():
        assert v['tag'] in ('OBJECTIVE', 'ESTIMATE', 'HUMAN-PENDING') and v['why']


def test_qc2_optin_flags_end_to_end(tmp_path):
    """qc2 --bb on a fixture play still writes the report; default run unchanged is covered by test_lab_qc2.py"""
    import cases
    play, dump = cases.fixture('F01', str(tmp_path))
    out = tmp_path / 'rep'
    p = subprocess.run([sys.executable, '-I', os.path.join(QC, 'qc2.py'), '--play', play, '--dump', dump, '--no-skeleton', '--bb',
                        '--out', str(out)], capture_output=True, text=True)
    assert p.returncode in (0, 1), p.stderr[-800:]
    rep = json.load(open(out / 'qc2.json'))
    assert any('bb_checks.py' in r for r in rep['ran'])
