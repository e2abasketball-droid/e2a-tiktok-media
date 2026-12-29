// E2A Sports Engine · the world of a padel film: places, light, court, players, ball, cameras, graphics. A pure function of the frame: nothing is remembered from the
// frame before, so frames can be drawn in any order and by any number of browsers. The play (positions of players and ball) is baked data and knows no place.
import * as THREE from 'three';
import type {Anim, RigDesc} from '../../../gev2/anim';
import {P3, poseOf} from '../../../gev2/anim';
import {Athlete, BODY} from '../../../gev2/Athlete';
import type {AthleteModel} from '../../../gev2/Athlete';
import type {FaceNow} from '../../../gev2/face';
import {handsAt} from '../../../gev2/hands';
import {Pipeline} from '../../../gev2/post';
import {LATE, rep, SHADOW} from '../../../gev2/shader';
import {PLAYERS2} from '../../../padel/v2/cast';
import {Racket} from '../../../padel/v2/racket';
import type {CamKey, Shot} from '../../../padel/v2/spec';
import {curve, playTime, shotAt, smooth} from '../../../padel/v2/spec';
import type {WearData} from '../../../padel/v2/wear';
import {Wear} from '../../../padel/v2/wear';
import type {EnvironmentName} from '../../assets/environments';
import {environmentOf} from '../../assets/environments';
import type {Brand, Kit} from '../../branding';
import type {EngineConfig} from '../../engine.config';
import type {Quality} from '../../quality';
import {QUALITY} from '../../quality';
import {TacticalLayer} from '../../tactical';
import {ghostMaterial, makeGhost} from '../../tactical/ghost-players';
import {Dust} from '../../tactical/impact-effects/dust';
import {SIDES, PadelCourt, COURT_DISTANCE} from '../../sports/padel/court';
import type {Side} from '../../sports/padel/court';
import {buildRacket, PadelBall} from '../../sports/padel/equipment';
import type {FlightEvent} from '../../sports/padel/spin';
import {SpinTrack} from '../../sports/padel/spin';
import type {CamContext, Pose} from '../cameras/library';
import {avoid, CAMERAS, frameAll, spline} from '../cameras/library';
import type {Rig} from '../lighting/presets';
import {RIGS} from '../lighting/presets';
import {LightRig, mixRig} from '../lighting/rig';
import type {FrameStats} from '../optimization/instancing';
import {disposeTree, Monitor} from '../optimization/instancing';
import type {V3} from '../physics/ball';
import {MIRROR_LAYER, PlanarMirror} from '../renderer/mirror';
import type {EnvironmentScene} from './environment';
import type {EngineFilm, EngineShot} from './film';

export type Loaded = {anim: Anim; logo: THREE.Texture; brand: Brand; models: Record<string, {scene: THREE.Group; rig: RigDesc; model: AthleteModel; wear: WearData}>};
type PlayData = {ball: {fps: number; pos: number[]}; paddles: Record<string, {P: number[]; A: number[]; N: number[]}>; look: Record<string, number[]>; lookStep: number; hits: Record<string, [number, V3]>; events: FlightEvent[]};
const HITTER: Record<string, string> = {serve: 'S1', return: 'R1', volley: 'S1', error: 'R2'};

// skin and cloth: covered skin is not drawn, a little light from the lens side, colours stay clean under coloured lamps (same rules as the padel studio V2)
const FRONT = {uFront: {value: 0.1}, uPure: {value: new THREE.Vector2()}};
LATE.push((_m, key, sh) => {
  if (!/^(skin|fabric|trim|elastic|hair|shoe|sole|eye|frame|other)/.test(key)) return;
  Object.assign(sh.uniforms, FRONT);
  const skin = key.startsWith('skin'), cloth = /^(fabric|trim|elastic)/.test(key);
  if (skin) {
    sh.vertexShader = rep(rep('attribute float aCover; varying float vCover;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n  vCover = aCover;'), '#include <project_vertex>', `#include <project_vertex>
    { float k = smoothstep(0.004, 0.030, aCover); gl_Position = projectionMatrix * vec4(mvPosition.xyz * (1.0 + 0.022 * k / max(length(mvPosition.xyz), 0.2)), 1.0); }`);
    sh.fragmentShader = rep('varying float vCover;\n' + sh.fragmentShader, '#include <map_fragment>', `#include <map_fragment>
    if (vCover > 0.070) discard;
    { vec3 c = diffuseColor.rgb; float ex = max(0.0, c.r / (c.g + 1e-3) - 1.9); diffuseColor.g *= 1.0 + 0.30 * ex; diffuseColor.b *= 1.0 + 0.22 * ex; diffuseColor.r *= 1.0 - 0.05 * min(ex, 1.5); }
    diffuseColor.rgb *= 1.0 - 0.45 * smoothstep(0.0, 0.060, vCover);`);
  }
  sh.fragmentShader = 'uniform float uFront; uniform vec2 uPure;\n' + rep(sh.fragmentShader, '#include <opaque_fragment>', `
    { vec3 e2aC = max(diffuseColor.rgb, vec3(0.006));
      ${skin || cloth ? `vec3 e2aL = outgoingLight / e2aC; outgoingLight = mix(outgoingLight, e2aC * dot(e2aL, vec3(0.2126, 0.7152, 0.0722)), uPure.${skin ? 'x' : 'y'});` : ''}
      float e2aN = saturate(dot(normal, normalize(vViewPosition)));
      outgoingLight += diffuseColor.rgb * uFront * (0.30 + 0.70 * e2aN)${skin ? ' * mix(3.0, 1.0, smoothstep(0.02, 0.30, dot(e2aC, vec3(0.2126, 0.7152, 0.0722))))' : ''}; }
    #include <opaque_fragment>`);
});
const at3 = (a: ArrayLike<number>, n: number, f: number): V3 => { const x = Math.max(0, Math.min(n - 1, f)), i = Math.min(n - 2, Math.floor(x)), u = x - i; return [0, 1, 2].map((j) => a[i * 3 + j] + (a[i * 3 + 3 + j] - a[i * 3 + j]) * u) as V3; };
const hash = (s: string) => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return ((h >>> 0) % 997) / 997; };
type Place = {court: PadelCourt; scene: EnvironmentScene; rig: Rig; bounce: THREE.Color};

export class World {
  scene = new THREE.Scene(); camera = new THREE.PerspectiveCamera(); places = {} as Record<string, Place>; stats?: FrameStats;
  private athletes: Record<string, Athlete> = {}; private rackets: Record<string, Racket> = {}; private wears: Record<string, Wear> = {};
  private ball: PadelBall; private shade; private pipe: Pipeline; private light: LightRig; private mirrors: PlanarMirror[] = []; private tac = new Map<EngineShot, TacticalLayer>(); private spinTrack: SpinTrack; private dust: Dust; private Q: Quality; private monitor: Monitor;
  private P: PlayData; private press = new THREE.Vector3(); private contacts: {t: number; n: THREE.Vector3; k: number}[] = []; private planes = [new THREE.Plane(new THREE.Vector3(0, 0, -1), 0), new THREE.Plane(new THREE.Vector3(0, 0, 1), 0)]; private wave; private ghosts = new Map<string, {a: Athlete; w: Wear; r: Racket; u: {uGA: {value: number}; uGT: {value: number}}; root: THREE.Group; m: THREE.Material}>();
  constructor(private gl: THREE.WebGLRenderer, readonly film: EngineFilm, private cfg: EngineConfig, private d: Loaded, private W: number, private H: number) {
    const Q = (this.Q = QUALITY[cfg.quality]), b = d.brand, s = this.scene; SHADOW.blocker = Q.pipe.blocker; SHADOW.taps = Q.pipe.taps;
    gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFShadowMap; this.monitor = new Monitor(gl);
    this.P = (d.anim.extra as unknown as {padel: PlayData}).padel; this.light = new LightRig(gl, s, Q.pipe.shadowMap);
    // places: only those the film uses are built
    const used = new Set<EnvironmentName>([cfg.environment]), sweeps = film.shots.some((q) => q.sweep); for (const q of film.shots) { if (q.env) used.add(q.env); if (q.sweep) used.add(q.sweep.to); }
    gl.localClippingEnabled = sweeps; const fibres = film.shots.some((q) => q.fibres);
    for (const id of used) {
      const E = environmentOf(id, b), ov = {...E.materials(b)}; for (const [k, v] of Object.entries(cfg.materials)) (ov as Record<string, object>)[k] = {...(ov as Record<string, object>)[k], ...v};
      const rig = RIGS[cfg.lighting ?? E.rig], court = new PadelCourt(ov, E.mirror, {accent: b.colors.primary, frame: ov.steel?.color ?? b.court.frame, fibres: fibres ? Q.fibres : 0, wires: Q.wires}), scene = E.build({brand: b, logo: d.logo, density: Q.density, courtDistance: COURT_DISTANCE});
      s.add(court.group, scene.group); this.places[id] = {court, scene, rig, bounce: new THREE.Color(ov.turf?.color ?? b.court.turf)};
      court.group.traverse((o) => { if ((o as THREE.Mesh).isMesh && !SIDES.some((k) => { let p: THREE.Object3D | null = o; while (p) { if (p === court.sides[k]) return true; p = p.parent; } return false; })) o.layers.enable(MIRROR_LAYER); });
      for (const m of [court.group, scene.group]) m.traverse((o) => { const e = o as THREE.Mesh; if (e.isMesh) for (const k of Array.isArray(e.material) ? e.material : [e.material]) k.userData.place = id; });
    }
    for (const id of Object.keys(d.anim.players)) {
      const {a, w, r} = this.man(id); this.athletes[id] = a; this.wears[id] = w; this.rackets[id] = r; s.add(a.obj, r.group, r.cord);
      for (const o of [a.obj, r.group, r.cord]) o.traverse((x) => x.layers.enable(MIRROR_LAYER));
    }
    const close = film.shots.some((q) => (q.ballPx ?? 11) === 0); this.ball = new PadelBall(close ? Q.felt : 0); this.ball.group.traverse((o) => o.layers.enable(MIRROR_LAYER)); this.shade = this.blob(); s.add(this.ball.group, this.shade.o);
    for (const e of this.P.events) if (e.k === 'bounce' || e.k === 'wall') this.contacts.push({t: e.t, n: e.k === 'wall' ? new THREE.Vector3(e.p[0] < 0 ? 1 : -1, 0, 0) : new THREE.Vector3(0, 1, 0), k: 0.16});
    for (const [k, h] of Object.entries(this.P.hits)) { const id = HITTER[k]; if (!id) continue; const r = this.racketAt(id, h[0]), n = new THREE.Vector3(...P3(r.N)).normalize(), to = new THREE.Vector3(...P3(this.ballAt(h[0]))).sub(new THREE.Vector3(...P3(r.C))); if (n.dot(to) < 0) n.negate(); this.contacts.push({t: h[0], n, k: 0.24}); }
    this.spinTrack = new SpinTrack((t) => this.ballAt(t), d.anim.n / d.anim.fps, this.P.events, this.P.hits, film.spin ?? {serve: {top: -500, side: 500}, return: {top: 350, side: 0}, volley: {top: -650, side: 0}, error: {top: -300, side: 0}});
    this.dust = new Dust(this.P.events.filter((e) => e.k === 'bounce').map((e) => ({t: e.t, p: e.p, v: this.vel(e.t, -1)}))); s.add(this.dust.o);
    this.wave = this.sweepLine(b); s.add(this.wave.o); this.pipe = new Pipeline(gl, W, H, Q.pipe);
    for (let i = 0; i < Q.mirrors; i++) this.mirrors.push(new PlanarMirror(gl, W, H, Q.mirrorScale));
  }
  private man(id: string) {
    const {d} = this, m = d.models[id], man = PLAYERS2[id], K: Kit = d.brand.kits[man.team], base = {...man.base, trim: K.accent, stripe: K.accent, shoeAccent: K.accent};
    const a = new Athlete(m.scene, m.rig, d.anim.bones, m.model, {kit: base, num: '', skin: 0, hair: 0, character: man.character}), body = a.obj.getObjectByName('E2A_Body') as THREE.SkinnedMesh, cover = new Float32Array(m.wear.bin, ...m.wear.meta.body.cover);
    if (cover.length !== body.geometry.attributes.position.count) throw new Error(`padel: the clothes of ${id} were made for another body`);
    body.geometry.setAttribute('aCover', new THREE.BufferAttribute(cover, 1));
    const img = d.logo.image as {width: number; height: number}, ar = img.width / img.height, w = new Wear(m.wear, body, {...K, badge: {w: ar > 1.6 ? 0.092 : 0.066, at: [ar > 1.6 ? 0.078 : 0.088, 0.040], plate: d.brand.plateColor ?? '#FFFFFF', back: true}}, d.logo);
    const r = new Racket({face: K.racket.face, accent: K.racket.accent, edge: K.racket.edge, grip: K.racket.grip}, body, m.rig, d.anim.players[id].sc); r.group.clear(); r.group.add(...buildRacket(K.racket).children);
    return {a, w, r};
  }
  private blob() { const m = new THREE.ShaderMaterial({vertexShader: 'varying vec2 vU; void main(){ vU = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'varying vec2 vU; uniform float a; void main(){ gl_FragColor = vec4(0.0, 0.004, 0.006, a * pow(max(0.0, 1.0 - length(vU)), 1.5)); }', uniforms: {a: {value: 0.6}}, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6}), o = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m); o.rotation.x = -Math.PI / 2; o.renderOrder = 3; return {o, a: m.uniforms.a}; }
  /** line of light that turns one place into the other */
  private sweepLine(b: Brand) { const c = new THREE.Color(b.colors.primary), m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: {c: {value: c}, a: {value: 0}}, vertexShader: 'varying vec3 p; void main(){ p = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'varying vec3 p; uniform vec3 c; uniform float a; void main(){ float foot = exp(-p.y * 9.0), side = smoothstep(22.0, 4.0, abs(p.x)); gl_FragColor = vec4(c * (0.10 * exp(-p.y * 0.55) + 1.5 * foot) * side * a, 1.0); }'}), o = new THREE.Mesh(new THREE.PlaneGeometry(60, 12), m); o.position.y = 6; o.geometry.translate(0, 0, 0); (o.geometry.attributes.position.array as Float32Array).forEach((_, i, A) => { if (i % 3 === 1) A[i] += 6; }); o.position.y = 0; o.renderOrder = 11; o.visible = false; o.frustumCulled = false; return {o, a: m.uniforms.a}; }

  // ---- the play ----
  ballAt(t: number): V3 { return at3(this.P.ball.pos, this.P.ball.pos.length / 3, t * this.P.ball.fps); }
  vel(t: number, s: 1 | -1): V3 { const a = this.ballAt(t + s * 0.004), b = this.ballAt(t + s * 0.016); return a.map((v, i) => (b[i] - v) / (s * 0.012)) as V3; }
  hips(id: string, t: number): V3 { return at3(this.d.anim.players[id].hips as unknown as number[], this.d.anim.n, t * this.d.anim.fps); }
  racketAt(id: string, t: number) { const q = this.P.paddles[id], n = this.d.anim.n, f = t * this.d.anim.fps, P = at3(q.P, n, f), A = at3(q.A, n, f), N = at3(q.N, n, f); return {P, A, N, C: P.map((v, j) => v + 0.215 * A[j]) as V3}; }
  place(id: string, t: number): V3 { if (id === 'ball') return this.ballAt(t); const m = /^(\w+)\.(racket|head|foot)$/.exec(id); if (!m) return this.hips(id, t); if (m[2] === 'racket') return this.racketAt(m[1], t).C; const h = this.hips(m[1], t); return m[2] === 'foot' ? [h[0], h[1], 0] : [h[0], h[1], h[2] + 0.62]; }
  private asShot(s: EngineShot) { return s as unknown as Shot; }
  private calm(id: string, s: EngineShot, v: number, w = s.calm ?? 0.35): V3 { const o: V3 = [0, 0, 0], h = w / 7; let k0 = 0; for (let i = -7; i <= 7; i++) { const k = 1 - Math.abs(i) / 8, p = this.place(id, playTime(this.asShot(s), Math.max(s.from, Math.min(s.to, v + i * h)))); for (let j = 0; j < 3; j++) o[j] += p[j] * k; k0 += k; } return [o[0] / k0, o[1] / k0, o[2] / k0]; }

  // ---- cameras ----
  camAt(s: EngineShot, v: number): Pose & {roll: number} {
    const t = playTime(this.asShot(s), v), aspect = this.W / this.H; let q: Pose;
    if (s.camera || !s.cam) {
      const {use = this.cfg.camera, ...p} = s.camera ?? {use: this.cfg.camera}, D = CAMERAS[use], c: CamContext = {u: Math.max(0, Math.min(1, (v - s.from) / (s.to - s.from))), aspect, players: Object.keys(this.d.anim.players), place: (x) => (typeof x === 'string' ? this.calm(x, s, v) : x), raw: (x) => (typeof x === 'string' ? this.place(x, t) : x)}; q = D.at(c, {...D.def, ...p});
    } else {
      const K = s.cam, X = K.map((k) => k.at), abs = (k: CamKey, w: 'pos' | 'tgt'): V3 => { const rel = w === 'tgt' ? (k.relTgt ?? k.rel) : k.rel; if (!rel) return k[w]; const c = this.calm(rel, s, v), z = w === 'tgt' ? k.relZ : undefined; return [k[w][0] + c[0], k[w][1] + c[1], k[w][2] + (z ? z * c[2] : 0)]; };
      q = {pos: spline(X, K.map((k) => abs(k, 'pos')), v), tgt: spline(X, K.map((k) => abs(k, 'tgt')), v), fov: curve(X, K.map((k) => k.fov), v), roll: curve(X, K.map((k) => k.roll ?? 0), v)};
    }
    if (!s.free) { const p = q.pos, inside = Math.abs(p[0]) < 5 && p[1] > 0 && p[1] < 20 && p[2] < 3.2, bodies = Object.keys(this.athletes).map((id) => ({at: this.calm(id, s, v), r: 0.42})); q.pos = avoid(p, {inside, x: 4.93, y0: 0.07, y1: 19.93, net: {y: 10, h: 0.9, clear: 0.16}, ceiling: 60}, s.camera?.use === 'CAM_03' ? [] : bodies); }
    if (s.keep) q.fov = frameAll(q, s.keep.map((k) => (typeof k === 'string' ? this.calm(k, s, v) : k)), aspect);
    return {...q, roll: q.roll ?? 0};
  }
  applyCam(s: EngineShot, v: number) {
    const k = this.camAt(s, v), c = this.camera; c.fov = k.fov; c.aspect = this.W / this.H; c.near = 0.06; c.far = 200; c.position.set(...P3(k.pos));
    const down = Math.hypot(k.tgt[0] - k.pos[0], k.tgt[1] - k.pos[1]) < 0.02 * Math.abs(k.tgt[2] - k.pos[2]); c.up.set(0, down ? 0 : 1, down ? -1 : 0); c.lookAt(...P3(k.tgt)); if (k.roll) c.rotateZ((k.roll * Math.PI) / 180); c.updateProjectionMatrix(); c.updateMatrixWorld(true); return k;
  }

  // ---- people and ball ----
  private face(id: string, t: number): FaceNow {
    const a = this.d.anim, L = this.P.look[id], p = at3(L, L.length / 3, (t * a.fps) / this.P.lookStep), seed = hash(id), hit = Object.values(this.P.hits).map((h) => h[0]); let b = 0.4 + 2.2 * seed, i = 0, blink = 0;
    while (b < t + 0.3) { let c = b; for (const h of hit) if (Math.abs(c - h) < 0.35) c = h + 0.42; const u = t - c; if (u > -0.05 && u < 0.11) blink = Math.max(blink, u < 0 ? 1 + u / 0.05 : u < 0.015 ? 1 : 1 - (u - 0.015) / 0.095); b += 2.4 + 2.6 * ((seed * 13.7 + i * 0.618) % 1); i++; }
    const q = this.hips(id, t), r = this.hips(id, Math.max(0, t - 0.5)), v = Math.hypot(q[0] - r[0], q[1] - r[1]) / 0.5, effort = hit.reduce((k, h) => Math.max(k, Math.exp(-(((t - h) / 0.16) ** 2))), 0);
    return {to: p, blink, narrow: 0.12, breathe: 0.12 + 0.12 * Math.min(1, v / 3) * (1 + Math.sin(t * 4.4 + seed * 6)), focus: 0.42 + 0.25 * effort};
  }
  pose(t: number) {
    const a = this.d.anim; for (const [id, q] of Object.entries(this.athletes)) { q.pose(poseOf(a, id, t), a.players[id].sc, handsAt(a, id, t)); q.look(this.face(id, t)); this.rackets[id].pose(); this.wears[id].pose(t); }
    const b = this.ballAt(t), g = this.ball.group; g.position.set(...P3(b)); this.spinTrack.orient(t, g.quaternion); this.press.set(0, 0, 0);
    for (const q of this.contacts) { const u = (t - q.t) / 0.0035; if (Math.abs(u) < 2.5) this.press.copy(q.n).multiplyScalar(q.k * Math.exp(-u * u)); }
    const h = Math.max(0, b[2] - this.ball.radius), r = 0.048 + 0.06 * Math.min(1, h), inside = Math.abs(b[0]) < 5 && b[1] > 0 && b[1] < 20; this.shade.o.position.set(b[0], 0.006, -b[1]); this.shade.o.scale.set(r * 2, r * 2, 1); this.shade.a.value = inside ? 0.6 * Math.exp(-h * 1.6) : 0; this.shade.o.visible = inside;
  }
  /** screen size and squash: scaled along the contact normal in world space, on top of the spin */
  private shape(z: number) {
    const k = this.press.length(), g = this.ball.group; g.matrixAutoUpdate = false; const R = new THREE.Matrix4().makeRotationFromQuaternion(g.quaternion), S = new THREE.Matrix4().makeScale(z, z, z), p = g.position.clone();
    if (k > 1e-3) { const n = this.press.clone().divideScalar(k), q = new THREE.Matrix4().makeRotationFromQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), n)); S.copy(q).multiply(new THREE.Matrix4().makeScale(z * (1 + 0.42 * k), z * (1 + 0.42 * k), z * (1 - k))).multiply(q.clone().invert()); p.addScaledVector(n, -this.ball.radius * z * k); }
    p.y = Math.max(p.y, this.ball.radius * z * (1 - k)); g.matrix.copy(S).multiply(R).setPosition(p); g.matrixWorldNeedsUpdate = true;
  }
  private ghost(id: string, color: string) {
    const key = `${id}|${color}`; let g = this.ghosts.get(key);
    if (!g) { const u = {uGA: {value: 0}, uGT: {value: 0}}, m = ghostMaterial(color, u), q = this.man(id), root = new THREE.Group(); makeGhost(q.a.obj, m); makeGhost(q.r.group, m); q.r.cord.visible = false; root.add(q.a.obj, q.r.group); g = {...q, u, root, m}; this.ghosts.set(key, g); this.scene.add(root); }
    const G = g, a = this.d.anim; return {hide: () => { G.root.visible = false; }, show: (play: number, move: [number, number], al: number, v: number) => { G.root.visible = true; G.root.position.set(0, 0, 0); G.root.updateMatrixWorld(true); G.a.pose(poseOf(a, id, play), a.players[id].sc, handsAt(a, id, play)); G.r.pose(); G.w.pose(play); G.root.position.set(move[0], 0, -move[1]); G.r.group.matrixWorldNeedsUpdate = true; G.root.updateMatrixWorld(true); G.u.uGA.value = al; G.u.uGT.value = v; }};
  }
  private seenAt = new Map<string, number>();
  private seen(s: EngineShot, at: number) { const key = `${s.id}|${s.from}|${at}`; let q = this.seenAt.get(key); if (q === undefined) { q = s.to; for (let v = s.from; v <= s.to; v += 1 / 120) if (playTime(this.asShot(s), v) >= at) { q = v; break; } this.seenAt.set(key, q); } return q; }

  // ---- choices made once per shot, so that nothing switches inside it ----
  private plan = new Map<EngineShot, {fast: boolean; mirror: Side[]; near: Partial<Record<Side | 'net', boolean>>}>();
  private planOf(s: EngineShot) {
    let p = this.plan.get(s); if (p) return p;
    const score = {left: 0, right: 0, near: 0, far: 0} as Record<Side, number>, near: Partial<Record<Side | 'net', boolean>> = {}, M = new THREE.Matrix4(), q = new THREE.Vector3();
    for (let i = 0; i < 5; i++) {
      const k = this.applyCam(s, s.from + ((s.to - s.from) * (i + 0.5)) / 5), [x, y, z] = k.pos, zoom = 40 / k.fov, dist = {left: Math.abs(x + 5), right: Math.abs(5 - x), near: Math.abs(y), far: Math.abs(20 - y), net: Math.abs(x) < 6 ? Math.hypot(y - 10, Math.max(0, z - 0.9)) : 9}; for (const w of [...SIDES, 'net'] as const) if (dist[w] < 3.2 * zoom && z < 6) near[w] = true;
      M.multiplyMatrices(this.camera.projectionMatrix, this.camera.matrixWorldInverse); const inside = Math.abs(x) < 5 && y > 0 && y < 20;
      for (const w of SIDES) { if (s.hide?.includes(w) || !inside) continue; const lat = w === 'left' || w === 'right'; for (let a = 0.5; a < (lat ? 20 : 10); a += 1) for (let h = 0.4; h < 3; h += 0.8) { if (lat && a > 4 && a < 16) continue; q.set(lat ? (w === 'left' ? -5 : 5) : a - 5, h, lat ? -a : w === 'near' ? 0 : -20).applyMatrix4(M); if (Math.abs(q.x) < 1 && Math.abs(q.y) < 1 && q.z < 1) score[w] += 1 / (1 + Math.hypot(lat ? 0 : a - 5 - x, lat ? a - y : 0)) + 0.15; } }
    }
    const auto = SIDES.filter((w) => score[w] > 2.5).sort((a, b) => score[b] - score[a]).slice(0, this.mirrors.length); p = {mirror: s.mirror === false ? [] : (s.mirror ?? auto).slice(0, this.mirrors.length), near, fast: s.time.some((q, i) => i > 0 && (q[1] - s.time[i - 1][1]) / (q[0] - s.time[i - 1][0]) > 0.42)}; this.plan.set(s, p); return p;
  }

  render(v: number, frame: number): FrameStats {
    const t0 = this.monitor.begin(), {film} = this, s = shotAt(film as never, v) as unknown as EngineShot, t = playTime(this.asShot(s), v), plan = this.planOf(s), hide = s.hide ?? [];
    this.pose(t); const k = this.applyCam(s, v);
    // place, or two places with the line of light between them
    const A = s.env ?? this.cfg.environment, B = s.sweep?.to, u = s.sweep ? smooth(s.sweep.t0, s.sweep.t1, v) : 0, both = !!B && u > 0 && u < 1, one = B && u >= 1 ? B : A, line = -9 + 42 * u;
    for (const [id, p] of Object.entries(this.places)) {
      const on = both ? id === A || id === B : id === one; p.court.group.visible = p.scene.group.visible = on; if (!on) continue;
      p.court.hide(hide); p.court.view(k.pos); p.court.wires(plan.near); p.scene.update(t, k.pos, hide); if (s.fibres) p.court.fibres(s.fibres.at[0], s.fibres.at[1], s.fibres.r); else p.court.fibres(0, 0, 0); for (const w of SIDES) p.court.mirrors[w].k.value = 0;
      if (this.gl.localClippingEnabled) { const pl = [this.planes[id === B ? 1 : 0]]; for (const g of [p.court.group, p.scene.group]) g.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.Material | undefined; if (m && !Array.isArray(m) && !(m as THREE.ShaderMaterial).isShaderMaterial) m.clippingPlanes = pl; }); }
    }
    this.planes[0].constant = both ? -line : 1e4; this.planes[1].constant = both ? line : 1e4; if (!both) { this.planes[0].normal.set(0, 0, 0); this.planes[1].normal.set(0, 0, 0); } else { this.planes[0].normal.set(0, 0, -1); this.planes[1].normal.set(0, 0, 1); }
    this.wave.o.visible = both; this.wave.o.position.z = -line; this.wave.a.value = both ? Math.min(1, u * 12, (1 - u) * 12) : 0;
    const pa = this.places[both ? A : one], pb = both ? this.places[B!] : pa, ra = s.light && !both ? RIGS[s.light] as Rig : pa.rig, rb = both ? pb.rig : ra, E = this.light.apply(ra, rb, u * (both ? 1 : 0), s.shadow ?? {at: [0, 10], half: 11.4}), L = mixRig(ra, rb, both ? u : 0);
    BODY.uBounce.value.copy(pa.bounce).lerp(pb.bounce, both ? u : 0).lerp(new THREE.Color(0.13, 0.135, 0.14), 0.6).multiplyScalar(E * L.bounce); BODY.uFill.value = L.body; FRONT.uFront.value = L.front; FRONT.uPure.value.set(...L.pure);
    // ball: never below ballPx pixels in a wide shot, true size in a close one
    const R = this.ball.radius, dist = this.ball.group.position.distanceTo(this.camera.position), px = (2 * R * this.H) / (2 * dist * Math.tan((k.fov * Math.PI) / 360)), want = (s.ballPx ?? 11) * (Math.min(this.W, this.H) / 1080), z = Math.max(1, Math.min(2.4, want / px)); this.ball.detail(px * z); this.shape(z);
    this.dust.update(s.dust === false || px < 14 ? -1 : t);
    for (const g of this.tac.values()) g.hide(); let T = this.tac.get(s);
    if (!T) { T = new TacticalLayer(s.gfx ?? [], s.tac ?? [], this.d.brand, {place: (id, x) => this.place(id, x), ball: (x) => this.ballAt(x), spin: (x) => this.spinTrack.at(x), vel: (x, q) => this.vel(x, q), ghost: (id, c) => this.ghost(id, c)}, Math.min(this.W, this.H) / 1080); this.tac.set(s, T); this.scene.add(T.group); }
    T.group.visible = true; T.draw(v, t, this.camera, this.H, (at) => this.seen(s, at));
    const F = s.focus; let focus; if (F?.length) { const X = F.map((q) => q.at), d = F.map((q) => { const p = typeof q.on === 'string' ? this.place(q.on, t) : q.on, w = new THREE.Vector3(...P3(p)).applyMatrix4(this.camera.matrixWorldInverse); return Math.max(0.2, -w.z); }); focus = {dist: curve(X, d, v), aperture: curve(X, F.map((q) => q.aperture), v), range: curve(X, F.map((q) => q.range ?? 0), v)}; }
    // glass: what the wall chosen for this shot mirrors
    this.scene.updateMatrixWorld(); plan.mirror.forEach((w, i) => { const M = this.mirrors[i], P = this.places[both && u > 0.5 ? B! : one].court.mirrors[w]; M.render(this.scene, this.camera, w === 'left' ? {axis: 'x', at: -5} : w === 'right' ? {axis: 'x', at: 5} : {axis: 'z', at: w === 'near' ? 0 : -20}); P.tex.value = M.texture; P.mat.value.copy(M.matrix); P.k.value = 1; });
    // motion blur where the play runs near its own speed; a slowed shot moves less than a pixel in a sub-frame and one pass with MSAA is the same picture
    const tier = this.Q.pipe, n = tier.sub > 1 ? (typeof s.blur === 'number' ? s.blur : s.blur && plan.fast ? tier.sub : 1) : undefined, sub = n && n > 1 ? (o: number) => { const vv = v + (o * tier.shutter) / film.fps, tt = playTime(this.asShot(s), vv); this.pose(tt); this.shape(z); this.applyCam(s, vv); } : tier.sub > 1 ? () => {} : undefined;
    this.pipe.render({scene: this.scene, camera: this.camera, court: {u: {}}, grade: {...L.grade, exposure: L.grade.exposure * (s.exposure ?? 1)}, focus, seed: frame, reflect: false, sub, n}, L.haze);
    return (this.stats = this.monitor.end(frame, t0));
  }
  dispose() { this.pipe.dispose(); this.light.dispose(); for (const m of this.mirrors) m.dispose(); disposeTree(this.scene); }
}
