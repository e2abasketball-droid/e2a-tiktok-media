"""E2A Graphics Engine V2.1 - what a coach asks of a defence (tools/gev2/motion/guard.py): close-outs that run while the pass flies and brake at the end, a passer who
brakes for his pass, a handler who sizes his man up and a defender who answers, attackers who do not wait like statues, hands near the ball and never in it, no
frames of a dribbler for a man without the ball - and a judge (behaviour.py) that sees a tired defence.

    python3 -m pytest -q tools/tests/test_gev2_guard.py

The play tests read finished files of V2.1 (GEV2_ANIM, made by tools/gev2/bodies.py); without GEV2_ANIM they are skipped, because /tmp/gev2/anim may hold V2."""
import copy
import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'tools', 'gev2', 'motion'), os.path.join(REPO, 'tools', 'gev2')]
import guard as GD  # noqa: E402
import query as QY  # noqa: E402
from anim import Anim, Rig  # noqa: E402
from behaviour import judge  # noqa: E402
from library import BALL, DEF, FREE  # noqa: E402

FPS = GD.FPS
ANIM = os.environ.get('GEV2_ANIM', '')
PLAYS = [p for p in ('gev2-rotation', 'gev2-spain-dunk', 'gev2-iso', 'gev2-hammer', 'gev2-zone23') if ANIM and os.path.exists(os.path.join(ANIM, p + '.anim.json'))]


def way(n, *keys):
    """track through (second, x, y) with soft ends"""
    x = np.zeros((n, 2))
    f = np.arange(n) / FPS
    x[:] = keys[0][1:]
    for (t0, *p), (t1, *q) in zip(keys, keys[1:]):
        x += GD.smooth01((f - t0) / (t1 - t0))[:, None] * (np.array(q, float) - np.array(p, float))
    return x


def swing(n=420):
    """a pass from the top to the wing: X2 helps in the paint and has to close out, X1 guards the passer. As authored X2 has a pause while the ball flies"""
    tr = {'O1': way(n, (0, 0, 8.0)), 'O2': way(n, (0, 6.4, 5.0)), 'O3': way(n, (0, -6.4, 5.0)),
          'X1': way(n, (0, 0.0, 6.7)), 'X2': way(n, (0, 1.6, 3.2), (3.05, 1.6, 3.2), (3.5, 2.6, 3.6), (3.6, 2.6, 3.6), (4.7, 5.4, 4.65)), 'X3': way(n, (0, -3.0, 3.6))}
    play = dict(players=[dict(id=k, team=k[0], **({'guards': 'O' + k[1]} if k[0] == 'X' else {})) for k in tr], duration=n / FPS,
                ball=[dict(type='hold', player='O1', **{'from': 0.0, 'to': 3.0}), dict(type='pass', t0=3.0, t1=3.6, to='O2', **{'from': 'O1'}), dict(type='hold', player='O2', **{'from': 3.6, 'to': 7.0})])
    return play, tr, n


def test_a_close_out_runs_while_the_pass_flies_and_brakes_at_the_end():
    play, tr, n = swing()
    (who, to, f0, f1, arr), = GD.closeouts(play, tr, n)
    assert (who, to, f0, f1) == ('X2', 'O2', 180, 216)
    assert arr > f1 + 30                                                                  # a pause on the way is not the arrival
    new = GD.closeout_path(tr['X2'], f0, f1, arr)
    assert np.abs(GD.paths(play, tr, n)['X2'] - new)[:246].max() < 1e-3                     # paths() uses it (later his man has the ball and starts to work)
    v0, v1 = GD.track_speed(tr['X2']), GD.track_speed(new)
    assert v0[f0:f1 + 1].max() - v0[f1] > 0.5 * v0[f0:f1 + 1].max()                        # the authored way stops in the middle
    assert v1[f1] > 0.9 * v1[f0:f1 + 1].max() and v1[f1] > 2.0                             # now he is fastest when the ball arrives
    assert v1.max() <= GD.SPRINT + 0.3
    assert np.linalg.norm(new[arr + 24:] - tr['X2'][arr + 24:], axis=1).max() < 0.03         # he ends where the play says
    assert np.linalg.norm(new[:f0 - 8] - tr['X2'][:f0 - 8], axis=1).max() < 0.03            # and does not know the pass before it leaves
    line = np.cross(np.append(tr['X2'][-1] - tr['X2'][0], 0), np.concatenate([new - tr['X2'][0], np.zeros((n, 1))], 1))[:, 2]
    old = np.cross(np.append(tr['X2'][-1] - tr['X2'][0], 0), np.concatenate([tr['X2'] - tr['X2'][0], np.zeros((n, 1))], 1))[:, 2]
    assert abs(line).max() < abs(old).max() + 0.05                                        # the same way, only the time changes
    a = np.linalg.norm(np.diff(new, 2, axis=0), axis=1).max() * FPS ** 2
    assert a < 30


def test_a_man_who_is_being_screened_keeps_the_way_of_the_screen():
    play, tr, n = swing()
    new = GD.paths(play, tr, n, hits=[('O3', 'X2', 0, 0, 200)])['X2']
    assert np.abs(new - tr['X2'])[:246].max() < 1e-4                                       # until his man has the ball and starts to work


def test_a_passer_on_the_run_brakes_for_his_pass():
    n = 420
    x = way(n, (1.0, 0, 9.0), (5.0, 0, 1.0))
    f0 = 180
    y = GD.plant_pass(x, f0)
    v, w = GD.track_speed(x), GD.track_speed(y)
    assert v[f0] > 2.5 and w[f0] < 0.75 * v[f0]
    assert np.linalg.norm(y[f0] - x[f0]) < 0.25 and np.abs(y[f0:, 0]).max() < 1e-6
    assert np.abs(y[:90] - x[:90]).max() < 0.02 and np.abs(y[f0 + 60:] - x[f0 + 60:]).max() < 0.02
    still = way(n, (0, 1, 7))
    assert np.array_equal(GD.plant_pass(still, f0), still)                               # somebody who stands is left alone


def test_the_handler_sizes_his_man_up_and_the_defender_answers_later():
    play, tr, n = swing()
    out = GD.paths(play, tr, n)
    o, x = out['O1'] - tr['O1'], out['X1'] - tr['X1']
    assert 0.20 < np.linalg.norm(o, axis=1).max() <= 0.32 and np.linalg.norm(x, axis=1).max() <= 0.36
    assert np.linalg.norm(o[180:186], axis=1).max() < 0.03                                  # the pass leaves from where the play says
    lag = [np.corrcoef(o[10:130, 0], x[10 + k:130 + k, 0])[0, 1] for k in range(0, 30)]
    assert 8 <= int(np.argmax(lag)) <= 18 and max(lag) > 0.9                               # 0.13 to 0.30 s after him
    d = np.linalg.norm(out['O1'] - out['X1'], axis=1)
    assert d[:170].min() > 0.95


def test_nobody_waits_like_his_neighbour_or_like_a_statue():
    play, tr, n = swing()
    out = GD.paths(play, tr, n)
    a, b = out['O3'] - tr['O3'], out['O2'] - tr['O2']
    assert 0.05 < np.linalg.norm(a, axis=1).max() < 0.22
    assert 0.05 < np.linalg.norm(b[:120], axis=1).max() < 0.22
    assert np.linalg.norm(b[214:219], axis=1).max() < 0.03                                 # he catches where the play says
    va, vb = np.linalg.norm(np.diff(a, axis=0), axis=1)[:130], np.linalg.norm(np.diff(b, axis=0), axis=1)[:130]
    assert np.corrcoef(va, vb)[0, 1] < 0.6


def test_same_play_same_paths():
    play, tr, n = swing()
    a, b = GD.paths(play, tr, n), GD.paths(copy.deepcopy(play), {k: v.copy() for k, v in tr.items()}, n)
    assert all(np.array_equal(a[k], b[k]) for k in tr)


def test_a_defender_keeps_a_metre_to_the_ball_handler():
    play, tr, n = swing()
    tr['X1'] = way(n, (0, 0, 8.0 - 0.95))
    team = {p['id']: p['team'] for p in play['players']}
    out = {k: v.copy() for k, v in tr.items()}
    GD.keep_room(play, out, team, (), n)
    d = np.linalg.norm(out['O1'] - out['X1'], axis=1)
    assert d[20:170].min() > 1.02 and np.linalg.norm(out['X1'] - tr['X1'], axis=1).max() <= 0.121
    assert np.array_equal(out['X3'], tr['X3']) and np.array_equal(out['O1'], tr['O1'])


def test_two_defenders_do_not_stand_on_each_others_feet():
    play, tr, n = swing()
    tr['X3'] = tr['X2'][:1] + [0.0, -0.72] + 0 * tr['X2']                                    # beside X2, farther from the ball
    team = {p['id']: p['team'] for p in play['players']}
    out = {k: v.copy() for k, v in tr.items()}
    GD.keep_room(play, out, team, (), n)
    assert np.linalg.norm(out['X2'] - out['X3'], axis=1)[20:150].min() > 0.86
    m2, m3 = (np.linalg.norm(out[k] - tr[k], axis=1)[20:150].max() for k in ('X2', 'X3'))
    assert m2 <= 0.19 and m3 <= 0.19
    tr['X2'] = way(n, (0.5, -2.0, 3.2), (2.5, 5.0, 3.2))                                  # one runs past the other: the one who stands gives way
    out = {k: v.copy() for k, v in tr.items()}
    GD.keep_room(play, out, team, (), n)
    m2, m3 = (np.linalg.norm(out[k] - tr[k], axis=1)[40:140].max() for k in ('X2', 'X3'))
    assert m3 > 4 * m2 and 0.03 < m3 <= 0.19


def test_a_hand_is_near_the_ball_and_never_in_it():
    n = 60
    S = np.tile([0.0, 0.0, 1.4], (n, 1))
    ball = np.stack([np.full(n, 0.55), np.linspace(-0.3, 0.3, n), np.full(n, 1.2)], 1)
    aim = ball - S
    share = np.linalg.norm(aim, axis=1) / 0.62
    w, s = GD.off_ball(S, aim, np.clip(share - 0.1, 0, 0.96), 0.62, ball)
    palm = S + w * (s * 0.62 + 0.09)[:, None]
    assert np.linalg.norm(palm - ball, axis=1).min() > 0.24
    far = ball + [0, 3.0, 0]
    w2, s2 = GD.off_ball(S, aim, np.full(n, 0.7), 0.62, far)
    assert np.array_equal(w2, aim) and np.allclose(s2, 0.7)                                # nothing changes away from the ball


def test_nobody_without_the_ball_moves_like_a_dribbler():
    tab = QY.tag_table(np.array([FREE, BALL, DEF, BALL | FREE, BALL | DEF]))
    for k in ('def', 'stance', 'defrun', 'free', 'ready', 'relax', 'screen'):
        assert tab[k][1] >= QY.NOBALL and tab[k][3] >= QY.NOBALL and tab[k][4] >= QY.NOBALL, k
        assert min(tab[k][0], tab[k][2]) < 10
    assert tab['drib'][1] == 0


# ------------------------------------------------------------------------------------------------ finished plays

_cache = {}
OPEN = {('gev2-zone23', 'late: close-out of X5 to O5 at 3.38 s'), ('gev2-zone23', 'low hands: close-out of X3 to O4 at 5.42 s')}     # not solved, V2 has both


def load(p):
    if p not in _cache:
        with open(os.path.join(REPO, 'template', 'tactical', 'plays', p + '.json')) as f:
            play = json.load(f)
        A = Anim.load(os.path.join(ANIM, p + '.anim.json'))
        _cache[p] = (A, play, judge(A, play))
    return _cache[p]


@pytest.mark.skipif(not PLAYS, reason='no finished V2.1 plays (GEV2_ANIM)')
@pytest.mark.parametrize('p', PLAYS)
def test_the_defence_of_the_plays(p):
    """stance, hands and eyes. Allowed (and still written by the judge): a man who is held up by a screen comes late to his close-out, and up to a tenth of his
    frames at the contact are the ones of V2 (query.struck)"""
    A, play, j = load(p)
    team = {x['id']: x['team'] for x in play['players']}
    hit = {s['on'] for s in j['screens']}
    bad = [a for a in j['alerts'] if (p, a) not in OPEN and not any(f'close-out of {k} ' in a or a == f'ball clip: {k}' for k in hit)]
    assert not bad
    for d in j['defence']:
        assert d['clip'] <= (0.10 if d['who'] in hit else 0.02) and d['low'] < 0.35 and d['look'] < 40, d
    for h in j['helpers']:
        assert h['hip'] < 0.90 and h['hand'] > -0.35 and h['head'] < 45, h
    for w in j['waiting']:
        assert w['knee'] >= 40 and w['moves'] >= 0.06, w
    assert set(team.values()) == {'O', 'X'}


@pytest.mark.skipif('gev2-rotation' not in PLAYS, reason='no finished V2.1 plays (GEV2_ANIM)')
def test_the_judge_sees_a_tired_defence():
    A, play, j = load('gev2-rotation')
    assert not j['alerts'] and any(h['who'] == 'X4' for h in j['helpers']) and len(j['closeouts']) == 2
    B = copy.deepcopy(A)
    p = B.players['X4']
    Rg = Rig.get(p.rig)
    for b in ('upperarm', 'forearm', 'hand'):                                             # arms that hang, legs of a walk
        for s in 'LR':
            i = Rg.index[f'{b}.{s}']
            p.q[:, i] = Rg.R[i]
    for i in range(p.q.shape[1]):
        if Rg.names[i].split('.')[0] in ('spine', 'chest'):
            p.q[:, i] = Rg.R[i]
    p.hips[:, 2] = Rg.head[0][2] * p.sc
    bad = judge(B, play)['alerts']
    assert any('low hands' in a and 'X4' in a for a in bad)
