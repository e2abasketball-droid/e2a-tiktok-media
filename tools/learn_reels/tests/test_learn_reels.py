"""Tests for the pure-Python parts of tools/learn_reels (no master props, no audio, no network needed).
  python3 -m pytest tools/learn_reels/tests -q      (from the repo root)"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
from tools.learn_reels import hooks as H  # noqa: E402
from tools.learn_reels import masters as M  # noqa: E402
from tools.learn_reels import script as SC  # noqa: E402
from tools.learn_reels import segments as S  # noqa: E402
from tools.learn_reels import subtitles as SUB  # noqa: E402
from tools.learn_reels import vertical as V  # noqa: E402


def words_of(text, t0=0.0, step=0.35):
    out, t = [], t0
    for w in text.split():
        out.append({'text': w, 'start': round(t, 3), 'end': round(t + step - 0.05, 3)})
        t += step
    return out


def track(x0, y0, x1, y1, dur=4.0):
    return [[0.0, x0, y0], [dur, x1, y1]]


def fake_props():
    """a tiny synthetic master: 2 chapters; ch1 = good play + bad play with a red COUNTER badge (a read),
    ch2 = 'KEY TAKEAWAYS' list chapter with a back reference"""
    players = [{'id': p, 'team': p[0]} for p in ('O1', 'O2', 'X1', 'X2')]
    tr = {'O1': track(0, 8, 0, 3), 'O2': track(5, 6, 6, 2), 'X1': track(0, 7, 0.5, 3.5), 'X2': track(4.5, 5.5, 3, 3)}
    good = {'duration': 4.0, 'players': players, 'tracks': tr, 'ball': [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1},
            {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.0, 't1': 1.6}, {'type': 'shot', 'player': 'O2', 't0': 2.0, 't1': 3.0}]}
    bad = json.loads(json.dumps(good))
    W1 = words_of('Chapter one. Help defense. When the drive is free, the helper commits. But if he helps too early, the pass beats him and the shooter is open.', 1.0)
    W2 = words_of('Chapter two. Key takeaways. As we saw earlier, remember the help. Talk early.', 20.0)
    shots = [{'id': 'c1-a', 'at': 0.5, 'play': 'good', 'remap': [[0, 0], [9.0, 4.0]], 'ov3': [{'type': 'marker', 'player': 'O1', 'from': 0, 'to': 9},
              {'type': 'ring', 'player': 'X1', 'from': 1.0, 'to': 8.0}, {'type': 'passDash', 'src': 'O1', 'dst': 'O2', 't0': 1, 't1': 1.6, 'from': 2, 'to': 8},
              {'type': 'openSpace', 'at': [5, 2], 'r': 1, 'from': 3, 'to': 8}]},
             {'id': 'c1-bad', 'at': 9.5, 'play': 'help-bad', 'remap': [[0, 0], [9.0, 4.0]], 'ov3': []},
             {'id': 'c2-a', 'at': 19.5, 'play': 'good', 'remap': [[0, 0], [8.0, 4.0]], 'ov3': []}]
    learn = [{'type': 'chapter', 'n': 1, 'title': 'HELP AND RECOVER', 'from': 0.5, 'to': 4},
             {'type': 'badge', 'text': 'THE COUNTER', 'tone': 'red', 'from': 11.0, 'to': 14.0},
             {'type': 'chapter', 'n': 2, 'title': 'KEY TAKEAWAYS', 'from': 19.5, 'to': 23}]
    return {'episode': {'title': 'E2A LEARN 999 - Help Defense', 'fps': 30, 'shots': shots, 'plays': {'good': good, 'help-bad': bad},
                        'words': W1 + W2}, 'learn': learn}


class TestSegments(unittest.TestCase):
    def test_chapters_and_windows(self):
        p = fake_props()
        ch = M.chapters(p)
        self.assertEqual([c['title'] for c in ch], ['HELP AND RECOVER', 'KEY TAKEAWAYS'])
        self.assertAlmostEqual(ch[0]['to'], 19.5)
        c = S.detect_episode(p, 'E2AL-999', min_dur=5)
        self.assertTrue(c)
        for x in c:      # a window never crosses a chapter
            self.assertTrue(set(x['shots']) <= ({'c1-a', 'c1-bad'} if x['chapter'] == 1 else {'c2-a'}))

    def test_read_contrast_scores_above_list_chapter(self):
        p = fake_props()
        best = {x['chapter']: x for x in S.best_per_chapter(S.detect_episode(p, 'E2AL-999', min_dur=5))}
        self.assertTrue(best[1]['detail']['contrast_pair'])
        self.assertEqual(best[1]['detail']['counter_badges'], 1)
        self.assertGreater(best[1]['score'], best[2]['score'])
        self.assertLess(best[2]['features']['standalone'], best[1]['features']['standalone'])
        self.assertGreaterEqual(best[2]['detail']['back_refs'], 1)

    def test_select_dedupe_and_cap(self):
        a = {'episode': 'E1', 'chapter': 1, 'score': 90, 'concept_tokens': ['drop', 'coverage'], 'play_family': ['drop']}
        b = {'episode': 'E2', 'chapter': 1, 'score': 80, 'concept_tokens': ['drop', 'coverage', 'big'], 'play_family': ['x']}
        c = {'episode': 'E1', 'chapter': 2, 'score': 85, 'concept_tokens': ['hedge'], 'play_family': ['hedge']}
        d = {'episode': 'E3', 'chapter': 4, 'score': 70, 'concept_tokens': ['corner', 'zone', 'three'], 'play_family': ['c4']}
        e = {'episode': 'E4', 'chapter': 4, 'score': 60, 'concept_tokens': ['corner', 'coverage', 'half'], 'play_family': ['c4']}
        sel = S.select([a, b, c, d, e], n=10, per_episode=1)
        self.assertEqual([x['episode'] for x in sel], ['E1', 'E3'])   # b = same concept as a, c = E1 cap, e = same play family + overlap


class TestHooks(unittest.TestCase):
    def test_constraints(self):
        self.assertEqual(H.check('Drop protects the rim. So what does it give up?'), [])
        self.assertTrue(H.check('Too short.'))
        self.assertTrue(any('number' in e for e in H.check('Teams score 47 points from this read.')))
        self.assertEqual(H.check('Attack the 2-3 zone from the high post.'), [])
        self.assertTrue(any('banned' in e for e in H.check('In this video we explain the 2-3 zone.')))
        self.assertTrue(any('banned' in e for e in H.check('This works 90% of the time, guaranteed.')))
        self.assertTrue(H.check('No punctuation at the end here'))

    def test_variety(self):
        seg = {'episode': 'E2AL-009', 'chapter': 4, 'chapter_title': 'HELP AND RECOVER', 'detail': {'contrast_pair': True, 'counter_badges': 1}}
        hs = H.propose(seg, 'E2A LEARN 009 - Help Defense', 'Defensa individual')
        self.assertGreaterEqual(len(hs), 5)
        self.assertTrue(H.variety_ok(hs, 4))
        self.assertEqual(len({h['hook'] for h in hs}), len(hs))
        for h in hs:
            self.assertEqual(H.check(h['hook']), [], h)
        self.assertEqual(hs[0]['category'], 'contrast')

    def test_generic_chapter_uses_episode_subject(self):
        seg = {'chapter_title': 'COMMON MISTAKES'}
        self.assertEqual(H.concept_phrase(seg, 'E2A LEARN 037 - The Elevator Screen'), 'elevator screen')


class TestScript(unittest.TestCase):
    T = 'tag:confident basketball coach, warm and clear'

    def script(self, lines, hook=None):
        return {'flow': 'continuous', 'hook': hook or lines[0], 'lines': [[self.T if i == 0 else 'tag:same', t] for i, t in enumerate(lines)]}

    def good(self):
        return self.script(['Help too early or too late? Both lose.',
                            'The ball handler beats his defender, and the nearest helper sees it first.',
                            'A stunt: one step in, then back to his man.', 'The driver hesitates, and his defender recovers.',
                            'When the drive is free, the helper commits and stops the ball.', 'On the kick-out, he closes out to his own man.',
                            'Help too early, and the pass beats you. An open three.', 'Help too late, and the driver is already in the lane.',
                            'Stunt or commit: what would you call?'])

    def test_good_script_passes(self):
        r = SC.check(self.good())
        self.assertTrue(r['ok'], r['errors'])
        self.assertLessEqual(r['words'], 90)
        self.assertTrue(r['prompt'].startswith('[confident'))
        self.assertEqual(r['prompt'].count('['), 1)
        self.assertTrue(25 <= r['est_duration'] <= 45)

    def test_too_long_and_long_sentence(self):
        s = self.good()
        s['lines'].insert(3, ['tag:same', 'This is a deliberately very long sentence that keeps going and going well past the sixteen word limit for phones.'])
        s['lines'].insert(3, ['tag:same', 'Extra words here to push the total over the ninety word limit for sure now.'])
        r = SC.check(s)
        self.assertFalse(r['ok'])
        self.assertTrue(any('> 90' in e for e in r['errors']))
        self.assertTrue(any('sentence of' in e for e in r['errors']))

    def test_tags_and_digits(self):
        s = self.good()
        s['lines'][3][0] = 'tag!whispering softly'
        s['lines'][5][0] = 'tag!shouting'
        r = SC.check(s)
        self.assertTrue(any('direction tags' in e for e in r['errors']))
        s = self.good()
        s['lines'][0][0] = 'tag:' + ' '.join(['word'] * 13)
        self.assertTrue(any('long tags' in e or 'words (max' in e for e in SC.check(s)['errors']))
        s = self.good()
        s['lines'][2][1] = 'X5 closes out to the corner in 2 steps.'
        self.assertTrue(any('digits' in e for e in SC.check(s)['errors']))

    def test_short_script_is_not_padded(self):
        r = SC.check(self.script(['Help too early or too late? Both lose.', 'Stunt or commit?']))
        self.assertTrue(any('never pad' in e for e in r['errors']))

    def test_support(self):
        sup, missing = SC.support('The helper commits and stops the ball.', 'When the drive is free, the helper commits. He stops the ball.')
        self.assertGreaterEqual(sup, 0.9)
        sup2, missing2 = SC.support('Teleport through the hyperspace portal.', 'When the drive is free, the helper commits.')
        self.assertLess(sup2, 0.5)
        self.assertIn('hyperspace', missing2)

    def test_auto_draft_budget(self):
        seg = {'episode': 'E2AL-009', 'chapter_title': 'HELP AND RECOVER', 'from': 0, 'to': 30, 'shots': ['a'],
               'text': 'Chapter four. Help and recover. ' + ' '.join(['When the drive is free, the helper commits and stops the ball.'] * 12)}
        d = SC.auto_draft(seg, 'Help too early or too late? Both lose.', 'What would you call?')
        self.assertLessEqual(SC.word_count(SC.spoken_text(d)), SC.MAX_WORDS)
        self.assertNotIn('Chapter four.', SC.spoken_text(d))
        self.assertEqual(d['lines'][0][1], d['hook'])


class TestSubtitles(unittest.TestCase):
    def test_groups_blocks_srt(self):
        W = words_of('Help too early, and the pass beats you. An open three. Help too late, and the driver is already in the lane.')
        g = SUB.groups(W)
        self.assertEqual(sum(g), len(W))
        self.assertTrue(all(k <= 4 for k in g))
        bl = SUB.blocks(W)
        self.assertEqual(SUB.check(bl, W), [])
        for a, b in zip(bl, bl[1:]):
            self.assertLessEqual(a['end'], b['start'])
        parsed = SUB.parse_srt(SUB.srt(bl))
        self.assertEqual(len(parsed), len(bl))
        self.assertAlmostEqual(parsed[0]['start'], bl[0]['start'], places=3)
        self.assertEqual(parsed[-1]['text'], bl[-1]['text'])

    def test_min_block_and_formation_display(self):
        W = [{'text': 'In', 'start': 0.0, 'end': 0.05}, {'text': 'the', 'start': 0.06, 'end': 0.1}, {'text': 'three-two,', 'start': 0.11, 'end': 0.2},
             {'text': 'go.', 'start': 0.25, 'end': 0.4}]
        bl = SUB.blocks(W)
        self.assertEqual(bl[0]['text'], 'In the 3-2,')
        self.assertEqual(SUB.check(bl, W), [])
        self.assertEqual(SUB.ts(3661.5), '01:01:01,500')

    def test_check_flags_overlap_and_length(self):
        bl = [{'text': 'a b c d e', 'start': 0, 'end': 1}, {'text': 'f', 'start': 0.5, 'end': 5}]
        e = SUB.check(bl)
        self.assertTrue(any('words' in x for x in e))
        self.assertTrue(any('overlaps' in x for x in e))
        self.assertTrue(any('on screen' in x for x in e))


class TestVertical(unittest.TestCase):
    def test_beat_remap_speeds(self):
        shot = {'remap': [[0, 0.5], [4.0, 0.5], [9.0, 3.0]]}      # master: long hold, then slow play
        rm = V.beat_remap(shot, 5.0, 4.0)
        self.assertTrue(all(V.MIN_SPEED - 1e-6 <= s <= V.MAX_SPEED + 1e-6 for s in V.play_speeds(rm)))
        rm = V.beat_remap({'remap': [[0, 0.0], [3.0, 6.0]]}, 6.0, 2.0)  # too long a window is cut at MAX_SPEED
        self.assertEqual(V.play_speeds(rm), [1.0])
        rm = V.beat_remap({'remap': [[0, 1.95], [7.0, 1.95]]}, 2.2, 6.0)  # frozen master shot near the end: extend then hold
        sp = V.play_speeds(rm)
        self.assertTrue(sp[-1] == 0.0 and max(sp) <= 1.0)
        self.assertEqual(rm[-1][0], 6.0)

    def test_inverse_and_overlay_pick(self):
        rm = [[0.0, 1.0], [4.0, 3.0]]
        self.assertAlmostEqual(V.inv_remap(rm, 2.0), 2.0)
        self.assertIsNone(V.inv_remap(rm, 3.5))
        p = fake_props()
        ov = V.pick_overlays(p['episode']['shots'][0], [[0.0, 0.0], [4.0, 4.0]], 4.0)
        tac = [o for o in ov if o['type'] != 'marker']
        self.assertEqual(len(tac), 2)
        self.assertEqual(tac[0]['type'], 'openSpace')       # priority: the space that explains the read first
        self.assertLessEqual(V.max_concurrent(ov), 2)
        self.assertTrue(any(o['type'] == 'marker' for o in ov))

    def test_find_phrase(self):
        W = words_of('Help too early, and the pass beats you. Help too late, and the driver')
        self.assertEqual(V.find_phrase(W, 'Help too late'), 8)
        self.assertEqual(V.find_phrase(W, 'help too'), 0)
        with self.assertRaises(ValueError):
            V.find_phrase(W, 'not in the take')

    def test_build_props(self):
        p = fake_props()
        W = words_of('Help too early or too late? Both lose. When the drive is free the helper commits. Stunt or commit?', 0.25)
        plan = {'slug': 't', 'title': 'T', 'voice': 'learn-reels/t/mix.final.wav', 'end_card': {'lines': ['STUNT', 'OR COMMIT?']},
                'beats': [{'id': 'hook', 'shot': 'c1-bad', 'title': ['TOO LATE?']}, {'id': 'b', 'anchor': 'When the drive', 'shot': 'c1-a'},
                          {'id': 'close', 'anchor': 'Stunt or commit', 'shot': 'c1-a'}]}
        props, req, meta = V.build(plan, W, p)
        ep = props['episode']
        self.assertEqual([s['id'] for s in ep['shots']], ['hook', 'b', 'close'])
        self.assertEqual(ep['shots'][0]['at'], 0.0)
        self.assertFalse(ep['autoSfx'])
        self.assertTrue(all(s['sfx'] == [] for s in ep['shots']))
        self.assertEqual(sum(ep['subtitleGroups']), len(W))
        self.assertEqual(set(ep['plays']), {'good', 'help-bad'})
        self.assertAlmostEqual(meta['duration'], W[-1]['end'] + V.END_CARD_S, places=2)
        ats = [s['at'] for s in ep['shots']]
        self.assertEqual(ats, sorted(ats))
        last = ep['shots'][-1]['screen']
        self.assertTrue(any(o['type'] == 'logo' for o in last))
        self.assertTrue(all(cam['rig']['yaw'] == 0 for s in ep['shots'] for cam in s['camera']))
        self.assertEqual(set(req), {'hook', 'b', 'close'})


if __name__ == '__main__':
    unittest.main()


class TestAudioQcPure(unittest.TestCase):
    def test_stt_words_filters_tags_and_shifts(self):
        from tools.learn_reels import audio as A
        raw = [{'text': '[confident', 'type': 'word', 'start': 0, 'end': 0.01}, {'text': ' ', 'type': 'spacing', 'start': 0.01, 'end': 0.1},
               {'text': 'Help', 'type': 'word', 'start': 0.1, 'end': 0.5}, {'text': 'too', 'type': 'word', 'start': 0.45, 'end': 0.6},
               {'text': '(laughs)', 'type': 'audio_event', 'start': 0.6, 'end': 0.7}]
        W = A.stt_words(raw, offset=0.25)
        self.assertEqual([w['text'] for w in W], ['Help', 'too'])
        self.assertAlmostEqual(W[0]['start'], 0.35)
        self.assertLessEqual(W[0]['end'], W[1]['start'])

    def test_word_gaps(self):
        from tools.learn_reels import qc as Q
        W = [{'text': 'a', 'start': 0, 'end': 1}, {'text': 'b', 'start': 3.0, 'end': 3.5}, {'text': 'c', 'start': 7.0, 'end': 7.5}]
        self.assertEqual(Q.word_gaps(W), [[3.5, 7.0]])
