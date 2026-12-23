"""E2A Graphics Engine V2.1 / heads: where players look, when they blink, who wears what, and one real picture of hair, beard and eyes (no browser).
  python3 -m unittest tools.tests.test_gev2_head"""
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
const [root, dir] = process.argv.slice(2);
const {build} = createRequire(`${root}/package.json`)('esbuild');
await build({nodePaths: [`${root}/node_modules`], stdin: {contents: "export * from './src/gev2/face.ts'; export {CAST, cutOf, beardOf, irisOf} from './src/gev2/cast.ts'; export {CUTS, BEARDS, setHairMap} from './src/gev2/hair.ts'; export * as THREE from 'three';", resolveDir: root}, bundle: true, format: 'esm', platform: 'node', outfile: `${dir}/f.mjs`, logLevel: 'error', loader: {'.css': 'empty', '.woff2': 'empty'}, banner: {js: "import {createRequire} from 'node:module'; const require = createRequire(import.meta.url);"}});
globalThis.document ??= {createElement: () => ({getContext: () => null, style: {}}), createElementNS: () => ({style: {}})};
const H = await import(pathToFileURL(`${dir}/f.mjs`).href), T = H.THREE, fps = 60, n = 601, out = {};
// A holds the ball, D guards him, B waits; pass at 4.0 s, caught at 4.6 s, shot at 8.0 s. E runs up and down
const at = {A: [0, 7, 1], B: [4.5, 6, 1], D: [0, 5.6, 1], E: null}, team = {A: 'O', B: 'O', D: 'X', E: 'X'};
const track = (f) => { const a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set(f(i / fps), i * 3); return a; };
const mix = (p, q, u) => p.map((v, i) => v + (q[i] - v) * u);
const ball = track((t) => t < 4 ? [0.4, 6.7, 0.2 + 0.7 * Math.abs(Math.sin(t * 5))] : t < 4.6 ? mix([0.3, 6.9, 1.3], [4.3, 6.1, 1.4], (t - 4) / 0.6) : t < 8 ? [4.3, 6.1, 1.2] : mix([4.3, 6.1, 2.2], [0, 1.575, 3.05], Math.min(1, (t - 8) / 0.9)));
const players = Object.fromEntries(Object.keys(team).map((id) => [id, {id, team: team[id], sc: 0.93, hips: track((t) => at[id] ?? [6, 8 + 4 * Math.sin(t * 1.4), 1])}]));
const anim = {play: 'synthetic', engine: 'test', fps, n, duration: 10, bones: [], players, ball: {pos: ball, holder: [[0, 'A'], [240, null], [276, 'B'], [480, null]], flight: [[0, null], [240, 'pass'], [276, null], [480, 'shot']]}};
out.track = {}; for (const id of Object.keys(team)) { out.track[id] = []; for (let i = 0; i <= 600; i++) out.track[id].push(H.faceAt(anim, id, i / fps)); }
out.ball = []; for (let i = 0; i <= 600; i++) out.ball.push([...ball.slice(i * 3, i * 3 + 3)]);
out.same = JSON.stringify(H.faceAt(anim, 'A', 3.21)) === JSON.stringify(H.faceAt(anim, 'A', 3.21));
out.lineup = H.faceAt({...anim, ball: {...anim.ball, pos: track(() => [0, 0, -1])}}, 'A', 2);
const U = H.eyeU(undefined, 'brown', {}, 'f1'), head = new T.Bone(); head.updateMatrixWorld(true); out.gaze = [];
for (let i = 0; i < 24; i++) { const a = i / 24 * 6.283; H.lookAt(U, head, new T.Matrix4(), {to: [3 * Math.sin(a), 2 * Math.cos(a), 1 + (i % 3) * 3 - 3], blink: 0, narrow: 0}); out.gaze.push(U.uGaze.value.toArray()); }
out.before = Object.values(H.CAST).every((c) => H.cutOf(c) === undefined); H.setHairMap(1, new Uint8ClampedArray(4));
out.cast = Object.fromEntries(Object.entries(H.CAST).map(([k, c]) => [k, {face: c.face, profile: c.profile, cut: typeof c.cut === 'string' ? c.cut : null, known: c.cut in H.CUTS, look: H.cutOf(c), beard: H.beardOf(c), iris: H.irisOf(c)}]));
out.beards = Object.keys(H.BEARDS); out.iris = Object.keys(H.IRIS);
fs.writeFileSync(`${dir}/out.json`, JSON.stringify(out));
"""


def logic():
    with tempfile.TemporaryDirectory() as d:
        open(f'{d}/t.mjs', 'w').write(JS); r = subprocess.run(['node', f'{d}/t.mjs', f'{ROOT}/template', d], capture_output=True, text=True)
        assert r.returncode == 0, (r.stdout + r.stderr)[-2500:]
        return json.load(open(f'{d}/out.json'))


class Faces(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.o = logic()

    def to(self, who, t):
        return np.array(self.o['track'][who][round(t * 60)]['to'])

    def test_passer_finds_his_mate_and_shooter_the_rim_before_the_ball_leaves(self):
        self.assertLess(np.linalg.norm(self.to('A', 3.8)[:2] - [4.5, 6]), 0.1)
        self.assertLess(np.linalg.norm(self.to('B', 7.8) - [0, 1.575, 3.05]), 0.05)

    def test_dribbler_keeps_his_head_up(self):
        d = [np.linalg.norm(self.to('A', i / 60) - self.o['ball'][i]) for i in range(0, 235)]
        self.assertGreater(min(d), 0.45)

    def test_everybody_follows_a_ball_in_the_air(self):
        for who in 'ABDE':
            for t in (4.3, 8.5): self.assertLess(np.linalg.norm(self.to(who, t) - self.o['ball'][round(t * 60)]), 0.45, (who, t))

    def test_eyes_jump_but_never_leave_the_opening(self):
        g = np.array(self.o['gaze']); self.assertLess(np.abs(g[:, [0, 2]]).max(), 3.7); self.assertLess(np.abs(g[:, [1, 3]] + 2.1).max(), 3.1); self.assertGreater(np.ptp(g[:, 0]), 4)

    def test_blinks_are_short_rare_and_never_while_the_ball_leaves_or_arrives(self):
        starts = {}
        for who, tr in self.o['track'].items():
            b = np.array([f['blink'] for f in tr]); self.assertTrue(((b >= 0) & (b <= 1)).all()); shut = b > 0.5; starts[who] = tuple(np.flatnonzero(shut[1:] & ~shut[:-1]) / 60)
            self.assertTrue(1 <= len(starts[who]) <= 5, starts); self.assertGreater(b.max(), 0.9)
            run = max(len(x) for x in ''.join('x' if q > 0.02 else ' ' for q in b).split()); self.assertLessEqual(run / 60, 0.2)
        self.assertEqual(len(set(starts.values())), len(starts), 'they all blink together')
        for who, ts in (('A', [4.0]), ('B', [4.0, 8.0])):
            for t in ts:
                self.assertEqual(max(self.o['track'][who][i]['blink'] for i in range(round((t - 0.38) * 60), round((t + 0.27) * 60))), 0, (who, t))

    def test_expression_is_small_and_has_a_reason(self):
        T = self.o['track']
        for tr in T.values():
            for k in ('breathe', 'focus'): v = [f[k] for f in tr]; self.assertGreaterEqual(min(v), 0); self.assertLessEqual(max(v), 1)
        self.assertGreater(np.mean([f['breathe'] for f in T['E'][120:]]), 2 * np.mean([f['breathe'] for f in T['A'][120:]]))      # who runs breathes harder
        self.assertGreater(T['B'][480]['focus'], T['E'][480]['focus'])
        self.assertTrue(self.o['same']); self.assertEqual([self.o['lineup'][k] for k in ('to', 'breathe', 'focus')], [None, 0, 0])

    def test_cast(self):
        C = self.o['cast']; self.assertTrue(self.o['before'], 'without the map of the hair the old volumes must stay')
        for k, c in C.items(): self.assertTrue(c['known'], k); self.assertIn(c['beard'], self.o['beards']); self.assertIn(c['iris'], self.o['iris'])
        self.assertGreaterEqual(len({c['cut'] for c in C.values()}), 8); self.assertGreaterEqual(len({c['beard'] for c in C.values()}), 5)
        self.assertEqual(len({json.dumps(c['face'], sort_keys=True) for c in C.values()}), len(C), 'two characters with one face')


class Picture(unittest.TestCase):
    def test_hair_beard_and_lids_are_drawn(self):
        S = importlib.util.spec_from_file_location('gev2_headview', f'{ATH}/headview.py'); V = importlib.util.module_from_spec(S); S.loader.exec_module(V)
        if V.glsl_check.context() is None or not os.path.exists(f'{GLB}/a4_escolta.glb'): self.skipTest('no GLES or no bodies on this machine')
        bald = {'cut': 'shaved', 'beard': 'none'}; look = {'to': None, 'blink': 0, 'narrow': 0}
        full, none, shut = [x.astype(float).mean(2) for x in V.heads([('c2', {'beard': 'full'}, look), ('c2', bald, look), ('c2', bald, {**look, 'blink': 1})], GLB, px=200, turn=0)]
        head = [(np.abs(q - q[2, 2]) > 6)[:60].sum() for q in (none, full)]; self.assertGreater(head[1], 1.25 * head[0])                       # the curls stand out from the skull: a volume, no paint
        self.assertGreater(((none - full)[155:185, 75:125] > 25).mean(), 0.6)           # beard on the chin
        d = np.abs(shut - none); y, x = np.nonzero(d > 12); self.assertGreater(len(y), 20); self.assertLess(np.ptp(y), 24)        # a blink changes the eyes and nothing else


if __name__ == '__main__':
    unittest.main()
