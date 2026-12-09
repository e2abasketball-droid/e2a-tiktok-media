// E2A Learn QC: close-up ball-handling stills. Replaces one shot's camera with a low tracking camera that follows a
// player (default: whoever holds the ball) and renders stills at the given video times, so dribble hand, bounce,
// travel and pick-up can be checked frame by frame in the real (v33) render.
//   npx tsx learn/tools/closeup.mts props.json outDir shotId playerId|ball vt0 vt1 [step=0.1]
//   env: STILL_SCALE (default 0.5), DIST (6.5), PITCH (38), YAW (shot yaw), COMP (E2ALearn)
import fs from 'node:fs';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
await import('../../src/t3d/rig.ts');
const {sample} = await import('../../src/tactical/play.ts');

const [propsFile, outDir, shotId, who, a, b, st] = process.argv.slice(2);
const props = JSON.parse(fs.readFileSync(propsFile, 'utf8'));
const ep = props.episode;
const shot = ep.shots.find((s: any) => s.id === shotId);
if (!shot) throw new Error(`no shot ${shotId}`);
const play = ep.plays[shot.play] ?? ep.plays.find?.((p: any) => p.id === shot.play);
const remap = (lt: number): number => {
  const r = shot.remap as number[][];
  if (lt <= r[0][0]) return r[0][1];
  for (let i = 1; i < r.length; i++) if (lt <= r[i][0]) {
    const [x0, y0] = r[i - 1], [x1, y1] = r[i];
    return y0 + ((lt - x0) / Math.max(1e-9, x1 - x0)) * (y1 - y0);
  }
  return r[r.length - 1][1];
};
const vt0 = parseFloat(a), vt1 = parseFloat(b), step = parseFloat(st ?? '0.1');
const yaw = process.env.YAW ? parseFloat(process.env.YAW) : shot.camera[0].rig.yaw ?? 0;
const keys: any[] = [];
const times: number[] = [];
for (let vt = vt0 - 0.5; vt <= vt1 + 0.5001; vt += step) {
  const lt = Math.max(0, vt - shot.at);
  const f = sample(play, remap(lt));
  const pid = who === 'ball' ? f.ball.holder : who;
  const pos = pid && f.players[pid] ? f.players[pid].pos : [f.ball.pos[0], f.ball.pos[1]];
  const target = who === 'ball' ? [pos[0], pos[1], 0.7] : {follow: who, z: 0.7, window: 0.15};
  keys.push({at: +lt.toFixed(3), rig: {type: 'orbit', target, dist: parseFloat(process.env.DIST ?? '6.5'), pitch: parseFloat(process.env.PITCH ?? '38'), yaw, fov: 38}, ease: 'linear'});
  if (vt >= vt0 - 1e-6 && vt <= vt1 + 1e-6) times.push(vt);
}
shot.camera = keys;
fs.mkdirSync(outDir, {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const browserExecutable = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const chromiumOptions = {gl: 'swangle' as const};
const composition = await selectComposition({serveUrl, id: process.env.COMP ?? 'E2ALearn', inputProps: props, browserExecutable, chromiumOptions});
for (const vt of times) {
  const frame = Math.round(vt * composition.fps);
  const lt = vt - shot.at, pt = remap(lt);
  const output = path.join(outDir, `${shotId}_${who}_${vt.toFixed(2)}_p${pt.toFixed(2)}.jpg`);
  await renderStill({composition, serveUrl, inputProps: props, frame, output, imageFormat: 'jpeg', jpegQuality: 85, scale: parseFloat(process.env.STILL_SCALE ?? '0.5'), browserExecutable, chromiumOptions});
  console.log(output);
}
