// E2A Graphics Engine V2: the world of one shot. Built once from the spec, then update(clip second) + render: a pure function of
// the frame (same image when played, seeked or rendered in another tab).
import * as THREE from 'three';
import type {Play} from '../tactical/play.ts';
import {camera3At} from '../t3d/camera3d.ts';
import type {Cam3, CamKey3} from '../t3d/camera3d.ts';
import type {Anim, RigDesc} from './anim';
import {ballAt, flightAt, hipsAt, P3, poseOf, RIGS, squashAt} from './anim';
import {Athlete, BODY} from './Athlete';
import {HAIR_FORM} from './hair';
import type {AthleteLook, AthleteModel} from './Athlete';
import {Arena, ARENAS} from './Arena';
import type {ArenaCfg} from './Arena';
import type {BallEvent} from './ball/net';
import {Court, floorColor} from './Court';
import {makeCtx, paintFloor} from './floorLayer';
import type {FloorItem} from './floorLayer';
import type {FxItem} from './fx';
import {FxLayer} from './fx';
import type {CastName, Character} from './cast';
import {CHARACTERS} from './cast';
import {faceAt} from './face';
import {handsAt} from './hands';
import {kitOf} from './kits';
import {buildEnv, buildLights, lightOf} from './lights';
import type {LightName, LightPreset} from './lights';
import {GRADES, Pipeline, TIERS} from './post';
import type {Grade, GradeName, PassName, Tier} from './post';
import {LATE, NOISE, patch, rep, SHADOW, smooth} from './shader';
import type {Style, StyleName} from './styles';
import {styleOf} from './styles';
import type {VfxSpec} from './vfx/layer';
import {VfxLayer} from './vfx/layer';

export type V3 = [number, number, number];
/** aperture in metres (0 = everything sharp); range = metres around the focus that stay sharp (tactics first) */
export type FocusKey = {at: number; on: 'target' | 'ball' | string | V3; aperture: number; range?: number};
/** house lights over the shot, `at` in clip seconds, smooth between keys: share of the key lights (with their beams and haze), of the rim lights, and of the hall
 *  (ambient light, stands, roof lamps, lamp sheen). LED boards and scoreboard stay on. Missing value = 1 */
export type HouseKey = {at: number; key?: number; /** one share for all rim lights, or one per rim light in the order of the light preset */ rim?: number | number[]; hall?: number;
  /** ambient light of the players only (share of the preset's `body`) */ body?: number;
  /** soft light from beside the lens on the players (share of the preset's `front`). Default: follows the key, but 70 % of it stays when the key is off, so nobody is a black
   *  hole in a dark hall; 0 = pure silhouettes on purpose */
  front?: number;
  /** own light of the ball (share of its colour): it stays orange on its dark side instead of black */ ball?: number;
  /** eye light: a small lamp beside the lens that only the eyes answer to, one soft point in each (0 = off, the default; 1 for a face in close-up) */ eyes?: number;
  /** a black flag beside the lens: what players show nearer than this many metres goes dark, so the shoulder of an over-the-shoulder shot frames the face instead of shining (0 = off, the default) */ flag?: number;
  /** exposure in stops: an iris that was open for the dark hall burns for a moment when the lights come on, then closes (`ev` 1.2 -> 0) */ ev?: number;
  /** the lamps are carried to another place for this shot (metres from the focus, x, y to half court, z up; as in lights.ts): key light, rim lights in the order of the preset */ keyFrom?: V3; rimFrom?: (V3 | null)[]};
export type Gev2Spec = VfxSpec & {
  /** whose house it is (brandTheme.ts): logo, words and colours of arena, court and hall; none = E2A */
  brand?: string;
  id?: string; fps?: number; duration?: number; width?: number; height?: number;
  /** CINEMATIC_GL: open part of the frame time (0.5 = 180 degrees, the default). 0 = sharp cover: the sub-frames still smooth edges and lens blur */
  shutter?: number;
  /** baked animation (public path or URL) and its play (object, or public path / URL of the JSON) */
  anim: string; play?: Play | string;
  style?: StyleName | Style; overrides?: unknown; tier?: keyof typeof TIERS;
  /** clip seconds -> play seconds, smooth between keys: [[0, 1.2], [2, 3.0], [3, 3.2]] ; default: 1:1 */
  time?: [number, number][];
  /** camera3d.ts keys (at = clip seconds) */
  camera: CamKey3[];
  focus?: FocusKey[] | false;
  floor?: FloorItem[];
  /** light effects inside the scene, by name (fx.ts): ballTrail, beacon, ... */
  fx?: FxItem[];
  /** per player: number, skin / hair (index or colour), kit override, other mesh */
  /** a4 = new athletes (default), v32 = the meshes of engine V3.x */
  cast?: CastName;
  players?: Record<string, Partial<{character: Character; num: string; skin: number | string; hair: number | string; kit: any; model: AthleteModel; hide: boolean}>>;
  /** seconds on the shot clock at play second 0. It counts with GAME time: slow in slow motion, still in a freeze, and stops when the ball goes in. Without a value here or in
   *  the play (`gev2.shotClock`) the clock stays dark */
  shotClock?: number;
  house?: HouseKey[];
  /** seconds added to the clock of the LED boards: which words stand behind the players of this shot (the text runs 0.022 of its loop per second) */
  boards?: number;
  /** false = the cube over the centre circle is not drawn in this shot (opt-in; for high cameras whose view runs across the centre line, where it would hide players) */
  cube?: boolean;
  /** play second at which the stands get up although no ball goes in (a fast break that smells of a basket); default: the make of the play */
  rise?: number;
  /** false = the banners under the roof behind both baskets are not drawn in this shot (opt-in; a banner close to a high camera shows its letters mirrored) */
  banners?: boolean;
  /** WORLD SHIFT (Coaching Lab V003): this shot is only drawn inside a circle on the floor that grows from `at` (play metres); r = [[clip second, metres], ...]. Outside of it the picture carries a key colour that the
   *  `worldShift` cut of the editing layer fills with the shot before: same bodies, same camera, other arena, light and clothes */
  front?: {at: [number, number]; r: [number, number][]; edge?: number};
  /** controlled comparison: frame n shows clip second `at` under take n, same bodies, same camera, one browser page (tools/gev2/look_lab.py). A take goes on top of the style of the shot */
  takes?: {at: number; list: {light?: unknown; grade?: unknown; court?: unknown}[]};
  /** print milliseconds per stage to the browser console (GEV2_LOG=info shows them) */
  profile?: boolean;
  /** another picture of the same moment instead of the film: 'team', 'id', 'depth' for compositing (tools/gev2/passes.py), 'mask' for measuring (tools/gev2/legibility.py) */
  debug?: PassName;
};
export type Loaded = {anim: Anim; play?: Play; models: Record<string, {scene: THREE.Group; rig: RigDesc; model: AthleteModel; extras?: THREE.Group}>};

/** share of the front light that stays when the key is switched off */
export const FRONT_STAYS = 0.7;
/** front light of a preset that does not say anything about it: nobody is a black hole, the mood stays */
export const FRONT = 0.1;
/** a lamp that is switched off glows on for a moment: no cut from light to black inside a shot (seconds) */
export const AFTERGLOW = 0.3;
/** seconds on the shot clock at play second t ('' = dark): counts with the play, stands still from the moment the ball is in */
export const clockAt = (start: number | undefined, t: number, make?: number) => (start === undefined ? '' : String(Math.max(0, Math.ceil(start - Math.min(t, make ?? Infinity) - 1e-6))));
/** the house lights at one moment, between two keys: shares, exposure, and the direction of a lamp that is carried (unit vector, undefined = it stays) */
export const houseAt = (h: HouseKey[], clip: number) => {
  let i = 0;
  while (i < h.length - 1 && h[i + 1].at <= clip) i++;
  const a = h[i], b = h[Math.min(h.length - 1, i + 1)], u = a === b ? 0 : smooth(a.at, b.at, clip), mix = (f: (q: HouseKey) => number) => f(a) * (1 - u) + f(b) * u;
  const unit = (p: V3): V3 => { const L = Math.hypot(...p) || 1; return [p[0] / L, p[1] / L, p[2] / L]; };
  const way = (f: (q: HouseKey) => V3 | null | undefined, own: V3): V3 | undefined => {
    if (!f(a) && !f(b)) return undefined;
    const x = unit(f(a) ?? own), y = unit(f(b) ?? own);
    return unit([0, 1, 2].map((j) => x[j] * (1 - u) + y[j] * u) as V3);
  };
  return {key: mix((q) => q.key ?? 1), hall: mix((q) => q.hall ?? 1), body: mix((q) => q.body ?? 1), front: mix((q) => q.front ?? Math.max(FRONT_STAYS, Math.min(1, q.key ?? 1))), ball: mix((q) => q.ball ?? 0), eyes: mix((q) => q.eyes ?? 0), flag: mix((q) => q.flag ?? 0), ev: mix((q) => q.ev ?? 0),
    rim: (n: number) => mix((q) => (Array.isArray(q.rim) ? q.rim[n] ?? 1 : q.rim ?? 1)), from: (group: string, n: number, own: V3) => way((q) => (group === 'key' ? (n ? undefined : q.keyFrom) : q.rimFrom?.[n]), own)};
};
/** houseAt with lamps that glow on for AFTERGLOW seconds after they are switched off. A pure function of the clip second */
export const glowing = (h: HouseKey[], clip: number) => {
  const H = houseAt(h, clip);
  if (h.length < 2) return H;
  const past = [0.25, 0.5, 0.75].map((x) => ({w: (1 - x) ** 2, q: houseAt(h, clip - x * AFTERGLOW)})), most = (f: (q: ReturnType<typeof houseAt>) => number) => Math.max(f(H), ...past.map((p) => p.w * f(p.q)));
  return {...H, key: most((q) => q.key), hall: most((q) => q.hall), front: most((q) => q.front), rim: (n: number) => most((q) => q.rim(n))};
};
/** radius of the world shift at a clip second; after the last key the whole picture is this world */
const frontAt = (f: Gev2Spec['front'], clip: number): [number, number, number, number] | undefined => {
  if (!f || clip > f.r[f.r.length - 1][0] + 1e-6) return undefined;
  const k = f.r.findIndex((q) => q[0] >= clip), [t1, b] = f.r[Math.max(0, k)], [t0, a] = f.r[Math.max(0, k - 1)], x = t1 > t0 ? Math.max(0, Math.min(1, (clip - t0) / (t1 - t0))) : 1;
  return [f.at[0], f.at[1], a + (b - a) * x, f.edge ?? 1];
};
/** a light preset as it stands at one moment of the house lights, for a renderer that takes one preset per picture (tools/gev2/cycles) */
export const housed = (L: LightPreset, h: HouseKey[] | undefined, clip: number): LightPreset => {
  if (!h?.length) return L;
  const H = houseAt(h, clip), count = {key: 0, rim: 0};
  return {...L, body: (L.body ?? 1) * H.body, crowd: L.crowd * H.hall, env: {...L.env, k: L.env.k * H.hall}, hemi: [L.hemi[0], L.hemi[1], L.hemi[2] * H.hall],
    lights: L.lights.map((l) => {
      const g = l.shadow ? 'key' : 'rim', n = count[g]++, d = H.from(g, n, l.from), r = Math.hypot(...l.from);
      return {...l, k: l.k * (g === 'key' ? H.key : H.rim(n)), from: d ? (d.map((x) => x * r) as V3) : l.from};
    })};
};

/** monotone cubic through the time keys: speed ramps without a jerk, never backwards */
export const timeAt = (keys: [number, number][] | undefined, c: number): number => {
  if (!keys || !keys.length) return c;
  if (keys.length === 1) return keys[0][1] + (c - keys[0][0]);
  const n = keys.length, d = keys.slice(1).map((k, i) => (k[1] - keys[i][1]) / Math.max(1e-6, k[0] - keys[i][0]));
  if (c <= keys[0][0]) return keys[0][1];
  if (c >= keys[n - 1][0]) return keys[n - 1][1];
  const m = keys.map((_, i) => (i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i])));
  let i = 0;
  while (c > keys[i + 1][0]) i++;
  const h = keys[i + 1][0] - keys[i][0], u = (c - keys[i][0]) / h, u2 = u * u, u3 = u2 * u;
  return keys[i][1] * (2 * u3 - 3 * u2 + 1) + m[i] * h * (u3 - 2 * u2 + u) + keys[i + 1][1] * (3 * u2 - 2 * u3) + m[i + 1] * h * (u3 - u2);
};
export const camAt = (s: Gev2Spec, play: Play | undefined, clip: number): Cam3 => camera3At((play ?? {tracks: {}, duration: 0}) as Play, s.camera, clip, timeAt(s.time, clip));
export const applyCam = (c: THREE.PerspectiveCamera, k: Cam3, aspect: number) => {
  c.fov = k.fov;
  c.aspect = aspect;
  c.near = 0.12;
  c.far = 130;
  c.position.set(...P3(k.pos));
  c.up.set(...P3(k.up));
  c.lookAt(...P3(k.target));
  if (k.roll) c.rotateZ((k.roll * Math.PI) / 180);
  c.updateProjectionMatrix();
  c.updateMatrixWorld(true);
};
/** screen position (px) of a point in play metres, for React overlays that must stick to the 3D scene */
export const projector = (s: Gev2Spec, play: Play | undefined, clip: number, W: number, H: number) => {
  const c = new THREE.PerspectiveCamera();
  applyCam(c, camAt(s, play, clip), W / H);
  const v = new THREE.Vector3();
  return (p: V3) => { v.set(...P3(p)).project(c); return {x: (v.x * 0.5 + 0.5) * W, y: (0.5 - v.y * 0.5) * H, visible: v.z > -1 && v.z < 1}; };
};

/** eye light (`eyes` of the house lights): one soft point on the cornea and a little light in the iris, as from a small lamp low beside the lens (or the shining floor).
 *  The eyes of the athletes are plain spheres, so the bulge of the cornea is computed: the way the eye looks comes from bind space (+z = straight ahead) through the derivatives of both positions */
const EYE = {uEye: {value: 0}}, FLAG = {uFlag: {value: 0}, uFront: {value: 0}, uPure: {value: new THREE.Vector2()}};
LATE.push((_m, key, sh) => {
  if (/^(skin|fabric|trim|elastic|hair|shoe|sole|eye|frame|other)/.test(key)) {
    Object.assign(sh.uniforms, FLAG);
    const skin = key.startsWith('skin'), cloth = /^(fabric|trim|elastic)/.test(key);
    // V2.1. purity: light = result / colour of the thing; its colour is pulled to grey, its strength stays. front: a white card beside the lens, wrapped softly round the body;
    // dark skin gets up to 3.4 times more of it (a photographer opens for it), light skin and white cloth get the plain amount, navy cloth half of it (it has to stay navy)
    sh.fragmentShader = 'uniform float uFlag, uFront; uniform vec2 uPure;\n' + rep(sh.fragmentShader, '#include <opaque_fragment>', `
    { vec3 e2aC = max(diffuseColor.rgb, vec3(0.006));
      ${skin || cloth ? `vec3 e2aL = outgoingLight / e2aC; outgoingLight = mix(outgoingLight, e2aC * dot(e2aL, vec3(0.2126, 0.7152, 0.0722)), uPure.${skin ? 'x' : 'y'});` : ''}
      float e2aN = saturate(dot(normal, normalize(vViewPosition)));
      outgoingLight += diffuseColor.rgb * uFront * (0.30 + 0.70 * e2aN)${skin ? ' * mix(3.4, 1.0, smoothstep(0.02, 0.30, dot(e2aC, vec3(0.2126, 0.7152, 0.0722))))' : cloth ? ' * mix(0.5, 1.0, smoothstep(0.02, 0.25, dot(e2aC, vec3(0.2126, 0.7152, 0.0722))))' : ''}; }
    if (uFlag > 0.0) outgoingLight *= mix(0.05, 1.0, smoothstep(uFlag - 0.12, uFlag, vViewPosition.z));
    #include <opaque_fragment>`);
  }
  if (!key.startsWith('eyeA4')) return;
  Object.assign(sh.uniforms, EYE);
  sh.fragmentShader = 'uniform float uEye;\n' + rep(sh.fragmentShader, '#include <emissivemap_fragment>', `#include <emissivemap_fragment>
    if (uEye > 0.0) {
      vec3 a1 = dFdx(vBind), a2 = dFdy(vBind), a3 = normalize(cross(a1, a2)), b1 = dFdx(-vViewPosition), b2 = dFdy(-vViewPosition), b3 = normalize(cross(b1, b2));
      float s = length(b1) / max(length(a1), 1e-9); vec3 c = inverse(mat3(a1, a2, a3)) * vec3(0.0, 0.0, 1.0);
      vec3 gaze = normalize((c.x * b1 + c.y * b2) / s + c.z * b3), h = normalize(normalize(vViewPosition) + normalize(vec3(-0.45, -0.2, 0.87)));
      vec3 side = 0.65 * (h - dot(h, gaze) * gaze), spot = side + sqrt(max(0.0, 1.0 - dot(side, side))) * gaze;
      totalEmissiveRadiance += uEye * (0.30 * diffuseColor.rgb + vec3(1.0, 0.94, 0.84) * smoothstep(0.9925, 0.9965, dot(normal, spot)));
    }`);
});

const ballEvents = (a: Anim, play?: Play): BallEvent[] => {
  const ev = (a.extra as any)?.ball?.events as BallEvent[] | undefined;
  if (ev?.length) return ev;
  const marks = ((play as any)?.marks ?? {}) as Record<string, number>, t = marks.make ?? Object.entries(marks).find(([k]) => k.endsWith('.make'))?.[1]; // 'make', 'shot.make', 'finish.make'
  if (t === undefined) return [];
  const p = ballAt(a, t - 0.02), q = ballAt(a, t + 0.02);
  return [{k: 'make', t, v: [(q[0] - p[0]) / 0.04, (q[1] - p[1]) / 0.04, Math.min(-3, (q[2] - p[2]) / 0.04)]}];
};

const ballMesh = () => {
  const m = patch(new THREE.MeshPhysicalMaterial({color: '#C65A1E', roughness: 0.62, clearcoat: 0.12, clearcoatRoughness: 0.5}), 'ball', (sh) => {
    sh.vertexShader = rep('varying vec3 vB;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n vB = position;');
    let f = 'varying vec3 vB;\n' + NOISE + sh.fragmentShader;
    f = rep(f, '#include <map_fragment>', `#include <map_fragment>
      vec3 q = normalize(vB); float s = min(min(abs(q.x), abs(q.y)), abs(abs(q.x) - (0.46 + 0.5 * q.y * q.y)) * 0.8);
      float aa = fwidth(s) + 1e-4; float seam = 1.0 - smoothstep(0.018, 0.018 + aa * 1.2, s);
      diffuseColor.rgb *= 0.88 + 0.22 * e2aN3(q * 7.0);
      float fw = length(fwidth(vB)); float peb = (1.0 - smoothstep(0.0006, 0.0022, fw)) * (e2aN3(vB * 900.0) - 0.5);
      diffuseColor.rgb *= 1.0 + 0.35 * peb;
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.012, 0.010, 0.010), seam);`);
    f = rep(f, '#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor = mix(roughnessFactor + 0.25 * peb, 0.5, seam);');
    f = rep(f, '#include <emissivemap_fragment>', 'totalEmissiveRadiance *= diffuseColor.rgb * (0.4 + 0.6 * saturate(dot(normal, normalize(vViewPosition))));');   // `ball` of the house lights
    sh.fragmentShader = f;
  });
  const b = new THREE.Mesh(new THREE.SphereGeometry(0.121, 48, 32), m);
  b.castShadow = b.receiveShadow = true;
  b.layers.enable(1);
  return b;
};

const FLAT = new THREE.Matrix4();
export class World {
  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera();
  style: Style;
  grade: Grade;
  court: Court;
  arena: Arena;
  athletes: Record<string, Athlete> = {};
  ball = ballMesh();
  pipe: Pipeline;
  private fx: FxLayer;
  private vfx: VfxLayer;
  private play?: Play;
  private anim: Anim;
  private light: LightPreset;
  /** light returned by the floor: irradiance of the keys x mean colour of the boards */
  private bounce = new THREE.Color();
  private stands = 0;
  private tier: Tier;
  private style0: Style;
  private lamps: {light: THREE.Light; k: number; group: 'key' | 'rim' | 'hall'; /** number inside its group */ n: number; from?: V3}[] = [];
  private keyNow = 1;
  private bodyNow = 1;
  /** the ball went in (play seconds) */
  private make?: number;
  private suns?: THREE.Group;
  /** the grade of the style; `grade` is the one of this moment (`ev` of the house) */
  private film: Grade;
  /** bounces, releases, makes ... of the ball (extra.ball.events of the baked file; the make of the play when it has none) */
  readonly events: BallEvent[];
  constructor(private gl: THREE.WebGLRenderer, readonly spec: Gev2Spec, a: Loaded, private W: number, private H: number) {
    const tier = (this.tier = TIERS[spec.tier ?? 'PRODUCTION']);
    SHADOW.blocker = tier.blocker;
    SHADOW.taps = tier.taps;
    this.play = a.play;
    this.anim = a.anim;
    this.events = ballEvents(a.anim, a.play);
    this.style = styleOf(spec.style ?? 'signatureV2', spec.overrides);
    this.style0 = this.style;
    this.make = this.events.find((e) => e.k === 'make')?.t;
    this.grade = typeof this.style.grade === 'string' ? GRADES[this.style.grade] : this.style.grade;
    this.film = this.grade;
    this.light = lightOf(this.style.light);
    const s = this.scene, L = this.light, T0 = performance.now(), lap: string[] = [];
    const tick = (n: string) => { if (spec.profile) lap.push(`${n} ${(performance.now() - T0).toFixed(0)}`); };
    const c0 = L.pool.c ?? [0, 5.2];
    gl.shadowMap.enabled = tier.shadowMap > 0;
    gl.shadowMap.type = THREE.PCFShadowMap;
    this.relight(L);
    this.court = new Court(this.style.court, {...L.pool, c: c0});
    s.add(this.court.mesh);
    this.floorLight();
    tick('env+court');
    const ac: ArenaCfg = typeof this.style.arena === 'string' ? ARENAS[this.style.arena] : this.style.arena;
    this.stands = this.style.stands ?? (ac.kind === 'bowl' ? 0.0045 : 0);
    this.arena = new Arena(ac, {crowdLight: L.crowd, crowdRim: L.crowdRim, beams: L.beams ?? 0, beamColor: L.beamColor ?? '#FFFFFF', density: tier.crowd * (this.style.crowd ?? 1), focus: c0});
    s.add(this.arena.group);
    tick('arena');
    const ids = Object.keys(this.anim.players);
    ids.forEach((id, i) => {
      const p = this.anim.players[id], o = spec.players?.[id] ?? {};
      if (o.hide) return;
      const m = a.models[id];
      const kit = kitOf(o.kit ?? this.style.kits[p.team]), B = this.style.body, ch = m.model.kind === 'a4' ? o.character ?? CHARACTERS[id] : undefined;
      const look: AthleteLook = {kit: B?.wrinkle || B?.matte ? {...kit, wrinkle: B.wrinkle ?? kit.wrinkle, matte: B.matte ?? kit.matte} : kit, num: o.num ?? defaultNum(id), skin: o.skin ?? (i * 7 + (p.team === 'X' ? 3 : 0)) % 10, hair: o.hair ?? (i * 3 + 1) % 10, character: ch && B?.muscle ? {...ch, look: {muscle: B.muscle, ...(ch as {look?: object}).look}} as typeof ch : ch};
      const at = new Athlete(m.scene, m.rig, this.anim.bones, m.model, look, m.extras, RIGS[p.rig]);
      this.athletes[id] = at;
      s.add(at.obj);
    });
    s.add(this.ball);
    this.ball.visible = !spec.players?.ball?.hide;      // players: {ball: {hide: true}} = a portrait without the ball of the man beside him
    if (L.ball) Object.assign(this.ball.material, {sheen: L.ball, sheenRoughness: 0.4, sheenColor: new THREE.Color('#FFC08A')});   // light preset: edge of the ball
    this.fx = new FxLayer(spec.fx ?? [], a.anim, a.play, this.style.palette);
    s.add(this.fx.group);
    const ink = this.style.court.proj?.ink ?? 0;
    if (ink) this.fx.build(ink);
    this.vfx = new VfxLayer({spec, anim: a.anim, models: a.models, pal: this.style.palette, ink, arena: this.arena.group, ball: this.ball, athletes: this.athletes, W, H, dur: spec.duration ?? 5, time: (c) => timeAt(spec.time, c),
      cam: (c) => { const k = new THREE.PerspectiveCamera(); applyCam(k, camAt(spec, a.play, c), W / H); return k; }});
    s.add(this.vfx.group);
    this.pipe = new Pipeline(gl, W, H, tier);
    tick('athletes+pipeline');
    if (spec.profile) console.log(`gev2 build (ms since start): ${lap.join(' | ')}`);
  }

  /** hang the lamps of a preset: environment, key, fill and rim lights, what they do to the players */
  private relight(L: LightPreset) {
    const s = this.scene, tier = this.tier;
    if (this.suns) { s.remove(this.suns); this.suns.traverse((o) => (o as THREE.DirectionalLight).shadow?.dispose?.()); s.environment?.dispose(); }
    this.light = L;
    s.environment = buildEnv(this.gl, L.env);
    s.environmentIntensity = L.env.k;
    const lights = (this.suns = buildLights(L, [0, 5.4], {map: tier.shadowMap, half: 10.5}));
    s.add(lights);
    const suns = lights.children.filter((o) => (o as THREE.DirectionalLight).isDirectionalLight) as THREE.DirectionalLight[];
    const count = {key: 0, rim: 0, hall: 0};
    this.lamps = lights.children.filter((o) => (o as THREE.Light).isLight).map((o) => { const l = o as THREE.Light, i = suns.indexOf(l as THREE.DirectionalLight), group = i < 0 ? 'hall' : L.lights[i].shadow ? 'key' : 'rim'; return {light: l, k: l.intensity, group, n: count[group]++, from: L.lights[i]?.from}; });
  }
  /** what the lit boards send back to the bodies */
  private floorLight() {
    const L = this.light, E = L.lights.reduce((k, l) => k + (l.shadow ? (l.k * l.from[2]) / Math.hypot(...l.from) : 0), 0);
    this.bounce.copy(floorColor(this.style.court));
    const grey = 0.3 * this.bounce.r + 0.6 * this.bounce.g + 0.1 * this.bounce.b;
    this.bounce.lerp(new THREE.Color(grey, grey, grey), 0.55).multiplyScalar(E * (L.bounce ?? 0.5));
  }
  /** `takes`: the next light, grade or floor in the same world */
  private take(o: {light?: unknown; grade?: unknown; court?: unknown}) {
    const st = styleOf({...this.style0, ...(typeof o.light === 'string' ? {light: o.light as LightName} : {}), ...(typeof o.grade === 'string' ? {grade: o.grade as GradeName} : {})}, {...(typeof o.light === 'object' ? {light: o.light} : {}), ...(typeof o.grade === 'object' ? {grade: o.grade} : {}), ...(o.court ? {court: o.court} : {})});
    this.style = st;
    this.grade = this.film = typeof st.grade === 'string' ? GRADES[st.grade] : st.grade;
    if (o.light) this.relight(lightOf(st.light));
    this.scene.remove(this.court.mesh);
    this.court = new Court(st.court, {...this.light.pool, c: this.light.pool.c ?? [0, 5.2]});
    this.scene.add(this.court.mesh);
    this.floorLight();
    if (o.light) this.arena.dress({crowdLight: this.light.crowd, crowdRim: this.light.crowdRim, beams: this.light.beams ?? 0, beamColor: this.light.beamColor ?? '#FFFFFF'});
  }

  /** everything that moves, at a clip second */
  pose(clip: number) {
    const t = Math.max(0, Math.min(this.anim.duration, timeAt(this.spec.time, clip)));
    const U = this.court.u;
    Object.entries(this.athletes).forEach(([id, at], i) => {
      at.pose(poseOf(this.anim, id, t), this.anim.players[id].sc, handsAt(this.anim, id, t));
      at.look(faceAt(this.anim, id, t));                          // eyes: ball, mate, own man, rim; blink (face.ts)
      if (i > 9) return;
      const c = at.contacts();
      c.feet.forEach((f, j) => { U.uFoot.value[i * 2 + j].set(f[0], f[1], f[2], f[3]); U.uFootK.value[i * 2 + j] = f[4]; });
      U.uBody.value[i].set(c.body[0], c.body[1], 0.34 * Math.max(0.15, 1 - Math.max(0, c.body[2] - 0.8) / 1.2), 0.42);
    });
    const b = ballAt(this.anim, t);
    this.ball.position.set(...P3(b));
    U.uBallP.value.set(b[0], b[1], this.ball.visible ? b[2] : 99, 0.121);
    this.spin(t, b);
    const flat = squashAt(this.anim, t);
    this.ball.matrixAutoUpdate = flat <= 0;
    if (flat > 0) {                                      // on the floor: lower and wider in the WORLD axes, whatever way the ball has turned; it keeps touching the boards
      this.ball.position.y -= 0.121 * flat;
      this.ball.matrix.makeRotationFromQuaternion(this.ball.quaternion).premultiply(FLAT.makeScale(1 + flat / 2, 1 - flat, 1 + flat / 2)).setPosition(this.ball.position);
      this.ball.matrixWorldNeedsUpdate = true;
    }
    this.arena.setNet(t, b, this.events);
    const k = camAt(this.spec, this.play, clip);
    applyCam(this.camera, k, this.W / this.H);
    this.ball.updateMatrixWorld(true);
    this.fx.update(t, clip, this.camera);
    this.vfx.update(t, clip, this.camera);
    return {t, k};
  }
  private spin(t: number, b: V3) {
    const a = this.anim, sp = a.ball.spin;
    if (sp) {
      const f = Math.max(0, Math.min(a.n - 1, t * a.fps)), i = Math.min(a.n - 2, Math.floor(f)), o = i * 4;
      const q = new THREE.Quaternion(sp[o], sp[o + 2], -sp[o + 1], sp[o + 3]), r = new THREE.Quaternion(sp[o + 4], sp[o + 6], -sp[o + 5], sp[o + 7]);
      this.ball.quaternion.copy(q.slerp(r, f - i));
      return;
    }
    // no baked orientation: backspin in flight about the horizontal axis square to the path, slow roll otherwise
    const n = ballAt(a, Math.min(a.duration, t + 0.02)), dx = n[0] - b[0], dy = n[1] - b[1], L = Math.hypot(dx, dy) || 1;
    const fl = flightAt(a, t);
    this.ball.quaternion.setFromAxisAngle(new THREE.Vector3(-dy / L, 0, -dx / L), fl ? t * 14 : 0.6);
  }

  /** house lights of this moment; nothing is touched without `house` */
  private power(clip: number) {
    EYE.uEye.value = FLAG.uFlag.value = 0;
    FLAG.uFront.value = this.light.front ?? FRONT;
    FLAG.uPure.value.set(...(this.light.pure ?? [0, 0]));
    if (!this.spec.house?.length) return;
    const H = glowing(this.spec.house, clip);
    FLAG.uFront.value *= H.front;
    let rims = 0;
    for (const l of this.lamps) {
      const share = l.group === 'rim' ? H.rim(l.n) : H[l.group], dir = l.from && l.group !== 'hall' ? H.from(l.group, l.n, l.from) : undefined;
      l.light.intensity = l.k * share;
      if (l.group === 'rim') rims = Math.max(rims, share);
      if (dir) { const d = l.light as THREE.DirectionalLight; d.position.copy(d.target.position).addScaledVector(new THREE.Vector3(...P3(dir)), 26); }
    }
    this.scene.environmentIntensity = this.light.env.k * H.hall;
    this.court.power(H.hall);
    this.arena.power(H.key, rims, H.hall);
    this.keyNow = H.key;
    this.bodyNow = H.body;
    this.grade = H.ev ? {...this.film, exposure: this.film.exposure * 2 ** H.ev} : this.film;
    this.ball.material.emissive.setScalar(H.ball);
    EYE.uEye.value = H.eyes;
    FLAG.uFlag.value = H.flag;
  }

  render(clip: number, frame: number) {
    const {spec} = this;
    if (spec.takes) { clip = spec.takes.at; this.take(spec.takes.list[Math.min(frame, spec.takes.list.length - 1)]); }
    const T0 = performance.now();
    if (spec.profile) this.pipe.prof = {};
    this.power(clip);
    BODY.uFill.value = (this.light.body ?? 1) * this.bodyNow;
    BODY.uBounce.value.copy(this.bounce).multiplyScalar(this.keyNow);
    HAIR_FORM.value = (this.style.body?.hair ?? 0) * this.keyNow;
    const {t, k} = this.pose(clip);
    if (spec.debug) return this.pipe.mask(this.scene, this.camera, Object.entries(this.athletes).map(([id, a]) => ({id, obj: a.obj, team: this.anim.players[id].team})), this.ball, this.court.mesh, spec.debug);
    const tP = performance.now();
    // floor projection layer
    const yaw = (Math.atan2(k.target[0] - k.pos[0], k.pos[1] - k.target[1]) * 180) / Math.PI;
    const n = paintFloor(this.court.g, spec.floor ?? [], makeCtx({t, clip, play: this.play, anim: this.anim, pal: this.style.palette, yaw, ink: this.style.court.proj?.ink, cam: k}), this.court.window);
    this.court.commit(n);
    const tF = performance.now();
    this.arena.update({t, clip: clip + (spec.boards ?? 0), cam: this.camera.position, make: spec.rise ?? this.make, cube: spec.cube, banners: spec.banners});
    const own = this.play as {shotClock?: number; gev2?: {shotClock?: number}} | undefined;
    this.arena.setClock(clockAt(spec.shotClock ?? own?.gev2?.shotClock ?? own?.shotClock, t, this.make));
    const focus = this.focusAt(clip, t, k);
    const tier = this.pipe.tier;
    let span = tier.sub > 1 ? (spec.shutter ?? tier.shutter) / (spec.fps ?? 30) : 0, subs: number | undefined;
    if (tier.adapt && span > 0) ({span, n: subs} = this.adapt(clip, span, tier.adapt, frame));
    this.pipe.render({front: frontAt(spec.front, clip), n: subs,scene: this.scene, camera: this.camera, court: this.court, grade: this.grade, focus, stands: this.stands, standsNear: this.style.standsNear ?? 0, seed: frame, reflect: (this.style.court.reflect ?? 1) > 0,
      sub: tier.sub > 1 ? (o) => { this.pose(clip + o * span); } : undefined}, this.light.haze && this.keyNow !== 1 ? {...this.light.haze, k: this.light.haze.k * this.keyNow} : this.light.haze);
    if (spec.profile) console.log(`gev2 frame ${frame}: ${(performance.now() - T0).toFixed(0)} ms | ${Object.entries({pose: tP - T0, floor: tF - tP, ...this.pipe.prof!}).map(([a, b]) => `${a} ${b.toFixed(0)}`).join(' | ')} | calls ${this.gl.info.render.calls} tris ${this.gl.info.render.triangles}`);
  }
  /** ULTRA_ADAPT: the fastest screen motion over the open shutter (camera + heads, hands, feet of the players + ball + a grid of court points, those in the
   *  frame), in pixels of a 1080 px wide frame; then as many sub-frames as keep ~`px` between two of them, and past `max` a shorter shutter */
  private probes?: THREE.Object3D[];
  private adapt(clip: number, span: number, a: {px: number; min: number; max: number}, frame: number) {
    this.probes ??= Object.values(this.athletes).flatMap((at) => { const l: THREE.Object3D[] = []; at.obj.traverse((o) => { if ((o as THREE.Bone).isBone && /^(head|hand|foot|toe)/i.test(o.name)) l.push(o); }); return l; });
    const v = new THREE.Vector3(), W = this.W, H = this.H, sc = 1080 / W;
    const shot = () => {
      const pts: (number[] | null)[] = [];
      const put = (p: THREE.Vector3) => { v.copy(p).project(this.camera); pts.push(v.z < 1 && Math.abs(v.x) < 1.1 && Math.abs(v.y) < 1.1 ? [v.x * W * 0.5, v.y * H * 0.5] : null); };
      for (const b of this.probes!) put(b.getWorldPosition(v));
      if (this.ball.visible) put(v.setFromMatrixPosition(this.ball.matrixWorld)); else pts.push(null);
      for (let x = -7.5; x <= 7.5; x += 3.75) for (let z = 0; z >= -28; z -= 3.5) put(v.set(x, 0, z));
      return pts;
    };
    this.pose(clip - span / 2); const A = shot();
    this.pose(clip + span / 2); const B = shot();
    this.pose(clip);
    let d = 0, dj = 0, seen = 0;
    const nb = this.probes.length;
    A.forEach((p, i) => { const q = B[i]; if (p && q) { const m = Math.hypot(p[0] - q[0], p[1] - q[1]) * sc; d = Math.max(d, m); if (i < nb) { dj = Math.max(dj, m); seen++; } } });
    const n = Math.max(a.min, Math.min(a.max, Math.ceil(d / a.px))), k = Math.min(1, (a.px * n) / Math.max(d, 1e-6));
    if (this.spec.profile) console.log(`gev2 adapt frame ${frame}: motion ${d.toFixed(1)} px over the shutter (joints ${dj.toFixed(1)}, ${seen}/${nb} seen), ${n} sub-frames, shutter x${k.toFixed(2)}`);
    return {span: span * k, n};
  }
  private focusAt(clip: number, t: number, k: Cam3) {
    const d = this.style.dof;
    const F = this.spec.focus ?? (d ? [{at: 0, on: 'target', aperture: d.aperture, range: d.range}] as FocusKey[] : false);
    if (F === false || !F.length) return undefined;
    const dist = (on: FocusKey['on']) => {
      const p: V3 = on === 'target' ? (k.target as V3) : on === 'ball' ? ballAt(this.anim, t) : typeof on === 'string' ? ((h) => [h[0], h[1], h[2] + 0.35] as V3)(hipsAt(this.anim, on, t)) : on;
      const f = new THREE.Vector3(0, 0, -1).transformDirection(this.camera.matrixWorld);
      return Math.max(0.5, new THREE.Vector3(...P3(p)).sub(this.camera.position).dot(f));
    };
    let i = 0;
    while (i < F.length - 1 && F[i + 1].at <= clip) i++;
    const a = F[i], b = F[Math.min(F.length - 1, i + 1)], u = b === a ? 0 : smooth(a.at, b.at, clip);
    return {dist: dist(a.on) * (1 - u) + dist(b.on) * u, aperture: a.aperture * (1 - u) + b.aperture * u, range: (a.range ?? 0) * (1 - u) + (b.range ?? 0) * u};
  }
  dispose() {
    this.pipe.dispose();
    this.scene.environment?.dispose();
  }
}
/** believable, readable jersey numbers that do not repeat across a team */
const NUMS: Record<string, string> = {O1: '4', O2: '11', O3: '23', O4: '8', O5: '15', X1: '7', X2: '10', X3: '21', X4: '9', X5: '14'};
export const defaultNum = (id: string) => NUMS[id] ?? id.replace(/\D/g, '') ?? '0';
