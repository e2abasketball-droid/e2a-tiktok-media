"""Innovation Lab S2 wave 4 team H (qascore): video-kind profiles, N/A handling, honest covered weight, per-minute rates.
  python3 -m pytest -q tools/tests/test_lab_qascore.py"""
import json
import os
import subprocess
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
QC = os.path.join(REPO, 'tools', 'lab', 'qc')
sys.path[:0] = [QC, os.path.join(QC, 'regressions'), os.path.join(REPO, 'tools', 'lab')]
import video_profiles as VP  # noqa: E402

F = lambda cls, chk, t=0: {'cls': cls, 'check': chk, 'player': None, 't0': t, 't1': t, 'note': 'x', 'source': 't'}


def test_every_kind_has_a_profile_and_reasons():
    for k in VP.KINDS:
        p = VP.profile(k)
        assert p['kind'] == k
        for why in list(p['na_subscores'].values()) + list(p['na_checks'].values()):
            assert why and isinstance(why, str)
    with pytest.raises(ValueError):
        VP.profile('cartoon')


@pytest.mark.parametrize('kind,check,na', [
    ('silent_2d_prototype', 'FLOOR_BAD_FRAMES', True),     # 3D floor gate on a navy board
    ('silent_2d_prototype', 'RT_AUDIO', True),
    ('silent_3d_prototype', 'RT_AUDIO', True),
    ('silent_3d_prototype', 'FLOOR_BAD_FRAMES', False),    # a 3D clip keeps the floor gate
    ('silent_3d_prototype', 'AUDIO_VMR', True),            # wildcard
    ('3d_reel_with_audio', 'RT_AUDIO', False),             # a delivered reel without audio IS an error
    ('3d_reel_with_audio', 'FLOOR_BAD_FRAMES', False),
    ('real_footage', 'FLOOR_BAD_FRAMES', True),
    ('real_footage', 'LOCAL_BLINK', False),
])
def test_na_checks_by_kind(kind, check, na):
    assert (VP.na_reason(VP.profile(kind), check) is not None) == na


def test_split_na_keeps_everything():
    fs = [F('ERROR', 'FLOOR_BAD_FRAMES'), F('ERROR', 'LOCAL_BLINK'), F('HEURISTIC', 'RT_FORMAT')]
    keep, na = VP.split_na(fs, VP.profile('silent_2d_prototype'))
    assert [f['check'] for f in keep] == ['LOCAL_BLINK']
    assert {f['check'] for f in na} == {'FLOOR_BAD_FRAMES', 'RT_FORMAT'} and all(f['na_reason'] for f in na)
    assert VP.split_na(fs, None) == (fs, [])


def test_real_footage_audio_depends_on_stream():
    assert 'narration_mix' not in VP.profile('real_footage', has_audio=True)['na_subscores']
    p = VP.profile('real_footage', has_audio=False)
    assert 'narration_mix' in p['na_subscores'] and VP.na_reason(p, 'RT_AUDIO')
    assert 'narration_mix' not in VP.PROFILES['real_footage']['na_subscores']     # the shared table is not mutated


def test_per_minute_normalisation():
    a = VP.normalise(2, 4, 120)            # 2 min: 1 error/min, 2 heuristics/min
    assert a['err_per_min'] == 1.0 and a['heu_per_min'] == 2.0 and a['score_per_min'] == pytest.approx(75 * 0.92, abs=0.1)
    b = VP.normalise(1, 2, 60)             # same density -> same score
    assert b['score_per_min'] == a['score_per_min']
    c = VP.normalise(1, 0, 4)              # a 4 s clip is floored at 30 s: x2, not x15
    assert c['norm_seconds'] == VP.MIN_NORM_S and c['err_per_min'] == 2.0
    assert VP.normalise(0, 0, 10)['score_per_min'] == 100.0


def test_auto_kind_board_vs_court():
    navy = np.zeros((4, 160, 90, 3), np.uint8); navy[...] = (11, 28, 61)
    wood = np.zeros((4, 160, 90, 3), np.uint8); wood[...] = (205, 150, 95)
    assert VP.auto_kind(False, navy)[0] == 'silent_2d_prototype'
    assert VP.auto_kind(False, wood)[0] == 'silent_3d_prototype'
    assert VP.auto_kind(True, navy)[0] == '3d_reel_with_audio'


def _score(tmp_path, kind, extra=()):
    import cases_qa3 as CQ
    mp4 = str(tmp_path / 'v.mp4')
    if not os.path.exists(mp4):
        CQ.write_mp4(mp4, CQ.scene(60))
    out = tmp_path / f'o_{kind}'
    p = subprocess.run([sys.executable, '-I', os.path.join(QC, 'video_score.py'), '--name', 's', '--mp4', mp4, '--kind', kind, '--out', str(out), *extra],
                       capture_output=True, text=True)
    assert p.returncode == 0, p.stderr[-800:]
    return json.load(open(out / 'video_score.json'))


def test_silent_prototype_narration_is_na_not_100(tmp_path):
    rep = _score(tmp_path, 'silent_2d_prototype')
    nm = rep['subscores']['narration_mix']
    assert nm['tag'] == 'N/A' and nm['score'] is None
    assert rep['applicable_weight'] == 90 and rep['not_applicable_weight'] == 10
    assert rep['covered_weight'] <= rep['applicable_weight']
    assert all(f['check'] != 'RT_AUDIO' for k in rep['evidence'] for f in rep['evidence'][k])
    assert any(f['check'] == 'RT_AUDIO' for f in rep['not_applicable_findings'])
    assert rep['human_review'] and 'points_per_min' in rep
    for v in rep['subscores'].values():
        assert v['tag'] in ('OBJECTIVE', 'ESTIMATE', 'HUMAN-PENDING', 'N/A') and v['why']


def test_reel_kind_without_audio_is_an_error(tmp_path):
    rep = _score(tmp_path, '3d_reel_with_audio')
    nm = rep['subscores']['narration_mix']
    assert nm['score'] == 0.0 and nm['tag'] == 'OBJECTIVE'
    assert rep['applicable_weight'] == 100
    assert any(f['check'] == 'NO_AUDIO_STREAM' for f in rep['evidence']['audio'])


def test_real_footage_realism_na_and_covered_weight_honest(tmp_path):
    rep = _score(tmp_path, 'real_footage')
    assert rep['subscores']['animation_realism']['tag'] == 'N/A'
    assert rep['subscores']['narration_mix']['tag'] == 'N/A'          # synthetic MP4 has no audio stream
    assert rep['applicable_weight'] == 70
    cov = sum(rep['weights'][k] * v.get('coverage', 1) for k, v in rep['subscores'].items() if v['score'] is not None)
    assert rep['covered_weight'] == pytest.approx(cov, abs=0.11)


def test_root_only_realism_counts_partial_weight(tmp_path):
    """a 3D kind with a play but --no-skeleton: realism counts ROOT_SHARE of its weight as covered, never the full 20"""
    rep = _score(tmp_path, 'silent_3d_prototype', ['--plays', 'P=horns-rp-a-help', '--no-skeleton'])
    ar = rep['subscores']['animation_realism']
    assert ar['coverage'] == VP.ROOT_SHARE and ar['skeleton'] == {'P': 'not run'}
    assert 'norm' in ar and ar['norm']['seconds'] > 0
    assert rep['top_defects'] is not None


def test_qc2_kind_reclassifies_na(tmp_path):
    import cases_qa3 as CQ
    mp4 = CQ.write_mp4(str(tmp_path / 'v.mp4'), CQ.scene(60))
    out = tmp_path / 'q'
    p = subprocess.run([sys.executable, '-I', os.path.join(QC, 'qc2.py'), '--mp4', mp4, '--kind', 'silent_2d_prototype', '--out', str(out)],
                       capture_output=True, text=True)
    assert p.returncode in (0, 1), p.stderr[-800:]
    rep = json.load(open(out / 'qc2.json'))
    assert not [f for f in rep['findings'] if f['cls'] == 'ERROR' and VP.na_reason(VP.profile('silent_2d_prototype'), f['check'])]
    assert not [f for f in rep['findings'] if f['check'] == 'LISTEN']          # no listening item for a silent prototype
    assert any('video_profiles.py' in r for r in rep['ran'])
