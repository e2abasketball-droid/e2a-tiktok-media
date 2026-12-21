"""Tests for tools/lab/formats/build_format.py (Lab S2 formatsA). No renders: pure functions on synthetic frames + real builds
(engine frame dumps via node, decision_sim v3) of the three prototype episodes."""
import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'formats'))
import build_format as bf  # noqa: E402


def fr(t, **P):
    return {'t': t, 'P': {k: list(v) + [0, 0, 0, 0] for k, v in P.items()}}


def track(T, f):
    return [fr(round(i / 30, 4), **f(i / 30)) for i in range(int(T * 30) + 1)]


# ------------------------------------------------------------------ pure analysis
def test_divergence_and_prefix():
    a = track(2, lambda t: {'O1': (0, 5), 'X1': (0, 4)})
    b = track(2, lambda t: {'O1': (0, 5), 'X1': (0, 4) if t < 1 else (1.0, 4)})
    assert bf.divergence(a, a) is None
    assert abs(bf.divergence(a, b) - 1.0) < 0.04
    assert bf.prefix_max_diff([a, b], 1.0) == 0.0
    assert bf.prefix_max_diff([a, b], 2.0) == pytest.approx(1.0)


def test_first_faulty_defender_ignores_later_rotation():
    # X3 leaves first (t=1), X4 rotates more but later (t=1.5): the fault is X3
    a = track(3, lambda t: {'O1': (0, 6), 'X3': (0 if t < 1 else 2 * (t - 1), 3), 'X4': (0 if t < 1.5 else 4 * (t - 1.5), 2)})
    b = track(3, lambda t: {'O1': (0, 6), 'X3': (0, 3), 'X4': (0, 2)})
    who, t = bf.first_faulty_defender(a, b, 0.8)
    assert who == 'X3' and 1.3 < t < 1.5
    mean_who, _, _ = bf.fault_defender(a, b, 0, 3)
    assert mean_who == 'X4'           # the mean-deviation heuristic would blame the wrong man


def test_sync_point():
    a = track(3, lambda t: {'O2': (0, 5), 'X3': (0, 3)})
    b = track(3, lambda t: {'O2': (0.5 if 0.5 < t < 1.2 else 0, 5), 'X3': (0, 3) if t < 2 else (1, 3)})
    s, worst = bf.sync_point(a, b, 1.9)
    assert 1.2 <= s <= 1.9 and worst == pytest.approx(0.5)


def test_sync_metrics_measure_to_the_sync_point_not_to_the_error():
    # identical until 1.0, drift of 0.02 m (under tol) until 1.5, then X3 leaves (0.6 m at 1.8): the error onset window ends at 1.9
    a = track(3, lambda t: {'O2': (0, 5), 'X3': (0, 3)})
    b = track(3, lambda t: {'O2': (0, 5), 'X3': (0 if t <= 1.0 else 0.02 if t < 1.5 else 2 * (t - 1.5), 3)})
    m = bf.sync_metrics(a, b, 1.9)
    assert abs(m['identical_until_t'] - 1.0) < 0.04
    assert 1.5 <= m['sync_t'] < 1.55                      # last frame within 0.05 m
    assert m['max_diff_to_sync_m'] == pytest.approx(0.04, abs=0.021)   # only the sub-tolerance drift
    assert m['max_diff_to_error_onset_m'] == pytest.approx(0.8, abs=0.07)  # the old (misleading) number: includes the divergence
    assert m['error_onset_t'] == 1.9
    assert bf.sync_point(a, b, 1.9) == (m['sync_t'], m['max_diff_to_sync_m'])


def test_view_window_clamped_and_time_limited():
    a = track(2, lambda t: {'O1': (0, 6 if t < 1 else 13)})
    assert bf.view_window([a], t0=0, t1=0.9) == pytest.approx(8.5)     # floor
    assert bf.view_window([a]) == pytest.approx(12.0)                   # ceiling


def test_overlay_peak():
    ov = [{'k': 'ring', 'start': 0, 'end': 4}, {'k': 'lane', 'start': 1, 'end': 2}, {'k': 'tape', 'start': 2, 'end': 3},
          {'k': 'title', 'start': 0, 'end': 9}]
    assert bf.overlay_peak(ov) == 2
    ov.append({'k': 'arrow', 'start': 1.5, 'end': 2.5})
    assert bf.overlay_peak(ov) == 3


def _minimal(**kw):
    p = {'duration': 15, 'titles': [{'start': 0, 'end': 3, 'role': 'hook', 'text': 'H'}, {'start': 12, 'end': 15, 'role': 'question', 'text': 'Q?'}],
         'overlays': [], 'captions': [], 'compare': None, 'meta': {'fault': None}}
    p.update(kw)
    return p


def test_check_rules():
    assert bf.check_rules(_minimal()) == []
    assert any('DURATION' in e for e in bf.check_rules(_minimal(duration=30)))
    assert any('HOOK' in e for e in bf.check_rules(_minimal(titles=[{'start': 0, 'end': 5, 'role': 'hook', 'text': 'H'},
                                                                    {'start': 12, 'end': 15, 'role': 'question', 'text': 'Q'}])))
    assert any('QUESTION' in e for e in bf.check_rules(_minimal(titles=[{'start': 0, 'end': 3, 'role': 'hook', 'text': 'H'}])))
    red = [{'k': 'ring', 'who': 'O2', 'tone': 'red', 'start': 0, 'end': 1}]
    assert any('RED' in e for e in bf.check_rules(_minimal(overlays=red)))
    ok_red = [{'k': 'ring', 'who': 'X3', 'tone': 'red', 'start': 0, 'end': 1}]
    assert bf.check_rules(_minimal(overlays=ok_red, meta={'fault': 'X3'})) == []
    assert any('RED' in e for e in bf.check_rules(_minimal(overlays=ok_red, meta={'fault': 'X4'})))
    assert any('SPLIT' in e for e in bf.check_rules(_minimal(split=True)))


def test_text_helpers():
    assert bf.outcome_text('1 has the ball. — coverage branches — blitz: X5 and X1 trap O1 -> kick-out') == ('BLITZ', 'X5 and X1 trap O1', 'KICK-OUT THREE')
    assert bf.x_ids('X5 and X1 trap O1, X5 again') == ['X5', 'X1']
    tag, line = bf.short_reason({'id': 'pass:O4', 'why': {'lane': 'interceptable', 'by': 'X4', 'receiver_best': 'shoot',
                                                         'receiver_shot': {'zone': 'three', 'status': 'contested'}}})
    assert tag == 'CAN BE PICKED OFF' and 'X4' in line and 'contested three' in line
    assert bf.short_reason({'id': 'shoot', 'why': {'zone': 'three', 'status': 'open', 'nearest': 'X2', 'd': 2.3}})[0] == 'OPEN'
    assert bf.default_label('pass:O5') == 'PASS TO 5'


# ------------------------------------------------------------------ real builds (node frame dumps, no render)
node = pytest.mark.skipif(subprocess.run(['node', '--version'], capture_output=True).returncode != 0, reason='node missing')


@node
def test_build_iq_horns():
    p = bf.build_iq('horns-rp-b-stay-v3', 7.4, ['pass:O5', 'pass:O4', 'shoot'], expect='pass:O5')
    assert p['meta']['best'] == 'pass:O5' and bf.check_rules(p) == []
    assert len(p['cards'][0]['items']) == 3 and p['countdown'][0]['n'] == 3
    assert p['cards'][0]['highlight'][-1]['tone'] == 'best'           # the best read is revealed last
    with pytest.raises(SystemExit):
        bf.build_iq('horns-rp-b-stay-v3', 7.4, expect='pass:O4')     # coached answer disagrees with the model -> refuse


@node
def test_build_wrongright_lm():
    p = bf.build_wrongright(*bf.LM_PAIR)
    m = p['meta']
    assert bf.LM_PAIR == ('lab-lm-wrong-v4', 'lab-lm-right-v4') and m['plays'] == list(bf.LM_PAIR)
    assert m['fault'] == 'X3' and m['open_man'] == 'O3' and bf.check_rules(p) == []
    reds = [o for o in p['compare']['wrong']['overlays'] + p['compare']['right']['overlays'] if o.get('tone') == 'red']
    assert reds and all(o['who'] == 'X3' for o in reds)
    assert p['compare']['wrong']['plates'][0]['t0'] == p['compare']['right']['plates'][0]['t0'] == m['sync_t']


@node
def test_lm_v4_pair_sync_metrics_are_honest():
    m = bf.build_wrongright(*bf.LM_PAIR)['meta']
    assert 'max_diff_before_sync_m' not in m                   # the misleading name is gone
    # lmpair: 0.000 m up to the fork (GUESS at 2.429 s); at 30 Hz the last identical frame is 2.467
    assert 2.4 <= m['identical_until_t'] <= m['sync_t'] <= m['error_onset_t'] <= m['error_t']
    assert m['max_diff_to_sync_m'] <= 0.05 < m['max_diff_to_error_onset_m']
    # the old failing pair really differs from 0.13 s: its prefix number is large, and now it says so under the right name
    old = bf.build_wrongright('lab-lm-wrong-v2', 'lab-lm-right-v3')['meta']
    assert old['identical_until_t'] < 0.2 and old['max_diff_to_sync_m'] > 0.5


def test_v4_pair_is_the_default_everywhere():
    sh = open(os.path.join(REPO, 'tools', 'lab', 'formats', 'episodes.sh')).read()
    assert '--wrong lab-lm-wrong-v4 --right lab-lm-right-v4' in sh and 'lab-lm-wrong-v2' not in sh and 'lab-lm-right-v3' not in sh
    src = open(bf.__file__).read()
    assert "default=LM_PAIR[0]" in src and "default=LM_PAIR[1]" in src and 'lab-lm-wrong-v2 --right' not in src
    sit = json.load(open(os.path.join(REPO, 'tools', 'lab', 'bbintel', 'situations.json')))
    lm = next(x for x in sit['situations'] if x['name'] == 'Low man')
    ids = lm['canonical_play_ids']
    assert ids[:2] == list(bf.LM_PAIR) and 'lab-lm-right-v3' not in ids


@node
def test_build_three_pnr():
    p = bf.build_three(['lab-s2-pnr-drop', 'lab-s2-pnr-switch', 'lab-s2-pnr-blitz'])
    assert p['meta']['prefix_max_diff_m'] <= 1e-3 and bf.check_rules(p) == []
    assert [b['coverage'] for b in p['meta']['branches']] == ['DROP', 'SWITCH', 'BLITZ']
    assert sum(1 for pl in p['plates'] if pl['t0'] == 0) == 1            # shared setup shown once
    assert len(p['fx']) == 2                                              # rewinds between branches


@node
def test_cli_writes_props(tmp_path):
    out = tmp_path / 'e.json'
    rc = bf.main(['--format', 'three', '--plays', 'lab-s2-pnr-drop,lab-s2-pnr-switch,lab-s2-pnr-blitz', '--out', str(out)])
    assert rc == 0
    d = json.load(open(out))
    assert set(d['plays']) == {'lab-s2-pnr-drop', 'lab-s2-pnr-switch', 'lab-s2-pnr-blitz'} and 12 <= d['duration'] <= 25


# ------------------------------------------------------------------ formatsfix: layout + label placement + text-collision check
import reel_layout as RL  # noqa: E402


def _synth(players, overlays, captions=None, cards=None, dur=2.0, ymax=9.0):
    """props on one synthetic static play: players {id: (x, y)}"""
    frames = [{'t': round(i / 30, 4), 'P': {k: [v[0], v[1], 0, 0, 0, 0] for k, v in players.items()}} for i in range(int(dur * 30) + 1)]
    p = {'format': 'x', 'fps': 30, 'duration': dur, 'view': {'ymax': ymax}, 'plays': {'P': {'duration': dur}},
         'plates': [{'start': 0, 'end': dur, 'play': 'P', 't0': 0, 't1': dur}], 'overlays': overlays, 'titles': [],
         'captions': captions or [], 'cards': cards or [], 'countdown': [], 'lowerThirds': [], 'compare': None, 'meta': {}}
    p['layout'] = RL.layout_of(p)
    return p, (lambda pid: frames)


def test_layout_fills_the_dead_band():
    p, _ = _synth({'O1': (0, 6)}, [], captions=[{'start': 0, 'end': 2, 'text': 'One line.'}])
    L = p['layout']
    assert L['ymax'] > 9.0 and L['captionTop'] + 2 * RL.CAP['lh'] <= RL.CONTENT_BOTTOM + 1
    # v1 layout (board = view only) left a ~340 px empty band above the reel UI: the check reports it
    v1 = dict(L, h=9.0 * 72 * 0.9, ymax=9.0, bottom=400 + 9.0 * 72 * 0.9, captionTop=400 + 9.0 * 72 * 0.9 + 40)
    p['layout'] = v1
    assert any('EMPTY BAND' in e for e in RL.text_collisions(p, lambda pid: _synth({'O1': (0, 6)}, [])[1](pid)))


def test_text_collision_catches_label_on_label_and_placement_fixes_it():
    # the IQ defect: the holder's YOU pill and the CONTEST tape pill of a 0.9 m tape sit on top of each other
    ovs = [{'k': 'ring', 'who': 'O1', 'tone': 'gold', 'label': 'YOU', 'start': 0, 'end': 2},
           {'k': 'tape', 'a': 'O1', 'b': 'X5', 'tone': 'white', 'label': 'CONTEST', 'start': 0, 'end': 2}]
    p, fo = _synth({'O1': (0, 6.0), 'X5': (0.0, 5.1)}, ovs)
    errs = RL.text_collisions(p, fo)
    assert any('overlap' in e or 'covers player' in e for e in errs)
    RL.place_labels(p, fo)
    assert RL.text_collisions(p, fo) == []
    assert any(o['lp'] != [0, 0] for o in p['overlays'])


def test_label_clipped_at_the_endline_is_moved_inside():
    # a ring on a player near the endline: the default pill (above him) would leave the board
    ovs = [{'k': 'ring', 'who': 'X3', 'tone': 'white', 'label': 'SWITCH', 'start': 0, 'end': 2}]
    p, fo = _synth({'X3': (6.8, 0.3), 'O3': (7.0, 1.2)}, ovs)
    assert any('clipped' in e or 'covers player' in e for e in RL.text_collisions(p, fo))
    RL.place_labels(p, fo)
    assert RL.text_collisions(p, fo) == []


def test_caption_into_reel_ui_and_text_overlap():
    long = 'word ' * 30
    p, fo = _synth({'O1': (0, 6)}, [], captions=[{'start': 0, 'end': 2, 'text': long.strip()}])
    assert any('reel UI' in e for e in RL.text_collisions(p, fo))


@node
def test_v1_iq_defects_are_caught_and_v2_is_clean():
    p = bf.build_iq('horns-rp-b-stay-v3', 7.4, ['pass:O5', 'pass:O4', 'shoot'], expect='pass:O5')
    sc = 0.84
    h = p['view']['ymax'] * 72 * sc
    p['layout'] = {'scale': sc, 'h': h, 'ymax': p['view']['ymax'], 'left': (1080 - 1080 * sc) / 2, 'top': 400, 'bottom': 400 + h,
                   'cardsTop': 422 + h, 'captionTop': 422 + h + 270}          # v1 geometry, no label offsets
    v1 = RL.text_collisions(p, bf.dump)
    assert any('"YOU" and "CONTEST 0.9 M" overlap' in e for e in v1)
    bf.finalize(p)
    assert bf.check_rules(p, bf.dump) == []
    # caption and on-screen tape agree on the rounding (0.88 m -> "0.9")
    cap = next(c['text'] for c in p['captions'] if c['text'].startswith('C:'))
    assert '0.9 m' in cap and '0.88' not in cap


@node
def test_v2_wr_and_three_pass_the_layout_check():
    wr = bf.finalize(bf.build_wrongright(*bf.LM_PAIR, wrong_label='GUESSES', right_label='STAYS BETWEEN'))
    assert bf.check_rules(wr, bf.dump) == []
    th = bf.finalize(bf.build_three(['lab-s2-pnr-drop', 'lab-s2-pnr-switch', 'lab-s2-pnr-blitz']))
    assert bf.check_rules(th, bf.dump) == []
    assert th['layout']['ymax'] > th['view']['ymax']                      # the board fills the old dead band


@node
def test_cli_clean_twin(tmp_path):
    out = tmp_path / 'c.json'
    assert bf.main(['--format', 'three', '--plays', 'lab-s2-pnr-drop,lab-s2-pnr-switch,lab-s2-pnr-blitz', '--out', str(out), '--clean']) == 0
    d = json.load(open(out))
    assert d['clean'] is True and 'layout' in d
