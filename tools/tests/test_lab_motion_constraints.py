"""Tests for the opt-in Lab Motion Constraints V5 layer (template/src/lab/motion/motionV5.ts + bake.mts, rig.ts opt-in hook).
Runs the real engine sampler (node --experimental-strip-types) on real catalogue plays; no rendering."""
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
TEMPLATE = os.path.join(REPO, 'template')
PLAYS = os.path.join(TEMPLATE, 'tactical', 'plays')
sys.path[:0] = [os.path.join(REPO, 'tools', 'lab', 'qc'), os.path.join(REPO, 'tools', 'lab')]
import motion_checks as MC  # noqa: E402
import qc2  # noqa: E402

PLAY = 'horns-rp-a-help'
# 30 Hz engine dump of the UNFLAGGED play, recorded with the rig.ts hook in place and checked byte-identical to the dump
# made with rig.ts before the hook (2026-12-20). Guards "default behaviour byte-identical".
REF_DUMP_SHA = 'ec3d2b18f5aeed2be7bde3806c4e3b696af8af1610f415a4e92bd57b0d92924d'


def node(*args):
    p = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', *args], cwd=TEMPLATE, capture_output=True, text=True)
    return p


@pytest.fixture(scope='module')
def baked():
    td = tempfile.mkdtemp(prefix='mv5test-')
    src = os.path.join(PLAYS, PLAY + '.json')
    sha0 = hashlib.sha256(open(src, 'rb').read()).hexdigest()
    out, rep = os.path.join(td, 'p.json'), os.path.join(td, 'r.json')
    p = node('src/lab/motion/bake.mts', src, out, '--report', rep)
    assert p.returncode == 0, p.stderr
    yield {'src': src, 'out': out, 'rep': json.load(open(rep)), 'play': json.load(open(out)), 'orig': json.load(open(src)),
           'sha0': sha0, 'td': td}


def test_new_id_flag_and_source_untouched(baked):
    assert baked['play']['id'] == PLAY + '--mv5'
    assert baked['play']['motionV5']['source'] == PLAY
    assert hashlib.sha256(open(baked['src'], 'rb').read()).hexdigest() == baked['sha0']
    assert baked['rep']['changed'] > 0


def test_refuses_to_write_into_plays_dir(baked):
    p = node('src/lab/motion/bake.mts', baked['src'], os.path.join(PLAYS, 'zz-should-not-exist.json'))
    assert p.returncode != 0
    assert not os.path.exists(os.path.join(PLAYS, 'zz-should-not-exist.json'))


def test_unflagged_engine_output_is_byte_identical():
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, 'd.json')
        p = node('scripts/dump-play-frames.mts', os.path.join(PLAYS, PLAY + '.json'), out, '30')
        assert p.returncode == 0, p.stderr
        assert hashlib.sha256(open(out, 'rb').read()).hexdigest() == REF_DUMP_SHA


def dumps(baked):
    a = qc2.dump_play(baked['src'], os.path.join(baked['td'], 'b.d.json'))
    b = qc2.dump_play(baked['out'], os.path.join(baked['td'], 'a.d.json'))
    return json.load(open(a)), json.load(open(b))


def test_ball_events_keep_their_spots(baked):
    """every player at every ball-event time: within 0.35 m of the authored spot (report agrees with the engine)"""
    B, A = dumps(baked)
    times = sorted({float(e[k]) for e in baked['orig']['ball'] for k in ('t0', 't1', 'from', 'to') if isinstance(e.get(k), (int, float))})
    worst = 0.0
    for t in times:
        i = min(len(B['frames']) - 1, int(round(t * B['fps'])))
        for pid in B['frames'][i]['P']:
            pb, pa = B['frames'][i]['P'][pid], A['frames'][i]['P'][pid]
            worst = max(worst, math.hypot(pb[0] - pa[0], pb[1] - pa[1]))
    assert worst <= 0.35, worst
    assert baked['rep']['maxEventDev'] <= 0.35
    # the passer / receiver / shooter themselves: exact (own events are hard anchors)
    own = {(e.get('player') or e.get('to')) for e in baked['orig']['ball']}
    for e in baked['orig']['ball']:
        pid = e.get('player') or e.get('to')
        t = e.get('t1') if e['type'] == 'pass' else e.get('t0', e.get('from'))
        i = int(round(t * B['fps']))
        pb, pa = B['frames'][i]['P'][pid], A['frames'][i]['P'][pid]
        assert math.hypot(pb[0] - pa[0], pb[1] - pa[1]) < 0.05, (pid, t)
    assert own


def test_acceleration_and_yaw_improve_without_new_errors(baked):
    B, A = dumps(baked)
    fb, fa = MC.kinematics(B) + MC.bodies(B), MC.kinematics(A) + MC.bodies(A)
    cnt = lambda f, cls, chk: sum(x['cls'] == cls and x['check'] == chk for x in f)  # noqa: E731
    assert cnt(fa, 'ERROR', 'ACCEL') < cnt(fb, 'ERROR', 'ACCEL')
    assert cnt(fa, 'HEURISTIC', 'ACCEL') < cnt(fb, 'HEURISTIC', 'ACCEL')
    assert cnt(fa, 'HEURISTIC', 'BODY_YAW_RATE') + cnt(fa, 'ERROR', 'BODY_YAW_RATE') == 0
    other = lambda f: {(x['check'], x['player']) for x in f if x['cls'] == 'ERROR' and x['check'] not in ('ACCEL', 'BODY_YAW_RATE')}  # noqa: E731
    assert other(fa) <= other(fb)
    # O5 screen -> roll (5.5-7.5 s, the visual proof window): authored peak > 14 m/s^2, constrained < 9
    SB, SA = MC.series(B), MC.series(A)
    w = slice(int(5.5 * B['fps']), int(7.5 * B['fps']))
    assert SB['O5']['amag'][w].max() > 14 and SA['O5']['amag'][w].max() < 9


def test_paths_are_preserved(baked):
    """re-timing only: every new waypoint lies on the authored path (catch-overshoot runs excepted)"""
    orig, new = baked['orig']['tracks'], baked['play']['tracks']
    over = {r['player'] for r in baked['rep']['runs'] if any(x.startswith('overshoot') for x in r['rules'])}
    for pid, wp in new.items():
        if pid in over:
            continue
        o = np.array([[w[1], w[2]] for w in orig[pid]])
        # dense authored polyline from the engine path is approximated by the authored waypoints (dense in this play)
        for w in wp:
            d = np.min(np.hypot(o[:, 0] - w[1], o[:, 1] - w[2]))
            seg = np.min([_pt_seg(w[1], w[2], o[i], o[i + 1]) for i in range(len(o) - 1)]) if len(o) > 1 else d
            assert seg < 0.03, (pid, w, seg)


def _pt_seg(x, y, a, b):
    ab = b - a
    L2 = float(ab @ ab)
    u = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, float(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / L2)))
    return math.hypot(x - a[0] - u * ab[0], y - a[1] - u * ab[1])


def test_profiles_respect_limits(baked):
    """runs solved within the limits (accScale 1) have a predicted peak near A_PEAK; none is worse than authored"""
    for r in baked['rep']['runs']:
        if r['len'] == 0:
            continue
        assert r['peakPred'] <= r['peakBefore'] + 1e-6 or 'fallback-authored' in r['rules'], r
        if r['accScale'] == 1 and 'closeout' not in r['rules']:
            assert r['peakPred'] < 8.5, r


def test_yaw_hook_is_opt_in(baked):
    """the same baked tracks without the motionV5 flag turn faster: the cap comes from the flag only"""
    p = dict(baked['play']); p.pop('motionV5'); p['id'] = p['id'] + '-noflag'
    f = os.path.join(baked['td'], 'noflag.json'); json.dump(p, open(f, 'w'))
    d1 = json.load(open(qc2.dump_play(f, os.path.join(baked['td'], 'nf.d.json'))))
    d2 = json.load(open(qc2.dump_play(baked['out'], os.path.join(baked['td'], 'f.d.json'))))
    y1 = max(s['yaw'].max() for s in MC.series(d1).values())
    y2 = max(s['yaw'].max() for s in MC.series(d2).values())
    assert y2 <= 10 * 180 / math.pi * 1.05 + 1e-6 < y1 or y2 < y1
