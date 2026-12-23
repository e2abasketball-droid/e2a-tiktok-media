// E2A Graphics Engine V2.1: living eyes. (1) eyeMaterial(): iris with fibres and a dark ring, small pupil, domed wet cornea, lid that throws a shadow and can close: all computed on the
// eyeball the athlete has, no picture and no new mesh. (2) faceAt(): where a player looks and when he blinks, from the baked animation alone. Both are pure functions of the frame.
import * as THREE from 'three';
import type {Anim} from './anim';
import {ballAt, flightAt, hipsAt, holderAt, P3} from './anim';
import type {V3} from './anim';
import {LIPS} from './hair';
import {NOISE, patch, rep} from './shader';
import type {Shader} from './shader';

// ---------------------------------------------------------------- the eye
/** iris: outer and inner colour (sRGB). Brown is the rule; light eyes are a character's own */
export const IRIS = {dark: ['#2C170C', '#5B3317'], brown: ['#3C2110', '#7A4A22'], hazel: ['#4A3517', '#8A6A30'], green: ['#3B4A35', '#7E8450'], blue: ['#3A5268', '#8397A0']} satisfies Record<string, [string, string]>;
export type IrisName = keyof typeof IRIS;
export type EyeU = {uEyeC: {value: THREE.Vector3}; /** centre of the iris of the left (x, y) and of the right eye (z, w), mm from the centre of the eyeball */ uGaze: {value: THREE.Vector4};
  /** upper edge of the opening, lower edge (mm over the centre of the eyeball), how far the lid is closed 0..1, extra lowering (mm) */ uLid: {value: THREE.Vector4}; uIrisA: {value: THREE.Color}; uIrisB: {value: THREE.Color}; uSkinMap: {value: THREE.Texture | null}};
/** straight ahead: the opening of these heads lies a little under the middle of the eyeball */
const REST = -2.1;
const IRIS_R = 4.5;
/** upper edge of the opening of each face recipe, measured on the meshes (mm) */
const OPEN: Record<string, number> = {f1: 1.2, f2: 1.2, f3: 1.35, f4: 1.7, f5: 2.3};
export const eyeU = (eyes: THREE.BufferGeometry | undefined, iris: IrisName, morph: Record<string, number>, own: string): EyeU => {
  const c = new THREE.Vector3(0.0333, 1.977, 0.142), P = eyes?.attributes.position;
  if (P) {                                                     // the eyeball is a sphere: its middle = the middle of the box of one eye, and 18.1 mm behind its front
    let y0 = 9, y1 = -9, x0 = 9, x1 = -9, z1 = -9;
    for (let i = 0; i < P.count; i++) if (P.getX(i) > 0) { y0 = Math.min(y0, P.getY(i)); y1 = Math.max(y1, P.getY(i)); x0 = Math.min(x0, P.getX(i)); x1 = Math.max(x1, P.getX(i)); z1 = Math.max(z1, P.getZ(i)); }
    c.set((x0 + x1) / 2, (y0 + y1) / 2, z1 - 0.0181);
  }
  let open = 0, sum = 0;
  for (const [k, w] of Object.entries(morph)) if (k.startsWith('face.') && OPEN[k.slice(5)]) { open += w * OPEN[k.slice(5)]; sum += w; }
  open += Math.max(0, 1 - sum) * (OPEN[own] ?? 1.3);
  const [a, b] = IRIS[iris];
  return {uEyeC: {value: c}, uGaze: {value: new THREE.Vector4(0, REST, 0, REST)}, uLid: {value: new THREE.Vector4(open - 0.35, -6.6, 0, 0)}, uIrisA: {value: new THREE.Color(a)}, uIrisB: {value: new THREE.Color(b)}, uSkinMap: {value: null}};
};
/** uv of the skin of the upper lid (same layout on every body) */
const LID_UV = '0.8285, 0.4853';
/** albedo of the white of the eye: least (dark skin) and most (light skin). In between it is a tenth lighter than the skin of the lid. V2.1 round 1 had 0.55 for everybody: on brown skin three times the skin */
const WHITE = [0.115, 0.36];
/** V3: glint 1 = the window of light on the cornea a little brighter, and wider from far (where the eye is a few pixels), so the eye still reads as wet and alive; 0 = V2.1 */
export const EYE = {glint: 1};
export const eyeMaterial = (U: EyeU) => {
  const m = new THREE.MeshPhysicalMaterial({color: '#ffffff', roughness: 0.30, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.07, specularIntensity: 0.3});
  return patch(m, 'eyeA4v21', (sh: Shader) => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = 'varying vec3 vBind; varying vec3 vEx; varying vec3 vEy;\n' + rep(rep(sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n  vBind = position;'), '#include <skinnormal_vertex>', `#include <skinnormal_vertex>
      #ifdef USE_SKINNING
        vEx = normalMatrix * (skinMatrix * vec4(1.0, 0.0, 0.0, 0.0)).xyz; vEy = normalMatrix * (skinMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz;      // right and up of the head, as the lens sees them
      #else
        vEx = normalMatrix * vec3(1.0, 0.0, 0.0); vEy = normalMatrix * vec3(0.0, 1.0, 0.0);
      #endif`);
    let f = `varying vec3 vBind; varying vec3 vEx; varying vec3 vEy; uniform vec3 uEyeC; uniform vec4 uGaze; uniform vec4 uLid; uniform vec3 uIrisA; uniform vec3 uIrisB; uniform sampler2D uSkinMap;\n` + NOISE + sh.fragmentShader;
    f = rep(f, '#include <map_fragment>', `
      float sd = vBind.x > 0.0 ? 1.0 : -1.0; vec3 e = (vBind - vec3(sd * uEyeC.x, uEyeC.yz)) * 1000.0;       // mm from the middle of this eyeball
      // px = millimetres per pixel; far = 1 from about 3 mm on (6 m, medium lens): there an eye is a sign, not an organ. The iris is drawn a sixth larger and darker, or the white eats it and he looks blind
      float px = 0.5 * (fwidth(e.x) + fwidth(e.y)), far = smoothstep(0.8, 2.6, px), RI = ${IRIS_R.toFixed(1)} * (1.0 + 0.17 * far);
      vec2 t = e.xy - (sd > 0.0 ? uGaze.xy : uGaze.zw); float r = length(t) / RI, aa = 1.1 * px, ar = aa / RI, xo = e.x * sd - 1.8;
      float open = uLid.x - uLid.w - 0.030 * xo * xo, low = uLid.y + 0.016 * xo * xo, edge = mix(open, low, uLid.z), under = edge - e.y;      // under = mm below the edge of the upper lid
      float ang = atan(t.y, t.x), fib = 0.6 * e2aN2(vec2(ang * 7.0 + 40.0, r * 1.7)) + 0.4 * e2aN2(vec2(ang * 19.0 + 90.0, r * 3.1));
      vec3 iris = mix(uIrisB, uIrisA, smoothstep(0.34, 0.86, r)) * (0.42 + 0.78 * fib) * (1.0 - 0.80 * smoothstep(0.80, 1.02, r)) * (1.0 - 0.45 * far);             // golden round the pupil, dark at the rim
      iris *= 0.75 + 0.70 * smoothstep(0.35, -0.85, t.y / RI);                                    // light falls in from above and gathers at the bottom
      float pup = 0.36 + 0.10 * far; iris = mix(vec3(0.0035), iris, smoothstep(pup - 0.6 * ar - 0.02, pup + 0.6 * ar, r));
      // the white follows the skin around it: never a lamp in a dark face
      vec3 lidS = textureLod(uSkinMap, vec2(${LID_UV}), 3.0).rgb; float wk = clamp(1.10 * dot(lidS, vec3(0.30, 0.59, 0.11)), ${WHITE[0].toFixed(3)}, ${WHITE[1].toFixed(3)});
      vec3 white = wk * mix(vec3(1.10, 0.985, 0.90), vec3(0.90, 0.50, 0.41), 0.75 * smoothstep(7.0, 12.0, abs(xo + 0.3))) * (0.94 + 0.12 * e2aN2(e.xy * vec2(0.5, 2.2) + 7.0));
      vec3 eyeC = mix(iris, white, smoothstep(0.95 - 0.6 * ar, 1.04 + 0.6 * ar, r));
      eyeC *= mix(0.22, 1.0, smoothstep(-0.2, 3.0, under)) * mix(0.62, 1.0, smoothstep(0.0, 1.3, e.y - low)) * (1.0 - 0.55 * smoothstep(5.0, 12.0, abs(xo)));              // shade of the lids and of the corners: a ball in a socket, no sticker
      float lid = smoothstep(-0.5 * aa - 0.05, 0.5 * aa + 0.05, -under);
      float lw = max(0.333, 0.25 + 0.60 * px), lash = smoothstep(1.0, 0.15, under) * smoothstep(-0.55, -0.10, under) * (0.30 + 0.70 * smoothstep(0.35, 0.75, e2aN2(vec2(e.x * 3.6, 2.0)))) * 0.85 * (1.0 - far) + min(1.0, 0.75 / lw) * exp(-under * under / (lw * lw));                   // root line of the lashes and the lashes themselves; from far one dark line, as wide as a pixel needs and as strong as 1.3 mm of lashes are
      vec3 skinL = lidS * mix(0.72, 1.10, smoothstep(0.0, 2.5, -under));
      diffuseColor.rgb = mix(mix(eyeC, skinL, lid), vec3(0.010, 0.007, 0.006), clamp(lash, 0.0, 0.92));
      float wet = (1.0 - lid) * (1.0 - clamp(lash, 0.0, 1.0)), dome = wet * (1.0 - smoothstep(0.95, 1.18, r));`);
    f = rep(f, '#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n      roughnessFactor = mix(0.62, roughnessFactor, wet);');
    f = rep(f, '#include <clearcoat_normal_fragment_begin>', `#include <clearcoat_normal_fragment_begin>
      { vec3 bulge = (vEx * t.x + vEy * t.y) / max(length(vEx), 1e-6); clearcoatNormal = normalize(clearcoatNormal + 0.115 * bulge * dome); }                              // the cornea is a second, smaller ball
      `);
    f = rep(f, '#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n      material.clearcoat *= wet * mix(0.30, 1.0, smoothstep(0.2, 2.2, under)) * (0.55 - 0.40 * far);');
    f = rep(f, '#include <opaque_fragment>', `{ vec3 lit = (reflectedLight.directDiffuse + reflectedLight.indirectDiffuse) / max(diffuseColor.rgb, vec3(0.05)), nE = normalize(normal + 0.115 * (vEx * t.x + vEy * t.y) / max(length(vEx), 1e-6) * dome);
        float c = dot(nE, normalize(normalize(vViewPosition) + normalize(vec3(-0.42, 0.40, 0.82)))); outgoingLight += lit * wet * ${EYE.glint ? '0.90 * (1.0 - 0.15 * far) * smoothstep(0.9870 - 0.0090 * far, 0.9945 - 0.0045 * far, c)' : '0.55 * (1.0 - 0.5 * far) * smoothstep(0.9915, 0.9962, c)'}; }                           // one soft window of light on the cornea, as bright as the light he stands in
      #include <opaque_fragment>`);
    sh.fragmentShader = f;
  });
};

// ---------------------------------------------------------------- the nose (V3, E06)
/** each character's own nose over the shared head: [width (share, + = wider), projection of the tip (mm), drop of the tip (mm)]. 0 0 0 = the head as built */
export type Nose = [number, number, number];
/** vertex shader of the skin, after the morphs: the nose of uNose, inside a ball of 3.4 cm round the middle of the nose, under the eyes and the glasses (bind metres) */
export const NOSE_GAIN = 1.8;
export const NOSE_VERT = /* glsl */ `
  #define NOSE_GAIN ${NOSE_GAIN.toFixed(3)}
  { vec3 b = vec3(abs(position.x), position.yz);
    float w = (1.0 - smoothstep(0.012, 0.034, distance(b, vec3(0.0, 1.928, 0.178)))) * smoothstep(0.135, 0.160, b.z) * smoothstep(1.962, 1.945, b.y), tip = w * smoothstep(0.160, 0.190, b.z);
    transformed.x *= 1.0 + NOSE_GAIN * uNose.x * w; transformed.z += 0.001 * NOSE_GAIN * uNose.y * tip; transformed.y -= 0.001 * NOSE_GAIN * uNose.z * tip; }`;

// ---------------------------------------------------------------- the inside of the mouth
/** V3: what shows between the lips. teeth 1 = upper teeth one by one (incisors, laterals, canines, premolars, with a dark seam between them and a
 *  scalloped, slightly grey edge), gum above them, a dim lower row set back and a dark tongue; 0 = V2.1 (a dark arch with one light band) */
export const MOUTH = {teeth: 1};
/** the seams between the upper teeth along the arch, metres from the middle (central incisor 8.5 mm, lateral 6.5, canine 7.5, premolars) */
const SEAMS = [0, 0.0085, 0.0150, 0.0222, 0.0290];
/** the heads are hollow: what shows between the lips when he breathes through the mouth is this small arch */
export const growMouth = (body: THREE.SkinnedMesh, morph: Record<string, number>) => {
  const g = body.geometry, P = g.attributes.position, UV = g.attributes.uv, MP = g.morphAttributes.position ?? [], D = body.morphTargetDictionary ?? {}, c = new THREE.Vector3(), bone = body.skeleton.bones.findIndex((b) => b.name === 'head');
  let k = 0, near = 1;
  for (let i = 0; i < P.count; i++) { const d = Math.hypot(UV.getX(i) - LIPS[0], UV.getY(i) - LIPS[1]); if (d < near) { near = d; k = i; } }
  c.fromBufferAttribute(P, k);
  for (const [n, w] of Object.entries(morph)) if (w && D[n] !== undefined) c.addScaledVector(new THREE.Vector3().fromBufferAttribute(MP[D[n]], k), w);
  const p: number[] = [], col: number[] = [], nor: number[] = [], idx: number[] = [], W = 0.0265;
  let N: number;
  if (!MOUTH.teeth) {
    const Y = [0.010, 0.0012, 0.0004, -0.014]; N = 9;
    for (let j = 0; j < Y.length; j++) for (let i = 0; i < N; i++) { const x = ((i / (N - 1)) * 2 - 1) * W, t = j < 2 ? 1 - 0.75 * Math.abs(x) / W : 0; p.push(c.x + x, c.y + Y[j], c.z - 0.0105 - 16 * x * x - (j === 3 ? 0.004 : 0)); nor.push(x * 30, 0, 1); col.push(0.02 + 0.30 * t, 0.007 + 0.28 * t, 0.006 + 0.235 * t); }
    for (let j = 0; j + 1 < Y.length; j++) for (let i = 0; i + 1 < N; i++) { const a = j * N + i; idx.push(a, a + N, a + 1, a + 1, a + N, a + N + 1); }
  } else {
    // columns: every seam twice (0.35 mm each side, dark), the middle of each tooth once (its lowest point)
    const xs: [number, number][] = [];                                       // [x, 1 = middle of a tooth, 0 = seam]
    for (let s = 0; s < SEAMS.length; s++) {
      if (s) { xs.push([SEAMS[s] - 0.00035, 0]); }
      xs.push([SEAMS[s] + (s ? 0.00035 : 0), 0]);
      if (s + 1 < SEAMS.length) xs.push([(SEAMS[s] + SEAMS[s + 1]) / 2, 1]);
    }
    xs.push([W, 0]);
    const cols = [...xs.slice(1).map(([x, m]) => [-x, m] as [number, number]).reverse(), ...xs];
    N = cols.length;
    // rows, top to bottom: gum, top of the teeth, body, edge (lower in the middle of a tooth), dark gap, lower teeth (set back), tongue
    type Row = {y: number; ym?: number; z: number; rgb: [number, number, number]; seam: number};
    const R: Row[] = [
      {y: 0.0110, z: -0.0030, rgb: [0.16, 0.045, 0.045], seam: 1},
      {y: 0.0050, z: 0, rgb: [0.40, 0.36, 0.29], seam: 0.30},
      {y: 0.0006, z: 0, rgb: [0.46, 0.44, 0.38], seam: 0.45},
      {y: -0.0002, ym: -0.0009, z: 0.0002, rgb: [0.30, 0.30, 0.29], seam: 0.25},
      {y: -0.0016, z: -0.0010, rgb: [0.012, 0.006, 0.005], seam: 1},
      {y: -0.0042, z: -0.0030, rgb: [0.17, 0.16, 0.14], seam: 0.40},
      {y: -0.0090, z: -0.0035, rgb: [0.10, 0.09, 0.08], seam: 0.6},
      {y: -0.0160, z: -0.0080, rgb: [0.035, 0.010, 0.010], seam: 1},
    ];
    for (const r of R) for (const [x, mid] of cols) {
      const ax = Math.abs(x), side = 1 - 0.70 * Math.min(1, ax / W) ** 1.3, seamD = mid ? 1 : r.seam;              // darker towards the corners: the cheeks shade them
      const y = mid && r.ym !== undefined ? r.ym : r.y;
      p.push(c.x + x, c.y + y, c.z - 0.0105 - 16 * x * x + r.z); nor.push(x * 30, 0, 1);
      col.push(r.rgb[0] * side * seamD, r.rgb[1] * side * seamD, r.rgb[2] * side * seamD);
    }
    for (let j = 0; j + 1 < R.length; j++) for (let i = 0; i + 1 < N; i++) { const a = j * N + i; idx.push(a, a + N, a + 1, a + 1, a + N, a + N + 1); }
  }
  const q = new THREE.BufferGeometry(), f = (a: number[], n: number) => new THREE.BufferAttribute(new Float32Array(a), n), n = p.length / 3;
  q.setAttribute('position', f(p, 3)); q.setAttribute('normal', f(nor, 3)); q.setAttribute('color', f(col, 3)); q.setAttribute('uv', f(new Array(n * 2).fill(0), 2));
  q.setAttribute('skinIndex', new THREE.BufferAttribute(new Uint16Array(new Array(n).fill([bone, 0, 0, 0]).flat()), 4)); q.setAttribute('skinWeight', f(new Array(n).fill([1, 0, 0, 0]).flat(), 4));
  q.setIndex(idx);
  const m = new THREE.SkinnedMesh(q, patch(new THREE.MeshPhysicalMaterial({vertexColors: true, roughness: MOUTH.teeth ? 0.32 : 0.45, specularIntensity: 0.3}), 'other|E2A_mouth'));
  m.name = 'E2A_Mouth'; m.material.name = 'E2A_mouth'; m.receiveShadow = true; m.frustumCulled = false;
  m.position.copy(body.position); m.quaternion.copy(body.quaternion); m.scale.copy(body.scale);
  m.bind(body.skeleton, body.bindMatrix);
  body.parent!.add(m);
};

// ---------------------------------------------------------------- where he looks
/** target in play metres (null = straight ahead), how far the lids are closed 0..1, how much they are narrowed (mm: concentration), breathing through the mouth 0..1, brows of concentration 0..1 */
export type FaceNow = {to: V3 | null; blink: number; narrow: number; breathe?: number; focus?: number};
export const RIM: V3 = [0, 1.575, 3.05];
const hash = (s: string) => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
/** the same number for the same seed and index, 0..1 */
const rnd = (seed: number, i: number) => { let x = (seed + Math.imul(i + 1, 0x9e3779b9)) >>> 0; x = Math.imul(x ^ (x >>> 15), 0x85ebca6b) >>> 0; x = Math.imul(x ^ (x >>> 13), 0xc2b2ae35) >>> 0; return ((x ^ (x >>> 16)) >>> 0) / 4294967296; };
type Marks = {/** the ball leaves the hands of this player: [second, player, next holder or null, flight] */ out: [number, string, string | null, string | null][]};
const marks = new WeakMap<Anim, Marks>();
const marksOf = (a: Anim): Marks => {
  let m = marks.get(a);
  if (!m) {
    m = {out: []};
    const h = a.ball.holder;
    for (let i = 0; i + 1 < h.length; i++) if (h[i][1] && h[i][1] !== h[i + 1][1]) {
      const t = h[i + 1][0] / a.fps, next = h.slice(i + 1).find((x) => x[1]);
      m.out.push([t, h[i][1]!, next ? next[1] : null, flightAt(a, Math.min(a.duration, t + 0.06))]);
    }
    marks.set(a, m);
  }
  return m;
};
const eyesOf = (a: Anim, id: string, t: number): V3 => { const h = hipsAt(a, id, t); return [h[0], h[1], h[2] + 0.62 * a.players[id].sc]; };
const near = (a: Anim, id: string, t: number, other: boolean) => {
  const me = hipsAt(a, id, t); let best: string | null = null, d = 1e9;
  for (const q of Object.keys(a.players)) if (q !== id && (a.players[q].team !== a.players[id].team) === other) { const h = hipsAt(a, q, t), e = Math.hypot(h[0] - me[0], h[1] - me[1]); if (e < d) { d = e; best = q; } }
  return {id: best, d};
};
const LEAD = 0.55;                                              // a player finds his target with the eyes this long before the ball leaves his hands
/** what he looks at in this moment, before the eyes have moved there */
const targetAt = (a: Anim, id: string, t: number): V3 | null => {
  if (!a.players[id]) return null;
  const holder = holderAt(a, t), flight = flightAt(a, t), ball = ballAt(a, t), seed = hash(id), k = Math.floor(t / 1.15 + rnd(seed, 7)), r = rnd(seed ^ 0x51ed, k), mine = a.players[id].team;
  if (ball[2] < -0.5) return null;                              // line-ups and portraits: no ball on the court
  const next = marksOf(a).out.find((m) => m[1] === id && m[0] > t && m[0] - t < LEAD);
  if (holder === id) {
    if (next) return next[2] && next[2] !== id && a.players[next[2]].team === mine ? eyesOf(a, next[2], Math.min(a.duration, next[0] + 0.25)) : RIM;       // the pass to where the mate will be, the shot to the rim
    const man = near(a, id, t, true), mate = Object.keys(a.players).filter((q) => q !== id && a.players[q].team === mine);
    if (man.id && man.d < 2.6 && r < (GAZE.spread ? GAZE.man : 0.45)) return eyesOf(a, man.id, t);          // V3: the man in front of him more often (a duel, the hook of a reel)
    return r < 0.75 || !mate.length ? [RIM[0], RIM[1], 2.4] : eyesOf(a, mate[k % mate.length], t);                                                            // head up: the rim, a mate; never the dribble
  }
  if (flight || !holder) {                                      // the ball is in the air
    if (!GAZE.spread) return ball;                              // V2.1: everybody follows it
    // V3: the ball is followed by whoever it concerns (passer, the man it goes to and their defenders, anyone near it); the others look where it will land
    // or keep their man: ten heads never turn as one
    const out = marksOf(a).out.filter((m) => m[0] <= t + 1e-3).pop(), to = out?.[2] ?? null, from = out?.[1] ?? null, me = hipsAt(a, id, t);
    if (!to || id === to || id === from || Math.hypot(ball[0] - me[0], ball[1] - me[1]) < GAZE.near || (to && near(a, id, t, true).id === to) || (from && near(a, id, t, true).id === from)) return ball;
    const man = near(a, id, t, true);
    if (a.players[id].team !== a.players[to].team) return man.id && r < 0.6 ? eyesOf(a, man.id, t) : r < 0.8 ? eyesOf(a, to, t) : ball;          // a defender far away: his man, or where it goes
    return r < 0.35 ? eyesOf(a, to, t) : r < 0.6 ? ball : man.id && r < 0.8 ? eyesOf(a, man.id, t) : [RIM[0], RIM[1], 2.6];                      // a mate far away: rarely all on the ball
  }
  const sp = GAZE.spread;
  if (a.players[holder].team !== mine) {                        // defence: my man and the ball in turn, the man on the ball watches the ball handler
    const man = near(a, id, t, true);
    if (man.id === holder) return r < 0.7 ? [ball[0], ball[1], Math.max(ball[2], 0.75)] : eyesOf(a, holder, t);
    return man.id && r < 0.42 + 0.13 * sp ? eyesOf(a, man.id, t) : [ball[0], ball[1], Math.max(ball[2], 0.9)];
  }
  const man = near(a, id, t, true);
  return r < 0.68 - 0.16 * sp ? eyesOf(a, holder, t) : r < 0.86 - 0.06 * sp && man.id ? eyesOf(a, man.id, t) : [RIM[0], RIM[1], 2.6];
};
/** V3 gaze (owner, section 13: "avoid that all look in the same direction at the same time"). spread 0 = V2.1; lag = the slowest reaction of a player to the ball (s),
 *  each player has his own between 0.25 and 1 of it; near = within this distance of the ball in flight everybody follows it (m) */
export const GAZE = {spread: 1, lag: 0.24, near: 4.5, /** share of the time a ball handler with a man within 2.6 m looks at him (V2.1 0.45) */ man: 0.6};
/** this player's own reaction time: his eyes reach a new target late by this much */
const lagOf = (id: string) => (GAZE.spread ? GAZE.lag * (0.25 + 0.75 * rnd(hash(id) ^ 0x7a11, 11)) : 0);
const blinkAt = (a: Anim, id: string, t: number) => {
  const seed = hash(`${id}|${a.play}`), out = marksOf(a).out.filter((m) => m[1] === id || m[2] === id).map((m) => m[0]);
  let b = -2.2 + 3.4 * rnd(seed, 0), i = 1, v = 0;
  while (b < t + 0.3) {
    let c = b;
    for (const o of out) if (c > o - 0.45 && c < o + 0.30) c = o + 0.34;                            // never while he passes, shoots or catches
    const u = t - c;                                            // shut in 45 ms, open again in 95 ms
    if (u > -0.05 && u < 0.11) v = Math.max(v, u < 0 ? 1 + u / 0.05 : u < 0.015 ? 1 : 1 - (u - 0.015) / 0.095);
    b += 2.5 + 3.5 * rnd(seed, i++);
  }
  return v * v * (3 - 2 * v);
};
/** the face of one player at a play second */
export const faceAt = (a: Anim, id: string, t: number): FaceNow => {
  const s: V3 = [0, 0, 0]; let n = 0;
  const lag0 = holderAt(a, t) === id ? 0 : lagOf(id), lag = flightAt(a, t) || flightAt(a, Math.max(0, t - lag0)) ? 0 : lag0;      // a ball in the air is tracked at once; the lag is in picking up a new man or a catch
  for (let i = 0; i < 5; i++) { const q = targetAt(a, id, Math.max(0, t - lag - i * 0.016)); if (q) { s[0] += q[0]; s[1] += q[1]; s[2] += q[2]; n++; } }                                          // a jump of the eyes takes about 60 ms
  const h = holderAt(a, t), busy = h === id || (!!h && near(a, id, t, true).id === h && a.players[h].team !== a.players[id].team);
  if (!n) return {to: null, blink: blinkAt(a, id, t), narrow: 0.15, breathe: 0, focus: 0};
  // work of the last 1.6 s (path of the hips) opens the mouth, one breath takes 1.5 s; the brows come together when he has something to do. Small on purpose: no theatre
  let way = 0;
  for (let i = 0; i < 4; i++) { const p = hipsAt(a, id, Math.max(0, t - i * 0.4)), q = hipsAt(a, id, Math.max(0, t - (i + 1) * 0.4)); way += Math.hypot(p[0] - q[0], p[1] - q[1]); }
  const work = Math.min(1, Math.max(0, (way / 1.6 - 0.8) / 3.0)), act = marksOf(a).out.reduce((m, o) => (o[1] === id || o[2] === id ? Math.max(m, 1 - Math.abs(t - o[0]) / 0.6) : m), 0);
  return {to: [s[0] / n, s[1] / n, s[2] / n], blink: blinkAt(a, id, t), narrow: busy ? 0.55 : 0.15,
    breathe: 0.10 + 0.55 * work * (0.65 + 0.35 * Math.sin((2 * Math.PI * t) / 1.5 + 6.28 * rnd(hash(id), 3))), focus: Math.min(1, 0.20 + (busy ? 0.45 : 0) + 0.35 * Math.max(0, act))};
};

const M = new THREE.Matrix4(), X = new THREE.Vector3(), D = new THREE.Vector3();
/** turns the eyes of a posed athlete to the target: at most 25 degrees from the way the head points, the lids follow a look down */
export const lookAt = (U: EyeU, head: THREE.Bone, inverse: THREE.Matrix4, f: FaceNow | null) => {
  const G = U.uGaze.value, L = U.uLid.value;
  let pitch = 0;
  if (f?.to) {
    M.multiplyMatrices(head.matrixWorld, inverse).invert();
    X.set(...P3(f.to)).applyMatrix4(M);
    for (const [j, sd] of [[0, 1], [2, -1]] as const) {
      D.set(X.x - sd * U.uEyeC.value.x, X.y - U.uEyeC.value.y, X.z - U.uEyeC.value.z);
      let yaw = Math.atan2(D.x, Math.max(D.z, 0.02)), pit = Math.atan2(D.y, Math.hypot(D.x, D.z));
      const lim = 0.436, k = Math.hypot(yaw, pit), s = k > 1e-4 ? (lim * Math.tanh(k / lim)) / k : 1;      // soft stop
      yaw *= s; pit *= s;
      G.setComponent(j, 8.6 * Math.sin(yaw)); G.setComponent(j + 1, REST + 7.2 * Math.sin(pit));
      pitch += pit / 2;
    }
  } else G.set(0, REST, 0, REST);
  L.z = f?.blink ?? 0;
  L.w = (f?.narrow ?? 0.15) + (pitch < 0 ? -5.2 * Math.sin(pitch) : -2.4 * Math.sin(pitch));
};
