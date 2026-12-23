"""BEFORE / NOW is only a comparison while both engines show the same second from the same place: this checks it without a render.

  python3 -m pytest -q tools/tests/test_gev2_before_after.py     (needs the baked plays in /tmp/gev2/anim or $GEV2_ANIM)"""
import json, pathlib, sys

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
    k_ = len(B.CHAPTERS)
    assert n == 118 * k_ and n / 30 <= 32 and len(E['shots']) == 2 * k_ and [c['after'] for c in E['cuts']] == list(range(0, 2 * k_, 2)), 'every chapter has 118 frames, 32 s at most'
    assert {'players', 'iso-close', 'court', 'materials', 'light', 'camera', 'read'} <= {c[0] for c in B.CHAPTERS}
    assert abs(sum(x['duration'] for x in E['shots']) - k_ * B.SWEEP / 30 - n / 30) < 1e-3, 'length of the edit'
    for i, (name, _, look, _) in enumerate(B.CHAPTERS):
        old, new = E['shots'][2 * i], E['shots'][2 * i + 1]
        assert old['anim'] == new['anim'] and old['stillN'] == B.OLD_N and new['style'] == look
        assert look != 'signatureV2' or name == 'materials' or new['overrides']['kits'] == B.OLD_KITS, f'{name}: the teams change colour in the sweep'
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
    assert [w['args']['text'] for w in words] == ['Before', 'Now'] * k_ and all(b['t0'] >= a['t1'] - 1e-6 for a, b in zip(words, words[1:])), 'one word at a time'


def test_sheets_have_one_moment_for_both():
    D = K.cells()
    for n_, (_, rows) in K.SHEETS.items():
        assert all(c.partition('@')[0] in D for r in rows for _, c, *_ in r), n_
        for r in rows:
            assert len({round((b[2] - b[0]) / (b[3] - b[1]), 2) for *_, b in r}) == 1, f'{n_}: pictures of a row have different shapes'


def test_court_is_empty_and_the_logo_stays_off_the_old_basket():
    E, _, _ = B.build()
    names = [c[0] for c in B.CHAPTERS]
    new = E['shots'][2 * names.index('court') + 1]
    assert all(new['players'][k]['hide'] for k in new['play']['tracks']), 'nobody on the court'
    mark = [(x['t0'], x['t1']) for x in E['layers'] if x['type'] == 'mark']
    for c in B.CORNER:                    # while the old picture of these chapters stands alone, the corner is free
        a = names.index(c) * B.BAR2 / 30
        assert not any(t0 < a + (B.START - 1) / 30 and t1 > a + 1e-3 for t0, t1 in mark), c


def test_music_has_no_hole_and_its_climax_is_the_camera():
    E, _, n = B.build()
    a, b = E['audio']
    assert a['at'] == 0 and abs(a['at'] + a['dur'] - b['at']) < 0.05, 'the two parts of the track overlap by a few milliseconds'
    beat = 60 / 122
    assert abs(((a['from'] + a['dur']) - b['from']) / beat - 16) < 0.05, 'the join is on the same beat of the bar'
    c = [q[0] for q in B.CHAPTERS].index('camera')
    turn = (c * B.BAR2 + B.START + B.SWEEP // 2) / 30
    assert abs(b['from'] + turn - b['at'] - 17.73) < 0.03, 'the strongest beat falls on the change'


def test_old_pictures_of_another_version_of_the_play_are_noticed(tmp_path, monkeypatch):
    """pictures of a play that has moved since would show another moment than the new engine beside them"""
    monkeypatch.setattr(K, 'SEQ', tmp_path)
    assert not K.stale('spain-wide'), 'no pictures yet: nothing to throw away'
    (tmp_path / 'old-spain-wide').mkdir()
    spec = json.loads(json.dumps(K.new_spec(K.old_part('spain-wide'))))
    keep = lambda d: (tmp_path / 'old-spain-wide/new.json').write_text(json.dumps(d))      # noqa: E731
    keep({**spec, 'play': {**spec['play'], 'room': 'x'}})
    assert not K.stale('spain-wide'), 'a flag for the new bodies changes no old picture'
    keep({**spec, 'time': [[0, 2.0], [2, 3.7]]})
    assert K.stale('spain-wide')
    keep({**spec, 'play': {**spec['play'], 'duration': 9.9}})
    assert K.stale('spain-wide')
