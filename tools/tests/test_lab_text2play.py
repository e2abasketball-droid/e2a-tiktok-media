"""Innovation Lab S2 / bbintel: text2play parser + scheduler, branch engine (tools/lab/bbintel/)."""
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'bbintel'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'playbook'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'playbook'))

import text2play as t2p  # noqa: E402
import branches as br  # noqa: E402
from schema import validate_playbook  # noqa: E402

NODE = shutil.which('node') is not None

VALID = {
    'pnr_roll': '1 has the ball at the top. 5 sets a ball screen for 1. 1 uses the screen going right, 5 rolls to the rim. 1 passes to 5. 5 lays it up.',
    'shallow': '1 has the ball at the top. 2 is at the right wing. 3 is at the left wing. 4 is in the right corner. 5 is in the left corner. '
               '2 cuts to the left slot. 1 dribbles to the right wing. 1 passes to 2. 2 shoots a three.',
    'nail_help': '1 has the ball at the right wing. 2 is at the top. 3 is at the left wing. 4 is in the left corner. 5 is in the right corner. '
                 '1 drives to the right elbow while X2 helps. 1 passes to 2. 2 shoots a three.',
    'spanish': 'El 1 tiene el balón arriba. El 5 pone un bloqueo directo para el 1. El 1 sale del bloqueo, el 5 continúa. El 1 pasa al 5. El 5 hace una bandeja.',
    'options': '1 has the ball at the top. 2 is at the right wing. 3 is at the left wing. 1 dribbles to the right slot. '
               'Option A: 1 passes to 2. 2 shoots a three. Option B: 1 passes to 3. 3 shoots a three.',
    'owner_example': '3 has the ball up top, passes to 2, cuts to the weak side, 4 sets a screen, then two options appear',
}
FAILS = {
    'non_holder_pass': ('1 has the ball at the top. 2 passes to 3.', 'passes but'),
    'unknown_spot': ('1 has the ball at the moon.', 'unknown court spot'),
    'pronoun_first': ('he passes to 2.', 'pronoun'),
    'cut_nowhere': ('1 has the ball at the top. 2 cuts.', 'cut without a destination'),
    'options_without_screen': ('1 has the ball at the top. 1 passes to 2. Two options appear.', 'no ball screen'),
    'unknown_verb': ('1 has the ball at the top. 1 juggles the ball.', 'could not understand'),
    'shot_by_non_holder': ('1 has the ball at the top. 2 shoots.', 'shoots but'),
}


@pytest.mark.parametrize('name', sorted(VALID))
def test_valid_descriptions_compile_to_a_valid_board(name):
    pb = t2p.text_to_board(VALID[name], f'lab-t2p-test-{name.replace("_", "-")}')
    assert pb['schema'] == 'e2a.playbook/v1'
    assert validate_playbook(pb) == []
    b = pb['branches'][0]
    assert len(b['start']) == 10                                  # 5 attackers + auto man-to-man defence
    assert set(b['guards']) == {'X1', 'X2', 'X3', 'X4', 'X5'}
    assert b['ball'][0]['type'] in ('hold', 'dribble')


@pytest.mark.parametrize('name', sorted(FAILS))
def test_bad_descriptions_give_clear_errors(name):
    text, needle = FAILS[name]
    with pytest.raises(t2p.T2PError) as e:
        t2p.text_to_board(text, 'lab-t2p-bad')
    assert needle in str(e.value)
    assert e.value.hint is not None or e.value.phrase is not None


def test_spots_and_sides():
    p = t2p.Parser('1 has the ball')
    ctx = {'pos': {'O1': [5.4, 6.4], 'O2': [0, 8.6]}, 'holder': 'O1'}
    assert p.spot('left corner') == [-6.6, 1.2]
    assert p.spot('right elbow') == [2.45, 5.8]
    assert p.spot('weak side corner', 'O2', ctx)[0] < 0            # ball on the right -> weak side is the left
    assert p.spot('dunker spot', 'O2', ctx)[1] < 1.0
    assert p.spot('top') == [0.0, 8.6]


def test_spanish_is_detected_and_parsed():
    pb = t2p.text_to_board(VALID['spanish'], 'lab-t2p-es')
    assert pb['source']['lang'] == 'es'
    ev = [e['type'] for e in pb['branches'][0]['ball']]
    assert 'pass' in ev and ev[-1] == 'layup'


def test_options_share_the_prefix_with_inherits():
    pb = t2p.text_to_board(VALID['options'], 'lab-t2p-opts')
    a, b = pb['branches']
    assert b['inherits'] == a['id'] and b['diverge_at'] > 0
    assert a['ball'][-1]['player'] == 'O2' and b['ball'][-1]['player'] == 'O3'


def test_owner_example_auto_options_from_the_branch_engine():
    pb = t2p.text_to_board(VALID['owner_example'], 'lab-t2p-owner')
    ids = [b['id'] for b in pb['branches']]
    assert ids == ['DROP', 'SWITCH']
    assert pb['branches'][1]['inherits'] == 'DROP'
    scr = pb['branches'][0]['screens'][0]
    assert scr['screener'] == 'O4' and scr['user'] == 'O2' and scr['kind'] == 'ball'


def test_branch_engine_three_coverages_share_prefix():
    base = t2p.text_to_board('1 has the ball at the top. 5 sets a ball screen for 1.', 'lab-t2p-base')
    pb, info = br.derive(base, ['drop', 'switch', 'blitz'])
    assert [b['id'] for b in pb['branches']] == ['DROP', 'SWITCH', 'BLITZ']
    assert validate_playbook(pb) == []
    answers = {k: v['answer'] for k, v in info['branches'].items()}
    assert answers == {'DROP': 'pull-up', 'SWITCH': 'post-finish', 'BLITZ': 'kick-out'}
    assert all(b.get('diverge_at') == info['decision_t'] for b in pb['branches'][1:])


@pytest.mark.skipif(not NODE, reason='needs node for the engine dump')
def test_branch_engine_plays_validate_end_to_end(tmp_path):
    base = t2p.text_to_board('1 has the ball at the top. 5 sets a ball screen for 1.', 'lab-t2p-base')
    pb, info = br.derive(base, ['drop', 'switch', 'blitz'])
    res = br.validate(pb, str(tmp_path))
    assert res['ok'], res
    dumps = [v['dump'] for v in res['branches'].values()]
    same, worst = br.prefix_identical(dumps, info['decision_t'])
    assert same and worst < 1e-3


@pytest.mark.skipif(not NODE, reason='needs node for the engine dump')
def test_text_pnr_passes_board_to_play(tmp_path):
    import board_to_play as b2p
    pb = t2p.text_to_board(VALID['pnr_roll'], 'lab-t2p-pnr-roll')
    rep = b2p.convert(pb, str(tmp_path), run_engine=True, install=False, view_match=True)
    assert rep['branches'][0]['ok'], rep['branches'][0]
