#!/usr/bin/env python3
"""Tests of learn_qa.py: small synthetic fixtures, each clean case next to the same case with ONE deliberate defect,
plus regressions of real historic Learn errors (rebuilt as minimal fixtures, never the defective master).

  python3 -m unittest template/learn/tools/tests/test_learn_qa.py -v
"""
import copy, json, os, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import learn_qa as Q  # noqa: E402

O = ['O1', 'O2', 'O3', 'O4', 'O5']
X = ['X1', 'X2', 'X3', 'X4', 'X5']
SPOTS = {'O1': (0.0, 8.6), 'O2': (-5.0, 6.2), 'O3': (5.0, 6.2), 'O4': (-6.4, 0.9), 'O5': (6.4, 0.9)}


def still(x, y, T):
    return [[0.0, x, y], [T, x, y]]


def base_play(T=6.0):
    """Five out, five defenders 1.6 m toward the rim, O1 dribbles, passes to O3 at 2 s, O3 holds."""
    tracks = {}
    for p, (x, y) in SPOTS.items():
        tracks[p] = still(x, y, T)
        d = 'X' + p[1]
        k = 1.6 / max(1e-6, ((x - Q.RIM[0]) ** 2 + (y - Q.RIM[1]) ** 2) ** 0.5)
        tracks[d] = still(x + (Q.RIM[0] - x) * k, y + (Q.RIM[1] - y) * k, T)
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 2.0, 'dribble': True},
            {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': 2.0, 't1': 2.6},
            {'type': 'hold', 'player': 'O3', 'from': 2.6, 'to': T}]
    return {'id': 'fx', 'duration': T, 'tracks': tracks, 'ball': ball, 'actions': {},
            'players': [{'id': p, 'team': p[0]} for p in O + X]}


def episode(play, shots=None, learn=None, words=None, T=None):
    T = T or play['duration']
    shots = shots or [{'id': 's1', 'at': 0.0, 'play': 'p', 'remap': [[0, 0], [T, T]]}]
    return {'episode': {'id': 'FX', 'fps': 30, 'tail': 0, 'shots': shots, 'plays': {'p': play}, 'words': words or []},
            'learn': learn or [{'type': 'end', 'from': T, 'to': T}]}


def codes(props, sev=('warn', 'error')):
    meta, fs = Q.scan(props, 'FX')
    return [f['code'] for f in fs if f['severity'] in sev]


class Ball(unittest.TestCase):
    def test_clean(self):
        self.assertEqual([c for c in codes(episode(base_play())) if c.startswith('B-')], [])

    def test_gap(self):
        p = base_play(); p['ball'][1]['t1'] = 2.4          # nobody owns the ball 2.4-2.6
        self.assertIn('B-GAP', codes(episode(p)))

    def test_chain(self):
        p = base_play(); p['ball'][2]['player'] = 'O2'     # pass to O3, O2 holds it
        self.assertIn('B-CHAIN', codes(episode(p)))


    def test_carry_in_court(self):
        p = base_play(); p['tracks']['O3'] = [[0, 5.0, 6.2], [2.6, 5.0, 6.2], [4.0, 2.0, 6.2], [6.0, 2.0, 6.2]]
        self.assertIn('B-CARRY', codes(episode(p)))

    def test_inbounder_runs_end_line(self):
        # regression 20 Dec (006/026/055 press breaks): inbounder walking behind the end line before the throw-in
        p = base_play(); p['tracks']['O3'] = [[0, 5.0, -0.8], [2.6, 5.0, -0.8], [6.0, 1.5, -0.8]]
        p['ball'][2]['from'] = 2.6
        self.assertNotIn('B-CARRY', codes(episode(p)))
        self.assertIn('B-CARRY', codes(episode(p), ('info',)))


class Anim(unittest.TestCase):
    def test_teleport(self):
        p = base_play(); p['tracks']['O2'] = [[0, -5.0, 6.2], [3.0, -5.0, 6.2], [3.04, 2.0, 6.2], [6.0, 2.0, 6.2]]
        self.assertIn('A-TELEPORT', codes(episode(p)) + codes(episode(p), ('info', 'warn', 'error')))


class ThreeSeconds(unittest.TestCase):
    def lane_play(self, T=6.0):
        p = base_play(T); p['tracks']['O5'] = still(0.3, 3.0, T)   # O5 parked 1.4 m inside the lane
        return p

    def test_violation(self):
        self.assertIn('T-3SEC', codes(episode(self.lane_play())))

    def test_backcourt_no_count(self):
        # regression (E2AL-045/058 press clips): ball in the backcourt -> FIBA art. 26 does not apply
        p = self.lane_play()
        for k in O:
            if k != 'O5':
                x, y = p['tracks'][k][0][1:]
                p['tracks'][k] = still(x, y + 14.5, 6.0)
        self.assertNotIn('T-3SEC', codes(episode(p)))

    def test_dribbler_exempt(self):
        # regression (E2AL-017 drv-purpose): the dribbler driving to score is allowed (26.1.2)
        p = base_play(); p['tracks']['O1'] = still(0.3, 3.0, 6.0)
        p['ball'] = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 6.0, 'dribble': True}]
        self.assertNotIn('T-3SEC', codes(episode(p)))

    def test_on_the_line_is_low_confidence(self):
        p = base_play(); p['tracks']['O5'] = still(2.35, 3.0, 6.0)   # 0.10 m inside: body centre cannot decide
        self.assertNotIn('T-3SEC', codes(episode(p)))
        self.assertIn('T-3SEC', codes(episode(p), ('info',)))

    def test_not_visible_long_enough(self):
        # regression (E2AL-002 c6-c-highpost): 4.5 s in play time but the shot shows only 2.1 s of it
        p = self.lane_play()
        sh = [{'id': 's1', 'at': 0.0, 'play': 'p', 'remap': [[0, 0.3], [6.0, 2.4]]}]
        self.assertNotIn('T-3SEC', codes(episode(p, shots=sh)))

    def test_visible_across_camera_cut(self):
        p = self.lane_play()
        sh = [{'id': 's1', 'at': 0.0, 'play': 'p', 'remap': [[0, 0], [3.0, 3.0]]},
              {'id': 's2', 'at': 3.0, 'play': 'p', 'remap': [[0, 3.0], [3.0, 6.0]]}]
        self.assertIn('T-3SEC', codes(episode(p, shots=sh)))

    def test_shot_stops_count(self):
        p = self.lane_play(); p['ball'][2] = {'type': 'hold', 'player': 'O3', 'from': 2.6, 'to': 3.0}
        p['ball'].append({'type': 'shot', 'player': 'O3', 't0': 3.0, 't1': 4.0, 'make': True})
        self.assertNotIn('T-3SEC', codes(episode(p)))


class Edit(unittest.TestCase):
    def test_remap_bad(self):
        # regression (E2AL-056 V1 12-g1-replay): single-point remap froze the shot 9.1 s
        sh = [{'id': 's1', 'at': 0.0, 'play': 'p', 'remap': [[0, 1.0]]}]
        self.assertIn('E-REMAP-BAD', codes(episode(base_play(), shots=sh)))

    def test_frozen_end(self):
        sh = [{'id': 's1', 'at': 0.0, 'play': 'p', 'remap': [[0, 0], [9.0, 9.0]]}]
        self.assertIn('E-FROZEN-END', codes(episode(base_play(), shots=sh, T=9.0)))

    def test_overlay_wrong_player(self):
        sh = [{'id': 's1', 'at': 0.0, 'play': 'p', 'remap': [[0, 0], [6, 6]],
               'ov3': [{'type': 'ring', 'player': 'O7', 'from': 1, 'to': 2}]}]
        self.assertIn('E-OV-PLAYER', codes(episode(base_play(), shots=sh)))

    def test_arrow_pass_not_in_play(self):
        sh = [{'id': 's1', 'at': 0.0, 'play': 'p', 'remap': [[0, 0], [6, 6]],
               'ov3': [{'type': 'passDash', 'src': 'O1', 'dst': 'O2', 't0': 2.0, 't1': 2.6, 'from': 1, 'to': 3}]}]
        self.assertIn('T-ARROW-PASS', codes(episode(base_play(), shots=sh)))
        sh[0]['ov3'][0]['dst'] = 'O3'
        self.assertNotIn('T-ARROW-PASS', codes(episode(base_play(), shots=sh)))


class Subs(unittest.TestCase):
    def cap(self, a, b, text, pos=None):
        c = {'type': 'caption', 'from': a, 'to': b, 'text': text}
        if pos:
            c['pos'] = pos
        return c

    def test_short_caption(self):
        L = [self.cap(1.0, 1.8, 'ONE TWO THREE FOUR FIVE SIX SEVEN'), {'type': 'end', 'from': 6, 'to': 6}]
        self.assertIn('S-CAP-SHORT', codes(episode(base_play(), learn=L)))

    def test_overlap_same_position(self):
        L = [self.cap(1.0, 3.0, 'FIRST'), self.cap(2.5, 4.5, 'SECOND'), {'type': 'end', 'from': 6, 'to': 6}]
        self.assertIn('S-CAP-OVERLAP', codes(episode(base_play(), learn=L)))

    def test_overlap_top_and_bottom_ok(self):
        # regression (E2AL-057 5:38.3): bottom caption fading while a pos 'top' caption enters is not a collision
        L = [self.cap(1.0, 3.0, 'FIRST'), self.cap(2.5, 4.5, 'SECOND', 'top'), {'type': 'end', 'from': 6, 'to': 6}]
        self.assertNotIn('S-CAP-OVERLAP', codes(episode(base_play(), learn=L)))

    def words(self, seq):
        return [{'text': w, 'start': 0.5 + 0.3 * i, 'end': 0.5 + 0.3 * i + 0.25} for i, w in enumerate(seq)]

    def test_word_dup(self):
        self.assertIn('S-WORD-DUP', codes(episode(base_play(), words=self.words(['the', 'ball', 'ball', 'moves']))))

    def test_word_dup_across_sentence_ok(self):
        # regression (E2AL-010 5:18.1 "It. It"): repeat across sentence punctuation is in the script
        self.assertNotIn('S-WORD-DUP', codes(episode(base_play(), words=self.words(['open.', 'Open', 'again']))))

    def test_voice_past_end(self):
        w = self.words(['a'] * 3); w[-1]['end'] = 7.5
        self.assertIn('S-VOICE-PAST-END', codes(episode(base_play(), words=w)))


@unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg missing')
class File(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp()

        def mk(name, vf, af, size='1920x1080', rate=30, dur=6):
            path = os.path.join(cls.d, name)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'testsrc2=size={size}:rate={rate}:duration={dur}',
                            '-f', 'lavfi', '-i', af, '-vf', vf, '-af', 'volume=1', '-shortest',
                            '-c:v', 'libx264', '-preset', 'ultrafast', '-c:a', 'aac', path], check=True)
            return path
        tone = 'sine=frequency=440:duration=6,volume=0.35'
        cls.ok = mk('ok.mp4', 'null', tone)
        cls.black = mk('black.mp4', "drawbox=enable='between(t,2,3)':color=black:t=fill", tone)
        cls.small = mk('small.mp4', 'null', tone, size='1280x720')
        cls.silent = mk('silent.mp4', 'null', "sine=frequency=440:duration=6,volume='if(between(t,1,5),0,0.35)':eval=frame")

    def codes(self, path, dur=6.0):
        fs, info = Q.check_file(path, expect_dur=dur)
        return [f['code'] for f in fs]

    def test_ok_format(self):
        c = self.codes(self.ok)
        for k in ('F-FORMAT', 'F-TRACKS', 'F-DURATION', 'F-BLACK', 'F-SILENCE', 'F-CORRUPT'):
            self.assertNotIn(k, c)

    def test_black(self):
        self.assertIn('F-BLACK', self.codes(self.black))

    def test_resolution(self):
        self.assertIn('F-FORMAT', self.codes(self.small))

    def test_duration(self):
        self.assertIn('F-DURATION', self.codes(self.ok, dur=8.0))

    def test_silence(self):
        self.assertIn('F-SILENCE', self.codes(self.silent))

    def test_corrupt(self):
        bad = os.path.join(self.d, 'bad.mp4')
        with open(bad, 'wb') as fh:
            fh.write(b'not a video')
        self.assertIn('F-CORRUPT', self.codes(bad))


if __name__ == '__main__':
    unittest.main()
