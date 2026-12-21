"""Innovation Lab S2 wave 7 (qcfix): the builders write the QC spans sidecar (X.mp4 / X.props.json -> X.spans.json) automatically,
and the sidecar is byte-identical to what `spans.py derive` prints for the same props (CLI run as a subprocess).
  python3 -m pytest -q tools/tests/test_lab_spans_sidecar.py      (about 40 s: real builds of the four generators, no renders)"""
import json
import os
import subprocess
import sys
import types

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
LAB = os.path.join(REPO, 'tools', 'lab')
SPANS = os.path.join(LAB, 'qc', 'spans.py')
sys.path[:0] = [os.path.join(LAB, 'qc'), os.path.join(LAB, 'formats'), os.path.join(LAB, 'pipeline'), os.path.join(LAB, 'studio')]
import spans as SP  # noqa: E402

THREE = ['lab-s2-pnr-drop', 'lab-s2-pnr-switch', 'lab-s2-pnr-blitz']


def cli(props, fmt, *extra):
    r = subprocess.run([sys.executable, '-I', SPANS, 'derive', '--props', props, '--format', fmt, *extra], capture_output=True, text=True, check=True)
    return r.stdout


def run(script, *args):
    r = subprocess.run([sys.executable, '-I', os.path.join(LAB, script), *args], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-1500:]


def test_sidecar_path_rules():
    assert SP.sidecar_path('/a/b/X.mp4') == '/a/b/X.spans.json'
    assert SP.sidecar_path('/a/showcase.props.json') == '/a/showcase.spans.json'
    assert SP.sidecar_path('/a/three.json') == '/a/three.spans.json'
    assert SP.sidecar_path('/a/E2A_X_CLEAN.mp4') == '/a/E2A_X_CLEAN.spans.json'


def test_write_sidecar_never_raises(tmp_path, capsys):
    assert SP.write_sidecar(str(tmp_path / 'x.mp4'), {'nope': 1}, 'formatreel') is None
    assert 'sidecar not written' in capsys.readouterr().err
    assert not (tmp_path / 'x.spans.json').exists()


@pytest.fixture(scope='module')
def three(tmp_path_factory):
    d = tmp_path_factory.mktemp('three')
    run('formats/build_format.py', '--format', 'three', '--plays', ','.join(THREE), '--out', str(d / 'three.json'))
    return d


def test_build_format_props_sidecar_matches_cli(three):
    sc = three / 'three.spans.json'
    assert sc.exists()
    assert sc.read_text() == cli(str(three / 'three.json'), 'formatreel')
    sp = json.loads(sc.read_text())
    assert set(sp['play_windows']) == set(THREE)      # keys = play ids
    SP.load(sp)


def test_build_format_render_writes_sidecar_next_to_mp4(three, tmp_path, monkeypatch):
    import build_format as bf
    mp4 = tmp_path / 'E2A_THREE.mp4'
    want = cli(str(three / 'three.json'), 'formatreel')      # before patching subprocess.run

    def fake_run(cmd, cwd=None, **kw):      # no render in tests: the "render" just creates the file
        assert 'FormatReel' in cmd
        mp4.write_bytes(b'\0')
        return types.SimpleNamespace(returncode=0)
    monkeypatch.setattr(bf.subprocess, 'run', fake_run)
    assert bf.render(str(three / 'three.json'), str(mp4)) == 0
    monkeypatch.undo()
    assert (tmp_path / 'E2A_THREE.spans.json').read_text() == want


def test_build_format_failed_render_writes_no_sidecar(three, tmp_path, monkeypatch):
    import build_format as bf
    monkeypatch.setattr(bf.subprocess, 'run', lambda *a, **k: types.SimpleNamespace(returncode=1))
    assert bf.render(str(three / 'three.json'), str(tmp_path / 'bad.mp4')) == 1
    assert not (tmp_path / 'bad.spans.json').exists()


def test_build_format2_props_and_renders(tmp_path, monkeypatch):
    run('formats/build_format2.py', '--format', 'euro', '--out', str(tmp_path))
    pm = tmp_path / 'props_master.json'
    key = json.load(open(pm))['play']['id']
    assert (tmp_path / 'props_master.spans.json').read_text() == cli(str(pm), 'format2', '--key', key)
    # render_composite: one sidecar per Format2 render (master + clean), from that render's own props
    import build_format2 as B
    P = json.load(open(pm))
    monkeypatch.setattr(B, 'remotion', lambda args: open(args[3], 'wb').write(b'\0'))
    paths = B.render_composite(P, str(tmp_path), str(tmp_path), 'E2A_EURO')
    for k, props in (('master', 'props_master.json'), ('clean', 'props_clean.json')):
        assert SP.sidecar_path(paths[k]) == str(tmp_path / ('E2A_EURO' + ('_CLEAN' if k == 'clean' else '') + '.spans.json'))
        assert open(SP.sidecar_path(paths[k])).read() == cli(str(tmp_path / props), 'format2', '--key', key)


def test_demo3d_showcase_sidecar(tmp_path):
    run('demo3d/gen_showcase.py', str(tmp_path))
    meta = json.load(open(tmp_path / 'showcase.meta.json'))
    sc = (tmp_path / 'showcase.spans.json').read_text()
    assert sc == cli(str(tmp_path / 'showcase.meta.json'), 'demo3d', '--key', meta['play'])
    assert list(json.loads(sc)['play_windows']) == [meta['play']]


def test_right3d_episode_sidecar(tmp_path):
    run('right3d/gen_episode.py', str(tmp_path))
    meta = json.load(open(tmp_path / 'episode.meta.json'))
    sc = (tmp_path / 'episode.spans.json').read_text()
    assert sc == cli(str(tmp_path / 'episode.meta.json'), 'episode')
    sp = SP.load(json.loads(sc))
    assert set(sp['play_windows']) == set(meta['plays'].values())         # both plays, keyed by play id
    a = meta['plays']['A']
    assert any(w.get('reversed') for w in sp['play_windows'][a]), 'the rewind shot is a reversed window of play A'


def test_episode_keymap_cli(tmp_path):
    meta = {'plays': {'A': 'pa', 'B': 'pb'}, 'dur': 4.0,
            'shots': [{'at': 0.0, 'play': 'A', 'remap': [[0, 0.0], [2, 2.0]]}, {'at': 2.0, 'play': 'B', 'remap': [[0, 1.0], [2, 3.0]]}]}
    p = tmp_path / 'm.json'
    p.write_text(json.dumps(meta))
    assert set(json.loads(cli(str(p), 'episode'))['play_windows']) == {'pa', 'pb'}
    assert set(json.loads(cli(str(p), 'episode', '--keymap', 'A=W', 'B=R'))['play_windows']) == {'W', 'R'}


def test_cli_write_flag(three, tmp_path):
    tgt = tmp_path / 'clip.mp4'
    out = subprocess.run([sys.executable, '-I', SPANS, 'derive', '--props', str(three / 'three.json'), '--format', 'formatreel',
                          '--write', str(tgt)], capture_output=True, text=True, check=True).stdout
    assert (tmp_path / 'clip.spans.json').read_text() == out


def test_client_flow_and_pipeline_sidecars(three, tmp_path):
    import client_flow as CF
    mp4 = tmp_path / 'club_three_whitelabel.mp4'
    props = json.load(open(three / 'three.json'))
    assert CF.write_spans(str(mp4), props) == str(tmp_path / 'club_three_whitelabel.spans.json')
    assert (tmp_path / 'club_three_whitelabel.spans.json').read_text() == cli(str(three / 'three.json'), 'formatreel')
    import stages as S
    ctx = types.SimpleNamespace(out=lambda st, k: str(three / 'three.json'))
    pm = tmp_path / 'E2A_P10_three_v001.mp4'
    assert S.render_spans(ctx, 'three', str(pm)) == str(tmp_path / 'E2A_P10_three_v001.spans.json')
    assert (tmp_path / 'E2A_P10_three_v001.spans.json').read_text() == cli(str(three / 'three.json'), 'formatreel')
    assert S.render_spans(ctx, 'reel', str(tmp_path / 'E2A_P10_reel_v001.mp4')) is None        # pb2v: no FormatReel/Format2 props
