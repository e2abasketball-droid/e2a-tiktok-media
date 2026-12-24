"""E2A Graphics Engine V2 - bodies seen from close (tools/gev2/motion: contacts, life, dunk, lineup): hands stay outside of other players, wrists stay
human, nobody is a statue, the two-hand dunk is possible for the man who does it, ten players stand for a line-up.

    python3 -m pytest -q tools/tests/test_gev2_closeup.py

The play tests read finished files (GEV2_ANIM, default /tmp/gev2/anim, made by tools/gev2/bodies.py); they are skipped without them."""
import pathlib
import copy
import json
import os
import shutil
import subprocess
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'tools', 'gev2', 'motion'), os.path.join(REPO, 'tools', 'gev2'), os.path.join(REPO, 'tools', 'gev2', 'ball'), os.path.join(REPO, 'tools', 'gev2', 'qc')]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))      # tools/: `common` and `states` by their full names, the Lab has them too
import contacts as CT  # noqa: E402
import judge_bodies as JB  # noqa: E402
import life as LF  # noqa: E402
from anim import Anim, Rig, qconj, qmul, qrot  # noqa: E402
from gev2.ball.common import capsules  # noqa: E402
from engine import IX  # noqa: E402
from layers import REST  # noqa: E402
from mx import axang, rotvec, unit  # noqa: E402

ANIM = os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
has = lambda p: os.path.exists(os.path.join(ANIM, p + '.anim.json'))        # noqa: E731
needs = lambda p: pytest.mark.skipif(not has(p), reason='no baked file')    # noqa: E731


def load(p):
    return Anim.load(os.path.join(ANIM, p + '.anim.json'))


def play(p):
    return json.load(open(os.path.join(PLAYS, p + '.json')))


def cut(A, a, b):
    """frames a..b of a file as a file of its own (keeps the tests fast)"""
    B = copy.copy(A)
    B.n, B.duration = b - a, (b - a - 1) / A.fps
    B.players = {}
    for k, p in A.players.items():
        q = copy.copy(p)
        q.q, q.hips, q.feet = p.q[a:b].copy(), p.hips[a:b].copy(), p.feet[a:b].copy()
        q.morph = p.morph[:, a:b].copy() if p.morph is not None and len(p.morph) else p.morph
        B.players[k] = q
    B.ball = copy.copy(A.ball)
    B.ball.pos = A.ball.pos[a:b].copy()
    return B


def depth(A, i, s, j):
    """deepest point of a forearm and hand of player i inside the trunk of player j, per frame"""
    c = {x[0]: x for x in capsules(A, i)}
    t = {x[0]: x for x in capsules(A, j)}['trunk']
    out = np.zeros(len(A.ball.pos))
    for part in ('forearm', 'hand'):
        for u in np.linspace(0, 1, 6):
            p = c[part + s][1] * (1 - u) + c[part + s][2] * u
            out = np.maximum(out, t[3] + c[part + s][3] - CT.seg(p, t[1], t[2])[0])
    return out


def twist(A, w, s):
    p = A.players[w]
    qc = qmul(p.q, np.broadcast_to(qconj(Rig.get(p.rig).R), p.q.shape))
    fd = unit(qrot(qc[:, IX[f'forearm.{s}']], np.broadcast_to(unit(REST[f'forearm.{s}'][0]), (len(qc), 3))))
    r = qmul(qc[:, IX[f'hand.{s}']], qconj(qc[:, IX[f'forearm.{s}']]))
    return (2 * np.degrees(np.arctan2((r[:, :3] * fd).sum(-1), r[:, 3])) + 180) % 360 - 180


# ------------------------------------------------------------------------------------------------ hands out of other bodies

@needs('gev2-iso')
def test_a_hand_inside_a_trunk_comes_out_and_nothing_else_moves():
    A = cut(load('gev2-iso'), 0, 120)
    # O4 walks through the left hand that O2 holds out at the height of his ribs: at frame 60 the hand is in the middle of the trunk of O4
    J, K, p = A.joints('O4'), A.joints('O2'), A.players['O2']
    way = unit(((K['palmL'] - K['pelvis'])[60:61]) * [1, 1, 0])[0]                      # from the body of O2 to his hand
    x = np.clip(1 - np.abs(np.arange(120) - 60) / 45.0, 0, 1)
    x = x * x * (3 - 2 * x)
    A.players['O4'].hips = A.players['O4'].hips + (K['palmL'][60] - 0.5 * (J['pelvis'] + J['neck'])[60]) * [1, 1, 0] + way * (0.04 + 0.66 * (1 - x))[:, None]
    before = depth(A, 'O2', 'L', 'O4').max()
    assert before > 0.10
    legs = p.q[:, IX['thigh.L']].copy()
    trunk = A.players['O4'].q.copy()
    hips = p.hips.copy()
    CT.arms(A)
    assert depth(A, 'O2', 'L', 'O4').max() < 0.045 < before
    assert np.abs(p.q[:, IX['thigh.L']] - legs).max() < 1e-5 and np.array_equal(p.hips, hips)
    assert np.abs(A.players['O4'].q[:, IX['chest']] - trunk[:, IX['chest']]).max() < 1e-5


@needs('gev2-iso')
@pytest.mark.parametrize('off', [0.0, 0.03])
def test_a_man_who_walks_right_through_a_hand_does_not_keep_it_inside(off):
    A = cut(load('gev2-iso'), 0, 120)
    # O4 comes from one side of the left hand of O2 and leaves on the other one: "away from his spine" turns round in the middle, so the
    # pushes of the two halves cancel each other and only a way over, under or in front of him helps
    K, J = A.joints('O2'), A.joints('O4')
    ahead = unit((K['palmL'] - K['pelvis'])[60] * [1, 1, 0])
    x = np.clip((np.arange(120) - 60) / 45.0, -1, 1)
    across = np.cross([0, 0, 1], ahead) * (0.7 * x * (1.5 - 0.5 * x * x))[:, None]
    A.players['O4'].hips = A.players['O4'].hips + (K['palmL'][60] - 0.5 * (J['pelvis'] + J['neck'])) * [1, 1, 0] + across + ahead * off
    before = depth(A, 'O2', 'L', 'O4').max()
    CT.arms(A)
    assert depth(A, 'O2', 'L', 'O4').max() < 0.045 < 0.14 < before


@pytest.mark.parametrize('p', ['gev2-spain', 'gev2-hammer', 'gev2-zone23', 'gev2-iso', 'gev2-rotation', 'gev2-spain-dunk'])
def test_no_arm_goes_through_a_body_in_the_plays(p):
    if not has(p):
        pytest.skip('no baked file')
    assert not [x['text'] for x in JB.through(load(p)) if x['level'] == 'FAIL']


@needs('gev2-iso')
def test_two_shoes_in_the_same_place_stand_beside_each_other_without_sliding():
    A = cut(load('gev2-iso'), 100, 300)
    a, b = A.players['O3'], A.players['O4']
    d = A.joints('O3')['anL'][0] - A.joints('O4')['anR'][0]
    b.hips = b.hips + (d * [1, 1, 0]) + [0.03, 0.02, 0]
    b.feet = b.feet.copy()
    b.feet[..., 3] = 1.0
    b.feet[60:100, 1, 3] = 0.0                     # he lifts this foot once: only then it can go somewhere else
    a.feet = a.feet.copy()
    a.feet[..., 3] = 1.0
    old = {w: A.joints(w) for w in ('O3', 'O4')}
    hips = {w: A.players[w].hips.copy() for w in ('O3', 'O4')}
    moves = CT.feet(A)
    assert moves and all(r['after'] < r['depth'] * 0.6 for r in moves)
    for w in ('O3', 'O4'):
        assert np.array_equal(A.players[w].hips, hips[w])
        new = A.joints(w)
        for k, s in enumerate('LR'):
            d = (new['an' + s] - old[w]['an' + s])[:, :2]
            for f, g in CT.stances(A.players[w].feet[:, k, 3]):
                assert np.ptp(d[f:g], axis=0).max() < 0.003                           # a planted foot is moved as a whole or not at all


def test_a_push_is_as_long_as_needed_and_smooth():
    need = np.zeros(200)
    need[100:103] = 0.08
    e = CT.envelope(need)[:, 0]
    assert (e[100:103] > 0.075).all()
    assert np.abs(np.diff(e)).max() * 60 < 0.7      # m/s
    assert e[:70].max() < 1e-3 and e[135:].max() < 1e-3


# ------------------------------------------------------------------------------------------------ wrists

@needs('gev2-iso')
@pytest.mark.parametrize('roll', [150, -170])
def test_a_twisted_wrist_is_shared_with_the_forearm(roll):
    A = cut(load('gev2-iso'), 0, 120)
    w, s = 'O3', 'L'
    p = A.players[w]
    R = Rig.get(p.rig).R
    qc = qmul(p.q, np.broadcast_to(qconj(R), p.q.shape))
    fd = unit(qrot(qc[:, IX[f'forearm.{s}']], np.broadcast_to(unit(REST[f'forearm.{s}'][0]), (120, 3))))
    # forearm turned one way, hand left where it was: the picture of the defect
    qc[:, IX[f'forearm.{s}']] = qmul(axang(fd, np.radians(np.full(120, float(-roll)))), qc[:, IX[f'forearm.{s}']])
    p.q = qmul(qc, np.broadcast_to(R, qc.shape))
    hand = p.q[:, IX[f'hand.{s}']].copy()
    wrist = A.joints(w)['wrL'].copy()
    assert np.abs(twist(A, w, s)).max() > 70
    CT.wrists(A)
    assert np.abs(twist(A, w, s)).max() < 60
    turned = np.degrees(np.linalg.norm(rotvec(qmul(p.q[:, IX[f'hand.{s}']], qconj(hand))), axis=1))
    assert turned.max() < 2                            # the hand itself was fine and keeps its place and direction
    assert np.abs(A.joints(w)['wrL'] - wrist).max() < 2e-3


@pytest.mark.parametrize('p', ['gev2-spain', 'gev2-hammer', 'gev2-zone23', 'gev2-iso', 'gev2-rotation', 'gev2-spain-dunk'])
def test_no_sweet_wrapper_wrists_in_the_plays(p):
    if not has(p):
        pytest.skip('no baked file')
    A = load(p)
    if not os.path.exists(os.path.join(ANIM, p + '.contacts.report.json')):
        pytest.skip('file made before motion/contacts.py')
    for w in A.players:
        for s in 'LR':
            assert (np.abs(twist(A, w, s)) > 75).sum() <= 3, (w, s)


# ------------------------------------------------------------------------------------------------ life

@needs('gev2-iso')
def test_life_moves_hands_a_little_and_never_the_feet_or_the_ball_hand():
    A, P = load('gev2-iso'), play('gev2-iso')
    B, C = copy.deepcopy(A), copy.deepcopy(A)
    LF.life(B, P)
    LF.life(C, P)
    legs = [i for i, b in enumerate(A.bones) if b.split('.')[0] in ('hips', 'spine', 'thigh', 'shin', 'foot', 'toe')]
    for w in A.players:
        a, b = A.players[w], B.players[w]
        assert np.array_equal(b.q, C.players[w].q)                                    # same frame, same picture
        assert np.array_equal(a.hips, b.hips)
        assert np.abs((a.q[:, legs] * b.q[:, legs]).sum(-1)).min() > 1 - 1e-5
        Ja, Jb = A.joints(w), B.joints(w)
        for k, s in enumerate('LR'):
            d = np.linalg.norm(Ja['wr' + s] - Jb['wr' + s], axis=1)
            assert d.max() < 0.12                                                     # no swinging
            on = np.linalg.norm(Ja['palm' + s] - A.ball.pos, axis=1) < 0.17
            assert d[on].max(initial=0) < 0.004


def test_the_rhythm_has_no_period_and_stays_in_range():
    s = LF.drift(np.random.default_rng(1), 3600, 0.5)
    assert 0.7 < np.abs(s).max() < 1.9
    z = s - s.mean()
    ac = np.correlate(z, z, 'full')[len(z) - 1:] / (z @ z)
    assert ac[60:1800].max() < 0.9


# ------------------------------------------------------------------------------------------------ the finish

@pytest.mark.skipif(shutil.which('node') is None, reason='no node')
@pytest.mark.parametrize('pid,hand', [('gev2-zone23', 'left'), ('gev2-spain', 'right')])
def test_the_outside_hand_finishes(pid, hand, tmp_path):
    r = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '--import', '../tools/lab/ball/json_hook.mjs', 'scripts/gev2-bake-v33.mts',
                        f'tactical/plays/{pid}.json', str(tmp_path / 'x.json'), '2', '--outside-hand'], cwd=os.path.join(REPO, 'template'), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-400:]
    assert f'{hand} hand' in r.stdout


@needs('gev2-spain-dunk')
def test_the_dunk_is_possible_for_this_man():
    A, P = load('gev2-spain-dunk'), play('gev2-spain-dunk')
    e = next(x for x in P['ball'] if x.get('dunk'))
    m, p, J = P['marks'], A.players[e['player']], A.joints(e['player'])
    f = lambda t: int(round(t * 60))              # noqa: E731
    make = f(e['t1'])
    stand = Rig.get(p.rig).head[0][2] * p.sc                                          # pelvis of the same man on straight legs
    top = p.hips[f(m['finish.takeoff']):make + 3, 2].max()
    assert 0.6 < top - stand < 1.0                                                   # a leap of an athlete, not of a superhero
    # both wrists over the iron when the ball goes through, the ball still in both hands
    for s in 'LR':
        assert J['wr' + s][make - 1, 2] > 3.05
    assert A.ball.pos[make - 4, 2] > 3.05 + 0.10 and A.ball.pos[make + 8, 2] < 3.05
    # free flight between take-off and the ring: the pelvis falls back like a body, no lift out of nowhere
    a, b = f(m['finish.takeoff']) + 6, make - 6
    acc = np.gradient(np.gradient(p.hips[a:b, 2])) * 3600
    assert acc[2:-2].max() < 2.0
    # both feet down within a tenth of a second, knees bent
    land = f(m['finish.land'])
    foot = np.minimum(J['toeL'][:, 2], J['heelL'][:, 2]), np.minimum(J['toeR'][:, 2], J['heelR'][:, 2])
    t = [next(i for i in range(make + 10, A.n) if z[i] < 0.03) for z in foot]
    assert abs(t[0] - t[1]) <= 6 and abs(np.mean(t) - land) < 14


# ------------------------------------------------------------------------------------------------ line-up

@pytest.mark.parametrize('p', ['gev2-lineup', 'gev2-lineup-wedge'])
def test_the_line_up_stands_and_breathes(p):
    if not has(p):
        pytest.skip('no baked file')
    A = load(p)
    assert len(A.players) == 10
    H = {w: q.hips for w, q in A.players.items()}
    ids = list(H)
    for x, i in enumerate(ids):
        J = A.joints(i)
        assert np.ptp(H[i][:, :2], axis=0).max() < 0.20                              # the weight goes from one leg to the other, no walk
        assert max(np.ptp(J['an' + s], axis=0).max() for s in 'LR') < 0.015           # both feet stand
        assert np.ptp(J['wrL'], axis=0).max() > 0.004                                 # nobody is a statue
        for j in ids[x + 1:]:
            assert np.linalg.norm(H[i][:, :2] - H[j][:, :2], axis=1).min() > 0.6
    n = min(q.shape[0] for q in H.values())
    same = [abs(np.corrcoef(np.diff(H[i][:n, 0]), np.diff(H[j][:n, 0]))[0, 1]) for x, i in enumerate(ids) for j in ids[x + 1:]]
    assert max(same) < 0.95                                                           # no clones


# ------------------------------------------------------------------------------------------------ take-offs start on the floor

@pytest.mark.parametrize('p', ['gev2-spain', 'gev2-zone23', 'gev2-hammer', 'gev2-iso', 'gev2-rotation'])
def test_a_jump_starts_from_the_floor(p):
    """layup: one foot down until the body rises; jump shot: both feet down together, 0.18 m apart or more, for 0.08 s or longer"""
    if not has(p):
        pytest.skip('no baked file')
    A, P = load(p), play(p)
    for e in P['ball']:
        if e['type'] not in ('shot', 'layup'):
            continue
        w, f0 = e['player'], int(round(e['t0'] * 60))
        J, sup = A.joints(w), A.players[w].feet[:, :, 3] > 0.5
        off = f0 - 1
        while not sup[off].any():                 # last frame with a foot on the floor before the release
            off -= 1
        low = np.stack([np.minimum(J['heel' + s][:, 2], J['toe' + s][:, 2]) for s in 'LR'], 1)
        assert J['pelvis'][off, 2] > J['pelvis'][off - 20:off + 1, 2].min() + 0.05, 'the body rises while a foot still pushes'
        assert low[off - 5:off + 1].min(1).max() < 0.02
        if e['type'] == 'shot':
            both = sup[off - 24:off + 1].all(1)
            assert both.sum() >= 5
            k = np.arange(off - 24, off + 1)[both]
            assert np.linalg.norm((J['anL'] - J['anR'])[k, :2], axis=1).min() > 0.18


@needs('gev2-zone23')
def test_a_chest_pass_into_a_layup_is_caught_at_the_chest():
    """the V3.3 run-up of a left-hand layup sinks to the floor; the catch must not go down with it"""
    A, P = load('gev2-zone23'), play('gev2-zone23')
    e = [x for x in P['ball'] if x['type'] == 'pass'][-1]
    f, J = int(round(e['t1'] * 60)), A.joints(e['to'])
    assert e['style'] == 'chest' and A.ball.pos[f, 2] > J['pelvis'][f, 2] + 0.15
    for s in 'LR':
        z = J['palm' + s][f - 12:f + 12, 2]
        assert z.min() > J['pelvis'][f, 2] + 0.10 and np.ptp(z) < 0.45                  # hands wait for the ball, they do not dive for it


# ------------------------------------------------------------------------------------------------ toes, and two men who jump at one shot
@pytest.mark.parametrize('p', ['gev2-iso', 'gev2-spain-dunk', 'gev2-rotation'])
def test_a_toe_in_the_air_lies_in_line_with_its_shoe(p):
    """seen by three jurors: the sole of a shoe in the air bent up like rubber. The bend goes, and no tip goes through the floor"""
    f = pathlib.Path(ANIM) / f'{p}.m2.anim.json'           # before contacts.py: the toes as the motion library leaves them
    if not f.exists():
        pytest.skip(f'{f} (made by tools/gev2/bodies.py)')
    A = Anim.load(str(f))

    def tips():
        out = {}
        for i, q in A.players.items():
            rig = Rig.get(q.rig)
            H = rig.fk(q.q, q.hips, q.sc)
            for s in 'LR':
                out[i + s] = rig.point(q.q, H, q.sc, f'toe.{s}', rig.restJoints[f'ball{s}'] + np.array([0, -0.09, 0.0]))[:, 2]
        return out

    low, was = tips(), {i: q.q.copy() for i, q in A.players.items()}
    before, after = CT.swing_toes(A)
    assert before > 300 and after < 0.12 * before, (before, after)
    for k, z in tips().items():
        assert (z >= np.minimum(low[k], 0.003) - 2e-3).all(), k
    for i, q in A.players.items():                         # nothing but the toes has moved
        same = [b for b in range(q.q.shape[1]) if b not in (IX['toe.L'], IX['toe.R'])]
        assert np.array_equal(q.q[:, same], was[i][:, same]), i


def test_two_men_do_not_jump_like_one():
    import plan as PL
    jump = lambda d, k='jump': {'kind': k, 'f0': 300, 'dist': d}   # noqa: E731
    react = {'X3': [jump(0.7)], 'X5': [jump(1.4)], 'X4': [jump(1.0, 'closeout')], 'X1': [{'kind': 'jump', 'f0': 90, 'dist': 1.8}]}
    PL.second_later(react)
    assert {k: v[0]['f0'] for k, v in react.items()} == {'X3': 300, 'X5': 308, 'X4': 300, 'X1': 90}
