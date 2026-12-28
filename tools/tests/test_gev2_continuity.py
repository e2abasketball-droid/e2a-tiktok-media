"""judge_continuity.py: a cut that swallows a pass is a FAIL, the same second carried on is not (the pass at 0:33 of Coaching Lab 001 V003)."""
import os
import sys
import types

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'gev2', 'qc'))
import judge_continuity as C  # noqa: E402

FPS = 60


def world(jump=None):
    """A holds the ball until 1.0 s, the pass flies 0.5 s, B holds it"""
    n = 180
    t = np.arange(n) / FPS
    x = np.clip((t - 1.0) / 0.5, 0, 1) * 5
    pos = np.stack([x, 0 * x, 0 * x + 1.2], -1)
    if jump:
        pos[jump:, 1] += 1.0
    state = ['controlled' if v < 1.0 or v >= 1.5 else 'pass' for v in t]
    holder = ['A' if v < 1.0 else 'B' if v >= 1.5 else None for v in t]
    at = lambda q: {k: np.tile([q, 0.0, z], (n, 1)) for k, z in (('palmL', 1.2), ('palmR', 1.2), ('head', 1.7), ('pelvis', 1.0), ('toeL', 0.0), ('toeR', 0.0), ('heelL', 0.0), ('heelR', 0.0))}      # noqa: E731
    A = types.SimpleNamespace(n=n, fps=FPS, players={'A': 0, 'B': 0}, joints=lambda i: at(0.0 if i == 'A' else 5.0), ball=types.SimpleNamespace(pos=pos, state=state, holder=holder))
    return {'p': (A, {i: A.joints(i) for i in 'AB'})}


def film(cuts, monkeypatch, **k):
    cache = world(**k)
    monkeypatch.setattr(C, 'Anim', types.SimpleNamespace(load=lambda f: cache['p'][0]))
    return C.judge({'shots': [{'anim': 'p.anim.json', 'duration': d, 'fps': 30, 'time': [[0, a], [d, a + d]], 'camera': [], 'cam': {}} for a, d in cuts]}, '')


def test_missing_pass(monkeypatch):
    assert [f['code'] for f in film([(0.0, 0.8), (1.7, 1.0)], monkeypatch) if f['level'] == 'FAIL'] == ['cut']


def test_carried_on(monkeypatch):
    assert not [f for f in film([(0.0, 0.8), (0.8, 1.6)], monkeypatch) if f['level'] == 'FAIL']


def test_teleport(monkeypatch):
    assert 'teleport' in [f['code'] for f in film([(0.0, 2.4)], monkeypatch, jump=75)]
