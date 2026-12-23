// E2A Graphics Engine V2: render a clip (silent MP4) or a frame sequence from a spec, and measure it.
// node scripts/gev2-clip.mjs <spec.json> <out.mp4 | outDir/> [--serve /tmp/gev2/bundle/v2] [--range 0-29] [--scale 1] [--crf 16] [--every 1 (frame folders only)]
// spec.json = a Gev2Spec, or {"shots": [Gev2Spec, ...], "fps", "width", "height"}
import {openBrowser, renderFrames, renderMedia, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
const [specPath, out, ...rest] = process.argv.slice(2);
const opt = (n, d) => { const i = rest.indexOf(`--${n}`); return i < 0 ? d : rest[i + 1]; };
const S = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const inputProps = S.shots ? S : {spec: S.spec ?? S}, id = S.shots ? 'Gev2Clip' : 'Gev2Still';
const HS = process.env.GEV2_BROWSER ?? '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const serveUrl = opt('serve', '/tmp/gev2/bundle/v2'), chromiumOptions = {gl: process.env.GEV2_GL ?? 'swangle'};
const range = opt('range') ? opt('range').split('-').map(Number) : null;
const browser = await openBrowser('chrome', {browserExecutable: HS, chromiumOptions});
const common = {serveUrl, inputProps, puppeteerInstance: browser, browserExecutable: HS, chromiumOptions, timeoutInMilliseconds: 280000, logLevel: 'error'};
const composition = await selectComposition({id, ...common});
const stamps = [];
const t0 = Date.now();
const log = (l) => { if (l.text.startsWith('gev2') || l.type === 'error') console.log('[browser]', l.text.slice(0, 400)); };
if (out.endsWith('.mp4')) await renderMedia({composition, codec: 'h264', crf: Number(opt('crf', 16)), pixelFormat: 'yuv420p', outputLocation: out, muted: true, concurrency: 1, scale: Number(opt('scale', 1)), frameRange: range, imageFormat: 'jpeg', jpegQuality: 95, onBrowserLog: log, onProgress: () => {}, x264Preset: 'medium', ...common});
else { fs.mkdirSync(out, {recursive: true}); await renderFrames({composition, outputDir: out, imageFormat: 'jpeg', jpegQuality: 92, concurrency: 1, scale: Number(opt('scale', 1)), frameRange: range, everyNthFrame: Number(opt('every', 1)), onStart: () => {}, onFrameUpdate: () => stamps.push(Date.now()), onBrowserLog: log, ...common}); }
const n = range ? range[1] - range[0] + 1 : composition.durationInFrames, s = (Date.now() - t0) / 1000;
if (stamps.length > 2) console.log(`first frame after ${((stamps[0] - t0) / 1000).toFixed(1)} s, then ${((stamps.at(-1) - stamps[0]) / 1000 / (stamps.length - 1)).toFixed(2)} s/frame`);
console.log(`${n} frames in ${s.toFixed(1)} s = ${(s / n).toFixed(2)} s/frame overall`);
await browser.close({silent: true});
