// E2A Graphics Engine V2.1: cloth that was simulated offline (tools/gev2/motion/cloth.py, key `drape` of a player, CONTRACTS.md 1c). Each leg of the
// shorts is a tube: 14 vectors per leg say how far the cloth is from where the skeleton alone would put it (a cosine series round the leg times two
// profiles down to the hem). The vertex shader adds them, keeps the cloth out of the thigh, lets it fold where it is loose and turns the normal.
import * as THREE from 'three';

export const TERMS = 14;
/** above this v of the pattern nothing moves; metres round the leg and down the pattern (rest body) */
const V0 = 0.36, ROUND = 0.74, DOWN = 0.60;
export type Drape = {step: number; limit: number; legs: Int8Array};
export const drapeOf = (d?: {step: number; limit: number; terms: number; legs: string}): Drape | undefined => {
  if (!d || d.terms !== TERMS) return undefined;
  const b = atob(d.legs), a = new Int8Array(b.length);
  for (let i = 0; i < b.length; i++) a[i] = (b.charCodeAt(i) << 24) >> 24;
  return {step: d.step, limit: d.limit, legs: a};
};
/** append 2 legs x TERMS x 3 numbers (metres of the rest body, play axes) at frame f (fractions allowed) */
export const drapeAt = (d: Drape, f: number, out: number[]) => {
  const N = 2 * TERMS * 3, n = d.legs.length / N, g = Math.max(0, Math.min(n - 1, f / d.step)), i = Math.min(Math.floor(g), Math.max(0, n - 2)), u = g - i, k = d.limit / 127, b = Math.min(i + 1, n - 1);
  for (let j = 0; j < N; j++) out.push((d.legs[i * N + j] * (1 - u) + d.legs[b * N + j] * u) * k);
};

export type TubeU = {uDrape: {value: THREE.Vector3[]}; uAxis: {value: THREE.Vector3[]}; uRoot: {value: THREE.Vector3[]}; uDrapeOn: {value: number}};
export const tubeU = (): TubeU => ({uDrape: {value: Array.from({length: 2 * TERMS}, () => new THREE.Vector3())}, uAxis: {value: [new THREE.Vector3(0, -1, 0), new THREE.Vector3(0, -1, 0)]}, uRoot: {value: [new THREE.Vector3(), new THREE.Vector3()]}, uDrapeOn: {value: 0}});
const va = new THREE.Vector3(), vb = new THREE.Vector3();
/** cloth = Pose2.cloth, the series starts at o; bones: thigh and shin of the posed athlete; sc: his scale */
export const setTubes = (u: TubeU, cloth: number[], o: number, bones: [THREE.Object3D, THREE.Object3D][], sc: number) => {
  u.uDrapeOn.value = cloth.length > o ? 1 : 0;
  if (!u.uDrapeOn.value) return;
  for (let k = 0; k < 2 * TERMS; k++) u.uDrape.value[k].set(cloth[o + 3 * k], cloth[o + 3 * k + 2], -cloth[o + 3 * k + 1]);
  bones.forEach(([a, b], i) => { u.uAxis.value[i].copy(vb.setFromMatrixPosition(b.matrixWorld)).sub(va.setFromMatrixPosition(a.matrixWorld)).normalize(); u.uRoot.value[i].copy(va).divideScalar(sc); });
};

/** attribute aTube = (x round the leg, v down the pattern, leg 0 = left / 1 = right). The trims have other uvs: they take the place of the cloth under them */
export const tubeAttr = (shorts: THREE.BufferGeometry, g: THREE.BufferGeometry) => {
  if (g.getAttribute('aTube')) return;
  const P = shorts.attributes.position, U = shorts.attributes.uv, n = P.count, D = g.attributes.position, out = new Float32Array(D.count * 3);
  const X = new Float32Array(n), S = new Uint8Array(n);
  for (let i = 0; i < n; i++) {
    const u = U.getX(i), left = Math.min(Math.abs(u - 0.25), Math.abs(u - 0.75)) < 1e-4 ? P.getX(i) >= 0 : u > 0.25 && u < 0.75;      // both halves have the seam lines
    S[i] = left ? 0 : 1;
    X[i] = left ? (u - 0.25) / 0.5 : u < 0.2501 ? (0.25 - u) / 0.5 : (1.25 - u) / 0.5;
  }
  for (let i = 0; i < D.count; i++) {
    if (g === shorts) { out.set([X[i], U.getY(i), S[i]], i * 3); continue; }
    const x = D.getX(i), y = D.getY(i), z = D.getZ(i), side = x >= 0 ? 0 : 1, best = [9, 9, 9], at = [0, 0, 0];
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
  uniform vec3 uDrape[${2 * TERMS}]; uniform vec3 uAxis[2]; uniform vec3 uRoot[2]; uniform float uDrapeOn; attribute vec3 aTube;
  vec3 e2aSeries(float x, float s, int o) {
    float a = 6.2831853 * x, p = s * s, q = 6.75 * p * (1.0 - s), c1 = cos(a), s1 = sin(a), c2 = c1 * c1 - s1 * s1, s2 = 2.0 * c1 * s1, c3 = c2 * c1 - s2 * s1, s3 = s2 * c1 + c2 * s1;
    return p * (uDrape[o] + uDrape[o + 1] * c1 + uDrape[o + 2] * s1 + uDrape[o + 3] * c2 + uDrape[o + 4] * s2 + uDrape[o + 5] * c3 + uDrape[o + 6] * s3)
      + q * (uDrape[o + 7] + uDrape[o + 8] * c1 + uDrape[o + 9] * s1 + uDrape[o + 10] * c2 + uDrape[o + 11] * s2 + uDrape[o + 12] * c3 + uDrape[o + 13] * s3);
  }
  vec3 e2aTube(float x, float v, float ease, vec3 n, vec3 down, int o) {
    float s = clamp((v - ${V0.toFixed(2)}) / ${(1 - V0).toFixed(2)}, 0.0, 1.0);
    vec3 d = e2aSeries(x, s, o);
    float dn = dot(d, n), up = -dot(d, down);                                                  // away from the leg; how far the cloth has slid up
    float side = max(0.0, dot(d, d) - dn * dn - up * up), a = 6.2831853 * x, f = float(o) * 0.13;
    float buckle = clamp(0.16 * up, 0.0, 0.0075) * sin(6.2831853 * (2.6 * s + 0.30 * sin(2.0 * a + f)) + 3.0 * f) * s;      // cloth that slides up lies in rings
    float loose = min(0.0080, 0.22 * max(0.0, dn)) * sin(4.0 * a + 1.1 + f + 1.6 * s) * s;                              // cloth that stands off hangs in folds
    d += n * (buckle + loose);
    dn += buckle + loose;
    return d + n * max(0.0, -dn - max(0.0, 0.70 * ease - 0.006) - side / 0.60);                     // never into the thigh
  }`;
/** after skinning_vertex, instead of the hem spring; needs objectNormal. o_ = the way out of the leg */
export const TUBE_VERT = (normals: boolean) => /* glsl */ `
  if (uDrapeOn > 0.5 && aTube.y > ${V0.toFixed(2)}) {
    int o = aTube.z > 0.5 ? ${TERMS} : 0; int l_ = aTube.z > 0.5 ? 1 : 0; vec3 n = normalize(objectNormal), down = uAxis[l_], o_ = transformed - uRoot[l_];
    o_ = normalize(o_ - down * dot(o_, down)); vec3 d = e2aTube(aTube.x, aTube.y, _e2a_ease, o_, down, o);
    transformed += d;
    ${normals ? `vec3 t2 = normalize(down - n * dot(down, n)), t1 = cross(n, t2) * (aTube.z > 0.5 ? -1.0 : 1.0);
    vec3 dx = (e2aTube(aTube.x + 0.012, aTube.y, _e2a_ease, o_, down, o) - d) / ${(0.012 * ROUND).toFixed(6)}, dy = (e2aTube(aTube.x, aTube.y - 0.02, _e2a_ease, o_, down, o) - d) / ${(-0.02 * DOWN).toFixed(6)};
    vec3 m = cross(t2 + dy, t1 + dx) * (aTube.z > 0.5 ? -1.0 : 1.0);
    vNormal = normalize(normalMatrix * mix(n, normalize(m), 0.92));` : ''}
  }`;
/** the shadow of the moved cloth (without it the cloth would lie in the shadow of where it was) */
export const tubeDepth = (cloth: TubeU) => {
  const m = new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide});
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, cloth);
    const v = sh.vertexShader.replace('#ifdef USE_DISPLACEMENTMAP', '#if 1');
    if (v === sh.vertexShader || !v.includes('#include <skinning_vertex>')) throw new Error('gev2: depth shader changed');
    sh.vertexShader = 'attribute float _e2a_ease;\n' + TUBE_DECL + v.replace('#include <skinning_vertex>', `#include <skinning_vertex>${TUBE_VERT(false)}`);
  };
  m.customProgramCacheKey = () => 'gev2|tubeDepth';
  return m;
};
