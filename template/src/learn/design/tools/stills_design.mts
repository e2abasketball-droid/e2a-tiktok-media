// E2A Learn DESIGN LAB: before/after stills with ONE bundle.
//   PUBLIC_DIR=... npx tsx src/learn/design/tools/stills_design.mts jobs.json
//   jobs = [{"props": "/tmp/.../004.json", "t": 61.5, "out": "x.jpg", "comp": "E2ALearn|E2ALearnDesign|E2ALearnVertical",
//            "design": {...}, "scale": 0.5}]   (t = master seconds; props files stay OUTSIDE git)
import fs from 'node:fs';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';

type Job = {props: string; t: number; out: string; comp?: string; design?: Record<string, unknown>; scale?: number};
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')) as Job[];
// SERVE_URL = a pre-built bundle folder (npx remotion bundle ... --out-dir) to avoid copying public/ (~2 GB) on every run
const serveUrl = process.env.SERVE_URL ?? await bundle({entryPoint: path.resolve('src/index.ts'), ...(process.env.PUBLIC_DIR ? {publicDir: process.env.PUBLIC_DIR} : {})});
const browserExecutable = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const chromiumOptions = {gl: 'swangle' as const};
const cache = new Map<string, Record<string, unknown>>();
for (const j of jobs) {
  if (fs.existsSync(j.out) && process.env.SKIP_EXISTING) { console.log('skip', j.out); continue; }
  if (!cache.has(j.props)) cache.set(j.props, JSON.parse(fs.readFileSync(j.props, 'utf8')));
  const inputProps = {...cache.get(j.props), design: j.design ?? {}};
  const id = j.comp ?? 'E2ALearn';
  const composition = await selectComposition({serveUrl, id, inputProps, browserExecutable, chromiumOptions});
  const frame = Math.min(composition.durationInFrames - 1, Math.round(j.t * composition.fps));
  fs.mkdirSync(path.dirname(j.out), {recursive: true});
  const t0 = Date.now();
  await renderStill({composition, serveUrl, inputProps, frame, output: j.out, imageFormat: 'jpeg', jpegQuality: 90, scale: j.scale ?? parseFloat(process.env.STILL_SCALE ?? '0.5'), browserExecutable, chromiumOptions, timeoutInMilliseconds: 240000});
  console.log(j.out, `${((Date.now() - t0) / 1000).toFixed(0)}s`);
}
