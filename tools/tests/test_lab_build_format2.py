"""Tests for tools/lab/formats/build_format2.py (formatsB, Lab S2): facts from real plays, plans, owner-rule checks.
  python3 -m pytest -q tools/tests/test_lab_build_format2.py
No render: the facts step runs node (template/src/lab/formats2/facts.mts) on the canonical play files.
"""
import copy
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'lab', 'formats'))
import build_format2 as B  # noqa: E402

FORMATS = ['mind', 'detail', 'euro']


@pytest.fixture(scope='module')
def plans():
    out = {}
    for f in FORMATS:
        play, path = B.load_play(B.DEFAULT_PLAY[f])
        F = B.facts(f, path)
        out[f] = (play, F, B.build_plan(f, play, F))
    return out


@pytest.mark.parametrize('fmt', FORMATS)
def test_plan_passes_owner_checks(plans, fmt):
    _, _, plan = plans[fmt]
    assert B.check_plan(plan) == []
    assert 12 <= plan['duration'] <= 25


@pytest.mark.parametrize('fmt', FORMATS)
def test_deterministic(plans, fmt):
    play, F, plan = plans[fmt]
    assert B.build_plan(fmt, play, F) == plan


def test_mind_facts_and_numbers_from_data(plans):
    _, F, plan = plans['mind']
    assert F['handler'] == 'O1' and F['receiver'] == 'O4'
    assert F['lookA']['t'] < F['pass']['t0'] and F['lookB']['t'] < F['pass']['t0']
    lane_b = next(l for l in F['lookB']['lanes'] if l['receiver'] == 'O4')
    labels = [o.get('label', '') for o in plan['overlays']]
    assert any(f"{lane_b['clearance']:.1f} M" in l for l in labels)   # number on screen = number in the facts
    assert any(f"{F['catchWindow']['d']:.1f} M" in l for l in labels)
    assert plan['cards'][0]['sub'].startswith('A fictional E2A')        # thoughts only for a fictional player
    assert (plan['seq']['n'] - 1) / 30 <= 6.0


def test_detail_measures_from_wedge(plans):
    _, F, plan = plans['detail']
    assert F['wedge']['inWay'] is True and F['wedge']['blockGap'] == pytest.approx(0.43, abs=0.01)
    vals = [r['value'] for r in plan['readouts']]
    assert f"{F['wedge']['blockGap']:.2f} m" in vals and f"{F['body']['offDeg']}°" in vals
    assert 'not gaze' in F['body']['basis']
    zs = [s for s in plan['segs'] if s.get('zoom')]
    assert zs and all(s['zoom']['scale'] <= 1.35 for s in zs)
    assert any(s.get('slow') for s in plan['segs'])
    # replay at normal speed: a segment that plays pt at rate 1 after the slow motion
    slow_i = next(i for i, s in enumerate(plan['segs']) if s.get('slow'))
    rp = plan['segs'][slow_i + 1]
    assert rp['pt1'] - rp['pt0'] == pytest.approx(rp['t1'] - rp['t0'], abs=1e-3)
    # red only on the defender (authored error in the play notes)
    reds = [o for o in plan['overlays'] if o.get('error')]
    assert reds and all(o['team'] == 'X' for o in reds)


def test_euro_spacing_rules(plans):
    _, F, plan = plans['euro']
    assert F['movers'] and F['movers'][0]['toZone'].endswith('corner')
    assert 'not a score or probability' in F['basis']
    kinds = {c['type'] for c in plan['cards']}
    assert {'cinematic', 'lower', 'end'} <= kinds
    assert any(s['plate'] == 'board' for s in plan['segs']) and any(s['plate'] == 'still' for s in plan['segs'])
    assert 'seq' not in plan          # no 3D clip in this format (CPU budget): 3D stills + 2D board


def test_checker_catches_violations(plans):
    _, _, plan = plans['mind']
    bad = copy.deepcopy(plan)
    t = bad['overlays'][0]['t0']
    bad['overlays'] += [dict(B.ov(t, t + 1, 'ring', a='O2')), dict(B.ov(t, t + 1, 'ring', a='O3'))]
    assert any('tactical overlays' in e for e in B.check_plan(bad))
    bad = copy.deepcopy(plan)
    bad['overlays'][0]['error'] = True
    bad['overlays'][0]['team'] = 'O'
    assert any('red/error' in e for e in B.check_plan(bad))
    bad = copy.deepcopy(plan)
    bad['subs'][0]['text'] = 'He sees the roller and thinks pass'
    assert any('banned wording' in e for e in B.check_plan(bad))
    bad = copy.deepcopy(plan)
    bad['subs'][0]['text'] = 'A 63 % chance to score'
    assert any('banned wording' in e for e in B.check_plan(bad))
    bad = copy.deepcopy(plan)
    bad['segs'][-1]['t1'] = 30.0
    bad['duration'] = 30.0
    assert any('duration' in e for e in B.check_plan(bad))
    bad = copy.deepcopy(plan)
    bad['subs'][0]['text'] = 'word ' * 40
    assert any('2 lines' in e or 'reading speed' in e for e in B.check_plan(bad))


def test_wrap_lines():
    assert B.wrap_lines('Short line.') == 1
    assert B.wrap_lines('A longer subtitle that wraps onto two lines') == 2


def test_srt(tmp_path, plans):
    _, _, plan = plans['euro']
    p = tmp_path / 'x.srt'
    B.write_srt(plan, str(p))
    txt = p.read_text()
    assert txt.count('-->') == len(plan['subs']) and '00:00:0' in txt


# ------------------------------------------------------------------ formatsfix: text-collision / safe-area check (probe.mts geometry)
@pytest.fixture(scope='module')
def placed(plans):
    out = {}
    for f in FORMATS:
        play, F, _ = plans[f]
        plan = B.build_plan(f, play, F)
        frames = B.probe(plan)
        B.place_labels(plan, frames)
        out[f] = (plan, frames)
    return out


@pytest.mark.parametrize('fmt', FORMATS)
def test_v2_layout_clean(placed, fmt):
    plan, frames = placed[fmt]
    assert B.check_layout(plan, frames) == []
    assert B.check_plan(plan) == []


def test_detail_v1_readout_position_is_caught(placed):
    plan = copy.deepcopy(placed['detail'][0])
    for r in plan['readouts']:
        r['y'] = 1110                                   # v1
    errs = B.check_layout(plan)
    assert any('readout' in e and 'touches subtitle' in e for e in errs)
    assert all(r['y'] == B.READOUT_LOW_Y for r in placed['detail'][0]['readouts'])


def test_euro_v1_defects_are_caught(placed):
    plan = copy.deepcopy(placed['euro'][0])
    plan['boardScale'] = 1.0                             # v1: edge-to-edge board
    for c in plan['cards']:
        c.pop('y', None)                                # v1: lower thirds at y 800
    for s in plan['segs']:
        if s.get('still') == 'corner':
            s['still'] = 'wide0'                        # v1: RULE 1 on the wide still
    for o in plan['overlays']:
        o.pop('ls', None)
    errs = B.check_layout(plan)
    assert any("'FILLED'" in e and ('clipped' in e or 'frame edge' in e) for e in errs)
    assert any("'DRIFT' clipped" in e for e in errs)
    assert any('lower third' in e and 'covers' in e for e in errs)


def test_label_rect_wraps_long_chips():
    one = B.label_rect({'kind': 'ring', 'label': 'HELPED', 'at': [540, 900]})
    two = B.label_rect({'kind': 'ring', 'label': 'HELPED ON THE DRIVE', 'at': [540, 900]})
    assert one[3] - one[1] < two[3] - two[1] and two[2] - two[0] <= 440


def test_euro_board_not_edge_to_edge(placed):
    plan = placed['euro'][0]
    assert plan['boardScale'] < 1
    x0, _, x1, _ = B._board_rect(plan)
    assert x0 >= 60 and x1 <= 1020
