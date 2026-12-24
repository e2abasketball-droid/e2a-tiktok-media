"""E2A Graphics Engine V2 / BALL: engines, state machine, refit, net and the physical consistency validator.
  python3 -m pytest -q tools/tests/test_gev2_ball.py
Positive tests inject ONE defect into a clean clip and expect its code; negative tests expect legal basketball to stay clean."""
import copy
import json
import os
import subprocess
import sys

import numpy as np
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gev2.ball import dribble as D  # noqa: E402
from gev2.ball import net as N  # noqa: E402
from gev2.ball import passes as PS  # noqa: E402
from gev2.ball import puppet as P  # noqa: E402
from gev2.ball import shot as S  # noqa: E402
from gev2.ball import states as ST  # noqa: E402
from gev2.ball import validate as V  # noqa: E402
from gev2.ball.common import G, HOLD, NET_L, R, RIM, Anim, Rig, arm_ik, capsules, depop, from_rotvec, hands, qconj, qmul, ring_gap, rle, rotvec, seg_dist  # noqa: E402

FPS = 60
_cache = {}


def clip(name):
    if name not in _cache:
        _cache[name] = P.build(name)
    A, play, rep = _cache[name]
    return copy.deepcopy(A), copy.deepcopy(play)


def codes(A, play=None, level='ERROR'):
    r = V.validate(A, play)
    return {e['code'] for e in r['findings'] if e['level'] == level}, r


def fr(t):
    return int(round(t * FPS))


# ------------------------------------------------------------------------------------------------ negative: legal and physical
@pytest.mark.parametrize('name', list(P.SCENES))
def test_legal_clip_is_not_flagged(name):
    A, play = clip(name)
    bad, r = codes(A, play)
    assert not bad, [e for e in r['findings'] if e['level'] == 'ERROR']
    warn = {e['code'] for e in r['findings']}
    assert not warn & {'DOUBLE_DRIBBLE', 'TRAVEL', 'CARRY', 'PENETRATION', 'HAND_CONTACT', 'RELEASE', 'CATCH', 'RESTITUTION', 'STATE'}, r['findings']
    assert (r['metrics']['gravity']['mean_abs_err'] or 0) < 0.05      # None: the hand-off never leaves the hands
    assert sum(r['metrics']['states'].values()) == A.n          # exactly one state per frame


@pytest.mark.parametrize('name,kind', [('crossover', 'crossover'), ('between', 'between'), ('behind', 'behind')])
def test_hand_changes_change_hands(name, kind):
    _, _ = clip(name)
    b = _cache[name][2]['dribbles'][0]['bounces']
    assert any(x['hands'] in ('RL', 'LR') for x in b)
    A = _cache[name][0]
    touch = {x for _, x in A.extra['ball']['touch']}
    assert {'L', 'R'} <= touch


def test_give_and_go_is_a_new_dribble():
    T = 4.2
    n = P._n(T)
    b = {'O1': P.body(n, (0.0, 7.0), 0.0), 'O2': P.body(n, (3.4, 7.0), np.pi)}
    A, play, _ = P.scene('givego', [
        {'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 1.0, 'dribble': True}, {'type': 'hold', 'player': 'O1', 'from': 1.0, 'to': 1.3},
        {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.3, 't1': 1.68, 'style': 'chest'}, {'type': 'hold', 'player': 'O2', 'from': 1.68, 'to': 2.1},
        {'type': 'pass', 'from': 'O2', 'to': 'O1', 't0': 2.1, 't1': 2.48, 'style': 'chest'}, {'type': 'hold', 'player': 'O1', 'from': 2.48, 'to': 2.8},
        {'type': 'hold', 'player': 'O1', 'from': 2.8, 'to': T, 'dribble': True}], b, T)
    e, r = codes(A, play)
    assert not e, r['findings']


# ------------------------------------------------------------------------------------------------ positive: injected defects
def test_low_gravity_pass():
    A, play = clip('skip')
    a, b = fr(0.6) + 1, fr(1.4) - 1
    u = np.linspace(0, 1, b - a)
    T = (b - a) / FPS
    A.ball.pos[a:b, 2] -= 0.5 * 5.0 * T * T * u * (1 - u)       # 5 m/s2 of gravity missing
    assert 'GRAVITY' in codes(A, play)[0]


def test_ball_stops_in_the_air():
    A, play = clip('skip')
    a = fr(0.95)
    A.ball.pos[a:a + 14] = A.ball.pos[a]
    assert {'FROZEN', 'GRAVITY'} & codes(A, play)[0]


def test_teleport():
    A, play = clip('skip')
    A.ball.pos[fr(1.0):fr(1.0) + 1] += [0.7, 0, 0]
    assert 'TELEPORT' in codes(A, play)[0]


def test_not_a_number():
    A, play = clip('skip')
    A.ball.pos[fr(1.0)] = np.nan
    assert 'TELEPORT' in codes(A, play)[0]


def test_ball_through_the_floor():
    A, play = clip('standing')
    z = A.ball.pos[:, 2]
    A.ball.pos[:, 2] = np.where(z < 0.5, z - 0.10 * (0.5 - z) / 0.38, z)
    assert 'PENETRATION' in codes(A, play)[0]


def test_ball_away_from_the_hand():
    A, play = clip('skip')
    A.ball.pos[fr(0.1):fr(0.4)] += [0, 0, 0.16]
    assert 'HAND_CONTACT' in codes(A, play)[0]


def test_release_away_from_the_hand():
    A, play = clip('skip')
    a, b = fr(0.6), fr(1.4)
    A.ball.pos[a:b] += np.linspace(1, 0, b - a)[:, None] * [0.0, 0.10, 0.45]
    e = codes(A, play)[0]
    assert 'RELEASE' in e


def test_catch_away_from_the_hand():
    A, play = clip('skip')
    a, b = fr(0.6), fr(1.4)
    A.ball.pos[a:b] += np.linspace(0, 1, b - a)[:, None] * [0.0, 0.40, 0.0]
    assert 'CATCH' in codes(A, play)[0]


def test_double_dribble():
    ev, b, T = P.dribble_in_place(T=3.0)
    ev = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 0.3}, {'type': 'hold', 'player': 'O1', 'from': 0.3, 'to': 1.4, 'dribble': True},
          {'type': 'hold', 'player': 'O1', 'from': 1.4, 'to': 2.0}, {'type': 'hold', 'player': 'O1', 'from': 2.0, 'to': 3.0, 'dribble': True}]
    A, play, _ = P.scene('dd', ev, b, T)
    assert 'DOUBLE_DRIBBLE' in codes(A, play)[0]


def test_travel_moved_pivot_foot():
    ev, b, T = P.sc_pivot(slide=0.45)
    A, play, _ = P.scene('slide', ev, b, T)
    e, r = codes(A, play)
    assert 'TRAVEL' in e, r['findings']


def test_travel_three_steps_after_the_gather():
    T = 3.0
    n = P._n(T)
    y = [10 - 0.0, 9.4, 8.6, 7.8, 7.0, 6.2]
    s = [(0, 0, (0.15, 10)), (0, 1, (-0.15, 10))]
    for i in range(1, 6):                                       # five running steps, the ball is gathered at 0.9 s
        k = i % 2
        s += [(0.35 * i, k, 'up'), (0.35 * i + 0.22, k, ((0.15 if k == 0 else -0.15), y[i]))]
    b = {'O1': P.body(n, P.walk(n, (0, 10), (0, 6.2), 0.2, 2.0), -np.pi / 2, crouch=0.12, feet=P.plants(n, s))}
    A, play, _ = P.scene('walk', [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 0.85, 'dribble': True}, {'type': 'hold', 'player': 'O1', 'from': 0.85, 'to': T}], b, T)
    assert 'TRAVEL' in codes(A, play)[0]


def test_make_that_misses_the_ring():
    A, play = clip('shot')
    a, b = fr(1.6), fr(2.75)
    A.ball.pos[a:] += np.concatenate([np.linspace(0, 1, b - a), np.ones(A.n - b)])[:, None] * [0.40, 0, 0]
    assert 'HOOP' in codes(A, play)[0]


def test_flat_layup_through_the_iron():
    """the layup every current play has: 0.4 s from the hand to the ring"""
    A, play = clip('glass')
    P0 = A.ball.pos[fr(0.7)].copy()
    s = S.arc(P0, 0.7, 0.4, RIM + [0, 0, 0.05])
    t = np.arange(A.n) / FPS
    m = (t >= 0.7) & (t <= 1.1)
    A.ball.pos[m] = s.pos(t[m])
    k = np.where(t > 1.1)[0]
    A.ball.pos[k] = RIM - np.array([0, 0, 1.0]) * np.minimum(2.7, 0.5 * G * (t[k] - 1.1) ** 2)[:, None]
    e = codes(A, play)[0]
    assert 'HOOP' in e or 'PENETRATION' in e


def test_pass_through_a_defender():
    ev, b, T = P.sc_skip()
    n = P._n(T)
    b['X2'] = P.body(n, (0.3, 6.1), 0.0, 'X', sc=1.12)          # tall defender standing in the lane
    b['X2'].hips[:, 2] += 0.35                                   # ... and jumping
    A, play, rep = P.scene('through', ev, b, T)
    e, r = codes(A, play)
    assert 'PENETRATION' in e, r['findings']
    assert any(x['level'] == 'ERROR' for x in rep['impossible'])  # the refit reports it, it does not bend the pass


def test_dribble_that_turns_in_the_air():
    A, play = clip('standing')
    z = A.ball.pos[:, 2]
    A.ball.pos[:, 2] = R + 0.32 + (z - R) * 0.55
    assert {'BOUNCE_ON_AIR', 'RHYTHM'} & codes(A, play)[0]


def test_ball_gains_energy_at_the_floor():
    A, play = clip('skip')
    a, b = fr(1.4), A.n
    P0, P1 = A.ball.pos[fr(0.6)], A.ball.pos[fr(1.4)]
    f = PS.bounce_pass(P0, P1, 0.6, 1.4, e=1.12)
    t = np.arange(A.n) / FPS
    m = (t >= 0.6) & (t < 1.4)
    A.ball.pos[m] = f.pos(t[m])
    _ = a, b
    assert 'RESTITUTION' in codes(A, None)[0]


def test_loose_ball_bounces_higher():
    A, play = clip('shot')
    a = fr(2.9)
    t, z, v = np.arange(A.n - a) / FPS, [], [np.sqrt(2 * G * x) for x in (0.35, 0.60, 0.40)]      # bounce tops: 0.35, 0.60 (!), 0.40 m
    for x in t:
        k = 0
        while k < 2 and x >= 2 * v[k] / G:
            x, k = x - 2 * v[k] / G, k + 1
        z.append(max(R, R + v[k] * x - 0.5 * G * x * x))
    A.ball.pos = A.ball.pos.copy()
    A.ball.pos[a:, 2] = z
    A.ball.pos[a:, :2] = [3.0, 6.0]
    e = codes(A, None)[0]
    assert {'BOUNCE_HEIGHT', 'RESTITUTION'} & e


def test_ball_snaps_out_of_a_still_hand():
    A, play = clip('skip')
    a = fr(0.6)
    A.ball.pos[a - 25:a] = A.ball.pos[a - 1]
    A.ball.pos[a:fr(1.4)] += 0
    assert 'SNAP' in {e['code'] for e in codes(A, play)[1]['findings']}


def test_owner_jump_and_missing_state():
    A, play = clip('skip')
    A.ball.holder_rle = [[0, 'O1'], [fr(0.3), 'O3']]
    A.ball.state_rle = [[0, 'controlled']]
    e, r = codes(A, None)
    assert 'STATE' in e and any('OWNER_JUMP' in x['info'] for x in r['findings'])
    A, play = clip('skip')
    st = list(ST.expand(A.ball.state_rle, A.n))
    st[fr(1.0)] = None
    A.ball.state_rle = rle(st)
    assert any('NO_STATE' in x['info'] for x in codes(A, None)[1]['findings'])


def test_wrong_receiver_and_late_pass():
    A, play = clip('skip')
    play['ball'][1]['to'] = 'X2'
    assert 'EVENT' in codes(A, play)[0]
    A, play = clip('skip')
    play['ball'][1]['t1'] = 1.2
    play['ball'][2]['from'] = 1.2
    assert 'EVENT' in codes(A, play)[0]


def test_ball_into_the_glass():
    A, play = clip('glass')
    k = np.where(ST.expand(A.ball.state_rle, A.n) == 'board')[0]
    A.ball.pos[k[0] - 1:k[-1] + 2, 1] -= 0.07
    assert 'PENETRATION' in codes(A, play)[0]


# ------------------------------------------------------------------------------------------------ engines
def test_transition_table_is_closed():
    assert set(ST.MACHINE) == set(ST.STATES) and len(ST.STATES) == 11
    for s, (nx, a, b) in ST.MACHINE.items():
        assert set(nx) <= set(ST.STATES) and s not in nx and a and b
    assert ST.check(['controlled', 'pass', 'controlled'], ['A', None, 'B'])[0][1] == 'ILLEGAL_TRANSITION'
    assert not ST.check(['controlled', 'pass', 'reception', 'controlled', 'shot', 'rim', 'rebound', 'reception'], ['A', None, 'B', 'B', None, None, None, 'C'])


@pytest.mark.parametrize('per,z', [(0.42, 0.62), (0.52, 0.85), (0.60, 0.92), (0.75, 1.0)])
def test_bounce_restitution_and_contact_share(per, z):
    h = np.tile([1.0, 2.0, z], (400, 1))
    T1, T2, e, a, b = D.solve_bounce(h, h, 60, 3.0, per)
    b1 = D.make_bounce(h, h, 60, 3.0, (T1, T2, e, a, b), 'R', 'R')
    assert 0.755 <= b1.e <= 0.825 and abs(a) < 0.081 and abs(b) < 0.081
    assert 0.25 <= 1 - (T1 + T2) / per <= 0.50
    assert b1.vp > 0.5 and abs(b1.pos(np.array([3.0]))[0, 2] - R) < 1e-6
    assert np.allclose(b1.pos(np.array([b1.tc]))[0], b1.C, atol=1e-6)


def test_running_dribble_lands_ahead_of_the_push():
    n = 300
    x = np.stack([np.zeros(n), 12 - np.arange(n) / 60 * 5.0, np.full(n, 0.9)], 1)
    b = D.make_bounce(x, x, 60, 2.0, D.solve_bounce(x, x, 60, 2.0, 0.5), 'R', 'R')
    assert b.P[1] > b.F[1] > b.C[1] and np.linalg.norm(b.v2) < np.linalg.norm(b.v1)


def test_bounce_pass_physics():
    f = PS.bounce_pass([0, 0, 1.2], [5, 0, 0.75], 0, 0.62)
    assert abs(f.pos(np.array([f.tb]))[0, 2] - R) < 1e-6 and np.allclose(f.pos(np.array([0.62]))[0], [5, 0, 0.75], atol=1e-6)
    v0, v1 = f.vel(f.tb - 1e-6), f.vel(f.tb + 1e-6)
    assert abs(v1[2] / -v0[2] - 0.80) < 1e-3 and 0.5 < f.share < 0.72


def test_impossible_pass_is_reported_with_a_new_time():
    f = PS.ballistic([0, 0, 1.4], [9, 0, 1.4], 1.0, 1.35)
    m, t1 = PS.check(f, 'chest')
    assert m[0][0] == 'ERROR' and 1.7 < t1 < 2.1
    f = PS.ballistic([0, 0, 1.4], [4, 0, 1.4], 1.0, 2.2)
    m, t1 = PS.check(f, 'chest')
    assert m[0][0] == 'WARN' and t1 < 1.6


@pytest.mark.parametrize('p', [(-6.2, 1.3, 2.4), (0, 8.3, 2.4), (4.5, 6.0, 2.5), (0.3, 5.8, 2.4)])
def test_jump_shot_angles(p):
    for t1 in (0.7, 1.1, 1.5):
        s = S.jump_shot(p, 0.0, t1)
        assert 46.9 <= s.release_deg <= 56.1 and s.entry_deg > 33
        assert np.allclose(s.pos(np.array([s.t1]))[0], RIM, atol=1e-6)
        assert ring_gap(s.pos(np.linspace(0, s.t1, 200))).min() > 0


@pytest.mark.parametrize('p', [(0.18, 2.22, 2.55), (0.68, 1.9, 2.66), (1.2, 2.3, 2.6), (-1.0, 2.6, 2.55), (0.0, 3.0, 2.6), (-1.3, 1.9, 2.6)])
def test_layup_clears_the_iron(p):
    s = S.layup(p, 0.0, 0.4)
    assert S._ok_ring(s)[0] >= 0.0 and s.vel(s.t1)[2] < -0.5 and np.allclose(s.pos(np.array([s.t1]))[0], RIM, atol=1e-6)
    assert s.notes and 'needs' in s.notes[-1]          # 0.4 s is not enough: reported


def test_miss_touches_and_does_not_go_in():
    for hit in ('back', 'front', 'side'):
        m = S.miss([-4, 6, 2.4], 0, 1.1, hit)
        T, X, _, ev = S.free_ball(m.pos(m.t1 - 0.06), m.vel(m.t1 - 0.06), m.t1 - 0.06, m.t1 + 1.6)
        assert ev and ev[0][1] == 'rim', hit
        z = X[:, 2] - RIM[2]
        k = np.where((z[:-1] >= 0) & (z[1:] < 0))[0]
        assert all(np.hypot(*(X[i] - RIM)[:2]) > 0.15 for i in k), hit
        assert X[:, 2].min() >= R - 1e-6


@pytest.mark.parametrize('H1,T2', [((1.4, 3.2, 2.6), 0.75), ((-1.5, 2.2, 2.5), 0.8), ((0.4, 4.2, 2.6), 0.8), ((1.2, 3.0, 1.2), 0.95)])
def test_rebound_is_an_impact_on_the_iron(H1, T2):
    s, C, vo, e, fr, cost = S.rim_rebound([-4, 6, 2.4], 0, 1.1, H1, 1.1 + T2)
    assert 0.38 <= e <= 0.72 and fr < 0.3 and not s.notes
    assert abs(ring_gap(C[None])[0]) < 0.004 and np.linalg.norm(vo) < np.linalg.norm(s.vel(1.1))
    assert np.allclose(C + vo * T2 - 0.5 * G * T2 * T2 * np.array([0, 0, 1.0]), H1, atol=1e-6)


def test_impossible_rebound_is_reported():
    assert S.rim_rebound([-4, 6, 2.4], 0, 1.1, [0.5, 2.5, 2.6], 1.4)[0].notes          # 0.3 s: too quick for a rebound


def test_make_goes_through_the_net_and_dies():
    s = S.jump_shot([0, 8.3, 2.4], 0, 1.1)
    T, X, Vv, ev = S.free_ball(s.pos(s.t1), s.vel(s.t1), s.t1, s.t1 + 3, None, 60, 'make')
    i = int(np.argmin(np.abs(X[:, 2] - (RIM[2] - NET_L))))
    fall = np.sqrt(s.vel(s.t1)[2] ** 2 + 2 * G * NET_L)
    assert np.hypot(*(X[i] - RIM)[:2]) < 0.16 and 2.0 < -Vv[i, 2] < 0.9 * fall      # the cords centre it and take some speed
    fl = [v for _, k, v in ev if k == 'floor']
    assert all(b < a for a, b in zip(fl, fl[1:]))


def test_arm_ik_puts_the_palm_on_the_target():
    A, _ = clip('skip')
    h = hands(A, 'O3')['R']
    tgt, nn = h.palm + [0.03, 0.02, 0.05], h.n
    other = A.players['O3'].q[:, :13].copy()
    r = arm_ik(A, 'O3', 'R', tgt, nn)
    assert np.abs(hands(A, 'O3')['R'].palm - tgt).max() < 1e-6 and r['disp'].max() < 0.12
    assert np.abs(A.players['O3'].q[:, :13] - other).max() == 0      # nothing but the arm moves


def test_refit_keeps_palms_on_and_arms_out_of_the_trunk():
    for name in ('standing', 'pivot', 'shot'):
        A, _ = clip(name)
        tl, ow = ST.expand(A.extra['ball']['touch'], A.n), ST.expand(A.ball.holder_rle, A.n)
        for pid in {o for o in ow if o}:
            H = hands(A, pid)
            for s in 'LR':
                m = np.array([bool(x) and s in x for x in tl]) & (ow == pid)
                if m.any():
                    d = np.linalg.norm(H[s].palm - A.ball.pos, axis=1)[m]
                    assert np.percentile(np.abs(d - HOLD), 95) < 0.02
            tr = next(c for c in capsules(A, pid) if c[0] == 'trunk')
            for s in 'LR':
                assert (seg_dist(H[s].wr, tr[1], tr[2])[0] - tr[3]).min() > -0.01


def _arm_steps(A, pid, side):
    J = A.joints(pid)
    q = J['palm' + side] - J['chest']
    r = Rig.get(A.players[pid].rig)
    h = qmul(qconj(A.players[pid].q[:, r.index['chest']]), A.players[pid].q[:, r.index['hand.' + side]])
    return np.linalg.norm(q[2:] - 2 * q[1:-1] + q[:-2], axis=1).max() * FPS, np.degrees(np.linalg.norm(rotvec(qmul(h[1:], qconj(h[:-1]))), axis=1)).max()


def test_a_hand_turned_the_wrong_way_comes_back_without_a_jump():
    A, _ = clip('skip')
    h = hands(A, 'O3')['R']
    b = np.zeros((A.n, 3)) + h.palm + 0.133 * np.array([0.0, -0.8, 0.6])         # the ball goes behind the back of the hand
    w = np.clip(np.minimum(np.arange(A.n) - 40, 100 - np.arange(A.n)) / 14, 0, 1)
    w = w * w * (3 - 2 * w)
    arm_ik(A, 'O3', 'R', h.palm, b - h.palm, w, cw=w)
    assert _arm_steps(A, 'O3', 'R')[1] < 25


def test_baked_arm_jumps_are_spread():
    A, _ = clip('skip')
    p = A.players['O3']
    r = Rig.get(p.rig)
    turn = from_rotvec(np.array([[0.0, 0.0, 1.4]]))
    for b in ('upperarm.R', 'forearm.R', 'hand.R'):
        p.q[60:, r.index[b]] = qmul(np.repeat(turn, A.n - 60, 0), p.q[60:, r.index[b]])
    j0, t0 = _arm_steps(A, 'O3', 'R')
    assert j0 > 8 and depop(A, 'O3', 'R') >= 1
    j1, t1 = _arm_steps(A, 'O3', 'R')
    assert j1 < 4 and t1 < 20


def test_dribble_moved_off_the_legs_stays_in_reach():
    n = 60
    tr = np.stack([np.linspace(0, 1.0, n), np.zeros(n), np.full(n, 0.93)], 1)
    leg = [('shinR', tr * [1, 1, 0] + [0.0, 0.0, 0.05], tr * [1, 1, 0] + [0.0, 0.0, 0.50], 0.058)]
    S = tr * [1, 1, 0] + [0.0, 0.10, 1.45]
    arm = {s: (S, 0.60) for s in 'LR'}
    d = D.Dribble({'L': tr, 'R': tr}, FPS, 0.0, 1.0, [0.3, 0.7], [('R', 'R')] * 2, leg, leg_limit=0.14, arm=arm)
    for b in d.bounces:
        for t, X in ((b.tp, b.P), (b.tc, b.C)):
            assert np.linalg.norm(X + [0, 0, HOLD] - S[int(round(t * FPS))]) < 0.60 + 0.03
        assert b.leg_gap > -0.01 and np.hypot(*b.shift[:2]) > 0.05


def test_one_hand_change_per_bounce():
    from gev2.ball.refit import Refit
    A, play = clip('standing')
    pid = next(e['player'] for e in play['ball'] if e['type'] == 'hold')
    play = {**play, 'ball': [{'type': 'hold', 'player': pid, 'from': 0.0, 'to': 3.0, 'dribble': True, 'hand': -1, 'cross': [1.62]}]}
    s = Refit(A, play).sides(pid, [0.4, 0.9, 1.4, 1.9, 2.4], (0.0, 3.0))
    assert s[0][0] == 'L' and s[-1][1] == 'R' and all(a[1] == b[0] for a, b in zip(s, s[1:])) and sum(a != b for a, b in s) == 1


# ------------------------------------------------------------------------------------------------ net
def test_net_rest_shape_and_swish():
    k = np.array([N.point(0, i, 0.0) for i in range(12)])
    assert np.allclose(np.hypot(k[:, 0], k[:, 1] - 1.575), 0.225, atol=0.002) and np.allclose(k[:, 2], 3.05)
    b = np.array([N.point(N.ROWS, i, 0.0) for i in range(12)])
    assert np.allclose(np.hypot(b[:, 0], b[:, 1] - 1.575), N.R_BOTTOM, atol=0.006) and np.allclose(b[:, 2], 2.60, atol=0.006)
    ev = [{'k': 'make', 't': 1.0, 'v': [0.5, -4.0, -5.0]}]
    r = N.response(1.05, [0.02, 1.5, 2.80], ev)
    K = np.array(N.knots(1.05, r))
    d = np.linalg.norm(K - [0.02, 1.5, 2.80], axis=1)
    assert d.min() > R - 0.012                                 # no cord inside the ball
    size = lambda x: N.response(1.0 + x, None, ev)             # noqa: E731
    lift = lambda x: np.mean([N.point(N.ROWS, i, 0.0, size(x))[2] for i in range(12)]) - 2.60      # noqa: E731
    assert max(lift(x) for x in np.arange(0.1, 0.5, 0.02)) > 0.05                                  # the hem is thrown up
    assert max(abs(lift(x)) for x in np.arange(0.9, 1.6, 0.02)) < 0.012 and N.response(0.5, None, ev)['whip'] == 0


def _pass(ev, v, dz=0.36):
    """widths (m) of the net at the middle of a ball that is dz under the ring: at rest and now, and the nearest cord to the ball centre"""
    b = [0.0, 1.575, 3.05 - dz]
    P = np.array(N.paths(1.0 + dz / v, N.response(1.0 + dz / v, b, ev), 6)).reshape(-1, 3)
    m = np.abs(P[:, 2] - b[2]) < 0.02
    return 2 * N.rest_radius(dz / N.LENGTH), 2 * np.hypot(P[m, 0], P[m, 1] - 1.575).mean(), np.linalg.norm(P - b, axis=1).min()


def test_net_neck_is_narrower_than_the_ball_and_opens_round_it():
    for v in (2.5, 5.0, 7.0):
        ev = [{'k': 'make', 't': 1.0, 'v': [0.0, 0.0, -v]}]
        rest, now, near = _pass(ev, v)
        assert rest < 2 * R - 0.02 and now > 2 * R + 0.002                                          # 21 cm at rest, 24.2 cm the ball, about 25 cm while it passes
        assert near > R - 0.003                                                                     # the cords lie on the ball, not in it


def test_net_finishes_are_different_and_all_end():
    make = lambda v: {'k': 'make', 't': 1.0, 'v': v}           # noqa: E731
    E = {'clean': [make([0, -4.7, -5.2])], 'layup': [make([0, -0.8, -2.2])], 'bank': [{'k': 'board', 't': 0.8, 'v': 6.0}, make([0, 2.0, -4.5])],
         'rim': [{'k': 'rim', 't': 0.8, 'v': 3.0}, make([0, -1.0, -3.0])], 'dunk': [make([0, -0.6, -4.1]), {'k': 'rim', 't': 1.06, 'v': 5.0}, {'k': 'hang', 't': 1.06, 't1': 1.35, 'v': 0.03}]}
    hem = lambda ev, t: np.mean([N.point(N.ROWS, i, 0.0, {**N.response(t, None, ev), 'rim': [0, 0, 0]})[2] for i in range(12)]) - 2.60      # noqa: E731
    top = {}
    for k, ev in E.items():
        m = next(e for e in ev if e['k'] == 'make')
        assert N.finish(m, ev) == k
        h = np.array([hem(ev, 1.0 + x) for x in np.arange(0, 1.5, 0.01)])
        top[k] = h.max()
        assert np.abs(h[90:]).max() < 0.015                    # still 0.9 s after the make
        assert np.abs(np.diff(h)).max() < 0.05                 # no jump from one hundredth to the next
    assert top['dunk'] > top['clean'] > top['bank'] > top['layup'] > 0.02


def test_net_typescript_twin():
    ev = [{'k': 'make', 't': 1.0, 'v': [0.5, -4.0, -5.0]}, {'k': 'rim', 't': 0.97, 'v': 6.2}]
    js = f"""import {{netKnots, netPaths, netResponse, netCords}} from {json.dumps(os.path.join(ROOT, 'template/src/gev2/ball/net.ts'))};
const ev = {json.dumps(ev)}; const out = [];
for (const [t, b] of [[0.9, null], [1.0, [0, 1.575, 3.05]], [1.05, [0.02, 1.5, 2.8]], [1.12, [0.02, 1.5, 2.55]], [1.4, [0, 1.4, 1.2]], [2.0, null]]) out.push(netKnots(t, netResponse(t, b, ev)));
console.log(JSON.stringify({{out, cords: netCords(), way: netPaths(1.05, netResponse(1.05, [0.02, 1.5, 2.8], ev), 3)}}));"""
    r = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '--input-type=module-typescript', '-e', js], capture_output=True, text=True)
    if r.returncode:
        r = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '--input-type=module', '-e', js], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-600:]
    d = json.loads(r.stdout)
    for (t, b), k in zip([(0.9, None), (1.0, [0, 1.575, 3.05]), (1.05, [0.02, 1.5, 2.8]), (1.12, [0.02, 1.5, 2.55]), (1.4, [0, 1.4, 1.2]), (2.0, None)], d['out']):
        assert np.abs(np.array(k) - np.array(N.knots(t, N.response(t, b, ev)))).max() < 1e-9
    assert [tuple(c) for c in d['cords']] == N.cords()
    assert np.abs(np.array(d['way']) - np.array(N.paths(1.05, N.response(1.05, [0.02, 1.5, 2.8], ev), 3))).max() < 1e-9
    pts = np.array(N.knots(0.0))
    L = [np.linalg.norm(pts[a] - pts[b]) for a, b in N.cords()]
    assert 0.06 < min(L) and max(L) < 0.125                     # an even mesh: no cord twice as long as another


# ------------------------------------------------------------------------------------------------ real clips (only where the bakes exist)
@pytest.mark.parametrize('pid', ['spain-a-roll-ss', 'hammer-a-skip-ss', 'zo-main', 'lab-lm-right-v4'])
def test_refit_of_the_bakes(pid):
    src = f'/tmp/gev2/anim/{pid}.v33.anim.json'
    if not os.path.exists(src):
        pytest.skip('no V3.3 bake in /tmp/gev2/anim')
    from gev2.ball.refit import Refit
    play = json.load(open(os.path.join(ROOT, 'template', 'tactical', 'plays', f'{pid}.json')))
    before = V.validate(Anim.load(src), play)
    A = Refit(Anim.load(src), play).run()
    after = V.validate(A, play)
    assert before['errors'] > 0 and after['errors'] == 0, after['findings']
    raw = Anim.load(src)
    for k in {o for _, o in A.ball.holder_rle if o}:            # the correction does not push a hand into the player's own face
        for s in 'LR':
            def depth(a):
                c = {q[0]: q for q in capsules(a, k)}
                h, d = c['hand' + s], c['head']
                return min(float((seg_dist(h[1] + (h[2] - h[1]) * u, d[1], d[2])[0] - h[3] - d[3]).min()) for u in np.linspace(0, 1, 6))
            assert depth(A) > min(depth(raw), 0.0) - 0.01, (k, s)
