"""Tests for tools/mds/mds_subject_conflicts.py with synthetic protected-subject boxes."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import mds_subject_conflicts as SC


def subs(n=4, d=2.0, text='This is a two line subtitle that wraps'):
    lines = [text[:20], text[20:]]
    return {'groups': [{'id': i, 'start': i * d, 'end': i * d + d - 0.1, 'lines': lines, 'text': text} for i in range(n)]}


def ball_track(keys):
    return {'id': 'ball', 'kind': 'ball', 'keys': [{'t': t, 'x': x, 'y': y, 'w': 60, 'h': 60} for t, x, y in keys]}


def test_default_bottom_when_clean():
    r = SC.solve(subs(), {'frame': {'w': 1080, 'h': 1920}, 'tracks': [ball_track([(0, 500, 700), (8, 520, 720)])]})
    assert all(g['slot'] == 'bottom' for g in r['groups'])
    assert r['report']['uncleared'] == []


def test_moving_ball_forces_one_stable_move():
    # ball drops into the subtitle band during group 2 only (t 4..5.9)
    tr = ball_track([(0, 500, 600), (3.9, 500, 600), (4.0, 510, 1320), (5.9, 520, 1330), (6.0, 520, 600), (8, 520, 600)])
    r = SC.solve(subs(), {'frame': {'w': 1080, 'h': 1920}, 'tracks': [tr]})
    slots = [g['slot'] for g in r['groups']]
    assert slots[2] != 'bottom' and r['groups'][2]['cleared']
    assert slots[0] == slots[1] == slots[3] == 'bottom'
    assert r['groups'][2]['default_conflict']


def test_hysteresis_no_flip_flop_for_marginal_gain():
    # a player box grazes the top slot in every group: no jumping, stay at bottom
    tr = {'id': 'p1', 'kind': 'player', 'keys': [{'t': 0, 'x': 400, 'y': 260, 'w': 200, 'h': 80}, {'t': 9, 'x': 400, 'y': 260, 'w': 200, 'h': 80}]}
    r = SC.solve(subs(), {'frame': {'w': 1080, 'h': 1920}, 'tracks': [tr]})
    assert r['report']['position_changes'] == 0


def test_short_conflicts_prefer_stable_alternative():
    # two consecutive groups blocked at bottom -> both move to the same slot (one change out, one back)
    tr = ball_track([(1.9, 500, 1330), (6.0, 520, 1330)])
    r = SC.solve(subs(), {'frame': {'w': 1080, 'h': 1920}, 'tracks': [tr]})
    s = [g['slot'] for g in r['groups']]
    assert s[1] == s[2] != 'bottom'
    assert r['report']['position_changes'] <= 2


def test_uncleared_reported_when_every_slot_blocked():
    big = {'id': 'adv', 'kind': 'advantage', 'keys': [{'t': 0, 'x': 0, 'y': 200, 'w': 1080, 'h': 1400}, {'t': 9, 'x': 0, 'y': 200, 'w': 1080, 'h': 1400}]}
    r = SC.solve(subs(2), {'frame': {'w': 1080, 'h': 1920}, 'tracks': [big]})
    assert len(r['report']['uncleared']) == 2


def test_box_interpolation():
    tr = ball_track([(0, 0, 0), (2, 100, 200)])
    b = SC.box_at(tr, 1.0)
    assert abs(b['x'] - 50) < 1e-9 and abs(b['y'] - 100) < 1e-9
    assert SC.box_at(tr, 2.5) is None
