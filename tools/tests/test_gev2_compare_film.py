"""The comparison film shows the same second and the same window of both engines, and its figures never run into their names."""
import pathlib
import sys

import numpy as np
import pytest
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'gev2'))
import compare_film as C  # noqa: E402


@pytest.fixture()
def spec(tmp_path):
    """two folders of frames: the left one is red, the right one is blue, and the green value is the number of the frame"""
    for side, base in (('l', (200, 0, 20)), ('r', (20, 0, 200))):
        (tmp_path / side).mkdir()
        for f in range(12):
            Image.new('RGB', (270, 480), (base[0], f * 15, base[2])).save(tmp_path / side / f'f{f:05d}.jpg', quality=98)
    return {'left': {'frames': str(tmp_path / 'l'), 'name': 'V2'}, 'right': {'frames': str(tmp_path / 'r'), 'name': 'V2.1'}, 'title': ['V2', 'V2.1'], 'sub': 'Same play.',
            'scenes': [{'title': 'ONE', 'range': [0, 6], 'slow': {'range': [2, 5], 'times': 2, 'box': [[0.5, 0.5, 0.5], [0.6, 0.5, 0.4]]}, 'rows': [['Faults', '8', '2', 'better']]},
                       {'title': 'TWO', 'range': [6, 12], 'rows': []}],
            'table': {'title': 'ALL', 'rows': [['Faults', '8', '2', 'better'], ['Drift', '1 cm', '2 cm', 'worse']]}}


def test_every_frame_is_shown_once_at_real_speed_and_twice_in_the_close_up(spec):
    T = C.timeline(spec)
    assert [f for k, i, f, _ in T if k == 'real'] == list(range(12))
    assert [f for k, i, f, _ in T if k == 'slow'] == [2, 2, 3, 3, 4, 4]
    assert len(T) == C.TITLE + 12 + 6 + C.TABLE


def test_both_sides_show_the_same_frame(spec):
    S = C.make(spec)
    for item in C.timeline(spec):
        if item[0] not in ('real', 'slow'):
            continue
        im = np.asarray(C.draw(S, item)).astype(int)
        l, r = (im[C.TOP + C.PH // 2, x + C.PW // 2] for x in (C.XL, C.XR))
        assert l[0] > 150 > 80 > l[2] and r[2] > 150 > 80 > r[0]                       # the old engine on the left, the new one on the right
        assert abs(l[1] - item[2] * 15) < 8 and abs(r[1] - item[2] * 15) < 8          # the same second


def test_the_window_of_the_close_up_is_the_one_asked_for(tmp_path):
    im = Image.new('RGB', (540, 960))
    im.paste((255, 255, 255), (270, 480, 540, 960))                                   # the lower right quarter is white
    im.save(tmp_path / 'f00000.jpg', quality=98)
    assert np.asarray(C.picture(tmp_path, 0, (0.75, 0.75, 0.5))).mean() > 245
    assert np.asarray(C.picture(tmp_path, 0, (0.25, 0.25, 0.5))).mean() < 8
    assert np.asarray(C.picture(tmp_path, 0, (0.95, 0.95, 0.5))).mean() > 245         # it stops at the edge, it does not stretch


def test_a_long_name_never_runs_into_its_figures():
    im = Image.new('RGB', (C.W, 120))
    C.rows(ImageDraw.Draw(im), 30, [['A measure with a really long name that needs room', '8.0 cm', '0.2 cm', 'worse']])
    ink = (np.asarray(im).max(axis=2) > 40).any(axis=0)
    gaps, run = [], 0
    for x in range(56, C.W - 56):
        run = 0 if ink[x] else run + 1
        gaps.append(run)
    assert max(gaps) >= 20                                                           # there is air between the name and the figures


def test_what_got_worse_is_written_in_words():
    a, b = (Image.new('RGB', (C.W, 120)) for _ in range(2))
    for im, v in ((a, 'better'), (b, 'worse')):
        C.rows(ImageDraw.Draw(im), 30, [['Drift', '1 cm', '2 cm', v]])
    band = slice(180, 420)
    assert (np.asarray(b)[:, band] > 40).sum() > (np.asarray(a)[:, band] > 40).sum() + 200
