"""Smart title placement (tools/gev2/pieces/placement.py): the geometry it decides with, without a render."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'gev2', 'pieces'))
import placement as P  # noqa: E402


def test_widths_follow_the_font():
    assert P.real('WWW') > P.real('III') * 2
    w1, h1 = P.headline_box(['01 · *stays low*'], 70)
    w2, h2 = P.headline_box(['01 · stays low'], 70)
    assert (w1, h1) == (w2, h2)                                    # the gold marks are not letters
    w3, _ = P.headline_box(['01 · stays low'], 70, plate=False)
    assert w3 < w1                                                  # the plate adds its margins


def test_a_title_never_lands_on_a_protected_box():
    m = P.mask_of([('basket', 300, 200, 800, 520)])
    L = {'type': 'headline', 'args': {'lines': ['Stop passing', '*around it!*']}}
    w, h = P.box_of(L, 128, False)
    rc = P.rects_of(L, 128, False)
    got = [(x, y) for x, y, _ in P.candidates(w, h, 'top', ['left', 'center', 'right']) if P.fits(m, x, y, w, h, rc)]
    assert got
    x, y = got[0]
    for r in rc:
        assert x + r[2] <= 300 or y + r[1] >= 520 or y + r[3] <= 200 or x + r[0] >= 800


def test_lines_are_checked_one_by_one_without_a_plate():
    L = {'type': 'headline', 'args': {'lines': ['A very long first line', 'short']}}
    rc = P.rects_of(L, 100, False)
    assert rc[1][2] < rc[0][2]
    assert len(P.rects_of(L, 100, True)) == 1


def test_lower_half_keeps_off_the_app_buttons():
    for x, y, a in P.candidates(400, 80, 1300, ['right']):
        if y + 80 > P.H / 2:
            assert x + 400 <= P.SAFE['xLow'] + 1


def test_mask_is_clipped_to_the_picture():
    m = P.mask_of([('player', -50, -50, 20000, 30)])
    assert m.shape == (P.GH, P.GW) and m[0].all() and not m[-1].any()
    assert np.count_nonzero(m) > 0
