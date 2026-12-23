"""E2A Graphics Engine V2.1 - weight at the screens and a dunk that is jumped (tools/gev2/motion: impact, screening, dunk, plan, contacts.feet).

    python3 -m pytest -q tools/tests/test_gev2_contact21.py

The rules are tested without files. The play tests read the finished dunk play (GEV2_ANIM, default /tmp/gev2/anim, made by tools/gev2/bodies.py) and are
skipped with bodies from before V2.1 (their dunk report has no `ducks`)."""
import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'tools', 'gev2', 'motion'), os.path.join(REPO, 'tools', 'gev2')]
import contacts as CT  # noqa: E402
import dunk as DU  # noqa: E402
import impact as IM  # noqa: E402
import plan as PL  # noqa: E402
from anim import Anim, Rig, qconj, qmul, qrot  # noqa: E402
from engine import IX, fk  # noqa: E402
from mx import qz, unit, yaw_of  # noqa: E402
from track import sample_track  # noqa: E402

ANIM = os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
DUNK, FPS, STAND = 'gev2-spain-dunk', 60, IM.STAND
_cache = {}


def play(p=DUNK):
    with open(os.path.join(PLAYS, p + '.json')) as h:
        return json.load(h)


def body(pid):
    """the finished body of one player: everything the tests measure"""
    if 'A' not in _cache:
        rep = os.path.join(ANIM, DUNK + '.dunk.report.json')
        if not os.path.exists(rep):
            pytest.skip('no baked file')
        with open(rep) as h:
            r = json.load(h)
        r = r[0] if isinstance(r, list) else r.get('dunks', [r])[0] if isinstance(r, dict) else r
        if 'ducks' not in r:
            pytest.skip('bodies from before V2.1')
        _cache.update(A=Anim.load(os.path.join(ANIM, DUNK + '.anim.json')), rep=r)
    if pid not in _cache:
        A = _cache['A']
        p = A.players[pid]
        rig = Rig.get(p.rig)
        qc = qmul(p.q, np.broadcast_to(qconj(rig.R), p.q.shape))
        P = fk(rig, qc, p.hips, p.sc)
        y = yaw_of(qc[:, IX['chest']])
        v = P[:, IX['neck']] - P[:, IX['hips']]
        knee = {}
        for s in 'LR':
            a, b, c = (P[:, IX[f'{k}.{s}']] for k in ('thigh', 'shin', 'foot'))
            knee[s] = 180 - np.degrees(np.arccos(np.clip((unit(a - b) * unit(c - b)).sum(-1), -1, 1)))
        _cache[pid] = dict(p=p, qc=qc, P=P, sc=p.sc, high=p.hips[:, 2] / (STAND * p.sc), lean=np.degrees(np.arctan2(v[:, 0] * np.cos(y) + v[:, 1] * np.sin(y), v[:, 2])), knee=knee,
                           down=p.feet[:, :, 3].max(1) > 0.5)
    return _cache[pid], _cache['A'], _cache['rep']


# ------------------------------------------------------------------------------------------------ rules, no files
def test_a_push_goes_in_fast_and_comes_back():
    w = IM.give(200, 60, 22)
    assert abs(w[:60]).max() < 1e-3 and w.max() > 0.9 and 64 <= w.argmax() <= 69           # all of it within 0.15 s
    assert w[60 + 21] < 0.45 and w[60 + 24:60 + 34].min() < 0.25                            # most of it is back after 0.35 s
    assert abs(w[140:]).max() < 0.01 and np.abs(np.diff(w)).max() < 0.30


def test_a_trunk_is_not_twisted_further_than_a_trunk_goes():
    qc = np.broadcast_to([0, 0, 0, 1.0], (120, len(IX), 4)).copy()
    qc[:, IX['chest']] = qz(np.full(120, np.radians(30)))
    a = np.radians(40) * np.ones(120)
    assert np.allclose(np.degrees(IM.twist_room(qc, a)), 16, atol=0.1)                      # 30 + 16 = 46
    assert np.allclose(np.degrees(IM.twist_room(qc, -a)), -40, atol=0.1)                    # the other way is free


def test_a_dunk_has_one_challenger_who_comes_late_with_one_hand():
    P = play()
    n = int(P['duration'] * FPS)
    tr = {p['id']: sample_track(P['tracks'][p['id']], np.minimum(np.arange(n) / FPS, P['duration'])) for p in P['players']}
    e = next(x for x in P['ball'] if x.get('dunk'))
    f0 = int(round(e['t0'] * FPS))
    re = [(k, r) for k, rs in PL.roles(P, tr, n).items() for r in rs if abs(r['f0'] - f0) < 40 and r['kind'] in ('jump', 'closeout')]
    team = {p['id']: p['team'] for p in P['players']}
    near = [k for k in tr if team[k] != team[e['player']] and np.linalg.norm(tr[k][f0] - tr[e['player']][f0]) < PL.DUNK_ROOM]
    assert len(near) >= 2 and len(re) == 1, (near, re)                                      # two men are there, one jumps
    assert not re[0][1]['both'] and re[0][1].get('late')


def test_a_shoe_that_is_about_to_land_may_land_beside_the_other_one():
    """two shoes meet two frames before one of them lands: a detour that ends at the landing is no way out, the whole stance moves"""
    sup = np.zeros(120)
    sup[20:40] = sup[60:80] = 1
    w = CT.carries(sup, 58, 57, 61)
    assert len(w) == 2 and w[0][60:80].max() == 0 and w[1][60:80].min() == 1 and w[1][58] > 0.95
    assert all(x[20:40].max() == 0 for x in w)                                              # the stance before stays where it is
    assert len(CT.carries(sup, 50, 49, 52)) == 1 and len(CT.carries(sup, 70, 69, 72)) == 1


# ------------------------------------------------------------------------------------------------ the finished dunk play
def test_the_dunk_is_jumped():
    b, A, r = body('O5')
    m, t0, g = (int(round(r[k] * FPS)) for k in ('make', 'takeoff', 'grab'))
    assert (b['p'].hips[m, 2] - STAND * b['sc']) < 0.80                                     # V2: 0.91 m above straight legs
    assert 0.74 < b['high'][t0 - 20:t0 - 4].min() < 0.84                                    # he goes down before he goes up (V2: 0.83)
    assert b['lean'][t0 - 14:t0 - 4].max() > 20 and b['lean'][t0:g].min() > -8              # trunk forward in the crouch, never lying back in the air (V2: -15)
    assert max(b['knee'][s][m] for s in 'LR') < 75                                          # legs hang, they are not pulled up (V2: 99-106)
    assert r['v_up'] < 3.8 and b['down'][t0 - 12:t0 - 1].all()


def test_the_ring_lies_in_the_fingers_and_one_hand_leaves_first():
    b, A, r = body('O5')
    g, o = int(round(r['grab'] * FPS)) + 4, int(round(r['letgo'] * FPS))
    a = np.linspace(0, 2 * np.pi, 721)
    gone = {}
    for s in 'LR':
        h = IX[f'hand.{s}']
        d, n = (qrot(b['qc'][:, h], np.broadcast_to(unit(np.asarray(x, float)[None])[0], (len(b['qc']), 3))) for x in DU.REST[f'hand.{s}'])
        w = np.cross(d, n)
        off = np.zeros(o + 12)
        for f in range(g, o + 12):
            C = DU.RIM + np.stack([DU.RING * np.cos(a), DU.RING * np.sin(a), 0 * a], 1) - b['P'][f, h]
            C = np.stack([C @ d[f], C @ n[f], C @ w[f]], 1) / b['sc'] - [*DU.SEAT, 0]
            off[f] = np.linalg.norm(C, axis=1).min()
        assert off[g:o - 6].max() < 0.03, (s, off[g:o - 6].max())                            # the iron moves 2 cm under him; V2 had it 4 cm further in, in the palm
        gone[s] = next((f for f in range(g, o + 12) if off[f] > 0.04), o + 12)
    assert 2 <= abs(gone['L'] - gone['R']) <= 10, gone


def test_the_landing_takes_the_weight():
    b, A, r = body('O5')
    f = int(round(r['land'] * FPS))
    assert b['high'][f + 4:f + 22].min() < 0.80 and max(b['knee'][s][f + 4:f + 22].max() for s in 'LR') > 55
    assert 0.5 * (b['p'].feet[f + 4:f + 9, :, 3].sum(1)).mean() == 1                          # on both feet


def test_only_one_man_leaves_the_floor_and_both_react():
    b, A, r = body('O5')
    m = int(round(r['make'] * FPS))
    air = {k: int((~body(k)[0]['down'][m - 20:m + 25]).sum()) for k in ('X3', 'X5')}
    assert air['X3'] > 12 and air['X5'] < 6, air
    d = np.linalg.norm(body('X5')[0]['p'].hips[m, :2] - b['p'].hips[m, :2])
    assert d > 1.3, d                                                                       # the beaten man is not under him (V2: 0.96 m)
    assert {k for k, *_ in r['ducks']} == {'X3', 'X5'}
    hands = {s: body('X3')[0]['P'][m - 8:m + 8, IX[f'hand.{s}'], 2].max() for s in 'LR'}
    assert abs(hands['L'] - hands['R']) > 0.5, hands                                         # one hand


@pytest.mark.parametrize('scr,foe,t', [('O5', 'X1', 2.34), ('O2', 'X5', 3.08)])
def test_a_screen_has_weight(scr, foe, t):
    (S, A, _), (D, _, _) = body(scr), body(foe)
    c = int(round(t * FPS))
    move = np.linalg.norm(S['p'].hips[:, :2] - S['p'].hips[c - 8, :2], axis=1)
    peak = move[c:c + 14].max()
    assert 0.025 < peak < 0.075 and move[c + 24:c + 32].min() < 0.7 * peak, (peak, move[c + 24:c + 32].min())      # he gives and comes back (V2: 3 cm, stays there)
    for s in 'LR':
        assert np.ptp(S['P'][c - 8:c + 32, IX[f'toe.{s}'], :2], axis=0).max() < 0.01           # on planted feet
    run = best = 0
    for x in D['down'][c - 3:c + 32]:
        run = 0 if x else run + 1
        best = max(best, run)
    assert best <= 5, best                                                                   # V2: 12 frames without a foot on the floor
    assert D['high'][c:c + 26].max() < 0.94 and D['lean'][c + 10:c + 50].max() > 12, (D['high'][c:c + 26].max(), D['lean'][c + 10:c + 50].max())
