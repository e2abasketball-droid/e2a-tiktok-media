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
let bad = 0;
const runs: Record<string, [number, number, string]> = {};
const nF = Math.round(total * 30);
for (let f = 0; f < nF; f += every) {
  const t = f / 30;
  if (covers.some((o: any) => t >= o.from && t < o.to)) continue;   // full-screen cards hide the court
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
  const leg = legends.some((o: any) => t >= o.from && t < o.to);
  const pts = points.filter((o: any) => t >= o.from && t < o.to).map(pointBox);
  const out: string[] = [];
  for (const id of Object.keys(fr.players)) {
    const p = fr.players[id]?.pos; if (!p) continue;
    const ft = proj([p[0], p[1], 0]), hd = proj([p[0], p[1], 1.95]);
    const e: string[] = [];
    if (Math.min(ft[0], hd[0]) < SIDE) e.push('L'); if (Math.max(ft[0], hd[0]) > W - SIDE) e.push('R');
    if (hd[1] < TOP) e.push('T'); if (ft[1] > BOT) e.push(`B${Math.round(ft[1])}`);
    // under the legend: the body's middle (feet..head) inside the panel box
    const mx = (ft[0] + hd[0]) / 2;
    if (leg && mx > LEG.x0 - 20 && mx < LEG.x1 + 20 && ft[1] > LEG.y0 && hd[1] < LEG.y1) e.push('LEG');
    if (pts.some((b: any) => mx > b.x0 - 20 && mx < b.x1 + 20 && ft[1] > b.y0 && hd[1] < b.y1)) e.push('PANEL');
    if (e.length) out.push(`${id}:${e.join('/')}`);
  }
  if (out.length) { bad++; const k = shot.id; if (!runs[k]) runs[k] = [t, t, out.join(' ')]; else runs[k][1] = t; }
}
for (const [k, [t0, t1, s]] of Object.entries(runs)) console.log(`${k} ${t0.toFixed(1)}-${t1.toFixed(1)}s ${s}`);
console.log(`flagged ${bad} sampled frames in ${Object.keys(runs).length} shots`);
process.exit(bad ? 1 : 0);
