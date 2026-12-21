"""right3d (Lab S2 wave 6): wrong -> rewind -> right episode + size-aware read camera."""
import json
import os
import subprocess
import sys

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'right3d'))
import gen_episode as GE  # noqa: E402


@pytest.fixture(scope='module')
def built():
    return GE.build()


def test_plays_identical_before_fork():
    ok, worst = GE.fork_identical()
    assert ok and worst <= 1e-3


def test_structure_and_budget(built):
    props, meta = built
    ep = props['episode']
    assert 22.0 <= meta['dur'] <= 26.0
    assert [s['id'] for s in ep['shots']] == ['s1a', 's1b', 's2', 's3', 's4', 's5', 's6']
    n, _ = GE.overlay_budget(ep)
    assert n <= 2
    assert ep['stableOverlays'] and all(s['athleteRenderer'] == 'v33' and s['env'] == 'cinema' for s in ep['shots'])


def test_red_only_on_x3_in_wrong_case(built):
    ep = built[0]['episode']
    for s in ep['shots']:
        for o in s.get('ov3', []):
            if o.get('color') == GE.RED:
                assert s['play'] == 'A' and o.get('player') == 'X3'
        for sc_ in s['screen']:
            if sc_.get('tone') in ('tagRed', 'red'):
                assert s['play'] == 'A'


def test_same_overhead_rig_at_the_fork(built):
    ep = built[0]['episode']
    sh = {s['id']: s for s in ep['shots']}
    assert sh['s3']['camera'][0]['rig'] == sh['s4']['camera'][0]['rig']
    assert sh['s3']['remap'][-1][1] == GE.FORK == sh['s4']['remap'][0][1]
    rig = sh['s4']['camera'][0]['rig']
    assert (rig['yaw'], rig['pitch'], rig['fov']) == (0, 56, 44)      # approved elevated family, basket up


def test_obliques_use_approved_family(built):
    ep = built[0]['episode']
    for sid in ('s2', 's5'):
        rig = next(s for s in ep['shots'] if s['id'] == sid)['camera'][0]['rig']
        assert rig['pitch'] in (74, 78) and rig['yaw'] in (0, -8, 8)


def test_read_camera_bigger_than_wave5_after_the_kick(built):
    meta = built[1]
    assert meta['size']['right_overhead']['read']['player_h_pct_median'] > 7.5
    assert meta['size']['right_overhead']['read']['pct_out_safe'] == 0.0
    assert meta['size']['wrong_overhead']['read']['pct_out_safe'] == 0.0
