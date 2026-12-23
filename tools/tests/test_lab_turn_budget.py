"""motionfix (Innovation Lab S2): turn-in-place budget (tools/lab/motion/turn_budget.py) + pb2v --turn-budget opt-in."""
import copy
import json
import math
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(REPO, 'tools', 'lab', 'motion'), os.path.join(REPO, 'tools', 'lab', 'playbook')]
import turn_budget as TB  # noqa: E402

PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
NODE = shutil.which('node') is not None


def synth_dump(step_at=1.0, turn_deg=170.0, fps=60, dur=3.0, k=26.0):
    """one standing player whose heading follows the rig spring answering a target step (what rig.ts does)"""
    frames, h, v, dt = [], 0.0, 0.0, 1.0 / 120
    tgt = lambda t: 0.0 if t < step_at else math.radians(turn_deg)
    rows, t = [], 0.0
    while t <= dur + 1e-9:
        err = TB.wrap(tgt(t) - h)
        v += (k * k * err - 2 * k * v) * dt
        h = TB.wrap(h + v * dt)
        rows.append((t, h))
        t += dt
    for i in range(int(dur * fps) + 1):
        tt = i / fps
        hh = rows[min(len(rows) - 1, int(round(tt * 120)))][1]
        frames.append({'t': tt, 'P': {'O4': [1.0, 5.0, 0.0, 0.0, hh, hh]}, 'B': [0, 0, 1], 'h': None, 'fl': None})
    return {'fps': fps, 'frames': frames}


def test_min_jerk_profile():
    assert TB.min_jerk(0) == 0 and TB.min_jerk(1) == 1
    assert abs(TB.min_jerk(0.5) - 0.5) < 1e-9
    # numeric peak slope of the profile = 1.875 (MJ_PEAK used to size the ramp)
    peak = max((TB.min_jerk((i + 1) / 1000) - TB.min_jerk(i / 1000)) * 1000 for i in range(1000))
    assert abs(peak - TB.MJ_PEAK) < 1e-3


def test_spring_step_is_detected_with_the_measured_peak():
    d = synth_dump(turn_deg=172.5)
    ev = TB.yaw_events(d)
    assert len(ev) == 1 and ev[0]['player'] == 'O4'
    assert 1600 < ev[0]['peak'] < 1800          # lab-s2-zoom O4 measured 1716 deg/s for a 172.5 deg step
    assert abs(abs(ev[0]['turn_deg']) - 172.5) < 2
    assert TB.qc2_yaw(d)                         # qc2's own rule flags it (ERROR > 1080 deg/s for 4 frames)


def test_ramp_respects_budget_and_locks():
    d = synth_dump(step_at=1.0)
    play = {'duration': 3.0, 'actions': {'O4': [{'type': 'screen', 'from': 0.2, 'to': 0.85, 'face': 'X2'}]}, 'ball': []}
    ev = TB.yaw_events(d)[0]
    acts, info = TB.plan_ramp(play, d, ev, budget=540)
    assert acts and info['planned_peak'] <= 545
    # the ramp never starts inside the screen's facing window (unpadded) and is chronological
    assert info['ramp'][0] >= 0.85 - 1e-6
    assert all(a['type'] == 'face' and isinstance(a['face'], float) for a in acts)
    assert [a['from'] for a in acts] == sorted(a['from'] for a in acts)
    # staircase steps small enough for the spring (<= budget / 60 Hz = 9 deg)
    steps = [abs(TB.wrap(b['face'] - a['face'])) for a, b in zip(acts, acts[1:])]
    assert max(steps) <= math.radians(540 / 60) + 1e-3
    # pre-rotation: part of the turn happens before the jump (window allows it)
    assert info['pre_rotation_s'] > 0


def test_ramp_ends_where_a_following_face_action_takes_over():
    d = synth_dump(step_at=1.65)
    play = {'duration': 3.0, 'actions': {'O4': [{'type': 'screen', 'from': 1.75, 'to': 2.6, 'face': 'X2'}]}, 'ball': []}
    ev = TB.yaw_events(d)[0]
    acts, info = TB.plan_ramp(play, d, ev)
    assert info['ramp'][1] <= 1.75 + 1e-6


def test_palm_fix_only_for_legacy_held_ball_shots():
    shot_from_hold = {'ball': [{'type': 'hold', 'player': 'O2', 'from': 6.5, 'to': 8.3}, {'type': 'shot', 'player': 'O2', 't0': 8.3, 't1': 9.3}]}
    ok, why = TB.palm_fix(shot_from_hold)
    assert ok and shot_from_hold['catchV2'] is True
    shot_from_dribble = {'ball': [{'type': 'hold', 'player': 'O2', 'from': 6.5, 'to': 8.3, 'dribble': True},
                                  {'type': 'shot', 'player': 'O2', 't0': 8.3, 't1': 9.3}]}
    assert TB.palm_fix(shot_from_dribble)[0] is False and 'catchV2' not in shot_from_dribble
    already = dict(shot_from_hold, catchV2=True)
    assert TB.palm_fix(already)[0] is False


def test_pb2v_turn_budget_is_opt_in():
    import pb2v
    assert pb2v.TURN_BUDGET is False


@pytest.mark.skipif(not NODE, reason='node needed (engine dump)')
def test_fix_hammer_b_rim_engine_only_actions_of_the_turner_change():
    src = json.load(open(os.path.join(PLAYS, 'hammer-b-rim.json')))
    d0 = TB.dump(src)
    assert any(p == 'O4' for p, *_ in TB.qc2_yaw(d0))       # the approved play has the snapped O4 open-up (1593 deg/s)
    P, log, before, after, d1 = TB.fix_play(src, d0=d0)
    assert before and not after
    assert P['tracks'] == src['tracks'] and P['ball'] == src['ball']
    for k in src:
        if k != 'actions':
            assert P[k] == src[k]
    for pid in src['actions']:
        if pid != 'O4':
            assert P['actions'][pid] == src['actions'][pid]
    assert P['actions']['O4'][-1] == src['actions']['O4'][-1]          # the screen action kept, ramps in front
    # the fixed turn peaks under qc2's heuristic (600 deg/s) with the same direction and size
    ev = [e for e in TB.yaw_events(d1, detect=600) if e['player'] == 'O4' and 3.3 < e['t_peak'] < 4.2]
    assert not ev


@pytest.mark.skipif(not NODE, reason='node needed (engine dump)')
@pytest.mark.parametrize('pid', ['lab-s2-zoom-tb', 'lab-s2-wing-pnr-drop-tb', 'hammer-b-rim-ss-tb'])
def test_installed_plays_have_no_qc2_yaw_error(pid):
    P = json.load(open(os.path.join(PLAYS, pid + '.json')))
    assert not TB.qc2_yaw(TB.dump(P))
    assert any(a.get('tb') == TB.VERSION for acts in P['actions'].values() for a in acts)
