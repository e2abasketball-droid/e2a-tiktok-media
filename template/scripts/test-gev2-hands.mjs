// E2A Graphics Engine V2: hand logic of the athletes (src/gev2/hands.ts) on real baked files.   node --test scripts/test-gev2-hands.mjs
// The module imports JSON rigs and remotion, so it is bundled with esbuild first. Animations: $GEV2_ANIM or /tmp/gev2/anim (skipped without).
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {test} from 'node:test';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {build} from 'esbuild';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'gev2-hands-'));
const out = path.join(dir, 'hands.mjs');
await build({stdin: {contents: "export * from './src/gev2/hands.ts'; export {parseAnim} from './src/gev2/anim.ts'; export {CAST, CHARACTERS, lookMorphs, extrasOf} from './src/gev2/cast.ts';", resolveDir: root}, bundle: true, format: 'esm', platform: 'node', outfile: out, logLevel: 'error',
  banner: {js: "import {createRequire} from 'node:module'; const require = createRequire(import.meta.url);"}});
const H = await import(pathToFileURL(out).href);
const ANIM = process.env.GEV2_ANIM ?? '/tmp/gev2/anim', plays = ['gev2-spain', 'gev2-hammer', 'gev2-zone23', 'gev2-iso', 'gev2-rotation'].filter((p) => fs.existsSync(`${ANIM}/${p}.anim.json`));
const load = (p) => H.parseAnim(JSON.parse(fs.readFileSync(`${ANIM}/${p}.anim.json`, 'utf8')));

test('weights stay in 0..1, one shape rules, and they move smoothly', {skip: !plays.length}, () => {
  for (const p of plays) {
    const a = load(p);
    for (const id of Object.keys(a.players)) {
      delete a.players[id].hands;                          // the derived track
      const T = H.handTrack(a, id);
      assert.deepEqual(Object.keys(T).sort(), ['L', 'R'].flatMap((s) => H.HAND_SHAPES.map((m) => `${m}.${s}`)).sort());
      for (const s of 'LR') for (let f = 0; f < a.n; f++) {
        let S = 0;
        for (const m of H.HAND_SHAPES) { const w = T[`${m}.${s}`][f]; assert.ok(w >= -1e-6 && w <= 1 + 1e-6, `${p} ${id} ${m}.${s} ${w}`); S += w; }
        assert.ok(S <= 1.25, `${p} ${id} ${s} frame ${f}: shapes add up to ${S.toFixed(2)}`);
        if (f) for (const m of H.HAND_SHAPES) assert.ok(Math.abs(T[`${m}.${s}`][f] - T[`${m}.${s}`][f - 1]) * a.fps < 22, `${p} ${id} ${m}.${s} jumps at ${f}`);
      }
    }
  }
});
test('the hand of the ball handler closes on the ball', {skip: !plays.length}, () => {
  for (const p of plays) {
    const a = load(p); let best = 0;
    for (const id of Object.keys(a.players)) { delete a.players[id].hands; const T = H.handTrack(a, id); best = Math.max(best, ...T['grip.L'], ...T['grip.R']); }
    assert.ok(best > 0.9, `${p}: strongest grip ${best}`);
  }
});
test('a pure function of the second: any order gives the same weights', {skip: !plays.length}, () => {
  const a = load(plays[0]), b = load(plays[0]), id = Object.keys(a.players)[0], ts = [4.2, 0.1, 6.9, 2.35];
  const x = ts.map((t) => H.handsAt(a, id, t)), y = [...ts].reverse().map((t) => H.handsAt(b, id, t)).reverse();
  assert.deepEqual(x, y);
});
test('weights written in the baked file win', {skip: !plays.length}, () => {
  const a = load(plays[0]), id = Object.keys(a.players)[0];
  a.players[id].hands = {'open.L': new Uint8Array(a.n).fill(255)};
  assert.equal(H.handsAt(a, id, 1)['open.L'], 1);
  assert.equal(H.handsAt(a, id, 1)['grip.L'], undefined);
});
test('cast: twelve different athletes, ten on court, meshes and faces that exist', () => {
  const C = Object.entries(H.CAST);
  assert.equal(C.length, 12);
  assert.equal(new Set(C.map(([, c]) => c.skin)).size, 12);
  assert.equal(new Set(Object.values(H.CHARACTERS).map((c) => c.skin)).size, 10);
  const glb = (n) => { const b = fs.readFileSync(path.join(root, 'public/gev2/athletes', n)); return JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString()); };
  for (const [k, c] of C) {
    const body = `a4_${c.profile}.glb`, ex = glb(`a4_${c.profile}_extras.glb`).nodes.map((n) => n.name);
    for (const m of H.extrasOf(c, body)) assert.ok(ex.includes(m), `${k}: ${m} missing in the extras of ${c.profile}`);
    const w = typeof c.face === 'object' ? Object.values(c.face).reduce((x, y) => x + y, 0) : 1;
    assert.ok(Math.abs(w - 1) < 1e-6, `${k}: face weights add up to ${w}`);
    assert.ok(fs.existsSync(path.join(root, `public/gev2/athletes/tex/skin_${c.skin}.jpg`)));
    assert.equal(H.lookMorphs(c).band, c.wear?.includes('Headband') ? 1 : undefined);
  }
});
test.after?.(() => fs.rmSync(dir, {recursive: true, force: true}));
