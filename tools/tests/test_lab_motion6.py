"""E2A Innovation Lab session 2 (motion6): physics / animation test pack.

Basketball Motion State machine (tools/lab/motion/states.py), defensive reaction layer (tools/lab/motion/defense_react.py)
and the ball ownership suite (tools/lab/ball/ownership_suite.py). Synthetic plays use the engine track format; real plays
are sampled with the engine-spline port (feasible.EngineTrack); one test runs the real test-play.mts validator."""
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'motion'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'ball'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab'))
import defense_react as DR  # noqa: E402
import feasible as F  # noqa: E402
import ownership_suite as OS  # noqa: E402
import states as ST  # noqa: E402

PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')


def load(pid):
    return json.load(open(os.path.join(PLAYS, f'{pid}.json')))


def synth(tracks, ball=(), actions=None, dur=4.0, guards=None):
    pl = [{'id': p, 'team': p[0]} for p in tracks]
    for p in pl:
        if guards and p['id'] in guards:
            p['guards'] = guards[p['id']]
    return {'id': 'synth', 'duration': dur, 'players': pl, 'tracks': tracks, 'ball': list(ball), 'actions': actions or {},
            'marks': {}, 'claims': []}


def codes(play):
    return [(f['code'], f['level'], f['player']) for f in ST.check(play)]


def run_keys(p0, p1, t0, t1, n=12, ease=True):
    """rest-to-rest run with a smooth (min-jerk) or linear profile, as dense keys."""
    out = []
    for k in range(n + 1):
        u = k / n
        s = 10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5 if ease else u
        out.append([round(t0 + (t1 - t0) * u, 4), p0[0] + (p1[0] - p0[0]) * s, p0[1] + (p1[1] - p0[1]) * s])
    return out


def chop_keys(p0, p1, t0, v_top=5.0, v_chop=1.3, chop=0.9, dt=0.02):
    """sprint (accel 7 m/s^2) to v_top, brake (7) to v_chop before the last `chop` metres, chop in at v_chop, stop."""
    D = math.dist(p0, p1)
    ux, uy = (p1[0] - p0[0]) / D, (p1[1] - p0[1]) / D
    s, v, t, out = 0.0, 0.0, t0, [[t0, *p0]]
    while s < D - 1e-6:
        rem = D - s
        if rem <= 0.12:
            tgt = 0.0
        elif rem <= chop:
            tgt = v_chop
        else:
            brake_d = (v * v - v_chop * v_chop) / 14 if v > v_chop else 0
            tgt = v_chop if rem - chop <= brake_d else v_top
        v = min(v + 7 * dt, tgt) if v < tgt else max(v - 7 * dt, tgt, 0.3)
        s = min(D, s + v * dt)
        t += dt
        out.append([round(t, 4), p0[0] + ux * s, p0[1] + uy * s])
    return out


class StateMachine(unittest.TestCase):
    def test_01_vocabulary_has_the_17_states(self):
        want = {'idle', 'run', 'sprint', 'dribble', 'change-direction', 'pass', 'receive', 'shoot', 'jump', 'set-screen',
                'roll', 'pop', 'cut', 'stance', 'slide', 'closeout', 'recover'}
        self.assertTrue(want <= set(ST.STATES), want - set(ST.STATES))

    def test_02_transition_table_is_closed_and_forbids_physics_jumps(self):
        for a, bs in ST.ALLOWED.items():
            self.assertIn(a, ST.STATES)
            self.assertTrue(bs <= set(ST.STATES), (a, bs - set(ST.STATES)))
        self.assertNotIn('sprint', ST.ALLOWED['idle'])           # 0 -> sprint must pass through run
        self.assertNotIn('sprint', ST.ALLOWED['shoot'])          # land first
        self.assertNotIn('run', ST.ALLOWED['dribble'])           # the ball must leave (pass / shot / pick-up)
        self.assertIn('roll', ST.ALLOWED['set-screen']) and self.assertIn('pop', ST.ALLOWED['set-screen'])

    def test_03_sudden_stop_flagged_smooth_stop_clean(self):
        hard = [[0, 0, 10], *[[0.2 * k, 0, 10 - 1.0 * k] for k in range(1, 6)], [1.08, 0, 4.6], [3.0, 0, 4.6]]
        smooth = run_keys((0, 10), (0, 4.6), 0.0, 2.2) + [[3.0, 0, 4.6]]
        self.assertIn(('SUDDEN_STOP', 'ERROR', 'O1'), codes(synth({'O1': hard})))
        self.assertFalse([c for c in codes(synth({'O1': smooth})) if c[0] in ('SUDDEN_STOP', 'SUDDEN_START')])

    def test_04_screener_must_be_set_015s_before_contact(self):
        x1 = [[0, 1.0, 7.0], [4.0, 1.0, 7.0]]
        late = run_keys((3, 9), (1.0, 7.6), 0.5, 2.0) + [[3.0, 1.0, 7.6], [4.0, 1.0, 7.6]]
        early = run_keys((3, 9), (1.0, 7.6), 0.5, 1.6) + [[3.0, 1.0, 7.6], [4.0, 1.0, 7.6]]
        act = {'O5': [{'type': 'screen', 'from': 2.0, 'to': 2.8, 'face': 'X1'}]}
        self.assertIn(('SCREEN_NOT_SET', 'ERROR', 'O5'), codes(synth({'O5': late, 'X1': x1}, actions=act)))
        self.assertNotIn('SCREEN_NOT_SET', [c[0] for c in codes(synth({'O5': early, 'X1': x1}, actions=act))])

    def test_05_catch_and_shoot_needs_gather_time(self):
        o1, o2 = [[0, 0, 8], [4, 0, 8]], [[0, 5, 6], [4, 5, 6]]

        def play(gap):
            return synth({'O1': o1, 'O2': o2}, ball=[
                {'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.0},
                {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.0, 't1': 1.5},
                {'type': 'hold', 'player': 'O2', 'from': 1.5, 'to': 1.5 + gap},
                {'type': 'shot', 'player': 'O2', 't0': 1.5 + gap, 't1': 2.6 + gap, 'make': True}])
        self.assertIn(('CATCH_SHOOT_GATHER', 'ERROR', 'O2'), codes(play(0.15)))
        self.assertNotIn('CATCH_SHOOT_GATHER', [c[0] for c in codes(play(0.5))])

    def test_06_closeout_sprint_then_chop(self):
        o2 = [[0, 6, 5], [4, 6, 5]]
        fly = run_keys((1, 3), (5.4, 5.2), 1.0, 2.0, ease=False) + [[4.0, 5.4, 5.2]]           # arrives at full speed
        chop = chop_keys((1, 3), (5.4, 5.2), 1.0) + [[4.0, 5.4, 5.2]]                           # sprint, then chop steps
        act = {'X2': [{'type': 'closeout', 'from': 1.0, 'to': 2.6}]}
        self.assertIn('CLOSEOUT_NO_CHOP', [c[0] for c in codes(synth({'O2': o2, 'X2': fly}, actions=act))])
        self.assertNotIn('CLOSEOUT_NO_CHOP', [c[0] for c in codes(synth({'O2': o2, 'X2': chop}, actions=act))])

    def test_07_running_with_the_ball_without_dribbling_is_carry(self):
        walk = run_keys((0, 9), (0, 5), 0.5, 2.5) + [[4, 0, 5]]
        ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 3.0}, {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 3.0, 't1': 3.4}]
        p = synth({'O1': walk, 'O2': [[0, 4, 4], [4, 4, 4]]}, ball=ball)
        self.assertIn(('CARRY', 'ERROR', 'O1'), codes(p))
        ball[0]['dribble'] = True
        self.assertNotIn('CARRY', [c[0] for c in codes(p)])

    def test_08_real_play_states_and_known_closeout(self):
        r = ST.analyse(load('horns-rp-a-help'))
        o5 = [s for s, _, _ in r['timeline']['O5']]
        self.assertLess(o5.index('set-screen'), o5.index('roll'))                  # screen then roll
        o4 = [s for s, _, _ in r['timeline']['O4']]
        self.assertLess(o4.index('receive'), o4.index('shoot'))                    # catch then shoot
        # X4's main closeout at 7.95 s is the documented infeasible one (docs/innovation-lab/animation/README.md)
        self.assertTrue(any(f['code'] == 'CLOSEOUT_NO_CHOP' and f['player'] == 'X4' and f['level'] == 'ERROR'
                            for f in r['findings']))
        r3 = ST.analyse(load('horns-rp-a-help-v3'))                               # the feasible re-author softens it
        self.assertFalse(any(f['code'] == 'CLOSEOUT_NO_CHOP' and f['level'] == 'ERROR' for f in r3['findings']))

    def test_09_catalogue_and_recent_plays_classify(self):
        ids = ST.catalog_ids(recent=True)
        self.assertGreaterEqual(len(ids), 35)
        for pid in ids:
            K, S = ST.classify(load(pid))
            for pl, st in S.items():
                self.assertTrue(set(st) <= set(ST.STATES), (pid, pl, set(st) - set(ST.STATES)))
                self.assertEqual(len(st), K.n)


class DefenseReact(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = load('horns-rp-a-help')
        cls.new, cls.rep = DR.react(cls.src)

    def test_10_offence_untouched_and_anchors_exact(self):
        for p in self.src['players']:
            if p['team'] == 'O':
                self.assertEqual(self.src['tracks'][p['id']], self.new['tracks'][p['id']])
        marks = self.src['marks']
        for d in DR.ST.assignments(self.src):
            a, b = F.EngineTrack(self.src['tracks'][d]), F.EngineTrack(self.new['tracks'][d])
            for t, half in DR.anchors(self.src, d):
                if 0 <= t <= self.src['duration']:
                    self.assertLess(math.dist(a.pos(t), b.pos(t)), 0.01, (d, t))
        self.assertTrue(marks)

    def test_11_static_defenders_reduced_within_feasibility(self):
        self.assertGreater(len(self.rep['windows']), 0)
        before, after = DR.metrics(self.src), DR.metrics(self.new)
        self.assertLess(after['static_frames_ball'], before['static_frames_ball'])
        for w in self.rep['windows']:
            self.assertLessEqual(w['v_max'], DR.P['v_max'] + 1e-6)
            self.assertLessEqual(w['a10_max'], DR.P['a_max'] + 1e-6)
            self.assertLessEqual(w['peak_m'], DR.P['cap'] + 1e-6)
        self.assertLessEqual(DR.lint_errors(self.new)['lint_error'], DR.lint_errors(self.src)['lint_error'])
        self.assertLessEqual(ST.analyse(self.new)['errors'], ST.analyse(self.src)['errors'])

    def test_12_new_id_refuses_overwrite_zone_unchanged(self):
        self.assertEqual(self.new['id'], 'horns-rp-a-help-dr')
        self.assertEqual(self.new['defenseReact']['version'], DR.VERSION)
        with self.assertRaises(SystemExit):
            DR.guard_out(os.path.join(PLAYS, 'horns-rp-a-help.json'), self.new['id'])
        z = load('zone23-a-nail')
        zn, zr = DR.react(z)
        self.assertEqual(z['tracks'], zn['tracks'])
        self.assertEqual(zr['windows'], [])

    def test_13_claims_and_generic_checks_still_pass_in_the_engine_validator(self):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, 'horns-rp-a-help-dr.json')
            json.dump(self.new, open(p, 'w'))
            r = DR.node_checks(p)
        self.assertEqual(r['testplay_fail'], 0, r)
        self.assertEqual(r['claims_fail'], 0, r)


class Ownership(unittest.TestCase):
    def test_14_every_situation_has_a_positive_and_a_negative_that_behave(self):
        rows = OS.matrix()
        bad = [r for r in rows if not r['ok']]
        self.assertFalse(bad, bad)
        cats = {}
        for r in rows:
            cats.setdefault(r['category'], set()).add(r['polarity'])
        for c in ('dribble', 'crossover', 'pass', 'catch', 'shot', 'layup', 'rebound', 'possession'):
            self.assertEqual(cats.get(c), {'+', '-'}, c)

    def test_15_hand_change_rule_no_false_positive_on_an_engine_dump(self):
        fx = OS.all_fixtures()
        self.assertEqual(OS.hand_change_no_floor(*fx['FX02_crossover_hand_change'][:2]), [])
        self.assertEqual(len(OS.hand_change_no_floor(*fx['OS02_crossover_in_the_air'][:2])), 1)
        with tempfile.TemporaryDirectory() as td:
            dp = os.path.join(td, 'd.json')
            subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts',
                            os.path.join(PLAYS, 'horns-rp-a-help.json'), dp, '60'], cwd=os.path.join(REPO, 'template'),
                           capture_output=True, check=True)
            self.assertEqual(OS.hand_change_no_floor(load('horns-rp-a-help'), json.load(open(dp))), [])


if __name__ == '__main__':
    unittest.main()
