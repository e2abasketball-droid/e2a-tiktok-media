// Batch QC stills with ONE bundle: node scripts/stills-batch.mjs props.json outdir scale frame [frame...]
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
const [propsPath, out, scale, ...frames] = process.argv.slice(2);
const CH = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const inputProps = JSON.parse(fs.readFileSync(propsPath, 'utf8'));
fs.mkdirSync(out, {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const opts = {serveUrl, inputProps, browserExecutable: CH, chromiumOptions: {gl: 'swangle'}, timeoutInMilliseconds: 240000};
const composition = await selectComposition({...opts, id: 'Tactical3DV2'});
for (const f of frames) {
  await renderStill({...opts, composition, frame: Number(f), output: path.join(out, `f${String(f).padStart(4, '0')}.png`), scale: Number(scale)});
  console.log('still', f);
}
