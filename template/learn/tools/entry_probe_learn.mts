// E2A Learn 16:9 ENTRY probe (14 Dec 2026, E2AL-058 V2 audit C-058-4 / SYS-9): for every shot, is the ball (and the
// ball handler O1) outside the frame on the shot's first frame and then enters it during the shot? Those shots open on an
// empty court and the action walks in from the edge. Prints one line per such shot; exit 1 if any.
// Based on learn/tools/frame_fit_learn.mts (same camera / remap path). Run from template/:
//   npx tsx learn/tools/entry_probe_learn.mts <props.json> [--ids O1,ball]
// (original header of frame_fit_learn.mts follows)
// E2A Learn 16:9 frame-fit probe (13 Dec 2026, E2AL-053 V2 audit C-053-4 / SYS-9 / SYS-4): projects every player (feet
// and head) through the real Tactical3D camera of each frame of an E2ALearn props file and reports who is cut by the
// frame edge or sits under the persistent legend panel (bottom-left, while a 'legend2' item is live).
// 13 Dec (E2AL-060 V2, C-060-3 / SYS-4): also flags players under a live key-point panel ('point': 64 px from its side,
// top 170, width 520, height estimated from its items) as PANEL.
// Adapted from scripts/frame-fit.mts (9:16). Run from template/:
//   npx tsx learn/tools/frame_fit_learn.mts <props.json> [--every 3] [--bottom 1062] [--side 24] [--top 40]
import fs from 'node:fs';
import {camera3At} from '../../src/t3d/camera3d.ts';
import {makeTacticalResolver, localResolver, resolveRemap, remapAt} from '../../src/tactical/edit.ts';
import {sample} from '../../src/tactical/play.ts';

const a = process.argv.slice(2);
const opt = (k: string, d: string) => (a.includes(k) ? a[a.indexOf(k) + 1] : d);
const props = JSON.parse(fs.readFileSync(a[0], 'utf8'));
const ep = props.episode;
const every = Number(opt('--every', '3'));
const TOP = Number(opt('--top', '40')), BOT = Number(opt('--bottom', '1062')), SIDE = Number(opt('--side', '24'));
// legend2 panel (E2ALearn.tsx Legend2: left 64, bottom 56, ~46 px tall); width measured on a V1 still
const LEG = {x0: 64, x1: Number(opt('--legw', '760')), y0: 1080 - 56 - 48, y1: 1080 - 56};
const W = 1920, H = 1080;
const T = makeTacticalResolver(ep.words);
const total = ep.words.at(-1).end + ep.tail;
const starts = ep.shots.map((s: any, i: number) => (i === 0 ? 0 : T(s.at)));
const legends = props.learn.filter((o: any) => o.type === 'legend2');
const points = props.learn.filter((o: any) => o.type === 'point');
const pointBox = (o: any) => {
  const x0 = (o.side ?? 'right') === 'right' ? W - 64 - 520 : 64;
  const lines = o.items.reduce((n: number, it: any) => n + Math.max(1, Math.ceil(it.text.length / 22)), 0);
  return {x0, x1: x0 + 520, y0: 170, y1: 170 + 34 + 40 + lines * 43 + o.items.length * 18 + 16};
};
const covers = props.learn.filter((o: any) => ['chapter', 'diagram', 'table', 'summary', 'outro', 'intro'].includes(o.type));
const sub = (p: number[], q: number[]) => [p[0] - q[0], p[1] - q[1], p[2] - q[2]];
const dot = (p: number[], q: number[]) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
const cross = (p: number[], q: number[]) => [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]];
const nrm = (p: number[]) => { const l = Math.hypot(...p); return p.map((v) => v / l); };
const ids = opt('--ids', 'ball,O1').split(',');
const nF = Math.round(total * 30);
const rec: Record<string, {i: number; t0: number; first: Record<string, number>; enter: Record<string, number | null>}> = {};
for (let f = 0; f < nF; f++) {
  const t = f / 30;
  if (covers.some((o: any) => t >= o.from && t < o.to)) continue;
  const i = starts.findLastIndex((s: number) => s <= t);
  const shot = ep.shots[i];
  const start = starts[i]; const end = starts[i + 1] ?? total;
  const toLocal = localResolver(T, start, end);
  const play = ep.plays[shot.play];
  const lt = t - start; const pt = remapAt(resolveRemap(shot.remap, play, toLocal), lt);
  const cam = camera3At(play, shot.camera.map((k: any) => ({...k, at: toLocal(k.at)})), lt, pt);
  const fw = nrm(sub(cam.target, cam.pos)); const rt = nrm(cross(fw, cam.up)); const up = cross(rt, fw);
  const th = Math.tan((cam.fov * Math.PI) / 360);
  const proj = (P: number[]) => { const d = sub(P, cam.pos); const z = dot(d, fw); return [((dot(d, rt) / (z * th * (W / H))) + 1) / 2 * W, (1 - dot(d, up) / (z * th)) / 2 * H]; };
  const fr = sample(play, pt);
  const key = `${i}`;
  if (!rec[key]) { rec[key] = {i, t0: t, first: {}, enter: {}}; if (a.includes('--pos')) console.error(`${shot.id} start: ` + ids.map((id) => { const P = id === 'ball' ? fr.ball?.pos : fr.players[id]?.pos; return `${id} (${P?.[0]?.toFixed(1)}, ${P?.[1]?.toFixed(1)})`; }).join(' ')); }
  const r = rec[key];
  for (const id of ids) {
    const P = id === 'ball' ? fr.ball?.pos : fr.players[id]?.pos;
    if (!P) continue;
    const q = proj([P[0], P[1], id === 'ball' ? (P[2] ?? 0) : 0.9]);
    const inside = q[0] >= 0 && q[0] <= W && q[1] >= 0 && q[1] <= H;
    if (!(id in r.first)) { r.first[id] = inside ? 1 : 0; r.enter[id] = null; }
    else if (!r.first[id] && inside && r.enter[id] === null) r.enter[id] = t - r.t0;
  }
}
let bad = 0;
for (const r of Object.values(rec)) {
  const s = ids.filter((id) => r.first[id] === 0 && r.enter[id] !== null).map((id) => `${id} enters at +${(r.enter[id] as number).toFixed(2)} s`);
  if (s.length) { bad++; console.log(`${ep.shots[r.i].id} @${r.t0.toFixed(2)}s (${ep.shots[r.i].play}): ${s.join(', ')}`); }
}
console.log(`${bad} shots open with ${ids.join('/')} outside the frame and bring them in`);
process.exit(bad ? 1 : 0);
