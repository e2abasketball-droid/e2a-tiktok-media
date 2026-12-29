// Rules of a film as data: E2A_FILMS=<dir> node src/E2A_SPORTS_ENGINE/tests/run.mjs film   (default: the films kept beside this test)
import fs from 'node:fs';
import path from 'node:path';
import {FAMILY} from '../tactical/spec';
import {resolveConfig} from '../engine.config';
import type {EngineFilm} from '../core/scene/film';
import {CAMERAS} from '../core/cameras/library';
import {QUALITY} from '../quality';
import {RIGS} from '../core/lighting/presets';
let bad = 0, n = 0; const ok = (name: string, pass: boolean, v: unknown = '') => { n++; if (!pass) bad++; console.log(`${pass ? 'ok  ' : 'FAIL'} ${name}: ${v}`); };
const dir = process.env.E2A_FILMS ?? 'src/E2A_SPORTS_ENGINE/tests/films';
for (const f of fs.readdirSync(dir).filter((x) => x.endsWith('.film.json'))) {
  const F = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8')) as EngineFilm, c = resolveConfig(F.engine), S = F.shots; console.log(`-- ${F.id} (${c.client}, ${c.preset}, ${c.quality})`);
  ok('client has a brand file', fs.existsSync(`public/e2a-engine/branding/${c.client}/brand.json`)); ok('size and rate as in the preset', F.width === c.output.width && F.height === c.output.height && F.fps === c.output.fps, `${F.width}x${F.height} ${F.fps}`);
  ok('quality tier exists', c.quality in QUALITY, c.quality); ok('shots follow each other without a gap', S[0].from === 0 && S.every((s, i) => !i || Math.abs(s.from - S[i - 1].to) < 1e-6), S.length);
  ok('play time never runs back inside a shot (but in a rewind)', S.every((s) => s.id === 'rewind' || s.time.every((q, i) => !i || (q[0] > s.time[i - 1][0] && q[1] >= s.time[i - 1][1]))));
  ok('cameras and lights are in the library', S.every((s) => (!s.camera || s.camera.use in CAMERAS) && (!s.light || s.light in RIGS)));
  ok('a sweep lies inside its shot and changes the place', S.every((s) => !s.sweep || (s.sweep.t0 >= s.from && s.sweep.t1 <= s.to && s.sweep.to !== (s.env ?? c.environment))), S.filter((s) => s.sweep).map((s) => s.id).join(' '));
  // what a viewer has to read at once: families of graphics that act, not those that only stay as a dimmed record (`dim`)
  let most = 0, at = ''; for (const s of S) for (let v = s.from; v < s.to; v += 0.1) { const on = new Set([...(s.gfx ?? []), ...(s.tac ?? [])].filter((g) => v >= g.t0 && v < g.t1 && !((g as {dim?: number}).dim !== undefined && v > (g as {dim: number}).dim)).map((g) => FAMILY[g.k])); if (s.id !== 'build' && on.size > most) { most = on.size; at = `${s.id} ${v.toFixed(1)} s: ${[...on].join(', ')}`; } }
  ok(`at most ${c.tactical.maxTogether} families of graphics together (the recap builds up on purpose)`, most <= c.tactical.maxTogether, `${most} in ${at}`);
}
console.log(`${n - bad} of ${n} rules pass`); if (bad) process.exit(1);
