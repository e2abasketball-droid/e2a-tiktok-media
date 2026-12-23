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


# ------------------------------------------------------------------------------------------------ the film (V2.1): pure functions on the four example plays, no bodies, no browser
FILES = ['jugada.json', 'jugada-2.json', 'jugada-blitz-a.json', 'jugada-blitz-b.json']


def case(f, **camera):
    """(file, play, events, the plan of its film) with the marks of the play file: the make is the mark, not the one of the bodies"""
    d = P.read(os.path.join(KIT, f))
    d['camera'].update(camera)
    play = json.loads((P.PLAYS / f'{d["id"]}.json').read_text())
    ev = json.loads((P.PLAYS / f'{d["id"]}.intel.json').read_text())['events']
    c, w = d['camera'], d['effects'] if isinstance(d['effects'], list) else []
    only = next((v['event'] for v in w if any(e['id'] == v.get('event') and e['type'] in P.WHY for e in ev)), None)
    at = P.Run.when(c['replay'], play['marks']) if c.get('replay') else None
    return d, play, ev, P.film_plan(play, ev, play['marks']['shot.make'], c['seconds'], 0.48, at, only)


@pytest.mark.parametrize('f', FILES)
def test_the_examples_are_understood(f):
    assert P.check(P.read(os.path.join(KIT, f))) == []


@pytest.mark.parametrize('f', FILES)
def test_the_montage_keeps_the_rules_of_every_film(f):
    d, play, ev, x = case(f)
    r, one, two = x['again'], x['live'], x['seconds']
    assert abs(one + two - d['camera']['seconds']) <= 0.5 and not x['why'], (one + two, x['why'])          # the length the file asks for
    (a, b), (c0, c1), T = x['play'], r['stop'], r['time']
    assert abs((b - a) - one) < 1e-3 and 0 <= a and b <= play['duration']                                   # the play once, at real speed, until the ball is through the net
    assert b > play['marks']['shot.make'] + 0.3
    assert c1 - c0 <= 1.2 and c1 - c0 <= 0.12 * (one + two + P.CARD) + 1e-6                                 # one stop, and little of the film stands still
    assert (one + r['real']) / (one + two) >= 0.6
    assert T[0][0] == 0 and T[-1][0] == pytest.approx(two, abs=1e-3) and all(p[0] < q[0] and p[1] <= q[1] for p, q in zip(T, T[1:]))
    assert 0.25 <= (x['stop'] - T[0][1]) / c0 <= 0.41                                                        # slow, not half slow
    assert not P.no_cut(play, ev, T[0][1]) and not P.no_cut(play, ev, b)                                     # no cut on a contact or with the ball in the air
    assert T[0][1] < x['stop'] < x['flight']['t0'] < T[-1][1]                                                # the last picture before the ball leaves, then it leaves


def test_the_replay_explains_why_the_shooter_is_free():
    """the man of the shooter has left him to help: that is the moment, not the first contact of the play"""
    for f, who in (('jugada-2.json', 'O4'), ('jugada-blitz-b.json', 'O4')):
        _, play, _, x = case(f)
        assert x['event']['type'] == 'help_commit' and x['event']['players'][2] == who and x['flight']['to'] == who
    _, _, _, x = case('jugada-blitz-a.json')                                                                 # its file asks for the double team
    assert x['event']['id'] == 'double_team-9'


def test_a_moment_can_be_named_in_the_file():
    _, play, _, x = case('jugada-blitz-b.json', replay='pocket.release-0.1')
    assert x['flight']['to'] == 'O5' and x['stop'] == pytest.approx(play['marks']['pocket.release'] - 0.1, abs=0.002) and x['event']['type'] == 'double_team'


@pytest.mark.parametrize('ask,word', [(24, 'la jugada entera dura'), (5, 'a la canasta pasan')])
def test_a_length_that_is_not_possible_is_said_in_one_sentence(ask, word):
    _, _, _, x = case('jugada-blitz-b.json', seconds=ask)
    assert f'pediste {ask} s' in x['why'] and word in x['why'] and x['why'].count('. ') == 0


def test_lines_get_their_place_and_their_time():
    d, play, _, x = case('jugada-blitz-b.json')
    L = [(P.Run.when(q['at'], play['marks']), q['text'], q.get('in')) for q in d['texts']['lines']]
    cues, lost, said = P.share_lines(L, x)
    assert not lost and said == 2 and [q[2] for q in cues] == [q[1] for q in L]
    assert all(a >= P.HOOK and b - a >= 1.0 for a, b, _ in cues) and all(p[1] <= q[0] for p, q in zip(cues, cues[1:])) and cues[-1][1] <= x['live'] + x['seconds']
    cues, _, said = P.share_lines([(t, s, 'play') for t, s, _ in L[:2]], x)                                  # the file decides
    assert said == 0 and all(b <= x['live'] for _, b, _ in cues)


def test_the_play_can_be_cut_once_at_a_catch():
    _, play, ev, x = case('jugada-blitz-b.json')
    ways = P.takes(play, ev, *x['play'])
    assert ways[0] == [] and ways[1] == [round(play['marks']['kick.catch'] + 0.08, 3)]
    A = {'duration': x['live'], 'time': [[0, x['play'][0]], [x['live'], x['play'][1]]], 'cam': {'beat': 'action'}, 'floor': [{'clip': [1.7, x['live'] - 0.2]}], 'vfx': []}
    S = P.split(A, ways[1])
    assert len(S) == 2 and sum(s['duration'] for s in S) == pytest.approx(x['live']) and S[0]['time'][-1][1] == S[1]['time'][0][1]
    assert all(s['time'][-1][1] - s['time'][0][1] == pytest.approx(s['duration'], abs=1e-3) for s in S) and all(0 <= s['floor'][0]['clip'][0] < s['floor'][0]['clip'][1] <= s['duration'] + 1e-6 for s in S)


def test_a_play_that_ends_before_the_shot_falls_says_that(tmp_path, monkeypatch):
    d = P.read(os.path.join(KIT, 'jugada.json'))
    d.update(seconds=4.4, id='gev2-prueba-corta')
    r = P.Run('jugada.json', d, type('A', (), dict(out=str(tmp_path), force=False)))
    with pytest.raises(P.Fault, match=r'La jugada acaba a los 4\.4 s y el tiro no cae hasta los 4\.5: sube "seconds"'):
        r.make_play()
    assert not r.play.exists()


def test_the_cause_of_a_ball_that_jumps(tmp_path):
    d = P.read(os.path.join(KIT, 'jugada-blitz-b.json'))
    d['possession']['hands'] = {'O1': 'R'}
    r = P.Run('jugada-blitz-b.json', d, type('A', (), dict(out=str(tmp_path), force=False)))
    says = lambda code, t: r.ball_cause({'findings': [{'level': 'WARN', 't': 0.1}, {'level': 'ERROR', 'code': code, 't': t, 'info': 'x'}]}, 1)      # noqa: E731
    assert '"possession.hands": obliga a O1 a botar con la derecha' in says('TELEPORT', 1.0)
    assert 'espaldas al pase' in says('PENETRATION', 4.4)
    d['possession'].pop('hands')
    assert 'possession.hands' not in says('TELEPORT', 1.0)


def test_a_check_that_fails_is_drawn_from_above(tmp_path):
    d = P.read(os.path.join(KIT, 'jugada.json'))
    d['id'] = 'gev2-prueba-dibujo'
    d['checks'][1]['min'] = 4.0
    r = P.Run('jugada.json', d, type('A', (), dict(out=str(tmp_path), force=False)))
    with pytest.raises(P.Fault, match='Dibujo desde arriba'):
        r.make_play()
    from PIL import Image
    im = Image.open(tmp_path / 'desde-arriba.png')
    assert im.size[0] > 900 and len(im.convert('RGB').getcolors(1 << 20)) > 5


WRONG_FILM = [(lambda d: d['camera'].update(seconds=60), 'entre 5 y 30'), (lambda d: d['camera'].update(view='elevatd'), '¿Querías decir "elevated"?'), (lambda d: d['camera'].update(segundos=9), '"camera" no conoce "segundos"'),
         (lambda d: d.update(music='cine-99'), '"music"'), (lambda d: d['texts']['lines'][0].update({'in': 'repeticion'}), '"in" es "play"')]


@pytest.mark.parametrize('n', range(len(WRONG_FILM)))
def test_new_keys_are_checked(n):
    d = P.read(os.path.join(KIT, 'jugada.json'))
    WRONG_FILM[n][0](d)
    assert any(WRONG_FILM[n][1] in f for f in P.check(d)), P.check(d)
