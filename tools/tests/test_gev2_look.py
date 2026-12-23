"""E2A Graphics Engine V2 / LOOK: the measuring tool (tools/gev2/legibility.py) on pictures whose answer is known.
  python3 -m pytest -q tools/tests/test_gev2_look.py"""
import importlib.util
import os

import numpy as np
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
S = importlib.util.spec_from_file_location('gev2_legibility', os.path.join(ROOT, 'tools', 'gev2', 'legibility.py'))
LG = importlib.util.module_from_spec(S)
S.loader.exec_module(LG)


def scene(kit_o=(20, 40, 90), kit_x=(240, 240, 235), floor=(200, 150, 90), ball=(200, 80, 30), digits=(255, 255, 255)):
    """1080 x 1920: one player of each team (a slab with digits 60 px high), a ball of 48 px"""
    img = np.zeros((1920, 1080, 3), np.uint8); img[:] = floor
    m = np.zeros_like(img); m[:] = (0, 0, 64)
    for x0, kit, cloth, dig in ((200, kit_o, (255, 0, 0), (255, 0, 255)), (640, kit_x, (0, 255, 0), (0, 255, 255))):
        img[800:1100, x0:x0 + 160] = kit; m[800:1100, x0:x0 + 160] = cloth
        img[860:920, x0 + 50:x0 + 80] = digits if x0 < 500 else (20, 30, 60); m[860:920, x0 + 50:x0 + 80] = dig
        img[1100:1200, x0 + 20:x0 + 60] = (120, 80, 60); m[1100:1200, x0 + 20:x0 + 60] = tuple(c // 2 for c in cloth)
    yy, xx = np.mgrid[0:1920, 0:1080]
    b = (yy - 1400) ** 2 + (xx - 540) ** 2 <= 24 ** 2
    img[b] = ball; m[b] = (0, 0, 255)
    return img, m


def test_sizes_are_exact():
    r = LG.measure(*scene())
    assert r['digits']['px'] == 60 and r['digits']['px360'] == 20.0 and len(r['digits']['seen']) == 2
    assert abs(r['ball']['px'] - 49) <= 1


def test_contrast_follows_the_kit():
    far = LG.measure(*scene())['views']['large']['O']['dE']
    near = LG.measure(*scene(kit_o=(190, 145, 88)))
    assert far > 50 and near['views']['large']['O']['dE'] < 8
    assert any('team O' in n for n in near['notes'])


def test_contrast_is_the_lab_distance():
    a, b = (20, 40, 90), (200, 150, 90)
    L = LG.lab(LG.linear(np.array([[a, b]], np.uint8)))[0]
    assert LG.measure(*scene(kit_o=a, floor=b))['views']['large']['O']['dE'] == pytest.approx(np.linalg.norm(L[0] - L[1]), abs=0.6)


def test_lab_reference_values():
    L = LG.lab(LG.linear(np.array([[(255, 255, 255), (255, 0, 0), (0, 0, 0)]], np.uint8)))[0]
    assert np.allclose(L[0], (100, 0, 0), atol=0.6) and np.allclose(L[1], (53.2, 80.1, 67.2), atol=0.8) and np.allclose(L[2], 0, atol=0.1)


def test_red_and_green_collapse_for_deuteranopia_only():
    r = LG.measure(*scene(kit_o=(150, 60, 40), floor=(90, 110, 40)))['views']
    assert r['deuteranopia']['O']['dE'] < 0.45 * r['large']['O']['dE']


def test_grey_keeps_only_lightness():
    r = LG.measure(*scene(kit_o=(20, 90, 200), floor=(140, 85, 30)))['views']
    assert r['large']['O']['dE'] > 60 and r['grey']['O']['dE'] < 12


def test_low_brightness_costs_contrast():
    r = LG.measure(*scene())['views']
    assert r['dim45']['O']['ratio'] < r['large']['O']['ratio'] and r['dim45']['X']['dE'] < r['large']['X']['dE']


def test_blown_and_crushed():
    img, m = scene(); img[:192] = 255; img[-192:] = 0
    r = LG.measure(img, m)
    assert r['blown'] == pytest.approx(10, abs=0.2) and r['crushed'] == pytest.approx(10, abs=0.2)
    assert any('blown' in n for n in r['notes'])


def test_a_player_in_front_of_the_other_is_not_background():
    """the ring counts free floor only: a white defender behind a navy attacker must not raise his contrast"""
    img, m = scene(kit_o=(195, 148, 90)); img[800:1100, 360:400] = 255; m[800:1100, 360:400] = (0, 255, 0)
    assert LG.measure(img, m)['views']['large']['O']['dE'] < 8


def test_phone_version_is_360_wide():
    assert LG.version(scene()[0], 'phone').shape == (640, 360, 3)


def test_every_axis_has_an_override():
    assert set(LG.OVER) == set(LG.AXES)
    src = open(os.path.join(ROOT, 'template', 'src', 'gev2', 'lights.ts')).read()
    assert all(f'  {n}: {{' in src for n in LG.AXES['lights']) and len(LG.AXES['lights']) >= 12
    src = open(os.path.join(ROOT, 'template', 'src', 'gev2', 'styles.ts')).read()
    assert all(f'  {n}: {{' in src for n in LG.AXES['styles'])
