#!/usr/bin/env python3
"""Tests of learn/lib/teach_overlays.py on synthetic fixtures + the deliberate defects the validator must catch.
  python3 template/learn/tools/tests/test_teach_overlays.py
"""
import copy, os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'lib'))
import teach_overlays as T  # noqa: E402


def fixture():
    """PnR vs drop: O1 dribbles off O5's screen, X5 drops to 4.6 m, O1 pulls up at 3.4 s; O1 later passes to O3."""
    tr = {
        'O1': [[0, 0.3, 9.5], [2.0, 0.3, 9.0], [3.4, -0.8, 7.4], [6, -0.8, 7.4]],
        'O5': [[0, -2.3, 5.6], [2.0, 0.0, 8.0], [6, 0.0, 3.0]],
        'O3': [[0, 5.0, 6.2], [6, 5.0, 6.2]],
        'X1': [[0, 0.3, 8.6], [6, -0.5, 7.9]],
        'X5': [[0, -1.7, 4.8], [2.5, -0.6, 4.6], [6, -0.7, 5.6]],
        'X3': [[0, 4.6, 5.0], [2.0, 3.0, 4.0], [3.2, 4.4, 5.6], [6, 4.6, 6.0]],
    }
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 2.9, 'dribble': True},
            {'type': 'hold', 'player': 'O1', 'from': 2.9, 'to': 3.4},
            {'type': 'shot', 'player': 'O1', 't0': 3.4, 't1': 4.3},
            {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': 4.5, 't1': 5.0},
            {'type': 'hold', 'player': 'O3', 'from': 5.0, 'to': 6.0}]
    play = {'id': 'fx', 'duration': 6.0, 'tracks': tr, 'ball': ball}
    shot = {'id': 's', 'at': 0, 'remap': [[0, 0], [6, 6]]}
    return play, shot


class Presets(unittest.TestCase):
    def test_drop_is_anchored_to_real_positions(self):
        play, shot = fixture()
        ov = T.preset('drop', play, shot, handler='O1', big='X5')
        self.assertEqual(T.validate(ov, play, shot), [])
        os_ = next(o for o in ov if o['type'] == 'openSpace')
        h, b = T.pos(play, 'O1', 2.4), T.pos(play, 'X5', 2.4)      # read = gather (2.9) - 0.5
        self.assertAlmostEqual(os_['at'][0], round((h[0] + b[0]) / 2, 2), places=2)
        sw = next(o for o in ov if o['type'] == 'shotWindow')
        self.assertEqual((sw['t0'], sw['t1']), (2.9, 3.4))        # gather -> release, from the ball events

    def test_drop_moves_with_the_play(self):
        play, shot = fixture()
        p2 = copy.deepcopy(play); p2['tracks']['X5'] = [[0, -1.7, 4.8], [6, -1.7, 2.0]]   # deeper drop
        a = next(o for o in T.preset('drop', play, shot, handler='O1', big='X5') if o['type'] == 'openSpace')['at']
        b = next(o for o in T.preset('drop', p2, shot, handler='O1', big='X5') if o['type'] == 'openSpace')['at']
        self.assertNotEqual(a, b)

    def test_closeout_late_arrival(self):
        play, shot = fixture()
        ov = T.preset('closeout', play, shot, defender='X3', shooter='O3')
        self.assertEqual(T.validate(ov, play, shot), [])
        c = next(o for o in ov if o['type'] == 'closeout')
        self.assertGreaterEqual(c['t1'], c['t0'])

    def test_closeout_label_reads_from_the_shot_camera(self):
        # V004: the label is back on, oriented to the camera yaw at the catch (engine key closeout.labelYaw, opt-in)
        play, shot = fixture()
        shot['camera'] = [{'at': 0, 'rig': {'type': 'orbit', 'yaw': 0}}, {'at': 4, 'rig': {'type': 'orbit', 'yaw': -20}}]
        c = next(o for o in T.preset('closeout', play, shot, defender='X3', shooter='O3') if o['type'] == 'closeout')
        self.assertTrue(c['label'])
        self.assertAlmostEqual(c['labelYaw'], -20.0, places=1)
        off = next(o for o in T.preset('closeout', play, shot, defender='X3', shooter='O3', label='false') if o['type'] == 'closeout')
        self.assertEqual(off['label'], False); self.assertNotIn('labelYaw', off)

    def test_camera_yaw_interpolates(self):
        shot = {'camera': [{'at': 0, 'rig': {'yaw': 0}}, {'at': 4, 'rig': {'yaw': -10}}]}
        self.assertAlmostEqual(T.camera_yaw(shot, 2.0), -5.0)
        self.assertAlmostEqual(T.camera_yaw(shot, 9.0), -10.0)
        self.assertEqual(T.camera_yaw({}, 1.0), 0.0)

    def test_remap_maps_play_to_shot_time(self):
        shot = {'remap': [[0, 1.0], [4.0, 2.0], [6.0, 4.0]]}
        self.assertAlmostEqual(T.shot_time(shot, 1.5), 2.0)
        self.assertAlmostEqual(T.shot_time(shot, 3.0), 5.0)


class Validator(unittest.TestCase):
    def test_unknown_player(self):
        play, shot = fixture()
        with self.assertRaises(KeyError):      # a role that is not in the play cannot even be anchored
            T.preset('drop', play, shot, handler='O1', big='X4')
        ov = T.preset('drop', play, shot, handler='O1', big='X5'); ov[0]['b'] = 'X9'
        self.assertTrue(any('unknown player X9' in e for e in T.validate(ov, play, shot)))

    def test_action_outside_the_shot(self):
        # regression 20 Dec: 038 05-tandem covers only play 0-1 s (slow intro) while the pass is at 3 s
        play, shot = fixture(); shot['remap'] = [[0, 0], [8, 1.0]]
        err = T.validate(T.preset('drop', play, shot, handler='O1', big='X5'), play, shot)
        self.assertTrue(any('outside shot' in e or 'unreadable' in e for e in err))

    def test_anchor_off_court(self):
        play, shot = fixture()
        ov = T.preset('drop', play, shot, handler='O1', big='X5'); next(o for o in ov if 'at' in o)['at'] = [9.0, 5.0]
        self.assertTrue(any('off the court' in e for e in T.validate(ov, play, shot)))

    def test_missing_event(self):
        play, shot = fixture()
        with self.assertRaises(ValueError):
            T.preset('help', play, shot, driver='O1', helper='X5', open_player='O5')   # O1 never passes to O5


if __name__ == '__main__':
    unittest.main()
