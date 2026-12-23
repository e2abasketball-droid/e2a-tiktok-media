"""The showcase film and its media day line-up without a render: heads arrive in the lens on the beat, words change on the cut, one pose in eight worlds.

  python3 -m pytest -q tools/tests/test_gev2_showcase.py      (needs the baked plays, line-ups included, in /tmp/gev2/anim or $GEV2_ANIM)"""
import json, math, pathlib, subprocess, sys

import numpy as np
import pytest

R = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'tools/gev2/pieces'))
from beatfilm import ANIM, Stage  # noqa: E402
from anim import Rig, qconj, qrot  # noqa: E402

NEED = ['gev2-lineup-five', 'gev2-lineup-wedge', 'gev2-iso', 'gev2-hammer', 'gev2-rotation', 'gev2-zone23', 'gev2-spain']
pytestmark = pytest.mark.skipif(not all((ANIM / f'{p}.anim.json').exists() for p in NEED), reason='no baked bodies: tools/gev2/bodies.py --all, tools/gev2/motion/lineup.py')
FIVE = ['O1', 'O2', 'O3', 'O4', 'O5']


@pytest.fixture(scope='module')
def film(tmp_path_factory):
    f = tmp_path_factory.mktemp('show') / 'edit.json'
    subprocess.run([sys.executable, str(R / 'tools/gev2/pieces/showcase.py'), str(f)], check=True, stdout=subprocess.DEVNULL)
    E = json.loads(f.read_text())
    t, start = 0.0, {}
    for i, s in enumerate(E['shots']):
        start[s['id']] = t
        t += s['duration'] - sum(c['frames'] for c in E['cuts'] if c['after'] == i) / 30
    return E, start, t


def off_lens(S, who, sec):
    """degrees between his face and his own portrait camera"""
    m = S.play['gev2']['media']
    P = S.A.players[who]
    G, f = Rig.get(P.rig), int(round(sec * S.A.fps))
    h = G.index['head']
    face = qrot(P.q[f, h], qrot(qconj(G.R[h]), np.array([0.0, -1.0, 0.0])))          # at rest the face looks to -y
    head, yaw = S.at(S.joints(who)['head'], np.array([sec]))[0], np.radians(m['yaw'][who])
    x, y = S.points([f'{who}:pelvis'], [4.8])[0].mean(0)[:2]
    lens = np.array([x - m['dist'] * np.sin(yaw), y + m['dist'] * np.cos(yaw), m['height']]) - head
    return np.degrees(np.arccos(face @ lens / np.linalg.norm(lens)))


def test_heads_turn_into_the_lens_within_one_beat():
    S = Stage.get('gev2-lineup-five')
    p, beat = S.play['marks']['portrait'] + 0.1, 60 / 126          # the film enters here
    for who in FIVE:
        assert off_lens(S, who, p) > 20, f'{who} looks into the lens before his picture begins'
        assert off_lens(S, who, p + beat) < 12, f'{who}: {off_lens(S, who, p + beat):.0f} deg away'


def test_media_day_group_goes_by_height_and_nobody_stands_in_another():
    S = Stage.get('gev2-lineup-five')
    J = {k: S.joints(k) for k in FIVE}
    top = [float(np.median(J[k]['top'][60:180, 2])) for k in FIVE]
    assert all(b > a + 0.02 for a, b in zip(top, top[1:])), top
    x = [float(np.median(J[k]['pelvis'][60:180, 0])) for k in FIVE]
    assert all(a > b + 0.4 for a, b in zip(x, x[1:])), 'from the left of the picture to the right'
    for a, b in zip(FIVE, FIVE[1:]):
        d = min(float(np.linalg.norm(J[a][p][60:180, :2] - J[b][q][60:180, :2], axis=1).min()) for p in ('shL', 'shR') for q in ('shL', 'shR'))
        assert d > 0.12, f'{a} {b}: shoulders {d:.2f} m apart'


def test_words_of_a_portrait_change_on_its_cut(film):
    E, start, _ = film
    L = next(x for x in E['layers'] if x['type'] == 'lineup' and len(x['args']['items']) == 5)
    for i, q in enumerate(L['args']['items']):
        first = math.ceil((L['t0'] + q['at']) * 30 - 1e-3) - round(start[f'five{i + 1}'] * 30)          # first frame with his words, counted from the first frame of his picture
        assert q['id'] == FIVE[i] and first in (0, 1), f'{first} frames after the cut'
    for i, who in enumerate(FIVE):
        s = E['shots'][[x['id'] for x in E['shots']].index(f'five{i + 1}')]
        assert all(s['players'][k]['hide'] for k in FIVE if k != who) and who not in s['players'], 'one body per portrait'


def test_eight_worlds_show_the_same_step(film):
    E, start, _ = film
    W = [s for s in E['shots'] if s['id'].startswith('world')]
    assert len(W) == 8 and len({s['style'] for s in W}) == 8
    for s in W:
        assert s['duration'] >= 0.45
        assert abs(s['time'][0][1] - W[0]['time'][0][1]) < 0.01 and abs(s['time'][-1][1] - W[0]['time'][-1][1]) < 0.01, 'the same instants of the play'
        for a, b in ((0, 0), (-1, -1)):
            p, q = s['camera'][a]['rig'], W[0]['camera'][b]['rig']
            assert np.linalg.norm(np.subtract(p['target'], q['target'])) < 0.01 and abs(p['dist'] - q['dist']) < 0.02 and abs(p['yaw'] - q['yaw']) < 0.5, 'the same camera, not even the size may jump'


def test_the_name_stays_at_the_end(film):
    E, start, end = film
    c = next(x for x in E['layers'] if x['type'] == 'closing')
    assert end - c['t0'] > 2.4 and c.get('t1', 1e9) > end - 1e-6
