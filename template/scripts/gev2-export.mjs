// E2A Graphics Engine V2: finished file from an edit (Gev2Edit JSON, docs/graphics-engine-v2/EDIT.md).
//   node scripts/gev2-export.mjs edit.json out.mp4 [--preset reel|tiktok|shorts|learn|square|draft|master] [--serve <bundle>] [--scale 1]
//        [--segment 45] [--range 0-89] [--tier PRODUCTION] [--frames <dir>] [--ask 1] [--budget 85] [--plan] [--lint] [--force] [--keep]
// The piece is rendered in segments (one short hold of tools/gev2/lock.sh each) as single FRAMES and encoded once at the end: there is no
// join in the video stream. Every frame is a pure function of its number; the first frame of a segment repeats the last one of the segment
// before and both are compared (`joins` in the report). Start again after a stop: frames that exist are not rendered twice. When the edit or the
// bundle has changed since then, the exporter stops (delete the frames, or --keep when they are still right).
// --budget 85 = a hold of the lock ends after 85 s at the latest; what is left of the segment queues again.
// --ask 3 = three segments wait for the lock at the same time (still one renders); --plan = only write the segment jobs (<frames>/seg_*.json,
// run each with `tools/gev2/lock.sh node scripts/gev2-export.mjs --worker <job>`) and leave.
// The rules of EDIT.md that a machine can check are checked first: a FAIL stops the export (--force goes on), --lint only prints them.
// Audio (optional, `audio` of the edit): stems are placed and faded, then ONE fixed gain to -14 LUFS and a true-peak limiter
// (tools/gev2/audio_finish.py on top of the repository's own loudness meter). No music or voice is ever generated here.
import {spawn, spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url)), T = path.resolve(here, '..'), R = path.resolve(T, '..');
const argv = process.argv.slice(2), opt = (n, d) => { const i = argv.indexOf(`--${n}`); return i < 0 ? d : argv[i + 1]; };
const name = (f, ext) => `f${String(f).padStart(5, '0')}.${ext}`;

if (argv[0] === '--worker') {
  // one hold of the lock: goes on with the first missing frame of its segment, stops when the time is over
  // (a job with `pick` = {frame: file} renders single frames of one edit: the proof sheets of tools/gev2/edit_sheets.py)
  const J = JSON.parse(fs.readFileSync(argv[1], 'utf8')), pick = J.pick ? Object.keys(J.pick).map(Number).filter((f) => !fs.existsSync(J.pick[f])).sort((x, y) => x - y) : null;
  const file = (f) => (pick ? J.pick[f] : path.join(J.dir, name(f, J.ext))), has = (f) => fs.existsSync(file(f));
  let a = pick ? pick[0] ?? Infinity : J.from, b;
  while (!pick && a <= J.to && has(a)) a++;
  if (pick ? !pick.length : a > J.to) { console.log(pick ? 'pictures: there already' : `frames ${J.from}-${J.to}: there already`); process.exit(0); }
  if (pick) { b = pick.at(-1); for (const f of pick) fs.mkdirSync(path.dirname(file(f)), {recursive: true}); } else for (b = a; b < J.to && !has(b + 1);) b++;
  const repeat = !pick && a > J.first ? a - 1 : -1, {makeCancelSignal, openBrowser, renderFrames, selectComposition} = await import('@remotion/renderer');
  const HS = process.env.GEV2_BROWSER ?? '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell', chromiumOptions = {gl: process.env.GEV2_GL ?? 'swangle'}, t0 = Date.now();
  const browser = await openBrowser('chrome', {browserExecutable: HS, chromiumOptions});
  const common = {serveUrl: J.serveUrl, inputProps: J.props, puppeteerInstance: browser, browserExecutable: HS, chromiumOptions, timeoutInMilliseconds: 280000, logLevel: 'error'};
  const composition = await selectComposition({id: J.comp ?? 'Gev2Edit', ...common}), {cancelSignal, cancel} = makeCancelSignal();
  if (!pick) fs.writeFileSync(path.join(J.dir, 'meta.json'), JSON.stringify({total: composition.durationInFrames, fps: composition.fps, width: composition.width, height: composition.height}));
  let n = 0, late = false, end = a - 1, t1 = Date.now();
  await renderFrames({composition, outputDir: null, imageFormat: J.frames, ...(J.frames === 'jpeg' ? {jpegQuality: 96} : {}), concurrency: 1, scale: J.scale, ...(pick ? {frames: pick} : {frameRange: [repeat < 0 ? a : repeat, Math.min(b, composition.durationInFrames - 1)]}), onStart: () => {}, onFrameUpdate: () => {}, cancelSignal,
    onFrameBuffer: (pic, f) => {
      if (late) return;
      const o = f === repeat ? path.join(J.dir, `join${name(f, J.ext)}`) : file(f);
      fs.writeFileSync(`${o}.tmp`, pic); fs.renameSync(`${o}.tmp`, o);
      if (!n++) t1 = Date.now(); else end = f;
      if (f < b && (Date.now() - t0) / 1000 > (J.budget ?? 85)) { late = true; cancel(); }
    },
    onBrowserLog: (l) => { if (l.type === 'error') console.log('[browser]', l.text.slice(0, 500)); }, ...common}).catch((e) => { if (!late) throw e; });
  await browser.close({silent: true}).catch(() => {});
  console.log(`${pick ? `${n} of ${pick.length} pictures` : `frames ${a}-${end}`}: ${((Date.now() - t1) / 1000 / Math.max(1, n - 1)).toFixed(2)} s/frame, hold ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  process.exit(0);
}

const [specPath, out] = argv, presets = JSON.parse(fs.readFileSync(path.join(T, 'src/gev2/edit/presets.json'), 'utf8')), pn = opt('preset', 'reel'), P = presets[pn];
if (!specPath || !out || !P) { console.error(`usage: gev2-export.mjs edit.json out.mp4 [--preset ${Object.keys(presets).join('|')}]`); process.exit(2); }
const run = (cmd, a, o = {}) => { const r = spawnSync(cmd, a, {encoding: 'utf8', maxBuffer: 1 << 28, ...o}); if (r.status !== 0) throw new Error(`${cmd} ${a.slice(0, 4).join(' ')} ...\n${(r.stdout ?? '').slice(-1500)}\n${(r.stderr ?? '').slice(-2500)}`); return r; };
const props = JSON.parse(fs.readFileSync(specPath, 'utf8'));
if (P.format) props.format = P.format;
props.tier = opt('tier', P.tier ?? props.tier ?? 'PRODUCTION');
const tracks = [].concat(props.audio ?? []);
delete props.audio; // the sound is finished here, not in the browser
const scale = Number(opt('scale', P.scale ?? 1)), seg = Number(opt('segment', 45)), serveUrl = path.resolve(opt('serve', '/tmp/gev2/bundle/v2')), ext = P.frames === 'png' ? 'png' : 'jpg';
const range = opt('range') ? opt('range').split('-').map(Number) : null, dir = path.resolve(opt('frames', `${out}.frames`)), T0 = Date.now(), log = [];
fs.mkdirSync(dir, {recursive: true});
// length of the piece from the same rules as the composition
const defaults = Object.fromEntries([...fs.readFileSync(path.join(T, 'src/gev2/edit/transitions.ts'), 'utf8').matchAll(/^  (\w+): \{frames: (\d+)/gm)].map((m) => [m[1], Number(m[2])]));
const {layout} = await import('../src/gev2/edit/timeline.ts'), {lintEdit} = await import('../src/gev2/edit/lint.ts'), total = layout(props.shots, props.cuts, props.fps ?? 30, defaults).total;
const found = lintEdit(props, defaults);
for (const f of found) console.log(`${f.level} ${f.t.toFixed(2)} s  ${f.rule}: ${f.text}`);
if (argv.includes('--lint')) { console.log(`${total} frames, ${(total / (props.fps ?? 30)).toFixed(2)} s, ${found.length} findings`); process.exit(found.some((f) => f.level === 'FAIL') ? 1 : 0); }
if (found.some((f) => f.level === 'FAIL') && !argv.includes('--force')) process.exit(3);
// pictures of another version of the edit or of the engine must not end up in the same film
const made = path.join(serveUrl, 'bundle.js'), key = createHash('sha1').update(JSON.stringify([props, scale, ext, fs.existsSync(made) ? fs.statSync(made).mtimeMs : 0])).digest('hex'), keyFile = path.join(dir, 'edit.sha1');
if (fs.existsSync(keyFile) && fs.readFileSync(keyFile, 'utf8') !== key && !argv.includes('--keep')) { console.error(`${dir} holds pictures of another version of this edit or of the engine. Delete it, or --keep if the pictures in it are still right.`); process.exit(4); }
fs.writeFileSync(keyFile, key);
const first = range ? range[0] : 0, end = Math.min(total - 1, range ? range[1] : 1e9), have = (f) => fs.existsSync(path.join(dir, name(f, ext))), jobs = [];
for (let a = first; a <= end; ) {
  if (have(a)) { a++; continue; }
  let b = Math.min(end, a + seg - 1);
  while (b > a && have(b)) b--;
  const j = path.join(dir, `seg_${name(a, 'json')}`);
  fs.writeFileSync(j, JSON.stringify({serveUrl, props, dir, first, from: a, to: b, scale, frames: P.frames, ext, budget: Number(opt('budget', 85))}));
  jobs.push([j, a, b]);
  a = b + 1;
}
if (argv.includes('--plan')) { console.log(jobs.map((j) => j[0]).join('\n')); process.exit(0); }
const hold = (j) => new Promise((ok, no) => { const c = spawn(path.join(R, 'tools/gev2/lock.sh'), ['node', 'scripts/gev2-export.mjs', '--worker', j], {cwd: T}); let o = ''; c.stdout.on('data', (d) => { o += d; }); c.stderr.on('data', (d) => { o += d; });
  c.on('close', (code) => { const l = o.trim(); console.log(l); log.push(l.split('\n').at(-1)); if (code) no(new Error(`${j}: ${l.slice(-2500)}`)); else ok(); }); });
const left = (a, b) => { let k = 0; for (let f = a; f <= b; f++) if (!have(f)) k++; return k; };
const work = async ([j, a, b]) => { for (let k = left(a, b); k; ) { await hold(j); const q = left(a, b); if (q === k) throw new Error(`${j}: a whole hold of the lock without a new frame`); k = q; } };
const line = [...jobs];
await Promise.all(Array.from({length: Number(opt('ask', 1))}, async () => { while (line.length) await work(line.shift()); }));
const M = JSON.parse(fs.readFileSync(path.join(dir, 'meta.json'), 'utf8')), n = end - first + 1, missing = Array.from({length: n}, (_, i) => first + i).filter((f) => !have(f));
if (M.total !== total) throw new Error(`the composition has ${M.total} frames, the exporter counted ${total}`);
if (missing.length) throw new Error(`frames missing: ${missing.slice(0, 10).join(', ')}`);
// the repeated frame of every join must be the same picture
const joins = fs.readdirSync(dir).filter((f) => f.startsWith('joinf') && f.endsWith(ext)).map((f) => { const r = spawnSync('ffmpeg', ['-hide_banner', '-i', path.join(dir, f), '-i', path.join(dir, f.slice(4)), '-lavfi', 'psnr', '-f', 'null', '-'], {encoding: 'utf8'}); const p = /average:(\S+)/.exec(r.stderr)?.[1] ?? '?'; return {frame: Number(f.slice(5, 10)), psnr: p === 'inf' ? 'identical' : Number(p)}; });
const bad = joins.filter((j) => j.psnr !== 'identical' && !(j.psnr > 50)); // below 50 dB the two parts are not the same edit (measured: 70 dB and more when they are, 31 dB where the motion file had been baked again between two runs)
const sound = tracks.length ? path.join(dir, 'audio.wav') : null;
let loud = null;
if (sound) {
  fs.writeFileSync(path.join(dir, 'audio.json'), JSON.stringify({duration: n / M.fps, start: first / M.fps, total: M.total / M.fps, lufs: P.lufs, tp: P.tp, tracks: tracks.map((t) => ({...t, src: [t.src, path.join(R, t.src), path.join(T, 'public', t.src)].find((q) => fs.existsSync(q)) ?? t.src}))}));
  loud = JSON.parse(run('python3', [path.join(R, 'tools/gev2/audio_finish.py'), path.join(dir, 'audio.json'), sound]).stdout.trim().split('\n').at(-1));
}
const vf = P.prores !== undefined ? ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'prores_ks', '-profile:v', String(P.prores), '-pix_fmt', 'yuv422p10le', '-vendor', 'apl0']
  : ['-vf', `scale=${ext === 'jpg' ? 'in_range=full:in_color_matrix=bt601:' : ''}out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p`, '-c:v', 'libx264', '-preset', P.x264, '-crf', String(P.crf), '-maxrate', P.maxrate, '-bufsize', P.bufsize, '-profile:v', 'high', '-g', String(M.fps * 2), '-movflags', '+faststart'];
const au = sound ? ['-i', sound] : [], ac = sound ? (P.audio === 'pcm' ? ['-c:a', 'pcm_s24le'] : ['-c:a', 'aac', '-b:a', P.audio, '-ar', '48000']) : ['-an'];
fs.mkdirSync(path.dirname(path.resolve(out)), {recursive: true});
run('ffmpeg', ['-y', '-v', 'error', '-framerate', String(M.fps), '-start_number', String(first), '-i', path.join(dir, `f%05d.${ext}`), ...au, '-frames:v', String(n), ...vf, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', ...ac, out]);
const info = JSON.parse(run('ffprobe', ['-v', 'error', '-count_frames', '-show_entries', 'stream=codec_type,codec_name,width,height,nb_read_frames,pix_fmt,color_space:format=duration,size,bit_rate', '-of', 'json', out]).stdout), v = info.streams.find((s) => s.codec_type === 'video');
const report = {file: path.resolve(out), preset: pn, frames: n, encoded: Number(v.nb_read_frames), size: `${v.width}x${v.height}`, fps: M.fps, seconds: Number(info.format.duration), mbps: Number((info.format.bit_rate / 1e6).toFixed(2)), mb: Number((info.format.size / 1048576).toFixed(2)), color: v.color_space, lint: found, joins, joinsOk: !bad.length, audio: loud, segments: log, minutes: Number(((Date.now() - T0) / 60000).toFixed(1))};
if (report.encoded !== n) throw new Error(`encoded ${report.encoded} frames, expected ${n}`);
fs.writeFileSync(`${out}.report.json`, JSON.stringify(report, null, 1));
console.log(JSON.stringify(report));
if (bad.length) { console.error(`JOIN FAILED at frame ${bad.map((j) => `${j.frame} (${j.psnr} dB)`).join(', ')}: the parts were rendered from different versions of the edit; delete the older frames in ${dir} and start again`); process.exitCode = 5; }
