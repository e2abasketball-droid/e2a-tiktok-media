"""FB-20261204 body orientation: the FOOTBALL MOTION SYSTEM v1 automatic QC must pass completely, and the
top-view validation sheets must be produced from the same data (no render needed)."""
import json
import os
import subprocess
import tempfile

QA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _qc(tmp):
    out = os.path.join(tmp, 'qc.json')
    subprocess.run(['node', os.path.join(QA, 'qc_body_orientation.mjs'), out], check=True, capture_output=True, timeout=600)
    return json.load(open(out))


def test_motion_qc_all_pass_and_topviews():
    with tempfile.TemporaryDirectory() as tmp:
        d = _qc(tmp)
        fails = [r for r in d['results'] if r[0] != 'PASS']
        assert not fails, fails
        assert len(d['results']) >= 61
        assert set(d['scenarios']) == {'CLOSED', 'OPEN', 'OUTSIDE', 'INSIDE_PASS', 'INSIDE_DRIVE'}
        # every contact has a planted support foot and a boot-ball gap inside the tolerance
        for sc in d['scenarios'].values():
            for c in sc['contacts']:
                assert c['supportPlanted'] and abs(c['gap']) <= d['tolerances']['contactGap']
        subprocess.run(['python3', os.path.join(QA, 'topview_body_orientation.py'), os.path.join(tmp, 'qc.json'), tmp], check=True, capture_output=True)
        assert len([f for f in os.listdir(tmp) if f.startswith('topview_')]) == 5
