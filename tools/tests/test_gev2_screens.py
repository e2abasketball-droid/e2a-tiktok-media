"""E2A Graphics Engine V2 - contact at the screens and the lob (tools/gev2/motion: touch, screening, behaviour, behave.tall): the skins of the two bodies
meet, the judge sees air and overlaps, the screener stands still, the lob is thrown over the defender and caught in the air.

    python3 -m pytest -q tools/tests/test_gev2_screens.py

The play tests read finished files (GEV2_ANIM, default /tmp/gev2/anim, made by tools/gev2/bodies.py); they are skipped without them or with bodies
that were made before the contact existed."""
import copy
import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'tools', 'gev2', 'motion'), os.path.join(REPO, 'tools', 'gev2')]
import behave as BH  # noqa: E402
import behaviour as BE  # noqa: E402
import engine as EN  # noqa: E402
import touch as TC  # noqa: E402
from anim import Anim  # noqa: E402
from mx import qz  # noqa: E402

ANIM = os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
SCREENS = [('gev2-spain', 'O5', 'X1'), ('gev2-spain', 'O2', 'X5'), ('gev2-spain-dunk', 'O5', 'X1'), ('gev2-spain-dunk', 'O2', 'X5'), ('gev2-hammer', 'O4', 'X2')]
_cache = {}


def load(p):
    if p not in _cache:
        f = os.path.join(ANIM, p + '.bodies.json')
        if not os.path.exists(f):
            pytest.skip('no baked file')
        with open(f) as h:
            if not any('trunk_gap' in s for s in json.load(h)['final']['behaviour']['screens']):
                pytest.skip('bodies from before the contact')
        with open(os.path.join(PLAYS, p + '.json')) as h:
            _cache[p] = (Anim.load(os.path.join(ANIM, p + '.anim.json')), json.load(h))
    return _cache[p]


def test_the_distance_of_two_skins_is_the_smallest_of_all_points():
    """`signed` asks only the points near the other body: the answer is that of asking every point, apart, touching and one inside the other"""
    rng = np.random.default_rng(3)
    u, v = (x / np.linalg.norm(x, axis=1, keepdims=True) for x in (rng.normal(size=(1500, 3)), rng.normal(size=(1200, 3))))
    va, vb = u * [0.20, 0.13, 0.35], v * [0.18, 0.12, 0.40]
    na, nb = u.copy(), v.copy()
    na[u[:, 2] > 0.8] = 0                                                       # the edge of the patch has no normal
    for gap in (-0.10, -0.02, 0.0, 0.01, 0.15, 0.60, 3.0):
        b = vb + [0.0, 0.25 + gap, 0.1]
        d = np.linalg.norm(va[:, None] - b[None], axis=-1)
        i = np.argsort(d, axis=1)[:, :3]
        d, h = np.take_along_axis(d, i, 1), ((va[:, None] - b[i]) * nb[i]).sum(-1)
        s = np.where(((h < 0).sum(1) >= 2) & (d[:, 0] < 0.12), -np.abs(h).min(1), d[:, 0])
        s[~na.any(1) | ~nb[i[:, 0]].any(1)] = 9.0
        k = int(s.argmin())
        g, p, q = TC.signed(va, na, b, nb)
        assert abs(g - s[k]) < 1e-12 and np.abs(p - va[k]).max() < 1e-12 and np.abs(q - b[i[k, 0]]).max() < 1e-12


def moved(A, who, by):
    """the same file with one player somewhere else"""
    B = copy.copy(A)
    B.players = dict(A.players)
    p = copy.copy(A.players[who])
    p.hips = p.hips + np.append(np.asarray(by, float), 0.0)
    B.players[who] = p
    return B


# ------------------------------------------------------------------------------------------------ the measure

def test_skins_meet_where_the_bodies_meet():
    """two rest poses, chest to chest: metres of air far away, zero in between, negative inside each other"""
    S = TC.Skin.of('5', TC.TRUNK)
    R = S.rig
    q0, h0 = R.R.copy(), R.head[0].copy()
    fw = (R.head[R.index['toe.L']] - R.head[R.index['foot.L']]) * [1, 1, 0]                  # where he looks
    fw = fw / np.linalg.norm(fw)
    q1 = TC.qmul(np.broadcast_to(qz(np.array([np.pi]))[0], q0.shape), q0)
    va, na = S.pose(q0, h0, 1.0, R)
    gaps = []
    for d in (1.0, 0.6, 0.4, 0.15):
        vb, nb = S.pose(q1, h0 + fw * d, 1.0, R)
        gaps.append(min(TC.signed(va, na, vb, nb)[0], TC.signed(vb, nb, va, na)[0]))
    assert gaps[0] > 0.45 and gaps[0] > gaps[1] > gaps[2] > gaps[3]
    assert abs((gaps[0] - gaps[1]) - 0.4) < 0.06                          # 40 cm closer = 40 cm less air
    assert gaps[3] < 0


@pytest.mark.parametrize('p,who,on', SCREENS)
def test_the_defender_runs_into_the_screener(p, who, on):
    A, play = load(p)
    s = next(x for x in BE.judge(A, play)['screens'] if x['who'] == who and x['on'] == on)
    assert BE.TOUCH[0] <= s['trunk_gap'] <= BE.TOUCH[1]                   # the skins touch, nobody is inside the other one
    assert s['touch_s'] >= 0.10 and s['touch_s'] + s['body_s'] >= 0.40       # three frames of a video, so the eye sees it; the judge counts in steps of 1/30 s
    assert s['set'] <= -0.15 and s['feet_moved'] < 0.03                   # set early, no step while it is a screen
    assert s['ankles'] >= 0.55 and 0.84 <= s['hip'] <= 0.89                # wide and low


def test_the_judge_sees_air_and_overlap():
    """negative: 30 cm further away there is no contact, 8 cm closer they are inside each other"""
    A, play = load('gev2-spain')
    c = int(round(play['marks']['contact.pnr'] * 60)) + 8
    u = (A.players['O5'].hips - A.players['X1'].hips)[c, :2]
    u = u / np.linalg.norm(u)
    pick = lambda B: next(x for x in BE.judge(B, play)['screens'] if x['who'] == 'O5')              # noqa: E731
    good, away, into = pick(A), pick(moved(A, 'X1', -0.30 * u)), pick(moved(A, 'X1', 0.08 * u))
    assert away['trunk_gap'] > 0.15 and away['touch_s'] == 0
    assert into['trunk_gap'] < -0.04 < BE.TOUCH[0] <= good['trunk_gap']      # only the depth tells: 8 cm closer, the moments before and after come into reach


# ------------------------------------------------------------------------------------------------ the feet of a set screener

def test_no_step_is_planned_inside_a_screen():
    """a long stance whose foot is carried 20 cm gets a step; with `still` the step waits until the screen is over"""
    n = 200
    con = np.ones((n, 2, 2), bool)
    x = np.clip((np.arange(n) - 60) / 60, 0, 1) * 0.20
    ball = np.stack([x, np.zeros(n), np.zeros(n)], 1)
    other = np.zeros((n, 3)) + [0, 0.5, 0]
    low = np.zeros(n)
    free = EN.stance_plan(con.copy(), [ball, other], [low, low], n)
    held = EN.stance_plan(con.copy(), [ball, other], [low, low], n, still=[(20, 150)])
    assert len(free[0]) >= 2 and any(20 < b < 150 for _, b in free[0][:-1])
    assert not any(20 < b < 150 for _, b in held[0][:-1])


# ------------------------------------------------------------------------------------------------ the lob

def test_a_jump_to_the_ball_is_a_free_fall():
    n, f1 = 120, 60
    q = np.tile(np.eye(4)[3], (n, 27, 1))
    hips, con = np.zeros((n, 3)) + [0, 0, 0.95], np.ones((n, 2, 2), bool)
    _, h, c = BH.tall(q, hips, con, 1.0, f1, land=70)
    z = h[:, 2] - 0.95
    acc = np.gradient(np.gradient(z)) * 3600
    assert 0.25 < z.max() < 0.45 and abs(int(z.argmax()) - (70 - 13)) <= 1                      # about 23 cm of flight on top of the push
    assert np.abs(acc[48:66] + 9.81).max() < 0.3                                              # nothing but gravity in the air
    assert not c[46:69].any() and c[70:].all() and c[:43].all()
    assert np.abs(z[:22]).max() < 1e-3 and np.abs(z[84:]).max() < 1e-3 and -0.055 < z[:44].min() < -0.03      # he loads the jump: 12 frames down, 9 frames of push


@pytest.mark.parametrize('p', ['gev2-spain', 'gev2-spain-dunk'])
def test_the_lob_goes_over_the_defender_and_is_caught_high(p):
    A, play = load(p)
    e = next(x for x in play['ball'] if x.get('lob'))
    a, b = int(round(e['t0'] * 60)), int(round(e['t1'] * 60))
    X = A.ball.pos
    assert 0.8 <= e['t1'] - e['t0'] <= 1.05
    assert 3.3 <= X[a:b, 2].max() <= 3.7
    f = np.arange(a + 2, b - 6)
    under = f[np.linalg.norm(X[f, :2] - A.players['X5'].hips[f, :2], axis=1).argmin()]
    J = A.joints('X5')
    hand = max(J['wrL'][under, 2], J['wrR'][under, 2])
    assert X[under, 2] > 2.8 and X[under, 2] > hand + 0.45                                     # over his raised hand
    H = A.joints(e['to'])['head'][b, 2]
    assert 2.4 <= X[b, 2] <= 2.9 and X[b, 2] > H + 0.25                                        # above the head
    feet = A.players[e['to']].feet[b, :, 3]
    assert feet.max() < 0.5                                                                   # in the air
