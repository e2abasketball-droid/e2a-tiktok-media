// E2A Padel Studio V2: the world of a padel film. New athletes with their own skeletons, real garments with simulated cloth, the racket as a rigid part of the
// right hand, one ball for the whole rally, broadcast light. Same shadows and film pipeline as Graphics Engine V2 (its files are not touched).
// A pure function of the frame: any frame can be rendered alone, in any order.
import * as THREE from 'three';
import type {Anim, RigDesc} from '../../gev2/anim';
import {P3, poseOf} from '../../gev2/anim';
import {Athlete, BODY} from '../../gev2/Athlete';
import type {AthleteModel} from '../../gev2/Athlete';
import type {FaceNow} from '../../gev2/face';
import {handsAt} from '../../gev2/hands';
import {buildEnv, buildLights} from '../../gev2/lights';
import type {LightPreset} from '../../gev2/lights';
import type {Grade} from '../../gev2/post';
import {Pipeline, TIERS} from '../../gev2/post';
import {LATE, patch, rep, SHADOW} from '../../gev2/shader';
import {PLAYERS2} from './cast';
import type {Brand} from './court';
import {CLIENT_001, Court} from './court';
import {Graphics} from './gfx';
import {Racket} from './racket';
import type {CamKey, Film, Shot, V3} from './spec';
import {curve, playTime, shotAt} from './spec';
import {Hall} from './hall';
import type {WearData} from './wear';
import {Wear} from './wear';

export type Loaded = {anim: Anim; logo: THREE.Texture; models: Record<string, {scene: THREE.Group; rig: RigDesc; model: AthleteModel; wear: WearData}>};
type Padel = {ball: {fps: number; pos: number[]}; paddles: Record<string, {P: number[]; A: number[]; N: number[]}>; look: Record<string, number[]>; lookStep: number; hits: Record<string, [number, V3]>; events: {k: string; t: number; p: V3; surf: string}[]; sc: Record<string, number>};

/** match night in a bright hall: four LED banks over the court (soft crossed shadows), a warm and a cool kicker that draw the outline of the players */
const LIGHT: LightPreset = {body: 1.5, bounce: 0.55, front: 0.15, pure: [0.22, 0.10], env: {top: '#1A2E3A', horizon: '#28505F', floor: '#17607F', boxes: 8, boxK: 8, boxColor: '#F8FBFF', front: 0.8, k: 0.95}, hemi: ['#EAF3F8', '#23708C', 0.62],
  lights: [{color: '#FFF8EF', k: 2.75, from: [7, -5, 13], shadow: 0.032}, {color: '#F1F7FF', k: 1.9, from: [-7.5, 8, 13], shadow: 0.038}, {color: '#FFA45E', k: 1.25, from: [-10, -7, 5]}, {color: '#9BE2FF', k: 1.45, from: [10, 8, 6]}],
  pool: {r0: 14, r1: 28, min: 0.6}, crowd: 0, haze: {color: '#1B4A5C', k: 0.0045}};
const GRADE: Grade = {exposure: 1.06, tone: 'neutral', contrast: 1.06, sat: 1.05, lift: [0.001, 0.003, 0.006], gamma: [1.01, 1.01, 1.02], gain: [1, 1, 1], shadowTint: '#0F3040', highTint: '#FFF6EA', split: 0.08, vignette: 0.18, grain: 0.007, bloom: 0.34, bloomThr: 1.2, sharpen: 0.35};

const FRONT = {uFront: {value: LIGHT.front ?? 0.1}, uPure: {value: new THREE.Vector2(...(LIGHT.pure ?? [0, 0]))}};
LATE.push((m, key, sh) => {
  if (!/^(skin|fabric|trim|elastic|hair|shoe|sole|eye|frame|other)/.test(key)) return;
  Object.assign(sh.uniforms, FRONT);
  const skin = key.startsWith('skin'), cloth = /^(fabric|trim|elastic)/.test(key);
  if (skin) {
    // skin more than 7 cm inside a sleeve, collar or trouser leg is never seen: it is not drawn. Nearer to the hem it lies a little deeper along the ray, so it cannot come through a fold
    sh.vertexShader = rep(rep('attribute float aCover; varying float vCover;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n  vCover = aCover;'), '#include <project_vertex>', `#include <project_vertex>
    { float k = smoothstep(0.004, 0.030, aCover); gl_Position = projectionMatrix * vec4(mvPosition.xyz * (1.0 + 0.022 * k / max(length(mvPosition.xyz), 0.2)), 1.0); }`);
    sh.fragmentShader = rep('varying float vCover;\n' + sh.fragmentShader, '#include <map_fragment>', `#include <map_fragment>
    if (vCover > 0.070) discard;
    { vec3 c = diffuseColor.rgb; float ex = max(0.0, c.r / (c.g + 1e-3) - 1.9); diffuseColor.g *= 1.0 + 0.30 * ex; diffuseColor.b *= 1.0 + 0.22 * ex; diffuseColor.r *= 1.0 - 0.05 * min(ex, 1.5); }      // knees and elbows less red than in the scan
    diffuseColor.rgb *= 1.0 - 0.45 * smoothstep(0.0, 0.060, vCover);`);
  }
  sh.fragmentShader = 'uniform float uFront; uniform vec2 uPure;\n' + rep(sh.fragmentShader, '#include <opaque_fragment>', `
    { vec3 e2aC = max(diffuseColor.rgb, vec3(0.006));
      ${skin || cloth ? `vec3 e2aL = outgoingLight / e2aC; outgoingLight = mix(outgoingLight, e2aC * dot(e2aL, vec3(0.2126, 0.7152, 0.0722)), uPure.${skin ? 'x' : 'y'});` : ''}
      float e2aN = saturate(dot(normal, normalize(vViewPosition)));
      outgoingLight += diffuseColor.rgb * uFront * (0.30 + 0.70 * e2aN)${skin ? ' * mix(3.0, 1.0, smoothstep(0.02, 0.30, dot(e2aC, vec3(0.2126, 0.7152, 0.0722))))' : ''}; }
    #include <opaque_fragment>`);
});

export const BALL_R = 0.0325;
const HITTER: Record<string, string> = {serve: 'S1', return: 'R1', volley: 'S1', error: 'R2'};
const ballMesh = () => {
  const m = patch(new THREE.MeshStandardMaterial({color: '#D3EA1C', roughness: 0.96}), 'pball', (sh) => {
    sh.vertexShader = rep('varying vec3 vB;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n vB = normalize(position);');
    sh.fragmentShader = rep(rep('varying vec3 vB;\nfloat bH(vec3 p){ return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }\n' + sh.fragmentShader, '#include <map_fragment>', `#include <map_fragment>
      { vec3 q = vB; float s = abs(q.z - 0.62 * (q.x * q.x - q.y * q.y) * 1.35); float a = fwidth(s) + 1e-4; float seam = 1.0 - smoothstep(0.045, 0.045 + a, s);
        float fuzz = bH(floor(q * 70.0)); diffuseColor.rgb *= 1.0 - 0.16 * fuzz * (1.0 - smoothstep(0.01, 0.05, a)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.90, 0.92, 0.86), seam); }`),
    '#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      { float rimB = pow(1.0 - saturate(dot(normalize(vNormal), normalize(vViewPosition))), 2.0); totalEmissiveRadiance += diffuseColor.rgb * (0.26 + 0.30 * rimB); }`);      // felt catches the light at its edge
  });
  const b = new THREE.Mesh(new THREE.SphereGeometry(BALL_R, 40, 26), m);
  b.castShadow = true;
  b.layers.enable(1);
  return b;
};
const blob = () => {
  const m = new THREE.ShaderMaterial({vertexShader: 'varying vec2 vU; void main(){ vU = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'varying vec2 vU; uniform float a; void main(){ gl_FragColor = vec4(0.0, 0.01, 0.015, a * pow(max(0.0, 1.0 - length(vU)), 1.4)); }', uniforms: {a: {value: 0.6}}, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6});
  const o = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m);
  o.rotation.x = -Math.PI / 2;
  o.renderOrder = 3;
  return {o, a: m.uniforms.a};
};
const at3 = (a: ArrayLike<number>, n: number, f: number): V3 => { const x = Math.max(0, Math.min(n - 1, f)), i = Math.min(n - 2, Math.floor(x)), u = x - i; return [0, 1, 2].map((j) => a[i * 3 + j] + (a[i * 3 + 3 + j] - a[i * 3 + j]) * u) as V3; };
const hash = (s: string) => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return ((h >>> 0) % 997) / 997; };

export class PadelWorld2 {
  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera();
  athletes: Record<string, Athlete> = {};
  rackets: Record<string, Racket> = {};
  wears: Record<string, Wear> = {};
  court: Court;
  hall: Hall;
  ball = ballMesh();
  private shade = blob();
  private pipe: Pipeline;
  private gfx = new Map<Shot, Graphics>();
  private P: Padel;
  private brand: Brand = CLIENT_001;
  private focusZ = 0;
  private press = new THREE.Vector3();
  private contacts: {t: number; n: THREE.Vector3; k: number}[] = [];
  /** size of the ball on the screen, flattened against what it touches (the touching side stays where it is) */
  private shape(z: number) {
    const k = this.press.length(), b = this.ball;
    b.scale.setScalar(z);
    if (k < 1e-3) return;
    const n = this.press.clone().divideScalar(k);
    b.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), n);
    b.scale.set(z * (1 + 0.45 * k), z * (1 + 0.45 * k), z * (1 - k));
    b.position.addScaledVector(n, -BALL_R * z * k);
  }
  constructor(private gl: THREE.WebGLRenderer, readonly film: Film, private d: Loaded, private W: number, private H: number) {
    const tier = TIERS[film.tier];
    SHADOW.blocker = tier.blocker;
    SHADOW.taps = tier.taps;
    gl.shadowMap.enabled = true;
    gl.shadowMap.type = THREE.PCFShadowMap;
    this.P = (d.anim.extra as unknown as {padel: Padel}).padel;
    const s = this.scene, L = LIGHT;
    s.environment = buildEnv(gl, L.env);
    s.environmentIntensity = L.env.k;
    s.add(buildLights(L, [0, 10], {map: film.tier === 'DEVELOPMENT' ? 2048 : 3072, half: 11.2}));
    this.court = new Court(this.brand);
    this.hall = new Hall(this.brand, d.logo);
    s.add(this.court.group, this.hall.group, this.ball, this.shade.o);
    const E = L.lights.reduce((k, l) => k + (l.shadow ? (l.k * l.from[2]) / Math.hypot(...l.from) : 0), 0);
    BODY.uBounce.value.set(this.brand.turf).lerp(new THREE.Color(0.12, 0.14, 0.15), 0.6).multiplyScalar(E * (L.bounce ?? 0.5));
    BODY.uFill.value = L.body ?? 1;
    for (const id of Object.keys(d.anim.players)) {
      const m = d.models[id], man = PLAYERS2[id];
      const a = new Athlete(m.scene, m.rig, d.anim.bones, m.model, {kit: man.base, num: '', skin: 0, hair: 0, character: man.character});
      const body = a.obj.getObjectByName('E2A_Body') as THREE.SkinnedMesh, cover = new Float32Array(m.wear.bin, ...m.wear.meta.body.cover);
      if (cover.length !== body.geometry.attributes.position.count) throw new Error(`padel: the clothes of ${id} were made for another body`);
      body.geometry.setAttribute('aCover', new THREE.BufferAttribute(cover, 1));
      this.athletes[id] = a;
      this.wears[id] = new Wear(m.wear, body, man.kit, d.logo);
      const r = new Racket(man.pala, body, m.rig, d.anim.players[id].sc);
      this.rackets[id] = r;
      s.add(a.obj, r.group, r.cord);
    }
    for (const e of this.P.events) if (e.k === 'bounce' || e.k === 'wall') this.contacts.push({t: e.t, n: e.k === 'wall' ? new THREE.Vector3(e.p[0] < 0 ? 1 : -1, 0, 0) : new THREE.Vector3(0, 1, 0), k: 0.13});
    for (const [k, h] of Object.entries(this.P.hits)) { const id = HITTER[k]; if (!id) continue; const r = this.racketAt(id, h[0]), n = new THREE.Vector3(...P3(r.N)).normalize(), to = new THREE.Vector3(...P3(this.ballAt(h[0]))).sub(new THREE.Vector3(...P3(r.C))); if (n.dot(to) < 0) n.negate(); this.contacts.push({t: h[0], n, k: 0.24}); }
    this.pipe = new Pipeline(gl, W, H, tier);
  }
  ballAt(t: number): V3 { return at3(this.P.ball.pos, this.P.ball.pos.length / 3, t * this.P.ball.fps); }
  hips(id: string, t: number): V3 { const h = this.d.anim.players[id].hips; return at3(h as unknown as number[], this.d.anim.n, t * this.d.anim.fps); }
  /** grip point and axes of a racket as they were solved (play metres) */
  racketAt(id: string, t: number) { const q = this.P.paddles[id], n = this.d.anim.n, f = t * this.d.anim.fps, P = at3(q.P, n, f), A = at3(q.A, n, f), N = at3(q.N, n, f); return {P, A, N, C: P.map((v, j) => v + 0.215 * A[j]) as V3}; }
  place(id: string, t: number): V3 { if (id === 'ball') return this.ballAt(t); const m = /^(\w+)\.(racket|head)$/.exec(id); if (!m) return this.hips(id, t); if (m[2] === 'racket') return this.racketAt(m[1], t).C; const h = this.hips(m[1], t); return [h[0], h[1], h[2] + 0.62]; }
  /** calm place of a player or the ball for a camera that goes with him: weighted mean of the video seconds around now */
  private calm(id: string, s: Shot, v: number): V3 {
    const o: V3 = [0, 0, 0], h = (s.calm ?? 0.35) / 7; let w = 0;
    for (let i = -7; i <= 7; i++) { const k = 1 - Math.abs(i) / 8, t = playTime(s, Math.max(s.from, Math.min(s.to, v + i * h))), p = this.place(id, t); for (let j = 0; j < 3; j++) o[j] += p[j] * k; w += k; }
    return [o[0] / w, o[1] / w, o[2] / w];
  }
  camAt(s: Shot, v: number) {
    const K = s.cam, X = K.map((k) => k.at), g = (f: (k: CamKey) => number) => curve(X, K.map(f), v);
    const abs = (k: CamKey, w: 'pos' | 'tgt'): V3 => { const rel = w === 'tgt' ? (k.relTgt ?? k.rel) : k.rel; if (!rel) return k[w]; const c = this.calm(rel, s, v), z = w === 'tgt' ? k.relZ : undefined; return [k[w][0] + c[0], k[w][1] + c[1], k[w][2] + (z ? z * c[2] : 0)]; };
    const A = K.map((k) => abs(k, 'pos')), B = K.map((k) => abs(k, 'tgt')), c = (M: V3[]) => [0, 1, 2].map((j) => curve(X, M.map((m) => m[j]), v)) as V3;
    return {pos: c(A), tgt: c(B), fov: g((k) => k.fov), roll: g((k) => k.roll ?? 0)};
  }
  applyCam(cam: THREE.PerspectiveCamera, s: Shot, v: number) {
    const k = this.camAt(s, v);
    cam.fov = k.fov; cam.aspect = this.W / this.H; cam.near = 0.10; cam.far = 90;
    cam.position.set(...P3(k.pos));
    const down = Math.abs(k.tgt[0] - k.pos[0]) + Math.abs(k.tgt[1] - k.pos[1]) < 0.02 * Math.abs(k.tgt[2] - k.pos[2]);
    cam.up.set(0, down ? 0 : 1, down ? -1 : 0);
    cam.lookAt(...P3(k.tgt));
    if (k.roll) cam.rotateZ((k.roll * Math.PI) / 180);
    cam.updateProjectionMatrix();
    cam.updateMatrixWorld(true);
    return k;
  }
  private face(id: string, t: number): FaceNow {
    const a = this.d.anim, L = this.P.look[id], p = at3(L, L.length / 3, (t * a.fps) / this.P.lookStep), seed = hash(id);
    let b = 0.4 + 2.2 * seed, i = 0, blink = 0;
    const hit = Object.values(this.P.hits).map((h) => h[0]);
    while (b < t + 0.3) { let c = b; for (const h of hit) if (Math.abs(c - h) < 0.35) c = h + 0.42; const u = t - c; if (u > -0.05 && u < 0.11) blink = Math.max(blink, u < 0 ? 1 + u / 0.05 : u < 0.015 ? 1 : 1 - (u - 0.015) / 0.095); b += 2.4 + 2.6 * ((seed * 13.7 + i * 0.618) % 1); i++; }
    const q = this.hips(id, t), r = this.hips(id, Math.max(0, t - 0.5)), v = Math.hypot(q[0] - r[0], q[1] - r[1]) / 0.5;
    const effort = hit.reduce((k, h) => Math.max(k, Math.exp(-(((t - h) / 0.16) ** 2))), 0);
    return {to: p, blink, narrow: 0.12, breathe: 0.12 + 0.12 * Math.min(1, v / 3) * (1 + Math.sin(t * 4.4 + seed * 6)), focus: 0.42 + 0.25 * effort};
  }
  pose(t: number) {
    const a = this.d.anim;
    for (const [id, at] of Object.entries(this.athletes)) {
      at.pose(poseOf(a, id, t), a.players[id].sc, handsAt(a, id, t));
      at.look(this.face(id, t));
      this.rackets[id].pose();
      this.wears[id].pose(t);
    }
    const b = this.ballAt(t);
    this.ball.position.set(...P3(b));
    this.ball.rotation.set(t * 23.0, t * 9.1, 0);
    // felt and rubber give way for a few milliseconds against racket, turf and glass
    this.press.set(0, 0, 0);
    for (const q of this.contacts) { const u = (t - q.t) / 0.0035; if (Math.abs(u) < 2.5) this.press.copy(q.n).multiplyScalar(q.k * Math.exp(-u * u)); }
    const h = Math.max(0, b[2] - BALL_R), r = 0.050 + 0.06 * Math.min(1, h), inside = Math.abs(b[0]) < 5 && b[1] > 0 && b[1] < 20;
    this.shade.o.position.set(b[0], 0.006, -b[1]);
    this.shade.o.scale.set(r * 2, r * 2, 1);
    this.shade.a.value = inside ? 0.62 * Math.exp(-h * 0.9) : 0;
    this.shade.o.visible = inside;
  }
  private seenAt = new Map<string, number>();
  /** video second at which a shot shows a play second (its start when it is already past) */
  private seen(s: Shot, at: number) {
    const key = `${s.id}|${at}`; let q = this.seenAt.get(key);
    if (q === undefined) { q = s.to; for (let v = s.from; v <= s.to; v += 1 / 120) if (playTime(s, v) >= at) { q = v; break; } this.seenAt.set(key, q); }
    return q;
  }
  render(v: number, frame: number) {
    const {film} = this, s = shotAt(film, v), t = playTime(s, v);
    this.pose(t);
    const k = this.applyCam(this.camera, s, v);
    this.court.hide(s.hide ?? []);
    this.hall.hide(s.hide ?? [], k.pos, t);
    // the ball is never smaller than ballPx on the screen: wide shots stay readable. Close shots show its true size
    const bp = this.ball.position, dist = bp.distanceTo(this.camera.position), px = (2 * BALL_R * this.H) / (2 * dist * Math.tan((k.fov * Math.PI) / 360)), want = (s.ballPx ?? 11) * (Math.min(this.W, this.H) / 1080);
    const z = Math.max(1, Math.min(2.4, want / px));
    this.shape(z);
    if (bp.y < BALL_R * z * (1 - this.press.length())) bp.y = BALL_R * z * (1 - this.press.length());
    for (const g of this.gfx.values()) g.group.visible = false;
    let g = this.gfx.get(s);
    if (!g) { g = new Graphics(s.gfx ?? [], {place: (id, x) => this.place(id, x), ball: (x) => this.ballAt(x)}, Math.min(this.W, this.H) / 1080); this.gfx.set(s, g); this.scene.add(g.group); }
    g.group.visible = true;
    g.draw(v, t, this.camera, this.H, (at) => this.seen(s, at));
    const F = s.focus;
    let focus;
    if (F?.length) {
      const X = F.map((q) => q.at), d = F.map((q) => { const p = typeof q.on === 'string' ? this.place(q.on, t) : q.on, w = new THREE.Vector3(...P3(p)).applyMatrix4(this.camera.matrixWorldInverse); return Math.max(0.3, -w.z); });
      focus = {dist: curve(X, d, v), aperture: curve(X, F.map((q) => q.aperture), v), range: curve(X, F.map((q) => q.range ?? 0), v)};
    }
    this.focusZ = focus?.dist ?? 0;
    const sub = s.blur ? (o: number) => { const vv = v + (o * TIERS.ULTRA.shutter * 1.2) / film.fps, tt = playTime(s, vv); this.pose(tt); this.shape(z); this.applyCam(this.camera, s, vv); } : undefined;
    this.pipe.render({scene: this.scene, camera: this.camera, court: {u: {}}, grade: {...GRADE, exposure: GRADE.exposure * (s.exposure ?? 1)}, focus, seed: frame, reflect: false, sub, n: typeof s.blur === 'number' ? s.blur : undefined}, {color: LIGHT.haze!.color, k: LIGHT.haze!.k});
  }
  dispose() { this.pipe.dispose(); }
}
