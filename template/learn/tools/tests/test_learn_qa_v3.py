#!/usr/bin/env python3
"""Tests of the learn_qa V3 detectors, refinements and classification (V004, 20 Dec 2026).

Every detector: a clean case, the same case with ONE deliberate defect and at least one edge case. Real-data regressions
(historic V1 errors and the V2 false positives) run when /tmp/learnreg is present (skipped otherwise).

  python3 -m unittest discover -s template/learn/tools/tests -p 'test_learn_qa*.py' -v
"""
import copy, csv, json, os, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import learn_qa as Q  # noqa: E402
import learn_qa_v3 as V3  # noqa: E402
import learn_qa_classify as C  # noqa: E402
from test_learn_qa import base_play, episode, still, O, X  # noqa: E402

REG = '/tmp/learnreg'


def scan(props, script=None):
    return Q.scan(props, 'FX', script)[1]


def codes(props, sev=('warn', 'error'), script=None):
    return [f['code'] for f in scan(props, script) if f['severity'] in sev]


def find(props, code, script=None):
    return [f for f in scan(props, script) if f['code'] == code]


def words(seq, t0=0.5, step=0.3, dur=0.25):
    return [{'text': w, 'start': t0 + step * i, 'end': t0 + step * i + dur} for i, w in enumerate(seq)]


def dd_play():
    p = base_play()
    p['ball'] = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 1.5, 'dribble': True},
                 {'type': 'hold', 'player': 'O1', 'from': 1.5, 'to': 1.9},
                 {'type': 'hold', 'player': 'O1', 'from': 1.9, 'to': 3.0, 'dribble': True},
                 {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': 3.0, 't1': 3.6},
                 {'type': 'hold', 'player': 'O3', 'from': 3.6, 'to': 6.0}]
    return p


class DoubleDribble(unittest.TestCase):
    def test_clean(self):
        self.assertNotIn('B-DOUBLE-DRIBBLE', codes(episode(base_play())))

    def test_defect(self):
        self.assertIn('B-DOUBLE-DRIBBLE', codes(episode(dd_play())))

    def test_pocket_between_dribbles_ok(self):
        p = dd_play(); p['ball'][1]['to'] = 1.6; p['ball'][2]['from'] = 1.6      # 0.1 s = a crossover pocket
        self.assertNotIn('B-DOUBLE-DRIBBLE', codes(episode(p)))

    def test_zero_length_dribble_ok(self):
        # regression (E2AL-031 rescreen): a 0 s "dribble" segment before the catch hold is not a dribble
        p = dd_play(); p['ball'][0]['to'] = 0.0; p['ball'][1]['from'] = 0.0
        self.assertNotIn('B-DOUBLE-DRIBBLE', codes(episode(p)))

    def test_pass_between_ok(self):
        p = dd_play()
        p['ball'][1:2] = [{'type': 'hold', 'player': 'O1', 'from': 1.5, 'to': 1.6},
                          {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.6, 't1': 1.75},
                          {'type': 'pass', 'from': 'O2', 'to': 'O1', 't0': 1.75, 't1': 1.9}]
        p['ball'][3]['from'] = 1.9
        self.assertNotIn('B-DOUBLE-DRIBBLE', codes(episode(p)))

    def test_class_partial_visibility(self):
        f = dict(code='B-DOUBLE-DRIBBLE', severity='error', confidence='high', judge='auto', msg='', pt=[1.5, 2.1], shown=[1.9, 3.0])
        self.assertEqual(C.auto_class(f), 'minor technical error')
        f['shown'] = [1.0, 3.0]
        self.assertEqual(C.auto_class(f), 'critical error')


class PossessionJump(unittest.TestCase):
    def test_clean(self):
        self.assertNotIn('B-POSS-JUMP', codes(episode(base_play())))

    def test_defect(self):
        p = base_play(); p['ball'] = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 2.0, 'dribble': True},
                                      {'type': 'hold', 'player': 'O2', 'from': 2.0, 'to': 6.0}]
        self.assertIn('B-POSS-JUMP', codes(episode(p)))

    def test_steal_mark_is_info(self):
        p = base_play(); p['ball'] = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 2.0, 'dribble': True},
                                      {'type': 'hold', 'player': 'X1', 'from': 2.0, 'to': 6.0}]
        p['marks'] = {'steal': 2.0}
        self.assertNotIn('B-POSS-JUMP', codes(episode(p)))
        self.assertIn('B-POSS-JUMP', codes(episode(p), ('info',)))

    def test_missed_shot_without_rebound(self):
        p = base_play(); p['ball'][2] = {'type': 'hold', 'player': 'O3', 'from': 2.6, 'to': 3.0}
        p['ball'] += [{'type': 'shot', 'player': 'O3', 't0': 3.0, 't1': 4.0, 'make': False},
                      {'type': 'hold', 'player': 'X5', 'from': 4.0, 'to': 6.0}]
        self.assertIn('B-POSS-JUMP', codes(episode(p)))


class Travel(unittest.TestCase):
    def catch_run(self, dist):
        p = base_play(); p['tracks']['O3'] = [[0, 5.0, 14.0], [2.6, 5.0, 6.2], [2.6 + dist / 2.5, 5.0, 6.2 - dist], [6.0, 5.0, 6.2 - dist]]
        p['ball'][2] = {'type': 'hold', 'player': 'O3', 'from': 2.6, 'to': 2.6 + dist / 2.5 + 0.1}
        p['ball'].append({'type': 'pass', 'from': 'O3', 'to': 'O1', 't0': p['ball'][2]['to'], 't1': p['ball'][2]['to'] + 0.5})
        p['ball'].append({'type': 'hold', 'player': 'O1', 'from': p['ball'][3]['t1'], 'to': 6.0})
        return p

    def test_clean_short(self):
        self.assertNotIn('B-TRAVEL', codes(episode(self.catch_run(0.8))))

    def test_catch_in_motion_steps(self):
        self.assertIn('B-TRAVEL', codes(episode(self.catch_run(1.8))))

    def test_long_carry_is_b_carry_not_travel(self):
        c = codes(episode(self.catch_run(2.8)))
        self.assertIn('B-CARRY', c)
        self.assertNotIn('B-TRAVEL', c)

    def layup(self, gather_y):
        p = base_play(); p['tracks']['O3'] = [[0, 5.0, 6.2], [2.6, 5.0, 6.2], [2.7, 2.0, gather_y], [3.7, 0.5, 2.0], [6.0, 0.5, 2.0]]
        p['ball'][2] = {'type': 'hold', 'player': 'O3', 'from': 2.6, 'to': 2.7, 'dribble': True}
        p['ball'] += [{'type': 'hold', 'player': 'O3', 'from': 2.7, 'to': 3.7},
                      {'type': 'layup', 'player': 'O3', 't0': 3.7, 't1': 4.3, 'make': True}]
        return p

    def test_layup_two_steps_ok(self):
        self.assertNotIn('B-TRAVEL', codes(episode(self.layup(4.0))))

    def test_layup_too_many_steps(self):
        self.assertIn('B-TRAVEL', codes(episode(self.layup(6.0))))

    def test_inbounder_out_of_bounds_ignored(self):
        p = base_play(); p['tracks']['O3'] = [[0, 5.0, -0.8], [2.6, 5.0, -0.8], [4.0, 3.4, -0.8], [6.0, 3.4, -0.8]]
        self.assertNotIn('B-TRAVEL', codes(episode(p)))


class DribbleConsistency(unittest.TestCase):
    def test_clean(self):
        self.assertNotIn('B-DRIBBLE-INCONS', codes(episode(base_play())))

    def test_fast_hold(self):
        p = base_play(); p['tracks']['O3'] = [[0, 5.0, 6.2], [2.6, 5.0, 6.2], [3.1, 3.0, 6.2], [6, 3.0, 6.2]]
        # 2.0 m in 0.5 s at 4 m/s: short (no B-CARRY) but running with the ball in the hands
        self.assertIn('B-DRIBBLE-INCONS', codes(episode(p)))

    def test_dribble_too_fast(self):
        p = base_play(); p['tracks']['O1'] = [[0, 0.0, 26.0], [2.0, 0.0, 8.6], [6.0, 0.0, 8.6]]   # 8.7 m/s dribbling
        self.assertIn('B-DRIBBLE-INCONS', codes(episode(p)))

    def test_dribble_normal_speed_ok(self):
        p = base_play(); p['tracks']['O1'] = [[0, 0.0, 18.6], [2.0, 0.0, 8.6], [6.0, 0.0, 8.6]]   # 5 m/s
        self.assertNotIn('B-DRIBBLE-INCONS', codes(episode(p)))


class Receive(unittest.TestCase):
    def test_clean(self):
        self.assertNotIn('B-RECEIVE', codes(episode(base_play())))

    def test_sprint_catch(self):
        p = base_play(); p['tracks']['O3'] = [[0, 5.0, 26.0], [2.6, 5.0, 6.2], [2.9, 5.0, 3.9], [6.0, 5.0, 3.9]]
        self.assertIn('B-RECEIVE', codes(episode(p)))

    def test_handoff_far(self):
        p = base_play(); p['ball'][1]['style'] = 'handoff'       # O1 (0, 8.6) -> O3 (5, 6.2): 5.5 m
        self.assertIn('B-RECEIVE', codes(episode(p)))

    def test_handoff_close_ok(self):
        p = base_play(); p['ball'][1]['style'] = 'handoff'
        p['tracks']['O3'] = still(0.8, 8.2, 6.0)
        self.assertNotIn('B-RECEIVE', codes(episode(p)))


class Float(unittest.TestCase):
    def reb(self, t1):
        p = base_play(9.0); p['ball'][2] = {'type': 'hold', 'player': 'O3', 'from': 2.6, 'to': 3.0}
        p['ball'] += [{'type': 'shot', 'player': 'O3', 't0': 3.0, 't1': 4.0, 'make': False},
                      {'type': 'reb', 'player': 'X3', 't0': 4.0, 't1': t1},
                      {'type': 'hold', 'player': 'X3', 'from': t1, 'to': 9.0}]
        p['tracks']['X3'] = still(3.0, 3.5, 9.0)
        return p

    def test_normal_rebound_ok(self):
        self.assertNotIn('B-FLOAT', codes(episode(self.reb(5.2))))

    def test_floating_rebound(self):
        self.assertIn('B-FLOAT', codes(episode(self.reb(8.5))))   # 3.6 m in 4.5 s horizontally

    def test_missing_owner(self):
        p = base_play(); p['ball'][2]['player'] = 'O9'
        self.assertIn('B-FLOAT', codes(episode(p)))


class ShotRun(unittest.TestCase):
    def shot(self, track):
        p = base_play(); p['tracks']['O3'] = track
        p['ball'][2] = {'type': 'hold', 'player': 'O3', 'from': 2.6, 'to': 3.0}
        p['ball'].append({'type': 'shot', 'player': 'O3', 't0': 3.0, 't1': 4.0, 'make': True})
        return p

    def test_set_shot_ok(self):
        self.assertNotIn('B-SHOT-RUN', codes(episode(self.shot(still(5.0, 6.2, 6.0)))))

    def test_running_shot(self):
        self.assertIn('B-SHOT-RUN', codes(episode(self.shot([[0, 5.0, 6.2], [2.6, 5.0, 6.2], [3.5, 5.0, 1.7], [6, 5.0, 1.7]]))))

    def test_layup_at_speed_not_flagged(self):
        p = self.shot([[0, 5.0, 6.2], [2.6, 5.0, 6.2], [3.5, 0.5, 2.0], [6, 0.5, 2.0]])
        p['ball'][-1]['type'] = 'layup'
        self.assertNotIn('B-SHOT-RUN', codes(episode(p)))


class MovingScreen(unittest.TestCase):
    def screen(self, moving, pid='fx'):
        p = base_play(); p['id'] = pid
        tr = [[0, -5.0, 6.2], [1.0, -2.0, 7.4], [2.0, -2.0 + (1.6 if moving else 0.0), 7.4 + (0.6 if moving else 0.0)], [6, -0.4, 8.0]]
        p['tracks']['O2'] = tr
        p['actions'] = {'O2': [{'type': 'screen', 'face': 'X1', 'from': 1.0, 'to': 2.0}]}
        return p

    def test_set_screen_ok(self):
        self.assertNotIn('A-MOVING-SCREEN', codes(episode(self.screen(False))))

    def test_moving_screen(self):
        self.assertIn('A-MOVING-SCREEN', codes(episode(self.screen(True))))

    def test_taught_moving_screen_is_info(self):
        # V3 validation: the four "m-moving" mistake plays (029/030/037/041/050) are found and recognised as the lesson
        pr = episode(self.screen(True, 'e2al-m-moving'))
        pr['episode']['plays']['m-moving'] = pr['episode']['plays'].pop('p')
        pr['episode']['shots'][0]['play'] = 'm-moving'
        self.assertNotIn('A-MOVING-SCREEN', codes(pr))
        self.assertIn('A-MOVING-SCREEN', codes(pr, ('info',)))


class DriveHelp(unittest.TestCase):
    def drive(self, help_):
        p = base_play()
        p['tracks']['O1'] = [[0, 0.0, 8.6], [1.0, 0.0, 8.6], [2.4, 0.0, 2.6], [6, 0.0, 2.6]]
        p['ball'] = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 6.0, 'dribble': True}]
        for x in X:
            p['tracks'][x] = still(6.5, 1.0 + int(x[1]), 6.0)
        if help_:
            p['tracks']['X5'] = still(0.2, 2.2, 6.0)
        return p

    def test_help_in_corridor_ok(self):
        self.assertNotIn('T-DRIVE-HELP', codes(episode(self.drive(True)), ('info',)))

    def test_nobody_between_ball_and_rim(self):
        self.assertIn('T-DRIVE-HELP', codes(episode(self.drive(False)), ('info',)))


class FootSlide(unittest.TestCase):
    def test_still_ok(self):
        self.assertNotIn('A-FOOT-SLIDE', codes(episode(base_play()), ('info',)))

    def test_creep(self):
        p = base_play(); p['tracks']['O4'] = [[0, -6.4, 0.9], [6.0, -5.2, 0.9]]   # 0.2 m/s for 6 s
        self.assertIn('A-FOOT-SLIDE', codes(episode(p), ('info',)))

    def test_running_ok(self):
        p = base_play(); p['tracks']['O4'] = [[0, -6.4, 0.9], [3.0, -6.4, 9.9], [6.0, -6.4, 9.9]]
        self.assertNotIn('A-FOOT-SLIDE', codes(episode(p), ('info',)))


class RepeatPlay(unittest.TestCase):
    def two(self, same, verdicts):
        a = base_play(); b = copy.deepcopy(a)
        if not same:
            b['tracks']['O2'] = [[0, -5.0, 6.2], [6, -2.0, 9.0]]
        pr = {'episode': {'id': 'FX', 'fps': 30, 'words': [], 'plays': {'good': a, 'bad': b},
                          'shots': [{'id': 's1', 'at': 0.0, 'play': 'good', 'remap': [[0, 0], [6, 6]]},
                                    {'id': 's2', 'at': 6.0, 'play': 'bad', 'remap': [[0, 0], [6, 6]]}]},
              'learn': [{'type': 'outro', 'from': 12, 'to': 16}]}
        if verdicts:
            pr['learn'] += [{'type': 'verdict', 'kind': 'correct', 'label': 'THE RIGHT WAY', 'from': 0, 'to': 6},
                            {'type': 'verdict', 'kind': 'mistake', 'label': 'MISTAKE #1', 'from': 6, 'to': 12}]
        return pr

    def test_same_animation_as_mistake_and_correct(self):
        self.assertIn('E-REPEAT-PLAY', codes(self.two(True, True)))

    def test_different_animation_ok(self):
        self.assertNotIn('E-REPEAT-PLAY', codes(self.two(False, True), ('info', 'warn', 'error')))

    def test_reuse_without_verdicts_is_info(self):
        self.assertNotIn('E-REPEAT-PLAY', codes(self.two(True, False)))
        self.assertIn('E-REPEAT-PLAY', codes(self.two(True, False), ('info',)))


class Splice(unittest.TestCase):
    def test_clean(self):
        self.assertNotIn('S-SPLICE', codes(episode(base_play(), words=words(['the', 'ball', 'moves.']))))

    def test_tiny_word_mid_sentence(self):
        w = words(['the', 'ball', 'goes', 'to']); w[3]['start'] = 2.5; w[3]['end'] = 2.52
        self.assertIn('S-SPLICE', codes(episode(base_play(), words=w)))

    def test_tiny_sentence_initial_word_ok(self):
        # regression V3 calibration: "The" aligned to 10 ms after a sentence pause is normal TTS alignment
        w = words(['ball', 'moves.', 'The', 'cut']); w[2]['start'] = 2.5; w[2]['end'] = 2.51; w[3]['start'] = 2.6; w[3]['end'] = 2.8
        self.assertNotIn('S-SPLICE', codes(episode(base_play(), words=w)))

    def test_overlapping_words(self):
        w = words(['pick', 'and', 'roll']); w[1]['start'] = w[0]['start'] + 0.05
        self.assertIn('S-SPLICE', codes(episode(base_play(), words=w)))

    def test_same_span_split_token_is_info(self):
        # V005 regression (E2AL-060 0:21.1 "pick"/"and"/"roll", 059 "D"/"five"): one aligned token split for display
        w = words(['a', 'pick', 'and', 'roll'])
        for k in (2, 3):
            w[k]['start'], w[k]['end'] = w[1]['start'], w[1]['end']
        self.assertNotIn('S-SPLICE', codes(episode(base_play(), words=w)))
        self.assertIn('S-SPLICE', codes(episode(base_play(), words=w), ('info',)))

    def test_partial_overlap_still_warns(self):
        # V005: a real overlap (E2AL-054 "gambling." / "E2A" outro splice) keeps its warn
        w = words(['not', 'gambling.', 'E2A']); w[2]['start'] = w[1]['end'] - 0.14
        self.assertIn('S-SPLICE', codes(episode(base_play(), words=w)))

    def test_mid_sentence_gap(self):
        w = words(['the', 'ball', 'goes', 'inside.']); w[3]['start'] += 1.5; w[3]['end'] += 1.5
        self.assertIn('S-SPLICE', codes(episode(base_play(), words=w)))

    def test_gap_after_comma_ok(self):
        w = words(['the', 'ball,', 'then', 'inside.']); w[2]['start'] += 1.5; w[2]['end'] += 1.5; w[3]['start'] += 1.5; w[3]['end'] += 1.5
        self.assertNotIn('S-SPLICE', codes(episode(base_play(), words=w)))


class Silence(unittest.TestCase):
    def gap(self, g):
        w = words(['one.', 'two.']); w[1]['start'] = w[0]['end'] + g; w[1]['end'] = w[1]['start'] + 0.3
        return episode(base_play(), words=w, learn=[{'type': 'outro', 'from': 0, 'to': 20}])

    def test_short_pause_ok(self):
        self.assertNotIn('S-SILENCE', codes(self.gap(2.0), ('info', 'warn')))

    def test_info(self):
        self.assertIn('S-SILENCE', codes(self.gap(3.5), ('info',)))

    def test_warn(self):
        self.assertIn('S-SILENCE', codes(self.gap(7.0)))


class Desync(unittest.TestCase):
    def ep(self, cap_from, text='ATTACK THE CLOSEOUT'):
        seq = ['now', 'we', 'attack', 'the', 'closeout', 'with', 'one', 'dribble.'] + ['filler'] * 60
        L = [{'type': 'caption', 'from': cap_from, 'to': cap_from + 2.5, 'text': text}, {'type': 'outro', 'from': 25, 'to': 30}]
        return episode(base_play(), words=words(seq), learn=L)

    def test_in_sync(self):
        self.assertNotIn('S-SUB-DESYNC', codes(self.ep(1.2)))

    def test_late(self):
        self.assertIn('S-SUB-DESYNC', codes(self.ep(9.0)))

    def test_early_spoiler(self):
        sh = self.ep(0.0)
        for w in sh['episode']['words']:
            w['start'] += 6.0; w['end'] += 6.0
        self.assertIn('S-SUB-DESYNC', codes(sh))

    def test_paraphrase_ignored(self):
        self.assertNotIn('S-SUB-DESYNC', codes(self.ep(9.0, 'BEAT YOUR MAN OFF THE BOUNCE')))


class Offscreen(unittest.TestCase):
    def test_width_uses_real_font(self):
        w = V3.text_width('ONE SCREEN · TWO DEFENDERS IN TROUBLE', 'anton', 46, 2)
        self.assertTrue(600 < w < 900, w)

    def test_normal_caption_ok(self):
        L = [{'type': 'caption', 'from': 1, 'to': 4, 'text': 'ATTACK THE CLOSEOUT'}, {'type': 'outro', 'from': 6, 'to': 10}]
        self.assertNotIn('S-OFFSCREEN', codes(episode(base_play(), learn=L), ('info', 'warn')))

    def test_very_long_caption(self):
        t = 'THE WEAK SIDE DEFENDER ROTATES EARLY AND THE CORNER SHOOTER RELOCATES TO THE WING FOR THE OPEN SHOT'
        L = [{'type': 'caption', 'from': 1, 'to': 9, 'text': t}, {'type': 'outro', 'from': 9, 'to': 13}]
        self.assertIn('S-OFFSCREEN', codes(episode(base_play(), learn=L)))

    def test_long_summary_item_is_info(self):
        L = [{'type': 'summary', 'from': 1, 'to': 9, 'heading': 'X', 'items': [{'text': 'AT THE LEVEL · HEDGE · DISRUPT AND RECOVER · SWITCH', 'at': 1}]},
             {'type': 'outro', 'from': 9, 'to': 13}]
        self.assertIn('S-OFFSCREEN', codes(episode(base_play(), learn=L), ('info',)))


class Contrast(unittest.TestCase):
    def test_wcag_reference_values(self):
        self.assertAlmostEqual(V3.contrast((255, 255, 255), (0, 0, 0)), 21.0, places=1)
        self.assertAlmostEqual(V3.contrast((10, 10, 10), (10, 10, 10)), 1.0, places=3)

    def test_brand_text_on_panel_passes(self):
        for tone in ('white', 'gold', 'red'):
            self.assertGreaterEqual(V3.worst_contrast(V3.TONES[tone], V3.NAVY, 0.9), 3.0, tone)

    def test_grey_on_light_panel_fails(self):
        self.assertLess(V3.worst_contrast((150, 150, 150), (200, 200, 200), 0.9), 3.0)

    def test_episode_captions_have_no_contrast_warning(self):
        L = [{'type': 'caption', 'from': 1, 'to': 4, 'text': 'X', 'sub': 'Y', 'tone': 'red'}, {'type': 'outro', 'from': 6, 'to': 10}]
        self.assertNotIn('S-CONTRAST', codes(episode(base_play(), learn=L)))


class Closing(unittest.TestCase):
    def test_clean(self):
        L = [{'type': 'outro', 'from': 4, 'to': 9}]
        c = codes(episode(base_play(), learn=L, words=words(['the', 'end.'])))
        self.assertNotIn('S-END-MISSING', c)
        self.assertNotIn('S-END-CUT', c)

    def test_missing_outro(self):
        self.assertIn('S-END-MISSING', codes(episode(base_play(), learn=[{'type': 'caption', 'from': 0, 'to': 9, 'text': 'X'}])))

    def test_short_outro(self):
        self.assertIn('S-END-MISSING', codes(episode(base_play(), learn=[{'type': 'outro', 'from': 8, 'to': 9}])))

    def test_last_word_at_the_end(self):
        w = words(['the', 'end.']); w[-1]['end'] = 8.9
        self.assertIn('S-END-CUT', codes(episode(base_play(), learn=[{'type': 'outro', 'from': 4, 'to': 9}], words=w)))

    def test_unfinished_sentence(self):
        self.assertIn('S-END-CUT', codes(episode(base_play(), learn=[{'type': 'outro', 'from': 4, 'to': 9}], words=words(['and', 'the']))))


class Refinements(unittest.TestCase):
    def test_former_inbounder_out_of_bounds_is_info(self):
        # regression (E2AL-055 01-static): the inbounder stays out after his throw-in (the taught "static inbounder")
        p = base_play(); p['tracks']['O4'] = still(-1.9, 28.9, 6.0)
        p['ball'] = [{'type': 'hold', 'player': 'O4', 'from': 0, 'to': 0.5},
                     {'type': 'pass', 'from': 'O4', 'to': 'O1', 't0': 0.5, 't1': 1.2},
                     {'type': 'hold', 'player': 'O1', 'from': 1.2, 'to': 6.0}]
        self.assertNotIn('A-OOB', codes(episode(p)))
        self.assertIn('A-OOB', codes(episode(p), ('info',)))

    def test_player_out_of_bounds_still_warns(self):
        p = base_play(); p['tracks']['O4'] = still(-8.6, 3.0, 6.0)
        self.assertIn('A-OOB', codes(episode(p)))

    def sm(self, fr, to, track=None, act=None):
        p = base_play()
        if track:
            p['tracks']['O2'] = track
        if act:
            p['actions'] = {'O2': [act]}
        sh = [{'id': 's1', 'at': 0.0, 'play': 'p', 'remap': [[0, 0], [6, 6]],
               'ov3': [{'type': 'screen', 'player': 'O2', 'n': 1, 'flat': True, 'from': fr, 'to': to}]}]
        return episode(p, shots=sh)

    def test_screen_mark_without_screen_warns(self):
        self.assertIn('T-SCREEN-MARK', codes(self.sm(1.0, 2.0)))

    def test_zero_duration_screen_mark_is_hidden(self):
        # regression (031/033/034/040/041/044 V2): from = to = 0 -> never drawn by Tactical3D
        pr = self.sm(0.0, 0.0)
        self.assertNotIn('T-SCREEN-MARK', codes(pr, ('info', 'warn', 'error')))
        self.assertIn('E-OV-HIDDEN', codes(pr, ('info',)))

    def test_set_screener_before_screen_is_info(self):
        # regression (E2AL-037 03-set "The screeners set first")
        pr = self.sm(1.0, 1.5, act={'type': 'screen', 'face': 'X1', 'from': 4.0, 'to': 5.0})
        self.assertNotIn('T-SCREEN-MARK', codes(pr))
        self.assertIn('T-SCREEN-MARK', codes(pr, ('info',)))

    def route_ep(self, routes, remap=None, track=None):
        p = base_play()
        if track:
            p['tracks']['O2'] = track
        sh = [{'id': 's1', 'at': 0.0, 'play': 'p', 'remap': remap or [[0, 0], [6, 6]], 'ov3': routes}]
        return episode(p, shots=sh)

    def test_route_real_mismatch_warns(self):
        r = {'type': 'route', 'player': 'O2', 'pts': [[-5.0, 6.2], [-5.0, 2.0], [-1.0, 1.0]], 'from': 0, 'to': 5}
        self.assertIn('T-ARROW-ROUTE', codes(self.route_ep([r], track=[[0, -5.0, 6.2], [6, -4.0, 9.0]])))

    def test_route_matching_ok(self):
        r = {'type': 'route', 'player': 'O2', 'pts': [[-5.0, 6.2], [-4.0, 9.0]], 'from': 0, 'to': 5}
        self.assertNotIn('T-ARROW-ROUTE', codes(self.route_ep([r], track=[[0, -5.0, 6.2], [6, -4.0, 9.0]])))

    def test_floor_line_with_route_type(self):
        # regression (005/054 V2): half-court / depth line drawn as a 2-point route without head
        r = {'type': 'route', 'player': 'O2', 'pts': [[7.5, 14.0], [-7.5, 14.0]], 'noHead': True, 'from': 0, 'to': 5}
        pr = self.route_ep([r], track=[[0, -5.0, 6.2], [6, -4.0, 9.0]])
        self.assertNotIn('T-ARROW-ROUTE', codes(pr))
        self.assertIn('T-ARROW-IDEA', codes(pr, ('info',)))

    def test_option_fan(self):
        # regression (050 V2): two option arrows from the same spot ("left or right")
        r1 = {'type': 'route', 'player': 'O1', 'pts': [[0.0, 8.6], [2.45, 5.95]], 'noHead': True, 'from': 0, 'to': 5}
        r2 = dict(r1, pts=[[0.0, 8.6], [-2.45, 5.95]])
        p = base_play(); p['tracks']['O1'] = [[0, 0.0, 8.6], [6, -2.75, 9.7]]
        sh = [{'id': 's1', 'at': 0.0, 'play': 'p', 'remap': [[0, 0], [6, 6]], 'ov3': [r1, r2]}]
        self.assertNotIn('T-ARROW-ROUTE', codes(episode(p, shots=sh)))

    def test_preview_during_freeze(self):
        # regression (021/041 V2): frozen shot, the arrow shows the path run later in the play
        tr = [[0, -5.0, 6.2], [1.0, -5.0, 6.2], [5.0, -5.0, 1.0], [6.0, -5.0, 1.0]]
        r = {'type': 'route', 'player': 'O2', 'pts': [[-5.0, 6.2], [-5.0, 1.0]], 'from': 0, 'to': 5}
        pr = self.route_ep([r], remap=[[0, 0.3], [6, 0.3]], track=tr)
        self.assertNotIn('T-ARROW-ROUTE', codes(pr))
        self.assertIn('T-ARROW-PREVIEW', codes(pr, ('info',)))

    def test_pass_body_mid_flight(self):
        p = base_play(); p['tracks']['X2'] = still(2.5, 7.4, 6.0)      # on the O1->O3 line at mid-flight
        self.assertIn('B-PASS-BODY', codes(episode(p)))

    def test_pass_body_receiver_marker_ignored(self):
        # V3: the receiver's own defender next to the catch point is not a body the ball crosses
        p = base_play(); p['tracks']['X3'] = still(4.4, 6.5, 6.0)
        self.assertNotIn('B-PASS-BODY', codes(episode(p)))


class PhraseDup(unittest.TestCase):
    SEQ = ['a', 'shot', 'from', 'the', 'corner,', 'a', 'shot', 'from', 'the', 'wing.']

    def test_written_in_script_is_info(self):
        pr = episode(base_play(), words=words(self.SEQ))
        self.assertNotIn('S-PHRASE-DUP', codes(pr, script='A shot from the corner, a shot from the wing.'))
        self.assertIn('S-PHRASE-DUP', codes(pr, ('info',), script='A shot from the corner, a shot from the wing.'))

    def test_more_than_in_script_warns(self):
        pr = episode(base_play(), words=words(self.SEQ))
        self.assertIn('S-PHRASE-DUP', codes(pr, script='A shot from the corner or the wing.'))

    def test_short_span_without_script_is_info(self):
        self.assertNotIn('S-PHRASE-DUP', codes(episode(base_play(), words=words(self.SEQ))))

    def test_long_restart_without_script_warns(self):
        seq = ['the', 'low', 'man', 'steps', 'up', 'to', 'the', 'ball.'] * 2
        self.assertIn('S-PHRASE-DUP', codes(episode(base_play(), words=words(seq))))

    def test_script_text_reader(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, 'script.json')
        json.dump({'lines': [['tag:calm', 'One two.'], ['tag:calm', 'Three.']]}, open(p, 'w'))
        self.assertEqual(Q.script_text(p), 'One two. Three.')


class Taught(unittest.TestCase):
    def paint(self, verdict):
        p = base_play()
        for k, (x, y) in zip(('O3', 'O4', 'O5'), ((0.5, 3.0), (-1.0, 2.0), (1.5, 4.0))):
            p['tracks'][k] = still(x, y, 6.0)
        L = [{'type': 'outro', 'from': 6, 'to': 10}]
        if verdict:
            L.append({'type': 'verdict', 'kind': 'mistake', 'label': 'MISTAKE #5', 'from': 0, 'to': 6})
        return episode(p, learn=L)

    def test_paint_outside_mistake_warns(self):
        self.assertIn('T-PAINT', codes(self.paint(False)))

    def test_paint_inside_mistake_is_lesson(self):
        # regression (E2AL-033 10-5a "THREE PLAYERS INSIDE")
        self.assertNotIn('T-PAINT', codes(self.paint(True)))
        self.assertIn('T-PAINT', codes(self.paint(True), ('info',)))

    def test_rule_violation_inside_mistake_keeps_severity(self):
        pr = self.paint(True)
        self.assertIn('T-3SEC', codes(pr))
        f = [f for f in scan(pr) if f['code'] == 'T-3SEC' and f['severity'] == 'warn'][0]
        self.assertTrue(f.get('taught'))
        self.assertEqual(C.auto_class(f), 'requires coach review')

    def test_mistake_play_id_pattern(self):
        for k in ('e2al33-m-crowd', 'switch-bad', 'e2al3-m-moving', 'mistake-1'):
            self.assertTrue(V3.MISTAKE_PLAY.search(k), k)
        for k in ('drop-good', 'e2al50-pnr', 'summary', 'mid-static'):
            self.assertFalse(V3.MISTAKE_PLAY.search(k), k)


class Classes(unittest.TestCase):
    def f(self, **kw):
        d = dict(code='X', severity='warn', confidence='medium', judge='auto', msg='')
        d.update(kw)
        return d

    def test_info_not_classified(self):
        self.assertIsNone(C.auto_class(self.f(severity='info')))

    def test_three_seconds_visible_is_critical(self):
        self.assertEqual(C.auto_class(self.f(code='T-3SEC', confidence='high', judge='coach')), 'critical error')

    def test_caption_short_is_minor(self):
        self.assertEqual(C.auto_class(self.f(code='S-CAP-SHORT', confidence='high')), 'minor technical error')

    def test_accel_split(self):
        self.assertEqual(C.auto_class(self.f(code='A-ACCEL', msg='X1 acelera/frena 23 m/s² (x)')), 'possible improvement')
        self.assertEqual(C.auto_class(self.f(code='A-ACCEL', msg='X1 acelera/frena 33 m/s² (x)')), 'minor technical error')

    def test_audio_and_coach(self):
        self.assertEqual(C.auto_class(self.f(code='S-SILENCE', judge='audio')), 'requires human audio review')
        self.assertEqual(C.auto_class(self.f(code='B-CARRY', judge='coach')), 'requires coach review')

    def test_critical_set(self):
        self.assertEqual(C.auto_class(self.f(code='B-GAP', severity='error', confidence='high')), 'critical error')

    def test_all_classes_named(self):
        self.assertEqual(len(C.CLASSES), 6)


@unittest.skipUnless(os.path.isdir(os.path.join(REG, 'props_v1')), 'historic props not available')
class HistoricRegressions(unittest.TestCase):
    """The V1 errors fixed in the masters must still be caught (rebuilt from the original V1 props)."""
    @classmethod
    def load(cls, kind, n):
        return json.load(open(os.path.join(REG, kind, f'{n}.json')))

    def warn_codes(self, kind, n):
        return [f['code'] for f in Q.scan(self.load(kind, n), n)[1] if f['severity'] in ('warn', 'error')]

    def test_048_three_seconds(self):
        self.assertIn('T-3SEC', self.warn_codes('props_v1', '048'))

    def test_052_three_seconds(self):
        self.assertIn('T-3SEC', self.warn_codes('props_v1', '052'))

    def test_029_three_seconds(self):
        self.assertIn('T-3SEC', self.warn_codes('props_v1', '029'))

    def test_011_three_seconds(self):
        self.assertIn('T-3SEC', self.warn_codes('props_v1', '011'))

    def test_056_frozen_replay(self):
        c = self.warn_codes('props_v1', '056')
        self.assertIn('E-REMAP-BAD', c)
        self.assertIn('E-FLASH-SHOT', c)

    def test_056_fixed_in_current(self):
        self.assertNotIn('E-REMAP-BAD', self.warn_codes('props_cur', '056'))

    def test_048_fixed_in_current(self):
        self.assertNotIn('T-3SEC', self.warn_codes('props_cur', '048'))

    def test_004_v6_three_seconds_still_reported(self):
        fs = [f for f in Q.scan(self.load('props_cur', '004'), 'E2AL-004')[1] if f['code'] == 'T-3SEC' and f['severity'] == 'warn']
        self.assertEqual(len(fs), 2)
        self.assertEqual(C.auto_class(fs[0]), 'critical error')


@unittest.skipUnless(os.path.isdir(os.path.join(REG, 'props_cur')), 'current props not available')
class V2FalsePositiveRegressions(unittest.TestCase):
    """The V2 false positives (documented in V2_146_CLASSIFIED.md) no longer appear as warn on the real props."""
    def warn(self, n, code):
        p = json.load(open(os.path.join(REG, 'props_cur', f'{n}.json')))
        return [f for f in Q.scan(p, n)[1] if f['code'] == code and f['severity'] in ('warn', 'error')]

    def test_005_floor_lines(self):
        self.assertEqual(self.warn('005', 'T-ARROW-ROUTE'), [])

    def test_054_floor_lines(self):
        self.assertEqual(self.warn('054', 'T-ARROW-ROUTE'), [])

    def test_031_hidden_screen_marks(self):
        self.assertEqual(self.warn('031', 'T-SCREEN-MARK'), [])

    def test_033_taught_paint(self):
        self.assertEqual(self.warn('033', 'T-PAINT'), [])

    def test_055_former_inbounder(self):
        self.assertEqual(self.warn('055', 'A-OOB'), [])

    def test_044_real_arrow_mismatch_kept(self):
        self.assertEqual(len(self.warn('044', 'T-ARROW-ROUTE')), 2)

    def test_moving_screen_mistakes_found(self):
        p = json.load(open(os.path.join(REG, 'props_cur', '029.json')))
        fs = [f for f in Q.scan(p, '029')[1] if f['code'] == 'A-MOVING-SCREEN']
        self.assertTrue(fs and all(f.get('taught') for f in fs))


class Batch(unittest.TestCase):
    def test_batch_writes_reports(self):
        d = tempfile.mkdtemp()
        props_dir = os.path.join(d, 'props')
        os.makedirs(props_dir)
        json.dump(episode(dd_play(), learn=[{'type': 'outro', 'from': 2, 'to': 6}]), open(os.path.join(props_dir, '001.json'), 'w'))
        json.dump(episode(base_play(), learn=[{'type': 'outro', 'from': 2, 'to': 6}]), open(os.path.join(props_dir, '002.json'), 'w'))
        out = os.path.join(d, 'out')
        os.makedirs(out)
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(HERE), 'learn_qa_batch.py'), '--props-dir', props_dir,
                            '--out', out, '--full-json', os.path.join(d, 'full.json')], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.exists(os.path.join(out, 'E2AL-001.md')))
        rows = list(csv.DictReader(open(os.path.join(out, '_ALL_FINDINGS.csv'))))
        self.assertTrue(any(x['code'] == 'B-DOUBLE-DRIBBLE' and x['class'] == 'critical error' for x in rows))
        agg = json.load(open(os.path.join(out, '_ALL_FINDINGS.json')))
        self.assertEqual(agg['n_videos'], 2)
        self.assertIn('Sin avisos', open(os.path.join(out, 'E2AL-002.md')).read())


if __name__ == '__main__':
    unittest.main()
