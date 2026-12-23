// E2A Graphics Engine V2 / Cycles: Gev2Spec -> folder with everything Blender needs (scene.json, arena.bin, painted canvases).
//   node tools/gev2/cycles/export.mjs <spec.json> <out dir> [--frames 0 | 0-35 | 0,12,24] [--shutter 0.5]        1-2 s, no WebGL
// --shutter: share of the frame time; 0.5 = film look for clips, 0.12 at 24 fps = 1/200 s for a still
// "play" in the spec may be the id of a play in template/tactical/plays. Animations: $GEV2_ANIM (/tmp/gev2/anim), then public/gev2/anim.
import {spawn} from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import {createRequire} from 'node:module';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url)), T = path.resolve(HERE, '../../../template');
const esbuild = createRequire(path.join(T, 'package.json'))('esbuild');
const args = process.argv.slice(2), opt = (n, d) => { const i = args.indexOf(n); return i < 0 ? d : args.splice(i, 2)[1]; };
const fr = opt('--frames', '0'), shutter = Number(opt('--shutter', '0.5'));
const [specPath, out] = args;
if (!out) { console.error('usage: export.mjs <spec.json> <out dir> [--frames 0-35]'); process.exit(2); }
const frames = fr.split(',').flatMap((s) => { const [a, b] = s.split('-').map(Number); return Array.from({length: (b ?? a) - a + 1}, (_, i) => a + i); });
const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
if (typeof spec.play === 'string' && !spec.play.includes('/')) spec.play = JSON.parse(fs.readFileSync(path.join(T, 'tactical/plays', `${spec.play}.json`), 'utf8'));
fs.mkdirSync(out, {recursive: true});
const js = (await esbuild.build({entryPoints: [path.join(HERE, 'page.ts')], bundle: true, write: false, format: 'esm', target: 'es2022', logLevel: 'error', nodePaths: [path.join(T, 'node_modules')], alias: {remotion: path.join(HERE, 'remotion-shim.ts')},
  define: {'process.env.NODE_ENV': '"production"'}, loader: {'.woff2': 'dataurl', '.png': 'dataurl'}})).outputFiles[0].text;
const ANIM = process.env.GEV2_ANIM ?? '/tmp/gev2/anim', t0 = Date.now();
const find = (u) => { const r = decodeURIComponent(u); if (r.includes('..')) return null; for (const f of [r.startsWith('gev2/anim/') ? path.join(ANIM, r.slice(10)) : '', path.join(T, 'public', r)]) if (f && fs.existsSync(f)) return f; return null; };
let end;
const finished = new Promise((r) => { end = r; });
const srv = http.createServer((q, s) => {
  const u = q.url.split('?')[0];
  if (q.method === 'POST') {
    const L = [];
    q.on('data', (d) => L.push(d)).on('end', () => {
      const b = Buffer.concat(L);
      if (u.startsWith('/out/')) fs.writeFileSync(path.join(out, path.basename(u)), b);
      s.end('ok');
      if (u === '/done') end(null);
      if (u === '/error') end(b.toString());
    });
    return;
  }
  if (u === '/') { s.setHeader('Content-Type', 'text/html'); s.end('<!doctype html><script type="module" src="/page.js"></script>'); return; }
  if (u === '/page.js') { s.setHeader('Content-Type', 'text/javascript'); s.end(js); return; }
  if (u === '/request.json') { s.end(JSON.stringify({spec, frames, shutter})); return; }
  const f = u.startsWith('/pub/') ? find(u.slice(5)) : null;
  if (!f) { s.statusCode = 404; s.end(); return; }
  fs.createReadStream(f).pipe(s);
});
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
const HS = process.env.GEV2_BROWSER ?? '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const p = spawn(HS, ['--no-sandbox', '--disable-gpu', '--remote-debugging-port=0', `http://127.0.0.1:${srv.address().port}/`], {stdio: 'ignore'});
const timer = setTimeout(() => end('timeout after 60 s'), 60000);
const err = await finished;
clearTimeout(timer);
p.kill();
srv.close();
srv.closeAllConnections?.();
if (err) { console.error('export failed:', err); process.exit(1); }
fs.copyFileSync(find(spec.anim), path.join(out, 'anim.json'));                       // the export stays what it is when the animation is baked again
console.log(`exported ${frames.length} frame(s) to ${out} in ${((Date.now() - t0) / 1000).toFixed(1)} s`);
