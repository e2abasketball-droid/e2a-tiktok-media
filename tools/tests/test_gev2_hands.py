"""E2A Graphics Engine V2.1 / hands and ball: rhythm of a person, wrist and spin of the dribble, exact floor contact, lab play.
  python3 -m pytest -q tools/tests/test_gev2_hands.py"""
import json
import os
import subprocess
import sys

import numpy as np
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gev2.ball import dribble as D  # noqa: E402
from gev2.ball import lab as L  # noqa: E402
from gev2.ball import puppet as P  # noqa: E402
from gev2.ball import refit as RF  # noqa: E402
from gev2.ball import states as ST  # noqa: E402
from gev2.ball.common import R, UP, arm_ik, dot, hands, norm, qconj, qmul, rotvec  # noqa: E402

FPS = 60


def test_control_dribble_has_the_tempo_of_a_person():
    fl, idx = D.plan_natural(0.4, 6.0, lambda t: 0.3, [], 11)
    p = np.diff(fl)
    assert fl[0] == 0.4 and abs(fl[-1] - 6.0) < 1e-9 and not idx
    assert 0.49 < p.min() and p.max() < 0.63            # control: 0.5 to 0.6 s
    assert p.std() > 0.008                               # not a metronome
    assert D.plan_natural(0.4, 6.0, lambda t: 0.3, [], 11)[0] == fl      # the same seed, the same bounces
    assert D.plan_natural(0.4, 6.0, lambda t: 0.3, [], 12)[0] != fl


def test_change_of_hands_is_quick_and_stays_on_its_second():
    fl, idx = D.plan_natural(0.4, 5.0, lambda t: 0.4, [2.5, 2.95], 3)
    assert [round(fl[i], 6) for i in idx] == [2.5, 2.95]
    p = np.diff(fl)
    near = [p[k] for k in range(len(p)) if abs(0.5 * (fl[k] + fl[k + 1]) - 2.7) < 0.45]
    far = [p[k] for k in range(len(p)) if abs(0.5 * (fl[k] + fl[k + 1]) - 2.7) > 1.0]
    assert np.mean(near) < 0.47 < np.mean(far)
    assert p.min() > 0.33


def test_a_long_push_on_the_run():
    assert D.tempo(5.5) > D.tempo(2.8) and D.tempo(5.5) >= 0.58
    assert 0.5 <= D.tempo(0.0) <= 0.6


@pytest.fixture(scope='module')
def standing():
    """a clean synthetic dribble refitted with the metronome (V2.0) and with the natural rhythm (V2.1)"""
    out = {}
    for mode in ('authored', 'natural'):
        A, play, _ = P.build('standing')
        r = RF.Refit(A, play, rhythm=mode)
        r.run()
        out[mode] = (r, next(e['player'] for e in play['ball'] if e.get('dribble')))
    return out


def test_the_ball_never_leaves_the_palm_and_the_floor_is_exact(standing):
    r, pid = standing['natural']
    A = r.A
    f = L.figures(A)
    assert f['dribble_touch']['palm'][1] < 1.6 and f['dribble_touch']['through'] < 0.5
    st = ST.expand(A.ball.state_rle, A.n)
    assert not r.rep['state_errors'] and any(str(s) == 'dribble_up' for s in st)
    for e in r.events:
        if e['k'] == 'bounce':
            assert abs(e['p'][2] - R) < 1e-6


def test_spin_is_moderate_backspin_from_the_hand(standing):
    r, pid = standing['natural']
    for d in r.live[pid]:
        for b in d.bounces:
            i = int((0.5 * (b.tp + b.tf)) * FPS) + 1
            q = r.A.ball.spin
            w = rotvec(qmul(q[i], qconj(q[i - 1]))) * FPS
            deg = np.degrees(np.linalg.norm(w))
            assert 90 < deg < 480, (b.tf, deg)
            fwd = r.frame(pid)[0][i]
            assert dot(w, np.cross(UP, fwd)) < 0              # the top of the ball comes back to him


def test_easing_the_wrist_keeps_the_palm():
    A, play, _ = P.build('standing')
    pid = next(e['player'] for e in play['ball'] if e.get('dribble'))
    out = {}
    for k in (0.0, 0.8):
        B = P.build('standing')[0]
        h = hands(B, pid)['R']
        to = h.palm + np.array([0.0, 0.0, 0.04])
        arm_ik(B, pid, 'R', to, -np.broadcast_to(UP, to.shape), np.ones(B.n), ease=k)
        q = hands(B, pid)['R']
        out[k] = (np.linalg.norm(q.palm - to, axis=1).max(), np.degrees(np.arccos(np.clip(dot(q.ax, norm(q.wr - q.el)), -1, 1))).mean(), dot(q.n, -UP).min())
    assert out[0.8][0] < 0.02
    assert out[0.8][1] <= out[0.0][1] + 0.5              # never a stronger bend
    assert out[0.8][2] > out[0.0][2] - 0.05              # the palm still faces the ball


def test_lab_play_is_the_play_of_its_scenario():
    with open(os.path.join(L.SCEN, 'gev2-lab-ball.json')) as f:
        spec = json.load(f)
    with open(os.path.join(L.PLAYS, 'gev2-lab-ball.json')) as f:
        play = json.load(f)
    assert json.loads(json.dumps(L.lab_play(spec))) == play
    t = play['gev2']['tests']
    assert [x[0] for x in t] == ['STATIC', 'WALK', 'RUN', 'SHIELD', 'CROSSOVER', 'DRIVE', 'GATHER', 'SHOT']
    assert all(abs(a[2] - b[1]) < 1e-6 for a, b in zip(t, t[1:])) and 14 <= play['duration'] <= 18


def test_engine_puts_the_bounce_on_the_floor_between_two_samples(tmp_path):
    """anim.ts: the ball touches the boards at the second of the event, never passes them, is flat there and round elsewhere"""
    js = r'''
import {readFileSync} from 'node:fs';
const src = readFileSync('src/gev2/anim.ts', 'utf8');
const cut = src.slice(src.indexOf('const clampFrame'), src.indexOf('const rleAt')) + src.slice(src.indexOf('/** ball radius and gravity'), src.indexOf('export const holderAt'));
const R = 0.121, G = 9.81, fps = 60, n = 40, tf = 0.3085, e = 0.79, vi = 4.6;
const z = (t) => t < tf ? R + vi * (tf - t) - 0.5 * G * (tf - t) ** 2 : R + e * vi * (t - tf) - 0.5 * G * (t - tf) ** 2;
const pos = new Float32Array(n * 3);
for (let i = 0; i < n; i++) { pos[3 * i] = i / fps; pos[3 * i + 2] = z(i / fps); }
const {stripTypeScriptTypes} = await import('node:module');
const code = stripTypeScriptTypes('type V3 = [number, number, number]; type Anim = any;' + cut.replace(/export /g, '')) + '; return {ballAt, squashAt};';
const {ballAt, squashAt} = new Function(code)();
const a = {n, fps, duration: (n - 1) / fps, ball: {pos}, extra: {ball: {events: [{k: 'bounce', t: tf, p: [tf, 0, R]}]}}};
const plain = {...a, extra: undefined};
let low = 9, lowPlain = 9, off = 0;
for (let k = 0; k <= 4000; k++) { const t = 0.2 + k * 0.00005, b = ballAt(a, t); low = Math.min(low, b[2]); lowPlain = Math.min(lowPlain, ballAt(plain, t)[2]); off = Math.max(off, Math.abs(b[2] - z(t))); }
console.log(JSON.stringify({at: ballAt(a, tf)[2] - R, low: low - R, lowPlain: lowPlain - R, off, flat: squashAt(a, tf), round: squashAt(a, tf + 0.02), none: squashAt(plain, tf)}));
'''
    r = subprocess.run(['node', '--no-warnings', '--input-type=module', '-e', js], cwd=os.path.join(ROOT, 'template'), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
    o = json.loads(r.stdout)
    assert abs(o['at']) < 1e-5 and o['low'] > -1e-4 and o['off'] < 4e-4
    assert o['lowPlain'] > 0.02                          # without the event the ball turned round in the air
    assert 0.02 <= o['flat'] <= 0.045 and o['round'] == 0 and o['none'] == 0


def test_elbows_of_a_caught_ball_take_the_bend_out_of_the_wrists():
    """hold_elbow: the elbows swing to where the wrists of the catch bend less; the palms stay on the ball and the ball on its way"""
    out = []
    for k in (0.0, 1.0):
        A, play, _ = P.build('skip')
        r = RF.Refit(A, play, hold_elbow=k)
        r.run()
        out.append((L.figures(r.A)['reception'], np.array(r.A.ball.pos)))
    (a, X0), (b, X1) = out
    assert b['wrist'][0] <= a['wrist'][0] - 4 and b['wrist'][2] <= a['wrist'][2] - 4, (a['wrist'], b['wrist'])
    assert b['palm'][1] < a['palm'][1] + 0.3 and b['through'] < 0.5
    assert np.abs(X0 - X1).max() < 0.005
