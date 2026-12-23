// E2A Graphics Engine V2: finished file from an edit (Gev2Edit JSON, docs/graphics-engine-v2/EDIT.md).
//   node scripts/gev2-export.mjs edit.json out.mp4 [--preset reel|tiktok|shorts|learn|square|draft|master] [--serve <bundle>] [--scale 1]
//        [--segment 45] [--range 0-89] [--tier PRODUCTION] [--frames <dir>]
// The piece is rendered in segments (one short hold of tools/gev2/lock.sh each) as single FRAMES and encoded once at the end: there is no
// join in the video stream. Every frame is a pure function of its number; the first frame of a segment repeats the last one of the segment
// before and both are compared (`joins` in the report). Start again after a stop: frames that exist are not rendered twice.
// Audio (optional, `audio` of the edit): stems are placed and faded, then ONE fixed gain to -14 LUFS and a true-peak limiter
// (tools/gev2/audio_finish.py on top of the repository's own loudness meter). No music or voice is ever generated here.
import {spawnSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url)), T = path.resolve(here, '..'), R = path.resolve(T, '..');
const argv = process.argv.slice(2), opt = (n, d) => { const i = argv.indexOf(`--${n}`); return i < 0 ? d : argv[i + 1]; };
const name = (f, ext) => `f${String(f).padStart(5, '0')}.${ext}`;

if (argv[0] === '--worker') {
  // one segment, inside the lock
  const J = JSON.parse(fs.readFileSync(argv[1], 'utf8')), {openBrowser, renderFrames, selectComposition} = await import('@remotion/renderer');
  const HS = process.env.GEV2_BROWSER ?? '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell', chromiumOptions = {gl: process.env.GEV2_GL ?? 'swangle'};
  const browser = await openBrowser('chrome', {browserExecutable: HS, chromiumOptions});
  const common = {serveUrl: J.serveUrl, inputProps: J.props, puppeteerInstance: browser, browserExecutable: HS, chromiumOptions, timeoutInMilliseconds: 280000, logLevel: 'error'};
  const composition = await selectComposition({id: 'Gev2Edit', ...common}), last = Math.min(J.to, composition.durationInFrames - 1), t0 = Date.now();
  fs.writeFileSync(path.join(J.dir, 'meta.json'), JSON.stringify({total: composition.durationInFrames, fps: composition.fps, width: composition.width, height: composition.height}));
  let n = 0;
  if (J.from <= last) await renderFrames({composition, outputDir: null, imageFormat: J.frames, ...(J.frames === 'jpeg' ? {jpegQuality: 96} : {}), concurrency: 1, scale: J.scale, frameRange: [J.from, last], onStart: () => {}, onFrameUpdate: () => {},
    onFrameBuffer: (b, f) => { n++; const o = path.join(J.dir, f === J.repeat ? `join${name(f, J.ext)}` : name(f, J.ext)); fs.writeFileSync(`${o}.tmp`, b); fs.renameSync(`${o}.tmp`, o); },
    onBrowserLog: (l) => { if (l.type === 'error') console.log('[browser]', l.text.slice(0, 500)); }, ...common});
  await browser.close({silent: true});
  console.log(`frames ${J.from}-${last}: ${((Date.now() - t0) / 1000 / Math.max(1, n)).toFixed(2)} s/frame`);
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
const job = path.join(dir, 'job.json');
const worker = (from, to, repeat) => { fs.writeFileSync(job, JSON.stringify({serveUrl, props, dir, from, to, repeat, scale, frames: P.frames, ext})); const r = run(path.join(R, 'tools/gev2/lock.sh'), ['node', 'scripts/gev2-export.mjs', '--worker', job], {cwd: T}); const l = r.stdout.trim(); log.push(l.split('\n').at(-1)); console.log(l); };
let a = range ? range[0] : 0, end = range ? range[1] : 1e9;
const first = a, have = (f) => fs.existsSync(path.join(dir, name(f, ext))), meta = () => JSON.parse(fs.readFileSync(path.join(dir, 'meta.json'), 'utf8'));
if (fs.existsSync(path.join(dir, 'meta.json'))) end = Math.min(end, meta().total - 1);
for (; a <= end; ) {
  if (have(a)) { a++; continue; }
  let b = Math.min(end, a + seg - 1);
  while (b > a && have(b)) b--;
  worker(a > first ? a - 1 : a, b, a > first ? a - 1 : -1);
  end = Math.min(end, meta().total - 1);
  a = b + 1;
}
const M = meta(), n = end - first + 1, missing = Array.from({length: n}, (_, i) => first + i).filter((f) => !have(f));
if (missing.length) throw new Error(`frames missing: ${missing.slice(0, 10).join(', ')}`);
// the repeated frame of every join must be the same picture
const joins = fs.readdirSync(dir).filter((f) => f.startsWith('joinf') && f.endsWith(ext)).map((f) => { const r = spawnSync('ffmpeg', ['-hide_banner', '-i', path.join(dir, f), '-i', path.join(dir, f.slice(4)), '-lavfi', 'psnr', '-f', 'null', '-'], {encoding: 'utf8'}); const p = /average:(\S+)/.exec(r.stderr)?.[1] ?? '?'; return {frame: Number(f.slice(5, 10)), psnr: p === 'inf' ? 'identical' : Number(p)}; });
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
run('ffmpeg', ['-y', '-v', 'error', '-framerate', String(M.fps), '-start_number', String(first), '-i', path.join(dir, `f%05d.${ext}`), ...au, '-frames:v', String(n), ...vf, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', ...ac, ...(sound ? ['-shortest'] : []), out]);
const info = JSON.parse(run('ffprobe', ['-v', 'error', '-count_frames', '-show_entries', 'stream=codec_type,codec_name,width,height,nb_read_frames,pix_fmt,color_space:format=duration,size,bit_rate', '-of', 'json', out]).stdout), v = info.streams.find((s) => s.codec_type === 'video');
const report = {file: path.resolve(out), preset: pn, frames: n, encoded: Number(v.nb_read_frames), size: `${v.width}x${v.height}`, fps: M.fps, seconds: Number(info.format.duration), mbps: Number((info.format.bit_rate / 1e6).toFixed(2)), mb: Number((info.format.size / 1048576).toFixed(2)), color: v.color_space, joins, audio: loud, segments: log, minutes: Number(((Date.now() - T0) / 60000).toFixed(1))};
if (report.encoded !== n) throw new Error(`encoded ${report.encoded} frames, expected ${n}`);
fs.writeFileSync(`${out}.report.json`, JSON.stringify(report, null, 1));
console.log(JSON.stringify(report));
