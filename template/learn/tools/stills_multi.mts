// E2A Learn: stills from SEVERAL props files with ONE bundle (before/after comparisons, lab reviews).
//   npx tsx learn/tools/stills_multi.mts jobs.json      jobs = [{"props": "a.json", "t": 79.3, "out": "x.jpg"}, ...]
//   (t = master seconds; scale 0.5 unless STILL_SCALE=1)
import fs from 'node:fs';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';

const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')) as {props: string; t: number; out: string}[];
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), ...(process.env.PUBLIC_DIR ? {publicDir: process.env.PUBLIC_DIR} : {})});
const browserExecutable = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const chromiumOptions = {gl: 'swangle' as const};
for (const j of jobs) {
  const inputProps = JSON.parse(fs.readFileSync(j.props, 'utf8'));
  const composition = await selectComposition({serveUrl, id: process.env.COMP ?? 'E2ALearn', inputProps, browserExecutable, chromiumOptions});
  const frame = Math.min(composition.durationInFrames - 1, Math.round(j.t * composition.fps));
  fs.mkdirSync(path.dirname(j.out), {recursive: true});
  await renderStill({composition, serveUrl, inputProps, frame, output: j.out, imageFormat: 'jpeg', jpegQuality: 88, scale: parseFloat(process.env.STILL_SCALE ?? '0.5'), browserExecutable, chromiumOptions});
  console.log(j.out);
}
