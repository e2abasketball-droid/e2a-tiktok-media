"""E2A Graphics Engine V2 - blind jury (tools/gev2/jury.py): the folders tell nothing, the marks come back to the right system, the matrix uses the weights.

    python3 -m pytest -q tools/tests/test_gev2_jury.py"""
import json
import pathlib
import shutil
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
TOOL = str(REPO / 'tools/gev2/jury.py')
sys.path.insert(0, str(REPO / 'tools/gev2'))
import jury as JY  # noqa: E402


def marks(v):
    return {**{c: v for c in JY.WEIGHTS}, 'why': {c: 'because' for c in JY.WEIGHTS}, 'details': [v] * 13 + [None], 'best': '1 s', 'worst': '2 s', 'errors': [f'error {v}']}


@pytest.mark.skipif(shutil.which('ffmpeg') is None, reason='no ffmpeg')
def test_deal_and_score(tmp_path):
    from PIL import Image
    for n, c in (('old', 'red'), ('new', 'blue')):
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', f'color={c}:s=64x64:d=0.2', '-metadata', f'title={n}', str(tmp_path / f'{n}.mp4')], check=True)
        for cell in ('p1', 'p2', 'p3'):
            Image.new('RGB', (32, 32), c).save(tmp_path / f'{n}-{cell}-abcdef.jpg')
    out, key = tmp_path / 'jury', tmp_path / 'key.json'
    subprocess.run([sys.executable, TOOL, 'deal', '--out', str(out), '--key', str(key), '--clip', f'old={tmp_path}/old.mp4', '--clip', f'new={tmp_path}/new.mp4', '--pairs', str(tmp_path)],
                   check=True)
    K = json.loads(key.read_text())
    assert (out / 'BRIEF.md').exists() and sorted(p.name for p in out.iterdir()) == ['BRIEF.md', 'juror1', 'juror2', 'juror3']
    for j in '123':
        d = out / f'juror{j}'
        assert sorted(p.name for p in d.iterdir()) == ['A.mp4', 'B.mp4', 'pairs'] and len(list((d / 'pairs').iterdir())) == 6
        assert b'title' not in (d / 'A.mp4').read_bytes()
        for n, p in K['pairs'][j].items():                                            # the key says the truth: red is old
            r, _, b = Image.open(d / 'pairs' / f'{n}_left.jpg').getpixel((9, 9))
            assert (r > b) == (p['left'] == 'old')
        by = {v: k for k, v in K['clips'][j].items()}
        M = {by['old']: marks(4), by['new']: marks(8), 'order_daily': [by['new'], by['old']], 'order_promo': [by['new'], by['old']],
             'pairs': {n: ['left' if p['left'] == 'new' else 'right', 'sharper'] for n, p in K['pairs'][j].items()}}
        (d / 'marks.json').write_text(json.dumps(M))
    r = subprocess.run([sys.executable, TOOL, 'score', '--out', str(out), '--key', str(key), '--order', 'old,new', '--also', 'performance:10=old:6,new:5', '--also', 'reuse:5=old:4,new:8',
                        '--json', str(tmp_path / 's.json')], check=True, capture_output=True, text=True)
    S = json.loads((tmp_path / 's.json').read_text())
    assert S['systems']['old']['visual'] == [4, 4, 4] and S['systems']['new']['errors'][0] == ['error 8']
    assert S['total']['old'] == pytest.approx((85 * 4 + 10 * 6 + 5 * 4) / 100) and S['total']['new'] == pytest.approx((85 * 8 + 10 * 5 + 5 * 8) / 100)
    assert '| **all** | 9 | 0 | 0 |' in r.stdout and '| criterion | weight | old | new |' in r.stdout


@pytest.mark.skipif(shutil.which('ffmpeg') is None, reason='no ffmpeg')
def test_other_criteria_travel_in_the_key(tmp_path):
    brief, out, key = tmp_path / 'b.md', tmp_path / 'jury', tmp_path / 'key.json'
    brief.write_text('other instructions')
    for n in 'ab':
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=red:s=64x64:d=0.2', str(tmp_path / f'{n}.mp4')], check=True)
    subprocess.run([sys.executable, TOOL, 'deal', '--out', str(out), '--key', str(key), '--clip', f'a={tmp_path}/a.mp4', '--clip', f'b={tmp_path}/b.mp4', '--jurors', '1', '--brief', str(brief),
                    '--weights', 'motion:25,ball:15'], check=True)
    K = json.loads(key.read_text())
    assert (out / 'BRIEF.md').read_text() == 'other instructions' and K['weights'] == {'motion': 25, 'ball': 15}
    (out / 'juror1/marks.json').write_text(json.dumps({letter: {'motion': 4 if n == 'a' else 8, 'ball': 2, 'why': {}} for letter, n in K['clips']['1'].items()} | {'pairs': {}}))
    subprocess.run([sys.executable, TOOL, 'score', '--out', str(out), '--key', str(key), '--json', str(tmp_path / 's.json')], check=True, capture_output=True)
    S = json.loads((tmp_path / 's.json').read_text())
    assert S['total'] == pytest.approx({'a': (25 * 4 + 15 * 2) / 40, 'b': (25 * 8 + 15 * 2) / 40})


def test_the_key_never_lies_beside_the_jurors(tmp_path):
    r = subprocess.run([sys.executable, TOOL, 'deal', '--out', str(tmp_path / 'j'), '--key', str(tmp_path / 'j' / 'key.json'), '--clip', 'a=x.mp4'], capture_output=True, text=True)
    assert r.returncode and 'outside' in r.stderr
