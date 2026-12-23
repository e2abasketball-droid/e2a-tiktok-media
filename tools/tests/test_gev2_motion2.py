"""E2A Graphics Engine V2.1, second round of the bodies: a screen that is seen (nobody shows the screener his back, the man on the ball goes over the top), a dunk
that passes over the iron on every frame phase, defenders with their hands in front of them, five men with five habits.

    python3 -m pytest -q tools/tests/test_gev2_motion2.py

The tests on plays read finished files of V2.1 (GEV2_ANIM, made by tools/gev2/bodies.py); without GEV2_ANIM they are skipped."""
import json
import os
import sys
from types import SimpleNamespace as NS

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'tools', 'gev2', 'motion'), os.path.join(REPO, 'tools', 'gev2')]
import behave as BH  # noqa: E402
import dunk as DK  # noqa: E402
import guard as GD  # noqa: E402
import query as QU  # noqa: E402
from anim import BONES, Anim, Rig  # noqa: E402
from behaviour import judge  # noqa: E402
from engine import IX  # noqa: E402
from mx import qconj, qmul, qz, wrap, yaw_of  # noqa: E402

FPS = 60
ANIM = os.environ.get('GEV2_ANIM', '')
RING, BALL = 3.05, 0.121


def has(p):
    return pytest.mark.skipif(not (ANIM and os.path.exists(os.path.join(ANIM, p + '.anim.json'))), reason='needs GEV2_ANIM with finished files of ' + p)


def load(p):
    with open(os.path.join(REPO, 'template', 'tactical', 'plays', p + '.json')) as f:
        return json.load(f), Anim.load(os.path.join(ANIM, p + '.anim.json'))


def test_the_ball_of_a_dunk_is_over_the_iron_wherever_the_frames_fall():
    t0 = -0.055                                                                          # the event of the play: this long before the make
    for phase in np.linspace(0, 1, 25):
        t = np.arange(t0 + phase / FPS, 0.03, 1 / FPS)                                   # the first frame that the judge of the ball counts
        rho, z = DK.keys(t, DK.OVER).T
        assert z.max() >= RING + BALL + 0.005, (round(phase, 2), z.max())
        f = int(np.argmax(z < RING))
        assert z[f] < RING and rho[f] < 0.08, (phase, rho[f])                            # and down through the middle


def stand(n):
    qc = np.repeat(qz(np.zeros(n))[:, None], len(BONES), 1)                              # the pose of the rig: he looks along yaw_of(identity)
    return qc, np.tile([0.0, 0.0, 1.05], (n, 1)), float(yaw_of(qc[:1, 0])[0])


@pytest.mark.parametrize('side,most', [(90, 115), (-90, 115), (130, 165), (15, 70)])
def test_nobody_shows_his_back_to_a_screener_beside_him(side, most):
    n, c = 140, 60
    qc, hips, y = stand(n)
    root = hips[:, :2]
    a = y + np.radians(side)
    scr = root + 0.62 * np.array([np.cos(a), np.sin(a)])
    q2, _ = BH.screen_trunk(qc, hips, 1.0, root, scr, c)
    to = np.degrees(np.abs(wrap(a - yaw_of(q2[:, IX['chest']]))))[c + 6:c + 16].max()         # angle between his chest and the screener while he is held
    assert (30 if side == 15 else 0) < to < most, to                                         # hit in front he turns side-on; before: 137 and 177 degrees = his back


def over(side, on=1.0, team='X'):
    n, c = 200, 90
    root = np.zeros((n, 2))
    a = np.radians(side)
    q = NS(hits=[('O5', c)], root=root, guard=NS(team=team, on=np.full(n, on)))
    y = QU.over_the_top(np.zeros(n), q, {'O5': root + 0.7 * np.array([np.cos(a), np.sin(a)])}, n)
    return np.degrees(y), c


@pytest.mark.parametrize('side', [80, 110, -95, -130])
def test_the_man_on_the_ball_opens_his_hips_to_the_screener(side):
    y, c = over(side)
    assert np.all(np.abs(side - y[c:c + QU.SCREENED]) < QU.SIDE + 6), y[c:c + QU.SCREENED]
    assert abs(y[0]) < 1e-6 and abs(y[-1]) < 1e-6 and np.abs(np.diff(y)).max() * FPS < 260        # he turns, he does not snap


def test_the_label_of_a_clip_with_a_held_ball_is_still_the_label_of_the_library():
    import library
    assert QU.HOLD == library.HOLD and QU.SCREENED != library.HOLD                          # the search for clips asks its cost tables with this label


def test_who_is_hit_from_behind_or_far_from_the_ball_does_not_open():
    for k in (dict(side=170), dict(side=100, on=0.0), dict(side=100, team='O'), dict(side=40)):
        assert np.abs(over(**k)[0]).max() < 1e-6, k


def test_an_elbow_hangs_under_the_hand_wherever_it_starts():
    n = 40
    S, H, d, down = np.zeros((n, 3)), np.tile([0.42, 0.0, 0.0], (n, 1)), np.tile([1.0, 0.0, 0.0], (n, 1)), np.tile([0.0, 0.0, -1.0], (n, 1))
    for a in np.radians(np.arange(-180, 180, 20)):                                         # his own side, all the way round the arm
        E = np.tile([0.21, 0.2 * np.sin(a), 0.2 * np.cos(a)], (n, 1))
        p = BH.elbow_side(S, E, H, d, down, np.full(n, 0.69))                              # the weight of a defender's hand; as a blend of angles up to 112 degrees off
        assert np.degrees(np.arccos(np.clip(-p[:, 2], -1, 1))).max() < 30, np.degrees(a)
        own = BH.elbow_side(S, E, H, d, down, np.zeros(n))
        assert np.abs(own - E * [0, 1, 1] / 0.2).max() < 1e-6                               # without a weight it stays where it is


def test_five_men_have_five_habits():
    H = [GD.Habit(f'X{i}', 'X') for i in range(1, 6)]
    assert H[0].hip < H[2].hip < H[4].hip and H[0].wide < H[4].wide and H[0].step < H[4].step and H[0].lean > H[4].lean      # guards low and quick, big men high and wide
    assert max(abs(h.hip) for h in H) < 0.04 and all(8 <= h.step <= 12 for h in H)
    assert len({tuple(h.hands) for h in H}) == 5
    for i in range(1, 6):
        a, b = GD.Habit(f'O{i}', 'O'), GD.Habit(f'O{i}', 'O')
        assert (a.hip, a.lean, a.wide, a.step) == (b.hip, b.lean, b.wide, b.step)          # the same in every take
        assert a.hip != H[i - 1].hip                                                       # and not the twin of his opponent


def wings(play, A):
    """per defender: share of the time before the shot in which an arm, seen from the front, is one line out to the side"""
    n, J = A.n, {k: A.joints(k) for k in A.players}
    G = GD.read(play, {k: J[k]['pelvis'][:, :2] for k in A.players}, A.ball.pos, n)
    end = min([int(round(e['t0'] * FPS)) for e in play['ball'] if e['type'] in ('shot', 'layup')] + [n])
    out = {}
    for k, p in A.players.items():
        if G[k].team != 'X':
            continue
        R = Rig.get(p.rig)
        y = yaw_of(qmul(p.q, np.broadcast_to(qconj(R.R), p.q.shape))[:, R.index['chest']])
        lf, w = np.stack([-np.sin(y), np.cos(y)], 1), (np.arange(n) < end) & (G[k].speed < 3.0)
        bad = np.zeros(n, bool)
        for s, sg in (('L', 1), ('R', -1)):
            S, E, H = J[k]['sh' + s], J[k]['el' + s], J[k]['wr' + s]
            u, v, o = (np.stack([(x[:, :2] * lf).sum(1) * sg, x[:, 2]], 1) for x in (S - E, H - E, H - S))
            a = np.degrees(np.arccos(np.clip((u * v).sum(1) / np.linalg.norm(u, axis=1) / np.linalg.norm(v, axis=1), -1, 1)))
            bad |= (a > 140) & (o[:, 0] > 0.26) & (np.abs(o[:, 1]) < 0.40)
        out[k] = float(bad[w].mean())
    return out


@pytest.mark.parametrize('p', [pytest.param(x, marks=has(x)) for x in ('gev2-rotation-b', 'gev2-iso-b', 'gev2-spain-dunk-b')])
def test_no_defender_has_wings(p):
    w = wings(*load(p))
    assert np.mean(list(w.values())) < 0.08 and max(w.values()) < 0.20, w                   # first round of V2.1: 0.15 and 0.26, one man 0.34


@pytest.mark.parametrize('p', [pytest.param(x, marks=has(x)) for x in ('gev2-spain-dunk-b',)])
def test_a_screen_is_seen_and_nobody_is_inside_anybody(p):
    play, A = load(p)
    r = judge(A, play)
    assert r['overlap_frames'] == 0, r['overlap']                                            # first round: 14 frames, 6.3 cm
    assert len(r['screens']) == 2
    for s in r['screens']:
        assert -0.03 < s['trunk_gap'] < 0.015 and s['touch_s'] >= 0.20 and s['body_s'] >= 0.40, s


@pytest.mark.parametrize('p', [pytest.param(x, marks=has(x)) for x in ('gev2-spain-dunk-b', 'gev2-rotation-b', 'gev2-iso-b')])
def test_no_elbow_goes_round_the_arm(p):
    _, A = load(p)
    for k, x in A.players.items():
        for s in 'LR':
            q = x.q[:, Rig.get(x.rig).index[f'upperarm.{s}']]
            v = 2 * np.degrees(np.arccos(np.clip(np.abs((q[1:] * q[:-1]).sum(-1)), 0, 1))) * FPS
            assert v.max() < 4000, (k, s, round(int(v.argmax()) / FPS, 2), v.max())          # an arm that gave way: 10238 in one frame
