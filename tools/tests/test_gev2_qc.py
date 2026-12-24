"""E2A Graphics Engine V2 / QC (tools/gev2/qc): every category finds the fault that is injected and stays silent on legal, clean work
(a legal pivot, a jump stop, a legal screen, a clean picture).

    python3 -m pytest -q tools/tests/test_gev2_qc.py

Ball, tactics on the bodies, camera and graphics need the baked bodies (GEV2_ANIM, default /tmp/gev2/anim) and node; skipped without."""
import copy
import json
import os
import shutil
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'tools', 'gev2', 'qc'), os.path.join(REPO, 'tools'), HERE]
import judge_bodies as JB  # noqa: E402
import judge_camera as JC  # noqa: E402
import judge_game as JG  # noqa: E402
import judge_graphics as GR  # noqa: E402
import judge_picture as JP  # noqa: E402
from gev2.qc import run as RUN  # noqa: E402  (full name: tools/lab/pipeline has a `run` too)
from piece import TPL, Piece  # noqa: E402
import test_gev2_motion as TM  # noqa: E402  (synthetic bodies: standing, turn)
from anim import Anim, BallAnim, PlayerAnim  # noqa: E402
from retarget import RIG, joints  # noqa: E402

ANIM = os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')
SPAIN = os.path.join(ANIM, 'gev2-spain.anim.json')
baked = pytest.mark.skipif(not (os.path.exists(SPAIN) and shutil.which('node')), reason='needs the baked bodies and node')
load = lambda n: json.load(open(os.path.join(TPL, 'tactical', 'plays', n)))        # noqa: E731
codes = lambda F, lv=('FAIL', 'WARN'): {f['code'] for f in F if f['level'] in lv}   # noqa: E731


def synth(*bodies):
    """Anim of synthetic bodies [(q, h, team)]"""
    n = len(bodies[0][0])
    P = {f'{t}{i}': PlayerAnim(t, 'e2a-off-v32', 1.0, TM.qmul(q, np.broadcast_to(RIG.R, q.shape)), h) for i, (q, h, t) in enumerate(bodies)}
    return Anim('synthetic', TM.FPS, n / TM.FPS, P, BallAnim(np.tile([0, 5, 1.0], (n, 1)).astype(float), [[0, None]], [[0, None]]), 'test')


# ================================================================== bodies
def pivot():
    q, h = TM.standing(90)
    x = np.broadcast_to([1.0, 0, 0], (90, 3))
    q[:, TM.IX['thigh.R']] = TM.axang(x, np.full(90, -np.radians(45)))
    q[:, TM.IX['shin.R']] = TM.axang(x, np.full(90, np.radians(35)))
    return TM.turn(q, h, np.radians(100) * TM.smooth01((np.arange(90) - 15) / 45), joints(q, h)['toeL'] * [1, 1, 0])


def jump_stop():
    q, h = TM.standing(90)
    t, land = np.arange(90) / TM.FPS, 0.7
    h[:, 1] -= 2.5 * np.minimum(t, land)
    h[:, 2] += np.where(t < land, np.maximum(4.9 * np.maximum(land - t, 0) * (t + 0.02), 0) + 0.05 * TM.smooth01((land - t) / 0.03), 0)
    return q, h


@pytest.mark.parametrize('make', [TM.standing, pivot, jump_stop])
def test_legal_footwork_is_not_reported(make):
    F, _ = JB.feet(synth((*make(), 'O')))
    assert not [f for f in F if f['code'] in ('slide', 'sinks', 'floats')], F


def test_sliding_foot_is_found():
    q, h = TM.standing(90)
    h[:, 0] += 0.09 * TM.smooth01(np.arange(90) / 60)
    F, _ = JB.feet(synth((q, h, 'O')))
    assert any(f['code'] == 'slide' and f['level'] == 'FAIL' for f in F)


def test_sole_under_the_floor_is_found():
    q, h = TM.standing(60)
    h[20:50, 2] -= 0.04
    F, _ = JB.feet(synth((q, h, 'O')))
    f = next(f for f in F if f['code'] == 'sinks')
    assert f['level'] == 'FAIL' and abs(f['play_t'] - 20 / 60) < 0.02


def flight(sec, hang=0.0):
    """one jump; `hang` = seconds of it in which he holds the ring"""
    q, h = TM.standing(120)
    t = np.arange(120) / TM.FPS - 0.3
    h[:, 2] += np.where((t > 0) & (t < sec), 0.3, 0)
    A = synth((q, h, 'O'))
    A.extra = {'ball': {'events': [{'k': 'release', 't': 0.6, 'who': 'O0', 'what': 'dunk'}, {'k': 'hang', 't': 0.7, 't1': 0.7 + hang}]}} if hang else None
    return [f for f in JB.feet(A)[0] if f['code'] == 'floats']


def test_a_long_flight_is_found_and_a_hang_on_the_ring_is_not_flight():
    assert not flight(0.7) and flight(0.88)[0]['level'] == 'WARN' and flight(1.17)[0]['level'] == 'FAIL'
    f, = flight(1.17, 0.29)
    assert f['level'] == 'WARN' and abs(f['value'] - 0.88) < 0.04 and 'on the ring' in f['text']


def two(gap):
    (q, h), (r, k) = TM.standing(60), TM.standing(60)
    k = k + [0, gap, 0]                                                            # one behind the other: the arms of the rest pose stand out to the sides
    return synth((q, h, 'O'), (r, k, 'X'))


@pytest.mark.parametrize('gap', [0.66, 0.9])
def test_legal_contact_is_not_reported(gap):
    assert JB.through(two(gap)) == []


def test_bodies_through_each_other_are_found():
    F = JB.through(two(0.14))
    assert F and any(f['level'] == 'FAIL' for f in F) and max(f['value'] for f in F) > 0.1


def test_segment_distance():
    v = lambda *p: np.array([p], float)          # noqa: E731
    assert np.isclose(JB.seg_seg(v(0, 0, 0), v(1, 0, 0), v(0.5, -1, 0.3), v(0.5, 1, 0.3))[0], 0.3)       # crossing
    assert np.isclose(JB.seg_seg(v(0, 0, 0), v(1, 0, 0), v(2, 0, 0), v(3, 0, 0))[0], 1.0)                 # in line
    assert np.isclose(JB.seg_seg(v(0, 0, 0), v(1, 0, 0), v(0, 2, 0), v(1, 2, 0))[0], 2.0)                 # parallel


# ================================================================== ball
class Fake:
    """a piece with one shot that shows everything"""

    def __init__(self, play, anim, intel=None):
        self.play, self.A = play, anim
        self.s = type('S', (), dict(id=play['id'], play=play, intel=intel, i=0))()

    def plays(self):
        return [self.s]

    def anim(self, s):
        return self.A

    def on_screen(self, r, play_id, b=None):
        return r


@baked
def test_clean_ball_has_no_fault_and_a_teleport_is_found():
    play, A = load('gev2-spain.json'), Anim.load(SPAIN)
    F, _ = JG.ball(Fake(play, A))
    assert 'FAIL' not in {f['level'] for f in F}, F
    k = 200
    A.ball.pos[k:] += [1.2, 0, 0.3]
    F, _ = JG.ball(Fake(play, A))
    assert any(f['level'] == 'FAIL' and abs(f['play_t'] - k / A.fps) < 0.1 for f in F)


# ================================================================== tactics
@pytest.mark.parametrize('i', ['gev2-spain', 'gev2-hammer', 'gev2-iso'])
def test_legal_screens_and_true_events_are_not_reported(i):
    F, r = JG.tactics_of(load(i + '.json'), load(i + '.intel.json'))
    assert 'FAIL' not in {f['level'] for f in F}, F
    assert all(s['verdict'] == 'LEGAL' for s in r['screens'])


def test_moving_screen_is_found():
    p = load('gev2-spain.json')
    a = next(x for x in p['actions']['O5'] if x['type'] == 'screen')
    walk = lambda t: 0.9 * (min(t, a['to']) - a['from'])                          # noqa: E731  he keeps walking into the defender
    tr = p['tracks']['O5']
    y0 = next(k for k in tr if k[0] >= a['from'])
    keep = [k for k in tr if k[0] < a['from'] - 0.05] + [[round(a['from'] + d, 3), y0[1] + walk(a['from'] + d) * 0.7, y0[2] + 0.2 * walk(a['from'] + d)] for d in np.arange(0, a['to'] - a['from'], 0.1)]
    p['tracks']['O5'] = keep + [k for k in tr if k[0] > a['to'] + 0.4]
    F, _ = JG.tactics_of(p)
    assert any(f['code'] == 'illegal screen' and 'O5' in f['text'] and f['level'] == 'FAIL' for f in F), codes(F)


def test_event_that_is_not_true_is_found():
    it = load('gev2-spain.intel.json')
    e = next(e for e in it['events'] if e['type'] == 'open_shooter')
    e['geometry']['distance_m'] += 2
    F, _ = JG.tactics_of(load('gev2-spain.json'), it)
    assert 'event not true' in codes(F, ('FAIL',))


# ================================================================== camera and graphics: real specs
@pytest.fixture(scope='module')
def spec(tmp_path_factory):
    """a clean shot: smart framing of the whole Spain pick-and-roll"""
    if not (os.path.exists(SPAIN) and shutil.which('node')):
        pytest.skip('needs the baked bodies and node')
    f = str(tmp_path_factory.mktemp('qc') / 'clean.json')
    from piece import node
    node('preset', 'gev2-spain', 'elevated', f, '{"seconds":5.4,"time":[[0,0.2],[5.4,5.6]]}')
    return json.load(open(f))


def piece(tmp_path, spec, **k):
    f = str(tmp_path / 's.json')
    json.dump({**copy.deepcopy(spec), **k}, open(f, 'w'))
    return Piece(f)


@baked
def test_good_camera_passes_and_a_bad_one_does_not(tmp_path, spec):
    F, _ = JC.judge(piece(tmp_path, spec))
    assert 'FAIL' not in {f['level'] for f in F}, F
    F, _ = JC.judge(piece(tmp_path, spec, camera=[{'at': 0, 'rig': {'type': 'orbit', 'target': [5, 2, 1], 'dist': 5, 'pitch': 70, 'yaw': 14, 'fov': 40}}]))
    assert {'cut-off', 'ball-out'} <= codes(F, ('FAIL',))


label = lambda text, at, t0, t1, **k: {'painter': 'label', 'args': {'text': text, 'at': at, 'size': 0.6, **k}, 't0': t0, 't1': t1}         # noqa: E731
ring = lambda ids, t0, t1, **k: {'painter': 'ring', 'args': {'ids': ids, **k}, 't0': t0, 't1': t1}                                           # noqa: E731


@baked
def test_clean_graphics_are_not_reported(tmp_path, spec):
    ev = next(e for e in load('gev2-spain.intel.json')['events'] if e['type'] == 'advantage')       # O1 has beaten X1
    X = next(p for p in ev['players'] if p[0] == 'X')
    floor = [ring(['O1', 'O5'], 0.3, 2.4), {'painter': 'route', 'args': {'id': 'O5', 'from': 0.4, 'to': 1.8}, 't0': 0.4, 't1': 2.4}, label('ROLL', 'O5', 3.0, 4.2, dy=0.3),
             ring([X], ev['t0'], ev['t0'] + 0.4, color='#FF3B3B')]
    F, info = GR.judge(piece(tmp_path, spec, floor=floor, fx=[{'fx': 'ballTrail'}]))
    assert not codes(F, ('FAIL',)), F
    assert info['most_at_once'] == 2                     # the light behind the ball is not a third graphic


@baked
def test_faults_of_graphics_are_found(tmp_path, spec):
    three = [ring(['O1'], 1, 3), {'painter': 'route', 'args': {'id': 'O5', 'from': 1, 'to': 3}, 't0': 1, 't1': 3}, {'painter': 'zone', 'args': {'at': [0, 4], 'r': 1}, 't0': 1.5, 't1': 3}]
    F, _ = GR.judge(piece(tmp_path, spec, floor=three))
    assert codes(F, ('FAIL',)) == {'too many at once'}
    F, _ = GR.judge(piece(tmp_path, spec, floor=[label('ROLL TO THE RIM', 'O5', 1, 1.6)]))
    assert 'reading time' in codes(F, ('FAIL',))
    F, _ = GR.judge(piece(tmp_path, spec, floor=[label('CORNER', [7, 1], 1, 3)]))
    assert codes(F, ('FAIL',)) & {'cut off', 'safe area'}
    F, _ = GR.judge(piece(tmp_path, spec, floor=[label('ROLL', 'O5', 1, 3, dy=0.9), label('HELP', 'O5', 1, 3, dy=1.1)]))
    assert 'words overlap' in codes(F, ('FAIL',))
    F, _ = GR.judge(piece(tmp_path, spec, floor=[label('GAP', 'O5', 1, 3, size=0.12)]))
    assert 'small text' in codes(F, ('FAIL',))
    F, _ = GR.judge(piece(tmp_path, spec, floor=[ring(['O3'], 1, 3, color='#FF3B3B')]))
    assert 'red' in codes(F, ('FAIL',))
    F, _ = GR.judge(piece(tmp_path, spec, floor=[ring(['O3'], 'no-such-mark', 3)]))
    assert 'unknown mark' in codes(F, ('FAIL',))


def test_red_and_reading_time():
    assert all(GR.is_red(c) for c in ('#FF3B3B', '#E5383B', 'error')) and not any(GR.is_red(c) for c in ('#C9A24D', '#A9842F', '#0B1C3D', '#FFFFFF', '#FF7A00', None, [1]))
    assert GR.read_time('GAP') == 0.9 and GR.read_time('HELP COMES FROM THE WEAK SIDE') > 1.9


# ================================================================== picture
RNG = np.random.default_rng(7)
NOISE = np.clip(RNG.normal(110, 28, (JP.H + 200, JP.W + 200)), 30, 215)
FPS = 30


def movie(n=40, still=False):
    """a clean clip: a textured floor that moves under the camera (or a still one) and a body that walks over it"""
    out = []
    for i in range(n):
        o = 0 if still else 2 * i
        im = np.repeat(NOISE[o:o + JP.H, o // 2:o // 2 + JP.W, None], 3, 2) * [1.0, 0.8, 0.55]
        x = 60 + 4 * i
        im[300:420, x:x + 40] = [25, 45, 90]
        out.append(np.clip(im, 0, 255).astype(np.uint8))
    return out


def picture(M, **k):
    return JP.judge_stats(JP.stats(M), FPS, **k)


def test_clean_picture_is_not_reported():
    assert picture(movie()) == []
    assert picture(movie(still=True)) == []
    M = movie(20) + [np.clip(im.astype(int) + 45, 0, 255).astype(np.uint8) for im in movie(20)]
    assert picture(M, cuts=[20 / FPS]) == []                                      # a cut to a brighter shot
    assert JP.judge_flicker(np.stack([im.mean(-1) for im in movie(40, True)]), FPS)[0] == []


@pytest.mark.parametrize('code, fault', [
    ('black', lambda M: M.__setitem__(12, np.zeros_like(M[0]))),
    ('blank', lambda M: M.__setitem__(12, np.full_like(M[0], 200))),
    ('repeated', lambda M: M.__setitem__(slice(12, 17), [M[11]] * 5)),
    ('flash', lambda M: M.__setitem__(12, np.clip(M[12].astype(int) + 30, 0, 255).astype(np.uint8))),
    ('clipped highlights', lambda M: [im.__setitem__((slice(0, 90), slice(None)), 255) for im in M]),
    ('crushed blacks', lambda M: [im.__setitem__((slice(0, 460), slice(None)), 0) for im in M]),
])
def test_fault_of_the_picture_is_found(code, fault):
    M = movie()
    fault(M)
    F = picture(M)
    assert code in codes(F, ('FAIL',)), F
    if code in ('black', 'blank', 'repeated', 'flash'):
        assert abs(next(f['t'] for f in F if f['code'] == code) - 12 / FPS) < 0.04


def test_freeze_on_purpose_is_not_a_stutter():
    M = movie()
    M[12:17] = [M[11]] * 5
    assert 'repeated' not in codes(picture(M, holds=[(11 / FPS, 17 / FPS)]))
    M = movie()
    M[12] = np.zeros_like(M[0])
    assert 'black' not in codes(picture(M, fades=[(11 / FPS, 13 / FPS)]))


def test_red_in_the_picture():
    M = movie()
    for im in M:
        im[100:130, 100:160] = [235, 55, 55]
        im[200:230, 100:160] = [205, 95, 40]                                       # the ball and warm skin are not red
    assert codes(picture(M)) == {'red'}
    assert picture(M, red_ok=[(0, 2)]) == []


def test_flicker_is_found():
    A = np.stack([im.mean(-1) for im in movie(40, True)])
    A[::2, 500:560, 40:240] += 12
    F, _ = JP.judge_flicker(A, FPS)
    assert codes(F, ('FAIL',)) == {'flicker'}


def test_ball_against_its_background():
    im = np.full((200, 200, 3), (176, 128, 84), np.uint8)
    yy, xx = np.mgrid[:200, :200]
    im[np.hypot(xx - 80, yy - 90) <= 6] = (205, 88, 36)
    good = JP.ball_contrast(im, 80, 90, 6)
    same = np.full((200, 200, 3), (196, 92, 44), np.uint8)
    same[np.hypot(xx - 80, yy - 90) <= 6] = (205, 88, 36)
    bad = JP.ball_contrast(same, 80, 90, 6)
    assert good > 25 and bad < 10 and JP.ball_contrast(im, 1, 1, 6) is None
    assert JP.judge_ball([(i / FPS, good, 9.0) for i in range(30)], FPS)[0] == []
    assert codes(JP.judge_ball([(i / FPS, bad, 9.0) for i in range(30)], FPS)[0], ('FAIL',)) == {'ball contrast'}
    assert codes(JP.judge_ball([(i / FPS, good, 3.0) for i in range(30)], FPS)[0]) == {'small ball'}


# ================================================================== the whole command
@baked
def test_figures_of_the_quick_look():
    """previs.py: attack white, defence blue, the ball where it is and marked also behind a body"""
    import previs
    caps = [{'d': 5.0, 'a': [0.3, 0.5 - 0.02 * k], 'b': [0.3, 0.6 - 0.02 * k], 'r': 0.03} for k in range(10)]
    man = lambda i, x, d, need: {'id': i, 'd': d, 'need': need, 'caps': [{**c, 'a': [x, c['a'][1]], 'b': [x, c['b'][1]], 'd': d} for c in caps], 'top': [x, 0.3], 'shadow': []}      # noqa: E731
    f = {'shot': 1, 'clip': 0.0, 't': 0.0, 'need': True, 'floor': [['apron', []], ['wood', [[0, 0.4], [1, 0.4], [1, 1], [0, 1]]], ['paint', []]], 'lines': [[None, [0.1, 0.9], [0.9, 0.9]]], 'rim': [], 'board': [], 'post': [], 'hoopD': 9.0,
         'bodies': [man('O1', 0.3, 5.0, True), man('X1', 0.7, 4.0, True)], 'ball': [0.5, 0.7, 0.03, 4.5], 'ballShadow': [], 'k': 1.0, 'aspect': 0.5625}
    im = np.asarray(previs.draw(f, 270, 480), float)
    ball = im[int(0.7 * 480), 135]
    assert ball[0] > 200 and ball[2] < 90                       # orange where the ball is
    assert im[int(0.95 * 480), 20, 0] > 170                      # wood on the floor
    f['ball'] = [0.7, 0.5, 0.03, 9.0]                            # behind X1: only a ring
    im2 = np.asarray(previs.draw(f, 270, 480), float)
    c = im2[int(0.5 * 480), int(0.7 * 270)]
    assert not (c[0] > 200 and c[2] < 90)


def test_report_says_that_a_pass_is_no_approval(tmp_path, spec, capsys):
    f = str(tmp_path / 'a.json')
    json.dump(spec, open(f, 'w'))
    r = RUN.run(f)
    # the baked bodies on this machine are work in progress: their faults are findings, not errors of this command
    assert not r['broken'] and r['not_run'] == ['picture'] and r['verdict'] == RUN.verdict(r['findings'])
    assert 'FAIL' not in (r['judges']['camera']['verdict'], r['judges']['graphics']['verdict'])
    assert 'NOT an approval' in RUN.table(r)
    sys.argv = ['run.py', '--spec', f, '--out', str(tmp_path / 'o'), '--only', 'graphics']
    with pytest.raises(SystemExit) as e:
        RUN.main()
    assert e.value.code == 0 and 'NOT an approval' in capsys.readouterr().out
    assert {'qc.json', 'qc.md'} <= set(os.listdir(tmp_path / 'o'))


def test_a_judge_that_breaks_is_not_a_pass(tmp_path, monkeypatch):
    f = str(tmp_path / 'a.json')
    json.dump({'anim': 'x', 'play': load('gev2-spain.json'), 'duration': 1, 'camera': []}, open(f, 'w'))
    monkeypatch.setattr(RUN, 'JUDGES', {'camera': lambda p: 1 / 0})
    r = RUN.run(f)
    assert r['verdict'] == 'WARN' and r['broken'] == ['camera']


@baked
def test_times_of_an_edit_are_seconds_of_the_piece(tmp_path, spec):
    """a transition of 15 frames lets the second shot start half a second earlier; its finding has to follow"""
    bad = {**copy.deepcopy(spec), 'camera': [{'at': 0, 'rig': {'type': 'orbit', 'target': [5, 2, 1], 'dist': 5, 'pitch': 70, 'yaw': 14, 'fov': 40}}]}
    f = str(tmp_path / 'e.json')
    json.dump({'fps': 30, 'shots': [spec, bad], 'cuts': [{'after': 0, 'type': 'whip', 'frames': 15}]}, open(f, 'w'))
    p = Piece(f)
    assert abs(p.shots[1].start - 4.9) < 1e-6 and abs(p.seconds - 10.3) < 1e-6 and p.shot_at(5.0)[0].i == 1
    F, _ = JC.judge(p)
    t = [x['t'] for x in F if x['level'] == 'FAIL' and x['shot'] == 2 and 't' in x]
    assert t and 4.85 <= min(t) and max(t) <= p.seconds


@baked
@pytest.mark.skipif(not shutil.which('ffmpeg'), reason='needs ffmpeg')
def test_whole_command_on_a_video(tmp_path, spec):
    """a file, not arrays: a still camera, a black frame and a blinking patch"""
    import subprocess
    s = {**copy.deepcopy(spec), 'duration': 1.6, 'time': [[0, 0.2], [1.6, 1.8]], 'camera': [{'at': 0, 'rig': {'type': 'orbit', 'target': [0, 6, 1], 'dist': 14, 'pitch': 55, 'yaw': 10, 'fov': 42}}]}
    M = movie(48, True)
    for i, im in enumerate(M):
        if i % 2:
            im[500:560, 40:240] = np.clip(im[500:560, 40:240].astype(int) + 25, 0, 255)
    M[30] = np.zeros_like(M[0])
    v, f = str(tmp_path / 'v.mp4'), str(tmp_path / 's.json')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{JP.W}x{JP.H}', '-r', '30', '-i', '-', '-vf', 'scale=720:1280', '-crf', '12', '-pix_fmt', 'yuv420p', v], stdin=subprocess.PIPE)
    p.communicate(b''.join(im.tobytes() for im in M))
    json.dump(s, open(f, 'w'))
    r = RUN.run(f, v, ['picture'])
    F = {x['code']: x for x in r['findings'] if x['level'] == 'FAIL'}
    assert not r['broken'], r['measured']
    assert abs(F['black']['t'] - 1.0) < 0.04 and 'flicker' in F and r['measured']['picture']['frames'] == 48
    assert r['verdict'] == 'FAIL' and 'length' not in F
    # the moments as pictures: the black frame comes from the video, without a video the same moment is drawn with figures
    import evidence
    from PIL import Image
    B = [x for x in r['findings'] if x['code'] == 'black'] + [{'level': 'WARN', 'cat': 'camera', 'code': 'x', 'text': 'O1 is small', 't': 0.4}, {'level': 'INFO', 'cat': 'camera', 'code': 'y', 'text': 'no picture', 't': 1.4}]
    assert [round(m['t'], 1) for m in evidence.moments(Piece(f), B)] == [0.4, 1.0]
    for video, dark in ((v, True), (None, False)):
        o = np.asarray(Image.open(evidence.sheet(Piece(f), B, str(tmp_path / 'qc.jpg'), video)).convert('L'), float)
        H = o.shape[0] - evidence.CAP
        assert o.shape[1] == 2 * evidence.W and (o[20:H - 20, evidence.W + 20:-20].mean() < 12) == dark
    assert evidence.sheet(Piece(f), [], str(tmp_path / 'no.jpg')) is None and not os.path.exists(tmp_path / 'no.jpg')


@baked
def test_a_closing_card_is_not_judged_like_a_camera(tmp_path, spec):
    f = str(tmp_path / 'e.json')
    json.dump({'fps': 30, 'shots': [spec, {**copy.deepcopy(spec), 'duration': 2, 'still': 'navy', 'camera': []}], 'cuts': [{'after': 0, 'type': 'someTransition'}]}, open(f, 'w'))
    p = Piece(f)
    assert p.shots[1].still and abs(p.shots[1].start - 5.0) < 1e-6 and p.cuts[0]['frames'] == 12            # default of the editing layer
    F, _ = JC.judge(p)
    assert not [x for x in F if x['level'] == 'FAIL' or x['shot'] == 2], F
    assert p.seen('gev2-spain', 5.9) is None
    assert GR.judge(p)[1]['overlays'] == 0
