#!/usr/bin/env python3
"""E2A Graphics Engine V2: checks of the athlete files (template/public/gev2/athletes). No Blender.   python3 -m unittest tools.tests.test_gev2_athletes
hand morphs in every body, the ball lies in the gripping hand, hair stays under the headband, sizes, twelve painted characters."""
import os
import sys
import unittest

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2', 'athletes')]
import json  # noqa: E402

from a4lib import OUTDIR, PROFILES, from3, read_glb  # noqa: E402

SHAPES = [f'{m}.{s}' for s in 'LR' for m in ('grip', 'open', 'flick', 'fist')]
CORR = ['knee.L', 'elbow.L', 'knee.R', 'elbow.R', 'hip.L', 'hip.R', 'trunk', 'shoulder.L', 'shoulder.R']
R_BALL, HOLD = 0.121, 0.133
GAME_SC = {'base': 0.855, 'escolta': 0.90, 'alero': 0.914, 'ala-pivot': 0.937, 'pivot': 0.959}
_g = {}


def glb(prof, kind=''):
    n = f'a4_{prof}{kind}.glb'
    if n not in _g:
        _g[n] = read_glb(os.path.join(OUTDIR, n))
    return _g[n]


def prim(g, name):
    return next(p for p in g['prims'] if name in (p['name'], p['node']))


def rig(prof):
    with open(os.path.join(OUTDIR, f'a4-{prof}.rig.json')) as f:
        return json.load(f)


class Files(unittest.TestCase):
    def test_sizes_and_triangles(self):
        for prof in PROFILES:
            for kind, mb, tris in (('', 1.75, 28500), ('_lod1', 0.60, 7500), ('_extras', 1.45, 18500)):
                size = os.path.getsize(os.path.join(OUTDIR, f'a4_{prof}{kind}.glb')) / 1e6
                self.assertLess(size, mb, f'{prof}{kind}')
                self.assertLess(sum(len(p['tris']) for p in glb(prof, kind)['prims']), tris, f'{prof}{kind}')

    def test_body_names_are_the_api(self):
        for prof in PROFILES:
            for kind in ('', '_lod1'):
                b = prim(glb(prof, kind), 'E2A_Body')
                self.assertEqual(b['material'], 'E2A_skin')
                for m in SHAPES + CORR:
                    self.assertIn(m, b['morph'], f'{prof}{kind}')
                self.assertEqual(sum(k.startswith('face.') for k in b['morph']), 4)

    def test_twelve_painted_characters(self):
        from PIL import Image
        L = []
        for i in range(1, 13):
            im = Image.open(os.path.join(OUTDIR, 'tex', f'skin_c{i}.jpg')); self.assertEqual(im.size, (2048, 2048))
            L.append(np.asarray(im.resize((64, 64), Image.BOX).convert('RGB'), float))
        for i in range(12):
            for j in range(i):
                self.assertGreater(np.abs(L[i] - L[j]).max(), 25, f'c{j + 1} and c{i + 1} are the same picture')


class Hands(unittest.TestCase):
    def hand(self, prof, kind, s):
        """vertices of one hand, ball centre of the rig (rest metres), ball radius in rest metres"""
        r = rig(prof); f = r['fingers'][s]; sc = GAME_SC[prof]
        c = np.array(f['palm']) + np.array(f['palmN']) * HOLD / sc
        b = prim(glb(prof, kind), 'E2A_Body'); P = from3(b['pos'])
        m = np.linalg.norm(P - np.array(f['K']), axis=1) < 0.135
        return b, P, m, c, R_BALL / sc

    def test_enough_triangles_for_fingers(self):
        for prof in PROFILES:
            for kind, n in (('', 700), ('_lod1', 260)):
                b, P, m, *_ = self.hand(prof, kind, 'L')
                self.assertGreater(int(m[b['tris']].all(1).sum()), n, f'{prof}{kind}')

    def test_ball_lies_in_the_gripping_hand(self):
        for prof in PROFILES:
            for s in 'LR':
                b, P, m, c, R = self.hand(prof, '', s)
                d = from3(b['morph'][f'grip.{s}'][0]); gap = np.linalg.norm(P + d - c, axis=1)[m] - R
                self.assertGreater(gap.min(), -0.0012, f'{prof} {s}: skin {gap.min() * 1000:.1f} mm inside the ball')
                self.assertLess(gap.min(), 0.003, f'{prof} {s}: the hand does not touch')
                self.assertGreater(int((gap < 0.012).sum()), 60, f'{prof} {s}: only a point touches')
                open_ = np.linalg.norm(P - c, axis=1)[m] - R      # the relaxed hand would go through it or stay away: the morph does the work
                self.assertGreater(int((gap < 0.012).sum()), int((np.abs(open_) < 0.012).sum()) // 2)

    def test_a_hand_morph_moves_only_its_hand(self):
        for prof in PROFILES:
            b = prim(glb(prof), 'E2A_Body'); P = from3(b['pos'])
            for s in 'LR':
                w = np.array(rig(prof)['fingers'][s]['W'])
                for m in ('grip', 'open', 'flick', 'fist'):
                    mv = np.linalg.norm(b['morph'][f'{m}.{s}'][0], axis=1) > 5e-4
                    self.assertGreater(int(mv.sum()), 200)
                    self.assertLess(np.linalg.norm(P[mv] - w, axis=1).max(), 0.27, f'{prof} {m}.{s}')


class Shoes(unittest.TestCase):
    def test_nothing_on_the_side_that_could_be_a_brand_mark(self):
        """between the heel and the toe cap the side of the shoe has no accent colour at all: no stripe, no tick, no letter can come back"""
        from PIL import Image
        for k in ('white', 'navy', 'black'):
            a = np.asarray(Image.open(os.path.join(OUTDIR, 'tex', f'shoe_{k}.jpg')).convert('RGB'), float); H, W = a.shape[:2]; gold = (a[..., 0] - a[..., 2]) > 45
            for v0, v1 in ((0.17, 0.33), (0.67, 0.83)):
                side = gold[int(v0 * H):int(v1 * H), int(0.02 * W):int(0.60 * W)]
                self.assertEqual(int(side.sum()), 0, f'{k}: accent colour on the side')
            self.assertGreater(gold[int(0.3 * H):int(0.7 * H), int(0.8 * W):int(0.95 * W)].mean(), 0.6, f'{k}: the ball on the heel is missing')

    def test_lettering_reads_on_both_shoes(self):
        """the picture is not mirrored on the right shoe: the direction u x v, seen from outside, is the same on both"""
        for prof in PROFILES:
            for kind in ('', '_lod1'):
                p = prim(glb(prof, kind), 'E2A_Shoes'); P, T, U = from3(p['pos']), p['tris'], p['uv']
                n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); a, b = U[T[:, 1]] - U[T[:, 0]], U[T[:, 2]] - U[T[:, 0]]; w = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
                left = P[T].mean(1)[:, 0] > 0; ok = np.linalg.norm(n, axis=1) > 1e-7
                for s in (left, ~left):
                    self.assertGreater((w[s & ok] < 0).mean(), 0.97, f'{prof}{kind}')


class Headband(unittest.TestCase):
    def test_no_hair_comes_through(self):
        for prof in PROFILES:
            E = glb(prof, '_extras'); hb = from3(prim(E, 'E2A_Headband')['pos']); c = hb.mean(0)
            n = np.array([0, 0.13, 1.0]); n /= np.linalg.norm(n); x = np.array([1.0, 0, 0]); y = np.cross(n, x)
            pol = lambda P: ((P - c) @ n, np.arctan2((P - c) @ y, (P - c) @ x), np.hypot((P - c) @ y, (P - c) @ x))
            h, a, r = pol(hb); top = h.max() - 0.004; k = np.round((a + np.pi) / (2 * np.pi) * 28).astype(int) % 28
            R = np.array([r[(k == i) & (np.abs(h) < 0.02)].max() for i in range(28)])
            for p in glb(prof)['prims'] + E['prims']:
                if 'Hair' not in p['node'] + p['name']:
                    continue
                self.assertIn('band', p['morph'], p['name'])
                H, A, Q = pol(from3(p['pos'] + p['morph']['band'][0])); q = np.round((A + np.pi) / (2 * np.pi) * 28).astype(int) % 28
                out = (np.abs(H) < top) & (Q > R[q] + 0.0005)
                self.assertEqual(int(out.sum()), 0, f'{prof} {p["name"]}')


class Numbers(unittest.TestCase):
    def test_widest_number_fits_between_the_arm_holes(self):
        import engine_shots
        L = engine_shots.ts_const('kits.ts', 'LAYOUTS', '\n} satisfies')['a4']; trim = 0.0105          # half widths and the binding of the arm hole in u
        for prof in PROFILES:
            uv = [p for p in glb(prof)['prims'] if p['material'] == 'E2A_jersey'][0]['uv']
            for (h, cy), fit, u0 in ((L['front'], L['fit'][0], 0.25), (L['back'], L['fit'][1], 0.75)):
                for v in np.linspace(cy - h / L['m'] / 2, cy + h / L['m'] / 2, 9):
                    q = (np.abs(uv[:, 1] - v) < 0.022) & (np.abs(uv[:, 0] - u0) < 0.249); self.assertGreater(np.abs(uv[q, 0] - u0).max() - trim, fit, f'{prof} u {u0} v {v:.2f}')


class Shaders(unittest.TestCase):
    def test_every_character_and_finish_compiles(self):
        import tempfile
        import glsl_check
        r = glsl_check.athletes()
        if r is None:
            self.skipTest('no surfaceless GLES on this machine')
        self.assertEqual(r[0], []); self.assertGreater(r[1], 20)
        with tempfile.TemporaryDirectory() as d:                       # the check itself notices a mistake
            open(f'{d}/a.vert', 'w').write('#version 300 es\nvoid main() { gl_Position = vec4(0.0); }')
            open(f'{d}/a.frag', 'w').write('#version 300 es\nprecision highp float; out vec4 c;\nvoid main() { c = vec4(nope); }')
            self.assertEqual(len(glsl_check.check(d, glsl_check.context())[0]), 1)


if __name__ == '__main__':
    unittest.main()
