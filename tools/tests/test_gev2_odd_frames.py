import importlib.util
import pathlib

import numpy as np

P = pathlib.Path(__file__).resolve().parents[1] / 'gev2/qc/odd_frames.py'
S = importlib.util.spec_from_file_location('odd_frames', P)
M = importlib.util.module_from_spec(S)
S.loader.exec_module(M)


def film(n=20, cut=10):
    r = np.random.default_rng(1)
    A, B = (r.integers(20, 200, (96, 54, 3)).astype(np.int16) for _ in range(2))
    return {i: (A if i < cut else B) + i % 3 for i in range(n)}


def test_a_cut_is_not_odd():
    assert M.odd(film()) == []


def test_white_page_and_foreign_pictures_are_odd():
    f = film()
    f[4] = np.full((96, 54, 3), 255, np.int16)
    f[14] = f[2]
    f[15] = f[2]
    assert M.odd(f) == [4, 14, 15]
