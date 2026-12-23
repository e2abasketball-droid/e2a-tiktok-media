#!/usr/bin/env python3
"""E2A Graphics Engine V2.1: simulated cloth (tools/gev2/motion/cloth.py, template/src/gev2/cloth.ts).   python3 -m unittest tools.tests.test_gev2_cloth
A man who stands keeps the look of the mesh, a jump lifts the hem and the landing brings it back, the cloth stays out of the leg, same input = same bytes,
the shader uses the same numbers as the simulation. No browser, about 10 s."""
import json
import os
import re
import subprocess
import sys
import unittest

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2', 'motion'), os.path.join(ROOT, 'tools', 'gev2')]
import cloth as C  # noqa: E402
from anim import Anim, BallAnim, PlayerAnim, Rig  # noqa: E402


def man(z, x=None, pid='O3'):
    """an animation of one player in the rest pose whose pelvis moves by z(t), x(t)"""
    n, rig, sc = len(z), Rig.get('e2a-off-v32'), 0.9
    hips = np.tile(rig.head[0] * sc, (n, 1)) + np.stack([np.zeros(n) if x is None else x, np.zeros(n), z], 1)
    p = PlayerAnim('O', 'e2a-off-v32', sc, np.tile(rig.R, (n, 1, 1)), hips, morph_names=['hip.L', 'hip.R'], morph=np.zeros((2, n)))
    a = Anim.__new__(Anim)
    a.players, a.n, a.fps, a.ball = {pid: p}, n, 60, BallAnim(np.zeros((n, 3)), [[0, None]], [[0, None]])
    return a


def hem(K):
    """mean move of the hem of both legs in every frame"""
    return K[:, :2, 0].mean(1)


class Cloth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        t = np.arange(150) / 60
        cls.t = t
        fly = np.where((t > 0.6) & (t < 1.3), 3.43 * (t - 0.6) - 4.905 * (t - 0.6) ** 2, 0)          # 0.6 m high, 0.7 s in the air
        cls.jump = man(np.maximum(0, fly))
        cls.K = C.drape(cls.jump)[0]

    def test_a_man_who_stands_keeps_the_look_of_the_mesh(self):
        self.assertLess(np.abs(C.basis(np.arange(20) / 20, np.ones(20)) @ self.K[30, 0]).max(), 0.006)

    def test_the_hem_floats_in_the_fall_and_comes_back(self):
        z = hem(self.K)[:, 2]
        self.assertGreater(z[70:80].max(), 0.010)              # in the air the cloth has no weight and the wind comes from below
        self.assertLess(abs(z[-1]), 0.008)                     # 1.2 s after the landing it hangs again
        self.assertLess(z[79:92].min(), z[70:80].max() - 0.010)

    def test_the_hem_stays_behind_when_the_body_starts(self):
        t = self.t
        K = C.drape(man(np.zeros(len(t)), np.where(t > 0.5, 4.0 * np.maximum(0, t - 0.5) ** 2, 0)))[0]
        self.assertLess(hem(K)[45:60, 0].min(), -0.008)

    def test_same_input_same_bytes_and_the_file_keeps_the_numbers(self):
        d, e = {'players': {'O3': {}}}, {'players': {'O3': {}}}
        C.store(d, self.jump, self.K)
        C.store(e, self.jump, C.drape(self.jump)[0])
        self.assertEqual(json.dumps(d), json.dumps(e))
        k = C.load(d, 'O3')
        self.assertEqual(k.shape, (75, 3, C.TERMS, 3))
        self.assertLess(np.abs(k - np.clip(self.K[::2], -C.LIMIT, C.LIMIT)).max(), C.LIMIT / 127)
        self.assertLess(len(d['players']['O3']['drape']['tubes']) / 150, 90)            # bytes of the file per player and frame

    def test_the_cloth_stays_out_of_the_leg(self):
        rng = np.random.default_rng(1)
        n = 400
        a, v = rng.random(n), rng.uniform(0.45, 1, n)
        p = np.stack([np.cos(2 * np.pi * a) * 0.12, np.sin(2 * np.pi * a) * 0.12, -v], 1)
        root, down, ease = np.zeros((2, 3)), np.tile([0, 0, -1.0], (2, 1)), np.full(n, 0.03)
        K = rng.normal(0, 0.03, (2, C.TERMS, 3))
        q = p + C.offset(K, rng.integers(0, 2, n), a, v, p, root, down, ease)
        self.assertGreater(np.hypot(q[:, 0], q[:, 1]).min(), 0.12 - 0.03)

    def test_the_shader_has_the_numbers_of_the_simulation(self):
        with open(os.path.join(ROOT, 'template', 'src', 'gev2', 'cloth.ts')) as f:
            s = f.read()
        num = lambda k: float(re.search(r'\b%s = ([0-9.]+)' % k, s).group(1))      # noqa: E731
        self.assertEqual((num('TERMS'), num('V0'), num('T0'), num('T1')), (C.TERMS, C.V0, C.T0, C.T1))
        self.assertIn('%.2f * ease - %.3f' % C.AIR[:2], s)
        self.assertIn('side / %.2f' % C.AIR[2], s)

    def test_the_shadow_shader_keeps_its_includes_at_the_start_of_a_line(self):
        """three.js resolves an #include only there; what is left over does not compile and the clothes throw no shadow (no other check sees the depth material)"""
        js = """const {build} = require('esbuild'), T = require('three'); (async () => {
          const r = await build({entryPoints: ['src/gev2/cloth.ts'], bundle: true, format: 'cjs', platform: 'node', write: false, external: ['three'], logLevel: 'error'}), m = {exports: {}};
          new Function('require', 'module', 'exports', r.outputFiles[0].text)(require, m, m.exports);
          const out = [false, true].map((trunk) => { const sh = {uniforms: {}, vertexShader: T.ShaderLib.depth.vertexShader}; m.exports.tubeDepth(m.exports.tubeU(), trunk).onBeforeCompile(sh); const v = sh.vertexShader;
            return [v.split('#include').length - 1, (v.match(/^[ \\t]*#include +<([\\w\\d./]+)>/gm) || []).length, v.includes('e2aSeries')]; });
          console.log(JSON.stringify(out)); })();"""
        r = subprocess.run(['node', '-e', js], cwd=os.path.join(ROOT, 'template'), capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-400:])
        for all_, resolved, series in json.loads(r.stdout):
            self.assertGreater(all_, 3)
            self.assertEqual(all_, resolved)
            self.assertTrue(series)


if __name__ == '__main__':
    unittest.main()
