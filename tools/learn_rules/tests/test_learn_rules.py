"""Regression tests of the E2A Learn rules engine (MASTER PROMPT v2, 28 Dec 2026).

One synthetic play / episode per rule: the bad version must raise the rule, the good version must not.
    python3 -m pytest -q tools/learn_rules/tests
"""
import json
import math
import os
import sys
import tempfile

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..')))

from learn_rules.model import Play, Episode  # noqa: E402
from learn_rules import checks_play as CP  # noqa: E402
from learn_rules import checks_episode as CE  # noqa: E402
from learn_rules.context import Context  # noqa: E402
from learn_rules.rules import RULES, MANUAL_CHECKLIST  # noqa: E402
from learn_rules import gate as G  # noqa: E402
from learn_rules import new_episode as NE  # noqa: E402

DT = 0.1


def track(fn, T):
    return [[round(i * DT, 3), *fn(i * DT)] for i in range(int(T / DT) + 1)]


def lerp(a, b, t0, t1):
    def f(t):
        u = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
        u = u * u * (3 - 2 * u)
        return [a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1])]
    return f


def still(p):
    return lambda t: [p[0], p[1]]


def play(tracks, ball, T=4.0, actions=None, **extra):
    players = [{'id': k, 'team': k[0]} for k in tracks]
    d = {'id': 'test', 'duration': T, 'players': players, 'tracks': {k: track(f, T) for k, f in tracks.items()},
         'ball': ball, 'actions': actions or {}}
    d.update(extra)
    return Play(d, name='test')


def rules(findings):
    return {f.rule for f in findings}


def sway(p, amp=0.6):
    """a player who keeps adjusting (never frozen)"""
    return lambda t: [p[0] + amp * math.sin(t * 1.3), p[1] + 0.3 * math.cos(t * 1.1)]


# ---------------------------------------------------------------- catalogue
def test_catalogue_is_complete():
    for k, v in RULES.items():
        assert v[1] in 'ABCDE' and v[2] in ('CRITICAL', 'MAJOR', 'MINOR') and v[3] in ('deterministic', 'heuristic'), k
    secs = {s for s, _ in MANUAL_CHECKLIST}
    assert {'02', '03', '05', '09', '10', '14', '17', '19', '20'} <= secs


# ---------------------------------------------------------------- A ball
def good_pass():
    return play({'O1': sway((0, 8)), 'O2': sway((5, 6)), 'X1': sway((0, 6.8)), 'X2': sway((4, 5))},
                [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 1.0},
                 {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.0, 't1': 1.6, 'lobbed': True},
                 {'type': 'hold', 'player': 'O2', 'from': 1.6, 'to': 4.0}])


def test_good_pass_is_clean():
    assert not rules(CP.check_ball_chain(good_pass()))


def test_catch_early():
    p = good_pass()
    p.ball[2]['from'] = 1.2
    assert 'CATCH_EARLY' in rules(CP.check_ball_chain(p))


def test_pass_from_nonholder():
    p = good_pass()
    p.ball[0]['to'] = 0.5
    p.ball.insert(1, {'type': 'hold', 'player': 'O2', 'from': 0.5, 'to': 1.0})
    r = rules(CP.check_ball_chain(p))
    assert 'PASS_FROM_NONHOLDER' in r


def test_ball_orphan():
    p = good_pass()
    p.ball[0]['to'] = 0.6
    assert 'BALL_ORPHAN' in rules(CP.check_ball_chain(p))


def test_pass_through_body_and_lob_is_fine():
    tr = {'O1': still((0, 8)), 'O2': still((6, 8)), 'X1': still((3, 8))}
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.0},
            {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.0, 't1': 1.5, 'style': 'chest'},
            {'type': 'hold', 'player': 'O2', 'from': 1.5, 'to': 4.0}]
    assert 'PASS_THROUGH' in rules(CP.check_ball_chain(play(tr, ball)))
    ball[1]['style'] = 'overhead'
    assert 'PASS_THROUGH' not in rules(CP.check_ball_chain(play(tr, ball)))


def test_pass_speed():
    tr = {'O1': still((0, 8)), 'O2': still((10, 8))}
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.0},
            {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.0, 't1': 1.3},
            {'type': 'hold', 'player': 'O2', 'from': 1.3, 'to': 4.0}]
    assert 'PASS_SPEED' in rules(CP.check_ball_chain(play(tr, ball)))           # 33 m/s
    ball[1]['t1'], ball[2]['from'] = 4.0, 4.0
    assert 'PASS_SPEED' in rules(CP.check_ball_chain(play(tr, ball)))           # floating ball 3.3 m/s
    ball[1]['t1'], ball[2]['from'] = 1.8, 1.8
    assert 'PASS_SPEED' not in rules(CP.check_ball_chain(play(tr, ball)))


def test_dead_ball_travel():
    tr = {'O1': lerp((0, 9), (0, 5), 0.2, 2.0)}
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 2.5}]
    assert 'DEAD_BALL_TRAVEL' in rules(CP.check_ball_chain(play(tr, ball)))
    ball[0]['dribble'] = True
    assert 'DEAD_BALL_TRAVEL' not in rules(CP.check_ball_chain(play(tr, ball)))


def test_hand_snap_between_holds_and_close_crosses():
    tr = {'O1': still((0, 8)), 'X1': still((0, 7))}
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.5, 'dribble': True, 'hand': 1},
            {'type': 'hold', 'player': 'O1', 'from': 1.55, 'to': 3.0, 'dribble': True, 'hand': -1}]
    assert 'HAND_SNAP' in rules(CP.check_dribble_hand(play(tr, ball)))
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 3.0, 'dribble': True, 'hand': 1, 'cross': [1.0, 1.1]}]
    assert 'HAND_SNAP' in rules(CP.check_dribble_hand(play(tr, ball)))
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 3.0, 'dribble': True, 'hand': 1, 'cross': [1.0, 2.0]}]
    assert 'HAND_SNAP' not in rules(CP.check_dribble_hand(play(tr, ball)))


def test_dribble_hand_follows_the_e2a_rule():
    # facing the rim at (0, 1.575) from y = 9, engine x > 0 is HIS LEFT: a drive to x = +5 is a LEFT-hand drive
    tr = {'O1': lerp((0, 9), (5, 6), 0.0, 2.5), 'X1': lerp((0, 7.5), (4, 5), 0.0, 2.5)}
    left = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 2.5, 'dribble': True, 'hand': -1}]
    right = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 2.5, 'dribble': True, 'hand': 1}]
    assert 'DRIBBLE_HAND' not in rules(CP.check_dribble_hand(play(tr, left)))
    assert 'DRIBBLE_HAND' in rules(CP.check_dribble_hand(play(tr, right)))
    right[0]['handRule'] = False                                               # documented technical exception
    assert 'DRIBBLE_HAND' not in rules(CP.check_dribble_hand(play(tr, right)))


# ---------------------------------------------------------------- B movement
def test_teleport_speed_accel():
    def jump(t):
        return [0.0 if t < 1.0 else 2.0, 8.0]
    assert 'TELEPORT' in rules(CP.check_motion(play({'O1': jump}, [])))
    fast = lerp((0, 2), (0, 26), 0.5, 2.5)                                     # 24 m in 2 s
    assert 'SPEED' in rules(CP.check_motion(play({'O1': fast}, [])))
    def snap(t):                                                               # 6 m/s -> 0 in 0.1 s
        return [0.0, 2 + 6 * min(t, 1.5)]
    assert 'ACCEL' in rules(CP.check_motion(play({'O1': snap}, [])))
    assert not rules(CP.check_motion(play({'O1': lerp((0, 2), (0, 8), 0.5, 3.0)}, [])))


def test_collision_and_screen_excuse():
    tr = {'O1': lerp((-3, 6), (3, 6), 0, 3), 'X1': lerp((3, 6), (-3, 6), 0, 3)}
    assert 'COLLISION' in rules(CP.check_motion(play(tr, [])))
    acts = {'O1': [{'type': 'screen', 'from': 1.0, 'to': 2.0}]}
    assert 'COLLISION' not in rules(CP.check_motion(play(tr, [], actions=acts)))


def test_circle():
    def circ(t):
        return [2 * math.cos(t * 3.2), 7 + 2 * math.sin(t * 3.2)]
    assert 'CIRCLE' in rules(CP.check_motion(play({'O1': circ}, [])))


def test_pause_before_finish():
    def stop_go(t):
        if t < 1.2:
            return [0.0, 9 - 4 * t]
        return [0.0, 9 - 4.8]
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 2.0, 'dribble': True},
            {'type': 'layup', 'player': 'O1', 't0': 2.0, 't1': 2.6}]
    assert 'PAUSE_BEFORE_FINISH' in rules(CP.check_motion(play({'O1': stop_go}, ball)))


def test_frozen_and_corner_exception():
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.0},
            {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.0, 't1': 1.6},
            {'type': 'hold', 'player': 'O2', 'from': 1.6, 'to': 2.6},
            {'type': 'pass', 'from': 'O2', 'to': 'O1', 't0': 2.6, 't1': 3.2},
            {'type': 'hold', 'player': 'O1', 'from': 3.2, 'to': 4.0}]
    tr = {'O1': sway((0, 8)), 'O2': sway((5, 6)), 'O3': still((-4, 6)), 'O4': still((-6.5, 1.5))}
    f = CP.check_frozen(play(tr, ball))
    who = {x.player for x in f if x.rule == 'FROZEN'}
    assert 'O3' in who                     # a wing who never re-evaluates
    assert 'O4' not in who                 # corner spot already right: may hold it (owner 20 Dec)


def test_defender_reacts():
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.0},
            {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.0, 't1': 1.6},
            {'type': 'hold', 'player': 'O2', 'from': 1.6, 'to': 4.0}]
    tr = {'O1': sway((0, 8)), 'O2': sway((5, 6)), 'X2': still((3.5, 5))}
    assert 'DEF_NO_REACT' in rules(CP.check_frozen(play(tr, ball)))
    tr['X2'] = lerp((3.5, 5), (4.6, 5.3), 1.0, 2.0)
    assert 'DEF_NO_REACT' not in rules(CP.check_frozen(play(tr, ball)))


# ---------------------------------------------------------------- C tactics
def drive_play(corner=True, helper=True):
    tr = {'O1': lerp((0, 8.5), (0.5, 3.0), 0.5, 2.5), 'O2': still((5, 6)), 'O3': still((-5, 6)),
          'O4': still((6.5, 1.5) if corner else (5.5, 5.5)), 'O5': still((-3, 6.5)),
          'X1': lerp((0, 7.3), (0.6, 3.8), 0.5, 2.5), 'X2': still((4, 5)), 'X3': still((-4, 5)),
          'X4': still((1.5, 2.2) if helper else (5, 4)), 'X5': still((-2.5, 5.5))}
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 3.0, 'dribble': True}]
    return play(tr, ball, T=3.0)


def test_corner_empty_and_empty_corner_action():
    assert 'CORNER_EMPTY' not in rules(CP.check_tactics(drive_play(corner=True)))
    assert 'CORNER_EMPTY' in rules(CP.check_tactics(drive_play(corner=False)))
    assert 'CORNER_EMPTY' not in rules(CP.check_tactics(drive_play(corner=False), {'corners': 'empty'}))


def test_low_man():
    assert 'NO_LOW_MAN' not in rules(CP.check_tactics(drive_play(helper=True)))
    assert 'NO_LOW_MAN' in rules(CP.check_tactics(drive_play(helper=False)))


def test_paint_crowd_same_spot_screen_effect():
    tr = {'O1': still((0, 3)), 'O2': still((1, 4)), 'O3': still((-1, 4.5)), 'X1': still((5, 9))}
    r = rules(CP.check_tactics(play(tr, [], T=2.0)))
    assert 'PAINT_CROWD' in r and 'SAME_SPOT' in r
    tr = {'O1': still((0, 8)), 'O5': still((4, 8)), 'X1': still((0, 7))}
    acts = {'O5': [{'type': 'screen', 'from': 0.5, 'to': 1.5}]}
    assert 'SCREEN_NO_EFFECT' in rules(CP.check_tactics(play(tr, [], T=2.0, actions=acts)))


# ---------------------------------------------------------------- D / E episode
def episode(items, words, shots=None, plays=None, voice=None):
    ep = {'id': 'e2al-test', 'fps': 30, 'words': words, 'shots': shots or [], 'plays': plays or {}}
    if voice:
        ep['voice'] = voice
    return Episode({'episode': ep, 'learn': items})


def W(text, start, step=0.3):
    out, t = [], start
    for w in text.split():
        out.append({'text': w, 'start': round(t, 2), 'end': round(t + step * 0.8, 2)})
        t += step
    return out


def test_chapter_intro_spoken_or_not():
    items = [{'type': 'chapter', 'n': 2, 'from': 10.0, 'to': 12.0, 'title': 'INDIVIDUAL RESPONSIBILITIES'}]
    assert 'CHAPTER_NO_VOICE' in rules(CE.check_chapters(episode(items, W('X1, the middle. He guards the ball', 11.9))))
    assert 'CHAPTER_NO_VOICE' not in rules(CE.check_chapters(episode(items, W('Individual responsibilities. X1, the middle.', 10.03))))


def test_chapter_hold():
    items = [{'type': 'chapter', 'n': 1, 'from': 10.0, 'to': 12.0, 'title': 'SCENARIOS'}]
    shots = [{'id': 's', 'at': 10.0, 'play': 'p', 'remap': [[0, 0], [5, 5]]}]
    assert 'CHAPTER_HOLD' in rules(CE.check_chapters(episode(items, W('Scenarios.', 10.0), shots)))
    shots = [{'id': 's', 'at': 10.0, 'play': 'p', 'remap': [[0, 0], [1.0, 0], [6, 5]]}]
    assert 'CHAPTER_HOLD' not in rules(CE.check_chapters(episode(items, W('Scenarios.', 10.0), shots)))


def test_mistake_needs_solution_in_video_and_no_fixed():
    shots = [{'id': 'm', 'at': 0, 'play': 'p', 'remap': [[0, 0], [5, 5]]},
             {'id': 's', 'at': 5, 'play': 'p', 'remap': [[0, 0], [5, 5]]}]
    v1 = [{'type': 'verdict', 'from': 0.5, 'to': 4.5, 'title': 'MISTAKE #1'}]
    assert 'MISTAKE_NO_SOLUTION' in rules(CE.check_texts(episode(v1, [], shots)))
    v2 = v1 + [{'type': 'verdict', 'from': 5.5, 'to': 9, 'title': 'THE RIGHT WAY'}]
    assert 'MISTAKE_NO_SOLUTION' not in rules(CE.check_texts(episode(v2, [], shots)))
    still_shots = [shots[0], {'id': 's', 'at': 5, 'play': 'p', 'remap': [[0, 2], [5, 2]]}]
    assert 'MISTAKE_NO_SOLUTION' in rules(CE.check_texts(episode(v2, [], still_shots)))   # solution = a still
    v3 = v1 + [{'type': 'verdict', 'from': 5.5, 'to': 9, 'title': 'FIXED'}]
    assert 'FIXED_WORD' in rules(CE.check_texts(episode(v3, [], shots)))


def test_outro_rules():
    out = [{'type': 'outro', 'from': 100.0, 'to': 104.0}]
    assert 'OUTRO_EARLY' in rules(CE.check_voice(episode(out, W('E2A Learn. More than a game.', 99.5))))
    assert not rules(CE.check_voice(episode(out, W('E2A Learn. More than a game.', 100.03))))
    assert 'OUTRO_MISSING' in rules(CE.check_voice(episode([], W('thanks', 99.0))))


def test_voice_gap_and_duplicate_word():
    ws = W('the help the help', 1.0) + W('then nothing', 12.0)
    r = rules(CE.check_voice(episode([{'type': 'outro', 'from': 20, 'to': 22}], ws + W('E2A Learn', 20.1))))
    assert 'VOICE_GAP' in r
    ws = W('the the help', 1.0)
    assert 'DUP_WORD' in rules(CE.check_voice(episode([], ws)))


def test_overlay_player_ids_and_premature_line():
    p = good_pass()
    shots = [{'id': 's', 'at': 0, 'play': 'k', 'remap': [[0, 0], [4, 4]],
              'ov3': [{'type': 'marker', 'player': 'O9', 'from': 0, 'to': 4},
                      {'type': 'passDash', 'src': 'O2', 'dst': 'O1', 't0': 3.0, 't1': 3.5, 'from': 0.2, 'to': 4}]}]
    e = episode([], [], shots, {'k': p.d})
    r = rules(CE.check_overlays(e))
    assert 'OV_UNKNOWN_PLAYER' in r and 'OV_PREMATURE' in r


def test_numbers_label():
    tr = {'O1': still((0, 8)), 'O2': still((4, 6)), 'O3': still((-4, 6)), 'X1': still((0, 5)), 'X2': still((1, 3))}
    p = play(tr, [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 4}])
    shots = [{'id': 's', 'at': 0, 'play': 'k', 'remap': [[0, 0], [4, 4]]}]
    good = [{'type': 'caption', 'from': 0.5, 'to': 3, 'text': '3 v 2: ATTACK THE FIRST DEFENDER'}]
    bad = [{'type': 'caption', 'from': 0.5, 'to': 3, 'text': '4 v 1'}]
    assert 'NUMBERS_LABEL' not in rules(CE.check_numbers(episode(good, [], shots, {'k': p.d})))
    assert 'NUMBERS_LABEL' in rules(CE.check_numbers(episode(bad, [], shots, {'k': p.d})))


def test_text_overload_and_trigger_sync():
    items = [{'type': 'caption', 'from': 0, 'to': 5, 'text': 'a'}, {'type': 'point', 'from': 0, 'to': 5, 'heading': 'b',
             'items': [{'text': 'Recover to the shooter', 'at': 2.0}]},
             {'type': 'badge', 'from': 0, 'to': 5, 'text': 'c'}, {'type': 'name', 'from': 0, 'to': 5, 'text': 'd'}]
    r = rules(CE.check_texts(episode(items, W('now the low man protects the rim', 1.5))))
    assert 'TEXT_OVERLOAD' in r and 'TRIGGER_DUP' in r
    r = rules(CE.check_texts(episode(items[1:2], W('then he must recover to the shooter', 1.5))))
    assert 'TRIGGER_DUP' not in r


# ---------------------------------------------------------------- context (§22)
def test_context_exception_is_specific():
    ctx = Context({'scenes': {'test': {'class': 'intentional_mistake', 'allow': [
        {'rule': 'FROZEN', 'player': 'O3', 't0': 0, 't1': 4, 'why': 'the mistake taught: O3 does not relocate'}]}}})
    assert not ctx.problems
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.0},
            {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.0, 't1': 1.6},
            {'type': 'hold', 'player': 'O2', 'from': 1.6, 'to': 4.0}]
    tr = {'O1': sway((0, 8)), 'O2': sway((5, 6)), 'O3': still((-4, 6)), 'O5': still((-3, 7))}
    fs = ctx.apply(CP.check_frozen(play(tr, ball)), 'test')
    by = {(f.player, f.allowed) for f in fs if f.rule == 'FROZEN'}
    assert ('O3', True) in by and ('O5', False) in by        # only the named player is excused


def test_context_refuses_vague_exceptions():
    bad = Context({'scenes': {'x': {'class': 'whatever', 'allow': [{'rule': 'FROZEN', 'why': 'because'},
                                                                   {'rule': 'NOPE', 'player': 'O1', 'why': 'xxxxxxxxxxxxxx'},
                                                                   {'rule': 'CHAPTER_HOLD', 'why': 'no window or player given'}]}}})
    assert len(bad.problems) == 4 and all(p.rule == 'CONTEXT_INVALID' for p in bad.problems)


# ---------------------------------------------------------------- gate + scaffold
def test_gate_verdicts(tmp_path):
    p = good_pass()
    shots = [{'id': 's', 'at': 1.2, 'play': 'k', 'remap': [[0, 0], [4, 4]]}]
    items = [{'type': 'chapter', 'n': 1, 'from': 0.0, 'to': 1.2, 'title': 'THE CONCEPT'},
             {'type': 'outro', 'from': 6.0, 'to': 8.0}]
    words = W('The concept. Pass and move.', 0.05) + W('E2A Learn. More than a game.', 6.05)
    props = {'episode': {'id': 'e2al-t', 'fps': 30, 'words': words, 'shots': shots, 'plays': {'k': p.d}}, 'learn': items}
    d = tmp_path / 'E2AL-T'
    d.mkdir()
    (d / 'props.json').write_text(json.dumps(props))
    assert G.main(['episode', str(d), '--out', str(d / 'qc')]) == 0
    rep = json.loads((d / 'qc' / 'rules_report.json').read_text())
    assert rep['verdict'].startswith('AUTO-PASS') and 'APPROVED' not in rep['verdict']
    assert rep['manual_checklist']
    props['learn'][0]['title'] = 'INDIVIDUAL RESPONSIBILITIES'
    (d / 'props.json').write_text(json.dumps(props))
    assert G.main(['episode', str(d), '--out', str(d / 'qc')]) == 2


def test_new_episode_scaffold(tmp_path, monkeypatch):
    monkeypatch.setattr(NE, 'REPO', str(tmp_path))
    monkeypatch.setattr(sys, 'argv', ['x', 'E2AL-999', 'Test lesson'])
    assert NE.main() == 0
    d = tmp_path / 'template' / 'learn' / 'episodes' / 'E2AL-999'
    plan = (d / 'PLAN.md').read_text()
    assert 'MASTER_PROMPT.md' in plan and 'PHASE 1' in plan and 'gate.py episode' in plan
    ctx = json.loads((d / 'rules_context.json').read_text())
    assert ctx['scenes'] == {} and not Context(ctx).problems
    (d / 'PLAN.md').write_text('mine')
    NE.main()
    assert (d / 'PLAN.md').read_text() == 'mine'                # never overwrites


# ---------------------------------------------------------------- real data (integration)
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
N01 = os.path.join(REPO, 'template', 'learn', 'episodes', 'E2AL-N01')


def test_real_episode_n01_runs_and_finds_the_owner_errors(tmp_path):
    if not os.path.exists(os.path.join(N01, 'props.json')):
        return
    rc = G.main(['episode', N01, '--out', str(tmp_path)])
    rep = json.loads((tmp_path / 'rules_report.json').read_text())
    got = {f['rule'] for f in rep['findings']}
    assert rc in (0, 2)
    assert 'CHAPTER_NO_VOICE' in got            # chapter cards never spoken: the E2AL-012 owner note of 28 Dec
    assert 'FROZEN' in got                      # still players while the ball moves: owner reviews 20-28 Dec
    assert all(f['master'] is not None for f in rep['findings'] if f['category'] in 'ABC' and f['t0'] is not None)


def test_outro_reference_is_centralised(tmp_path):
    pub = os.path.join(REPO, 'template', 'public')
    assert not CE.check_outro_ref(pub)                          # the approved E2AL-001 file, unchanged
    assert {f.rule for f in CE.check_outro_ref(str(tmp_path))} == {'OUTRO_REF'}


def test_missing_mix_is_critical(tmp_path):
    e = episode([], [], voice='nope/mix.wav')
    r = {f.rule: f.severity for f in CE.check_audio_file(e, os.path.join(REPO, 'template', 'public'))}
    assert r.get('AUDIO_FILE') == 'CRITICAL'


def test_integration_on_a_copy_of_a_real_scene(tmp_path):
    """copy of E2AL-N01 (never the original): inject errors, document one exception, check the gate sees exactly that"""
    if not os.path.exists(os.path.join(N01, 'props.json')):
        return
    props = json.load(open(os.path.join(N01, 'props.json')))
    d = tmp_path / 'E2AL-IT'
    d.mkdir()
    G.main(['episode', N01, '--out', str(tmp_path / 'base')])
    base = json.loads((tmp_path / 'base' / 'rules_report.json').read_text())
    # 1. inject: a FIXED stamp, an unknown player marker, a voice that starts before the outro logo
    props['learn'].append({'type': 'verdict', 'from': 160.5, 'to': 162.0, 'title': 'FIXED'})
    props['episode']['shots'][0].setdefault('ov3', []).append({'type': 'marker', 'player': 'X9', 'from': 1, 'to': 2})
    outro = next(i for i in props['learn'] if i['type'] == 'outro')
    w = next(w for w in props['episode']['words'] if w['text'].lower().startswith('e2a') and w['start'] >= outro['from'] - 1.5)
    w['start'] = outro['from'] - 0.5
    # 2. document ONE exception: the first FROZEN finding of the base report
    fz = next(f for f in base['findings'] if f['rule'] == 'FROZEN')
    key = fz['where'].split(' ')[0]
    (d / 'rules_context.json').write_text(json.dumps({'scenes': {key: {'class': 'intentional_mistake', 'allow': [
        {'rule': 'FROZEN', 'player': fz['player'], 't0': fz['t0'], 't1': fz['t1'], 'why': 'integration test: documented static player'}]}}}))
    (d / 'props.json').write_text(json.dumps(props))
    assert G.main(['episode', str(d), '--out', str(d / 'qc')]) == 2
    rep = json.loads((d / 'qc' / 'rules_report.json').read_text())
    got = {f['rule'] for f in rep['findings'] if not f['allowed']}
    assert {'FIXED_WORD', 'OV_UNKNOWN_PLAYER', 'OUTRO_EARLY'} <= got
    allowed = [f for f in rep['findings'] if f['allowed']]
    assert len(allowed) == 1 and allowed[0]['rule'] == 'FROZEN' and allowed[0]['player'] == fz['player']
    n_base = sum(1 for f in base['findings'] if f['rule'] == 'FROZEN')
    assert sum(1 for f in rep['findings'] if f['rule'] == 'FROZEN') == n_base          # exception hides nothing else
    assert os.path.getmtime(os.path.join(N01, 'props.json')) < os.path.getmtime(d / 'props.json')  # original untouched


def test_new_episode_help_creates_nothing():
    import subprocess
    r = subprocess.run([sys.executable, os.path.join(REPO, 'tools/learn_rules/new_episode.py'), '--help'], capture_output=True, text=True)
    assert r.returncode == 0 and not os.path.exists(os.path.join(REPO, 'template/learn/episodes/--help'))


def test_gate_finds_older_props_name(tmp_path):
    """older Learn folders keep <id>.props.json (E2AL-001 on main): the gate must find it without --props"""
    d = tmp_path / 'E2AL-OLD'
    d.mkdir()
    (d / 'e2alold.props.json').write_text(json.dumps({'episode': {'shots': [], 'words': [], 'plays': {}}, 'learn': []}))
    assert G.find_props(str(d)).endswith('e2alold.props.json')


def test_gate_runs_on_a_real_library_episode(tmp_path):
    """whatever real Learn episode this checkout has (N01 on yavgx0, E2AL-001 on main): the gate runs and reports"""
    for cand in (N01, os.path.join(REPO, 'template/learn/episodes/E2AL-001')):
        p = G.find_props(cand)
        if os.path.exists(p):
            rc = G.main(['episode', cand, '--props', p, '--out', str(tmp_path)])
            rep = json.loads((tmp_path / 'rules_report.json').read_text())
            assert rc in (0, 2) and rep['findings'] is not None and (tmp_path / 'RULES_REPORT.md').exists()
            return
    pytest.skip('no real Learn episode in this checkout')
