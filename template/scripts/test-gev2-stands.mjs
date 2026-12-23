// E2A Graphics Engine V2: the stands (src/gev2/Arena.tsx), no browser, no render.   node --test scripts/test-gev2-stands.mjs
// Rows of identical dolls must not come back, and the people must not get more expensive. The arena is built with an empty canvas.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {test} from 'node:test';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {build} from 'esbuild';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const out = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'gev2-stands-')), 'arena.mjs');
await build({stdin: {contents: "export {Arena, ARENAS} from './src/gev2/Arena.tsx';", resolveDir: root}, bundle: true, format: 'esm', platform: 'node', outfile: out, logLevel: 'error',
  banner: {js: "import {createRequire} from 'node:module'; const require = createRequire(import.meta.url);"}});
const ctx = new Proxy({}, {get: (_, k) => (k === 'measureText' ? () => ({width: 32}) : () => ({addColorStop() {}, data: new Uint8ClampedArray(4 * 64 * 64)})), set: () => true});
const canvas = () => ({width: 64, height: 64, style: {}, addEventListener() {}, removeEventListener() {}, getContext: () => ctx});
globalThis.document ??= {createElement: canvas, createElementNS: canvas};
globalThis.self ??= globalThis;
const {Arena, ARENAS} = await import(pathToFileURL(out).href);

/** everybody in the stands of an arena: place, posture, colours */
const stands = (name) => {
  const a = new Arena(ARENAS[name], {crowdLight: 0.5, beams: 0, beamColor: '#ffffff', density: 1, focus: [0, 5]}), P = [];
  let tris = 0, seats = 0;
  a.group.traverse((q) => {
    if (!q.isInstancedMesh) return;
    const g = q.geometry, at = g.attributes, n = (g.index ? g.index.count : at.position.count) / 3;
    if (!at.part) { if (at.position.count === 48) seats += q.count; return; }
    tris += n * q.count;
    const pose = `${at.position.count}:${Array.from(at.position.array).reduce((s, v, i) => s + v * ((i % 7) + 1), 0).toFixed(3)}`, M = q.instanceMatrix.array;
    for (let i = 0; i < q.count; i++) P.push({pose, x: M[16 * i + 12], y: M[16 * i + 13], z: M[16 * i + 14], h: M[16 * i + 5], up: at.iHd.array[i] > 5, crew: at.iHd.array[i] % 10 === 0, shirt: [0, 1, 2].map((k) => at.i1.array[3 * i + k])});
  });
  return {P, tris, seats, fans: P.filter((p) => !p.crew)};
};
const full = Object.keys(ARENAS).filter((n) => ARENAS[n].crowd), S = Object.fromEntries(full.map((n) => [n, stands(n)]));

test('same arena, same people', () => {
  const again = stands(full[0]);
  assert.deepEqual(again.P, S[full[0]].P);
});

test('people cost no more than before: 2.3 million triangles in a full house, 460 per person', () => {
  for (const n of full) {
    const {P, tris} = S[n];
    assert.ok(P.length > 4000, `${n}: ${P.length} people`);
    assert.ok(tris < 2.3e6 && tris / P.length < 460, `${n}: ${Math.round(tris)} triangles, ${(tris / P.length).toFixed(0)} per person`);
  }
});

test('no rows of dolls: many postures, sizes, empty seats', () => {
  for (const n of full) {
    const {fans, seats} = S[n], by = {};
    for (const p of fans) by[p.pose] = (by[p.pose] ?? 0) + 1;
    const top = Math.max(...Object.values(by)) / fans.length, free = 1 - fans.length / seats, h = fans.map((p) => p.h).sort((a, b) => a - b);
    assert.ok(Object.keys(by).length >= 12 && top < 0.3, `${n}: ${Object.keys(by).length} postures, the most frequent one ${(100 * top).toFixed(0)} %`);
    assert.ok(free > 0.04 && free < 0.35, `${n}: ${(100 * free).toFixed(0)} % empty seats`);
    assert.ok(h[Math.floor(h.length * 0.95)] - h[Math.floor(h.length * 0.05)] > 0.12, `${n}: everybody has the same height`);
  }
});

test('a few stand, nobody in the first row, no wall of standing people in the second', () => {
  for (const n of full) {
    const {fans} = S[n], up = fans.filter((p) => p.up), share = up.length / fans.length, rows = [...new Set(fans.map((p) => p.y.toFixed(2)))].sort((a, b) => a - b);
    assert.ok(share > 0.01 && share < 0.08, `${n}: ${(100 * share).toFixed(1)} % standing`);
    assert.equal(up.filter((p) => p.y.toFixed(2) === rows[0]).length, 0, `${n}: somebody stands in the first row`);
    const second = up.filter((p) => p.y.toFixed(2) === rows[1]);
    for (const p of second) assert.ok(second.filter((q) => Math.hypot(p.x - q.x, p.z - q.z) < 1.3).length < 3, `${n}: a wall of standing people in the second row`);
  }
});

test('the house tends to navy; gold and white stay the minority, so the kits stay the brightest cloth', () => {
  for (const n of full) {
    const {fans} = S[n], navy = fans.filter(({shirt: [r, g, b]}) => b > 1.6 * r && r < 0.05).length / fans.length;
    const bright = fans.filter(({shirt: [r, g, b]}) => 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.55).length / fans.length;
    assert.ok(navy > 0.3, `${n}: ${(100 * navy).toFixed(0)} % navy`);
    assert.ok(bright < 0.2, `${n}: ${(100 * bright).toFixed(0)} % very bright shirts`);
  }
});
