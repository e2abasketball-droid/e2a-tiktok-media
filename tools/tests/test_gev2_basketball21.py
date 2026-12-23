"""E2A Graphics Engine V2.1: the judges of the game against the owner's list of faults. Real plays, one fault put into each; the clean plays must stay silent.

    python3 -m pytest -q tools/tests/test_gev2_basketball21.py
    python3 tools/tests/test_gev2_basketball21.py            the table: fault, judge, found or not, false alarms on the clean plays

Cases with bodies need the baked bodies of the plays (GEV2_ANIM, folders separated by ":") and are left out without them."""
import copy
import json
import os
import shutil
import sys
import tempfile

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'tools', 'gev2', 'qc'), os.path.join(REPO, 'tools')]
import judge_basketball21 as BB  # noqa: E402
import judge_bodies as JB  # noqa: E402
import judge_game as JG  # noqa: E402
from anim import Anim  # noqa: E402
from gev2.ball import validate as BV  # noqa: E402

PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
DIRS = os.environ.get('GEV2_ANIM', '/tmp/gev2/anim').split(':')
NEW = ('gev2-rotation-b', 'gev2-spain-dunk-b', 'gev2-iso-b')
OLD = ('gev2-rotation', 'gev2-spain', 'gev2-hammer', 'gev2-zone23', 'gev2-iso')
play = lambda i: json.load(open(os.path.join(PLAYS, i + '.json')))                                      # noqa: E731
codes = lambda F: {f['code'] for f in F if f['level'] in ('FAIL', 'WARN')}                               # noqa: E731
_A = {}


def path(i):
    return next((os.path.join(d, i + '.anim.json') for d in DIRS if os.path.exists(os.path.join(d, i + '.anim.json'))), None)


def bodies(i):
    f = path(i)
    if f and i not in _A:
        _A[i] = Anim.load(f)
    return copy.deepcopy(_A[i]) if f else None


# ------------------------------------------------------------------------------------------------ faults in the play file
def ev(p, kind, n=0):
    return [e for e in p['ball'] if e['type'] == kind][n]


def two_balls(p):
    q = ev(p, 'pass')
    next(e for e in p['ball'] if e['type'] == 'hold' and e['player'] == q['from'] and abs(e['to'] - q['t0']) < 0.05)['to'] += 0.4


def stolen(p):
    q = ev(p, 'pass')
    next(e for e in p['ball'] if e['type'] == 'hold' and e['from'] >= q['t1'] - 0.05)['player'] = 'O1'


def nobody(p):
    q = ev(p, 'pass')
    next(e for e in p['ball'] if e['type'] == 'hold' and abs(e['to'] - q['t0']) < 0.05)['to'] -= 0.3


def carried(p):
    ev(p, 'hold')['dribble'] = False


def outside(p):
    for w in p['tracks']['O5']:
        w[1] -= 1.4


def bullet(p):
    q = ev(p, 'pass')
    d = 0.6 * (q['t1'] - q['t0'])
    q['t1'] -= d
    next(e for e in p['ball'] if e['type'] == 'hold' and e['from'] > q['t0'])['from'] -= d


def late_clock(p):
    p['shotClock'] = 4


def statues(p):
    for o in ('O1', 'O3', 'O4'):
        p['tracks'][o] = [[0, *p['tracks'][o][0][1:3]], [p['duration'], *p['tracks'][o][0][1:3]]]


def moving_screen(p):
    """the screener arrives only when the defender is already there"""
    s = next(q for q in p['gev2']['screens'] if q['kind'] == 'ball')
    for w in p['tracks'][s['who']]:
        if 0.3 < w[0] <= s['set'] + 0.05:
            w[0] = round(w[0] + 0.65, 3)
    p['tracks'][s['who']].sort(key=lambda w: w[0])


FILE = [  # name of the owner's list, play, fault, code the judge has to say, judge
    ('balón duplicado', 'gev2-rotation-b', two_balls, 'two balls', BB.of_play),
    ('pérdida de posesión sin causa', 'gev2-rotation-b', stolen, 'possession', BB.of_play),
    ('nadie tiene el balón', 'gev2-rotation-b', nobody, 'nobody has the ball', BB.of_play),
    ('avanzar sin botar', 'gev2-rotation-b', carried, 'ball carried', BB.of_play),
    ('jugador fuera de la pista', 'gev2-rotation-b', outside, 'out of the court', BB.of_play),
    ('pase imposible (demasiado rápido)', 'gev2-rotation-b', bullet, 'impossible pass', BB.of_play),
    ('tiro después de la posesión', 'gev2-rotation-b', late_clock, 'shot clock', BB.of_play),
    ('atacantes parados', 'gev2-rotation-b', statues, 'stands still', BB.of_play),
    ('bloqueo ilegal (llega en movimiento)', 'gev2-spain-dunk-b', moving_screen, 'illegal screen', lambda p: JG.tactics_of(p)[0]),
]


# ------------------------------------------------------------------------------------------------ faults in the bodies
def shift(A, k, x, y, t0=0.0, t1=99.0):
    a, b = int(t0 * A.fps), int(min(A.n, t1 * A.fps))
    A.players[k].hips[a:b] += [x, y, 0]


def line_foot(A, p):
    s = ev(p, 'shot')
    c = np.median(A.joints(s['player'])['toeL'][:, :2][int(s['t0'] * 60) - 20:int(s['t0'] * 60)], axis=0) - BB.HOOP
    shift(A, s['player'], *(-0.75 * c / np.linalg.norm(c)))


def touch_line(A, p):
    shift(A, 'O4', 0.62, 0)


def straight(A, p):
    a, b = int(p['marks']['help.set'] * 60), int(p['marks']['kick.release'] * 60)
    A.players['X4'].hips[a:b + 1, 2] = 0.985 * BB.height(A, 'X4')


def low_hands(A, p):
    J = A.joints
    A.joints = lambda k: {**J(k), **({f'wr{s}': J(k)[f'sh{s}'] - [0, 0, 0.35] for s in 'LR'} if k == 'X4' else {})}


def rocket(A, p):
    q = ev(p, 'pass')
    a, b = int(q['t0'] * 60), int(q['t1'] * 60)
    x = A.ball.pos.copy()
    A.ball.pos[a:b] = x[a] + (x[b] - x[a]) * np.clip(np.arange(b - a) / (0.45 * (b - a)), 0, 1)[:, None]


def inside(A, p):
    d = A.players['O2'].hips - A.players['X4'].hips
    a, b = int(p['marks']['help.set'] * 60), int(p['marks']['kick.release'] * 60)
    A.players['X4'].hips[a:b, :2] += 0.85 * d[a:b, :2]


def skate(A, p):
    n = np.arange(A.n)
    A.players['O5'].hips[:, 1] += 0.12 * np.clip((n - 10) / 45, 0, 1)


def ball_through(A, p):
    q = ev(p, 'pass', 1)                                  # the chest pass: the overhead one flies above everybody
    f = int(0.5 * (q['t0'] + q['t1']) * 60)
    x = A.ball.pos[f] - A.joints('X1')['chest'][f]
    shift(A, 'X1', x[0], x[1])


def no_dribble(A, p):
    a = int(1.2 * 60)
    J = A.joints('O2')
    A.ball.pos[a:a + 90] = J['palmL'][a:a + 90] + [0.0, 0.0, 0.03]


bb = lambda A, p: BB.of_bodies(A, p)[0]                                                                  # noqa: E731
bv = lambda A, p: [{'level': 'FAIL' if f['level'] == 'ERROR' else f['level'], 'code': f['code']} for f in BV.validate(A, p)['findings']]     # noqa: E731
BODY = [
    ('distancia incorrecta (triple pisando la línea)', 'gev2-rotation-b', line_foot, 'foot on the line', bb),
    ('balón fuera (pisa la banda con el balón)', 'gev2-rotation-b', touch_line, 'ball out of bounds', bb),
    ('defensor mal colocado (ayuda de pie)', 'gev2-rotation-b', straight, 'upright helper', bb),
    ('defensor mal colocado (manos abajo)', 'gev2-rotation', low_hands, 'hands down', bb),
    ('pase imposible (vuela demasiado rápido)', 'gev2-rotation-b', rocket, 'impossible pass', bb),
    ('pase a través de un cuerpo', 'gev2-rotation-b', ball_through, 'PENETRATION', bv),
    ('balón pegado a la mano al correr', 'gev2-rotation-b', no_dribble, 'RHYTHM', bv),
    ('cuerpos atravesados', 'gev2-rotation-b', inside, 'through each other', lambda A, p: JB.through(A)),
    ('deslizamiento de pies', 'gev2-rotation-b', skate, 'slide', lambda A, p: JB.feet(A)[0]),
]


def ring_off(i):
    """rings that do not stand on the feet: the same bodies, feet 25 cm to the side (hips alone do not shake a ring: its path is smoothed)"""
    A, d = bodies(i), tempfile.mkdtemp()
    for q in A.players.values():
        q.feet[..., 0] += 0.25
    A.save(os.path.join(d, i + '.anim.json'))
    try:
        return BB.steady(os.path.join(d, i + '.anim.json'))
    finally:
        shutil.rmtree(d)


# ------------------------------------------------------------------------------------------------ tests
@pytest.mark.parametrize('name,i,fault,code,judge', FILE, ids=[c[2].__name__ for c in FILE])
def test_fault_in_the_play_is_found(name, i, fault, code, judge):
    p = play(i)
    assert code not in codes(judge(copy.deepcopy(p)))
    fault(p)
    assert code in codes(judge(p)), name


@pytest.mark.parametrize('i', NEW)
def test_the_new_plays_are_clean(i):
    assert not codes(BB.of_play(play(i)))


def test_the_old_rotation_shows_the_men_who_stand_still():
    F = [f for f in BB.of_play(play('gev2-rotation')) if f['code'] == 'stands still']
    assert len(F) == 1 and 'O1, O3' in F[0]['text']


@pytest.mark.parametrize('name,i,fault,code,judge', BODY, ids=[c[2].__name__ for c in BODY])
def test_fault_in_the_bodies_is_found(name, i, fault, code, judge):
    A, p = bodies(i), play(i)
    if A is None:
        pytest.skip('no baked bodies of ' + i)
    before = [f['code'] for f in judge(A, p) if f['level'] in ('FAIL', 'WARN')].count(code)
    fault(A, p)
    assert [f['code'] for f in judge(A, p) if f['level'] in ('FAIL', 'WARN')].count(code) > before, name


@pytest.mark.skipif(not shutil.which('node'), reason='needs node')
def test_a_ring_beside_the_feet_is_found():
    i = next((i for i in NEW + OLD if bodies(i) is not None), None)
    if i is None:
        pytest.skip('no baked bodies')
    good, bad = BB.steady(path(i)), ring_off(i)
    assert good['off_cm'] < BB.RING_OFF and good['ring_acc'] < BB.RING_ACC
    assert bad['off_cm'] > BB.RING_OFF


def table():
    print('| Fallo de la lista | Caso | Lo encuentra | Código |\n|---|---|---|---|')
    hit = n = 0
    for L, kind in ((FILE, 'jugada'), (BODY, 'cuerpos')):
        for name, i, fault, code, judge in L:
            p, A = play(i), bodies(i) if kind == 'cuerpos' else None
            if kind == 'cuerpos' and A is None:
                print(f'| {name} | {i} | sin cuerpos | {code} |')
                continue
            a = (A, p) if A is not None else (p,)
            before = [f['code'] for f in judge(*copy.deepcopy(a))].count(code)
            fault(*a)
            ok = [f['code'] for f in judge(*a)].count(code) > before
            n, hit = n + 1, hit + ok
            print(f'| {name} | {i} ({fault.__name__}) | {"sí" if ok else "NO"} | {code} |')
    r = ring_off('gev2-rotation-b') if path('gev2-rotation-b') and shutil.which('node') else None
    if r:
        ok = r['off_cm'] > BB.RING_OFF
        n, hit = n + 1, hit + ok
        print(f'| anillo fuera de los pies | gev2-rotation-b (ring_off) | {"sí" if ok else "NO"} | unstable ring |')
    print(f'\n{hit} de {n} encontrados. Jugadas limpias:')
    for i in NEW + OLD:
        p, A = play(i), bodies(i)
        F = BB.of_play(p) + (BB.of_bodies(A, p)[0] if A is not None else [])
        print(f'  {i}: {len(F)} avisos' + ''.join(f'\n     {f["level"]} {f["code"]}: {f["text"]}' for f in F) + ('' if A is not None else ' (sin cuerpos)'))


if __name__ == '__main__':
    table()
