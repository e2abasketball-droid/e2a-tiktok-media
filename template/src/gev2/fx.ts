// E2A Graphics Engine V2: light that lives in the scene (not on the floor and not on the screen). Same idea as the floor painters:
// a registry of small effects, named in the spec: "fx": [{"fx": "ballTrail", "t0": "roll", "t1": "make"}].
// Effects are additive, never write depth, are occluded by the players and are mirrored by the floor.
// Write one:  registerFx('myThing', (a) => ({object, update: (c) => { ...c.t, c.ball(-0.1), c.player('O5'), c.k (fade 0..1) }}));
import * as THREE from 'three';
import type {Play} from '../tactical/play.ts';
import type {Anim} from './anim';
import {ballAt, flightAt, hipsAt, P3} from './anim';
import type {Palette, V2} from './floorLayer';
import {clamp01} from './shader';
import {groundAt, markOf} from './vfx/geom';

export type FxItem = {fx: string; args?: any; /** name of the idea it belongs to (director) */ beat?: string; t0?: number | string; t1?: number | string; in?: number; out?: number; /** life in CLIP seconds instead of play seconds */ clip?: [number, number]};
export type FxCtx = {t: number; clip: number; k: number; since: number; cam: THREE.PerspectiveCamera; pal: Palette; anim: Anim;
  ball: (dt?: number) => THREE.Vector3; player: (id: string, dt?: number) => THREE.Vector3; /** steady ground point under the drawn body, play metres */ foot: (id: string) => V2; mark: (m: number | string) => number};
export type Fx = {object: THREE.Object3D; update: (c: FxCtx) => void};
const reg = new Map<string, (args: any, pal: Palette, ink: number) => Fx>();
/** ink = 1 on light floors: additive light would vanish there, draw paint instead */
export const registerFx = (name: string, f: (args: any, pal: Palette, ink: number) => Fx) => { reg.set(name, f); };
export const fxNames = () => [...reg.keys()];

export class FxLayer {
  group = new THREE.Group();
  private items: {it: FxItem; fx: Fx}[] = [];
  constructor(private list: FxItem[], private anim: Anim, private play: Play | undefined, private pal: Palette) { this.build(0); }
  /** ink = 1: light floor, paint instead of light (World.ts knows the style) */
  build(ink: number) {
    this.group.clear();
    this.items = this.list.map((it) => {
      const f = reg.get(it.fx);
      if (!f) throw new Error(`gev2: unknown effect "${it.fx}" (known: ${fxNames().join(', ')})`);
      const fx = f(it.args ?? {}, this.pal, ink);
      fx.object.traverse((o) => { o.frustumCulled = false; o.layers.enable(1); });
      this.group.add(fx.object);
      return {it, fx};
    });
  }
  private mark = (m: number | string) => markOf((this.play as any)?.marks, m);
  update(t: number, clip: number, cam: THREE.PerspectiveCamera) {
    const cl = (x: number) => Math.max(0, Math.min(this.anim.duration, x));
    for (const {it, fx} of this.items) {
      const [a, b] = it.clip ?? [it.t0 === undefined ? -1e9 : this.mark(it.t0), it.t1 === undefined ? 1e9 : this.mark(it.t1)], now = it.clip ? clip : t;
      const k = clamp01((now - a) / (it.in ?? 0.25)) * clamp01((b - now) / (it.out ?? 0.25));
      fx.object.visible = k > 0.001;
      if (k > 0.001) fx.update({t, clip, k, since: now - a, cam, pal: this.pal, anim: this.anim, mark: this.mark, foot: (id) => groundAt(this.anim, id, t),
        ball: (dt = 0) => new THREE.Vector3(...P3(ballAt(this.anim, cl(t + dt)))), player: (id, dt = 0) => new THREE.Vector3(...P3(hipsAt(this.anim, id, cl(t + dt))))});
    }
  }
}

const additive = (vs: string, fs: string, u: Record<string, THREE.IUniform>) => new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: u, vertexShader: vs, fragmentShader: fs});

/** soft ribbon behind the ball: {seconds?, width?, color?, gain?, always?} ; by default only while the ball is in the air */
registerFx('ballTrail', (a, pal) => {
  const N = 40, sec = a.seconds ?? 0.42, w = a.width ?? 0.085, g = new THREE.BufferGeometry();
  const pos = new Float32Array((N + 1) * 6), uv = new Float32Array((N + 1) * 4), idx: number[] = [];
  for (let i = 0; i <= N; i++) { uv.set([i / N, 0, i / N, 1], i * 4); if (i < N) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); }
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setIndex(idx);
  const u = {c: {value: new THREE.Color(a.color ?? pal.pass)}, k: {value: 1}};
  const m = additive('varying vec2 q; void main(){ q = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    'varying vec2 q; uniform vec3 c; uniform float k; void main(){ float e = clamp(1.0 - abs(q.y * 2.0 - 1.0), 0.0, 1.0); float f = (1.0 - q.x) * (1.0 - q.x) * smoothstep(0.0, 0.10, q.x); gl_FragColor = vec4(c * k * f * (0.35 * e + 1.1 * pow(e, 5.0)), 1.0); }', u);
  return {object: new THREE.Mesh(g, m), update: (c) => {
    let live = 0;
    const side = new THREE.Vector3(), dir = new THREE.Vector3(), view = new THREE.Vector3();
    let p = c.ball(0);
    for (let i = 0; i <= N; i++) {
      const dt = (-sec * i) / N, q = c.ball(-(sec * (i + 1)) / N);
      dir.copy(p).sub(q);
      if (dir.lengthSq() > 1e-8) side.crossVectors(dir, view.copy(c.cam.position).sub(p)).normalize();
      const r = w * (1 - 0.75 * (i / N));
      pos.set([p.x + side.x * r, p.y + side.y * r, p.z + side.z * r, p.x - side.x * r, p.y - side.y * r, p.z - side.z * r], i * 6);
      if (a.always || flightAt(c.anim, Math.max(0, c.t + dt))) live++;
      p = q;
    }
    g.attributes.position.needsUpdate = true;
    u.k.value = c.k * (a.gain ?? 2.2) * (live / (N + 1));
  }};
});

/** column of light over a player or a point, for one key instant: {on: 'O5' | [x, y], r?, h?, color?, gain?} */
registerFx('beacon', (a, pal) => {
  const R = a.r ?? 0.62, H = a.h ?? 3.4, g = new THREE.CylinderGeometry(R * 1.12, R, H, 48, 1, true);
  g.translate(0, H / 2, 0);
  const u = {c: {value: new THREE.Color(a.color ?? pal.attack)}, k: {value: 1}, H: {value: H}};
  const m = additive('varying vec3 n, v; varying float h; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); n = normalize(normalMatrix * normal); v = normalize(-mv.xyz); h = position.y; gl_Position = projectionMatrix * mv; }',
    'varying vec3 n, v; varying float h; uniform vec3 c; uniform float k, H; void main(){ float f = abs(dot(normalize(n), normalize(v))); float e = pow(clamp(1.0 - f, 0.0, 1.0), 1.6) * smoothstep(0.0, 0.25, f); float y = clamp(h / H, 0.0, 1.0); gl_FragColor = vec4(c * k * (0.10 + 0.9 * e) * pow(1.0 - y, 2.2), 1.0); }', u);
  const o = new THREE.Mesh(g, m);
  return {object: o, update: (c) => {
    const p = typeof a.on === 'string' ? c.player(a.on) : new THREE.Vector3(...P3([a.on[0], a.on[1], 0]));
    o.position.set(p.x, 0.004, p.z);
    u.k.value = c.k * (a.gain ?? 0.9);
  }};
});
