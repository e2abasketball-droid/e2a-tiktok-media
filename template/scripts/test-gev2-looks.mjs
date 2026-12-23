// E2A Graphics Engine V2.1: lights, house keys, shot clock and the two look presets as numbers, no browser, no render.   node --test scripts/test-gev2-looks.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {test} from 'node:test';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {build} from 'esbuild';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const out = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'gev2-looks-')), 'looks.mjs');
await build({stdin: {contents: "export * from './src/gev2/lights.ts'; export {STYLES, styleOf} from './src/gev2/styles.ts'; export {ARENAS} from './src/gev2/Arena.tsx'; export {clockAt, houseAt, glowing, FRONT_STAYS, AFTERGLOW} from './src/gev2/World.ts';", resolveDir: root}, bundle: true, format: 'esm', platform: 'node', outfile: out, logLevel: 'error',
  banner: {js: "import {createRequire} from 'node:module'; const require = createRequire(import.meta.url);"}});
const canvas = () => ({width: 64, height: 64, style: {}, addEventListener() {}, removeEventListener() {}, getContext: () => new Proxy({}, {get: () => () => ({addColorStop() {}, width: 32, data: new Uint8ClampedArray(4 * 64 * 64)}), set: () => true})});
globalThis.document ??= {createElement: canvas, createElementNS: canvas};
globalThis.self ??= globalThis;
const G = await import(pathToFileURL(out).href);

test('the clock shows nothing without a value, counts with game time and stops at the basket', () => {
  assert.equal(G.clockAt(undefined, 3), '');
  assert.equal(G.clockAt(14, 0), '14');
  assert.equal(G.clockAt(14, 0.01), '14');
  assert.equal(G.clockAt(14, 1), '13');
  assert.equal(G.clockAt(14, 2.5, 1.2), '13');            // the ball went in at 1.2 s
  assert.equal(G.clockAt(3, 9), '0');
});

test('the front light stays when the key goes out, unless a key frame says so', () => {
  assert.equal(G.houseAt([{at: 0, key: 0}], 0).front, G.FRONT_STAYS);
  assert.equal(G.houseAt([{at: 0, key: 0, front: 0}], 0).front, 0);
  assert.equal(G.houseAt([{at: 0}], 0).front, 1);
});

test('a lamp that goes out in one frame glows for a moment; one that goes on is on', () => {
  const off = [{at: 0, key: 1}, {at: 0.999, key: 1}, {at: 1, key: 0}], on = [{at: 0, key: 0}, {at: 0.999, key: 0}, {at: 1, key: 1}];
  const a = G.glowing(off, 1 + 1 / 30).key, b = G.glowing(off, 1 + G.AFTERGLOW + 0.01).key;
  assert.ok(a > 0.3 && a < 1, `one frame later ${a}`);
  assert.equal(b, 0);
  assert.equal(G.glowing(on, 1).key, 1);
});

for (const n of ['socialV21', 'tacticalV21']) test(`${n}: complete, reflection under 35 %, readable players`, () => {
  const s = G.styleOf(n), l = G.LIGHTS[n], v = s.court.varnish, hall = typeof s.arena === 'string' ? G.ARENAS[s.arena] : s.arena;
  assert.ok(l && hall && s.court, 'style, light and arena');
  assert.ok(v.cap > 0 && v.cap <= 0.35, `cap ${v.cap}`);
  assert.ok(v.fade > 0 && v.fade <= 1, `fade ${v.fade} m`);
  assert.ok(l.front >= 0.2 && l.front <= 0.35, `front ${l.front}`);
  assert.ok(l.pure[1] <= 0.3, 'navy stays navy');
  assert.ok(hall.crowd > 0, 'the hall is not empty');
});

test('the teaching hall is quieter than the game hall, and both are visible', () => {
  const a = G.LIGHTS.socialV21, b = G.LIGHTS.tacticalV21;
  assert.ok(b.crowd <= a.crowd && b.crowd >= 0.5, `${b.crowd} against ${a.crowd}`);
});

test('overrides on a named preset keep the rest of it', () => {
  const s = G.styleOf('socialV21', {court: {varnish: {cap: 0.2}}});
  assert.equal(s.court.varnish.cap, 0.2);
  assert.equal(s.court.wood, G.STYLES.socialV21.court.wood);
});
