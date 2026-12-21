"""Near-duplicate detector: calibrated on real E2A items and reworded versions of them."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from learn_assess import textsim as T  # noqa: E402


def q(qid, stem, correct, wrong=('Stand still',), context='', expl='', media=None, typ='mcq'):
    opts = [{'id': 'a', 'text': correct, 'correct': True}] + [{'id': 'bcd'[n], 'text': w, 'correct': False} for n, w in enumerate(wrong)]
    return {'id': qid, 'stem': stem, 'context': context, 'options': opts, 'explanation': expl, 'media': media or {}, 'type': typ}


class TextSim(unittest.TestCase):
    def test_reworded_stem_same_answer_is_duplicate(self):
        a = q('a', 'Middle drive to the left. You are the slot player on the right.', 'Drop to the 45 into a clear passing line')
        b = q('b', 'The ball handler drives middle toward the left. You are in the right slot. Where do you go?',
              'Drop to the forty-five into a clear passing line')
        self.assertTrue(T.compare(a, b)[0])

    def test_reworded_closeout_item_is_duplicate(self):
        a = q('a', 'Closing out to an excellent shooter.', 'Close out tight with a high hand at his shooting pocket')
        b = q('b', 'You close out on a very good shooter. How?', 'Tight closeout, high hand at the shooting pocket')
        self.assertTrue(T.compare(a, b)[0])

    def test_same_topic_different_question_is_not_duplicate(self):
        a = q('a', 'Closing out to an excellent shooter.', 'Close out tight with a high hand at his shooting pocket')
        b = q('b', 'Closing out to a player who does not shoot.', 'Close out short: give space and protect the lane')
        self.assertFalse(T.compare(a, b)[0])

    def test_rule_items_on_different_counts_not_duplicate(self):
        a = q('a', 'How long does a team have to bring the ball into its frontcourt?', '8 seconds')
        b = q('b', 'How long can a closely guarded player hold the ball?', '5 seconds, then he must pass, shoot or dribble')
        self.assertFalse(T.compare(a, b)[0])

    def test_template_stem_on_different_plays_is_not_duplicate_but_same_family(self):
        a = q('a', 'Ball screen. Which coverage is the defense playing?', 'Drop', media={'play': 'iq:E2AL-004/drop-good', 't': 3.4})
        b = q('b', 'Ball screen. Which coverage is the defense playing?', 'Hedge (show)', media={'play': 'iq:E2AL-004/hedge', 't': 3.1})
        self.assertFalse(T.compare(a, b)[0])
        self.assertEqual(len(set(T.families([a, b]).values())), 1)

    def test_same_play_moment_same_answer_is_duplicate(self):
        a = q('a', 'You are O1. Best read?', 'Pass to O4', media={'play': 'tac:ddrag-a-pop', 't': 3.43}, typ='decision')
        b = q('b', 'O1 has the ball after the double drag. What now?', 'Pass to O4 on the pop', media={'play': 'tac:ddrag-a-pop', 't': 3.5}, typ='decision')
        self.assertTrue(T.compare(a, b)[0])

    def test_same_play_other_question_type_is_not_duplicate(self):
        a = q('a', 'You are O1. Best read?', 'Pass to O4', media={'play': 'tac:ddrag-a-pop', 't': 3.43}, typ='decision')
        b = q('b', 'One defender has left his man to help. Who?', 'X4 (guards O4)', media={'play': 'tac:ddrag-a-pop', 't': 3.43}, typ='hotspot')
        self.assertFalse(T.compare(a, b)[0])

    def test_text_vs_situation_same_read_is_duplicate(self):
        a = q('a', 'Baseline drive. The ball-side corner defender jumps to stop it.', 'Pass along the baseline to the corner for the shot',
              expl='Keep the ball-side corner filled: when its defender helps, the baseline pass finds the open corner.')
        b = q('b', 'Pause. What happens next in this possession?', 'The pass along the baseline finds O2 in the corner',
              context='Baseline drive. Watch the ball-side corner defender.',
              expl='When the ball-side corner defender helps on a baseline drive, the pass along the baseline finds the corner.',
              media={'play': 'iq:E2AL-007/bl-along', 't': 1.99}, typ='animation')
        self.assertTrue(T.compare(a, b)[0])

    def test_short_identical_answers_do_not_make_duplicates(self):
        a = q('a', 'On a throw-in, how long does the thrower have to release the ball?', '5 seconds')
        b = q('b', 'How long does a free-throw shooter have to release the ball?', '5 seconds')
        self.assertFalse(T.compare(a, b)[0])

    def test_find_duplicates_on_list(self):
        a = q('a', 'Your defender turns his head to watch the ball.', 'Relocate into his blind side')
        b = q('b', 'Your man turns his head to watch the ball. What do you do?', 'Relocate to his blind side')
        c = q('c', 'A shot goes up. How many players stay back?', 'One or two, above the ball')
        d = T.find_duplicates([a, b, c])
        self.assertEqual([(x[0], x[1]) for x in d], [('a', 'b')])


if __name__ == '__main__':
    unittest.main()
