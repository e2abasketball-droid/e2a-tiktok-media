"""Skin of the A4 players (E2A Graphics Engine V2.1): the subdivision of arms and shoulders, the closed colour seams, the tones and the numbers of skin.ts.
Small and fast: no Blender, no browser, no built bodies.   python3 -m unittest tools.tests.test_gev2_skin"""
import ast, colorsys, os, pathlib, re, sys, types, unittest

import numpy as np
import scipy.sparse as sp

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ATH = os.path.join(ROOT, 'tools', 'gev2', 'athletes')
sys.path.insert(0, ATH)
import a4look as LK          # noqa: E402
import skinmap as SM         # noqa: E402

read = lambda *p: pathlib.Path(ROOT, *p).read_text(encoding='utf-8')


def from_blender_file(name):
    """one numpy function of build_a4.py, without importing bpy"""
    tree = ast.parse(read('tools', 'gev2', 'athletes', 'build_a4.py')); fn = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
    ns = {'np': np, 'sp': sp}; exec(compile(ast.Module(fn, []), name, 'exec'), ns); return ns[name]


def tube(n=8, m=5, r=0.05):
    """an arm: m rings of n points, open at both ends; quads and their own uv (the column of the seam exists twice)"""
    a = np.arange(n) * 2 * np.pi / n; V = np.array([(r * np.cos(x), r * np.sin(x), 0.05 * k) for k in range(m) for x in a])
    UV = np.array([(i / n, k / (m - 1)) for k in range(m) for i in range(n + 1)]); F, FU = [], []
    for k in range(m - 1):
        for i in range(n):
            j = (i + 1) % n; F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i)); q = k * (n + 1) + i; FU.append((q, q + 1, q + n + 2, q + n + 1))
    return V, np.array(F), np.array(FU), UV


class Refine(unittest.TestCase):
    def setUp(self):
        self.V, F, FU, UV = tube(); self.F = F; sel = np.zeros(len(F), bool); sel[8:] = True             # the first ring of quads stays coarse
        self.T, self.TU, C, self.UV = from_blender_file('refine')(F, FU, UV, len(self.V), sel); self.C = sp.csr_matrix(C)

    def test_linear_and_old_points_stay(self):
        self.assertLess(abs(np.asarray(self.C.sum(1)).ravel() - 1).max(), 1e-9)
        self.assertLess(abs((self.C @ self.V)[:len(self.V)] - self.V).max(), 1e-12)

    def test_no_holes_between_fine_and_coarse(self):
        e = np.sort(np.concatenate([self.T[:, [0, 1]], self.T[:, [1, 2]], self.T[:, [2, 0]]]), 1); u, n = np.unique(e, axis=0, return_counts=True)
        self.assertLessEqual(n.max(), 2); z = (self.C @ self.V)[:, 2]; inner = n == 1
        for a, b in u[inner]:                                                                            # an open edge may only lie on the two rims of the tube
            self.assertTrue((abs(z[[a, b]]) < 1e-9).all() or (abs(z[[a, b]] - 0.2) < 1e-9).all(), (z[a], z[b]))

    def test_outline_is_rounder(self):
        P = self.C @ self.V; new = P[len(self.V):]; ring = new[abs(new[:, 2] - 0.10) < 1e-9]; flat = 0.05 * np.cos(np.pi / 8); r = np.linalg.norm(ring[:, :2], axis=1)
        self.assertGreater(len(ring), 7); self.assertTrue((abs(r - 0.05) < 0.35 * abs(flat - 0.05)).all(), r)


class Paint(unittest.TestCase):
    def test_the_cut_between_two_islands_closes(self):
        """a strip of skin cut in the middle: the left island is 0.10 darker than the right one"""
        n = 9; x = np.linspace(-0.2, 0.2, 2 * n - 1); V = np.array([(a, -0.1 + 0.05 * k, 1.3) for k in range(3) for a in x]); w = 2 * n - 1; T, TU, uv, at = [], [], [], {}
        def u(k, i, side):
            if (k, i, side) not in at:
                at[k, i, side] = len(uv); uv.append((0.05 + 0.40 * i / (n - 1) if side == 0 else 0.55 + 0.40 * (i - n + 1) / (n - 1), 0.1 + 0.4 * k))
            return at[k, i, side]
        for k in range(2):
            for i in range(w - 1):
                s = int(i >= n - 1); a, b, c, d = (k, i), (k, i + 1), (k + 1, i + 1), (k + 1, i)
                for tri in ((a, b, c), (a, c, d)):
                    T.append([p * w + q for p, q in tri]); TU.append([u(p, q, s) for p, q in tri])
        uv = np.array(uv); H = W = 256; X, Y = np.meshgrid((np.arange(W) + 0.5) / W, (np.arange(H) + 0.5) / H); m = (Y > 0.09) & (Y < 0.91) & (((X > 0.04) & (X < 0.46)) | ((X > 0.54) & (X < 0.96)))
        col = np.where(X[..., None] < 0.5, 0.50, 0.60) * np.ones(3); b = types.SimpleNamespace(V=V, reg=np.full(len(V), 5))
        off, step, _, seam = SM.close_seams(col, b, uv, np.array(T), np.array(TU), m, reach=0.10, low=2.0)
        self.assertAlmostEqual(step, 0.05 * 255, delta=1.5); L = seam & (uv[:, 0] < 0.5); R = seam & (uv[:, 0] > 0.5)
        self.assertLess(abs((0.50 + off[L].mean()) - (0.60 + off[R].mean())), 0.006)                     # same colour on both sides
        self.assertLess(abs(off[(uv[:, 0] < 0.10) | (uv[:, 0] > 0.90)]).max(), 0.004)                    # the far ends are not touched

    def test_a_mask_does_not_leave_its_island(self):
        m = np.zeros((40, 40), bool); m[:, :20] = True; q = SM.soft(np.where(m, 1.0, 0.0), m, 3)
        self.assertEqual(q[:, 20:].max(), 0); self.assertGreater(q[:, :20].min(), 0.95)

    def test_tones(self):
        """hue of skin, not of roof tiles (V2: 0.67 to 0.74 of saturation in the picture) or of butter (hue 29 to 31)"""
        rgb = lambda h: [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; last = 2.0
        for t, h in LK.TONES.items():
            hu, s, v = colorsys.rgb_to_hsv(*rgb(h)); self.assertTrue(12 <= hu * 360 <= 26, (t, hu * 360)); self.assertLessEqual(s, 0.45, t); self.assertLess(v, last); last = v
            for table in (SM.PALM, SM.NAIL):
                hu, s, _ = colorsys.rgb_to_hsv(*table[t]); self.assertTrue(8 <= hu * 360 <= 27, (t, hu * 360))
            if t >= 4:
                self.assertGreater(sum(SM.PALM[t]), sum(rgb(h)) * 1.05, t)                                # palms of dark hands are lighter than the back


class Shader(unittest.TestCase):
    def test_three_finishes_have_the_same_numbers(self):
        s = read('template', 'src', 'gev2', 'skin.ts'); keys = [re.findall(r'(\w+): -?[\d.]+', re.search(rf'  {n}: \{{(.*?)\}}', s).group(1)) for n in ('stylised', 'semi', 'realistic')]
        self.assertEqual(keys[0], keys[1]); self.assertEqual(keys[0], keys[2]); self.assertEqual(sorted(keys[0]), sorted(re.findall(r'\*/ (\w+): number;', s)))

    def test_the_lines_that_the_skin_replaces_exist(self):
        sh = read('template', 'src', 'gev2', 'shader.ts'); s = read('template', 'src', 'gev2', 'skin.ts')
        for line in ('if (nb < 0.5) return 1.0;', 'shadowIntensity);'):
            self.assertEqual(sh.count(line), 1, line); self.assertIn(f"['{line}'", s)

    def test_no_line_comment_swallows_a_bracket(self):
        """SKIN_DIFFUSE is glued into one line of three.js: a // comment in it hid the closing bracket and the browser drew nothing"""
        s = read('template', 'src', 'gev2', 'skin.ts'); body = s[s.index('export const SKIN_DIFFUSE'):s.index('export const SKIN_FILL')]
        for ln in body.split('\n'):
            if '//' in ln:
                self.assertNotIn('}', ln.split('//', 1)[1], ln)


if __name__ == '__main__':
    unittest.main()
