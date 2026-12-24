"""E2A Graphics Engine V2.1 / second pass over the picture: eyes that read from 6 m, beards that are hair and not felt, black hair without gloss (real shaders on Mesa, no
browser), a calm crowd, a light pool that stays with the play, and no work for a basket that is not falling.   python3 -m unittest tools.tests.test_gev2_look2"""
import importlib.util
import json
import os
import subprocess
import tempfile
import unittest

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); ATH = f'{ROOT}/tools/gev2/athletes'; GLB = f'{ROOT}/template/public/gev2/athletes'
JS = r"""
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
import fs from 'node:fs';
const [root, dir] = process.argv.slice(2), {build} = createRequire(`${root}/package.json`)('esbuild');
await build({nodePaths: [`${root}/node_modules`], stdin: {contents: "export {Arena, ARENAS} from './src/gev2/Arena.tsx'; export {LIGHTS} from './src/gev2/lights.ts'; export {STYLES} from './src/gev2/styles.ts'; export {LATE} from './src/gev2/shader.ts'; export * as BALL from './src/gev2/ball/leather.ts'; export {Court} from './src/gev2/Court.tsx'; export {inPicture} from './src/gev2/hair.ts'; export * as THREE from 'three';", resolveDir: root, loader: 'ts'},
  bundle: true, format: 'esm', platform: 'node', outfile: `${dir}/f.mjs`, logLevel: 'error', loader: {'.css': 'empty', '.woff2': 'empty'}, banner: {js: "import {createRequire} from 'node:module'; const require = createRequire(import.meta.url);"}});
const ctx = new Proxy({}, {get: (_, k) => (k === 'measureText' ? () => ({width: 32}) : () => ({addColorStop() {}, data: new Uint8ClampedArray(4 * 64 * 64)})), set: () => true});
const canvas = () => ({width: 64, height: 64, style: {}, addEventListener() {}, removeEventListener() {}, getContext: () => ctx});
globalThis.document ??= {createElement: canvas, createElementNS: canvas}; globalThis.self ??= globalThis;
const H = await import(pathToFileURL(`${dir}/f.mjs`).href), T = H.THREE, out = {};
const a = new H.Arena(H.ARENAS.teachingHall, {crowdLight: 0.5, beams: 0, beamColor: '#ffffff', density: 1, focus: [0, 5]});
const mats = (t, make) => { a.update({t, clip: t, cam: new T.Vector3(0, 6, 4), make}); const s = new Set(); a.group.traverse((q) => { if (q.isInstancedMesh && q.geometry.attributes.up) s.add(q.material.customProgramCacheKey().includes('|fans') ? 'cheer' : 'idle'); }); return [...s]; };
out.programs = {none: mats(3, undefined), long_before: mats(1, 5), falling: mats(4.7, 5), cheering: mats(7, 5), over: mats(10.5, 5)};
let mirrored = 0; a.group.traverse((q) => { if (q.isInstancedMesh && q.geometry.attributes.up && q.layers.isEnabled(1)) mirrored++; }); out.mirrored = mirrored;
out.quiet = Object.fromEntries(['teachingHall', 'gameHall', 'homeCourt', 'proArena'].map((n) => [n, H.ARENAS[n].quiet ?? null]));
out.pool = Object.fromEntries(['socialV21', 'tacticalV21', 'signatureV2', 'tacticalPro'].map((n) => [n, H.LIGHTS[n].pool]));
out.ball = {shared: new H.Court(H.STYLES.tacticalV21.court, {...H.LIGHTS.tacticalV21.pool, c: [0, 5.2]}).u.uBallP === H.BALL.BALL_AT};
{ const c = new T.PerspectiveCamera(38, 9 / 16, 0.05, 200), f = new T.Frustum().setFromProjectionMatrix(c.projectionMatrix), h = (n) => { const v = Math.sin(n * 12.9898) * 43758.5453; return v - Math.floor(v); }; let lost = 0, seen = 0, kept = 0;
  for (let i = 0; i < 4000; i++) { const p = new T.Vector3((h(i) - 0.5) * 24, (h(i + 0.3) - 0.5) * 16, (h(i + 0.7) - 0.7) * 24), a = f.intersectsSphere(new T.Sphere(p, 0.2)), b = H.inPicture(p, c, 0.35); seen += a; kept += b; lost += a && !b; }
  out.cull = {lost, seen, kept, behind: H.inPicture(new T.Vector3(0, 0, 3), c, 0.35)}; }
fs.writeFileSync(`${dir}/out.json`, JSON.stringify(out));
"""


def lum(im):
    a = im / 255.0; return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4) @ [0.2126, 0.7152, 0.0722]


class Hall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as d:
            open(f'{d}/t.mjs', 'w').write(JS); r = subprocess.run(['node', f'{d}/t.mjs', f'{ROOT}/template', d], capture_output=True, text=True); assert r.returncode == 0, (r.stdout + r.stderr)[-2500:]
            cls.o = json.load(open(f'{d}/out.json'))

    def test_the_stands_pay_for_the_cheer_only_round_a_basket(self):
        p = self.o['programs']
        for k in ('none', 'long_before', 'over'): self.assertEqual(p[k], ['idle'], k)
        for k in ('falling', 'cheering'): self.assertEqual(p[k], ['cheer'], k)

    def test_new_looks_have_a_calm_crowd_and_old_ones_are_untouched(self):
        q = self.o['quiet']; self.assertGreater(q['teachingHall'][1], q['gameHall'][1]); self.assertIsNone(q['homeCourt']); self.assertIsNone(q['proArena']); self.assertEqual(self.o['mirrored'], 0)

    def test_light_pool_follows_the_play_only_in_the_new_looks(self):
        p = self.o['pool']; self.assertGreater(p['tacticalV21']['follow'], 0.5); self.assertGreater(p['socialV21']['follow'], 0.5); self.assertNotIn('follow', p['signatureV2']); self.assertNotIn('follow', p['tacticalPro'])
        self.assertGreaterEqual(p['tacticalV21']['min'], 0.33)              # empty floor falls off, it does not disappear

    def test_hair_of_heads_out_of_the_picture_is_not_drawn_and_no_visible_head_loses_it(self):
        c = self.o['cull']; self.assertFalse(c['behind']); self.assertEqual(c['lost'], 0); self.assertGreater(c['seen'], 200); self.assertLess(c['kept'], 1.6 * c['seen'])

    def test_floor_and_skin_read_the_same_ball(self):
        self.assertTrue(self.o['ball']['shared'])


@unittest.skipUnless(os.path.exists(f'{GLB}/a4_pivot.glb') and os.path.exists(f'{GLB}/tex/layers_buzz.png'), 'athletes not built')
class Heads(unittest.TestCase):
    PX = 170                                                                  # 515 pixels per metre: a man at 5.5 m, medium lens

    @classmethod
    def setUpClass(cls):
        s = importlib.util.spec_from_file_location('headview', f'{ATH}/headview.py'); hv = importlib.util.module_from_spec(s); s.loader.exec_module(hv)
        if hv.glsl_check.context() is None: raise unittest.SkipTest('no surfaceless GLES')
        cls.who = ['c1', 'c2', 'c5', 'c8', 'c11']; cls.im = dict(zip(cls.who, [lum(a.astype(float)) for a in hv.heads([(w, None, None) for w in cls.who], GLB, cls.PX, 0.0)]))

    def at(self, im, x, y, w, h):                                             # millimetres from the middle of the head
        k = self.PX / 330; cx, cy = self.PX / 2 + x * k, self.PX / 2 - y * k; return im[int(cy - h * k):int(cy + h * k) + 1, int(cx - w * k):int(cx + w * k) + 1]

    def test_iris_reads_and_the_white_is_no_lamp(self):
        for n, im in self.im.items():
            skin = np.median(self.at(im, 33, -48, 9, 6))
            for x in (-33, 33):
                eye = self.at(im, x, -9, 13, 6); self.assertLess(eye.min(), 0.45 * skin, (n, 'iris')); self.assertLess(np.percentile(eye, 90), 1.45 * skin, (n, 'white'))

    def test_beard_is_darker_than_skin_but_no_hole(self):
        for n in ('c1', 'c5', 'c8'):
            im = self.im[n]; skin, chin = np.median(self.at(im, 33, -48, 9, 6)), np.median(self.at(im, 0, -131, 9, 5)); self.assertLess(chin, 0.75 * skin, n); self.assertGreater(chin, 0.05 * skin, n)


if __name__ == '__main__':
    unittest.main()
