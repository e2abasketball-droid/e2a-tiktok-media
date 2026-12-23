"""E2A Graphics Engine V2.1: the three plays that were made again (rotation-b, spain-dunk-b, iso-b) say what the basketball asks for, in metres and seconds, next to
the V2 play with the same story. The V2 plays must not change: tools/tests/test_gev2_tactics.py rebuilds them byte by byte.

    python3 -m pytest -q tools/tests/test_gev2_plays21.py"""
import cmath
import json
import math
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'tools', 'gev2', 'tactics')]
import scenario as SC  # noqa: E402
import spacing as SP  # noqa: E402

HOOP = complex(0, 1.575)
NEW = ('gev2-rotation-b', 'gev2-spain-dunk-b', 'gev2-iso-b')
_S = {}


def play(i):
    return json.load(open(os.path.join(REPO, 'template', 'tactical', 'plays', i + '.json')))


def state(i):
    if i not in _S:
        p = play(i)
        _S[i] = (p, SP.State(p), p['marks'])
    return _S[i]


def dist(i, a, b, t):
    _, S, m = state(i)
    k = S.k(m[t] if isinstance(t, str) else t)
    return abs(S.P[a][k] - S.P[b][k])


def nearest(i, o, t):
    return min(dist(i, x, o, t) for x in ('X1', 'X2', 'X3', 'X4', 'X5'))


def walk(i, who, a, b):
    _, S, m = state(i)
    f = lambda t: S.k(m[t] if isinstance(t, str) else t)       # noqa: E731
    return max(abs(z - S.P[who][f(a)]) for z in S.P[who][f(a):f(b) + 1])


@pytest.mark.parametrize('i', NEW)
def test_committed_file_is_the_engine_output_and_passes(i):
    spec = json.load(open(os.path.join(SC.SCEN, i + '.json')))
    p, _ = SC.build(spec)
    assert json.loads(json.dumps(p)) == play(i)
    assert SC.validate(p, spec)['ok']
    assert p['shotClock'] == spec['shotClock'] > next(e['t0'] for e in p['ball'] if e['type'] in ('shot', 'layup'))


def test_rotation_the_last_shot_is_open():
    assert nearest('gev2-rotation-b', 'O3', 'shot.release') >= 2.3 > nearest('gev2-rotation', 'O3', 'shot.release')


def test_rotation_everybody_moves_with_the_drive():
    assert all(walk('gev2-rotation-b', o, 'drive.start', 'kick.catch') > 1.0 for o in ('O1', 'O3', 'O4', 'O5'))
    assert all(walk('gev2-rotation', o, 'drive.start', 'kick.catch') < 0.2 for o in ('O1', 'O3', 'O4', 'O5'))


def test_rotation_the_low_man_comes_earlier_and_stops():
    """he brakes while the ball leaves (1.1 m/s, V2 2.0) and stands on two feet 0.2 s later; the V2 man never stands"""
    v = {}
    for i in ('gev2-rotation', 'gev2-rotation-b'):
        _, S, m = state(i)
        k = S.k(m['kick.release'])
        v[i] = (m['help.set'], abs(S.V['X4'][k]), min(abs(q) for q in S.V['X4'][k:k + 15]))
    old, new = v['gev2-rotation'], v['gev2-rotation-b']
    assert new[0] < old[0] - 0.15 and new[1] < 1.3 < old[1] and new[2] < 0.1 < 0.9 < old[2]
    assert 0.9 < dist('gev2-rotation-b', 'X4', 'O2', 'kick.release') < 1.5


def test_rotation_drives_with_the_outside_hand():
    p, _, m = state('gev2-rotation-b')
    h = next(e for e in p['ball'] if e['type'] == 'hold' and e.get('dribble'))
    assert h['hand'] == 1 and len(h['cross']) == 1 and abs(h['cross'][0] - m['drive.start']) < 0.1


def test_rotation_shooters_stand_behind_the_line():
    _, S, m = state('gev2-rotation-b')
    a, b = S.P['O3'][S.k(m['shot.release'])], S.P['O4'][S.k(m['kick.catch'])]
    assert abs(a - HOOP) > 6.75 + 0.4 and abs(b.real) > 6.60 + 0.4         # hips; the feet of the solved body are 0.41 m behind the line


def test_spain_the_roller_is_free():
    for t in ('lob.catch', 'finish.takeoff'):
        assert 1.5 <= dist('gev2-spain-dunk-b', 'X5', 'O5', t) <= 2.6
    assert dist('gev2-spain-dunk', 'X5', 'O5', 'finish.takeoff') < 1.0


def test_spain_screens():
    p, S, m = state('gev2-spain-dunk-b')
    r = {s['id']: s for s in SC.S.check(p)} if 'id' in SC.S.check(p)[0] else {('pnr' if s['on'] == 'X1' else 'back'): s for s in SC.S.check(p)}
    assert all(s['verdict'] == 'LEGAL' for s in r.values()) and r['back']['set_for'] >= 0.2
    k = S.k(m['pnr.set'])
    x, o = S.P['X1'][k], S.P['O5'][k]
    a = abs(math.degrees(cmath.phase((o - x) / (HOOP - x))))
    assert 30 <= 90 - a <= 46                                             # degrees behind the shoulder line of the defender (V2: 6)


def test_spain_first_second_is_alive():
    assert walk('gev2-spain-dunk-b', 'O1', 0.0, 1.2) > 0.4 and walk('gev2-spain-dunk-b', 'X1', 0.0, 1.5) > 0.5


def test_spain_ends_with_a_two_hand_dunk():
    e = next(e for e in state('gev2-spain-dunk-b')[0]['ball'] if e['type'] == 'layup')
    assert e['dunk'] is True and e['hands'] == 2


def test_iso_has_a_size_up_two_changes_and_room_to_shoot():
    p, _, m = state('gev2-iso-b')
    h = next(e for e in p['ball'] if e['type'] == 'hold' and e.get('dribble'))
    assert len(h['cross']) == 2 and m['size.end'] < m['drive.start'] < m['drive.cross']
    assert nearest('gev2-iso-b', 'O2', 'shot.release') > 1.1 > 0.9 > nearest('gev2-iso', 'O2', 'shot.release')


def test_a_defender_answers_with_human_delay():
    for i in NEW:
        assert all(0.1 <= r['delay'] <= 0.6 for r in state(i)[0]['gev2']['reactions']), i
