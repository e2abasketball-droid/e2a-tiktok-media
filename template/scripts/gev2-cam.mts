// E2A Graphics Engine V2: cameras from the command line (src/gev2/cam). Run from template/:
//   node --experimental-strip-types --no-warnings --import ../tools/lab/ball/json_hook.mjs scripts/gev2-cam.mts <command> ...
//     presets                                       names and purpose of all presets and moves
//     preset <play id> <preset> <out.json> ['{"seconds":4,"time":[[0,1],[4,5]]}']      one shot with that camera; preset "best" = the tactical view in which this play is read best (V2.1)
//     auto <play id> <out.json> [--style signature|cinematic|tactical] [--seconds 24]     shot list of a reel
//     check <spec.json | edit.json> [--json report.json]    camera validator, exit code 1 when something FAILs (a PASS is not an approval)
//     continuity <edit.json> [--json out.json] [--blur]     V2.1: what the cuts and the pictures can lie about (time back, side of the court, stacked bodies, hidden basket, flat distance, free man too late, whip); exit code 1 on a FAIL
//     fill <plan.json> <edit.json>                  an edit whose shots name a preset and effects of events instead of camera keys: solves all of them (docs CAMERA.md "Fill")
//                                                   V2.1: "preset": "best" = the tactical view in which this play is read best; "cameras": [{"preset": .., "params": ..}, ..] instead of "preset" = the first one without a fault, else the one with the fewest
//     balance [play ids] [--style signature,tactical]   where the action sits in the frame (automatic direction and one long tactical shot per play)
//     sample <spec.json> <out.json> [frames=12]     the same frames as ONE quick spec: scripts/gev2-clip.mjs out.json folder/ renders the contact sheet of an edit
//     geo <spec.json | edit.json> <out.json>        per frame: ball, bodies, floor words on the screen, movement; when overlays are on (for tools/gev2/qc)
//     previs <spec.json> <out.jpg> [frames=12] [columns=6]  contact sheet with simple figures in a second, no render (safe area drawn)
//     previs <spec.json> <out.mp4>                 the piece as a moving clip with simple figures, words and its finished sound, exact length, no render lock needed
// Baked bodies: $GEV2_ANIM or /tmp/gev2/anim/<play>.anim.json.
import fs from 'node:fs';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import * as cam from '../src/gev2/cam/index.ts';

const [cmd, ...a] = process.argv.slice(2), opt = (n: string, d?: string) => { const i = a.indexOf(`--${n}`); return i < 0 ? d : a[i + 1]; };
const ANIM = process.env.GEV2_ANIM ?? '/tmp/gev2/anim', here = path.resolve(import.meta.dirname, '..');
const read = (f: string) => JSON.parse(fs.readFileSync(f, 'utf8'));
const stages = new Map<string, cam.Stage>();
/** play, bodies and events of a play id (or of the files named in a spec) */
export const stage = (id: string, anim?: string, play?: any): cam.Stage => {
  const key = `${id}|${anim ?? ''}`;
  if (!stages.has(key)) {
    const pf = `${here}/tactical/plays/${id}.json`, inf = `${here}/tactical/plays/${id}.intel.json`;
    const af = [anim, anim && `${here}/public/${anim}`, anim && `${ANIM}/${path.basename(anim)}`, `${ANIM}/${id}.anim.json`].find((f) => f && fs.existsSync(f));
    if (!af) throw new Error(`no baked animation for ${id} (looked in ${ANIM})`);
    stages.set(key, cam.stageOf(play && typeof play === 'object' ? play : read(pf), cam.parseLite(read(af)), fs.existsSync(inf) ? read(inf) : undefined));
  }
  return stages.get(key)!;
};
const stageOfSpec = (s: any) => { const play = typeof s.play === 'string' ? read([s.play, `${here}/public/${s.play}`, `${here}/${s.play}`].find((f) => fs.existsSync(f))!) : s.play; const id = play?.id ?? path.basename(s.anim).replace(/\..*$/, ''); return stage(id, s.anim, play); };

if (cmd === 'presets') {
  for (const [k, v] of Object.entries(cam.PRESETS)) console.log(`${k.padEnd(16)} ${v.about}`);
  console.log('\nmoves: ' + Object.keys(cam.MOVES).join(', '));
} else if (cmd === 'preset') {
  const [id, name0, out, p] = a, s = stage(id), P = p ? JSON.parse(p) : {};
  const seconds = P.seconds ?? 4, time = P.time ?? [[0, P.from ?? 0.2], [seconds, (P.from ?? 0.2) + seconds]];
  const best = name0 === 'best' ? cam.bestTactical(s, {...P, seconds, time}) : null, name = best?.name ?? name0;
  const m = best ?? cam.make(name as cam.PresetName, s, {...P, seconds, time}), camera = m.keys;
  fs.writeFileSync(out, JSON.stringify({anim: `gev2/anim/${id}.anim.json`, play: s.play, style: 'signature', tier: 'DEVELOPMENT', fps: 30, duration: seconds, time, camera, cam: {role: cam.PRESETS[name as cam.PresetName].role, preset: name, essential: cam.essentialOf(m.framing, (c) => cam.timeAt(time, c))}}));
  const f = m.framing;
  console.log(`${name}: yaw ${f.yaw.map((x) => x.toFixed(0)).join('..')} pitch ${f.pitch[0].toFixed(0)} fov ${f.fov} | players ${(100 * f.mean).toFixed(0)} % (smallest ${(100 * f.smallest).toFixed(0)}) hidden ${(100 * f.hidden).toFixed(0)} % ball hidden ${(100 * f.ballHidden).toFixed(0)} % | look-ahead ${f.calm} s, ${f.accel.toFixed(1)} h/s2 | ${f.tried} cameras tried -> ${out}`);
  if (m.hint) console.log(`  ${m.hint}`);
} else if (cmd === 'auto') {
  const [id, out] = a, s = stage(id);
  const r = cam.autoShots(s.play, s.intel!, {anim: s.anim, style: (opt('style', 'signature') as cam.DirectorStyle), seconds: Number(opt('seconds', '22'))});
  fs.writeFileSync(out, JSON.stringify({fps: 30, shots: r.shots}));
  for (const l of r.log) console.log(l);
} else if (cmd === 'check') {
  const spec = read(a[0]), shots = spec.shots ?? [spec.spec ?? spec], rep = cam.checkShots(shots.map((s: any) => ({spec: s, stage: stageOfSpec(s)})), {fps: spec.fps, cuts: spec.cuts, cues: (spec.layers ?? []).filter((q: any) => q.type === 'subtitles').flatMap((q: any) => q.args?.cues ?? [])});
  if (opt('json')) fs.writeFileSync(opt('json')!, JSON.stringify(rep, null, 1));
  console.log(cam.reportText(rep));
  process.exitCode = rep.verdict === 'FAIL' ? 1 : 0;
} else if (cmd === 'continuity') {
  const spec = read(a[0]), shots = spec.shots ?? [spec.spec ?? spec];
  // a shot without a play of its own (still, closing card, bodies that are not here) is passed over, and said so
  const L = shots.map((s: any, i: number) => { if (s.still) return null; try { return {spec: s, stage: stageOfSpec(s)}; } catch (e) { console.log(`shot ${i + 1} not judged: ${String((e as Error).message).slice(0, 120)}`); return null; } });
  const lies = cam.checkContinuity(L, {fps: spec.fps, cuts: spec.cuts, words: cam.wordsOf(spec), blur: a.includes('--blur')});
  if (opt('json')) fs.writeFileSync(opt('json')!, JSON.stringify(lies, null, 1));
  for (const x of lies) console.log(`${x.level} ${x.code} shot ${x.shot} at ${x.clip.toFixed(2)} s (play ${x.play.toFixed(2)}): ${x.text}`);
  const fails = lies.filter((x) => x.level === 'FAIL').length;
  console.log(`continuity: ${fails} FAIL, ${lies.length - fails} WARN in ${L.filter(Boolean).length} of ${shots.length} shots`);
  process.exitCode = fails ? 1 : 0;
} else if (cmd === 'fill') {
  // plan = edit JSON; a shot may say {"preset": "elevated", "params": {"goal": 0.2}, "vfx": [{"effect": "screenImpact", "event": "screen_impact-1", "clip": [0.9, 2]}]}. Everything else is passed on.
  const V = await import('../src/gev2/vfx/catalogue.ts'), E = read(a[0]), fps = E.fps ?? 30;
  let after: any;
  const before: any[] = [], cues = (E.layers ?? []).filter((q: any) => q.type === 'subtitles').flatMap((q: any) => q.args?.cues ?? []);
  E.shots = E.shots.map((q: any, i: number) => {
    const {preset, params = {}, vfx = [], cameras, ...s} = q;
    if (s.still) { after = undefined; before.push(null); return s; }
    const st = stageOfSpec(s), time = s.time ?? [[0, 0], [s.duration, s.duration]], out = {...s, play: st.play, intel: st.intel, time, fps};
    const solve = (preset: string, params: any) => {
      const {after: back, allow, ...P} = params, p = {seconds: s.duration, time, fps, ...(back === false || !after ? {} : {after: {...after, ...(back ?? {})}}), ...P};
      const best = preset === 'best' ? cam.bestTactical(st, p) : null, name = best?.name ?? preset, m = best ?? cam.make(name as cam.PresetName, st, p), f = m.framing, o = {...out};
      o.camera = m.keys;
      o.cam = {role: cam.PRESETS[name as cam.PresetName].role, preset: name, essential: cam.essentialOf(f, (c) => cam.timeAt(time, c)), ...(s.cam ?? {}), ...(allow ? {allow} : {})};
      const last = cam.fromCam(cam.camOf({spec: o, stage: st} as any, s.duration - 1 / fps));
      return {o, mean: f.mean, after: {yaw: last.yaw, pitch: last.pitch, size: f.ends[1]}, log: `${String(i).padEnd(2)} ${(s.cam?.beat ?? '').padEnd(8)} ${name.padEnd(15)} ${s.duration.toFixed(2)} s  play ${time[0][1].toFixed(2)}-${time[time.length - 1][1].toFixed(2)}  yaw ${f.yaw.map((x) => x.toFixed(0)).join('..')} pitch ${f.pitch.map((x) => x.toFixed(0)).join('..')} fov ${f.fov}  players ${(100 * f.mean).toFixed(0)} % (smallest ${(100 * f.smallest).toFixed(0)}), hidden ${(100 * f.hidden).toFixed(0)} %`};
    };
    if (cameras) {
      // every camera is judged on the piece as it is so far (validator and continuity judge); the order of the list decides between equals
      const tried = [];
      for (const c of cameras) {
        const r = solve(c.preset, c.params ?? {}), L = [...before, {spec: r.o, stage: st}];
        const bad = [...cam.checkShots(L, {fps, cuts: E.cuts, cues}).findings, ...cam.checkContinuity(L, {fps, cuts: E.cuts, words: cam.wordsOf(E)})].filter((f) => f.shot === i + 1), fails = bad.filter((f) => f.level === 'FAIL');
        tried.push({...r, n: 100 * fails.length + bad.length - fails.length + 25 * Math.max(0, 0.2 - r.mean)});       // four percent of the height are worth a warning
        console.log(`   ${c.preset}: ${fails.length} FAIL, ${bad.length - fails.length} WARN${bad.length ? ` (${[...new Set(bad.map((f) => f.code))].join(', ')})` : ''}`);
        if (!bad.length) break;
      }
      const r = tried.reduce((a, b) => (b.n < a.n ? b : a));
      Object.assign(out, r.o); after = r.after; console.log(`${r.log}, ${Math.floor(r.n / 100)} FAIL`);
    } else if (preset) { const r = solve(preset, params); Object.assign(out, r.o); after = r.after; console.log(r.log); }
    before.push({spec: out, stage: st});
    // effects by the id of their event (or by hand with players and play seconds): words, dimming and geometry come from the catalogue
    const items = V.join(...vfx.map((v: any) => {
      const e0 = v.event ? st.intel!.events.find((x) => x.id === v.event) : undefined, e = v.event ? e0 && {...e0, geometry: {...e0.geometry, ...(v.geometry ?? {})}} : V.own(v.players ?? [], v.t?.[0] ?? 0, v.t?.[1] ?? 99, v.geometry ?? {});
      if (!e) throw new Error(`no event "${v.event}" in ${st.play.id}`);
      const F = V.effect(v.effect), o = {clip: v.clip as [number, number], play: st.play, intel: st.intel!, words: v.words !== false, frozen: v.frozen}, b = V.join(F.build(e, o), {calm: v.calm === false ? [] : V.calmFor(F, e, o, v.calm)}), beat = v.beat ?? `${i}-${v.effect}`;
      if (v.args) for (const x of [...b.floor, ...b.fx]) if (!v.on || v.on.includes((x as any).painter ?? (x as any).fx)) (x as any).args = {...(x as any).args, ...v.args};
      for (const x of [...b.floor, ...b.fx]) (x as any).args = {...(x as any).args, ...v.set?.[(x as any).painter ?? (x as any).fx]};     // the same, by the name of the painter
      if (v.light) for (const x of b.calm) x.players = [...new Set([...(x.players ?? []), ...v.light])];     // more players who stay lit while the rest calms down
      if (v.label) b.labels = b.labels.map((x, k) => ({...x, ...(Array.isArray(v.label) ? v.label[k] ?? {} : v.label)}));
      for (const l of [b.floor, b.fx, b.labels, b.calm]) for (const x of l) (x as any).beat = beat;
      return b;
    }));
    for (const k of ['floor', 'fx', 'labels', 'calm'] as const) if (items[k].length) out[k] = [...(s[k] ?? []), ...items[k]];
    return out;
  });
  fs.writeFileSync(a[1], JSON.stringify(E));
} else if (cmd === 'balance') {
  // share of the frame below the lowest essential foot and height of the middle of the action, whole play in one `elevated` shot and every shot of the auto director
  const ids = a.filter((x, i) => !x.startsWith('--') && !(a[i - 1] ?? '').startsWith('--')), rows: number[][] = [], pct = (x: number) => `${(100 * x).toFixed(0)} %`.padStart(6);
  for (const id of ids.length ? ids : ['gev2-spain', 'gev2-hammer', 'gev2-zone23', 'gev2-iso', 'gev2-rotation']) {
    const s = stage(id), S = s.duration - 0.4, time: [number, number][] = [[0, 0.2], [S, 0.2 + S]], m = cam.make('elevated', s, {seconds: S, time}), whole = {camera: m.keys, duration: S, fps: 30, time, cam: {role: 'tactical', preset: 'elevated (whole)', essential: cam.essentialOf(m.framing, (c) => cam.timeAt(time, c))}} as any;
    const say = (name: string, shots: any[]) => { const r = cam.checkShots(shots.map((x) => ({spec: x, stage: s})), {fps: 30}); for (const q of r.shots) { const h = q.players.reduce((x, p) => x + p.height, 0) / Math.max(1, q.players.length); rows.push([['tactical', 'wide', 'intro'].includes(q.role) ? 1 : 0, q.below, q.centre, h]); console.log(`${id.padEnd(14)} ${name.padEnd(10)} ${(q.preset ?? q.role).padEnd(17)} action at ${pct(q.centre)}  below the feet ${pct(q.below)}  above the heads ${pct(q.above)}  players ${pct(h)}`); } console.log(`${id.padEnd(14)} ${name.padEnd(10)} ${r.verdict} ${r.findings.map((f) => `${f.level} ${f.code} ${f.shot}`).join(', ')}`); };
    say('one shot', [whole]);
    for (const style of opt('style', 'signature')!.split(',')) say(style, cam.autoShots(s.play, s.intel!, {anim: s.anim, style: style as cam.DirectorStyle, seconds: 22}).shots);
  }
  for (const [k, n] of [[1, 'tactical, wide, intro'], [0, 'action, hero, detail, replay']] as [number, string][]) { const L = rows.filter((r) => r[0] === k), av = (i: number) => L.reduce((x, r) => x + r[i], 0) / Math.max(1, L.length); console.log(`MEAN ${n.padEnd(30)} ${L.length} shots: action at ${pct(av(2))}, below the feet ${pct(av(1))}, players ${pct(av(3))}`); }
} else if (cmd === 'sample') {
  // one play, one world: time and camera jump from key to key, so n frames of a whole edit cost one short render
  const spec = read(a[0]), shots = spec.shots ?? [spec.spec ?? spec], n = Number(a[2] ?? 12), total = shots.reduce((q: number, s: any) => q + s.duration, 0), time: number[][] = [], camera: any[] = [], labels: string[] = [];
  let at = 0;
  for (const s of shots) {
    const st = stageOfSpec(s), m = shots.length === 1 ? n : Math.max(1, Math.round((n * s.duration) / total));
    for (let i = 0; i < m; i++) {
      const c = (m === 1 ? 0.5 : i / (m - 1)) * (s.duration - 1e-3), k = cam.camOf({spec: s, stage: st}, c), t = cam.timeAt(s.time, c), q = cam.fromCam(k);
      labels.push(`${s.cam?.preset ?? ''} ${(at + c).toFixed(1)}s (${t.toFixed(2)})`);
      time.push([labels.length - 1, t]); camera.push({at: labels.length - 1, ease: 'linear', rig: {type: 'orbit', ...q}});
    }
    at += s.duration;
  }
  const {cam: _c, focus: _f, ...first} = shots[0];
  void _c; void _f;
  fs.writeFileSync(a[1], JSON.stringify({...first, tier: 'DEVELOPMENT', fps: 1, duration: labels.length, time, camera, labels: undefined, frameNames: labels}));
  console.log(a[1], labels.length, 'frames');
} else if (cmd === 'geo') {
  const spec = read(a[0]), shots = spec.shots ?? [spec.spec ?? spec];
  fs.writeFileSync(a[1], JSON.stringify(cam.geometryOf(shots.map((s: any) => ({spec: s, stage: stageOfSpec(s)})), spec.fps ?? shots[0].fps ?? 30)));
} else if (cmd === 'previs') {
  const spec = read(a[0]), shots = spec.shots ?? [spec.spec ?? spec], n = Number(a[2] ?? 12), fps = spec.fps ?? shots[0].fps ?? 30, mp4 = a[1].endsWith('.mp4');
  const L = shots.map((s: any) => ({spec: s, stage: s.still ? null : stageOfSpec(s)})), at = opt('at');
  if (at) fs.writeFileSync(a[1], JSON.stringify(cam.figuresAt(L, at.split(',').map((q) => q.split(':').map(Number) as [number, number]))));
  else {
    const tmp = `/tmp/gev2-previs-${process.pid}.json`;
    // words, arcs and subtitles of an edit stand in the picture, at the seconds of the finished piece
    const {layout} = await import('../src/gev2/edit/timeline.ts'), long = Object.fromEntries([...fs.readFileSync(`${here}/src/gev2/edit/transitions.ts`, 'utf8').matchAll(/^  (\w+): \{frames: (\d+)/gm)].map((m) => [m[1], Number(m[2])]));
    const starts = layout(shots, spec.cuts ?? [], fps, long).slots.map((q) => q.from / fps), cues = (spec.layers ?? []).filter((q: any) => q.type === 'subtitles').flatMap((q: any) => q.args?.cues ?? []);
    fs.writeFileSync(tmp, JSON.stringify(cam.previs(L, n, mp4 ? fps : undefined, {starts, cues, line: (spec.layers ?? []).find((q: any) => q.type === 'closing')?.args?.line})));
    const r = spawnSync('python3', [path.resolve(here, '../tools/gev2/qc/previs.py'), tmp, a[1], mp4 ? String(fps) : a[3] ?? '6'], {encoding: 'utf8'});
    fs.rmSync(tmp);
    // a clip of an edit gets its finished sound (audio_finish.py: same mix as the export), so that cuts and hits can be judged in time
    if (mp4 && spec.audio?.length) {
      const root = path.resolve(here, '..'), wav = `/tmp/gev2-previs-${process.pid}.wav`, job = `${wav}.json`, total = layout(shots, spec.cuts ?? [], fps, long).total / fps, quiet = `${wav}.mp4`;
      fs.writeFileSync(job, JSON.stringify({duration: total, start: 0, total, lufs: -14, tp: -1, tracks: spec.audio.map((q: any) => ({...q, src: [q.src, path.join(root, q.src), path.join(here, 'public', q.src)].find((f: string) => fs.existsSync(f)) ?? q.src}))}));
      const s1 = spawnSync('python3', [path.join(root, 'tools/gev2/audio_finish.py'), job, wav], {encoding: 'utf8'});
      fs.renameSync(a[1], quiet);
      const s2 = spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', quiet, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', a[1]], {encoding: 'utf8'});
      if (s1.status || s2.status) { fs.copyFileSync(quiet, a[1]); console.log('no sound:', s1.stderr, s2.stderr); } else console.log(s1.stdout.trim().split('\n').at(-1));
      for (const q of [wav, job, quiet]) fs.rmSync(q, {force: true});
    }
    console.log(r.stdout, r.stderr);
  }
} else console.log(fs.readFileSync(import.meta.filename, 'utf8').split('\n').slice(0, 12).map((l) => l.replace(/^\/\/ ?/, '')).join('\n'));
