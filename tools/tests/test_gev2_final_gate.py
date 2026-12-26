"""E2A Graphics Engine / the last gate of a finished film (tools/gev2/qc/run.py --final): the hidden ball, the sound, judges side by side.

    python3 -m pytest -q tools/tests/test_gev2_final_gate.py"""
import json
import os
import subprocess
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'tools', 'gev2', 'qc'), os.path.join(REPO, 'tools')]
import judge_camera as JC  # noqa: E402
import judge_sound as JS  # noqa: E402
from gev2.qc import run as RUN  # noqa: E402


def body(x, y):
    """a trunk and two thighs that stand at x, y"""
    P = np.array([[x, y, 1.0], [x - .1, y, 0.95], [x + .1, y, 0.95]])
    return P, np.array([[x, y, 1.45], [x - .14, y, 0.5], [x + .14, y, 0.5]]), np.array([0.17, 0.1, 0.1])


def test_a_ball_behind_the_trunk_is_hidden_and_beside_it_is_free():
    eye, B = np.array([0, -6, 1.6]), body(0, 0)
    assert JC.free(eye, np.array([0, 0.4, 1.2]), *B) == 0
    assert JC.free(eye, np.array([0.6, 0.4, 1.0]), *B) == 1
    assert 0 < JC.free(eye, np.array([0.24, 0.3, 1.2]), *B) < 1


def test_what_stands_behind_the_ball_hides_nothing():
    assert JC.free(np.array([0, -6, 1.6]), np.array([0, -0.32, 1.2]), *body(0, 0)) == 1


def film(tmp, sound, seconds=6):
    """black film with a sound made by ffmpeg (None = without sound)"""
    f = str(tmp / 'f.mp4')
    a = [] if sound is None else ['-f', 'lavfi', '-i', sound]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=navy:s=64x64:r=30:d={seconds}', *a, '-c:v', 'libx264', '-preset', 'ultrafast', '-c:a', 'aac', '-ar', '48000', f], check=True)
    return f


class Edit:
    raw = {'audio': [{}]}


def codes(F):
    return {f['code'] for f in F if f['level'] == 'FAIL'}


TONE = 'sine=f=440:r=48000:d={d},volume={db}dB,aformat=channel_layouts=stereo'


def test_sound_at_the_house_level_passes_and_a_loud_one_does_not(tmp_path):
    f = film(tmp_path, TONE.format(d=6, db=4))
    L = JS.measure(f)['lufs']
    good = film(tmp_path, TONE.format(d=6, db=round(4 + JS.LUFS - L, 2)))
    F, m = JS.judge(Edit, good)
    assert codes(F) == set() and abs(m['lufs'] - JS.LUFS) < 0.3
    assert 'loudness' in codes(JS.judge(Edit, film(tmp_path, TONE.format(d=6, db=round(9 + JS.LUFS - L, 2))))[0])


def test_a_hole_a_short_sound_and_a_missing_one_are_found(tmp_path):
    hole = film(tmp_path, "aevalsrc='0.35*sin(2*PI*440*t)*(1-between(t,2,2.8))':s=48000:d=6")
    F = JS.judge(Edit, hole)[0]
    h = next(f for f in F if f['code'] == 'hole in the sound')
    assert h['level'] == 'FAIL' and abs(h['t'] - 2.0) < 0.1 and abs(h['value'] - 0.8) < 0.1
    assert 'length' in codes(JS.judge(Edit, film(tmp_path, TONE.format(d=5, db=0)))[0])
    assert codes(JS.judge(Edit, film(tmp_path, None))[0]) == {'no sound'}


def test_a_film_that_is_silent_on_purpose_is_no_fault(tmp_path):
    class Silent:
        raw = {}
    assert codes(JS.judge(Silent, film(tmp_path, None))[0]) == set()


def test_side_by_side_gives_what_one_after_the_other_gives_and_a_broken_judge_is_told():
    class P:
        geo = None

    def bad(p):
        raise ValueError('no')
    J = {'a': lambda p: ([JC.find('a', 'WARN', 'x', 'y', t=1.0)], {'n': 1}), 'b': bad, 'c': lambda p: ([], {})}
    R = RUN.side_by_side(J, P)
    assert list(R) == ['a', 'b', 'c'] and R['a'][0] == J['a'](P)[0] and R['a'][3] is False
    assert R['b'][3] is True and R['b'][0][0]['code'] == 'not judged'


def test_the_last_gate_needs_the_film(tmp_path):
    f = tmp_path / 'e.json'
    f.write_text(json.dumps({'shots': []}))
    r = subprocess.run([sys.executable, os.path.join(REPO, 'tools/gev2/qc/run.py'), '--final', '--spec', str(f)], capture_output=True, text=True)
    assert r.returncode == 2 and '--final needs --video' in r.stderr
