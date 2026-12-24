// E2A Graphics Engine V2, tactical effects from the command line (run from template/):
//   R="node --experimental-strip-types --no-warnings scripts/gev2-vfx.mts"
//   $R list [--md]                             the effects and what they explain (--md: the table of docs/graphics-engine-v2/VFX.md)
//   $R direct <play> <out.json> [--lesson "..."] [--from 1.2] [--to 6] [--beats id,id] [--ideas 3] [--no-freeze] [--words 0]    the director's choice as a Gev2Spec
//   $R atlas  <play> <out.json> [--names a,b] [--words 0]    one frame per effect that the events of this play can drive
//   $R check  [play ...] [--anims /tmp/gev2/anim]            the ring anchor measured on the finished bodies: distance to the planted feet, jitter
//   $R book   <out.json> [--names a,b]                       one frame of EVERY effect, each in the play where its event is clearest
// Common: [--style signature (book: several, a,b)] [--tier DEVELOPMENT] [--cam '<camera keys>'] [--spec '<json merged into the spec>'] [--dist --pitch --yaw]
// Render: scripts/gev2-clip.mjs out.json <dir or mp4>. Atlas and book use 4 s slots at 10 fps: one browser, --every 40 --range 26-<last> (printed).
import fs from 'node:fs';
import {calmFor, effect, EFFECTS, join, own} from '../src/gev2/vfx/catalogue.ts';
import type {Items} from '../src/gev2/vfx/catalogue.ts';
import {direct} from '../src/gev2/vfx/director.ts';
import {groundAt} from '../src/gev2/vfx/geom.ts';

const argv = process.argv.slice(2), cmd = argv[0], [id, out] = cmd === 'book' ? ['', argv[1]] : [argv[1], argv[2]];
const opt = (n: string, d?: string) => { const i = argv.indexOf(`--${n}`); return i < 0 ? d : argv[i + 1]; };
const read = (f: string) => JSON.parse(fs.readFileSync(f, 'utf8'));
const load = (p: string) => ({play: read(`tactical/plays/${p}.json`), intel: read(`tactical/plays/${p}.intel.json`)});
const styles = opt('style', 'signature')!.split(',');
const base = (p: string, play: any, style = styles[0]) => ({anim: `gev2/anim/${p}.anim.json`, play, style, tier: opt('tier', 'DEVELOPMENT'), cast: 'a4', ...(opt('cam') ? {camera: JSON.parse(opt('cam')!)} : {}), ...(opt('spec') ? JSON.parse(opt('spec')!) : {})});
const where = (play: any) => (p: string, t: number) => { const k = play.tracks[p] as number[][], q = k.filter((v) => v[0] <= t).pop() ?? k[0]; return [q[1], q[2]]; };

/** orbit camera of a 9:16 picture (lens 42 degrees) from which all points of the floor are in the picture, m metres from its edge */
const fit = (P: number[][], yaw: number, pitch = 57, lo = 10.5, hi = 24, m = 1) => {
  const r = (yaw * Math.PI) / 180, s = Math.sin((pitch * Math.PI) / 180), U = P.map((q) => -Math.cos(r) * q[0] - Math.sin(r) * q[1]), W = P.map((q) => -Math.sin(r) * q[0] + Math.cos(r) * q[1]);
  const mid = (v: number[]) => (Math.min(...v) + Math.max(...v)) / 2, u = mid(U), w = mid(W) - 0.25;
  const dist = Math.min(hi, Math.max(lo, ...U.map((x, i) => (Math.abs(x - u) + m) / 0.214 + (W[i] - w) * s), ...W.map((x) => (Math.abs(x - w) * Math.cos((pitch * Math.PI) / 180) + 2) / 0.3 + (x - w) * s)));
  return {target: [-Math.cos(r) * u - Math.sin(r) * w, -Math.sin(r) * u + Math.cos(r) * w, 1.0].map((x) => Math.round(x * 100) / 100), dist: Math.round(dist * 10) / 10};
};
/** seconds the graphic is old when the frame is taken */
const AGE: Record<string, number> = {screenImpact: 0.34, decisionTree: 2.75, breakdownChain: 2.5, playerRing: 1.1, ballTrail: 1, shotArc: 1};
/** metres around the points that have to be in the picture (default 1): words that stand beside them, the far man of a pass */
const WIDE: Record<string, number> = {breakdownChain: 2.2, passWindow: 1.6, decisionTree: 1.6};
/** play where the event behind an effect is clearest */
const HOME: Record<string, string> = {weakSide: 'gev2-hammer', emptyCorner: 'gev2-hammer', closeoutDistance: 'gev2-hammer', superiority: 'gev2-zone23', breakdownChain: 'gev2-hammer', rotationChain: 'gev2-rotation', chase: 'gev2-rotation', room: 'gev2-rotation', openShooter: 'gev2-rotation', passWindow: 'gev2-hammer', route: 'gev2-hammer', shotArc: 'gev2-hammer'};

const atlas = (p: string, names?: string[], style = styles[0]) => {
  const {play, intel} = load(p), at = where(play), marks = play.marks as Record<string, number>, first = play.ball.find((b: any) => b.type === 'pass'), shot = play.ball.find((b: any) => b.type === 'shot' || b.type === 'layup');
  const best = (n: string) => { const E = effect(n); return intel.events.filter((e: any) => E.from.includes(e.type) && (n !== 'passWindow' || e.actual)).sort((a: any, b: any) => E.from.indexOf(a.type) - E.from.indexOf(b.type) || b.score - a.score)[0]; };
  // no mismatch event in the play: the longest moment when a guard has a big in front of him (nearest defender, closer than 2.4 m)
  const sizes = () => {
    let b: any = null;
    for (const small of [['O1', 'O2'], ['O5']]) {
      for (const o of small) {
        let s: any = null;
        for (let t = 0; t < play.duration; t += 0.05) {
          const q = at(o, t), [d, x] = Object.keys(play.tracks).filter((k) => k[0] === 'X').map((k) => { const v = at(k, t); return [Math.hypot(v[0] - q[0], v[1] - q[1]), k] as [number, string]; }).sort((u, v) => u[0] - v[0])[0], n = Number(x[1]), ok = d < 2.4 && (o === 'O5' ? n <= 2 : n >= 4);
          if (!ok || s?.x !== x) s = ok ? {x, t0: t} : null;
          if (s && t - s.t0 > 0.25 && (!b || t - s.t0 > b.t1 - b.t0)) b = own([o, x], s.t0, t);
        }
      }
      if (b) break;
    }
    return b;
  };
  const roll = (Object.entries(marks).find(([k]) => k === 'roll.start') ?? ['', 1])[1], hero = opt('hero') ?? (marks['drift.start'] ? 'O2' : 'O5'), cut = marks['drift.start'] ? marks['drift.start'] + 0.15 : roll;
  const hand: Record<string, () => any> = {playerRing: () => own(['O1'], 0.6, 1.6, {state: 'handler'}), spot: () => own(['O1', 'O5'], 2.0, 3), route: () => own([hero], cut, cut + 1.4), ghostRoute: () => own([hero], cut, cut + 1.7), spacingGrid: () => own(['O1', 'O2', 'O3', 'O4', 'O5'], 0.4, 1.4),
    shotArc: () => own([], 0, 9), ballTrail: () => (first ? own([], 0, 9) : null), rotationChain: () => best('rotationChain') ?? own(['X3'], 0, 9), mismatch: () => best('mismatch') ?? sizes()};
  const when: Record<string, (e: any) => number> = {route: (e) => e.t1 - 0.35, shotArc: () => shot.t1 - 0.12, ballTrail: () => (first.t0 + first.t1) / 2 + 0.1, screenImpact: (e) => e.t0 + 0.3, helpCommit: (e) => Math.min(e.t1, e.t0 + 0.6), closeoutDistance: (e) => e.t0 + 0.35, chase: (e) => e.t0 + 0.35, passWindow: (e) => (e.t0 + e.t1) / 2, laneReveal: (e) => e.t0 + 0.3,
    advantagePulse: (e) => e.t0 + 0.35, superiority: (e) => e.t0 + 0.1, weakSide: (e) => e.t0 + 0.1, rotationChain: (e) => (e.type === 'rotation' ? e.t1 : 4), breakdownChain: () => shot.t0 + 0.2, mismatch: (e) => (e.t0 + e.t1) / 2};
  const want = names ?? EFFECTS.map((e) => e.name), L = want.map((n) => ({n, e: (hand[n] ?? (() => best(n)))()})).filter((q) => q.e).map((q) => ({...q, t: when[q.n]?.(q.e) ?? q.e.t0 + 0.1})).sort((a, b) => a.t - b.t);
  const time: number[][] = [], camera: any[] = [];
  const S = L.map((q, i) => {
    const s = i * 4 + 2.6, clip: [number, number] = [s - (AGE[q.n] ?? 1.3), i * 4 + 3.9], E = effect(q.n), o = {clip, play, intel, frozen: true, words: opt('words') !== '0'}, g = E.build(q.e, o), calm = calmFor(E, q.e, o);
    time.push([i * 4, q.t], [i * 4 + 3.9, q.t]);
    // same angle, height and lens for all; the camera only goes where the idea is, as near as it fits
    const lit = (E.light?.(q.e, o) ?? []).flatMap((v) => (v.length > 3 ? [v.slice(0, 2), v.slice(2, 4)] : [v.slice(0, 2)])), P: number[][] = [...(q.n === 'shotArc' ? [at(shot.player, q.t), [0, 1.6]] : q.n === 'ballTrail' ? [at(first.from, q.t), at(first.to, q.t)] : E.cast(q.e).filter(Boolean).map((k) => at(k, q.t))), ...lit, ...(g.labels ?? []).filter((l) => Array.isArray(l.on)).map((l) => l.on as number[])];
    const yaw = Number(opt('yaw', '14')), pitch = Number(opt('pitch', '56'));
    camera.push({at: i * 4, ease: 'hold', rig: {type: 'orbit', ...fit(P.length ? P : [at('O1', q.t)], yaw, pitch, Number(opt('dist', '10.5')), q.n === 'spacingGrid' ? 28 : 23, WIDE[q.n]), pitch, yaw, fov: 42}});
    return join(g, {calm});
  });
  const items: Items = join(...S), names2 = L.map((q) => q.n);
  return {names: names2, missing: want.filter((n) => !names2.includes(n)), spec: {...base(p, play, style), ...(opt('cam') ? {} : {camera}), ...items, duration: L.length * 4, time}};
};

if (cmd === 'list' && argv.includes('--md')) { console.log('| effect | explains | when to use it | event | parameters | colour | draw-on / shortest life |\n|---|---|---|---|---|---|---|'); for (const e of EFFECTS) console.log(`| \`${e.name}\` | ${e.purpose} | ${e.when}${e.frozen ? ' (frozen)' : ''} | ${e.from.map((x) => `\`${x}\``).join(', ') || 'by hand'} | ${e.params} | ${e.role} | ${e.draw} / ${e.min} s |`); }
else if (cmd === 'list') for (const e of EFFECTS) console.log(`${e.name.padEnd(17)} ${e.role.padEnd(8)} ${e.purpose}`);
else if (cmd === 'atlas') {
  const a = atlas(id, opt('names')?.split(','));
  fs.writeFileSync(out, JSON.stringify({...a.spec, fps: 10}));
  console.log(JSON.stringify({names: a.names, every: 40, range: `26-${a.names.length * 40 - 1}`, missing: a.missing}));
} else if (cmd === 'book') {
  const want = opt('names')?.split(',') ?? EFFECTS.map((e) => e.name), by: Record<string, string[]> = {};
  for (const n of want) (by[HOME[n] ?? 'gev2-spain'] ??= []).push(n);
  const A = styles.flatMap((st) => Object.entries(by).map(([p, n]) => atlas(p, n, st))), names = A.flatMap((a) => (styles.length > 1 ? a.names.map((n) => `${n} · ${a.spec.style}`) : a.names));
  fs.writeFileSync(out, JSON.stringify({fps: 10, tier: opt('tier', 'DEVELOPMENT'), shots: A.map((a) => a.spec)}));
  console.log(JSON.stringify({names, every: 40, range: `26-${names.length * 40 - 1}`, missing: want.filter((n) => !names.some((q) => q.split(' ')[0] === n))}));
} else if (cmd === 'check') {
  const ids = argv.slice(1).filter((a, i, l) => !a.startsWith('--') && !(l[i - 1] ?? '').startsWith('--')), f32 = (q: string) => { const b = Buffer.from(q, 'base64'); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); };
  const pc = (v: number[], u: number) => v.sort((a, b) => a - b)[Math.floor(u * (v.length - 1))], cm = (x: number) => `${(x * 100).toFixed(1)} cm`;
  for (const p of ids.length ? ids : ['gev2-spain', 'gev2-hammer', 'gev2-zone23', 'gev2-iso', 'gev2-rotation']) {
    const d = read(`${opt('anims', '/tmp/gev2/anim')}/${p}.anim.json`), anim = {...d, players: Object.fromEntries(Object.entries(d.players as Record<string, any>).map(([k, q]) => [k, {...q, hips: f32(q.hips), feet: f32(q.feet)}]))} as any, off: number[] = [], ja: number[] = [], jh: number[] = [];
    for (const [k, q] of Object.entries(anim.players as Record<string, any>)) {
      const N = d.n as number, A = Array.from({length: N}, (_, i) => groundAt(anim, k, i / d.fps)), H = Array.from({length: N}, (_, i) => [q.hips[i * 3], q.hips[i * 3 + 1]]), two = (i: number) => q.feet[i * 8 + 3] > 0.5 && q.feet[i * 8 + 7] > 0.5, F = Array.from({length: N}, (_, i) => [(q.feet[i * 8] + q.feet[i * 8 + 4]) / 2, (q.feet[i * 8 + 1] + q.feet[i * 8 + 5]) / 2]);
      const acc = (P: number[][], i: number) => Math.hypot(P[i + 1][0] - 2 * P[i][0] + P[i - 1][0], P[i + 1][1] - 2 * P[i][1] + P[i - 1][1]) * d.fps * d.fps;
      for (let i = 1; i < N - 1; i++) { if (two(i)) off.push(Math.hypot(A[i][0] - F[i][0], A[i][1] - F[i][1])); ja.push(acc(A, i)); jh.push(acc(H, i)); }
    }
    console.log(`${p.padEnd(14)} ring to the middle of the planted feet: median ${cm(pc(off, 0.5))}, 95 % ${cm(pc(off, 0.95))} (${off.length} frames) | acceleration, 95 %: ring ${pc(ja, 0.95).toFixed(1)}, hips ${pc(jh, 0.95).toFixed(1)} m/s2`);
  }
} else if (cmd === 'direct') {
  const {play, intel} = load(id), pos = where(play), num = (n: string) => (opt(n) ? Number(opt(n)) : undefined);
  const d = direct(play, intel, {lesson: opt('lesson'), from: num('from'), to: num('to'), ideas: num('ideas'), beats: opt('beats')?.split(','), words: opt('words') !== '0', freeze: !argv.includes('--no-freeze'), max: 2}), cam: any[] = [];
  // camera: the framing solver of cam/ follows beats[].see (needs node --import ../tools/lab/ball/json_hook.mjs); without it a simple one for proofs:
  // still while an idea is shown, moves between them; the side is the one from which everybody
  // of the idea fits with the shortest distance, basket up (yaw within 28 degrees), not far from the side before
  let yaw = 8;
  d.beats.forEach((b, i) => {
    const P = b.see.players.flatMap((p) => [b.t[0], (b.t[0] + b.t[1]) / 2].map((t) => pos(p, t))).concat(b.see.rim ? [[0, 1.6]] : []);
    // a decision may look across the floor: the options lie from corner to corner, 9:16 is narrow
    const wide = b.kind === 'decision' ? 44 : 28;
    let best = 1e9, y = yaw;
    for (let k = -wide; k <= wide; k += 4) { const c = fit(P, k, 57, 11, 60).dist + 0.05 * Math.abs(k - yaw); if (c < best) { best = c; y = k; } }
    const {target, dist} = fit(P, y, 57, 11, b.kind === 'decision' ? 25 : 21);
    yaw = y;
    cam.push({at: b.clip[0] + (i ? 0.3 : 0), ease: 'inOut', rig: {type: 'orbit', target, dist, pitch: 57, yaw, fov: 42}}, {at: b.clip[1] - 0.25, ease: 'linear', rig: {type: 'orbit', target, dist: dist * (b.kind === 'decision' ? 0.98 : 0.95), pitch: 57.5, yaw: yaw + 1.5, fov: 42}});
  });
  const solver = '../src/gev2/cam/index.ts', see = (t: number) => (d.beats.find((b) => t + 0.1 < b.t[1]) ?? d.beats[d.beats.length - 1]).see;
  const path = await import(solver).then((C) => C.frameFor(C.stageOf(play, C.parseLite(read(`${opt('anims', '/tmp/gev2/anim')}/${id}.anim.json`)), intel), {need: (t: number) => ({ids: see(t).players, rim: see(t).rim, ball: true}), time: d.time, seconds: d.duration,
    yaw: [-44, 44], pitch: [54, 58], fov: 42, goal: 0.15, min: 0.09, roam: 8, calm: 1.1, safe: {l: 0.1, r: 0.1}}).keys).catch((e) => { console.error(`simple camera, cam/ not used: ${String(e.message).split('\n')[0].slice(0, 120)}`); return cam; });
  fs.writeFileSync(out, JSON.stringify({...base(id, play), ...(opt('cam') ? {} : {camera: path}), fps: 30, ...d}));
  console.log(JSON.stringify({duration: d.duration, time: d.time, beats: d.beats}, null, 1));
} else throw new Error('commands: list, direct, atlas, book, check');
