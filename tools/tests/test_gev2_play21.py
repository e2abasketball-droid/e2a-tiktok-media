"""E2A Graphics Engine V2.1: one file per play (tools/gev2/play21.py). The examples are understood and give a play that passes; a wrong file is answered in one clear sentence.

    python3 -m pytest -q tools/tests/test_gev2_play21.py"""
import copy
import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'tools', 'gev2'), os.path.join(REPO, 'tools', 'gev2', 'tactics')]
import play21 as P  # noqa: E402
import scenario as SC  # noqa: E402

KIT = os.path.join(REPO, 'docs', 'graphics-engine-v2', 'kit')
ONE, TWO = os.path.join(KIT, 'jugada.json'), os.path.join(KIT, 'jugada-2.json')
CASES = [(ONE, None), (ONE, 'te-persigue'), (TWO, None)]


def act(d, i):
    return next(a for a in d['actions'] if a['id'] == i)


@pytest.mark.parametrize('f,o', CASES)
def test_examples_are_understood_and_pass(f, o):
    d = P.read(f)
    d = P.option(d, o) if o else d
    assert P.check(d) == []
    spec = P.scenario_of(d)
    play, _ = SC.build(spec)
    rep = SC.validate(play, spec)
    assert rep['ok'], SC.summary(rep)
    assert play['shotClock'] == d['possession']['shotClock']


WRONG = [
    (lambda d: d.pop('name'), 'Falta "name"'),
    (lambda d: d.update(playrs=1), '¿Querías decir "players"?'),
    (lambda d: d.update(id='Mi Jugada'), 'gev2-mi-jugada'),
    (lambda d: d['players'].pop('X3'), 'Falta el jugador X3'),
    (lambda d: d['players']['O3'].update(at=[8.2, 5]), 'O3 empieza fuera de la pista'),
    (lambda d: d['players']['O2'].update(at=[0.5, 9.0]), 'O1 y O2 empiezan a 0.4 m'),
    (lambda d: d['players']['X4'].update(guards='O2'), 'Nadie defiende a O4'),
    (lambda d: d['possession'].update(ball='X1'), 'possession.ball'),
    (lambda d: d['possession'].update(shotClock=30), 'de 0 a 24'),
    (lambda d: d['possession'].update(hands={'O1': 'derecha'}), 'La mano de O1'),
    (lambda d: act(d, 'shot').update(do='shot'), '¿Querías decir "shoot"?'),
    (lambda d: act(d, 'pnr').pop('on'), 'le falta "on"'),
    (lambda d: act(d, 'roll').update(path=[[9, 4]]), 'sale de la pista'),
    (lambda d: act(d, 'roll').update(paht=1), '¿Querías decir "path"?'),
    (lambda d: d['timing']['start'].update(use='prn.set+0.2'), '¿Querías decir "pnr"?'),
    (lambda d: d['timing']['start'].update(use='shot.release'), 'más abajo en la lista'),
    (lambda d: d['defence'].update(ball_screen='dorp'), 'defence.ball_screen'),
    (lambda d: d['look'].update(kits='e2a-blanca'), '¿Querías decir "e2a-blanco"?'),
    (lambda d: d['look']['court'].update(wood='clearmaple'), '¿Querías decir "clearMaple"?'),
    (lambda d: d['look']['court'].update(key='#0F5'), 'seis cifras'),
    (lambda d: d['camera'].update(profile='instagram'), '"social" o "tactical"'),
    (lambda d: d['texts'].update(hook=['a', 'b', 'c']), 'dos líneas'),
]


@pytest.mark.parametrize('n', range(len(WRONG)))
def test_a_wrong_file_is_answered_in_one_sentence(n):
    d = P.read(ONE)
    WRONG[n][0](d)
    F = P.check(d)
    assert any(WRONG[n][1] in f for f in F), F
    assert len(F) <= 3, F


def test_faults_that_only_the_play_shows(tmp_path):
    """an illegal screen, a clock that is over and a check that is not true stop the run before any body is calculated; the library keeps clean"""
    def stop(change):
        d = P.read(ONE)
        d['id'] = 'gev2-prueba-parada'
        change(d)
        f = tmp_path / 'j.json'
        f.write_text(json.dumps(d))
        r = subprocess.run([sys.executable, os.path.join(REPO, 'tools/gev2/play21.py'), str(f), '--out', str(tmp_path / 'out'), '--until', 'play'], capture_output=True, text=True)
        assert r.returncode == 1 and 'Traceback' not in r.stderr, r.stderr
        assert not (P.PLAYS / 'gev2-prueba-parada.json').exists()
        return r.stdout
    assert 'El bloqueo de O5 a X1 es falta' in stop(lambda d: d['timing']['start'].update(use='pnr.set-0.6'))
    assert 'la posesión se acaba antes' in stop(lambda d: d['possession'].update(shotClock=2))
    assert 'La jugada no cumple' in stop(lambda d: d['checks'][1].update(min=4.0))
    assert 'no existe en la jugada' in stop(lambda d: d['texts']['lines'][0].update(at='usar.start'))


def test_a_play_of_somebody_else_is_never_overwritten(tmp_path):
    d = P.read(ONE)
    d['id'] = 'gev2-spain'
    f, lib = tmp_path / 'j.json', P.PLAYS / 'gev2-spain.json'
    f.write_text(json.dumps(d))
    before = lib.read_bytes()
    r = subprocess.run([sys.executable, os.path.join(REPO, 'tools/gev2/play21.py'), str(f), '--out', str(tmp_path / 'out'), '--until', 'play'], capture_output=True, text=True)
    assert r.returncode == 1 and 'Ya existe una jugada "gev2-spain"' in r.stdout and lib.read_bytes() == before


def test_second_option_keeps_the_first_part():
    d = P.read(ONE)
    o = P.option(copy.deepcopy(d), 'te-persigue')
    assert o['actions'][0] == d['actions'][0] and o['id'] == d['id'] + '-te-persigue' and o['defence'] == {'ball_screen': 'drop', 'on_ball': 'over'}
    with pytest.raises(P.Fault, match='Tiene: te-persigue'):
        P.option(d, 'otra')


def test_seconds_of_the_film():
    slots = [(0.0, {'time': [[0, 1.0], [2, 2.0]], 'duration': 2}), (2.0, {'time': [[0, 2.0], [1, 3.0]], 'duration': 1})]
    assert P.Run.seconds(slots, 1.5) == pytest.approx(1.0) and P.Run.seconds(slots, 2.5) == pytest.approx(2.5) and P.Run.seconds(slots, 9) is None


@pytest.mark.parametrize('extra,judged', [('', True), ('--range 0-44', False)])
def test_a_piece_of_the_film_is_not_judged_as_the_whole_film(tmp_path, monkeypatch, extra, judged):
    """the exporter is replaced here (no browser in the tests): what is checked is the order of the last step"""
    class A:
        out, force, final, bundle, export = str(tmp_path), False, False, None, extra
    r = P.Run(ONE, P.read(ONE), A)
    calls = []

    def sh(cmd, **k):
        calls.append([str(c) for c in cmd])
        if 'scripts/gev2-export.mjs' in calls[-1]:
            r.film.write_bytes(b'0' * 10)
    monkeypatch.setattr(r, 'sh', sh)
    monkeypatch.setattr(r, 'judges', lambda name, film: calls.append(['judges', str(film)]) or {'verdict': 'PASS'})
    text = r.make_film()
    assert [c[1] for c in calls[:2]] == ['scripts/gev2-bundle.sh', 'scripts/gev2-export.mjs'] and calls[1][5:7] == ['draft', '--serve']
    assert (calls[-1][0] == 'judges') == judged and ('solo un trozo' in text) != judged
