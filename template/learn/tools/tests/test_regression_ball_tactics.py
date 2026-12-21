#!/usr/bin/env python3
"""Regression tests of the E2A Continuous Learning System (V005): ball rules, animation and tactics.

Every test rebuilds ONE historic owner correction as a minimal synthetic play (never a master) and asserts that the
detector named in docs/e2a-learn/knowledge/errors.json catches the defect AND stays quiet on the corrected version.
Error ids in the test names = errors.json ids.

  python3 -m pytest template/learn/tools/tests/test_regression_ball_tactics.py -q
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'learn_knowledge'))
import learn_qa as Q  # noqa: E402
import detectors as D  # noqa: E402
import spacing_audit as SP  # noqa: E402
import ballhandling_audit as BH  # noqa: E402
from test_learn_qa import base_play, episode, still  # noqa: E402


def qa_codes(play, sev=('warn', 'error')):
    return [f['code'] for f in Q.scan(episode(play), 'FX')[1] if f['severity'] in sev]


def k_codes(play, sev=('warn', 'error')):
    return [f['code'] for f in D.scan_play(play) if f['severity'] in sev]


def line(p0, p1, t0, t1, T):
    """Track standing at p0 until t0, moving straight to p1 at t1, standing until T."""
    return [[0.0, *p0], [t0, *p0], [t1, *p1], [T, *p1]]


# ------------------------------------------------------------------------------------------------ ball rules
def test_err_ball_double_dribble_010():
    """E2AL-010 V5 5:42: O1 dribbles, gathers with two hands 0.5 s, dribbles again. V6: continuous dribble."""
    p = base_play()
    p['ball'] = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 1.5, 'dribble': True},
                 {'type': 'hold', 'player': 'O1', 'from': 1.5, 'to': 2.0},
                 {'type': 'hold', 'player': 'O1', 'from': 2.0, 'to': 3.2, 'dribble': True},
                 {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': 3.2, 't1': 3.8},
                 {'type': 'hold', 'player': 'O3', 'from': 3.8, 'to': 6.0}]
    assert 'B-DOUBLE-DRIBBLE' in qa_codes(p)
    fixed = copy.deepcopy(p)
    fixed['ball'][0:3] = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 3.2, 'dribble': True}]
    assert 'B-DOUBLE-DRIBBLE' not in qa_codes(fixed)


def test_err_ball_carry_006():
    """E2AL-006 V4 c3-screen: O4 walks 2.8 m with the ball in his hands, no dribble (B-CARRY)."""
    p = base_play()
    p['tracks']['O3'] = line((5.0, 6.2), (2.2, 6.2), 2.6, 4.2, 6.0)
    assert 'B-CARRY' in qa_codes(p)
    fixed = copy.deepcopy(p)
    fixed['ball'][2] = {'type': 'hold', 'player': 'O3', 'from': 2.6, 'to': 6.0, 'dribble': True}
    assert 'B-CARRY' not in qa_codes(fixed)


def test_err_ball_dribble_on_catch_003():
    """E2AL-003 V1 0:44 / 0:48 / 2:18: the dribble starts on the catch frame, the ball leaves the receiver's hands."""
    p = base_play()
    p['ball'][2] = {'type': 'hold', 'player': 'O3', 'from': 2.6, 'to': 6.0, 'dribble': True}
    assert 'CATCH' in [r[0] for r in BH.audit(p)]
    fixed = copy.deepcopy(p)
    fixed['ball'][2:3] = [{'type': 'hold', 'player': 'O3', 'from': 2.6, 'to': 2.9},
                          {'type': 'hold', 'player': 'O3', 'from': 2.9, 'to': 6.0, 'dribble': True}]
    assert 'CATCH' not in [r[0] for r in BH.audit(fixed)]


def test_err_ball_pass_slow_floating():
    """SYS-2 / B-PASS-SLOW: a 10 m pass that hangs 3 s (lob apex far above 3.4 m) reads as a floating ball."""
    p = base_play()
    p['ball'][1] = {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': 2.0, 't1': 4.6}
    p['ball'][2]['from'] = 4.6
    assert 'B-PASS-SLOW' in qa_codes(p)
    assert 'B-PASS-SLOW' not in qa_codes(base_play())


def test_err_ball_run_before_pass_006():
    """QUALITY_RULES 13 (E2AL-006 p1): the passer already runs before the release; the cut starts at the release."""
    p = base_play()
    p['ball'] = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 1.0, 'dribble': True},
                 {'type': 'hold', 'player': 'O1', 'from': 1.0, 'to': 2.5},
                 {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': 2.5, 't1': 3.1},
                 {'type': 'hold', 'player': 'O3', 'from': 3.1, 'to': 6.0}]
    p['tracks']['O1'] = [[0.0, 0.0, 8.6], [1.9, 0.0, 8.6], [2.5, -1.8, 7.2], [3.6, -3.5, 4.0], [6.0, -3.5, 4.0]]
    assert 'K-PASS-THEN-RUN' in [f['code'] for f in D.pass_then_run(p)]
    fixed = copy.deepcopy(p)
    fixed['tracks']['O1'] = [[0.0, 0.0, 8.6], [2.5, 0.0, 8.6], [3.6, -3.5, 4.0], [6.0, -3.5, 4.0]]
    assert D.pass_then_run(fixed) == []


def test_err_rule_3sec_004():
    """E2AL-004 V6 level-good: O5 3.1 s in the lane with front-court control (P0). V7: O5 relocates to the weak-side
    dunker spot outside the lane after 2.25 s."""
    T = 8.0
    p = base_play(T)
    p['ball'] = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': T, 'dribble': True}]
    p['tracks']['O5'] = [[0.0, 3.0, 3.7], [0.5, 0.0, 3.7], [T, 0.0, 3.7]]          # rolls in and stays
    assert 'T-3SEC' in qa_codes(p)
    fixed = copy.deepcopy(p)
    fixed['tracks']['O5'] = [[0.0, 3.0, 3.7], [0.5, 0.0, 3.7], [2.4, 0.0, 3.7], [3.0, -2.7, 1.5], [T, -2.7, 1.5]]
    assert 'T-3SEC' not in qa_codes(fixed)


# ------------------------------------------------------------------------------------------------ animation
def test_err_anim_bodies_overlap_013():
    """E2AL-013 V4 Mistake #5: attacker 5 ran through X5 (bodies crossing). V5: two steps to the block, no crossing."""
    p = base_play()
    p['tracks']['O5'] = line((6.4, 0.9), (2.0, 3.0), 0.5, 3.0, 6.0)
    p['tracks']['X5'] = still(4.2, 1.95, 6.0)
    assert 'A-OVERLAP' in qa_codes(p)
    fixed = copy.deepcopy(p)
    fixed['tracks']['O5'] = line((6.4, 0.9), (5.4, 0.9), 0.5, 1.5, 6.0)
    assert 'A-OVERLAP' not in qa_codes(fixed)


def test_err_anim_run_behind_board_013():
    """E2AL-013 V4: attacker 5 ran behind the backboard, outside the useful court (A-OOB)."""
    p = base_play()
    p['tracks']['O4'] = [[0.0, -6.4, 0.9], [1.0, -3.0, -1.2], [2.5, 3.0, -1.2], [3.5, 5.0, 1.0], [6.0, 5.0, 1.0]]
    assert 'A-OOB' in qa_codes(p)
    assert 'A-OOB' not in qa_codes(base_play())


def test_err_anim_reversal_spike_007():
    """E2AL-007 V4 0:09.4 / 1:34.2: X5 reverses at running speed (44 m/s^2): A-ACCEL / A-TURN on the 2D track."""
    p = base_play()
    p['tracks']['X2'] = [[0.0, -3.5, 5.6], [1.0, -3.5, 5.6], [1.6, -0.5, 5.6], [1.85, -1.6, 5.6], [2.6, -4.6, 5.6], [6.0, -4.6, 5.6]]
    c = qa_codes(p, ('info', 'warn', 'error'))
    assert 'A-ACCEL' in c or 'A-TURN' in c
    assert not {'A-ACCEL', 'A-TURN'} & set(qa_codes(base_play(), ('info', 'warn', 'error')))


def test_err_anim_stance_shuffle_011():
    """E2AL-011 V3 / 055 V2: defenders keep an 'alive shuffle' (0.4 m every 0.5 s) after arriving. V4: still in stance."""
    p = base_play()
    x0, y0 = p['tracks']['X3'][0][1:]
    tr = [[0.0, x0, y0]]
    for i in range(1, 12):
        tr.append([i * 0.5, x0 + (0.4 if i % 2 else 0.0), y0])
    tr.append([6.0, x0, y0])
    p['tracks']['X3'] = tr
    assert 'K-STANCE-SHUFFLE' in k_codes(p)
    fixed = copy.deepcopy(p)
    fixed['tracks']['X3'] = [[0.0, x0, y0], [1.4, x0 + 0.12, y0], [2.8, x0, y0], [4.2, x0 + 0.12, y0], [6.0, x0, y0]]
    assert 'K-STANCE-SHUFFLE' not in k_codes(fixed)


# ------------------------------------------------------------------------------------------------ tactics
def drive_play(corner_leaves=True, refill=False, cutter=False, weak_slides=True):
    """O2 drives baseline from the left wing; O4 starts in the left corner (E2AL-015 V3 corner/cut rules)."""
    T = 5.0
    p = base_play(T)
    p['ball'] = [{'type': 'hold', 'player': 'O2', 'from': 0.0, 'to': 2.6, 'dribble': True},
                 {'type': 'pass', 'from': 'O2', 'to': 'O1', 't0': 2.6, 't1': 3.1},
                 {'type': 'hold', 'player': 'O1', 'from': 3.1, 'to': T}]
    p['tracks']['O2'] = line((-5.0, 6.2), (-2.6, 1.4), 0.3, 2.6, T)
    p['tracks']['O4'] = line((-6.4, 0.9), (-3.0, 4.6), 0.8, 2.2, T) if corner_leaves else still(-6.4, 0.9, T)
    if refill:
        p['tracks']['O1'] = line((0.0, 8.6), (-6.2, 1.2), 0.4, 2.4, T)
    if cutter:
        p['tracks']['O5'] = line((6.4, 0.9), (-2.0, 0.6), 0.8, 2.4, T)        # baseline cut into the drive
    if weak_slides:
        p['tracks']['O3'] = line((5.0, 6.2), (3.6, 7.4), 0.6, 2.0, T)
    return p


def test_err_tact_corner_empty_015():
    """E2AL-015 V2 0:22/5:06: the corner leaves on the drive and nobody fills it. V3: 'a corner never stays empty'."""
    assert 'K-CORNER-EMPTY' in k_codes(drive_play(corner_leaves=True))
    assert 'K-CORNER-EMPTY' not in k_codes(drive_play(corner_leaves=False))
    assert 'K-CORNER-EMPTY' not in k_codes(drive_play(corner_leaves=True, refill=True))


def test_err_tact_cut_driver_path_015():
    """E2AL-015 V2 4:04: baseline drive with a baseline cut (the cut takes the driver's path). V3: no baseline cut."""
    assert 'K-CUT-DRIVER-PATH' in k_codes(drive_play(corner_leaves=False, cutter=True))
    assert 'K-CUT-DRIVER-PATH' not in k_codes(drive_play(corner_leaves=False))


def test_err_tact_drive_static_015():
    """E2AL-015 V3 item 10: on a middle drive the weak-side wing slides; nobody moving is flagged (info, coach)."""
    p = drive_play(corner_leaves=False, weak_slides=False)
    assert 'K-DRIVE-STATIC' in [f['code'] for f in D.drive_static(p)]
    assert D.drive_static(drive_play(corner_leaves=False, weak_slides=True)) == []


def short_corner_play(v3=True):
    """E2AL-057 2-1-2 zone, corner -> short corner pass. V2: X4 (ball-side low) leaves the corner shooter.
    V3: X5 (middle) plays the receiver, X4 stays in the corner."""
    T = 4.0
    p = base_play(T)
    p['tracks']['O4'] = still(6.6, 1.0, T)                      # corner shooter (passer's teammate)
    p['tracks']['O3'] = still(6.6, 4.5, T)                      # wing passer
    p['tracks']['O5'] = line((2.0, 3.5), (4.2, 1.2), 0.0, 1.0, T)   # flashes to the short corner
    p['ball'] = [{'type': 'hold', 'player': 'O3', 'from': 0.0, 'to': 1.0},
                 {'type': 'pass', 'from': 'O3', 'to': 'O5', 't0': 1.0, 't1': 1.5},
                 {'type': 'hold', 'player': 'O5', 'from': 1.5, 'to': T}]
    p['tracks']['X4'] = line((5.9, 1.4), (4.0, 1.25), 1.0, 1.7, T) if not v3 else still(5.9, 1.5, T)
    p['tracks']['X5'] = line((1.0, 2.6), (3.4, 1.4), 1.0, 1.7, T) if v3 else still(1.0, 2.6, T)
    p['tracks']['X3'] = still(-1.5, 2.2, T)
    return p


def test_err_tact_short_corner_057():
    assert 'K-SHORT-CORNER' in k_codes(short_corner_play(v3=False))
    assert 'K-SHORT-CORNER' not in k_codes(short_corner_play(v3=True))


def help_play(meet_y):
    """O2 drives middle; the low man X5 helps and meets him at (0.3, meet_y). E2AL-009 V5: help waits under the rim."""
    T = 4.0
    p = base_play(T)
    for pl in p['players']:
        if pl['team'] == 'X':
            pl['guards'] = 'O' + pl['id'][1]
    p['ball'] = [{'type': 'hold', 'player': 'O2', 'from': 0.0, 'to': 3.0, 'dribble': True},
                 {'type': 'hold', 'player': 'O2', 'from': 3.0, 'to': T}]
    p['tracks']['O2'] = line((-5.0, 6.2), (0.3, 1.9), 0.3, 3.0, T)
    p['tracks']['X2'] = line((-3.8, 5.2), (-1.3, 3.6), 0.5, 3.0, T)         # beaten, trailing behind
    p['tracks']['X5'] = line((5.0, 1.0), (0.4, meet_y), 0.6, 2.6, T)
    return p


def test_err_tact_lowman_late_009():
    assert 'K-HELP-LATE' in k_codes(help_play(meet_y=1.8))          # X5 waits under the rim
    assert 'K-HELP-LATE' not in k_codes(help_play(meet_y=3.6))      # V6: the low man stops the ball before the restricted area


def test_err_tact_help_commit_009():
    """E2AL-009 V5 1:47 'COMMIT': the gap defender leaves the nearest pass; kick-out to his man, nobody rotates."""
    p = help_play(meet_y=3.6)
    p['ball'] = [{'type': 'hold', 'player': 'O2', 'from': 0.0, 'to': 2.6, 'dribble': True},
                 {'type': 'pass', 'from': 'O2', 'to': 'O1', 't0': 2.6, 't1': 3.1},
                 {'type': 'hold', 'player': 'O1', 'from': 3.1, 'to': 4.0}]
    p['tracks']['O2'] = line((-5.0, 6.2), (-1.0, 3.2), 0.3, 2.6, 4.0)
    p['tracks']['X1'] = line((0.0, 7.0), (-1.2, 4.0), 0.6, 2.4, 4.0)          # commits on the drive
    assert 'K-HELP-COMMIT' in k_codes(p)
    fixed = copy.deepcopy(p)
    fixed['tracks']['X1'] = [[0.0, 0.0, 7.0], [1.4, -0.9, 6.0], [2.4, -0.1, 7.6], [4.0, -0.1, 7.6]]   # stunt + recover
    assert 'K-HELP-COMMIT' not in k_codes(fixed)


def test_err_tact_not_goal_side_060():
    """E2AL-060 V3 0:27: after the switch X5 ends behind the attacker on the outside. V4: 1.15 m, between him and the rim."""
    p = base_play()
    for pl in p['players']:
        if pl['team'] == 'X':
            pl['guards'] = 'O' + pl['id'][1]
    p['tracks']['O3'] = line((3.0, 3.0), (5.6, 6.0), 0.5, 2.5, 6.0)
    p['tracks']['X3'] = line((2.5, 2.5), (6.6, 7.4), 0.5, 3.0, 6.0)
    assert 'K-NOT-GOAL-SIDE' in [f['code'] for f in D.not_goal_side(p)]
    fixed = copy.deepcopy(p)
    fixed['tracks']['X3'] = line((2.5, 2.5), (4.9, 5.1), 0.5, 3.0, 6.0)
    assert D.not_goal_side(fixed) == []


def three_v_two(v3=True):
    """E2AL-019 V2 4:22: both off-ball attackers in similar outside spots. V3: one wide in the corner, one near the rim."""
    T = 4.0
    p = {'id': '3v2', 'duration': T, 'actions': {}, 'marks': {},
         'players': [{'id': i, 'team': i[0]} for i in ('O1', 'O2', 'O3', 'X1', 'X2')],
         'tracks': {'O1': line((0.0, 13.0), (0.0, 7.0), 0.0, 2.0, T),
                    'O2': line((-5.5, 13.0), (-6.4, 1.0), 0.0, 2.0, T),
                    'O3': line((5.5, 13.0), (2.9, 1.2) if v3 else (5.8, 5.5), 0.0, 2.0, T),
                    'X1': still(0.0, 5.0, T), 'X2': still(0.5, 2.0, T)},
         'ball': [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': T, 'dribble': True}]}
    return p


def test_err_tact_3v2_spacing_019():
    assert 'K-3V2-SPACING' in k_codes(three_v_two(v3=False))
    assert 'K-3V2-SPACING' not in k_codes(three_v_two(v3=True))


def test_err_tact_same_spot_051():
    """E2AL-051 V2 2:21: the post and the runner share the same baseline spot (post must be high, at the elbow): CLOSE."""
    p = base_play()
    p['tracks']['O4'] = still(4.2, 1.2, 6.0)
    p['tracks']['O5'] = still(4.9, 1.0, 6.0)
    assert 'CLOSE' in [r[0] for r in SP.audit(p)]
    fixed = copy.deepcopy(p)
    fixed['tracks']['O5'] = still(2.7, 5.05, 6.0)          # V3: high, at the elbow
    assert 'CLOSE' not in [r[0] for r in SP.audit(fixed)]
