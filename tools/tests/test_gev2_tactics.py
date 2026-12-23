"""E2A Graphics Engine V2 / tactics: positive and negative tests (about 25 s).  python3 -m pytest -q tools/tests/test_gev2_tactics.py"""
import copy
import json
import os
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
TAC = os.path.join(ROOT, 'tools', 'gev2', 'tactics')
PLAYS = os.path.join(ROOT, 'template', 'tactical', 'plays')
sys.path.insert(0, TAC)
import intel as IN  # noqa: E402
import scenario as SC  # noqa: E402
import screens as SCR  # noqa: E402
import spacing as SP  # noqa: E402
from geo import HOOP, unit  # noqa: E402

IDS = ['gev2-iso', 'gev2-rotation', 'gev2-hammer', 'gev2-spain', 'gev2-zone23']
_cache = {}


def spec(i):
    return json.load(open(os.path.join(TAC, 'scenarios', i + '.json')))


def play(i):
    return json.load(open(os.path.join(PLAYS, i + '.json')))


def built(key, s=None):
    if key not in _cache:
        s = s or spec(key)
        p, R = SC.build(s)
        _cache[key] = (p, R, SC.validate(p, s))
    return _cache[key]


def events(p, kind=None):
    it = IN.analyse(p)
    return [e for e in it['events'] if kind is None or e['type'] == kind]


# ------------------------------------------------------------------ small specs for the coverages and screens the benchmark plays do not use
FIVE = {'X1': {'guards': 'O1'}, 'X2': {'guards': 'O2'}, 'X3': {'guards': 'O3'}, 'X4': {'guards': 'O4'}, 'X5': {'guards': 'O5'}}


def small(off, acts, dur=5.4, ball='O1', live=False, cov=None):
    return {'id': 't', 'title': 't', 'concept': 't', 'duration': dur, 'ball': ball, 'live': live, 'offence': {o: {'at': p} for o, p in off.items()},
            'defence': copy.deepcopy(FIVE), 'coverage': {'scheme': 'man', **(cov or {})}, 'actions': acts}


def pnr(use=((-2.2, 7.5, 3.6), (-2.6, 6.6)), roll=((0.6, 6.0), (0.8, 4.4)), pace=4.2, extra=(), dur=5.4, **cov):
    return small({'O1': [0.3, 9.3], 'O5': [-2.6, 5.9], 'O2': [-6.3, 5.6], 'O3': [6.85, 1.35], 'O4': [-6.85, 1.35]}, [
        {'id': 'pnr', 'who': 'O5', 'do': 'screen', 'kind': 'ball', 'on': 'X1', 'for': 'O1', 'near': [-0.5, 8.1], 'via': [[-1.9, 7.2]], 'start': 0.35, 'exit': 'roll', 'toward': [-2.9, 6.6],
         'leave': 'use.shoulder+0.3'},
        {'id': 'use', 'who': 'O1', 'do': 'use', 'screen': 'pnr', 'start': 'pnr.set+0.22', 'path': [list(p) for p in use], 'pace': pace},
        {'id': 'roll', 'who': 'O5', 'do': 'roll', 'start': 'use.shoulder+0.3', 'path': [list(p) for p in roll], 'pace': 4.6}, *extra], dur, live=True, cov=cov)


COVER = {
    'drop': pnr(ball_screen='drop'),
    'under': pnr(ball_screen='drop', on_ball='under'),
    'switch': pnr(ball_screen='switch'),
    'hedge': pnr(((-2.5, 8.75, 3.0), (-3.7, 8.5)), ((0.2, 6.2), (0.6, 4.6)), 3.4, ball_screen='hedge'),
    'show': pnr(((-2.5, 8.75, 3.0), (-3.7, 8.5)), ((0.2, 6.2), (0.6, 4.6)), 3.4, ball_screen='show'),
    'blitz': pnr(((-2.3, 9.2, 2.6), (-2.9, 9.8)), ((-0.4, 6.4), (-0.3, 5.4)), 3.0,
                 [{'id': 'out', 'do': 'pass', 'from': 'O1', 'to': 'O5', 'style': 'overhead', 'speed': 8, 'start': 'use.end+0.25'}], ball_screen='blitz'),
    'deny': pnr(ball_screen='drop', one_pass='deny'),
}
SCREEN = {
    'down': small({'O1': [0.6, 8.8], 'O3': [-3.3, 1.5], 'O5': [-1.5, 6.2], 'O2': [6.4, 5.4], 'O4': [6.85, 1.35]}, [
        {'id': 'pin', 'who': 'O5', 'do': 'screen', 'kind': 'down', 'on': 'X3', 'for': 'O3', 'near': [-2.6, 3.4], 'start': 0.3, 'want': [-4.0, 4.9], 'leave': 'cut.shoulder+0.45', 'exit': 'slip'},
        {'id': 'cut', 'who': 'O3', 'do': 'use', 'screen': 'pin', 'start': 'pin.set+0.25', 'path': [[-5.3, 6.5]], 'pace': 4.6},
        {'id': 'p1', 'do': 'pass', 'from': 'O1', 'to': 'O3', 'style': 'chest', 'catch': 'cut.end+0.05'},
        {'id': 'shot', 'who': 'O3', 'do': 'shoot', 'start': 'p1.catch+0.65'}]),
    'flare': small({'O1': [3.4, 8.4], 'O2': [-0.9, 8.7], 'O5': [-1.6, 5.4], 'O3': [6.85, 1.35], 'O4': [-6.85, 1.35]}, [
        {'id': 'fl', 'who': 'O5', 'do': 'screen', 'kind': 'flare', 'on': 'X2', 'for': 'O2', 'near': [-2.2, 7.2], 'start': 0.3, 'want': [-4.3, 5.6], 'leave': 'cut.shoulder+0.5'},
        {'id': 'cut', 'who': 'O2', 'do': 'use', 'screen': 'fl', 'start': 'fl.set+0.25', 'path': [[-5.6, 6.3]], 'pace': 4.6},
        {'id': 'p1', 'do': 'pass', 'from': 'O1', 'to': 'O2', 'style': 'overhead', 'speed': 11, 'catch': 'cut.end+0.05'},
        {'id': 'shot', 'who': 'O2', 'do': 'shoot', 'start': 'p1.catch+0.65'}]),
    'stagger': small({'O1': [2.2, 8.6], 'O3': [3.4, 1.5], 'O5': [0.9, 5.4], 'O4': [-1.9, 6.6], 'O2': [6.6, 4.6]}, [
        {'id': 's1', 'who': 'O5', 'do': 'screen', 'kind': 'stagger', 'on': 'X3', 'for': 'O3', 'near': [1.3, 2.9], 'start': 0.3, 'want': [-0.5, 3.9], 'leave': 'c1.shoulder+0.45'},
        {'id': 's2', 'who': 'O4', 'do': 'screen', 'kind': 'stagger', 'on': 'X3', 'for': 'O3', 'spot': [-1.9, 4.5], 'start': 0.6, 'leave': 'c2.shoulder+0.45'},
        {'id': 'c1', 'who': 'O3', 'do': 'use', 'screen': 's1', 'start': 's1.set+0.25', 'path': [[-0.5, 3.75]], 'pace': 4.4},
        {'id': 'c2', 'who': 'O3', 'do': 'use', 'screen': 's2', 'start': 'c1.end', 'path': [[-4.6, 6.6]], 'pace': 4.6},
        {'id': 'p1', 'do': 'pass', 'from': 'O1', 'to': 'O3', 'style': 'chest', 'speed': 11, 'catch': 'c2.end+0.05'},
        {'id': 'shot', 'who': 'O3', 'do': 'shoot', 'start': 'p1.catch+0.65'}], 6.4),
    'elevator': small({'O1': [2.6, 8.6], 'O3': [0.0, 1.0], 'O5': [0.75, 5.6], 'O4': [-0.75, 5.6], 'O2': [6.6, 4.6]}, [
        {'id': 'g1', 'who': 'O4', 'do': 'screen', 'kind': 'elevator', 'on': 'X3', 'for': 'O3', 'spot': [-0.57, 5.5], 'start': 0.3, 'leave': 'cut.gate+0.9'},
        {'id': 'g2', 'who': 'O5', 'do': 'screen', 'kind': 'elevator', 'on': 'X3', 'for': 'O3', 'spot': [0.57, 5.5], 'start': 0.3, 'leave': 'cut.gate+0.9'},
        {'id': 'cut', 'who': 'O3', 'do': 'cut', 'start': 0.6, 'path': [[0.0, 3.6], [0.0, 5.6, None, 'gate'], [-1.2, 8.3]], 'pace': 4.8},
        {'id': 'p1', 'do': 'pass', 'from': 'O1', 'to': 'O3', 'style': 'chest', 'speed': 9, 'catch': 'cut.end+0.05'},
        {'id': 'shot', 'who': 'O3', 'do': 'shoot', 'start': 'p1.catch+0.65'}]),
    'handoff': small({'O5': [-1.4, 6.6], 'O1': [2.6, 8.4], 'O2': [-6.2, 4.4], 'O3': [6.85, 1.35], 'O4': [6.6, 4.9]}, [
        {'id': 'ho', 'who': 'O5', 'do': 'screen', 'kind': 'handoff', 'on': 'X2', 'for': 'O2', 'spot': [-1.7, 6.9], 'start': 0.3, 'use': 'go.start', 'leave': 'go.shoulder+0.4', 'exit': 'roll'},
        {'id': 'go', 'who': 'O2', 'do': 'use', 'screen': 'ho', 'start': 'ho.set+0.3', 'path': [[-0.4, 6.6], [0.2, 4.6]], 'pace': 4.6},
        {'id': 'dho', 'do': 'handoff', 'from': 'O5', 'to': 'O2', 'catch': 'go.shoulder'},
        {'id': 'shot', 'who': 'O2', 'do': 'pullup', 'start': 'go.end+0.3', 'contested': True}], ball='O5'),
}


# ================================================================== the five benchmark scenarios
@pytest.mark.parametrize('i', IDS)
def test_benchmark_passes(i):
    p, R, rep = built(i)
    assert rep['ok'], SC.summary(rep)
    assert not rep['lint']['errors']
    assert rep['vmax'] <= 6.5 and rep['amax'] <= 10.5                       # human, not only under the gate (7.5 / 22)
    assert rep['min_gap'][0] >= 0.5
    assert 6.0 <= p['duration'] <= 9.0
    assert not R['bumps']                                                   # nobody had to be pushed off an attacker's path
    assert all(e[0] if isinstance(e, (list, tuple)) else e['ok'] for e in rep['expected'])


@pytest.mark.parametrize('i', IDS)
def test_committed_files_are_the_engine_output(i):
    p, _, _ = built(i)
    assert json.loads(json.dumps(p)) == play(i), 'run scenario.py again'
    assert json.loads(json.dumps(IN.analyse(p))) == json.load(open(os.path.join(PLAYS, i + '.intel.json'))), 'run intel.py again'


def test_deterministic():
    a, b = SC.build(spec('gev2-rotation'))[0], SC.build(spec('gev2-rotation'))[0]
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


@pytest.mark.parametrize('i', IDS)
def test_reaction_delays_are_human(i):
    _, R, _ = built(i)
    for r in R['df'].log:
        assert 0.12 <= r['delay'] <= 0.25 + 1e-6, r


def test_nobody_moves_before_the_stimulus():
    """the low man of the rotation does not leave before the ball beats the first defender (no preset slide)"""
    p, R, _ = built('gev2-rotation')
    S = SP.State(p)
    t = R['marks']['beat']
    X, H = S.P['X4'], S.P['O2']
    ks = range(S.k(t + 0.12), S.k(t + 1.0))
    toward = [((S.V['X4'][k] * unit(H[k] - X[k]).conjugate()).real) for k in ks]
    assert max(abs(S.V['X4'][k]) for k in range(S.k(t - 0.6), S.k(t + 0.12))) < 1.2                  # waiting on the help side, only small steps
    assert max(toward) > 1.5                                                                       # then forward, at the ball


def test_helper_steps_up_to_the_ball_not_through_it():
    for i, h, o in (('gev2-iso', 'X4', 'O2'), ('gev2-rotation', 'X4', 'O2'), ('gev2-hammer', 'X4', 'O1')):
        S = SP.State(play(i))
        e = next(e for e in events(play(i), 'help_commit') if e['players'][0] == h)
        d = [abs(S.P[h][k] - S.P[o][k]) for k in range(S.k(e['t0']), S.k(e['t1']) + 1)]
        assert 0.6 <= min(d) < 2.0                                            # contains in front of him, never through the attacker


@pytest.mark.parametrize('i,who,on', [('gev2-hammer', 'O4', 'X2'), ('gev2-spain', 'O5', 'X1'), ('gev2-spain', 'O2', 'X5')])
def test_benchmark_screens_legal_and_they_hit(i, who, on):
    s = next(x for x in SCR.check(play(i)) if x['who'] == who and x['on'] == on)
    assert s['verdict'] == 'LEGAL' and s['set_for'] >= 0.2 and 0.55 <= s['distance'] <= 0.75 and s['moving'] <= 0.15


# ================================================================== coverages and screens
@pytest.mark.parametrize('how', list(COVER))
def test_coverages_stay_human_and_solid(how):
    p, R, rep = built('cov-' + how, COVER[how])
    assert rep['vmax'] <= 7.0 and rep['amax'] <= 15.5 and rep['min_gap'][0] >= 0.495, SC.summary(rep)
    assert all(s['verdict'] == 'LEGAL' for s in rep['screens'])


def test_drop_big_stays_between_ball_and_rim():
    p, R, _ = built('cov-drop', COVER['drop'])
    S = SP.State(p)
    k = S.k(R['marks']['use.shoulder'] + 0.5)
    B, D = S.P['O1'][k], S.P['X5'][k]
    assert 1.0 < abs(D - B) < 3.2 and abs(D - HOOP) < abs(B - HOOP) and SP.on_line(D, B) < 1.0


def test_switch_changes_the_men():
    p, R, _ = built('cov-switch', COVER['switch'])
    S = SP.State(p)
    k = S.k(R['marks']['use.shoulder'] + 0.7)
    assert abs(S.P['X5'][k] - S.P['O1'][k]) < 1.6 and abs(S.P['X1'][k] - S.P['O5'][k]) < abs(S.P['X1'][k] - S.P['O1'][k])
    ev = IN.analyse(p)['events']
    assert any(e['type'] == 'switch' for e in ev) and any(e['type'] == 'mismatch' for e in ev)


def test_blitz_is_a_double_team():
    p, _, _ = built('cov-blitz', COVER['blitz'])
    e = events(p, 'double_team')
    assert e and {'X1', 'X5'} <= set(e[0]['players'])
    assert not events(built('cov-drop', COVER['drop'])[0], 'double_team')


@pytest.mark.parametrize('kind', list(SCREEN))
def test_every_screen_kind_is_legal(kind):
    p, R, rep = built('scr-' + kind, SCREEN[kind])
    assert rep['ok'], SC.summary(rep)
    assert all(s['verdict'] == 'LEGAL' for s in rep['screens'])
    assert any(s['contact'] is not None for s in rep['screens'])


# ================================================================== negative: illegal screens
def shift(p, who, f):
    q = copy.deepcopy(p)
    q['tracks'][who] = [[k[0], *f(k)] for k in q['tracks'][who]]
    return q


def screen_of(p, who):
    return next(s for s in SCR.check(p) if s['who'] == who)


def dense(p, who, f, hz=25):
    """replace a track by samples of f(t, position)"""
    S = SP.State(p)
    q = copy.deepcopy(p)
    out = []
    for i in range(int(S.dur * hz) + 1):
        t = i / hz
        z = f(t, S.P[who][S.k(t)])
        out.append([round(t, 3), round(z.real, 4), round(z.imag, 4)])
    q['tracks'][who] = out
    return q


def test_moving_screen_is_illegal():
    p = play('gev2-spain')
    s = screen_of(p, 'O5')
    q = dense(p, 'O5', lambda t, z: z + 0.5j * min(1, max(0, t - s['contact'] + 0.1)) * (1 if t < s['end'] else 0))
    r = screen_of(q, 'O5')
    assert r['verdict'] == 'ILLEGAL' and any('moving' in x or 'not set' in x for x in r['problems'])


def test_screen_not_set_in_time_is_illegal():
    p = play('gev2-spain')
    s = screen_of(p, 'O5')
    S = SP.State(p)
    q = dense(p, 'O5', lambda t, z: S.P['O5'][S.k(max(0, t - (s['set_for'] - 0.05)))] if t < s['end'] - 0.1 else z)       # the same run, 0.5 s later
    r = screen_of(q, 'O5')
    assert r['verdict'] == 'ILLEGAL' and any('not set' in x for x in r['problems'])


def test_blind_screen_without_a_step_is_illegal():
    p = play('gev2-spain')
    s = screen_of(p, 'O2')
    S = SP.State(p)
    k = S.k(s['set'])
    to = unit(S.P['X5'][k] - S.P['O2'][k]) * (s['gap_at_set'] - 0.62)
    r = screen_of(shift(p, 'O2', lambda a: [a[1] + to.real, a[2] + to.imag]), 'O2')
    assert r['verdict'] == 'ILLEGAL'


def test_interpenetrating_screen_is_illegal():
    p = play('gev2-hammer')
    s = screen_of(p, 'O4')
    S = SP.State(p)
    k = S.k(s['contact'] + 0.1)
    to = unit(S.P['X2'][k] - S.P['O4'][k]) * 0.35
    r = screen_of(shift(p, 'O4', lambda a: [a[1] + to.real, a[2] + to.imag]), 'O4')
    assert r['verdict'] == 'ILLEGAL' and any('interpenetrate' in x for x in r['problems'])


def test_bodies_are_solid():
    s = pnr(roll=((0.6, 6.0), (0.8, 3.6)), dur=5.2, ball_screen='drop')          # the roller runs straight at the tagger
    p, R, rep = built('cov-collision', s)
    assert rep['min_gap'][0] >= 0.495 and R['bumps'] and any('runs into' in n for n in R['notes'])


# ================================================================== intel: the right events, and no event against the picture
def has(i, kind, **kv):
    for e in events(play(i), kind):
        if all((set(v) <= set(e['players'])) if k == 'players' else e.get(k) == v for k, v in kv.items()):
            return e
    raise AssertionError(f'{i}: no {kind} {kv}')


def test_intel_iso():
    a, h = has('gev2-iso', 'advantage', players=['O2', 'X2']), has('gev2-iso', 'help_commit', players=['X4', 'O2'])
    assert a['t0'] < h['t0'] + 0.35 and has('gev2-iso', 'decision')


def test_intel_rotation():
    p = play('gev2-rotation')
    a, h = has('gev2-rotation', 'advantage', players=['O2']), has('gev2-rotation', 'help_commit', players=['X4', 'O2'])
    w = [e for e in events(p, 'passing_window') if e['actual']]
    assert a['t0'] <= h['t0'] + 0.35 and len(w) == 2
    assert has('gev2-rotation', 'open_shooter', players=['O3']) and has('gev2-rotation', 'closeout', players=['X4', 'O3']) and has('gev2-rotation', 'rotation')


def test_intel_hammer_and_spain():
    s = has('gev2-hammer', 'screen_impact', players=['O4', 'X2'])
    assert abs(s['t0'] - screen_of(play('gev2-hammer'), 'O4')['contact']) < 0.12
    assert has('gev2-hammer', 'open_shooter', players=['O2']) and has('gev2-hammer', 'help_commit', players=['X4', 'O1'])
    assert has('gev2-spain', 'screen_impact', players=['O2', 'X5']) and has('gev2-spain', 'screen_impact', players=['O5', 'X1'])


def test_the_man_who_throws_the_lob_reads_it():
    """O1 throws before a helper gets to him: he still has one read, opened by the beaten defender, and the lob is valued where it is caught. A passer with a read of his own gets no second one"""
    for i in ('gev2-spain', 'gev2-spain-dunk'):
        E = json.load(open(os.path.join(PLAYS, i + '.intel.json')))['events']
        d = [e for e in E if e['type'] == 'decision' and e['players'] == ['O1']]
        lob = next(e for e in play(i)['ball'] if e['type'] == 'pass' and e.get('lob'))
        assert len(d) == 1 and d[0]['t1'] == pytest.approx(lob['t0'], abs=0.03) and d[0]['t1'] - d[0]['t0'] >= 0.3
        take = next(o for o in d[0]['geometry']['options'] if o['option'] == d[0]['geometry']['taken'])
        assert take['option'] == 'pass O5' and take['why'].startswith('overhead') and take['value'] == max(o['value'] for o in d[0]['geometry']['options']) > 0.3
    late = [e for e in json.load(open(os.path.join(PLAYS, 'gev2-hammer.intel.json')))['events'] if e['type'] == 'decision' and e['players'] == ['O1']]
    assert len(late) == 1 and 'is beaten and the window' not in late[0]['how']


def test_intel_zone():
    e = has('gev2-zone23', 'superiority')
    assert e['kind'] == 'overload' and e['geometry']


@pytest.mark.parametrize('i', IDS)
def test_events_have_the_contract(i):
    it = json.load(open(os.path.join(PLAYS, i + '.intel.json')))
    ts = [e['t0'] for e in it['events']]
    assert ts == sorted(ts) and not it.get('rejected') and IN.verify(play(i), it) == []
    for e in it['events']:
        assert {'id', 'type', 't0', 't1', 'players', 'geometry', 'score', 'text', 'how'} <= set(e)
        assert 0 <= e['t0'] <= e['t1'] <= it['duration'] and 0 <= e['score'] <= 1 and len(e['how']) > 20


def test_no_advantage_when_the_defender_stays_in_front():
    s = small({'O1': [0.3, 9.3], 'O2': [-6.3, 5.6], 'O3': [6.85, 1.35], 'O4': [-6.85, 1.35], 'O5': [6.4, 5.2]},
              [{'id': 'd', 'who': 'O1', 'do': 'dribble', 'path': [[1.6, 9.0], [2.6, 8.8]], 'start': 0.4, 'pace': 1.8}], 4.0, live=True)
    p, R, rep = built('no-adv', s)
    ev = {e['type'] for e in events(p)}
    assert 'beat' not in R['marks'] and not ev & {'advantage', 'help_commit', 'open_lane', 'double_team', 'breakdown'}


def test_a_defender_on_the_line_closes_the_window():
    p = play('gev2-hammer')
    w = next(e for e in events(p, 'passing_window') if e['actual'])
    a, b = w['players'][0], w['players'][1]
    S = SP.State(p)
    on = lambda f: (lambda t, z: S.P[a][S.k(t)] * (1 - f) + S.P[b][S.k(t)] * f if w['t0'] - 0.4 < t < w['t1'] + 0.9 else z)
    q = dense(dense(p, 'X3', on(0.09)), 'X4', on(0.95))                    # one hand in the passer's face, one body in front of the catcher
    left = [e for e in events(q, 'passing_window') if set(e['players'][:2]) == {a, b} and e['t0'] < w['t1'] and e['t1'] > w['t0']]
    assert not left, left


def fake(i, kind, players, t0, t1, geometry, **kv):
    return {'play': i, 'duration': play(i)['duration'], 'events': [{'id': 'fake', 'type': kind, 't0': t0, 't1': t1, 'players': players, 'geometry': geometry, 'score': 1, 'text': '', 'short': '', 'how': '', **kv}]}


def test_verify_refuses_invented_events():
    p = play('gev2-iso')
    S = SP.State(p)
    d = abs(S.P['X2'][S.k(1.0)] - S.P['O2'][S.k(1.0)])
    lies = [
        fake('gev2-iso', 'open_lane', ['O2'], 0.5, 1.5, {}),                                          # his defender stands in front of him
        fake('gev2-iso', 'open_shooter', ['O2', 'X2'], 1.0, 1.4, {'distance_m': d + 2.0}),              # he is not open
        fake('gev2-iso', 'double_team', ['O2', 'X2', 'X4'], 0.5, 1.0, {}),                             # one defender only
        fake('gev2-iso', 'empty_corner', [], 0.5, 1.5, {'corner': 'left'}),                            # both corners are taken
        fake('gev2-iso', 'empty_corner', [], 0.5, 1.5, {'corner': 'right'}),
        fake('gev2-iso', 'open_lane', ['O2'], 6.8, 9.5, {}),                                           # after the end of the play
    ]
    for f in lies:
        assert IN.verify(p, f), f['events'][0]


def test_verify_refuses_a_stretched_window():
    """take the real windows of the plays that a defender closes and stretch them over a time when the line is covered"""
    n = 0
    for i in IDS:
        p = play(i)
        it = IN.analyse(p)
        for e in it['events']:
            if e['type'] == 'passing_window' and e.get('closed_by'):
                f = copy.deepcopy(e)
                f['t1'] = min(it['duration'], round(e['t1'] + 0.6, 2))
                n += bool(IN.verify(p, {**it, 'events': [f]}))
    assert n >= 1


def test_scenario_language_errors_are_clear():
    s = spec('gev2-iso')
    s['actions'][1]['start'] = 'nothing.end+0.1'
    with pytest.raises(Exception):
        SC.build(s)


def test_the_example_in_the_document_works():
    import re
    doc = open(os.path.join(ROOT, 'docs', 'graphics-engine-v2', 'TACTICS_V2.md')).read()
    s = json.loads(re.search(r'```json\n(\{"id": "my-pnr".*?)```', doc, re.S).group(1))
    p, R = SC.build(s)
    rep = SC.validate(p, s)
    assert rep['ok'] and not R['bumps'], SC.summary(rep)


def test_a_late_man_stops_short_of_the_shooter():
    """coverage `closeout`: the man who comes too late ends his run outside the landing space, and he is still far away at the release"""
    s = spec('gev2-rotation')
    gap = lambda R, m, t: abs(R['rec'][m][round(t / SC.DT)] - R['ctx'].P['O3'][round(t / SC.DT)])   # noqa: E731
    p, R, rep = built('gev2-rotation')
    t = p['marks']['shot.release']
    assert gap(R, 'X4', t) > 1.6 and min(gap(R, 'X4', t + k * 0.1) for k in range(12)) > 1.45
    s['id'], s['coverage'] = 'rotation-close', {k: v for k, v in s['coverage'].items() if k != 'closeout'}
    q, Q, _ = built('rotation-close', s)
    assert gap(Q, 'X4', q['marks']['shot.release'] + 0.5) < 1.2                # without it he runs up to the shooter, as before
