// node stills.mjs PROPS OUTDIR SCALE t1 t2 ...  (from template/)
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'node:path'; import fs from 'node:fs';
const [props, out, scale, ...ts] = process.argv.slice(2);
fs.mkdirSync(out, {recursive: true});
const HS = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const inputProps = JSON.parse(fs.readFileSync(props, 'utf8'));
const opts = {browserExecutable: HS, chromiumOptions: {gl: 'swangle'}, timeoutInMilliseconds: 240000};
const comp = await selectComposition({serveUrl, id: 'Tactical3D', inputProps, ...opts});
for (const t of ts) {
  const frame = Math.min(comp.durationInFrames - 1, Math.round(parseFloat(t) * 30));
  await renderStill({composition: comp, serveUrl, inputProps, frame, output: `${out}/f${String(frame).padStart(4, '0')}.jpg`, imageFormat: 'jpeg', scale: parseFloat(scale), ...opts});
  console.log('ok', t, frame);
}
