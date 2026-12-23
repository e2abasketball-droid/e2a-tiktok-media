// E2A Graphics Engine V2.1, cameras: CONTINUITY AND READING. What an edit can lie about although every single camera is "right": the attack turns round
// between two shots, time runs back without a sign, the three bodies that explain the advantage stand in one column, the basket is behind a head when the
// ball goes in, a distance is seen from its own direction (no distance at all), a hand far behind the ball seems to touch it, the man who becomes free is
// not in the picture yet. Everything is measured on the drawn bodies with the camera of the renderer. A PASS is not an approval of the video.
import type {Cam3, V3} from './math.ts';
import {clamp, deg, timeAt, viewOf} from './math.ts';
import type {CamMeta} from './check.ts';
import {freeSoon} from './frame.ts';
import type {View} from './read.ts';
import {basketHidden, column, falseTouch, gapsAt, readable, takeOffAngle} from './read.ts';
import type {ShotLite} from './previs.ts';
import {aspectOf, camOf} from './previs.ts';
import {RIM_LINE, viewAngle} from './rules.ts';

/** two looks of the same moment one after the other are a comparison, not a replay */
const look = (x: ShotLite) => JSON.stringify((x.spec as {style?: unknown}).style ?? '');
const inside = (v: View, P: V3[], m = 0.005) => P.every((p) => { const q = v(p); return q.d > 0.15 && q.x > -m && q.x < 1 + m && q.y > -m && q.y < 1 + m; });

// ---------------------------------------------------------------- the judge
export type Lie = {level: 'FAIL' | 'WARN'; code: 'time-back' | 'direction' | 'basket-side' | 'stacked' | 'basket-hidden' | 'flat-distance' | 'false-touch' | 'free-late' | 'take-off' | 'consequence' | 'whip' | 'stranger'; shot: number; clip: number; play: number; text: string; value: number};
export type EditCut = {after: number; type?: string; frames?: number; allow?: string[]};
export type EditLite = {fps?: number; cuts?: EditCut[]; /** words on the screen: seconds of the piece */ words?: {t0: number; t1: number; text: string}[]; /** motion blur of the renderer is on */ blur?: boolean};
type Shot = ShotLite & {spec: ShotLite['spec'] & {cam?: CamMeta & {beat?: string}; labels?: {text: string; clip?: [number, number]}[]}};
/** limits, each with the frame of the V2 films it was set on (docs CAMERA.md "Continuity") */
export const LIES = {/** play seconds the clock may step back at a cut */ back: 0.2, /** share of ring and net hidden while the ball goes in */ basket: 0.4, /** share of a distance the picture must show */ gap: 0.6, /** metres from which a distance is an argument */ far: 1.3,
  /** seconds in the picture before he is free */ lead: 0.8, /** degrees per second a camera may turn without motion blur */ turn: 35, /** share of the shot */ column: 0.3, /** degrees between the camera and the run of the man who jumps */ behind: 30};
/** a sign that the viewer sees: a transition that is not a cut, or a word */
const SIGN = /\b(replay|again|once more|rewind|back|one more time)\b/i;

/** the words of an edit with their seconds: subtitles, titles, closing line (a sign like AGAIN or REPLAY is looked for in them) */
export const wordsOf = (e: {layers?: {type?: string; t0?: number; t1?: number; args?: {cues?: {t0: number; t1: number; text: string}[]; text?: string; line?: string; lines?: string[]}}[]}): {t0: number; t1: number; text: string}[] =>
  (e.layers ?? []).flatMap((l) => (l.type === 'subtitles' ? l.args?.cues ?? [] : [l.args?.text, ...(l.args?.lines ?? []), l.args?.line].some(Boolean) ? [{t0: l.t0 ?? 0, t1: l.t1 ?? 1e9, text: [l.args?.text, ...(l.args?.lines ?? []), l.args?.line].filter(Boolean).join(' ')}] : []));

export const checkContinuity = (shots: (Shot | null)[], o: EditLite = {}): Lie[] => {
  const F: Lie[] = [], fps = o.fps ?? 30;
  let at = 0;
  const E: ({x: Shot; at: number; d: number; a: Cam3; b: Cam3; ta: number; tb: number; ids: string[]; allow: Set<string>} | null)[] = [];
  shots.forEach((x, k) => {
    const d = x?.spec.duration ?? 5, cut = (o.cuts ?? []).find((c) => c.after === k);
    if (!x || !x.stage || (x.spec as {still?: string}).still) { E.push(null); at += d - (cut && cut.type !== 'cut' ? (cut.frames ?? 0) / fps : 0); return; }
    const s = x.stage, asp = aspectOf(x.spec), allow = new Set(x.spec.cam?.allow ?? []), role = x.spec.cam?.role, play = (c: number) => clamp(timeAt(x.spec.time, c), 0, s.duration), n = Math.max(3, Math.round(d / 0.1)), start = at;
    const say = (level: Lie['level'], code: Lie['code'], c: number, value: number, text: string) => F.push({level, code, shot: k + 1, clip: +(start + c).toFixed(2), play: +play(c).toFixed(2), text, value: +value.toFixed(2)});
    const need = (t: number) => (x.spec.cam?.essential ?? []).filter((e) => t >= (e.t0 ?? -1) - 1e-3 && t <= (e.t1 ?? 1e9) + 1e-3 && (!e.part || e.part === 'body')).flatMap((e) => e.ids).filter((id, i, L) => L.indexOf(id) === i);
    const col = {n: 0, at: -1, who: [] as string[]}, touch = {n: 0, at: -1, id: '', m: 0}, gap = new Map<string, {n: number; bad: number; at: number; v: number; m: number; shot: boolean}>(), late = new Map<string, {id: string; n: number; out: number; at: number; t: number}>(), net = {n: 0, h: 0, at: -1};
    const tactical = role === 'tactical' || role === 'wide' || role === undefined, fin = s.flights.filter((f) => f.type !== 'pass' && f.t1 > play(0) && f.t1 < play(d));
    for (let i = 0; i <= n; i++) {
      const c = (i / n) * (d - 1e-3), t = play(c), cam = camOf(x, c), v = viewOf(cam, asp), ids = need(t);
      // three bodies in one column, two of them at least from the lesson; whoever stands there counts
      const g = ids.length > 1 ? column(s, s.ids, t, v, cam.fov, asp) : [];
      if (g.length > 2 && g.filter((id) => ids.includes(id)).length > 1) { col.n++; if (col.at < 0) { col.at = c; col.who = g; } }
      const f = falseTouch(s, t, v, cam.fov, asp);
      if (f) { touch.n++; if (touch.at < 0) { touch.at = c; touch.id = f.id; touch.m = f.m; } }
      // a defender who is far away is the lesson of these events: the picture has to show the distance
      for (const z of gapsAt(s, t, LIES.far)) {
        const p = s.body(z.o, t).hips, q = s.body(z.d, t).hips;
        if (!ids.includes(z.o) || !ids.includes(z.d) || !inside(v, [p, q])) continue;
        const key = `${z.o} and ${z.d}`, w = gap.get(key) ?? {n: 0, bad: 0, at: -1, v: 1, m: z.m, shot: z.shot}, r = readable(p, q, cam);
        w.n++; if (r < LIES.gap) { w.bad++; if (w.at < 0) { w.at = c; w.m = z.m; } w.v = Math.min(w.v, r); }
        gap.set(key, w);
      }
      if (tactical) for (const z of freeSoon(s, t, LIES.lead).filter((q) => q.used)) { const key = `${z.id}@${z.t}`, w = late.get(key) ?? {id: z.id, n: 0, out: 0, at: -1, t: z.t}; w.n++; if (!inside(v, s.points(z.id, t), 0.01)) { w.out++; if (w.at < 0) w.at = c; } late.set(key, w); }
    }
    // the moment of the finish frame by frame: the ball is at the ring
    for (const f of fin) for (let c = 0; c < d; c += 1 / fps) { const t = play(c); if (Math.abs(t - f.t1) > 0.14) continue; const cam = camOf(x, c), h = basketHidden(s, t, cam, viewOf(cam, asp)); net.n++; net.h += h; if (h > LIES.basket && net.at < 0) net.at = c; }
    if (col.n / (n + 1) > LIES.column) say(col.n / (n + 1) > 0.5 ? 'FAIL' : 'WARN', 'stacked', col.at, col.n / (n + 1), `${col.who.join(', ')} stand in one column for ${Math.round((100 * col.n) / (n + 1))} % of the shot: nobody can see who does what (turn the camera 35 to 50 degrees or go up)`);
    if (touch.n > 1 && !allow.has('touch')) say('WARN', 'false-touch', touch.at, touch.m, `the hand of ${touch.id} lies on the ball in the picture and is ${touch.m.toFixed(1)} m away from it`);
    for (const [key, w] of gap) if (w.bad / w.n > 0.5 && w.bad > 1) say(w.shot ? 'FAIL' : 'WARN', 'flat-distance', w.at, w.v, `${key} are ${w.m.toFixed(1)} m apart, the picture shows ${Math.round(100 * w.v)} % of it (camera on their line: go 40 to 60 degrees to the side)`);
    const told = new Set<string>();
    if (!allow.has('free')) for (const w of late.values()) if (w.out / w.n > 0.5 && w.out > 1 && !told.has(w.id) && told.add(w.id)) say('FAIL', 'free-late', w.at, w.out / w.n, `${w.id} is free at play ${w.t.toFixed(2)} s and is not in the picture for ${Math.round((100 * w.out) / w.n)} % of the ${LIES.lead} s before`);
    if (net.n && net.h / net.n > LIES.basket) say(net.h / net.n > 0.6 ? 'FAIL' : 'WARN', 'basket-hidden', Math.max(0, net.at), net.h / net.n, `${Math.round((100 * net.h) / net.n)} % of ring and net are hidden while the ball goes in`);
    // a jump to the rim seen from straight behind: hips and knees go up in one line, the take-off cannot be read
    for (const f of fin) if (f.type === 'layup') { const t = f.t0 - 0.4, c = Array.from({length: Math.round(d * fps)}, (_, i) => i / fps).find((q) => play(q) >= t); if (c === undefined || play(0) > t + 0.05) continue;
      const a = takeOffAngle(s, f.from, t, camOf(x, c)) ?? 90;
      if (a < LIES.behind) say('WARN', 'take-off', c, a, `${f.from} jumps straight away from the camera (${Math.round(a)} degrees): the take-off cannot be read, go 45 to 110 degrees to the side`); }
    // a replay of a contact has to show what it was good for: the man who gets free
    if (role === 'replay' || x.spec.cam?.beat === 'replay') for (const e of s.events('screen_impact')) if (e.players[2] && e.t0 > play(0) && e.t0 < play(d) - 0.1) { const c = d - 0.15, cam = camOf(x, c), v = viewOf(cam, asp); if (!inside(v, [s.body(e.players[2], play(c)).chest])) say('WARN', 'consequence', c, 0, `the replay shows the contact ${e.players[0]}-${e.players[1]} and not ${e.players[2]}, who gets free by it`); }
    // turning speed of the camera, over a fifth of a second
    let top = 0, topAt = 0;
    const w = Math.max(1, Math.round(0.2 * fps));
    for (let i = w; i < Math.round(d * fps); i++) { const a = camOf(x, (i - w) / fps), b = camOf(x, i / fps), q = viewAngle(a, b) / (w / fps); if (q > top) { top = q; topAt = (i - w / 2) / fps; } }
    if (top > LIES.turn && !o.blur && !allow.has('whip')) say(top > 2 * LIES.turn ? 'FAIL' : 'WARN', 'whip', topAt, top, `the camera turns at ${Math.round(top)} degrees per second without motion blur (at most ${LIES.turn})`);
    E.push({x, at, d, a: camOf(x, 0), b: camOf(x, d - 1 / fps), ta: play(0), tb: play(d - 1 / fps), ids: need(play(d - 1 / fps)), allow});
    at += d - (cut && cut.type !== 'cut' ? (cut.frames ?? 0) / fps : 0);
  });
  for (let k = 0; k + 1 < E.length; k++) {
    const A = E[k], B = E[k + 1], T = (o.cuts ?? []).find((c) => c.after === k);
    if (!A || !B || A.x.stage.play.id !== B.x.stage.play.id) continue;
    const s = B.x.stage, allow = new Set([...B.allow, ...(T?.allow ?? [])]), say = (level: Lie['level'], code: Lie['code'], value: number, text: string) => F.push({level, code, shot: k + 2, clip: +B.at.toFixed(2), play: +B.ta.toFixed(2), text, value: +value.toFixed(2)});
    const words = [...(o.words ?? []), ...(B.x.spec.labels ?? []).map((l) => ({text: l.text, t0: B.at + (l.clip?.[0] ?? 0), t1: B.at + (l.clip?.[1] ?? 9)}))].filter((w) => w.t0 < B.at + 0.7 && w.t1 > B.at + 0.2).map((w) => w.text).join(' ');
    const sign = (!!T?.type && T.type !== 'cut' && T.type !== 'hard') || SIGN.test(words), back = A.tb - B.ta, again = back > LIES.back;
    // a short step back is only seen when something of the picture before is seen again: a row of close views of five different men is no replay. More than a second is always told
    const vA = viewOf(A.b, aspectOf(A.x.spec)), vB = viewOf(B.a, aspectOf(B.x.spec)), twice = back > 1 || s.ids.some((id) => inside(vA, [s.body(id, A.tb).chest]) && inside(vB, [s.body(id, B.ta).chest])) || (inside(vA, [s.ball(A.tb)]) && inside(vB, [s.ball(B.ta)]));
    if (again && twice && !sign && !allow.has('replay') && look(A.x) === look(B.x)) say(back > 0.25 ? 'FAIL' : 'WARN', 'time-back', back, `time runs ${back.toFixed(2)} s back at this cut and nothing tells the viewer that it is a replay (a transition or the word REPLAY, slower than the first time)`);
    // where the attack goes in the picture: from the ball to the basket, the same ball for both cameras
    const ball = s.ball(B.ta), P = (c: Cam3) => { const v = viewOf(c, aspectOf(B.x.spec)); return RIM_LINE(c, ball, v); }, p = P(A.b), q = P(B.a), swing = Math.abs(deg(Math.atan2(p.dir[0] * q.dir[1] - p.dir[1] * q.dir[0], p.dir[0] * q.dir[0] + p.dir[1] * q.dir[1])));
    const quiet = sign && again;                                      // a marked replay may show the other side
    if (p.dir[0] * q.dir[0] < 0 && Math.min(Math.abs(p.dir[0]), Math.abs(q.dir[0])) > 0.4 && !allow.has('line') && !quiet) say('FAIL', 'direction', swing, `the attack changes its direction on the screen (${p.dir[0] > 0 ? 'right' : 'left'} to ${q.dir[0] > 0 ? 'right' : 'left'})`);
    else if (p.rim && q.rim && (p.rim.x - 0.5) * (q.rim.x - 0.5) < 0 && Math.abs(p.rim.x - q.rim.x) > 0.3 && viewAngle(A.b, B.a) > 45 && !allow.has('line') && !quiet) say('WARN', 'basket-side', Math.abs(p.rim.x - q.rim.x), `the basket jumps from the ${p.rim.x < 0.5 ? 'left' : 'right'} to the ${q.rim.x < 0.5 ? 'left' : 'right'} of the picture while the camera turns ${Math.round(viewAngle(A.b, B.a))} degrees`);
    // identity: somebody of the shot before is in the first picture
    const v = viewOf(B.a, aspectOf(B.x.spec)), was = [A, E[k - 1]].filter((q): q is NonNullable<typeof q> => !!q && q.x.stage === s).flatMap((q) => { const z = viewOf(q.b, aspectOf(q.x.spec)); return s.ids.filter((id) => inside(z, [s.body(id, q.tb).chest])); });
    if (was.length && !again && !was.some((id) => inside(v, [s.body(id, B.ta).chest])) && !inside(v, [ball])) say('WARN', 'stranger', 0, `nobody of the last two shots (${[...new Set(was)].slice(0, 4).join(', ')}) and no ball in the first picture: who is this?`);
  }
  return F.sort((a, b) => a.clip - b.clip);
};
