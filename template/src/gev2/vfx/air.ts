// E2A Graphics Engine V2, tactical effects in the air: ball trail V2, shot arc, passing arcs of a decision, column of light. Ribbons that face the
// camera, additive on dark and wood floors, painted on light ones; players in front hide them, the floor mirrors them.
import * as THREE from 'three';
import {flightAt, P3} from '../anim';
import type {FxCtx} from '../fx';
import {registerFx} from '../fx';
import {easeOut, HOOP, smooth} from './geom';
import {LIMIT, LINES} from './lines';

const V = (x: number, y: number, z: number) => new THREE.Vector3(...P3([x, y, z]));
const light = (vs: string, fs: string, u: Record<string, THREE.IUniform>, ink: number) => new THREE.ShaderMaterial({transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: u, vertexShader: vs, fragmentShader: fs,
  blending: ink > 0.5 ? THREE.NormalBlending : THREE.AdditiveBlending});
/** ribbon of n points with a hot core and a soft halo; half = half width in metres, never thinner than minPx on screen */
class Ribbon {
  mesh: THREE.Mesh;
  u: {c: {value: THREE.Color}; h: {value: THREE.Color}; k: {value: number}};
  private pos: Float32Array;
  private al: Float32Array;
  /** paint = it covers what is behind it instead of adding light: a gold line stays gold in front of lit wood and of a dark hall */
  constructor(private n: number, color: string, ink: number, gain = 1.6, paint = false) {
    const g = new THREE.BufferGeometry(), idx: number[] = [], e = new Float32Array(n * 2);
    this.pos = new Float32Array(n * 6);
    this.al = new Float32Array(n * 2);
    for (let i = 0; i < n; i++) { e.set([-1, 1], i * 2); if (i < n - 1) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); }
    g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3));
    g.setAttribute('e', new THREE.BufferAttribute(e, 1));
    g.setAttribute('al', new THREE.BufferAttribute(this.al, 1));
    g.setIndex(idx);
    const c = new THREE.Color(color), h = ink > 0.5 ? c.clone() : c.clone().lerp(new THREE.Color('#ffffff'), 0.55);
    this.u = {c: {value: c}, h: {value: h}, k: {value: 1}};
    this.mesh = new THREE.Mesh(g, light('attribute float e, al; varying float q, a; void main(){ q = e; a = al; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      paint ? `varying float q, a; uniform vec3 c, h; uniform float k; void main(){ float x = abs(q); float s = smoothstep(0.62, 0.44, x); gl_FragColor = vec4(mix(vec3(0.004, 0.010, 0.022), c * ${gain.toFixed(2)}, s), clamp(k * a * max(s, 0.55 * pow(max(0.0, 1.0 - x), 1.5)), 0.0, 1.0)); }` : ink > 0.5 ? 'varying float q, a; uniform vec3 c, h; uniform float k; void main(){ float x = abs(q); gl_FragColor = vec4(c, clamp(k * a * (smoothstep(0.42, 0.28, x) + 0.18 * (1.0 - x)), 0.0, 1.0)); }'
        : `varying float q, a; uniform vec3 c, h; uniform float k; void main(){ float x = abs(q); float s = pow(max(0.0, 1.0 - x), 2.6); gl_FragColor = vec4((c * s * 0.55 + h * smoothstep(0.30, 0.10, x)) * k * a * ${gain.toFixed(2)}, 1.0); }`, this.u, paint ? 1 : ink));
  }
  set(pts: THREE.Vector3[], half: (i: number) => number, alpha: (i: number) => number, cam: THREE.PerspectiveCamera, minPx = 5) {
    const d = new THREE.Vector3(), w = new THREE.Vector3(), s = new THREE.Vector3(1, 0, 0), k = Math.tan((cam.fov * Math.PI) / 360) / 960;
    for (let i = 0; i < this.n; i++) {
      const p = pts[Math.min(i, pts.length - 1)], a = pts[Math.max(0, Math.min(pts.length - 1, i - 1))], b = pts[Math.min(pts.length - 1, i + 1)];
      d.copy(b).sub(a);
      w.copy(cam.position).sub(p);
      if (d.lengthSq() > 1e-8) { const q = new THREE.Vector3().crossVectors(d, w); if (q.lengthSq() > 1e-10) s.copy(q).normalize(); }
      const r = Math.max(half(i), minPx * k * w.length());
      this.pos.set([p.x + s.x * r, p.y + s.y * r, p.z + s.z * r, p.x - s.x * r, p.y - s.y * r, p.z - s.z * r], i * 6);
      this.al[i * 2] = this.al[i * 2 + 1] = i < pts.length ? alpha(i) : 0;
    }
    this.mesh.geometry.attributes.position.needsUpdate = this.mesh.geometry.attributes.al.needsUpdate = true;
  }
}

/** ball trail V2.1: {seconds?, width?, color?, gain?, always?}: a short breath of light behind the real ball, only while it is in the air. Faint on purpose: the real ball is no graphic, the drawn pass is
 *  dashed gold (lines.ts), nobody may take one for the other */
registerFx('trail', (a, pal, ink) => {
  const N = 48, sec = Math.min(a.seconds ?? 0.26, 0.3), r = new Ribbon(N, a.color ?? pal.attack, ink);
  return {object: r.mesh, update: (c: FxCtx) => {
    const T = Array.from({length: N}, (_, i) => -(sec * i) / (N - 1)), on = T.map((d) => (a.always || flightAt(c.anim, Math.max(0, c.t + d)) ? 1 : 0));
    r.set(T.map((d) => c.ball(d)), (i) => (a.width ?? 0.1) * (1 - 0.8 * (i / N)), (i) => on[i] * (1 - i / N) ** 1.7 * smooth(0, 0.06, i / N), c.cam, 3);
    r.u.k.value = c.k * (a.gain ?? 0.4);
  }};
});
/** {from, to}: path of the ball between two play times, drawn by the ball, thin, and gone a quarter of a second after the net has moved; ghost = the part still to come */
registerFx('shotArc', (a, pal, ink) => {
  const N = 72, r = new Ribbon(N, a.color ?? pal.attack, ink);
  return {object: r.mesh, update: (c: FxCtx) => {
    const t0 = c.mark(a.from), t1 = c.mark(a.to), T = Array.from({length: N}, (_, i) => t0 + ((t1 - t0) * i) / (N - 1));
    r.set(T.map((t) => c.ball(t - c.t)), () => a.width ?? LINES.shot.w, (i) => (T[i] <= c.t ? 0.5 + 0.5 * smooth(0.7, 0, c.t - T[i]) : a.ghost ? 0.3 * (Math.floor(i / 2) % 2) : 0) * smooth(0, 0.05, i / N), c.cam, 3);
    r.u.k.value = c.k * (a.gain ?? LINES.shot.a) * (1 - smooth(t1, t1 + LIMIT.shot, c.t));
  }};
});
const spot = (c: FxCtx, v: any, z: number) => { if (v === 'rim') return V(HOOP[0], HOOP[1], 3.05); if (Array.isArray(v)) return V(v[0], v[1], v[2] ?? z); const p = c.foot(v); return V(p[0], p[1], z); };
/** the flight of the pass that is really thrown next (or is in the air now): the ball itself, from where it is at this moment to the hands that catch it (engine points), and how long the whole way is; or null */
const thrown = (c: FxCtx, within = 0.7): {way: THREE.Vector3[]; flying: boolean; left: number} | null => {
  const D = c.anim.duration - c.t, st = 1 / 60, flying = !!flightAt(c.anim, c.t);
  let a = 0;
  while (a < Math.min(within, D) && !flightAt(c.anim, c.t + a)) a += st;
  if (a >= Math.min(within, D)) return null;
  let b = a + st;
  while (b < D && flightAt(c.anim, c.t + b)) b += st;
  return {way: Array.from({length: 49}, (_, i) => c.ball((b * i) / 48)), flying, left: b};
};
/** px of a 1080 wide picture */
const onScreen = (v: THREE.Vector3, cam: THREE.PerspectiveCamera) => { const z = v.clone().project(cam); return [z.x * 540, (z.y * 540) / cam.aspect]; };
/** a pass must not run over the ring in the picture, or it is read as a shot: the way keeps its two ends and its line on the plan, only its height comes down (as little as needed) until it passes `px` beside the ring.
 *  1 = the real flight. Continuous in the camera, so nothing jumps */
export const clearOfRing = (way: THREE.Vector3[], cam: THREE.PerspectiveCamera, px = LIMIT.shotPx): {k: number; way: THREE.Vector3[]; px: number} => {
  const n = way.length - 1, h = onScreen(V(HOOP[0], HOOP[1], 3.05), cam), low = (k: number) => way.map((v, i) => { const y = way[0].y + ((way[n].y - way[0].y) * i) / n; return new THREE.Vector3(v.x, y + (v.y - y) * k, v.z); });
  const off = (w: THREE.Vector3[]) => Math.min(...w.filter((_, i) => i % 2 === 0).map((v) => { const z = onScreen(v, cam); return Math.hypot(z[0] - h[0], z[1] - h[1]); })), d1 = off(way);
  if (d1 >= px) return {k: 1, way, px: d1};
  let a = 0.1, b = 1;
  const d0 = off(low(a));
  if (d0 <= d1) return {k: 1, way, px: d1};
  if (d0 >= px) for (let i = 0; i < 7; i++) { const m = (a + b) / 2; if (off(low(m)) >= px) a = m; else b = m; }
  const w = low(a);
  return {k: a, way: w, px: off(w)};
};
/** {from, to, peak?, taken?, delay?, lock?, mode?: 'arc' | 'floor'}: a pass that could be thrown, the ONLY dashed line in the air: from the ball that is drawn to the hands that catch it, with a thin drop
 *  line to the place on the floor. taken = it is thrown next: the line is the real flight of the ball, the ball eats it when it flies and it is gone at the catch. White while it is an option, gold when it is
 *  chosen (at once without `lock`). Seen from a camera where it would run over the ring like a shot it flies lower (clearOfRing). mode floor: the same pass on the wood, tied to the ball and to the hands by two verticals */
registerFx('passArc', (a, pal, ink) => {
  const N = 190, r = new Ribbon(N, pal.attack, ink, 1.25, true), ice = new THREE.Color(pal.space), gold = new THREE.Color(pal.attack), M = 12, drop = [0, 1].map(() => new Ribbon(M, pal.attack, ink, 1.1, true)), g = new THREE.Group(), S = LINES.pass, [d0, d1] = S.dash!, per = d0 + d1;
  g.add(r.mesh, ...drop.map((x) => x.mesh));
  return {object: g, update: (c: FxCtx) => {
    const ball = c.ball(), p0 = spot(c, a.from, 1.5), take = a.taken ? 1 : 0, next = take ? thrown(c) : null, mine = Math.hypot(ball.x - p0.x, ball.z - p0.z) < 1.6 || !!next?.flying, real = mine ? next : null, p = mine ? ball : p0, q = spot(c, a.to, a.z1 ?? 1.7);
    // thrown and caught: there is no pass any more
    const over = take && !mine && [0.1, 0.3, 0.5, 0.8, 1.1].some((d) => flightAt(c.anim, Math.max(0, c.t - d))) ? 0 : 1, s = c.since - (a.delay ?? 0), on = easeOut(s / 0.5), L = a.lock === undefined ? 1 : smooth(a.lock, a.lock + 0.3, c.since);
    const m = p.clone().add(q).multiplyScalar(0.5);
    m.y = Math.max(p.y, q.y) + (a.peak ?? 0.9 + 0.12 * p.distanceTo(q));
    const flight = real?.way ?? Array.from({length: 49}, (_, i) => { const u = i / 48; return p.clone().multiplyScalar((1 - u) ** 2).add(m.clone().multiplyScalar(2 * u * (1 - u))).add(q.clone().multiplyScalar(u * u)); }), end = flight[48];
    const floor = a.mode === 'floor', free = floor || real?.flying ? null : clearOfRing(flight, c.cam);
    const way = floor ? [new THREE.Vector3(p.x, 0.02, p.z), new THREE.Vector3(end.x, 0.02, end.z)] : free ? free.way : flight, cum = [0];
    for (let i = 1; i < way.length; i++) cum.push(cum[i - 1] + way[i].distanceTo(way[i - 1]));
    const len = cum[cum.length - 1] || 1, at = (d: number) => { let i = 1; while (i < cum.length - 1 && cum[i] < d) i++; return way[i - 1].clone().lerp(way[i], (d - cum[i - 1]) / Math.max(1e-6, cum[i] - cum[i - 1])); };
    const s0 = floor ? 0.25 : 0.14, s1 = Math.max(s0 + 0.02, len - (floor ? 0.35 : 0.1)), tip = s0 + (s1 - s0) * on;
    // whole dashes: the first one leaves the ball, the last one ends in the hands; in flight the pattern stands still and the ball runs over it
    const f0 = real?.flying ? 1 : (s1 - s0) / Math.max(d0, Math.round((s1 - s0 + d1) / per) * per - d1);
    r.u.c.value.copy(ice).lerp(gold, take * L);
    r.set(Array.from({length: N}, (_, i) => at(s0 + ((s1 - s0) * i) / (N - 1))), () => S.w * 0.72, (i) => { const d = s0 + ((s1 - s0) * i) / (N - 1), f = (((s1 - d) / f0) % per + per) % per; return (s > 0 && d <= tip ? 1 : 0) * smooth(0, 0.05, Math.min(f, d0 - f) + 0.02) * (f < d0 + 0.01 ? 1 : 0); }, c.cam, 6);
    // a line that was drawn lower than the ball flies goes out as the ball leaves; the real one goes out in the hands
    r.u.k.value = c.k * over * (take ? 1 : 1 - 0.78 * L) * (a.gain ?? 1) * S.a * (real?.flying ? smooth(0.04, 0.2, real.left) : 1);
    const legs: [THREE.Vector3, number][] = [[end, smooth(0.75, 1, on)], [p, floor ? smooth(0, 0.3, on) : 0]];
    drop.forEach((x, j) => { const [v, k] = legs[j]; x.u.c.value.copy(r.u.c.value); x.set(Array.from({length: M}, (_, i) => new THREE.Vector3(v.x, 0.02 + (v.y - 0.16) * (i / (M - 1)), v.z)), () => 0.018, () => k, c.cam, 2.6); x.u.k.value = r.u.k.value * 0.75; });
  }};
});
/** {from, to?, peak?, frac?, delay?} (opt-in, Kansas High-Low 1 Jan 2027): the OTHER read on a decision frame, a shot that could be taken. A brief dashed gold arc (the dash of the line code) from the
 *  ball in the shooter's hands (over his head when he has no ball) towards the ring; frac = the share of the way that is drawn, so it never scores; no drop lines, it draws itself in 0.35 s and stands */
registerFx('jumperArc', (a, pal, ink) => {
  const N = 120, r = new Ribbon(N, a.color ?? pal.attack, ink, 1.25, true), S = LINES.pass, [d0, d1] = S.dash!, per = d0 + d1;
  return {object: r.mesh, update: (c: FxCtx) => {
    const ball = c.ball(), p0 = spot(c, a.from, a.z0 ?? 2.0), p = Math.hypot(ball.x - p0.x, ball.z - p0.z) < 1.2 ? ball.clone() : p0, q = spot(c, a.to ?? 'rim', 3.05), m = p.clone().add(q).multiplyScalar(0.5);
    m.y = Math.max(p.y, q.y) + (a.peak ?? 1.3);
    const way = Array.from({length: 61}, (_, i) => { const u = i / 60; return p.clone().multiplyScalar((1 - u) ** 2).add(m.clone().multiplyScalar(2 * u * (1 - u))).add(q.clone().multiplyScalar(u * u)); }), cum = [0];
    for (let i = 1; i < way.length; i++) cum.push(cum[i - 1] + way[i].distanceTo(way[i - 1]));
    const len = cum[cum.length - 1] || 1, at = (d: number) => { let i = 1; while (i < cum.length - 1 && cum[i] < d) i++; return way[i - 1].clone().lerp(way[i], (d - cum[i - 1]) / Math.max(1e-6, cum[i] - cum[i - 1])); };
    const s0 = a.skip ?? 0.3, s1 = Math.max(s0 + 0.3, len * (a.frac ?? 0.7)), on = easeOut((c.since - (a.delay ?? 0)) / 0.35), tip = s0 + (s1 - s0) * on;
    r.set(Array.from({length: N}, (_, i) => at(s0 + ((s1 - s0) * i) / (N - 1))), () => (a.width ?? S.w) * 0.72, (i) => { const d = s0 + ((s1 - s0) * i) / (N - 1), f = ((d - s0) % per + per) % per; return (on > 0 && d <= tip ? 1 : 0) * (f < d0 ? smooth(0, 0.04, Math.min(f, d0 - f) + 0.01) : 0); }, c.cam, 5);
    r.u.k.value = c.k * (a.gain ?? 1) * S.a;
  }};
});
/** column of light over an open player: {on, r?, h?}: brightest at the floor, its sides go out softly (no edge like a pane of glass). Only its far half is drawn: the light stands behind him, his body stays clean */
registerFx('column', (a, pal, ink) => {
  const R = a.r ?? 0.66, H = a.h ?? 3.1, g = new THREE.CylinderGeometry(R * 1.1, R, H, 64, 1, true);
  g.translate(0, H / 2, 0);
  const u = {c: {value: new THREE.Color(a.color ?? pal.attack)}, k: {value: 1}, H: {value: H}, s: {value: 0}, on: {value: 1}};
  const m = light('varying vec3 n, v; varying float h; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); n = normalize(normalMatrix * normal); v = normalize(-mv.xyz); h = position.y; gl_Position = projectionMatrix * mv; }',
    `varying vec3 n, v; varying float h; uniform vec3 c; uniform float k, H, s, on; void main(){ float f = abs(dot(normalize(n), normalize(v))); float e = f * f * f; float y = clamp(h / H, 0.0, 1.0);
      float rise = pow(0.5 + 0.5 * cos(6.2831853 * (y * 2.2 - s)), 14.0); float l = (0.44 + 0.10 * rise) * e * pow(1.0 - y, 1.9) * smoothstep(on + 0.02, on - 0.12, y) * k; gl_FragColor = ${ink > 0.5 ? 'vec4(c, clamp(l * 0.7, 0.0, 1.0))' : 'vec4(c * l, 1.0)'}; }`, u, ink);
  m.side = THREE.BackSide;
  const o = new THREE.Mesh(g, m);
  return {object: o, update: (c: FxCtx) => {
    const p = typeof a.on === 'string' ? c.foot(a.on) : a.on;
    o.position.set(p[0], 0.004, -p[1]);
    u.k.value = c.k * (a.gain ?? 0.85);
    u.s.value = c.clip * 0.55;
    u.on.value = 1.1 * easeOut(c.since / 0.5);
  }};
});
