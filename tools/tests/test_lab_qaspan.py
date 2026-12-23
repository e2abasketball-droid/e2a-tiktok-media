"""Innovation Lab S2 wave 6 team H (qaspan): per-span kinds, designed blacks / blinks, shown play windows, engine isolation.
  python3 -m pytest -q tools/tests/test_lab_qaspan.py           (about 1-2 min: two real engine solves per play in the isolation test)"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
QC = os.path.join(REPO, 'tools', 'lab', 'qc')
sys.path[:0] = [QC, os.path.join(QC, 'regressions'), os.path.join(REPO, 'tools', 'lab')]
import spans as SP  # noqa: E402
import video_profiles as VP  # noqa: E402

F = lambda cls, chk, t0, t1, **kw: dict({'cls': cls, 'check': chk, 'player': None, 't0': t0, 't1': t1, 'note': 'x', 'source': 't', 'value': None}, **kw)

MIXED = {'kind_spans': [{'t0': 0, 't1': 6.4, 'kind': 'silent_3d_prototype', 'label': '3D plate'},
                        {'t0': 6.4, 't1': 14.3, 'kind': 'silent_2d_prototype', 'label': 'board'},
                        {'t0': 17.7, 't1': 19.9, 'kind': 'card', 'label': 'end card'}],
         'designed': [{'t0': 1.0, 't1': 1.3, 'checks': ['BLACK_FRAMES', 'RT_BLACK'], 'why': 'stinger over black'}],
         'play_windows': {'E': [{'p0': 0.2, 'p1': 4.95, 'v0': 6.4, 'v1': 14.3}]}}


# ------------------------------------------------------------------ (a) spans
def test_load_validates():
    sp = SP.load(MIXED)
    assert len(sp['kind_spans']) == 3 and sp['designed'][0]['why']
    with pytest.raises(ValueError):
        SP.load({'kind_spans': [{'t0': 0, 't1': 1, 'kind': 'cartoon'}]})
    with pytest.raises(ValueError):
        SP.load({'designed': [{'t0': 0, 't1': 1, 'why': ''}]})
    assert SP.load(None) is None
    r = SP.load({'play_windows': {'D': [{'p0': 7.2, 'p1': 1.35, 'v0': 8.8, 'v1': 9.3}]}})['play_windows']['D'][0]
    assert r['p0'] == 1.35 and r['reversed']                    # a rewind is the same play stretch backwards


def test_floor_frames_split_frame_exact():
    sp = SP.load(MIXED)
    frames = list(range(192, 429)) + list(range(500, 510)) + list(range(535, 597))     # board, a real hole at 16.7 s, end card
    agg = F('ERROR', 'FLOOR_BAD_FRAMES', 6.4, 8.03, value=len(frames))                  # the gate's t1 is cut by its 50-frame list
    keep, na = SP.classify_video([agg], sp, 30.0, frames)
    assert [(f['value'], f['t0']) for f in keep] == [(10, round(500 / 30, 3))]          # only the real hole remains ERROR
    assert sum(f['value'] for f in na) == len(frames) - 10
    assert {f['na_reason'].split(' ')[0] for f in na} == {'SPAN'} and all(f['cls'] == 'ERROR' for f in na)


def test_designed_black_and_partial_and_untimed():
    sp = SP.load(MIXED)
    fs = [F('ERROR', 'BLACK_FRAMES', 1.1, 1.2),                  # inside the designed stinger -> N/A
          F('ERROR', 'BLACK_FRAMES', 3.73, 3.8),                 # no declaration -> stays ERROR
          F('ERROR', 'BLACK_FRAMES', 1.2, 1.6),                  # only partly inside -> kept, flagged
          F('ERROR', 'LOCAL_BLINK', 1.1, 1.2),                   # designed span names other checks -> stays
          F('ERROR', 'RT_BLACK', 0, 0, note="2 black stretches [('1.1', '1.2'), ('3.73', '3.8')]"),
          F('HEURISTIC', 'RT_FORMAT', 0, 0)]                     # untimed whole-video finding: left to the kind profile
    keep, na = SP.classify_video(fs, sp, 30.0)
    assert [f['check'] for f in na] == ['BLACK_FRAMES'] and na[0]['na_reason'].startswith('DESIGNED')
    assert [f['check'] for f in keep] == ['BLACK_FRAMES', 'BLACK_FRAMES', 'LOCAL_BLINK', 'RT_BLACK', 'RT_FORMAT']
    assert 'PARTLY' in keep[1]['note'] and 'still outside' in keep[3]['note']
    keep2, na2 = SP.classify_video(fs[4:5], SP.load({'designed': [{'t0': 1, 't1': 1.3, 'checks': ['RT_BLACK'], 'why': 'a'},
                                                                   {'t0': 3.7, 't1': 3.9, 'checks': ['*'], 'why': 'b'}]}), 30.0)
    assert not keep2 and na2[0]['check'] == 'RT_BLACK'          # every stretch declared -> N/A
    assert SP.classify_video(fs, None) == (fs, [])               # no spans = unchanged


def test_kind_span_keeps_floor_gate_on_3d_part():
    sp = SP.load(MIXED)
    keep, na = SP.classify_video([F('ERROR', 'FLOOR_BAD_FRAMES', 2.0, 2.5)], sp, 30.0)
    assert keep and not na                                       # a dark frame on the 3D plate is still a render failure


# ------------------------------------------------------------------ (b) play windows
def test_restrict_play_to_shown_window():
    W = SP.load(MIXED)['play_windows']['E']
    fs = [F('ERROR', 'ACCEL', 1.0, 1.2, player='O1'), F('ERROR', 'ACCEL', 6.0, 6.5, player='O2'),
          F('HEURISTIC', 'SPEED', 4.9, 5.4), F('ERROR', 'PASS_ORIENTATION', 0, 0, source='e2a_ball_control.py')]
    kept, out = SP.restrict_play(fs, W)
    assert [f['t0'] for f in out] == [6.0]
    assert kept[0]['video_t0'] == pytest.approx(6.4 + (1.0 - 0.2) / 4.75 * 7.9, abs=0.01)
    assert kept[-1]['untimed'] is True                           # whole-play validator rows are kept (conservative)
    assert SP.shown_seconds(W) == pytest.approx(4.75)
    assert SP.shown_seconds([{'p0': 0, 'p1': 2}, {'p0': 1, 'p1': 3}, {'p0': 5, 'p1': 6}]) == 4.0
    assert SP.restrict_play(fs, None) == (fs, [])


def test_reversed_window_maps_backwards():
    W = SP.load({'play_windows': {'D': [{'p0': 7.2, 'p1': 1.35, 'v0': 8.8, 'v1': 9.3}]}})['play_windows']['D']
    assert SP.to_video(7.2, W) == 8.8 and SP.to_video(1.35, W) == 9.3


def test_derive_from_props():
    f2 = SP.from_format2({'segs': [{'t0': 0, 't1': 3, 'plate': 'still', 'pt0': 0, 'pt1': 0, 'dim': 0.5},
                                   {'t0': 3, 't1': 8, 'plate': 'board', 'pt0': 0.2, 'pt1': 4.9}],
                          'cards': [{'t0': 7, 't1': 8, 'type': 'end'}, {'t0': 3, 't1': 4, 'type': 'lower'}]}, 'E')
    assert [s['kind'] for s in f2['kind_spans']] == ['silent_3d_prototype', 'silent_2d_prototype', 'card']
    assert f2['play_windows'] == {'E': [{'p0': 0.2, 'p1': 4.9, 'v0': 3, 'v1': 8}]}       # a still shows no motion
    fr = SP.from_formatreel({'plates': [{'start': 0, 'end': 3.2, 'play': 'w', 't0': 0, 't1': 2.6}],
                             'cards': [], 'compare': {'start': 3.2, 'end': 12.1, 'switchAt': 3.2, 'hold': 0.8, 'rewind': 0.55,
                                                      'wrong': {'plates': [{'start': 0, 'end': 3.2, 'play': 'w', 't0': 2.6, 't1': 5}]},
                                                      'right': {'plates': [{'start': 0, 'end': 4.3, 'play': 'r', 't0': 2.6, 't1': 5.8}]}}},
                            {'w': 'W', 'r': 'R'})
    assert [w['v0'] for w in fr['play_windows']['W']] == [0, 3.2] and fr['play_windows']['R'][0]['v0'] == pytest.approx(7.75)
    d3 = SP.from_demo3d({'dur': 12, 'shots': [{'at': 0, 'remap': [[0, 0], [4, 2.7]]}, {'at': 10, 'remap': [[0, 2.4], [2, 2.4]]}]}, 'G')
    assert d3['play_windows'] == {'G': [{'p0': 0, 'p1': 2.7, 'v0': 0, 'v1': 4}]}
    for x in (f2, fr, d3):
        SP.load(x)


def test_narrated_2d_kind():
    p = VP.profile('narrated_2d_with_audio')
    assert p['audio'] is True and not p['skeleton'] and not p['na_subscores']
    assert VP.na_reason(p, 'FLOOR_BAD_FRAMES') and not VP.na_reason(p, 'RT_AUDIO') and not VP.na_reason(p, 'LOUDNESS_LUFS')


# ------------------------------------------------------------------ full-frame list vs the production gate
def _mp4_with_dark(tmp_path, n=120, dark=range(20, 95)):
    import cases_qa3 as CQ
    fr = CQ.scene(n)
    for i in dark:
        fr[i] = 3
    return CQ.write_mp4(str(tmp_path / 'dark.mp4'), fr)


def test_floor_bad_frames_matches_gate(tmp_path):
    mp4 = _mp4_with_dark(tmp_path)
    mine = SP.floor_bad_frames(mp4)
    sp = tmp_path / 's.json'
    json.dump({'fps': 30, 'frozen': [], 'shots': [], 'cuts': []}, open(sp, 'w'))
    subprocess.run([sys.executable, '-I', os.path.join(REPO, 'template', 'scripts', 'qc-floor-flicker.py'), '--spans', str(sp),
                    '--out', str(tmp_path / 'g.json'), f'v={mp4}'], check=True, capture_output=True)
    g = json.load(open(tmp_path / 'g.json'))['v']
    assert g['bad_frames'] == len(mine) == 75
    assert g['bad_list'] == mine[:50] and len(g['bad_list']) == 50        # the gate truncates; spans.py keeps all 75


def _vs(tmp_path, mp4, name, extra=()):
    out = tmp_path / name
    p = subprocess.run([sys.executable, '-I', os.path.join(QC, 'video_score.py'), '--name', name, '--mp4', mp4, '--out', str(out), *extra],
                       capture_output=True, text=True)
    assert p.returncode == 0, p.stderr[-800:]
    return json.load(open(out / 'video_score.json'))


def test_video_score_designed_black_opt_in(tmp_path):
    import cases_qa3 as CQ
    fr = CQ.scene(90)
    fr[40:44] = 0                                        # 4 black frames at 1.33-1.43 s
    mp4 = CQ.write_mp4(str(tmp_path / 'b.mp4'), fr)
    base = _vs(tmp_path, mp4, 'base', ['--kind', 'silent_3d_prototype'])
    assert any(f['check'] == 'BLACK_FRAMES' and f['cls'] == 'ERROR' for f in base['evidence']['visual'])
    assert 'spans' not in base                           # no spans file = wave-4 behaviour
    empty = tmp_path / 'empty.json'
    json.dump({}, open(empty, 'w'))
    e = _vs(tmp_path, mp4, 'empty', ['--kind', 'silent_3d_prototype', '--spans-json', str(empty)])
    assert e['subscores']['visual_quality']['score'] == base['subscores']['visual_quality']['score']
    sj = tmp_path / 'sp.json'
    json.dump({'designed': [{'t0': 1.3, 't1': 1.5, 'checks': ['BLACK_FRAMES', 'RT_BLACK', 'FLOOR_BAD_FRAMES'], 'why': 'test cut to black'}]}, open(sj, 'w'))
    d = _vs(tmp_path, mp4, 'designed', ['--kind', 'silent_3d_prototype', '--spans-json', str(sj)])
    assert not any(f['check'] in ('BLACK_FRAMES', 'RT_BLACK', 'FLOOR_BAD_FRAMES') and f['cls'] == 'ERROR' for f in d['evidence']['visual'])
    na = [f for f in d['not_applicable_findings'] if f['check'] == 'BLACK_FRAMES']
    assert na and na[0]['na_reason'].startswith('DESIGNED')
    assert d['subscores']['visual_quality']['score'] >= base['subscores']['visual_quality']['score']


def test_qc2_spans_designed_black(tmp_path):
    import cases_qa3 as CQ
    fr = CQ.scene(90)
    fr[40:44] = 0
    mp4 = CQ.write_mp4(str(tmp_path / 'b.mp4'), fr)
    sj = tmp_path / 'sp.json'
    json.dump({'designed': [{'t0': 1.3, 't1': 1.5, 'checks': ['*'], 'why': 'test cut to black'}]}, open(sj, 'w'))
    out = tmp_path / 'q'
    p = subprocess.run([sys.executable, '-I', os.path.join(QC, 'qc2.py'), '--mp4', mp4, '--spans-json', str(sj), '--out', str(out)],
                       capture_output=True, text=True)
    assert p.returncode in (0, 1), p.stderr[-800:]
    rep = json.load(open(out / 'qc2.json'))
    assert not [f for f in rep['findings'] if f['check'] == 'BLACK_FRAMES' and f['cls'] == 'ERROR']
    assert [f for f in rep['findings'] if f['check'] == 'BLACK_FRAMES' and f['cls'] == 'N/A']
    assert any('spans.py' in r for r in rep['ran'])


# ------------------------------------------------------------------ (c) engine isolation: single vs batch identical
def _canon(F, key):
    return sorted(json.dumps({k: v for k, v in f.items() if k != 'play'}, sort_keys=True, default=float) for f in F if f.get('play') == key)


@pytest.mark.skipif(shutil.which('node') is None or not os.path.exists(os.path.join(REPO, 'template', 'node_modules')),
                    reason='engine (node + template/node_modules) not available')
def test_single_vs_batch_identical_with_skeleton():
    """v33guard: rig.ts trunkCache / motion33 bmemo-fmemo make a solve depend on the plays solved BEFORE it in the same node
    process. The QC tools solve every play in its own process, so play A gives byte-identical findings whether it is scored
    alone or after another play in the same batch (sampler dump + V3.3 skeleton + every checker)."""
    import video_score as VS
    A = os.path.join(REPO, 'template', 'tactical', 'plays', 'lab-lm-wrong-v4.json')
    B = os.path.join(REPO, 'template', 'tactical', 'plays', 'horns-rp-a-help.json')
    VS.ENGINE_CALLS.clear()
    t1, r1, _, _, m1 = VS.tactical_and_realism({'A': A}, None, None, skeleton=True)
    single = list(VS.ENGINE_CALLS)
    t2, r2, _, _, m2 = VS.tactical_and_realism({'B': B, 'A': A}, None, None, skeleton=True)
    assert m1['skeleton']['A'] == 'ran' and m2['skeleton'] == {'B': 'ran', 'A': 'ran'}
    assert _canon(t1, 'A') == _canon(t2, 'A') and _canon(r1, 'A') == _canon(r2, 'A')
    assert len(_canon(r1, 'A')) > 0                       # the comparison is not vacuous
    iso = VS.engine_isolation(VS.ENGINE_CALLS)
    assert iso['one_play_per_process'] and iso['engine_solves'] == len(single) * 3     # A alone, then B + A: 2 solves each
    assert VS.engine_isolation([{'script': 'x', 'play': ['a', 'b'], 'fresh_process': True}])['one_play_per_process'] is False


@pytest.mark.skipif(shutil.which('node') is None, reason='node not available')
def test_dump_bytes_identical_after_other_play(tmp_path):
    """the sampler dump of play A is byte-identical whether or not another play was dumped first (separate processes)"""
    import video_score as VS
    A = os.path.join(REPO, 'template', 'tactical', 'plays', 'lab-lm-wrong-v4.json')
    B = os.path.join(REPO, 'template', 'tactical', 'plays', 'horns-rp-a-help.json')
    d1, d2 = tmp_path / '1', tmp_path / '2'
    d1.mkdir(); d2.mkdir()
    h1 = hashlib.sha256(open(VS.dump(A, 60, str(d1)), 'rb').read()).hexdigest()
    VS.dump(B, 60, str(d2))
    h2 = hashlib.sha256(open(VS.dump(A, 60, str(d2)), 'rb').read()).hexdigest()
    assert h1 == h2
