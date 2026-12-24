"""E2A Graphics Engine V2 - PIVOT LOCK (opt-in: play "pivotLock": true or GEV2_PIVOT_LOCK=1).

A standing holder who only looks for the pass (no dribble, authored place still) keeps one foot down from the catch to the release:
compile.pivot_windows finds those frames and the foot, guard.paths gives him no jab / size-up. Without it the M2 stage replanted the
pivot foot 0.25-0.52 m during the hold (ball/validate.py TRAVEL 25.2.1): 14 of the 15 final ball errors of the 15 E2AL-002 plays.

    python3 -m pytest -q tools/tests/test_gev2_pivot_lock.py

The play-level test needs the V3.3 bake of e2al2-hp in GEV2_ANIM (default /tmp/gev2/anim); it is skipped without it."""
import os
import subprocess
import sys
import tempfile
import types
import unittest

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'tools', 'gev2', 'motion'), os.path.join(REPO, 'tools', 'gev2')]
import compile as CP  # noqa: E402

FPS = 60
ANIM = os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')


def query(n, holds, dribs=(), speed=0.0, move=0.0):
    q = types.SimpleNamespace()
    q.holdb = np.zeros(n, bool)
    q.dribble = np.zeros(n, bool)
    for a, b in holds:
        q.holdb[a:b] = True
    for a, b in dribs:
        q.dribble[a:b] = True
        q.holdb[a:b] = False
    q.speed = np.full(n, speed)
    q.root0 = np.zeros((n, 2))
    q.root0[:, 0] = np.linspace(0, move, n)
    q.root = q.root0.copy()
    return q


class PivotWindows(unittest.TestCase):
    def test_opt_in(self):
        os.environ.pop('GEV2_PIVOT_LOCK', None)
        self.assertFalse(CP.pivot_on({}))
        self.assertTrue(CP.pivot_on({'pivotLock': True}))
        os.environ['GEV2_PIVOT_LOCK'] = '1'
        try:
            self.assertTrue(CP.pivot_on({}))
        finally:
            os.environ.pop('GEV2_PIVOT_LOCK')

    def test_standing_catch_locks_the_foot_that_stays_down(self):
        n = 200
        con = np.ones((n, 2, 2), bool)
        con[60:70, 0] = False                       # the left foot lifts (free foot), the right one stays down
        w = CP.pivot_windows(query(n, [(30, 150)]), con, n)
        self.assertEqual(w, [(30, 150, 1)])         # from the catch (standing: no settle) to the release

    def test_catch_on_the_run_waits_for_the_gather(self):
        n = 200
        con = np.ones((n, 2, 2), bool)
        q = query(n, [(30, 150)])
        q.speed[30] = 3.0
        a, b, _ = CP.pivot_windows(q, con, n)[0]
        self.assertEqual((a, b), (30 + 12, 150))

    def test_no_lock_when_he_moves_or_dribbles(self):
        n = 200
        con = np.ones((n, 2, 2), bool)
        self.assertEqual(CP.pivot_windows(query(n, [(30, 150)], move=1.5), con, n), [])
        self.assertEqual(CP.pivot_windows(query(n, [(30, 150)], speed=1.5), con, n), [])
        self.assertEqual(CP.pivot_windows(query(n, [], dribs=[(30, 150)]), con, n), [])


@unittest.skipUnless(os.path.exists(os.path.join(ANIM, 'e2al2-hp.v33.anim.json')), 'needs the V3.3 bake of e2al2-hp')
class PlayLevel(unittest.TestCase):
    def test_e2al2_hp_has_no_travel(self):
        play = os.path.join(REPO, 'template', 'tactical', 'plays', 'e2al2-hp.json')
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, 'hp.m2.anim.json')
            env = dict(os.environ, GEV2_PIVOT_LOCK='1', OMP_NUM_THREADS='1')
            subprocess.run([sys.executable, 'tools/gev2/motion/compile.py', '--play', play, '--base', os.path.join(ANIM, 'e2al2-hp.v33.anim.json'),
                            '--out', out], cwd=REPO, env=env, check=True, capture_output=True)
            p = subprocess.run([sys.executable, 'tools/gev2/ball/validate.py', out, '--play', play], cwd=REPO, capture_output=True, text=True)
            self.assertNotIn('TRAVEL         O2', p.stdout)
            self.assertNotIn('TRAVEL         O4', p.stdout)


if __name__ == '__main__':
    unittest.main()
