// E2A Graphics Engine V2: what stands where in an edit, without a render (no browser, no lock, about 2 s).
//   node scripts/gev2-block.mjs edit.json 0,30,60 > block.json      (drawn by tools/gev2/edit_block.py)
// The cameras, the time maps, the World Type fit, the baked bodies and the ball are those of the finished piece: the same modules are bundled
// for node. Every layer is built in every frame as well, so a wrong name or a missing event is found here and not in the middle of an export.
import {createRequire} from 'node:module';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const T = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), need = createRequire(path.join(T, 'package.json')), esbuild = need('esbuild');
const [spec, frames = ''] = process.argv.slice(2);
if (!spec) { console.error('usage: gev2-block.mjs edit.json [frame,frame,...]'); process.exit(2); }
const code = `
import React from 'react';
import fs from 'node:fs';
import {renderToStaticMarkup} from 'react-dom/server';
import {parseAnim} from './src/gev2/anim';
import {makeShot, safeRect} from './src/gev2/edit/ctx';
import {DUR, FORMATS, go} from './src/gev2/edit/design';
import {fitShot} from './src/gev2/edit/fit';
import {LAYERS} from './src/gev2/edit/layers';
import {FRAMES} from './src/gev2/edit/transitions';
import {layout, shotAt, transAt} from './src/gev2/edit/timeline';
import {setLine} from './src/gev2/edit/worldType';
const [edit, list, animDir] = process.argv.slice(2), e = JSON.parse(fs.readFileSync(edit, 'utf8')), F = FORMATS[e.format ?? 'reel'], W = F.w / 2, H = F.h / 2, fps = e.fps ?? 30;
const tl = layout(e.shots, e.cuts ?? [], fps, FRAMES), safe = safeRect(W, H, F.safe), cache = {}, read = (v) => (typeof v === 'string' ? JSON.parse(fs.readFileSync(fs.existsSync(v) ? v : 'public/' + v, 'utf8')) : v);
const file = (a) => [a, animDir + '/' + a.split('/').at(-1), 'public/' + a].find((f) => fs.existsSync(f));
const data = e.shots.map((s) => { const f = file(s.anim); if (!f) throw new Error('no baked animation ' + s.anim + ' (GEV2_ANIM)'); cache[f] ??= parseAnim(JSON.parse(fs.readFileSync(f, 'utf8'))); const d = {spec: s, anim: cache[f], play: read(s.play), intel: read(s.intel)}; return {...d, spec: fitShot(d, W, H, safe)}; });
const slot = (f, i) => ({i, clip: (f - tl.slots[i].from) / fps}), seen = new Map();
for (let f = 0; f < tl.total; f++) for (const l of e.layers ?? []) {
  const t = f / fps, t0 = l.t0 ?? 0, t1 = l.t1 ?? tl.total / fps;
  if (t < t0 - 1e-6 || t >= t1 - 1e-6) continue;
  const {i, clip} = slot(f, l.shot ?? shotAt(tl, f)), C = LAYERS[l.type];
  try {
    if (!C) throw new Error('unknown layer');
    const h = renderToStaticMarkup(<C a={l.args ?? {}} c={{t, since: t - t0, left: t1 - t, dur: t1 - t0, k: l.t1 === undefined ? 1 : 1 - go(t, t1 - DUR.out, DUR.out - 1 / fps, 'in'), W, H, u: Math.min(W, H) / 1080, safe, shot: makeShot(data[i], i, clip, W, H), fps}} />);
    if (/NaN|Infinity|>undefined/.test(h)) throw new Error('a value is not a number');
  } catch (x) { const error = String(x.message ?? x).slice(0, 300), key = (e.layers.indexOf(l)) + error, p = seen.get(key); if (p) p.frames++; else seen.set(key, {frame: f, frames: 1, layer: l.type, error}); }
}
// the ball match needs a ball in both pictures
for (const t of tl.trans) if (t.type === 'ballMatch') for (const [k, i] of [[0, t.i], [0.45, t.i], [0.55, t.i + 1], [1, t.i + 1]]) {
  const f = t.from + Math.round(k * (t.n - 1)), s = makeShot(data[i], i, slot(f, i).clip, W, H), b = s.at('ball'), q = s.px(b), r = Math.abs(s.px([b[0], b[1], b[2] + 0.12]).y - q.y);
  if (!q.visible || q.x < -r || q.x > W + r || q.y < -r || q.y > H + r) seen.set('ball' + f, {frame: f, frames: 1, layer: 'cut ballMatch', error: 'the ball is outside of the picture of shot ' + i});
}
const out = (list ? list.split(',').map(Number) : tl.slots.flatMap((s) => [s.from + 2, s.from + Math.round(s.n / 2), s.from + s.n - 3])).filter((f) => f >= 0 && f < tl.total).map((f) => {
  const {i, clip} = slot(f, shotAt(tl, f)), s = makeShot(data[i], i, clip, W, H), P = (p) => { const q = s.px(p); return [q.x, q.y, q.visible]; }, arc = (a) => [6.75 * Math.sin(a), 1.575 + 6.75 * Math.cos(a)], L = (a, b, n = 12) => Array.from({length: n}, (_, k) => [[a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n], [a[0] + (b[0] - a[0]) * (k + 1) / n, a[1] + (b[1] - a[1]) * (k + 1) / n]]);
  const words = [...(s.spec.fx ?? []).filter((x) => x.fx === 'worldType'), ...(s.spec.floor ?? []).filter((x) => x.painter === 'worldTypeFloor')].map(({args: a, painter}) => {
    const lines = painter ? [a.text] : a.lines ?? [a.text], h = painter ? a.size ?? a.w / setLine(a.text, 0.02).width : a.h ?? 2.2, w = Math.max(...lines.map((l) => setLine(l, a.track ?? (painter ? 0.02 : 0.012)).width)) * h, y = ((a.yaw ?? 0) * Math.PI) / 180, d = [-Math.cos(y), -Math.sin(y)], top = h * lines.length, at = a.at ?? [0, -0.9];
    const q = (k, z) => P(painter ? [at[0] + d[0] * k * w / 2 - Math.sin(y) * -z, at[1] + d[1] * k * w / 2 - Math.cos(y) * z, 0] : [at[0] + d[0] * k * w / 2, at[1] + d[1] * k * w / 2, z]);
    return {text: lines.join(' / '), h, q: [q(-1, 0), q(1, 0), q(1, top), q(-1, top)]};
  });
  return {f, shot: i, clip, play: s.pt, trans: transAt(tl, f)?.type, still: s.spec.still, words, rim: P([0, 1.575, 3.05]), board: [[-0.9, 2.9], [0.9, 2.9], [0.9, 3.95], [-0.9, 3.95]].map(([x, z]) => P([x, 1.2, z])), ball: P(s.at('ball')), ballSize: Math.abs(P([...s.at('ball').slice(0, 2), s.at('ball')[2] + 0.12])[1] - P(s.at('ball'))[1]),
    players: Object.keys(s.anim.players).map((id) => { const p = s.at(id, 0); return {id, foot: P(p), head: P([p[0], p[1], 1.95])}; }),
    lines: [...L([-7.5, 0], [7.5, 0]), ...L([-7.5, 0], [-7.5, 14]), ...L([7.5, 0], [7.5, 14]), ...L([-2.45, 0], [-2.45, 5.8]), ...L([2.45, 0], [2.45, 5.8]), ...L([-2.45, 5.8], [2.45, 5.8]), ...L([-7.5, 14], [7.5, 14]), ...Array.from({length: 26}, (_, j) => [arc(-1.35 + j * 0.1038), arc(-1.35 + (j + 1) * 0.1038)])].map((l) => l.map((p) => P([p[0], p[1], 0]))),
    layers: (e.layers ?? []).filter((l) => f / fps >= (l.t0 ?? 0) && f / fps < (l.t1 ?? 1e9)).map((l) => l.type)};
});
console.log(JSON.stringify({W, H, fps, total: tl.total, seconds: tl.total / fps, safe, slots: tl.slots, trans: tl.trans.map(({type, from, n}) => ({type, from, n})), problems: [...seen.values()], frames: out}));
`;
const shim = `import React from 'react'; const z = () => 0;
export const Img = (p) => <img {...p} />, staticFile = (s) => '/' + s, AbsoluteFill = 'div', Sequence = 'div', Freeze = 'div', Audio = 'div', useCurrentFrame = z, useVideoConfig = () => ({width: 540, height: 960, fps: 30, durationInFrames: 1}), delayRender = z, continueRender = z, cancelRender = z, interpolate = z;`;
const outfile = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'gev2-block-')), 'block.cjs');
await esbuild.build({stdin: {contents: code, loader: 'tsx', resolveDir: T, sourcefile: 'block.tsx'}, bundle: true, platform: 'node', format: 'cjs', jsx: 'automatic', outfile, logLevel: 'error', plugins: [{name: 'remotion', setup: (b) => { b.onResolve({filter: /^remotion$/}, () => ({path: 'remotion', namespace: 'shim'})); b.onLoad({filter: /.*/, namespace: 'shim'}, () => ({contents: shim, loader: 'jsx', resolveDir: T})); }}]});
const {spawnSync} = await import('node:child_process');
const r = spawnSync(process.execPath, [outfile, path.resolve(spec), frames, process.env.GEV2_ANIM ?? '/tmp/gev2/anim'], {cwd: T, encoding: 'utf8', maxBuffer: 1 << 28});
fs.rmSync(path.dirname(outfile), {recursive: true, force: true});
process.stderr.write(r.stderr ?? '');
process.stdout.write(r.stdout ?? '');
process.exitCode = r.status ?? 1;
