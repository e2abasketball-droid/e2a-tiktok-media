// E2A Sports Engine · command line (run from template/):
//   node scripts/e2a-engine.mjs bundle [outdir]
//   node scripts/e2a-engine.mjs render film.json outdir [--quality PREVIEW|STANDARD|ULTRA|CINEMATIC] [--frames 0,15,90-120] [--every n] [--scale 0.5] [--workers auto|n] [--png] [--serve bundle] [--gl swangle|angle|egl|vulkan] [--no-overlay]
//   node scripts/e2a-engine.mjs gpu            which device draws WebGL here
// Every frame is a file: a stopped render goes on where it was. Every frame writes its real numbers (ms, draw calls, triangles, memory) to outdir/stats.jsonl.
import {openBrowser, renderFrames, selectComposition} from '@remotion/renderer';
import {spawn} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
const [cmd, ...argv] = process.argv.slice(2), opt = (n, d) => { const i = argv.indexOf(`--${n}`); return i < 0 ? d : argv[i + 1]; }, has = (n) => argv.includes(`--${n}`), BUNDLE = '/tmp/e2a-engine/bundle';
const shell = () => { const root = '/opt/pw-browsers', d = fs.existsSync(root) && fs.readdirSync(root).find((x) => /^chromium_headless_shell-\d+$/.test(x) && fs.existsSync(path.join(root, x, 'chrome-headless-shell-linux64'))); return process.env.E2A_CHROME ?? (d ? path.join(root, d, 'chrome-headless-shell-linux64/chrome-headless-shell') : null); };
const chromiumOptions = {gl: opt('gl', process.env.E2A_GL ?? (process.platform === 'win32' ? 'angle' : 'swangle'))}, browserExecutable = shell();
/** browsers that fit into the memory that is free now: about 2.6 GB each at 1080p, one core at least for each */
const auto = () => Math.max(1, Math.min(os.cpus().length > 4 ? Math.floor(os.cpus().length / 3) : 2, Math.floor((os.freemem() / 1e9 - 1.5) / 2.6)));
// a stopped render takes its processes and browsers with it
const children = []; let shut = null; for (const q of ['SIGTERM', 'SIGINT', 'SIGHUP']) process.on(q, async () => { for (const c of children) c.kill('SIGTERM'); if (shut) await Promise.race([shut(), new Promise((r) => setTimeout(r, 3000))]).catch(() => {}); process.exit(143); });
if (cmd === 'bundle') {
  const {bundle} = await import('@remotion/bundler'), out = path.resolve(argv.find((a) => !a.startsWith('--')) ?? BUNDLE), pub = fs.mkdtempSync(path.join(os.tmpdir(), 'e2a-pub-')), t0 = Date.now();
  for (const a of ['padel', 'e2a-engine', 'gev2/athletes', 'inter.woff2']) { fs.mkdirSync(path.dirname(path.join(pub, a)), {recursive: true}); fs.cpSync(path.join('public', a), path.join(pub, a), {recursive: true}); }
  fs.rmSync(out, {recursive: true, force: true}); fs.mkdirSync(path.dirname(out), {recursive: true});
  await bundle({entryPoint: path.resolve('src/E2A_SPORTS_ENGINE/entry.tsx'), outDir: out, publicDir: pub, onProgress: () => {}}); fs.rmSync(pub, {recursive: true, force: true}); console.log('bundle', out, ((Date.now() - t0) / 1000).toFixed(1) + 's');
} else if (cmd === 'render') {
  const [spec, out] = argv, film = JSON.parse(fs.readFileSync(spec, 'utf8')), png = has('png'), ext = png ? 'png' : 'jpg', total = Math.round(film.duration * film.fps), name = (f) => path.join(out, `f${String(f).padStart(5, '0')}.${ext}`), every = Number(opt('every', 1)); fs.mkdirSync(out, {recursive: true});
  let list = opt('frames') ? opt('frames').split(',').flatMap((x) => { const [a, b] = x.split('-').map(Number); return b === undefined ? [a] : Array.from({length: b - a + 1}, (_, i) => a + i); }) : Array.from({length: total}, (_, i) => i);
  list = list.filter((f, i) => f < total && i % every === 0 && !fs.existsSync(name(f))); if (!list.length) { console.log('nothing to render'); process.exit(0); }
  const workers = opt('part') ? 1 : opt('workers', '1') === 'auto' ? auto() : Number(opt('workers', 1));
  if (workers > 1) {      // separate processes share the list in blocks of one shot length, so shaders and graphics are built once per block
    const size = Math.max(8, Math.ceil(list.length / (workers * 6))), blocks = Array.from({length: workers}, () => []); for (let i = 0; i * size < list.length; i++) blocks[i % workers].push(...list.slice(i * size, (i + 1) * size));
    const rest = argv.filter((a, i) => !['--workers', '--frames', '--every'].includes(a) && !['--workers', '--frames', '--every'].includes(argv[i - 1])), codes = await Promise.all(blocks.filter((b) => b.length).map((b, i) => new Promise((ok) => { const p = spawn(process.execPath, [process.argv[1], 'render', ...rest, '--part', String(i), '--frames', b.join(',')], {stdio: 'inherit'}); children.push(p); p.on('exit', ok); }))); process.exit(codes.some((c) => c) ? 1 : 0);
  }
  film.engine = {...film.engine, ...(opt('quality') ? {quality: opt('quality')} : {}), ...(opt('client') ? {client: opt('client')} : {}), ...(opt('env') ? {environment: opt('env')} : {})}; if (has('no-overlay')) film.overlay = false;
  const browser = await openBrowser('chrome', {browserExecutable, chromiumOptions}); shut = () => browser.close({silent: true}); const common = {serveUrl: path.resolve(opt('serve', BUNDLE)), inputProps: {film}, puppeteerInstance: browser, browserExecutable, chromiumOptions, timeoutInMilliseconds: 290000, logLevel: 'error'}, composition = await selectComposition({id: 'E2ASportsEngine', ...common}), t0 = Date.now(); let n = 0, t1 = 0, bad = 0;
  await renderFrames({composition, outputDir: null, imageFormat: png ? 'png' : 'jpeg', ...(png ? {} : {jpegQuality: 96}), concurrency: 1, scale: Number(opt('scale', 1)), frames: list, muted: true, onStart: () => {}, onFrameUpdate: () => {},
    onFrameBuffer: (b, f) => { fs.writeFileSync(name(f) + '.tmp', b); fs.renameSync(name(f) + '.tmp', name(f)); if (!n++) t1 = Date.now(); if (n % 25 === 0) console.log(`${opt('part', '')} ${n}/${list.length} ${((Date.now() - t1) / 1000 / (n - 1)).toFixed(2)} s/frame`); },
    onBrowserLog: (l) => { if (l.text.startsWith('E2ASTATS')) { try { fs.appendFileSync(path.join(out, 'stats.jsonl'), l.text.slice(9) + '\n'); } catch {} } else if (l.type === 'error' || /THREE\.|WebGL.*(error|INVALID)/i.test(l.text)) { if (bad++ < 12) console.log('[browser]', l.text.slice(0, 1500)); fs.appendFileSync(path.join(out, 'errors.log'), l.text + '\n'); } }, ...common});
  await browser.close({silent: true}); console.log(`${n} frames, first after ${((t1 - t0) / 1000).toFixed(1)} s, then ${((Date.now() - t1) / 1000 / Math.max(1, n - 1)).toFixed(2)} s/frame, ${bad} browser errors`);
} else if (cmd === 'gpu') {
  const b = await openBrowser('chrome', {browserExecutable, chromiumOptions}), p = await b.newPage({context: () => null, logLevel: 'error', indent: false, pageIndex: 0, onBrowserLog: null, onLog: () => {}}); await p.goto({url: 'about:blank', timeout: 20000});
  const r = await p.evaluateHandle(() => { const g = document.createElement('canvas').getContext('webgl2'); if (!g) return 'no WebGL2'; const e = g.getExtension('WEBGL_debug_renderer_info'); return e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : g.getParameter(g.RENDERER); }); const s = String(r._remoteObject?.value ?? r); console.log(s, /swiftshader|llvmpipe|software/i.test(s) ? '-> CPU rasteriser, no GPU in use' : '-> GPU'); await b.close({silent: true});
} else { console.log('bundle | render | gpu'); process.exit(1); }
