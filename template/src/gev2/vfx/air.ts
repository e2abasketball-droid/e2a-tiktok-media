// E2A Graphics Engine V2, tactical effects in the air: ball trail V2, shot arc, passing arcs of a decision, column of light. Ribbons that face the
// camera, additive on dark and wood floors, painted on light ones; players in front hide them, the floor mirrors them.
import * as THREE from 'three';
import {flightAt, P3} from '../anim';
import type {FxCtx} from '../fx';
import {registerFx} from '../fx';
import {clamp, easeOut, HOOP, smooth} from './geom';

const V = (x: number, y: number, z: number) => new THREE.Vector3(...P3([x, y, z]));
const light = (vs: string, fs: string, u: Record<string, THREE.IUniform>, ink: number) => new THREE.ShaderMaterial({transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: u, vertexShader: vs, fragmentShader: fs,
  blending: ink > 0.5 ? THREE.NormalBlending : THREE.AdditiveBlending});
/** ribbon of n points with a hot core and a soft halo; half = half width in metres, never thinner than minPx on screen */
class Ribbon {
  mesh: THREE.Mesh;
  u: {c: {value: THREE.Color}; h: {value: THREE.Color}; k: {value: number}};
  private pos: Float32Array;
  private al: Float32Array;
  constructor(private n: number, color: string, ink: number, gain = 1.6) {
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
      ink > 0.5 ? 'varying float q, a; uniform vec3 c, h; uniform float k; void main(){ float x = abs(q); gl_FragColor = vec4(c, clamp(k * a * (smoothstep(0.42, 0.28, x) + 0.18 * (1.0 - x)), 0.0, 1.0)); }'
        : `varying float q, a; uniform vec3 c, h; uniform float k; void main(){ float x = abs(q); float s = pow(max(0.0, 1.0 - x), 2.6); gl_FragColor = vec4((c * s * 0.55 + h * smoothstep(0.30, 0.10, x)) * k * a * ${gain.toFixed(2)}, 1.0); }`, this.u, ink));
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

/** ball trail V2: {seconds?, width?, color?, always?}: hot core that leaves the ball and dissolves; only while the ball is in the air */
registerFx('trail', (a, pal, ink) => {
  const N = 48, sec = a.seconds ?? 0.5, r = new Ribbon(N, a.color ?? pal.pass, ink);
  return {object: r.mesh, update: (c: FxCtx) => {
    const T = Array.from({length: N}, (_, i) => -(sec * i) / (N - 1)), on = T.map((d) => (a.always || flightAt(c.anim, Math.max(0, c.t + d)) ? 1 : 0));
    r.set(T.map((d) => c.ball(d)), (i) => (a.width ?? 0.13) * (1 - 0.8 * (i / N)), (i) => on[i] * (1 - i / N) ** 1.7 * smooth(0, 0.06, i / N), c.cam, 3);
    r.u.k.value = c.k * (a.gain ?? 1);
  }};
});
/** {from, to}: path of the ball between two play times, drawn by the ball, it stays in the air until the item ends; ghost = the part still to come */
registerFx('shotArc', (a, pal, ink) => {
  const N = 72, r = new Ribbon(N, a.color ?? pal.attack, ink);
  return {object: r.mesh, update: (c: FxCtx) => {
    const t0 = c.mark(a.from), t1 = c.mark(a.to), T = Array.from({length: N}, (_, i) => t0 + ((t1 - t0) * i) / (N - 1));
    r.set(T.map((t) => c.ball(t - c.t)), () => a.width ?? 0.075, (i) => (T[i] <= c.t ? 0.5 + 0.5 * smooth(0.7, 0, c.t - T[i]) : a.ghost ? 0.3 * (Math.floor(i / 2) % 2) : 0) * smooth(0, 0.05, i / N), c.cam, 4);
    r.u.k.value = c.k * (a.gain ?? 0.9);
  }};
});
const spot = (c: FxCtx, v: any, z: number) => { if (v === 'rim') return V(HOOP[0], HOOP[1], 3.05); if (Array.isArray(v)) return V(v[0], v[1], v[2] ?? z); const p = c.foot(v); return V(p[0], p[1], z); };
/** {from, to, peak?, taken?, delay?, lock?}: arc of a pass that could be thrown; at `lock` it turns gold (taken) or fades */
registerFx('passArc', (a, pal, ink) => {
  const N = 56, r = new Ribbon(N, pal.space, ink), ice = new THREE.Color(pal.space), gold = new THREE.Color(pal.attack);
  return {object: r.mesh, update: (c: FxCtx) => {
    const p = spot(c, a.from, 1.5), q = spot(c, a.to, a.z1 ?? 1.7), s = c.since - (a.delay ?? 0), on = easeOut(s / 0.42), L = a.lock === undefined ? 1 : smooth(a.lock, a.lock + 0.3, c.since), pk = a.peak ?? 0.9 + 0.12 * p.distanceTo(q), m = p.clone().add(q).multiplyScalar(0.5);
    m.y = Math.max(p.y, q.y) + pk;
    const at = (u: number) => p.clone().multiplyScalar((1 - u) ** 2).add(m.clone().multiplyScalar(2 * u * (1 - u))).add(q.clone().multiplyScalar(u * u));
    const take = a.taken ? 1 : 0;
    r.u.c.value.copy(ice).lerp(gold, take * L);
    r.u.h.value.copy(r.u.c.value).lerp(new THREE.Color('#ffffff'), ink > 0.5 ? 0 : 0.5);
    r.set(Array.from({length: N}, (_, i) => at((i / (N - 1)) * on)), () => 0.05 + 0.03 * take * L, (i) => (0.35 + 0.65 * (i / N)) * (s > 0 ? 1 : 0) * smooth(0, 0.08, i / N), c.cam, 4);
    r.u.k.value = c.k * (take ? 1 : 1 - 0.78 * L) * (a.gain ?? 0.9);
  }};
});
/** column of light over an open player: {on, r?, h?}: brightest at the floor, thin rings of light rise in it */
registerFx('column', (a, pal, ink) => {
  const R = a.r ?? 0.66, H = a.h ?? 3.1, g = new THREE.CylinderGeometry(R * 1.1, R, H, 64, 1, true);
  g.translate(0, H / 2, 0);
  const u = {c: {value: new THREE.Color(a.color ?? pal.attack)}, k: {value: 1}, H: {value: H}, s: {value: 0}, on: {value: 1}};
  const m = light('varying vec3 n, v; varying float h; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); n = normalize(normalMatrix * normal); v = normalize(-mv.xyz); h = position.y; gl_Position = projectionMatrix * mv; }',
    `varying vec3 n, v; varying float h; uniform vec3 c; uniform float k, H, s, on; void main(){ float f = abs(dot(normalize(n), normalize(v))); float e = pow(clamp(1.0 - f, 0.0, 1.0), 1.2) * smoothstep(0.0, 0.42, f); float y = clamp(h / H, 0.0, 1.0);
      float rise = pow(0.5 + 0.5 * cos(6.2831853 * (y * 2.2 - s)), 14.0); float l = (0.06 + 1.0 * e + 0.16 * rise) * pow(1.0 - y, 2.3) * smoothstep(on + 0.02, on - 0.12, y) * k; gl_FragColor = ${ink > 0.5 ? 'vec4(c, clamp(l * 0.7, 0.0, 1.0))' : 'vec4(c * l, 1.0)'}; }`, u, ink);
  const o = new THREE.Mesh(g, m);
  return {object: o, update: (c: FxCtx) => {
    const p = typeof a.on === 'string' ? c.foot(a.on) : a.on;
    o.position.set(p[0], 0.004, -p[1]);
    u.k.value = c.k * (a.gain ?? 0.85);
    u.s.value = c.clip * 0.55;
    u.on.value = 1.1 * easeOut(c.since / 0.5);
  }};
});
void clamp;
