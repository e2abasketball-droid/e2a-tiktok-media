"""V3 finishes: a layup in stride keeps its speed in the air (tactics/scenario.py, `rise`), nobody is pulled down faster than gravity after the release (motion/flight.py), a finished edit
takes plays that were generated again (pieces/upgrade.py)."""
import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools' / 'gev2' / d) for d in ('motion', 'tactics', 'pieces', '')]
import flight  # noqa: E402
import plant  # noqa: E402
import scenario  # noqa: E402
import upgrade  # noqa: E402

HOOP = np.array([scenario.HOOP.real, scenario.HOOP.imag])


def test_rise_keeps_the_speed_in_the_air():
    for start in ([-2.2, 1.8], [2.2, 1.8], [-0.4, 4.0]):                 # from both sides and down the middle
        P = scenario.rise(start)
        way = np.array([p[:2] for p in P[:6]], float)
        t = np.array([-scenario.RISE, -scenario.RISE / 2, 0, scenario.FALL / 3, 2 * scenario.FALL / 3, scenario.FALL])
        v = np.linalg.norm(np.diff(way, axis=0), axis=1) / np.diff(t)
        assert np.allclose(v, 2.2, atol=0.05), v
        d = np.diff(way, axis=0)
        assert np.allclose(np.cross(np.c_[d, np.zeros(5)], np.r_[d[0], 0])[:, 2], 0, atol=5e-3)      # take-off, release and landing on one line
        assert [p[3] for p in P if len(p) > 3] == ['jump', 'rise', 'land']
        assert abs(np.linalg.norm(way[2] - HOOP) - 0.8) < 0.02 and np.linalg.norm(way[-1] - HOOP) < 0.4       # past the ring when he lands ...
        assert np.linalg.norm(np.array(P[-1][:2]) - way[-1]) > 0.9                                      # ... and out from under it


def jump(n=120, f0=50, land=70, hitch=True):
    """hips and feet of a layup as V3.3 bakes it: free fall, one frame of 7 cm, a slower rest"""
    z = np.full(n, 1.0)
    k = np.arange(n)
    up = (k >= f0 - 16) & (k <= f0)
    z[up] = 1.0 + 0.5 * np.sin(np.pi / 2 * (k[up] - f0 + 16) / 16)
    fall = 1.5 - 9.81 * ((k - f0) / 60) ** 2 / 2
    late = np.where(k >= f0 + 12, 0.045 * np.minimum(1, (f0 + 32 - k) / 20), 0) if hitch else 0
    down = (k > f0) & (k <= land)
    z[down] = (fall - late)[down]
    end = z[land]
    z[k > land] = np.maximum(0.85, end - 0.02 * (k[k > land] - land))
    feet = np.zeros((n, 2, 4))
    feet[:f0 - 16, :, 3] = 1
    feet[land:, 1, 3] = np.minimum(1, 0.03 + 0.2 * (k[land:] - land))
    hips = np.c_[k * 0.04, np.zeros(n), z]
    return hips, feet, f0, land


def test_free_fall_takes_the_hitch_out():
    hips, feet, f0, land = jump()
    before = np.diff(hips[f0 - 1:land + 1, 2], 2).min() * 3600 / 9.81
    new, did = flight.free_fall(hips, feet, f0)
    after = np.diff(new[f0 - 1:land + 1, 2], 2) * 3600 / 9.81
    assert before < -10 and after.min() > -1.6 and after.max() < 0, (before, after.min(), after.max())
    assert did['from'] == f0 and did['to'] == land and 0.6 < did['g'] < 1.45
    assert np.array_equal(new[:, :2], hips[:, :2])                                                  # only the height changes
    assert np.array_equal(new[:f0 + 1], hips[:f0 + 1]) and np.allclose(new[land + flight.TAKE:], hips[land + flight.TAKE:])
    assert abs(new[land, 2] - hips[land, 2]) < 1e-9                                                 # he lands at the same moment and height


def test_free_fall_leaves_what_is_no_jump():
    hips, feet, f0, land = jump()
    feet[:, 0, 3] = 1                                                                               # one foot never leaves the floor
    new, did = flight.free_fall(hips, feet, f0)
    assert did is None and new is hips
    hips, feet, f0, land = jump(n=74)                                                                # the film ends while he lands
    assert flight.free_fall(hips, feet, f0)[1] is None


def test_a_flight_with_a_foot_that_never_comes_back():
    """the last flight of a file: the foot that pushed off is not on the floor again before the end (this stopped the bake of a whole play)"""
    on = np.zeros((40, 2), bool)
    on[:20, 0] = on[35:, 1] = True
    low = np.where(on, 0.0, 0.09)
    name, _, held = next(plant._ways([None, None], on, low, 20, 35, False, np.full((40, 2), 9.0)))
    assert name.startswith('flight') and held[0][:2] == (0, 19) and held[1][0] == 1 and held[1][2] == 36


def test_the_v3_reads_keep_the_times_of_the_reel():
    """the V3 plays of the reel stay in sync with its voice: same free ball, same release, same make"""
    for read in ('cut', 'inside'):
        a, b = (json.loads((ROOT / 'template/tactical/plays' / d / f'gev2-z212-{read}.json').read_text())['marks'] for d in ('', 'v3'))
        for k in ('free', 'out', 'finish.release', 'finish.make'):
            assert abs(a[k] - b[k]) < 0.02, (read, k, a[k], b[k])


def test_upgrade_puts_new_plays_into_a_finished_edit():
    edit = {'shots': [{'anim': 'gev2/anim/gev2-z212-cut.anim.json', 'play': {'id': 'old'}, 'intel': {}, 'camera': [1, 2]}, {'anim': 'gev2/anim/gev2-spain.anim.json', 'play': {'id': 'spain'}},
                      {'card': 'end'}]}
    e, done = upgrade.replay(edit, ROOT / 'template/tactical/plays/v3')
    assert done == ['gev2-z212-cut'] and e['shots'][0]['play']['id'] == 'gev2-z212-cut' and e['shots'][0]['intel'] and e['shots'][0]['camera'] == [1, 2]
    assert e['shots'][1] == edit['shots'][1] and e['shots'][2] == edit['shots'][2] and edit['shots'][0]['play'] == {'id': 'old'}
