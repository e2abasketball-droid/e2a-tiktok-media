// E2A Graphics Engine V2.1: cloth that was simulated offline (tools/gev2/motion/cloth.py, key `drape` of a player, CONTRACTS.md 1d). Each leg of the
// shorts and the free part of the jersey is a tube: 14 vectors per tube say how far the cloth is from where the skeleton alone would put it (a cosine series round the tube times two
// profiles down the tube). The vertex shader adds them, keeps the cloth out of the thigh, lets it fold where it is loose and turns the normal.
import * as THREE from 'three';

export const TERMS = 14;
/** above this v of the pattern nothing moves; metres round the leg and down the pattern (rest body) */
const V0 = 0.36, ROUND = 0.74, DOWN = 0.60;
/** the same for the trunk (v of the jersey) */
const T0 = 0.47, T1 = 0.92, TROUND = 1.05, TDOWN = 0.74, TUBES = 3;
export type Drape = {step: number; limit: number; legs: Int8Array};
export const drapeOf = (d?: {step: number; limit: number; terms: number; tubes: string}): Drape | undefined => {
  if (!d || d.terms !== TERMS) return undefined;
  const b = atob(d.tubes), a = new Int8Array(b.length);
  for (let i = 0; i < b.length; i++) a[i] = (b.charCodeAt(i) << 24) >> 24;
  return {step: d.step, limit: d.limit, legs: a};
};
/** append left leg, right leg, trunk x TERMS x 3 numbers (metres of the rest body, play axes) at frame f (fractions allowed) */
export const drapeAt = (d: Drape, f: number, out: number[]) => {
  const N = TUBES * TERMS * 3, n = d.legs.length / N, g = Math.max(0, Math.min(n - 1, f / d.step)), i = Math.min(Math.floor(g), Math.max(0, n - 2)), u = g - i, k = d.limit / 127, b = Math.min(i + 1, n - 1);
  for (let j = 0; j < N; j++) out.push((d.legs[i * N + j] * (1 - u) + d.legs[b * N + j] * u) * k);
};

export type TubeU = {uDrape: {value: THREE.Vector3[]}; uAxis: {value: THREE.Vector3[]}; uRoot: {value: THREE.Vector3[]}; /** shoulders against hips, radians */ uTurn: {value: number}; /** how far the left and the right thigh are raised, 0..1 (correctives hip.L, hip.R) */ uFlex: {value: THREE.Vector2}; uDrapeOn: {value: number}; /** V3: depth of the pose folds (1 = V2.1) and shade in their valleys (0 = V2.1), from the kit (kits.ts fold) */ uFoldK: {value: number}; uCrease: {value: number}; /** V3 (wrinkles.ts): left arm up, right arm up, trunk bent forward, all 0..1 */ uPull: {value: THREE.Vector4}};
export const tubeU = (): TubeU => ({uDrape: {value: Array.from({length: TUBES * TERMS}, () => new THREE.Vector3())}, uAxis: {value: Array.from({length: TUBES}, () => new THREE.Vector3(0, -1, 0))}, uRoot: {value: Array.from({length: TUBES}, () => new THREE.Vector3())}, uTurn: {value: 0}, uFlex: {value: new THREE.Vector2()}, uDrapeOn: {value: 0}, uFoldK: {value: 1}, uCrease: {value: 0}, uPull: {value: new THREE.Vector4()}});
/** kit fold (kits.ts): 1 or none = V2.1; 2 = folds twice as deep and their valleys shaded (white cloth: shade only inside the folds, the open cloth keeps its colour) */
export const tubeKit = (u: TubeU, fold = 1) => { u.uFoldK.value = fold; u.uCrease.value = Math.min(0.6, 0.42 * (fold - 1)); };
const va = new THREE.Vector3(), vb = new THREE.Vector3();
/** cloth = Pose2.cloth, the series starts at o; bones: thigh and shin (left, right), chest and hips of the posed athlete; sc: his scale; turn: rotation of hips and chest against the rest pose */
export const setTubes = (u: TubeU, cloth: number[], o: number, bones: [THREE.Object3D, THREE.Object3D][], sc: number, turn: [THREE.Quaternion, THREE.Quaternion]) => {
  u.uDrapeOn.value = cloth.length > o ? 1 : 0;
  if (!u.uDrapeOn.value) return;
  va.set(0, 0, 1).applyQuaternion(turn[0]); vb.set(0, 0, 1).applyQuaternion(turn[1]);
  u.uTurn.value = Math.atan2(va.z * vb.x - va.x * vb.z, va.x * vb.x + va.z * vb.z);
  for (let k = 0; k < TUBES * TERMS; k++) u.uDrape.value[k].set(cloth[o + 3 * k], cloth[o + 3 * k + 2], -cloth[o + 3 * k + 1]);
  bones.forEach(([a, b], i) => { u.uAxis.value[i].copy(vb.setFromMatrixPosition(b.matrixWorld)).sub(va.setFromMatrixPosition(a.matrixWorld)).normalize(); u.uRoot.value[i].copy(va).divideScalar(sc); });
};

/** attribute aTube = (x round the tube, v down the pattern, 0 = left leg / 1 = right leg / 2 = trunk). The trims have other uvs: they take the place of the cloth under them */
export const tubeAttr = (shorts: THREE.BufferGeometry, g: THREE.BufferGeometry, trunk = false) => {
  if (g.getAttribute('aTube')) return;
  const P = shorts.attributes.position, U = shorts.attributes.uv, n = P.count, D = g.attributes.position, out = new Float32Array(D.count * 3);
  const X = new Float32Array(n), S = new Uint8Array(n);
  for (let i = 0; i < n; i++) {
    if (trunk) { S[i] = 2; X[i] = U.getX(i); continue; }
    const u = U.getX(i), left = Math.min(Math.abs(u - 0.25), Math.abs(u - 0.75)) < 1e-4 ? P.getX(i) >= 0 : u > 0.25 && u < 0.75;      // both halves have the seam lines
    S[i] = left ? 0 : 1;
    X[i] = left ? (u - 0.25) / 0.5 : u < 0.2501 ? (0.25 - u) / 0.5 : (1.25 - u) / 0.5;
  }
  for (let i = 0; i < D.count; i++) {
    if (g === shorts) { out.set([X[i], U.getY(i), S[i]], i * 3); continue; }
    const x = D.getX(i), y = D.getY(i), z = D.getZ(i), side = trunk ? 2 : x >= 0 ? 0 : 1, best = [9, 9, 9], at = [0, 0, 0];
    for (let j = 0; j < n; j++) {
      if (S[j] !== side) continue;
      const d = (P.getX(j) - x) ** 2 + (P.getY(j) - y) ** 2 + (P.getZ(j) - z) ** 2;
      for (let k = 0; k < 3; k++) if (d < best[k]) { best.splice(k, 0, d); at.splice(k, 0, j); best.pop(); at.pop(); break; }
    }
    let c = 0, s = 0, v = 0, w = 0;
    for (let k = 0; k < 3; k++) { const q = 1 / (best[k] + 1e-7), a = X[at[k]] * 2 * Math.PI; c += q * Math.cos(a); s += q * Math.sin(a); v += q * U.getY(at[k]); w += q; }
    out.set([(Math.atan2(s, c) / (2 * Math.PI) + 1) % 1, v / w, side], i * 3);
  }
  g.setAttribute('aTube', new THREE.BufferAttribute(out, 3));
};

export const TUBE_DECL = /* glsl */ `
  uniform vec3 uDrape[${TUBES * TERMS}]; uniform vec3 uAxis[${TUBES}]; uniform vec3 uRoot[${TUBES}]; uniform float uDrapeOn; uniform float uTurn; uniform float uFoldK; attribute vec3 aTube;
  varying float vE2aCrease; float e2aCr = 0.0;
  vec3 e2aSeries(float x, float p, float q, int o) {
    float a = 6.2831853 * x, c1 = cos(a), s1 = sin(a), c2 = c1 * c1 - s1 * s1, s2 = 2.0 * c1 * s1, c3 = c2 * c1 - s2 * s1, s3 = s2 * c1 + c2 * s1;
    return p * (uDrape[o] + uDrape[o + 1] * c1 + uDrape[o + 2] * s1 + uDrape[o + 3] * c2 + uDrape[o + 4] * s2 + uDrape[o + 5] * c3 + uDrape[o + 6] * s3)
      + q * (uDrape[o + 7] + uDrape[o + 8] * c1 + uDrape[o + 9] * s1 + uDrape[o + 10] * c2 + uDrape[o + 11] * s2 + uDrape[o + 12] * c3 + uDrape[o + 13] * s3);
  }
  vec3 e2aTube(float x, float v, float ease, vec3 n, vec3 down, int o) {
    float s = clamp((v - ${V0.toFixed(2)}) / ${(1 - V0).toFixed(2)}, 0.0, 1.0);
    vec3 d = e2aSeries(x, s * s, 6.75 * s * s * (1.0 - s), o);
    float dn = dot(d, n), up = -dot(d, down);                                                  // away from the leg; how far the cloth has slid up
    float side = max(0.0, dot(d, d) - dn * dn - up * up), a = 6.2831853 * x, f = float(o) * 0.13;
    float buckle = uFoldK * clamp(0.16 * up, 0.0, 0.0075) * sin(6.2831853 * (2.6 * s + 0.30 * sin(2.0 * a + f)) + 3.0 * f) * s;      // cloth that slides up lies in rings
    float loose = uFoldK * min(0.0080, 0.22 * max(0.0, dn)) * sin(4.0 * a + 1.1 + f + 1.6 * s) * s;                              // cloth that stands off hangs in folds
    e2aCr = clamp(-(buckle + loose) / (0.0075 * uFoldK), 0.0, 1.0);                                                    // V3: how deep in a valley (shade)
    d += n * (buckle + loose);
    dn += buckle + loose;
    return d + n * max(0.0, -dn - max(0.0, 0.70 * ease - 0.006) - side / 0.60);                     // never into the thigh
  }`;
/** the jersey: fast at the arm holes and at the elastic; when the shoulders turn against the hips the cloth pulls diagonal folds */
export const TRUNK_DECL = TUBE_DECL + /* glsl */ `
  vec3 e2aTrunk(float x, float v, float ease, vec3 n, int o) {
    float s = clamp((v - ${T0.toFixed(2)}) / ${(T1 - T0).toFixed(2)}, 0.0, 1.0), w = sin(3.14159265 * s); w *= w;
    vec3 d = e2aSeries(x, w, 1.5 * w * cos(3.14159265 * s), o);
    float fold = uFoldK * clamp(0.020 * uTurn, -0.0075, 0.0075) * sin(6.2831853 * (5.0 * x + sign(uTurn) * 1.4 * s)) * w;
    float up = -dot(d, uAxis[2]), ring = (uFoldK - 1.0) * clamp(0.16 * up, 0.0, 0.0075) * sin(6.2831853 * (3.2 * s + 0.25 * sin(2.0 * 6.2831853 * x))) * w;   // V3: a jersey pulled up lies in rings (0 at uFoldK 1)
    fold += ring;
    e2aCr = clamp(-fold / (0.0075 * uFoldK), 0.0, 1.0);
    float dn = dot(d, n) + fold;
    return d + n * (fold + max(0.0, -dn - max(0.0, 0.70 * ease - 0.006)));
  }`;
/** after skinning_vertex, instead of the hem spring; needs objectNormal. o_ = the way out of the leg */
export const TUBE_VERT = (normals: boolean, trunk = false) => {
  const f = (x: string, v: string) => (trunk ? `e2aTrunk(${x}, ${v}, _e2a_ease, o_, o)` : `e2aTube(${x}, ${v}, _e2a_ease, o_, down, o)`), [round, len] = trunk ? [TROUND, TDOWN] : [ROUND, DOWN];
  return /* glsl */ `${normals ? '\n  vE2aCrease = 0.0;' : ''}
  if (uDrapeOn > 0.5 && aTube.y > ${(trunk ? T0 : V0).toFixed(2)}${trunk ? ` && aTube.y < ${T1.toFixed(2)}` : ''}) {
    int l_ = ${trunk ? '2' : 'aTube.z > 0.5 ? 1 : 0'}, o = l_ * ${TERMS}; vec3 n = normalize(objectNormal), down = uAxis[l_], o_ = transformed - uRoot[l_];
    o_ = normalize(o_ - down * dot(o_, down)); vec3 d = ${f('aTube.x', 'aTube.y')};
    transformed += d;
    ${normals ? 'vE2aCrease = e2aCr;' : ''}
    ${normals ? `float hand = l_ == 0 ? 1.0 : -1.0; vec3 t2 = normalize(down - n * dot(down, n)), t1 = cross(n, t2) * hand;
    vec3 dx = (${f('aTube.x + 0.012', 'aTube.y')} - d) / ${(0.012 * round).toFixed(6)}, dy = (${f('aTube.x', 'aTube.y - 0.02')} - d) / ${(-0.02 * len).toFixed(6)};
    vNormal = normalize(normalMatrix * mix(n, normalize(cross(t2 + dy, t1 + dx) * hand), 0.92));` : ''}
  }`;
};
/** the shadow of the moved cloth (without it the cloth would lie in the shadow of where it was) */
export const tubeDepth = (cloth: TubeU, trunk = false) => {
  const m = new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide});
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, cloth);
    const v = sh.vertexShader.replace('#ifdef USE_DISPLACEMENTMAP', '#if 1');
    // the declarations end with a new line: three.js resolves an #include only at the start of a line
    if (v === sh.vertexShader || !v.includes('#include <skinning_vertex>')) throw new Error('gev2: depth shader changed');
    sh.vertexShader = 'attribute float _e2a_ease;\n' + (trunk ? TRUNK_DECL : TUBE_DECL) + '\n' + v.replace('#include <skinning_vertex>', `#include <skinning_vertex>${TUBE_VERT(false, trunk)}`);
  };
  m.customProgramCacheKey = () => `gev2|tubeDepth|${trunk ? 1 : 0}`;
  return m;
};

/** V3: shade in the valleys of the pose folds (fabric fragment, after map_fragment); uCrease 0 = V2.1 */
export const CREASE_DECL = 'uniform float uCrease; varying float vE2aCrease;\n';
export const CREASE_FRAG = /* glsl */ `
  diffuseColor.rgb *= 1.0 - uCrease * smoothstep(0.0, 1.0, vE2aCrease);`;

/** creases in the groin when the thigh is raised (a stance, a drive, a jump): two or three narrow lines from the crotch to the hip bone, in the normal only and
 *  only from close. h = height (m) at this pixel; the pattern of the shorts is 1.42 x 0.597 m */
export const GROIN = /* glsl */ `
      { float u_ = vMapUv.x, right_ = step(0.75, u_) + step(u_, 0.25), x_ = right_ > 0.5 ? (u_ <= 0.25 ? 0.25 - u_ : 1.25 - u_) : u_ - 0.25, flex_ = right_ > 0.5 ? uFlex.y : uFlex.x;
        float px_ = length(dFdx(vViewPosition)) + length(dFdy(vViewPosition)), k_ = flex_ * (1.0 - smoothstep(0.0025, 0.0075, px_));
        if (k_ > 0.01) {
          vec2 q_ = vec2(x_ * 1.42, 0.251 - vMapUv.y * 0.597), a_ = vec2(0.794, 0.608);              // from the crotch outwards and up
          float l_ = dot(q_, a_), d_ = q_.y * a_.x - q_.x * a_.y + 0.010 * (e2aN2(vec2(l_ * 14.0, right_ * 7.0)) - 0.5) + 0.05 * l_;
          float h_ = cos(d_ * 215.0) * exp(-d_ * d_ * 620.0) * smoothstep(0.015, 0.07, l_) * (1.0 - smoothstep(0.17, 0.30, l_));
          normal = e2aHeight(normal, -vViewPosition, 0.0021 * h_ * k_); diffuseColor.rgb *= 1.0 - 0.10 * k_ * max(0.0, -h_);
        } }`;
