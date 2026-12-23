// E2A Graphics Engine V2, cameras: VALIDATOR. Judges the camera of finished specs (whoever made them) on the drawn bodies: who is inside the picture,
// who is hidden, who is too small, the ball, the court references, the movement of the picture, impossible places, and every cut.
// A PASS means "no camera error found". It is not an approval of the video.
import type {Framing} from './frame.ts';
import {clutter, rimMatters, whoMatters} from './frame.ts';
import type {Cam3, V3} from './math.ts';
import {deg, dist, timeAt, viewOf} from './math.ts';
import type {ShotLite} from './previs.ts';
import {aspectOf, camOf} from './previs.ts';
import {cueAt, facesUnder, overOf} from './over.ts';
import type {Role} from './presets.ts';
import {badCut, crossesLine, obstacle, references, SAFE, viewAngle} from './rules.ts';
import type {Part, Stage} from './stage.ts';

/** written by presets and director into `spec.cam`; the renderer ignores it. `allow` marks exceptions on purpose: line, angle, flight, contact, speed, refs, size */
export type CamMeta = {role?: Role; preset?: string; why?: string; allow?: string[];
  /** who is essential, by play second (t0, t1); without it: ball holder, his defender or the receiver */
  essential?: {ids: string[]; part?: Part; t0?: number; t1?: number}[]};
export type CheckShot = {spec: ShotLite['spec'] & {cam?: CamMeta}; stage: Stage};
export type Finding = {level: 'FAIL' | 'WARN'; code: string; shot: number; clip: number; play?: number; text: string; value?: number};
export type Seen = {id: string; inside: number; safe: number; hidden: number; small: number; height: number};
export type ShotReport = {shot: number; role: Role; preset?: string; seconds: number; players: Seen[]; ball: {inside: number; hidden: number}; refs: number; speed: number; accel: number; flow: number; turn: number; keys: number;
  /** where the action sits: mean height of the middle of the essential bodies (0 top .. 1 bottom), share of the frame below the lowest essential foot, share above the highest head */
  centre: number; below: number; above: number};
export type CutReport = {after: number; clip: number; angle: number; size: number; type: string; ok: boolean};
export type CamReport = {verdict: 'PASS' | 'WARN' | 'FAIL'; note: string; shots: ShotReport[]; cuts: CutReport[]; findings: Finding[]};
export const NOTE = 'A PASS only means that no error was found. It is NOT an approval for publishing: a person has to watch the video.';

/** smallest height of an essential player on the screen: below `warn` it is noted, below `fail` it is an error */
export const SIZE: Record<Role, {warn: number; fail: number}> = {tactical: {warn: 0.135, fail: 0.095}, wide: {warn: 0.075, fail: 0.05}, aerial: {warn: 0.03, fail: 0.015}, action: {warn: 0.26, fail: 0.17}, hero: {warn: 0.17, fail: 0.11}, detail: {warn: 0.4, fail: 0.26}, intro: {warn: 0.1, fail: 0.05}, replay: {warn: 0.2, fail: 0.12}};
/** movement as the viewer feels it: speed of the picture (frame heights per second of the floor under the target) and acceleration of the camera
 *  in frame heights per second squared (metres divided by the height of the picture at the target) */
export const MOTION: Record<Role, {flow: number; accel: number}> = {tactical: {flow: 0.75, accel: 1.4}, wide: {flow: 0.4, accel: 0.8}, aerial: {flow: 0.5, accel: 1}, action: {flow: 1.7, accel: 4}, hero: {flow: 1.5, accel: 3}, detail: {flow: 1.4, accel: 2}, intro: {flow: 1.1, accel: 1.8}, replay: {flow: 1.2, accel: 1.8}};
/** half a body (legs, hands) needs less height than a whole one */
const PART = 0.6;
const TACTICAL: Role[] = ['tactical', 'wide'];

const guess = (s: CheckShot, d: number): Role => {
  const c = camOf(s, d / 2), p = Math.acos(Math.max(-1, Math.min(1, (c.pos[2] - c.target[2]) / dist(c.pos, c.target)))), t = timeAt(s.spec.time, d / 2), v = viewOf(c, aspectOf(s.spec));
  if (deg(p) < 32) return 'aerial';
  const H = whoMatters(s.stage, t, {most: 2}).map((id) => { const y = s.stage.points(id, t).map((q) => v(q).y); return Math.max(...y) - Math.min(...y); });
  const h = H.length ? H.reduce((a, b) => a + b, 0) / H.length : 0.2;
  return h > 0.45 ? 'detail' : h > 0.29 ? 'action' : 'tactical';
};
const essentials = (s: CheckShot, t: number, role: Role): {id: string; part?: Part}[] => {
  const e = s.spec.cam?.essential;
  if (e) { const L = e.filter((x) => t >= (x.t0 ?? -1) - 1e-3 && t <= (x.t1 ?? 1e9) + 1e-3).flatMap((x) => x.ids.map((id) => ({id, part: x.part}))); return L.filter((x, i) => L.findIndex((y) => y.id === x.id) === i); }
  return whoMatters(s.stage, t, {most: role === 'detail' ? 1 : 2, lead: 0.1, tail: 0.1}).map((id) => ({id}));
};

export const checkShots = (shots: CheckShot[], o: {fps?: number; cuts?: {after: number; type?: string; frames?: number; /** exceptions on purpose, like cam.allow */ allow?: string[]}[]; step?: number; /** subtitles of the edit, seconds of the piece */ cues?: {t0: number; t1: number; text: string}[]} = {}): CamReport => {
  const F: Finding[] = [], R: ShotReport[] = [], cuts: CutReport[] = [];
  let at = 0, lap = 0;                                   // lap: seconds that transitions have taken out of the piece so far
  const ends: ({s: CheckShot; role: Role; a: Cam3; b: Cam3; ta: number; tb: number; ha: number; hb: number; at: number; d: number; allow: Set<string>} | null)[] = [];
  shots.forEach((s, k) => {
    // a picture instead of the 3D render (closing card of an edit) has no camera to judge
    if ((s.spec as {still?: string}).still) { at += s.spec.duration ?? 5; ends.push(null); return; }
    const d = s.spec.duration ?? 5, fps = o.fps ?? s.spec.fps ?? 30, asp = aspectOf(s.spec), S = s.stage, role = s.spec.cam?.role ?? guess(s, d), allow = new Set(s.spec.cam?.allow ?? []), n = Math.max(2, Math.round(d * fps));
    const play = (c: number) => Math.max(0, Math.min(S.duration, timeAt(s.spec.time, c)));
    const add = (level: Finding['level'], code: string, clip: number, text: string, value?: number) => F.push({level, code, shot: k + 1, clip: +(at + clip).toFixed(2), play: +play(clip).toFixed(2), text, value: value === undefined ? undefined : +value.toFixed(3)});
    // ------------------------------------------------ bodies, ball, references, places
    const step = o.step ?? 0.1, m = Math.max(3, Math.round(d / step)), who = new Map<string, {n: number; in: number; safe: number; hid: number; small: number; h: number; first: Record<string, number>}>();
    let ballIn = 0, ballHid = 0, refs = 0, stops = 0, near = 0, nearAt = -1;
    const H: number[] = [], sit = {c: 0, b: 0, a: 0, n: 0};
    let ballOut = -1;
    const from = role === 'intro' ? 0.7 * d : 0; // the opening move is judged where it lands
    let used = 0;
    for (let i = 0; i <= m; i++) {
      const c = (i / m) * (d - 1e-3), t = play(c), cam = camOf(s, c), v = viewOf(cam, asp);
      const ob = obstacle(cam.pos, S, t, 0.12);
      if (ob && !stops++) add('FAIL', 'place', c, `camera ${ob.startsWith('inside') ? ob : `in the ${ob}`}`);
      let hh = 0, hn = 0, cy = 0, lo = 0, hi = 1;
      const E = essentials(s, t, role);
      for (const e of E) { const P = S.points(e.id, t, e.part).map(v), ys = P.map((p) => p.y), y0 = Math.min(...ys), y1 = Math.max(...ys); hh += y1 - y0; cy += (y0 + y1) / 2; lo = Math.max(lo, y1); hi = Math.min(hi, y0); hn++; }
      H.push(hn ? hh / hn : 0);
      if (c < from) continue;
      used++;
      if (hn) { sit.c += cy / hn; sit.b += Math.max(0, 1 - lo); sit.a += Math.max(0, hi); sit.n++; }
      for (const e of E) {
        const w = who.get(e.id) ?? {n: 0, in: 0, safe: 0, hid: 0, small: 0, h: 0, first: {}}, P = S.points(e.id, t, e.part).map(v), ys = P.map((p) => p.y), h = Math.max(...ys) - Math.min(...ys);
        const ins = P.every((p) => p.d > 0.15 && p.x > -0.005 && p.x < 1.005 && p.y > -0.005 && p.y < 1.005), sf = ins && P.every((p) => p.x > 0.015 && p.x < 0.985 && p.y > SAFE.t - 0.03 && p.y < 1 - SAFE.b + 0.04);
        const hid = S.hidden(e.id, t, cam.pos) > 0.55, sm = h < SIZE[role].warn * (e.part && e.part !== 'body' ? PART : 1);
        w.n++; w.h += h;
        if (ins) w.in++; else w.first.out ??= c;
        if (sf) w.safe++; else w.first.unsafe ??= c;
        if (hid) { w.hid++; w.first.hid ??= c; }
        if (sm) { w.small++; w.first.small ??= c; }
        who.set(e.id, w);
      }
      const b = v(S.ball(t));
      if (b.d > 0.15 && b.x > 0 && b.x < 1 && b.y > 0 && b.y < 1) ballIn++; else if (ballOut < 0) ballOut = c;
      if (S.ballHidden(t, cam.pos)) ballHid++;
      refs += references(v).length >= 2 ? 1 : 0;
      if (clutter(S, v, t, E.map((e) => e.id), cam.fov, true) > 0.45) { near++; if (nearAt < 0) nearAt = c; }
    }
    const players: Seen[] = [...who].map(([id, w]) => ({id, inside: w.in / w.n, safe: w.safe / w.n, hidden: w.hid / w.n, small: w.small / w.n, height: w.h / w.n}));
    for (const p of players) {
      const w = who.get(p.id)!, share = w.n / used; // seconds that count
      const bad = (1 - p.inside) * share, pct = (x: number) => `${Math.round(100 * x)} %`;
      if (bad > 0.12) add('FAIL', 'cut-off', w.first.out, `${p.id} is not completely in the picture for ${pct(1 - p.inside)} of the time he matters`, 1 - p.inside);
      else if (bad > 0.03) add('WARN', 'cut-off', w.first.out, `${p.id} leaves the picture for a moment (${pct(1 - p.inside)})`, 1 - p.inside);
      else if ((1 - p.safe) * share > 0.25 && role !== 'aerial') add('WARN', 'safe-area', w.first.unsafe, `${p.id} is under the app buttons or the caption for ${pct(1 - p.safe)}`, 1 - p.safe);
      if (p.hidden * share > 0.45) add('FAIL', 'occluded', w.first.hid, `${p.id} is hidden behind other bodies for ${pct(p.hidden)}`, p.hidden);
      else if (p.hidden * share > 0.2) add('WARN', 'occluded', w.first.hid, `${p.id} is hidden behind other bodies for ${pct(p.hidden)}`, p.hidden);
      if (!allow.has('size') && share > 0.2 && p.height < SIZE[role].fail * (s.spec.cam?.essential?.some((e) => e.part && e.part !== 'body' && e.ids.includes(p.id)) ? PART : 1)) add('FAIL', 'too-small', w.first.small ?? 0, `${p.id} is ${pct(p.height)} of the frame height (${role}: at least ${pct(SIZE[role].warn)})`, p.height);
      else if (!allow.has('size') && p.small * share > 0.3) add('WARN', 'too-small', w.first.small, `${p.id} is small (${pct(p.height)} of the frame height on average)`, p.height);
    }
    const needBall = role !== 'detail' && role !== 'aerial' || (s.spec.cam?.essential ?? []).some((e) => e.part === 'upper' || e.part === 'hands');
    const bi = ballIn / used, bh = ballHid / used;
    if (needBall && bi < 0.85) add('FAIL', 'ball-out', Math.max(0, ballOut), `ball outside the picture for ${Math.round(100 * (1 - bi))} % of the shot`, 1 - bi);
    else if (needBall && bi < 0.96) add('WARN', 'ball-out', Math.max(0, ballOut), `ball leaves the picture (${Math.round(100 * (1 - bi))} %)`, 1 - bi);
    if (needBall && bh > 0.5) add('WARN', 'ball-hidden', 0, `ball hidden behind bodies for ${Math.round(100 * bh)} %`, bh);
    if (TACTICAL.includes(role) && !allow.has('refs') && refs / used < 0.85) add(refs / used < 0.5 ? 'FAIL' : 'WARN', 'references', 0, `rim, three-point line and paint: fewer than two visible for ${Math.round(100 * (1 - refs / used))} %`, refs / used);
    if (near / used > 0.15) add('WARN', 'foreground', nearAt, `somebody who does not matter covers a large part of the picture for ${Math.round((100 * near) / used)} %`, near / used);
    // ------------------------------------------------ words: a subtitle over a face, a word of an effect that leaves the picture
    if (!allow.has('words')) {
      const over = overOf(s), hit = new Map<string, number[]>(), out = new Map<string, number[]>(), put = (M: Map<string, number[]>, id: string, c: number) => M.set(id, [...(M.get(id) ?? []), c]);
      for (let i = 0; i <= m; i++) {
        const c = Math.min(d - 1e-3, (i / m) * d), text = cueAt(o.cues ?? [], at - lap + c);
        if (text) for (const id of facesUnder(s, c, text)) put(hit, id, c);
        for (const q of over(c).words) if (q.x - q.w / 2 < 0.02 || q.x + q.w / 2 > 0.98 || q.y < 0 || q.y > 1) put(out, q.text, c);
      }
      for (const [id, L] of hit) if (L.length * step > 0.25) add('WARN', 'text-face', L[0], `the subtitle stands over the face of ${id} for ${(L.length * step).toFixed(1)} s`, L.length * step);
      for (const [w, L] of out) if (L.length * step > 0.25) add('WARN', 'text-cut', L[0], `the word "${w}" leaves the picture for ${(L.length * step).toFixed(1)} s`, L.length * step);
    }
    // ------------------------------------------------ movement
    const cams = Array.from({length: n}, (_, i) => camOf(s, i / fps)), sp: number[] = [], fl: V3[] = [], ac: number[] = [], turn: number[] = [];
    for (let i = 1; i < n; i++) {
      const a = cams[i - 1], b = cams[i], q = viewOf(b, asp)(a.target), z = viewOf(a, asp)(a.target);
      sp.push(dist(a.pos, b.pos) * fps);
      fl.push([(q.x - z.x) * asp * fps, (q.y - z.y) * fps, 0]);
      turn.push(viewAngle(a, b) * fps);
      if (i > 2) { const p = cams[i - 3].pos, r = cams[i - 2].pos; void r; const v1 = a.pos.map((x, j) => ((x - p[j]) * fps) / 2), v2 = b.pos.map((x, j) => ((x - cams[i - 2].pos[j]) * fps) / 2); ac.push((Math.hypot(v2[0] - v1[0], v2[1] - v1[1], v2[2] - v1[2]) * fps) / Math.max(0.5, 2 * dist(b.pos, b.target) * Math.tan((b.fov * Math.PI) / 360))); }
    }
    const fm = fl.map((f) => Math.hypot(f[0], f[1])), top = (L: number[]) => (L.length ? Math.max(...L) : 0), when = (L: number[]) => (L.indexOf(top(L)) + 1) / fps;
    const jump = fl.map((f, i) => (i ? Math.hypot(f[0] - fl[i - 1][0], f[1] - fl[i - 1][1]) / fps : 0));
    if (top(jump) > 0.02) add('FAIL', 'jump', when(jump), `the camera jumps (${(100 * top(jump)).toFixed(1)} % of the frame height between two frames)`, top(jump));
    if (!allow.has('speed')) {
      const L = MOTION[role];
      if (top(fm) > 1.8 * L.flow) add('FAIL', 'too-fast', when(fm), `the picture runs at ${top(fm).toFixed(2)} frame heights per second (${role}: at most ${L.flow})`, top(fm));
      else if (top(fm) > L.flow) add('WARN', 'too-fast', when(fm), `the picture runs at ${top(fm).toFixed(2)} frame heights per second (${role}: at most ${L.flow})`, top(fm));
      if (top(jump) <= 0.02 && top(ac) > 2 * L.accel) add('FAIL', 'jerk', when(ac), `camera acceleration ${top(ac).toFixed(1)} frame heights/s2 (${role}: at most ${L.accel})`, top(ac));
      else if (top(jump) <= 0.02 && top(ac) > L.accel) add('WARN', 'jerk', when(ac), `camera acceleration ${top(ac).toFixed(1)} frame heights/s2 (${role}: at most ${L.accel})`, top(ac));
    }
    R.push({shot: k + 1, role, preset: s.spec.cam?.preset, seconds: d, players, ball: {inside: bi, hidden: bh}, refs: refs / used, speed: top(sp), accel: top(ac), flow: top(fm), turn: top(turn), keys: s.spec.camera.length, centre: sit.c / Math.max(1, sit.n), below: sit.b / Math.max(1, sit.n), above: sit.a / Math.max(1, sit.n)});
    ends.push({s, role, a: cams[0], b: camOf(s, d - 1 / fps), ta: play(0), tb: play(d - 1 / fps), ha: H[0], hb: H[H.length - 1], at, d, allow});
    at += d;
    { const cut = (o.cuts ?? []).find((x) => x.after === k); lap += cut && cut.type !== 'cut' ? (cut.frames ?? 0) / fps : 0; }
  });
  // -------------------------------------------------- cuts
  for (let k = 0; k + 1 < ends.length; k++) {
    const A = ends[k], B = ends[k + 1], T = o.cuts?.find((c) => c.after === k);
    if (!A || !B) continue;
    for (const x of T?.allow ?? []) { A.allow.add(x); B.allow.add(x); }
    const clip = A.at + A.d, same = A.s.stage.play.id === B.s.stage.play.id, type = T?.type ?? 'cut';
    const angle = viewAngle(A.b, B.a), size = Math.max(A.hb, B.ha) / Math.max(1e-3, Math.min(A.hb, B.ha)), f0 = F.length;
    const add = (level: Finding['level'], code: string, text: string, value?: number) => F.push({level, code, shot: k + 2, clip: +clip.toFixed(2), play: +A.tb.toFixed(2), text, value: value === undefined ? undefined : +value.toFixed(2)});
    const out = badCut(A.s.stage, A.tb), into = badCut(B.s.stage, B.ta), ok = (w: string | null, x: Set<string>) => !w || (w.startsWith('contact') ? x.has('contact') : x.has('flight'));
    if (!ok(out, A.allow) && !ok(out, B.allow)) add('FAIL', out!.startsWith('contact') ? 'cut-contact' : 'cut-flight', `shot ${k + 1} ends at play ${A.tb.toFixed(2)} s: ${out}`);
    if (!ok(into, B.allow)) add('FAIL', into!.startsWith('contact') ? 'cut-contact' : 'cut-flight', `shot ${k + 2} starts at play ${B.ta.toFixed(2)} s: ${into}`);
    if (same) {
      if (!B.allow.has('angle') && !T?.frames && (type === 'cut' || type === 'hard') && angle < 30 && size < 1.6) add(angle < 12 && size < 1.25 ? 'FAIL' : 'WARN', 'jump-cut', `only ${angle.toFixed(0)} degrees and ${size.toFixed(1)}x size between shots ${k + 1} and ${k + 2} (30 degrees or 1.6x)`, angle);
      const yaw = (c: Cam3) => deg(Math.atan2(-(c.pos[0] - c.target[0]), c.pos[1] - c.target[1]));
      if (!B.allow.has('line') && A.role !== 'aerial' && B.role !== 'aerial' && crossesLine({yaw: yaw(A.b)}, {yaw: yaw(B.a)}, B.s.stage.ball(B.ta))) add('FAIL', 'line', `shot ${k + 2} crosses the line ball-rim: left and right change (mark it with cam.allow: ["line"] if it is wanted)`);
    }
    cuts.push({after: k + 1, clip: +clip.toFixed(2), angle: +angle.toFixed(1), size: +size.toFixed(2), type, ok: F.length === f0});
  }
  const verdict = F.some((f) => f.level === 'FAIL') ? 'FAIL' : F.length ? 'WARN' : 'PASS';
  return {verdict, note: NOTE, shots: R, cuts, findings: F};
};

export const reportText = (r: CamReport): string => {
  const p = (x: number) => `${Math.round(100 * x)}%`.padStart(4), L = [`camera: ${r.verdict}`];
  for (const s of r.shots) {
    L.push(`shot ${s.shot} ${(s.preset ?? s.role).padEnd(14)} ${s.seconds.toFixed(1)} s | ball in ${p(s.ball.inside)} hidden ${p(s.ball.hidden)} | 2+ references ${p(s.refs)} | picture ${s.flow.toFixed(2)} h/s, camera ${s.speed.toFixed(1)} m/s, ${s.accel.toFixed(1)} h/s2 | action at ${p(s.centre)} of the height, ${p(s.below)} below the feet`);
    L.push('        ' + s.players.map((q) => `${q.id} in ${p(q.inside)} hidden ${p(q.hidden)} height ${p(q.height)}`).join(' | '));
  }
  for (const c of r.cuts) L.push(`cut ${c.after}-${c.after + 1} at ${c.clip} s: ${c.angle} degrees, size x${c.size}${c.type === 'cut' ? '' : `, ${c.type}`} ${c.ok ? 'ok' : 'SEE BELOW'}`);
  for (const f of r.findings) L.push(`${f.level} ${f.code} shot ${f.shot} at ${f.clip} s (play ${f.play}): ${f.text}`);
  L.push(r.note);
  return L.join('\n');
};
/** essentials of a framing as data for `spec.cam`, sampled and merged into intervals of play time */
export const essentialOf = (f: Framing, at: (clip: number) => number): NonNullable<CamMeta['essential']> => {
  const out: NonNullable<CamMeta['essential']> = [], n = Math.max(4, Math.round(f.seconds / 0.1));
  for (let i = 0; i <= n; i++) {
    const c = (i / n) * f.seconds, t = +at(c).toFixed(3), q = f.need(c), key = [...q.ids].sort(), l = out[out.length - 1];
    if (l && l.part === q.part && JSON.stringify(l.ids) === JSON.stringify(key)) l.t1 = t; else out.push({ids: key, ...(q.part ? {part: q.part} : {}), t0: t, t1: t});
  }
  return out;
};
export {rimMatters};
