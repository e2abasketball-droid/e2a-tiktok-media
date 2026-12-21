"""Innovation Lab S2 wave 4 / ownerfix: the owner's example sentence end to end.
  - defender path avoidance on the ENGINE path (tools/lab/bbintel/def_avoid.py; opt-in / 'auto', wave-1/2 boards byte-identical)
  - branches.derive BLITZ from the owner sentence: no duplicate track time (text2play.snap_contiguous)
  - short-pass flight floor (blitz pocket pass >= 6 m/s for test-play)
  - lab-s2-pnr-low-man-help-out: low man re-authored without the 3-seconds violation (new id, old file untouched)
  - pipeline gates run bb_checks on every play (fail early)
    python3 -m pytest -q tools/tests/test_lab_ownerfix.py
"""
import json
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
for p in (('tools', 'lab', 'bbintel'), ('tools', 'playbook'), ('tools', 'lab', 'playbook'), ('tools', 'lab', 'ball'),
          ('tools', 'lab', 'qc'), ('tools', 'lab', 'pipeline')):
    sys.path.insert(0, os.path.join(REPO, *p))

import text2play as t2p  # noqa: E402
import branches as br  # noqa: E402
import author_situations as au  # noqa: E402
import def_avoid as da  # noqa: E402
from compiler import compile_branch  # noqa: E402
from schema import validate_playbook  # noqa: E402

OWNER = au.OWNER_EXAMPLE
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
NODE = shutil.which('node') is not None and os.path.isdir(os.path.join(REPO, 'template', 'node_modules'))


def owner_base():
    """the BASE board text2play hands to branches.derive for the owner sentence."""
    cap = {}
    orig = br.derive

    def spy(pb, covs, **kw):
        cap.setdefault('base', json.loads(json.dumps(pb)))
        return orig(pb, covs, **kw)
    br.derive = spy
    try:
        t2p.text_to_board(OWNER, 'lab-t2p-owner-literal')
    finally:
        br.derive = orig
    return cap['base']


def dup_times(pb):
    out = []
    for b in pb['branches']:
        for pid, wp in compile_branch(pb, b['id'])['tracks'].items():
            out += [(b['id'], pid, a[0]) for a, c in zip(wp, wp[1:]) if c[0] <= a[0] + 1e-9]
    return out


# ------------------------------------------------------------------ 1. defender path avoidance
def test_owner_drop_defender_no_longer_runs_through_the_dribbler():
    plain = t2p.text_to_board(OWNER, 'o', avoid_defense=False)
    fixed = t2p.text_to_board(OWNER, 'o')
    before, after = da.board_min_sep(plain), da.board_min_sep(fixed)
    assert before['DROP'][0] < da.TRIGGER and {before['DROP'][1], before['DROP'][2]} == {'O2', 'X2'}   # the reported defect
    assert after['DROP'][0] >= 0.8, after
    assert after['SWITCH'] == before['SWITCH']                    # untouched branch (above the trigger)
    assert validate_playbook(fixed) == []
    log = fixed['source']['def_avoid']['changes']
    assert log and all(c['pid'].startswith('X') for c in log)     # only defenders are re-planned


def test_owner_shared_prefix_untouched():
    """only legs after the decision time move: the DROP prefix (shared by SWITCH) is byte-identical."""
    plain = t2p.text_to_board(OWNER, 'o', avoid_defense=False)
    fixed = t2p.text_to_board(OWNER, 'o')
    T = fixed['branches'][1]['diverge_at']
    for pid, legs in plain['branches'][0]['movements'].items():
        pre = [m for m in legs if (m.get('t1') if m.get('kind') == 'hold' else m.get('t0', 0)) < T - 1e-6]
        assert fixed['branches'][0]['movements'][pid][:len(pre)] == pre, pid
    assert fixed['branches'][1] == plain['branches'][1]


def test_replanned_leg_respects_feasible_time():
    fixed = t2p.text_to_board(OWNER, 'o')
    plain = t2p.text_to_board(OWNER, 'o', avoid_defense=False)
    tr, _ = da.engine_tracks(fixed, 'DROP')
    for c in fixed['source']['def_avoid']['changes']:
        new = [m for m in fixed['branches'][0]['movements'][c['pid']] if 'dur' in m]
        old = [m for m in plain['branches'][0]['movements'][c['pid']] if 'dur' in m]
        old_paths = [(m['via'], m['to']) for m in old]
        for m in new:
            if (m['via'], m['to']) in old_paths:
                continue                       # only shifted in time (path as the scheduler wrote it)
            a0 = list(tr[c['pid']].pos(m['t0']))
            need = da._feasible_dur(a0, [*m['via'], m['to']], m['kind'])
            assert m['dur'] >= need - 2e-3, (m, need)


def test_auto_keeps_wave1_and_wave2_boards_byte_identical():
    """every installed text2play / branches board is above the trigger: 'auto' changes nothing."""
    for key in ('lab-s2-shallow-cut', 'lab-s2-flare', 'lab-s2-split', 'lab-s2-nail-help', 'lab-s2-backdoor-text'):
        txt = au.TEXT_SITUATIONS[key][1]
        a = t2p.text_to_board(txt, 'x', avoid_defense=False)
        b = t2p.text_to_board(txt, 'x')
        assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True), key
    base = t2p.text_to_board(au.PNR_BASE, 'b')
    for cov in ('drop', 'switch', 'blitz', 'hedge', 'help', 'ice'):
        a, _ = br.derive(base, [cov], avoid_defense=False)
        b, _ = br.derive(base, [cov])
        assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True), cov


def test_mode_false_and_screen_contact_exempt():
    pb = t2p.text_to_board(OWNER, 'o', avoid_defense=False)
    same, info = da.avoid_defense(pb, False)
    assert same is pb and not info['used']
    # the screener and the defender he screens are meant to touch around the screen window: not a collision
    w = da.screen_windows(pb, 'DROP')
    assert ('O4', 'X2') in w


# ------------------------------------------------------------------ 2. BLITZ duplicate track time
def test_blitz_from_owner_sentence_has_no_duplicate_track_time():
    fam, _ = br.derive(owner_base(), ['drop', 'switch', 'blitz'])
    assert dup_times(fam) == []
    for b in fam['branches']:
        compile_branch(fam, b['id'])


def test_snap_contiguous_unit():
    legs = [{'kind': 'trap', 't0': 3.706, 'via': [], 'to': [0, 1], 'dur': 1.891},
            {'kind': 'trap', 't0': 5.597, 'via': [], 'to': [0, 2], 'dur': 1.0},
            {'kind': 'defend', 't0': 7.5, 'via': [], 'to': [0, 3], 'dur': 0.6}]
    out = t2p.snap_contiguous(legs)
    assert out[1]['t0'] == legs[0]['t0'] + legs[0]['dur']          # exactly the float the compiler computes
    assert out[2] == legs[2] and legs[1]['t0'] == 5.597              # a real gap is kept; input not mutated
    from compiler import build_track
    wp = build_track('X2', [0, 0], out, 9.0)
    assert all(b[0] > a[0] for a, b in zip(wp, wp[1:]))
    wp_old = build_track('X2', [0, 0], legs, 9.0)
    assert any(b[0] <= a[0] for a, b in zip(wp_old, wp_old[1:]))   # the defect this fixes


def test_blitz_pocket_pass_flies_at_least_6_mps():
    """test-play wants every pass at 6-14 m/s: the 1.5 m pocket pass used to fly 0.3 s (5.1 m/s)."""
    import math
    fam, _ = br.derive(owner_base(), ['blitz'])
    tr, _ = da.engine_tracks(fam, 'BLITZ')
    passes = [e for e in fam['branches'][0]['ball'] if e['type'] == 'pass' and e['t0'] > 2.0]
    assert passes
    for e in passes:
        a, b = tr[e['from']].pos(e['t0']), tr[e['to']].pos(e['t1'])
        v = math.hypot(a[0] - b[0], a[1] - b[1]) / (e['t1'] - e['t0'])
        assert v >= 5.9, (e, v)


# ------------------------------------------------------------------ 3. low man re-authored
def test_low_man_help_out_installed_new_id_and_old_untouched():
    new = json.load(open(os.path.join(PLAYS, 'lab-s2-pnr-low-man-help-out.json')))
    assert new['id'] == 'lab-s2-pnr-low-man-help-out'
    old = json.load(open(os.path.join(PLAYS, 'lab-s2-pnr-low-man-help.json')))
    assert old['id'] == 'lab-s2-pnr-low-man-help'
    sj = json.load(open(os.path.join(REPO, 'tools', 'lab', 'bbintel', 'situations.json')))
    lm = next(s for s in sj['situations'] if s['name'] == 'Low man')
    assert lm['new_plays'][0]['id'] == 'lab-s2-pnr-low-man-help-out' and lm['new_plays'][0]['installed']


def test_help_out_driver_stops_outside_the_restricted_area():
    base = t2p.text_to_board(au.PNR_BASE, 'b')
    fam, _ = br.derive(base, ['help_out'])
    o1 = [m for m in fam['branches'][0]['movements']['O1'] if 'to' in m]
    assert abs(o1[-1]['to'][0]) > 2.45 + 0.3


@pytest.mark.skipif(not NODE, reason='needs node for the engine dump')
def test_bb_checks_three_seconds_old_error_new_clean(tmp_path):
    import bb_checks as BB
    res = {}
    for pid in ('lab-s2-pnr-low-man-help', 'lab-s2-pnr-low-man-help-out'):
        path = os.path.join(PLAYS, pid + '.json')
        D = json.load(open(BB.dump_play(path, str(tmp_path / (pid + '.json')))))
        F, _ = BB.run_all(json.load(open(path)), D)
        res[pid] = [f for f in F if f['check'] == 'THREE_SECONDS']
    assert any(f['cls'] == 'ERROR' for f in res['lab-s2-pnr-low-man-help'])
    assert res['lab-s2-pnr-low-man-help-out'] == []


# ------------------------------------------------------------------ 4. pipeline gates run bb_checks
@pytest.mark.skipif(not NODE, reason='needs node for the engine dump')
def test_pipeline_gate_blocks_three_seconds_early(tmp_path):
    import stages as S
    g_old = S.gate_play(os.path.join(PLAYS, 'lab-s2-pnr-low-man-help.json'), str(tmp_path))
    assert any(b.startswith('BB_CHECKS THREE_SECONDS O1') for b in g_old['blocking'])
    assert g_old['checks']['bb_checks']['ERROR'] >= 1
    g_new = S.gate_play(os.path.join(PLAYS, 'lab-s2-pnr-low-man-help-out.json'), str(tmp_path))
    assert not g_new['blocking'], g_new['blocking']
    assert g_new['checks']['bb_checks']['ERROR'] == 0


def test_pipeline_turn_budget_flag_is_opt_in():
    import run as R
    import stages as S
    import argparse
    a = argparse.Namespace(format='three')
    assert S.STAGE_SPECS['play']['params'](a) == {'format': 'three', 'turn_budget': False}
    a.turn_budget = True
    assert S.STAGE_SPECS['play']['params'](a)['turn_budget'] is True
    assert 'tools/lab/qc/bb_checks.py' in S.STAGE_SPECS['gates']['tools']
    assert R.main  # CLI exposes --turn-budget (parsed in main)
