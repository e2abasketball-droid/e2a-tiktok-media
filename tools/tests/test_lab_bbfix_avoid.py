"""Innovation Lab S2 wave 2 / bbfix: attacker collision avoidance in text2play + branches (tools/lab/bbintel/)."""
import json
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
for p in (('tools', 'lab', 'bbintel'), ('tools', 'playbook'), ('tools', 'lab', 'playbook'), ('tools', 'lab', 'ball')):
    sys.path.insert(0, os.path.join(REPO, *p))

import text2play as t2p  # noqa: E402
import branches as br  # noqa: E402
import author_situations as au  # noqa: E402
from schema import validate_playbook  # noqa: E402

NODE = shutil.which('node') is not None
OWNER = ('The player 3 has the ball up top, passes to player 2, cuts to the weak side, player 4 sets a screen and then two '
         'possible offensive options appear')
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')


def test_owner_literal_sentence_parses_into_two_reads():
    pb = t2p.text_to_board(OWNER, 'lab-t2p-owner-literal')
    assert [b['id'] for b in pb['branches']] == ['DROP', 'SWITCH']
    assert validate_playbook(pb) == []
    scr = pb['branches'][0]['screens'][0]
    assert scr['screener'] == 'O4' and scr['user'] == 'O2'
    # the screener starts at the elbow on the handler's (O2's) side: no walk across the top
    st = pb['branches'][0]['start']
    assert st['O4'][0] * st['O2'][0] > 0


def test_auto_mode_keeps_wave1_boards_byte_identical():
    """boards that were already clear (wave 1) do not change: avoidance only runs when the model shows bodies < SEP_OK."""
    for txt in (au.TEXT_SITUATIONS['lab-s2-shallow-cut'][1], au.TEXT_SITUATIONS['lab-s2-nail-help'][1], au.PNR_BASE):
        a = t2p.text_to_board(txt, 'x', avoid_offense=False)
        b = t2p.text_to_board(txt, 'x')
        assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    base = t2p.text_to_board(au.PNR_BASE, 'b')
    for cov in ('drop', 'switch', 'blitz', 'hedge'):
        a, _ = br.derive(base, [cov], avoid_offense=False)
        b, _ = br.derive(base, [cov])
        assert json.dumps(a['branches'], sort_keys=True) == json.dumps(b['branches'], sort_keys=True), cov


@pytest.mark.parametrize('key', ['lab-s2-flare', 'lab-s2-split', 'lab-s2-backdoor-text'])
def test_avoidance_raises_model_separation(key):
    txt = au.TEXT_SITUATIONS[key][1]
    old = t2p.text_to_board(txt, 'x', avoid_offense=False)
    new = t2p.text_to_board(txt, 'x')
    col = new['source'].get('collision')
    assert col and col['avoid_offense']
    assert col['model_min_sep'][0] >= t2p.SEP_OK
    assert validate_playbook(new) == []
    assert old != new


def test_low_man_and_ice_branches_use_avoidance_and_clear():
    base = t2p.text_to_board(au.PNR_BASE, 'b')
    for cov in ('help', 'ice'):
        _, info = br.derive(base, [cov])
        row = info['branches'][cov.upper()]
        assert row['avoid_offense'] is True
        assert row['model_min_sep'][0] >= 0.45, row['model_min_sep']


def test_branches_post_T_collision_model_uses_state_at_T():
    """bug fixed: scheduler_from replayed post-T legs from the PLAY START, so a player standing still after T was seen at his
    opening spot by every collision check."""
    base = t2p.text_to_board(au.PNR_BASE, 'b')
    flat = br.resolve_branch(base, base['default_branch'])
    screen, T = br.find_decision(flat)
    b, pos, busy, holder, ball_t, kept = br.state_at(base, base['default_branch'], T)
    sch = br.scheduler_from(b, pos, busy, holder, ball_t, T, screen)
    assert all(sch.pos_at(k, T + 1.0) == list(pos[k]) for k in pos)


def test_new_lab_s2_plays_installed_and_not_overwritten():
    for pid in ('lab-s2-flare', 'lab-s2-split', 'lab-s2-backdoor-text', 'lab-s2-pnr-low-man-help', 'lab-s2-pnr-ice', 'lab-s2-wing-pnr-switch'):
        P = json.load(open(os.path.join(PLAYS, pid + '.json')))
        assert P['id'] == pid
    sj = json.load(open(os.path.join(REPO, 'tools', 'lab', 'bbintel', 'situations.json')))
    inst = {n['id'] for s in sj['situations'] for n in s['new_plays'] if n['installed']}
    assert {'lab-s2-flare', 'lab-s2-split', 'lab-s2-backdoor-text', 'lab-s2-pnr-low-man-help', 'lab-s2-pnr-ice', 'lab-s2-wing-pnr-switch'} <= inst


@pytest.mark.skipif(not NODE, reason='needs node for the engine dump')
def test_owner_example_passes_pb2v_phases_1_to_4(tmp_path):
    import pb2v
    pb = t2p.text_to_board(OWNER, 'lab-t2p-owner-literal')
    path = tmp_path / 'owner.playbook.json'
    path.write_text(json.dumps(pb))
    res = pb2v.run(str(path), str(tmp_path / 'out'), until='edit')
    st = {p['phase']: p['status'] for p in res['phases']}
    assert all(st[ph] in ('PASS', 'WARN') for ph in ('board', 'play', 'reads', 'edit')), (st, [e['code'] for e in res['errors']])


@pytest.mark.skipif(not NODE, reason='needs node for the engine dump')
@pytest.mark.parametrize('key', ['lab-s2-flare', 'lab-s2-split'])
def test_fixed_situations_pass_board_to_play(tmp_path, key):
    import board_to_play as b2p
    pb = t2p.text_to_board(au.TEXT_SITUATIONS[key][1], key)
    rep = b2p.convert(pb, str(tmp_path), run_engine=True, install=False, view_match=True)
    assert rep['branches'][0]['ok'], rep['branches'][0].get('test_play')
