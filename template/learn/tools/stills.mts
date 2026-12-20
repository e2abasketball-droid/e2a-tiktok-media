// E2A Learn: render a list of stills of an E2ALearn props file (one bundle, many frames) for review / QC / thumbnails.
//   npx tsx learn/tools/stills.mts props.json outDir t1 t2 ...      (times in seconds; scale 0.5 unless STILL_SCALE=1)
import fs from 'node:fs';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';

const [propsFile, outDir, ...ts] = process.argv.slice(2);
const inputProps = JSON.parse(fs.readFileSync(propsFile, 'utf8'));
fs.mkdirSync(outDir, {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), ...(process.env.PUBLIC_DIR ? {publicDir: process.env.PUBLIC_DIR} : {})});
const browserExecutable = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const chromiumOptions = {gl: 'swangle' as const};
const composition = await selectComposition({serveUrl, id: process.env.COMP ?? 'E2ALearn', inputProps, browserExecutable, chromiumOptions});
for (const t of ts) {
  const frame = Math.min(composition.durationInFrames - 1, Math.round(parseFloat(t) * composition.fps));
  const output = path.join(outDir, `f${String(frame).padStart(5, '0')}.jpg`);
  await renderStill({composition, serveUrl, inputProps, frame, output, imageFormat: 'jpeg', jpegQuality: 88, scale: parseFloat(process.env.STILL_SCALE ?? '0.5'), browserExecutable, chromiumOptions});
  console.log(output);
}
