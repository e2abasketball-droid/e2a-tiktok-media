"""E2A Graphics Engine V2.1, third round of the bodies: nobody hangs in the air unless he jumps, a walk has no flight, a jump to a lob is as long as its height, no leg
whips through its swing, a one-hand dribble stays outside the feet.

    python3 -m pytest -q tools/tests/test_gev2_motion3.py

The tests on plays read finished files of V2.1 (GEV2_ANIM, made by tools/gev2/bodies.py); without GEV2_ANIM they are skipped."""
import json
import os
import sys
from types import SimpleNamespace as NS

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'tools', 'gev2', 'motion'), os.path.join(REPO, 'tools', 'gev2'), os.path.join(REPO, 'tools')]
import behave as BH  # noqa: E402
import behaviour as BV  # noqa: E402
import ground as GR  # noqa: E402
from anim import Anim  # noqa: E402
from gev2.ball import dribble as DR  # noqa: E402
from mx import qconj, qmul, rotvec  # noqa: E402

FPS = 60
ANIM = os.environ.get('GEV2_ANIM', '')


def has(p):
    return pytest.mark.skipif(not (ANIM and os.path.exists(os.path.join(ANIM, p + '.anim.json'))), reason='needs GEV2_ANIM with finished files of ' + p)


def load(p):
    with open(os.path.join(REPO, 'template', 'tactical', 'plays', p + '.json')) as f:
        return json.load(f), Anim.load(os.path.join(ANIM, p + '.anim.json'))


def man(z, speed=0.0):
    """joints of a man whose two feet are z (n,) above the floor"""
    n = len(z)
    foot = np.stack([np.zeros(n), np.zeros(n), z], 1)
    way = np.stack([speed * np.arange(n) / FPS, np.zeros(n), np.full(n, 1.0)], 1)
    return {**{k + s: foot for k in ('toe', 'heel') for s in 'LR'}, 'pelvis': way}


def jump(seconds, height, n=180, a=60):
    """feet of a man who leaves the floor in frame a, for so long and so high"""
    t = (np.arange(n) - a) / FPS / seconds
    return np.where((t > 0) & (t < 1), 4 * height * t * (1 - t), 0.0)


def test_a_real_jump_is_good():
    for h in (0.25, 0.44, 0.70):                                                         # as long as gravity makes it
        x = BV.airs(man(jump(2 * np.sqrt(2 * h / 9.81), h)))
        assert len(x) == 1 and not x[0]['bad'], x


def test_a_man_who_floats_is_reported():
    x = BV.airs(man(jump(0.96, 0.44)))                                                    # the roller of gev2-spain-dunk-b before this round: 0.96 s for 44 cm
    assert [y['bad'] for y in x] == ['floats'] and x[0]['most'] < 0.70, x
    assert not BV.airs(man(jump(1.12, 0.86)), hang=[(1.4, 1.75)])[0]['bad']               # the time on the ring is not flight


def test_a_walk_with_a_flight_is_reported():
    hop = jump(0.13, 0.07)
    assert [y['bad'] for y in BV.airs(man(hop, 1.2))] == ['hops']                         # a walk
    assert [y['bad'] for y in BV.airs(man(hop, 0.0))] == ['hops']                         # on the spot
    assert [y['bad'] for y in BV.airs(man(hop, 4.0))] == ['']                             # a run has it


def test_the_jump_to_a_lob_is_as_long_as_it_is_high():
    n, f1, land = 400, 272, 282
    qc, con = np.tile([0.0, 0, 0, 1.0], (n, 27, 1)), np.ones((n, 2, 2), bool)
    hips = np.tile([0.0, 0.0, 1.0], (n, 1))
    hips[250:270, 2] += 0.12                                                              # the captured body hops here on its own
    to, end = BH.lob_flight(f1, n, land)
    _, h, c = BH.tall(qc, hips, con, 1.0, f1, land)
    z = h[:, 2]
    assert end == land and not c[to:land].any() and c[to - 1].any()
    rise = z[to:land + 1].max() - z[to]
    assert (land - to) / FPS <= 1.15 * 2 * np.sqrt(2 * rise / 9.81)
    a = np.diff(z[to + 3:land - 3], 2) * FPS**2
    assert np.abs(a + 9.81).max() < 1.0, (a.min(), a.max())                               # free fall, nothing holds him up
    assert z[to - 9] < 1.0 - 0.02                                                         # he goes down before he goes up


def steps(n, spans):
    sup, feet = np.zeros((n, 2), bool), np.zeros((n, 2, 4))
    for i, a, b, x in spans:
        sup[a:b, i], feet[a:b, i, 0] = True, x
        feet[a:b, i, 3] = 1
    return sup, feet


def test_a_walk_has_a_moment_with_both_feet_down():
    sup, feet = steps(120, [(0, 0, 40, 0.0), (1, 0, 20, -0.4), (1, 48, 90, 0.4), (0, 70, 120, 0.8)])      # nobody is down in 40 to 48
    for plan in GR.bridges(sup, feet, 40, 48, 0):
        s = sup.copy()
        for i, a, b, on in plan:
            s[a:b, i] = on
        assert s[36:52].any(1).all() and s[36:56].all(1).sum() >= GR.BOTH - 1, plan


def test_a_foot_that_comes_down_where_it_left_stays():
    sup, feet = steps(120, [(0, 0, 40, 0.0), (0, 46, 120, 0.02), (1, 0, 20, 0.3), (1, 90, 120, 0.9)])
    assert [(0, 40, 46, True)] in GR.bridges(sup, feet, 40, 46, 0)


def test_only_a_runner_flies():
    assert GR.flight(1.0) == 0 and GR.flight(1.79) == 0
    assert 6 <= GR.flight(4.5) <= 12


def test_a_one_hand_dribble_between_the_feet_is_seen():
    n, z = 60, np.zeros(60)
    pt = lambda x, y: np.stack([z + x, z + y, z], 1)                                      # noqa: E731   x = forward, y = left
    feet = {'L': (pt(0.2, 0.36), pt(0.44, 0.36)), 'R': (pt(-0.58, -0.02), pt(-0.40, -0.02))}
    frame = (pt(1, 0), pt(0, -1))
    b = lambda x, y, kind='dribble', s1='L': NS(kind=kind, s0='L', s1=s1, tf=0.5, F=np.array([x, y, 0.12]))      # noqa: E731
    assert DR.between(b(0.24, 0.07), feet, frame, FPS) > 0.05                             # gev2-rotation-b before this round
    assert DR.between(b(0.24, 0.55), feet, frame, FPS) == 0                               # beside the foot of the hand
    assert DR.between(b(0.62, 0.20), feet, frame, FPS) == 0                               # in front of both
    assert DR.between(b(0.24, 0.07, 'crossover', 'R'), feet, frame, FPS) == 0             # a change of hands may do that


PLAYS = ['gev2-spain-dunk-b', 'gev2-rotation-b', 'gev2-iso-b', 'gev2-lab-ball']


@pytest.mark.parametrize('p', [pytest.param(p, marks=has(p)) for p in PLAYS])
def test_nobody_floats(p):
    play, A = load(p)
    hang = [(x['t'], x['t1']) for x in A.extra['ball'].get('events', []) if x['k'] == 'hang']
    bad = [(k, x['t']) for k in A.players for x in BV.airs(A.joints(k), hang) if x['bad'] == 'floats']
    assert not bad, bad


@has('gev2-spain-dunk-b')
def test_the_roller_runs_to_the_lob():
    """run, run, plant, jump, catch, land: three contacts between the screen and the lob, the last one leaves the floor 0.2 to 0.5 s before the catch"""
    play, A = load('gev2-spain-dunk-b')
    catch = next(e['t1'] for e in play['ball'] if e.get('lob'))
    up = [x for x in BV.airs(A.joints('O5')) if x['t'][0] < catch < x['t'][1]]
    assert len(up) == 1 and 0.2 < catch - up[0]['t'][0] < 0.5 and up[0]['seconds'] < 0.55, up
    f = A.players['O5'].feet[:, :, 3] > 0.5
    lands = [(i, t) for i in (0, 1) for t in range(int(3.4 * FPS), int(catch * FPS)) if f[t, i] and not f[t - 1, i]]
    assert len(lands) >= 3 and len({i for i, _ in lands}) == 2, lands


@has('gev2-lab-ball')
def test_the_first_second_of_the_lab_film_stands_on_the_floor():
    play, A = load('gev2-lab-ball')
    off = [x['t'] for x in BV.airs(A.joints('O1')) if x['t'][0] < 4.8]
    assert sum(b - a for a, b in off) < 0.10, off


@has('gev2-rotation-b')
def test_the_dribble_of_the_drive_is_beside_the_body():
    play, A = load('gev2-rotation-b')
    J, X = A.joints('O2'), A.ball.pos
    for t in np.arange(2.1, 2.35, 0.02):
        k = int(round(t * FPS))
        side = (J['hipL'][k] - J['hipR'][k])[:2]
        assert abs((X[k] - J['pelvis'][k])[:2] @ side / np.linalg.norm(side)) > 0.20, t


@pytest.mark.parametrize('p', [pytest.param(p, marks=has(p)) for p in PLAYS])
def test_no_leg_whips(p):
    _, A = load(p)
    from engine import IX
    for k, q in A.players.items():
        w = np.degrees(np.linalg.norm(rotvec(qmul(q.q[1:], qconj(q.q[:-1]))), axis=-1)) * FPS
        for b in ('thigh', 'shin'):
            for s in 'LR':
                x = w[:, IX[f'{b}.{s}']]
                assert x.max() < 1700, (k, b + s, round(float(x.argmax() + 1) / FPS, 2), int(x.max()))
