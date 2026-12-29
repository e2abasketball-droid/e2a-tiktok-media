// E2A Padel Studio: frames of a film with one browser. node scripts/padel-render.mjs film.json <out dir> [--frames 0,15,90-120] [--every n] [--scale 0.5] [--tier PRODUCTION] [--jobs n] [--png]
// Every frame is a file (f00000.jpg); frames that exist are not rendered again, so a stopped render goes on where it was.
import {openBrowser, renderFrames, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
const argv = process.argv.slice(2), opt = (n, d) => { const i = argv.indexOf(`--${n}`); return i < 0 ? d : argv[i + 1]; };
const [spec, out] = argv, film = JSON.parse(fs.readFileSync(spec, 'utf8')), png = argv.includes('--png'), ext = png ? 'png' : 'jpg', serveUrl = path.resolve(opt('serve', film.v2 ? '/tmp/padel/bundle2' : '/tmp/padel/bundle'));
if (opt('tier')) film.tier = opt('tier');
fs.mkdirSync(out, {recursive: true});
const total = Math.round(film.duration * film.fps), name = (f) => path.join(out, `f${String(f).padStart(5, '0')}.${ext}`);
let list = opt('frames') ? opt('frames').split(',').flatMap((x) => { const [a, b] = x.split('-').map(Number); return b === undefined ? [a] : Array.from({length: b - a + 1}, (_, i) => a + i); }) : Array.from({length: total}, (_, i) => i);
const every = Number(opt('every', 1));
list = list.filter((f, i) => f < total && i % every === 0 && !fs.existsSync(name(f)));
if (!list.length) { console.log('nothing to render'); process.exit(0); }
const HS = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell', chromiumOptions = {gl: 'swangle'};
const browser = await openBrowser('chrome', {browserExecutable: HS, chromiumOptions}), common = {serveUrl, inputProps: {film}, puppeteerInstance: browser, browserExecutable: HS, chromiumOptions, timeoutInMilliseconds: 280000, logLevel: 'error'};
const composition = await selectComposition({id: 'PadelFilm', ...common}), t0 = Date.now();
let n = 0, t1 = 0;
await renderFrames({composition, outputDir: null, imageFormat: png ? 'png' : 'jpeg', ...(png ? {} : {jpegQuality: 95}), concurrency: Number(opt('jobs', 1)), scale: Number(opt('scale', 1)), frames: list, muted: true, onStart: () => {}, onFrameUpdate: () => {},
  onFrameBuffer: (b, f) => { fs.writeFileSync(name(f) + '.tmp', b); fs.renameSync(name(f) + '.tmp', name(f)); if (!n++) t1 = Date.now(); if (n % 50 === 0) console.log(`${n}/${list.length} ${((Date.now() - t1) / 1000 / (n - 1)).toFixed(2)} s/frame`); },
  onBrowserLog: (l) => { if (l.type === 'error') console.log('[browser]', l.text.slice(0, 900)); }, ...common});
await browser.close({silent: true});
console.log(`${n} frames, first after ${((t1 - t0) / 1000).toFixed(1)} s, then ${((Date.now() - t1) / 1000 / Math.max(1, n - 1)).toFixed(2)} s/frame`);
