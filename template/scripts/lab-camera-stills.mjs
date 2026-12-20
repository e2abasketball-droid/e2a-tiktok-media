// Lab Project 05: render many stills of one composition from ONE bundle and time each still (render-cost estimate).
// node scripts/lab-camera-stills.mjs <jobs.json> <timings_out.json>   (from template/; wrap in flock /tmp/lab/render.lock)
// jobs.json = {"comp": "LabBrand3D", "scale": 0.5, "jobs": [{"props": "/tmp/p.json", "frame": 15, "out": "/tmp/a.jpg"}, ...]}
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'node:path'; import fs from 'node:fs'; import os from 'node:os';
const [jobsPath, timingsOut] = process.argv.slice(2);
const J = JSON.parse(fs.readFileSync(jobsPath, 'utf8'));
const HS = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const outDir = fs.mkdtempSync(path.join(os.tmpdir(), 'lab-camera-bundle-'));
const t0 = Date.now();
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), outDir});
const bundleS = (Date.now() - t0) / 1000;
const opts = {browserExecutable: HS, chromiumOptions: {gl: 'swangle'}, timeoutInMilliseconds: 240000};
const res = [];
for (const j of J.jobs) {
  const inputProps = JSON.parse(fs.readFileSync(j.props, 'utf8'));
  const s0 = Date.now();
  const comp = await selectComposition({serveUrl, id: j.comp ?? J.comp, inputProps, ...opts});  // cine2: optional per-job comp
  await renderStill({composition: comp, serveUrl, inputProps, frame: j.frame, output: j.out, imageFormat: 'jpeg', jpegQuality: 88, scale: j.scale ?? J.scale ?? 1, ...opts});
  const sec = (Date.now() - s0) / 1000;
  res.push({...j, seconds: sec});
  console.log('ok', j.out, sec.toFixed(1) + 's');
}
fs.writeFileSync(timingsOut, JSON.stringify({bundleSeconds: bundleS, stills: res}, null, 1));
fs.rmSync(outDir, {recursive: true, force: true});
