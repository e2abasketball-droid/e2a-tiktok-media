"""BEFORE / NOW is only a comparison while both engines show the same second from the same place: this checks it without a render.

  python3 -m pytest -q tools/tests/test_gev2_before_after.py     (needs the baked plays in /tmp/gev2/anim or $GEV2_ANIM)"""
import pathlib, sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'gev2/pieces'))
import before_after as B  # noqa: E402

K = B.K
pytestmark = pytest.mark.skipif(not all((K.ANIM / f'{p}.anim.json').exists() for p in K.FIVE), reason='no baked bodies: python3 tools/gev2/bodies.py --all')


def line(keys, t, key):
    """camera value between its keys (the easing is the same formula for both engines, so equal keys give equal pictures)"""
    a, b = next((a, b) for a, b in zip(keys, keys[1:] + [dict(keys[-1], at=1e9)]) if t <= b['at'] + 1e-9)
    u = max(0.0, min(1.0, (t - a['at']) / (b['at'] - a['at'])))
    return a['rig'][key] + (b['rig'][key] - a['rig'][key]) * u * u * (3 - 2 * u)


def test_same_second_same_camera():
    E, _, n = B.build()
    assert n == 708 and len(E['shots']) == 12 and [c['after'] for c in E['cuts']] == [0, 2, 4, 6, 8, 10], 'six chapters of 118 frames'
    assert abs(sum(x['duration'] for x in E['shots']) - 6 * B.SWEEP / 30 - n / 30) < 1e-3, 'length of the edit'
    for i, (name, _, look, _) in enumerate(B.CHAPTERS):
        old, new = E['shots'][2 * i], E['shots'][2 * i + 1]
        assert old['anim'] == new['anim'] and old['stillN'] == B.OLD_N and new['style'] == look
        for f in range(B.SWEEP + 1):        # while both are on the screen: frame START + f of the old pictures, frame f of the new shot
            told, tnew = B.along(old['time'], (B.START + f) / 30), B.along(new['time'], f / 30)
            assert abs(told - tnew) < 2e-3, f'{name}: old {told:.4f}, new {tnew:.4f} at frame {f}'
            if name != 'camera':            # the chapter whose subject is another camera
                for k in ('dist', 'pitch', 'yaw', 'fov'):
                    a, b = line(old['camera'], (B.START + f) / 30, k), line([dict(q, at=q['at'] - B.s(B.START)) for q in K.path(name)['camera']], f / 30, k)
                    assert abs(a - b) < 1e-2, f'{name}: {k} {a} {b}'
        if name != 'camera':
            assert [q['rig'] for q in new['camera']] == [q['rig'] for q in K.path(name)['camera']], f'{name}: other camera keys'
        assert all(e['t0'] < e['t1'] for e in new['cam']['essential'])
    words = [x for x in E['layers'] if x['type'] == 'word']
    assert [w['args']['text'] for w in words] == ['Before', 'Now'] * 6 and all(b['t0'] >= a['t1'] - 1e-6 for a, b in zip(words, words[1:])), 'one word at a time'


def test_sheets_have_one_moment_for_both():
    D = K.cells()
    for n_, (_, rows) in K.SHEETS.items():
        assert all(c.partition('@')[0] in D for r in rows for _, c, *_ in r), n_
        for r in rows:
            assert len({round((b[2] - b[0]) / (b[3] - b[1]), 2) for *_, b in r}) == 1, f'{n_}: pictures of a row have different shapes'
