// E2A Learn LEG LAB (2026-12-16, E2AL-006 V4): renders close stills of ONE player's legs from a play (AnimLabSq: no
// graphics, v33 athletes, cinema env), following the player, for before/after sheets of leg defects. One bundle per run.
//   npx tsx learn/tools/leglab.mts jobs.json outDir
//   jobs.json = [{play: "path.json", id: "X4", t: [6.5, 6.6, ...], tag: "v3", dist?: 4.2, pitch?: 14, yaw?: number}]
//   yaw (deg) default: side-on to the player's travel at the middle time
import fs from 'node:fs';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
await import('../../src/t3d/rig.ts');
const {posAt} = await import('../../src/tactical/play.ts');

const [jobsFile, outDir] = process.argv.slice(2);
const jobs = JSON.parse(fs.readFileSync(jobsFile, 'utf8'));
fs.mkdirSync(outDir, {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const browserExecutable = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const chromiumOptions = {gl: 'swangle' as const};
for (const j of jobs) {
  const play = JSON.parse(fs.readFileSync(j.play, 'utf8'));
  const ts: number[] = j.t;
  const tm = ts[Math.floor(ts.length / 2)];
  const a = posAt(play.tracks[j.id], Math.max(0, tm - 0.3)), b = posAt(play.tracks[j.id], tm + 0.3);
  const travel = Math.atan2(b[1] - a[1], b[0] - a[0]) * 180 / Math.PI;
  const yaw = j.yaw ?? travel + 90;
  for (const t of ts) {
    const q = posAt(play.tracks[j.id], t);
    const cams = [{at: 0, rig: {type: 'orbit', target: [q[0], q[1], 0.75], dist: j.dist ?? 4.4, pitch: j.pitch ?? 72, yaw, fov: 40}, ease: 'linear'}];
    const props = {play, renderer: 'v33', env: 'cinema', t0: t, t1: t + 1, rate: 1, cams, hud: true, label: `${j.tag} ${j.id}`};
    const composition = await selectComposition({serveUrl, id: 'AnimLabSq', inputProps: props, browserExecutable, chromiumOptions});
    const output = path.join(outDir, `${j.tag}_${play.id}_${j.id}_${t.toFixed(2)}.jpg`);
    await renderStill({composition, serveUrl, inputProps: props, frame: 0, output, imageFormat: 'jpeg', jpegQuality: 82, scale: 0.4, browserExecutable, chromiumOptions});
    console.log(output);
  }
}
