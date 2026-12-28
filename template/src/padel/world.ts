// E2A Padel Studio: the world of a padel film. Same athletes, lights, shadows and film pipeline as Graphics Engine V2; own court, rackets, ball and graphics.
// A pure function of the frame: any frame can be rendered alone, in any order.
import * as THREE from 'three';
import type {Anim, RigDesc} from '../gev2/anim';
import {P3, poseOf, RIGS} from '../gev2/anim';
import {Athlete, BODY} from '../gev2/Athlete';
import type {AthleteModel} from '../gev2/Athlete';
import type {Character} from '../gev2/cast';
import {CAST} from '../gev2/cast';
import type {FaceNow} from '../gev2/face';
import {handsAt} from '../gev2/hands';
import type {Kit} from '../gev2/kits';
import {buildEnv, buildLights} from '../gev2/lights';
import type {LightPreset} from '../gev2/lights';
import type {Grade} from '../gev2/post';
import {Pipeline, TIERS} from '../gev2/post';
import {LATE, patch, rep, SHADOW} from '../gev2/shader';
import type {Brand} from './court';
import {CLIENT_001, PadelCourt} from './court';
import {Graphics} from './gfx';
import {makeCord, makePala, PALAS} from './pala';
import type {PalaLook} from './pala';
import {growSleeves} from './sleeves';
import type {CamKey, Film, Shot, V3} from './spec';
import {curve, playTime, shotAt} from './spec';
import {Venue} from './venue';

export type Loaded = {anim: Anim; logo: THREE.Texture; models: Record<string, {scene: THREE.Group; rig: RigDesc; model: AthleteModel; extras?: THREE.Group}>};
type Padel = {ball: {fps: number; pos: number[]}; paddles: Record<string, {C: number[]; A: number[]; N: number[]}>; look: Record<string, number[]>; hits: Record<string, [number, V3]>; events: {k: string; t: number; p: V3; surf: string}[]};

const KIT_O: Kit = {jersey: '#F05A00', side: '#C94A00', trim: '#D85000', number: '#FFFFFF', outline: '#F05A00', shorts: '#0B2F3E', stripe: '#F05A00', sock: '#F4F5F5', shoe: '#F4F6F6', shoeAccent: '#FE6A00', sole: '#E9ECEC'};
const KIT_X: Kit = {jersey: '#00709B', side: '#00557A', trim: '#005F86', number: '#FFFFFF', outline: '#00668E', shorts: '#F0F3F4', stripe: '#00668E', sock: '#F4F5F5', shoe: '#F4F6F6', shoeAccent: '#0084B5', sole: '#E9ECEC'};
type Man = {profile: string; character: Character; kit: Kit; pala: PalaLook};
/** four fictional players: heights come from the play, bodies and faces from the E2A cast */
export const PLAYERS: Record<string, Man> = {
  S1: {profile: 'alero', character: {...CAST.c7, profile: undefined, wear: ['Wristband_L']} as Character, kit: KIT_O, pala: PALAS.orange},
  S2: {profile: 'escolta', character: {...CAST.c3, profile: undefined, wear: []} as Character, kit: KIT_O, pala: PALAS.orange},
  R1: {profile: 'escolta', character: {...CAST.c2, profile: undefined, wear: ['Wristband_R', 'Headband']} as Character, kit: KIT_X, pala: PALAS.petrol},
  R2: {profile: 'base', character: {...CAST.c12, profile: undefined, hair: true, cut: 'fade', wear: ['Wristband_L']} as Character, kit: KIT_X, pala: PALAS.petrol},
};
/** four banks of white LED over the court (as a padel court has them), soft crossed shadows, a thin orange and a thin cool rim: the two colours of the brand */
const LIGHT: LightPreset = {body: 1.55, bounce: 0.5, front: 0.16, pure: [0.25, 0.15], env: {top: '#10202A', horizon: '#16323F', floor: '#145069', boxes: 8, boxK: 7, boxColor: '#F6FBFF', front: 0.7, k: 0.85}, hemi: ['#E3EEF4', '#1F6079', 0.55],
  lights: [{color: '#FFF9F2', k: 2.6, from: [7, -6, 14], shadow: 0.035}, {color: '#F3F8FF', k: 1.7, from: [-7.5, 7, 14], shadow: 0.04}, {color: '#FF9A4D', k: 1.1, from: [-10, -7, 5]}, {color: '#9BE2FF', k: 1.3, from: [10, 8, 6]}],
  pool: {r0: 12, r1: 24, min: 0.5}, crowd: 0, haze: {color: '#12384A', k: 0.004}};
const GRADE: Grade = {exposure: 0.96, tone: 'neutral', contrast: 1.05, sat: 1.06, lift: [0.001, 0.003, 0.006], gamma: [1.01, 1.01, 1.02], gain: [1, 1, 1], shadowTint: '#0F3040', highTint: '#FFF6EA', split: 0.08, vignette: 0.22, grain: 0.008, bloom: 0.42, bloomThr: 1.15, sharpen: 0.35};

// light from beside the lens on the players only (see gev2 World.ts, whose uniforms are private to it)
const FRONT = {uFront: {value: LIGHT.front ?? 0.1}, uPure: {value: new THREE.Vector2(...(LIGHT.pure ?? [0, 0]))}};
/** hem of the shorts over the floor in the rest pose of the 2.1 m body */
const HEM_Y = 0.785;
LATE.push((m, key, sh) => {
  if (!/^(skin|fabric|trim|elastic|hair|shoe|sole|eye|frame|other)/.test(key)) return;
  Object.assign(sh.uniforms, FRONT);
  // padel shorts end above the knee: a clean cut with a stitched hem
  if (m.name === 'E2A_shorts') sh.fragmentShader = rep(sh.fragmentShader, '#include <map_fragment>', `#include <map_fragment>
    { float hem = ${HEM_Y.toFixed(3)} + 0.02 * smoothstep(0.0, 0.2, abs(vBind.x)); if (vBind.y < hem) discard;
      float up = vBind.y - hem, aw = fwidth(up) + 1e-5;                 // a binding in the colour of the side stripe: the hem reads as a hem when a lunge opens the leg
      diffuseColor.rgb = mix(texture2D(map, vec2(0.0, vMapUv.y)).rgb, diffuseColor.rgb, smoothstep(-aw, aw, up - 0.015));
      diffuseColor.rgb *= 1.0 - 0.30 * smoothstep(0.0024, 0.0004, abs(up - 0.0165)) - 0.18 * smoothstep(0.0020, 0.0004, abs(up - 0.024)); }`);
  // the binding round the armholes would give away the vest under the T-shirt
  if (m.name === 'E2A_JerseyTrim') sh.fragmentShader = rep(sh.fragmentShader, '#include <map_fragment>', '#include <map_fragment>\n    if (abs(vBind.x) > 0.118) discard;');
  const skin = key.startsWith('skin'), cloth = /^(fabric|trim|elastic)/.test(key);
  // in a deep lunge the thigh comes through the front of the shorts: the skin that lies under them is drawn 7 cm deeper, at the same place of the picture
  if (skin) sh.vertexShader = rep(sh.vertexShader, '#include <project_vertex>', `#include <project_vertex>
    { float e2aK = smoothstep(${(HEM_Y - 0.10).toFixed(3)}, ${(HEM_Y + 0.02).toFixed(3)}, position.y) * (1.0 - smoothstep(1.16, 1.22, position.y)) * step(abs(position.x), 0.30);
      gl_Position = projectionMatrix * vec4(mvPosition.xyz * (1.0 + 0.07 * e2aK / length(mvPosition.xyz)), 1.0); }`);
  sh.fragmentShader = 'uniform float uFront; uniform vec2 uPure;\n' + rep(sh.fragmentShader, '#include <opaque_fragment>', `
    { vec3 e2aC = max(diffuseColor.rgb, vec3(0.006));
      ${skin || cloth ? `vec3 e2aL = outgoingLight / e2aC; outgoingLight = mix(outgoingLight, e2aC * dot(e2aL, vec3(0.2126, 0.7152, 0.0722)), uPure.${skin ? 'x' : 'y'});` : ''}
      float e2aN = saturate(dot(normal, normalize(vViewPosition)));
      outgoingLight += diffuseColor.rgb * uFront * (0.30 + 0.70 * e2aN)${skin ? ' * mix(3.0, 1.0, smoothstep(0.02, 0.30, dot(e2aC, vec3(0.2126, 0.7152, 0.0722))))' : ''}; }
    #include <opaque_fragment>`);
});

const BALL_R = 0.0325;
const ballMesh = () => {
  const m = patch(new THREE.MeshStandardMaterial({color: '#CFE51E', roughness: 0.95}), 'pball', (sh) => {
    sh.vertexShader = rep('varying vec3 vB;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n vB = normalize(position);');
    sh.fragmentShader = rep(rep('varying vec3 vB;\n' + sh.fragmentShader, '#include <map_fragment>', `#include <map_fragment>
      { vec3 q = vB; float s = abs(q.z - 0.62 * (q.x * q.x - q.y * q.y) * 1.35); float a = fwidth(s) + 1e-4; float seam = 1.0 - smoothstep(0.045, 0.045 + a, s); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.90, 0.92, 0.86), seam); }`),
    '#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += diffuseColor.rgb * 0.30;');
  });
  const b = new THREE.Mesh(new THREE.SphereGeometry(BALL_R, 32, 20), m);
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
const at3 = (a: number[], n: number, f: number): V3 => { const x = Math.max(0, Math.min(n - 1, f)), i = Math.min(n - 2, Math.floor(x)), u = x - i; return [0, 1, 2].map((j) => a[i * 3 + j] + (a[i * 3 + 3 + j] - a[i * 3 + j]) * u) as V3; };
const hash = (s: string) => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return ((h >>> 0) % 997) / 997; };

export class PadelWorld {
  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera();
  athletes: Record<string, Athlete> = {};
  palas: Record<string, THREE.Group> = {};
  court: PadelCourt;
  venue: Venue;
  ball = ballMesh();
  private shade = blob();
  private pipe: Pipeline;
  private gfx = new Map<Shot, Graphics>();
  private P: Padel;
  private brand: Brand = CLIENT_001;
  private grip: Record<string, {off: THREE.Vector3; restInv: THREE.Quaternion; hand: THREE.Bone}> = {};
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
    this.court = new PadelCourt(this.brand);
    this.venue = new Venue(this.brand, d.logo);
    s.add(this.court.group, this.venue.group, this.ball, this.shade.o);
    const E = L.lights.reduce((k, l) => k + (l.shadow ? (l.k * l.from[2]) / Math.hypot(...l.from) : 0), 0);
    BODY.uBounce.value.set(this.brand.turf).lerp(new THREE.Color(0.12, 0.14, 0.15), 0.6).multiplyScalar(E * (L.bounce ?? 0.5));
    BODY.uFill.value = L.body ?? 1;
    for (const id of Object.keys(d.anim.players)) {
      const m = d.models[id], man = PLAYERS[id], p = d.anim.players[id];
      const a = new Athlete(m.scene, m.rig, d.anim.bones, m.model, {kit: man.kit, num: '', skin: 0, hair: 0, character: man.character}, m.extras, RIGS[p.rig]);
      growSleeves(a.obj, {cloth: man.kit.jersey, trim: '#F6F8F8'});
      a.obj.traverse((o) => { if (o.name.includes('ShortsTrim')) o.visible = false; });
      this.athletes[id] = a;
      s.add(a.obj);
      const pala = makePala(man.pala);
      this.palas[id] = pala;
      s.add(pala);
    }
    this.pipe = new Pipeline(gl, W, H, tier);
  }
  ballAt(t: number): V3 { return at3(this.P.ball.pos, this.P.ball.pos.length / 3, t * this.P.ball.fps); }
  hips(id: string, t: number): V3 { const h = this.d.anim.players[id].hips; return at3(h as unknown as number[], this.d.anim.n, t * this.d.anim.fps); }
  /** calm place of a player or the ball for a camera that goes with him: mean of the 0.7 video seconds around now */
  private calm(id: string, s: Shot, v: number): V3 {
    const o: V3 = [0, 0, 0]; let w = 0;
    for (let i = -7; i <= 7; i++) { const k = 1 - Math.abs(i) / 8, t = playTime(s, Math.max(s.from, Math.min(s.to, v + i * 0.05))), p = id === 'ball' ? this.ballAt(t) : this.hips(id, t); for (let j = 0; j < 3; j++) o[j] += p[j] * k; w += k; }
    return [o[0] / w, o[1] / w, o[2] / w];
  }
  camAt(s: Shot, v: number) {
    const K = s.cam, X = K.map((k) => k.at), g = (f: (k: CamKey) => number) => curve(X, K.map(f), v);
    const abs = (k: CamKey, w: 'pos' | 'tgt'): V3 => { if (!k.rel) return k[w]; const c = this.calm(k.rel, s, v); return [k[w][0] + c[0], k[w][1] + c[1], k[w][2]]; };
    const A = K.map((k) => abs(k, 'pos')), B = K.map((k) => abs(k, 'tgt')), c = (M: V3[]) => [0, 1, 2].map((j) => curve(X, M.map((m) => m[j]), v)) as V3;
    return {pos: c(A), tgt: c(B), fov: g((k) => k.fov), roll: g((k) => k.roll ?? 0)};
  }
  applyCam(cam: THREE.PerspectiveCamera, s: Shot, v: number) {
    const k = this.camAt(s, v);
    cam.fov = k.fov; cam.aspect = this.W / this.H; cam.near = 0.12; cam.far = 90;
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
    const a = this.d.anim, n = a.n, p = at3(this.P.look[id], n, t * a.fps), seed = hash(id);
    let b = 0.4 + 2.2 * seed, i = 0, blink = 0;
    const hit = Object.values(this.P.hits).map((h) => h[0]);
    while (b < t + 0.3) { let c = b; for (const h of hit) if (Math.abs(c - h) < 0.35) c = h + 0.42; const u = t - c; if (u > -0.05 && u < 0.11) blink = Math.max(blink, u < 0 ? 1 + u / 0.05 : u < 0.015 ? 1 : 1 - (u - 0.015) / 0.095); b += 2.4 + 2.6 * ((seed * 13.7 + i * 0.618) % 1); i++; }
    const q = this.hips(id, t), r = this.hips(id, Math.max(0, t - 0.5)), v = Math.hypot(q[0] - r[0], q[1] - r[1]) / 0.5;
    return {to: p, blink, narrow: 0.35, breathe: 0.12 + 0.12 * Math.min(1, v / 3) * (1 + Math.sin(t * 4.4 + seed * 6)), focus: 0.45};
  }
  pose(t: number) {
    const a = this.d.anim;
    for (const [id, at] of Object.entries(this.athletes)) {
      const pose = poseOf(a, id, t), hands = handsAt(a, id, t), sc = a.players[id].sc;
      at.pose(pose, sc, hands);
      at.look(this.face(id, t));
      this.hold(id, t);
    }
    const b = this.ballAt(t);
    this.ball.position.set(...P3(b));
    this.ball.rotation.set(t * 7.3, t * 3.1, 0);
    const h = Math.max(0, b[2] - BALL_R), r = 0.055 + 0.07 * Math.min(1, h), inside = Math.abs(b[0]) < 5 && b[1] > 0 && b[1] < 20;
    this.shade.o.position.set(b[0], 0.006, -b[1]);
    this.shade.o.scale.set(r * 2, r * 2, 1);
    this.shade.a.value = inside ? 0.62 * Math.exp(-h * 0.9) : 0;
    this.shade.o.visible = inside;
  }
  /** the racket sits in the drawn hand: grip point of this body, orientation of the baked paddle */
  private hold(id: string, t: number) {
    const f = t * this.d.anim.fps, n = this.d.anim.n, q = this.P.paddles[id], g = this.palas[id];
    const C = at3(q.C, n, f), A = new THREE.Vector3(...P3(at3(q.A, n, f))).normalize(), N = new THREE.Vector3(...P3(at3(q.N, n, f)));
    N.addScaledVector(A, -N.dot(A)).normalize();
    const X = new THREE.Vector3().crossVectors(A, N), M = new THREE.Matrix4().makeBasis(X, A, N);
    g.quaternion.setFromRotationMatrix(M);
    const c = new THREE.Vector3(...P3(C));
    g.position.copy(c).addScaledVector(A, -0.215);
    if (!g.userData.cord) {
      const at = this.athletes[id], hand = at.obj.getObjectByName('hand.R') ?? at.obj.getObjectByName(THREE.PropertyBinding.sanitizeNodeName('hand.R')), arm = at.obj.getObjectByName('forearm.R') ?? at.obj.getObjectByName(THREE.PropertyBinding.sanitizeNodeName('forearm.R'));
      g.updateMatrixWorld(true);
      const w = new THREE.Vector3().setFromMatrixPosition(hand!.matrixWorld), e = new THREE.Vector3().setFromMatrixPosition(arm!.matrixWorld), inv = g.matrixWorld.clone().invert();
      const wl = w.clone().lerp(e, 0.10).applyMatrix4(inv), ax = e.clone().applyMatrix4(inv).sub(w.clone().applyMatrix4(inv));
      g.userData.cord = makeCord(PLAYERS[id].pala.edge, wl, ax);
      g.add(g.userData.cord);
    }
  }
  render(v: number, frame: number) {
    const {film} = this, s = shotAt(film, v), t = playTime(s, v);
    this.pose(t);
    const k = this.applyCam(this.camera, s, v);
    this.court.hide(s.hide ?? []);
    this.venue.hide(s.hide ?? [], k.pos[2]);
    // the ball is never smaller than ballPx on the screen: wide shots stay readable. Close shots show its true size
    const bp = this.ball.position, dist = bp.distanceTo(this.camera.position), px = (2 * BALL_R * this.H) / (2 * dist * Math.tan((k.fov * Math.PI) / 360)), want = (s.ballPx ?? 11) * (Math.min(this.W, this.H) / 1080);
    const z = Math.max(1, Math.min(2.6, want / px));
    this.ball.scale.setScalar(z);
    if (bp.y < BALL_R * z) bp.y = BALL_R * z;
    for (const g of this.gfx.values()) g.group.visible = false;
    let g = this.gfx.get(s);
    if (!g) { g = new Graphics(s.gfx ?? [], {hips: (id, x) => this.hips(id, x), ball: (x) => this.ballAt(x)}, Math.min(this.W, this.H) / 1080); this.gfx.set(s, g); this.scene.add(g.group); }
    g.group.visible = true;
    g.draw(v, t, this.camera, this.H);
    const F = s.focus;
    let focus;
    if (F?.length) {
      const X = F.map((q) => q.at), d = F.map((q) => { const p = typeof q.on === 'string' ? (q.on === 'ball' ? this.ballAt(t) : (() => { const h = this.hips(q.on as string, t); return [h[0], h[1], h[2] + 0.45] as V3; })()) : q.on; const w = new THREE.Vector3(...P3(p)).applyMatrix4(this.camera.matrixWorldInverse); return Math.max(0.3, -w.z); });
      focus = {dist: curve(X, d, v), aperture: curve(X, F.map((q) => q.aperture), v), range: curve(X, F.map((q) => q.range ?? 0), v)};
    }
    const sub = s.blur ? (o: number) => { const tt = playTime(s, v + (o * TIERS.ULTRA.shutter * 2) / film.fps); this.pose(tt); this.ball.scale.setScalar(z); this.applyCam(this.camera, s, v + (o * TIERS.ULTRA.shutter * 2) / film.fps); } : undefined;
    this.pipe.render({scene: this.scene, camera: this.camera, court: {u: {}}, grade: {...GRADE, exposure: GRADE.exposure * (s.exposure ?? 1)}, focus, seed: frame, reflect: false, sub}, {color: LIGHT.haze!.color, k: LIGHT.haze!.k});
  }
  dispose() { this.pipe.dispose(); }
}
