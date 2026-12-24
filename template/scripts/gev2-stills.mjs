// E2A Graphics Engine V2: render many stills of one bundle with ONE browser, timing each one.
// node scripts/gev2-stills.mjs <jobs.json> [timings_out.json]      (run from template/; renders are serialised with tools/gev2/lock.sh:
//   started without it, the script starts itself again under it; under lock.sh, as all callers do, it runs at once. GEV2_NOLOCK=1 = no lock)
// jobs.json = {"serveUrl": "/tmp/gev2/bundle/v2", "comp": "GEV2", "scale": 1,
//              "jobs": [{"props": "/tmp/p.json" | {...}, "frame": 15, "out": "/tmp/a.jpg", "scale"?, "comp"?}]}
// Without serveUrl the script bundles src/gev2/entry.tsx first.
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';
import path from 'node:path';
import fs from 'node:fs';
import os from 'node:os';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

// lock.sh exports CHROMIUM_LAVAPIPE_THREADS (nothing else does): without it this process does not hold the render lock, so it takes it
// (a nested flock of the same file from a child of lock.sh would wait for ever, hence the test)
if (!process.env.CHROMIUM_LAVAPIPE_THREADS && process.env.GEV2_NOLOCK !== '1') {
  const lock = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../tools/gev2/lock.sh');
  const r = spawnSync(lock, [process.execPath, fileURLToPath(import.meta.url), ...process.argv.slice(2)], {stdio: 'inherit'});
  process.exit(r.status ?? 1);
}

const [jobsPath, timingsOut] = process.argv.slice(2);
const J = JSON.parse(fs.readFileSync(jobsPath, 'utf8'));
const HS = process.env.GEV2_BROWSER ?? '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
let serveUrl = J.serveUrl;
let tmp = null;
if (!serveUrl) {
  tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'gev2-bundle-'));
  serveUrl = await bundle({entryPoint: path.resolve(J.entry ?? 'src/gev2/entry.tsx'), outDir: tmp, publicDir: J.publicDir});
}
const chromiumOptions = {gl: process.env.GEV2_GL ?? 'swangle'};
const browser = await openBrowser('chrome', {browserExecutable: HS, chromiumOptions});
const common = {puppeteerInstance: browser, browserExecutable: HS, chromiumOptions, timeoutInMilliseconds: 280000, logLevel: process.env.GEV2_LOG ?? 'error'};
const res = [];
for (const j of J.jobs) {
  const inputProps = typeof j.props === 'string' ? JSON.parse(fs.readFileSync(j.props, 'utf8')) : j.props;
  const s0 = Date.now();
  try {
    const composition = await selectComposition({serveUrl, id: j.comp ?? J.comp, inputProps, ...common});
    fs.mkdirSync(path.dirname(j.out), {recursive: true});
    const png = j.out.endsWith('.png');
    await renderStill({composition, serveUrl, inputProps, frame: j.frame ?? 0, output: j.out, imageFormat: png ? 'png' : 'jpeg', ...(png ? {} : {jpegQuality: 92}), scale: j.scale ?? J.scale ?? 1, ...common,
      onBrowserLog: process.env.GEV2_LOG ? (l) => console.log('[browser]', l.type, l.text) : (l) => { if (l.type === 'error') console.log('[browser error]', l.text.slice(0, 600)); }});
    const seconds = (Date.now() - s0) / 1000;
    res.push({out: j.out, frame: j.frame ?? 0, seconds});
    console.log('ok', j.out, seconds.toFixed(1) + 's');
  } catch (e) {
    res.push({out: j.out, frame: j.frame ?? 0, error: String(e).slice(0, 800)});
    console.log('FAIL', j.out, String(e).slice(0, 1200));
  }
}
await browser.close({silent: true});
if (timingsOut) fs.writeFileSync(timingsOut, JSON.stringify(res, null, 1));
if (tmp) fs.rmSync(tmp, {recursive: true, force: true});
