// E2A Graphics Engine V2.1: hair, beard and brows as thin shells over the athlete's own skin (the classic "fur shells" of games, with strands, coils, curls,
// combed hair and braids computed in the shader). Nothing is modelled and nothing new is downloaded: the shape of the head, its UVs and its skinning come from
// E2A_Body, where hair may grow comes from tex/layers_buzz.png (red = scalp, green = beard, blue = brows; 1 pixel is about 1 mm).
// Every fragment throws itself away before any light is computed, the outer shells are drawn first, and the number of shells follows the size of the head on the
// screen: from the tactical camera a head costs two to four shells. Pure function of the frame: no state, no random without a seed.
import * as THREE from 'three';
import {staticFile} from 'remotion';
import {NOISE, patch, rep} from './shader';
import type {Shader} from './shader';

/** how the hair grows: coil = tight afro coils; curl = open curls in winding locks; wave = straight or wavy hair that lies along the head; stub = clippers; row = braids from the forehead to the nape */
type Field = 'coil' | 'curl' | 'wave' | 'stub' | 'row';
/** metres of the 2.10 m rig. top / side = length on the crown and round the ears; fade = where one becomes the other (metres below the crown); rise = distance from the hairline until the hair has its length;
 *  thin = share of the hairs that is left at the very bottom of a fade; layers = shells when the head fills the picture */
export type CutLook = {field: Field; top: number; side: number; fade: [number, number]; rise: number; thin: number; layers: number; size?: number; /** flat top: height over the crown and half width */ box?: [number, number]; /** the volume mesh of the GLB stays (knot of the bun, twists) */ mesh?: boolean};
export const CUTS = {
  afro: {field: 'coil', top: 0.044, side: 0.026, fade: [0.070, 0.150], rise: 0.024, thin: 0.6, layers: 22, size: 1},
  curls: {field: 'curl', top: 0.026, side: 0.0035, fade: [0.058, 0.120], rise: 0.013, thin: 0.42, layers: 18, size: 1},
  crop: {field: 'wave', top: 0.017, side: 0.0040, fade: [0.052, 0.108], rise: 0.012, thin: 0.45, layers: 14, size: 1},
  buzz: {field: 'stub', top: 0.0042, side: 0.0026, fade: [0.050, 0.120], rise: 0.006, thin: 0.55, layers: 6},
  fade: {field: 'coil', top: 0.0085, side: 0.0014, fade: [0.050, 0.108], rise: 0.009, thin: 0.18, layers: 9, size: 1.7},
  cornrows: {field: 'row', top: 0.0095, side: 0.0060, fade: [0.060, 0.130], rise: 0.008, thin: 0.7, layers: 10},
  bun: {field: 'wave', top: 0.0085, side: 0.0060, fade: [0.050, 0.120], rise: 0.010, thin: 0.6, layers: 9, size: 0.8, mesh: true},
  twists: {field: 'coil', top: 0.0060, side: 0.0014, fade: [0.050, 0.108], rise: 0.008, thin: 0.18, layers: 7, size: 1.8, mesh: true},
  hightop: {field: 'coil', top: 0.070, side: 0.0012, fade: [0.040, 0.084], rise: 0.012, thin: 0.15, layers: 26, size: 1.1, box: [0.040, 0.084]},
  shaved: null,
} satisfies Record<string, CutLook | null>;
export type CutName = keyof typeof CUTS;
/** length in metres and share of hairs; shape = which part of the full beard is left */
export const BEARDS = {
  none: null,
  stubble: {len: 0.0012, k: 0.40, shape: 0}, short: {len: 0.0030, k: 0.72, shape: 0}, full: {len: 0.0062, k: 0.84, shape: 0},
  goatee: {len: 0.0034, k: 0.72, shape: 1}, chinstrap: {len: 0.0026, k: 0.70, shape: 2}, moustache: {len: 0.0028, k: 0.74, shape: 3},
} satisfies Record<string, {len: number; k: number; shape: number} | null>;
export type BeardName = keyof typeof BEARDS;
const BROW = 0.0012;
/** how much of the skin is in the colour of short hair: beard and brows, hair laid on the skin. Black hair 3 mm long over brown skin is never as black as a head full of it */
const LIFT = {beard: 0.21, under: 0.06, hair: 0.030};
/** V3: a closed black beard over deep skin went to one black mass in the shade (E06). How deep the skin under a beard is: 0 for tones 1 to 3, 1 for tone 6 (sRGB luminance of the mean skin colour) */
export const beardDark = (skin?: string) => { if (!skin) return 0; const c = new THREE.Color(skin).convertLinearToSRGB(), l = 0.30 * c.r + 0.59 * c.g + 0.11 * c.b; return Math.min(1, Math.max(0, (0.48 - l) / 0.20)); };
/** what a dark beard gets at dk = 1: more of the skin through it, lighter roots and less occlusion (the light reaches into 3 to 6 mm of hair), a fibre sheen */
export const BEARD_DARK = {lift: 0.20, root: 0.85, deep: 0.85, spec: 0.45, rough: 0.30};
/** the lift of a full head of hair is grey, not skin: black hair stays black and does not turn brown */
const liftOf = (skin: string, grey: number) => { const c = new THREE.Color(skin), l = 0.30 * c.r + 0.59 * c.g + 0.11 * c.b; return c.lerp(new THREE.Color(l * 1.04, l, l * 0.97), grey); };
/** highlight of hair that lies (combed, braids); curls and coils scatter it: with 0.55 they looked like wet pebbles */
const SHINE = {coil: 0.16, curl: 0.18, wave: 0.34, stub: 0.18, row: 0.30} satisfies Record<Field, number>;
/** uv of the line between the lips, in the middle (same layout on every body) */
export const LIPS = [0.9031, 0.5168];

// ---------------------------------------------------------------- where hair may grow
type Mask = {n: number; px: Uint8ClampedArray; tex: THREE.DataTexture | null};
let mask: Mask | null = null;
/** the same map from numbers (tests without a browser) */
export const setHairMap = (n: number, px: Uint8ClampedArray) => { mask = {n, px, tex: null}; };
/** without the map there are no shells: cast.ts then keeps the volumes of the GLB, nobody is bald by accident */
export const hairReady = () => mask !== null;
export const loadHairMap = async () => {
  if (mask) return;
  const im = new Image();
  im.src = staticFile('gev2/athletes/tex/layers_buzz.png');
  await im.decode();
  const n = im.width, c = document.createElement('canvas');
  c.width = c.height = n;
  const g = c.getContext('2d', {willReadFrequently: true})!;
  g.drawImage(im, 0, 0);
  mask = {n, px: g.getImageData(0, 0, n, n).data, tex: null};
};
/** the picture ends at the seams of the UV layout: carry its edge a few pixels on, or a line without hair runs over the crown */
const maskTexture = (uv: THREE.BufferAttribute | THREE.InterleavedBufferAttribute, idx: ArrayLike<number>, M: Mask) => {
  if (M.tex) return M.tex;
  const {n, px} = M, c = document.createElement('canvas');
  c.width = c.height = n;
  const g = c.getContext('2d', {willReadFrequently: true})!;
  g.fillStyle = '#fff';
  g.beginPath();
  for (let i = 0; i < idx.length; i += 3) { for (let k = 0; k < 3; k++) { const v = idx[i + k], x = uv.getX(v) * n, y = uv.getY(v) * n; if (k) g.lineTo(x, y); else g.moveTo(x, y); } g.closePath(); }
  g.fill();
  const on = g.getImageData(0, 0, n, n).data, in_ = new Uint8Array(n * n);
  for (let i = 0; i < n * n; i++) in_[i] = on[i * 4 + 3] > 250 ? 1 : 0;
  for (let it = 0; it < 6; it++) {
    const add: number[] = [];
    for (let y = 1; y < n - 1; y++) for (let x = 1; x < n - 1; x++) {
      const i = y * n + x;
      if (in_[i]) continue;
      let k = 0, r = 0, gr = 0, b = 0;
      for (const j of [i - 1, i + 1, i - n, i + n]) if (in_[j]) { k++; r += px[j * 4]; gr += px[j * 4 + 1]; b += px[j * 4 + 2]; }
      if (k) { px[i * 4] = r / k; px[i * 4 + 1] = gr / k; px[i * 4 + 2] = b / k; add.push(i); }
    }
    for (const i of add) in_[i] = 1;
  }
  const t = new THREE.DataTexture(new Uint8Array(px), n, n, THREE.RGBAFormat);
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.magFilter = THREE.LinearFilter;
  t.generateMipmaps = true;
  t.needsUpdate = true;
  return (M.tex = t);
};
const at = (M: Mask, u: number, v: number, ch: number) => { const x = Math.max(0, Math.min(M.n - 1, Math.floor(u * M.n))), y = Math.max(0, Math.min(M.n - 1, Math.floor(v * M.n))); return M.px[(y * M.n + x) * 4 + ch] / 255; };
const ss = (a: number, b: number, x: number) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// ---------------------------------------------------------------- geometry: the triangles of the skin under the hair
type Vtx = {/** how far the skin moves here when he breathes through the mouth (0-2) and when he concentrates (3-5) */ mood: number[]; p: THREE.Vector3; n: THREE.Vector3; uv: [number, number]; si: number[]; sw: number[]};
/** ch: 0 = scalp (each triangle in four, bent like the skull), 1 = beard and brows. band = the headband holds the hair down: [height of its upper edge over a point, plane normal] */
const roots = (body: THREE.SkinnedMesh, morph: Record<string, number>, M: Mask, ch: 0 | 1, beard: boolean, fine = false) => {
  const g = body.geometry, P = g.attributes.position, N = g.attributes.normal, U = g.attributes.uv, SI = g.attributes.skinIndex, SW = g.attributes.skinWeight, I = g.index!.array;
  const tex = maskTexture(U as THREE.BufferAttribute, I, M), MP = g.morphAttributes.position ?? [], dict = body.morphTargetDictionary ?? {};
  const use = Object.entries(morph).filter(([k, w]) => w && dict[k] !== undefined).map(([k, w]) => [MP[dict[k]], w] as const);
  const dz = MP[dict['face.zero'] ?? -1], moods = [MP[dict['face.breathe'] ?? -1], MP[dict['face.focus'] ?? -1]];
  const V: Vtx[] = [], map = new Map<number, number>(), T: number[] = [];
  const eyeY = 1.99;
  const vert = (i: number) => {
    let k = map.get(i);
    if (k === undefined) {
      const p = new THREE.Vector3().fromBufferAttribute(P, i);
      for (const [a, w] of use) { p.x += a.getX(i) * w; p.y += a.getY(i) * w; p.z += a.getZ(i) * w; }
      k = V.length;
      V.push({mood: moods.flatMap((a) => [0, 1, 2].map((q) => (a && dz ? a.getComponent(i, q) - dz.getComponent(i, q) : 0))), p, n: new THREE.Vector3().fromBufferAttribute(N, i).normalize(), uv: [U.getX(i), U.getY(i)], si: [SI.getX(i), SI.getY(i), SI.getZ(i), SI.getW(i)], sw: [SW.getX(i), SW.getY(i), SW.getZ(i), SW.getW(i)]});
      map.set(i, k);
    }
    return k;
  };
  const inside = (u: number, v: number, y: number) => ch === 0 ? at(M, u, v, 0) > 0.02 : (beard && y < eyeY - 0.02 && at(M, u, v, 1) > 0.02) || at(M, u, v, 2) > 0.04;
  const B = [[1 / 3, 1 / 3], [0.6, 0.2], [0.2, 0.6], [0.2, 0.2], [0.94, 0.03], [0.03, 0.94], [0.03, 0.03], [0.485, 0.485], [0.485, 0.03], [0.03, 0.485]], out: THREE.Vector3[] = [];
  for (let i = 0; i < I.length; i += 3) {
    const t = [I[i], I[i + 1], I[i + 2]];
    if (P.getY(t[0]) < 1.75) continue;
    let hit = 0; const miss: THREE.Vector3[] = [];
    for (const [a, b] of B) {
      const c = 1 - a - b, w = [a, b, c], y = w.reduce((s, q, k) => s + q * P.getY(t[k]), 0);
      if (inside(w.reduce((s, q, k) => s + q * U.getX(t[k]), 0), w.reduce((s, q, k) => s + q * U.getY(t[k]), 0), y)) hit++;
      else miss.push(new THREE.Vector3(...[0, 1, 2].map((q) => w.reduce((s, r, k) => s + r * P.getComponent(t[k], q), 0)) as [number, number, number]));
    }
    if (!hit) continue;
    out.push(...miss);
    T.push(vert(t[0]), vert(t[1]), vert(t[2]));
  }
  if (ch === 0 && (T.length > 900 || fine)) {                                              // (not on the simple body for wide shots) four triangles for one, the new points bulge like the skull (Phong tessellation): no corners in the outline
    const mid = new Map<string, number>(), half = (a: number, b: number) => {
      const key = a < b ? `${a}|${b}` : `${b}|${a}`;
      let k = mid.get(key);
      if (k === undefined) {
        const A = V[a], C = V[b], m = A.p.clone().add(C.p).multiplyScalar(0.5), pa = m.clone().addScaledVector(A.n, -m.clone().sub(A.p).dot(A.n)), pc = m.clone().addScaledVector(C.n, -m.clone().sub(C.p).dot(C.n));
        const w = new Map<number, number>();
        for (const q of [A, C]) q.si.forEach((s, j) => w.set(s, (w.get(s) ?? 0) + q.sw[j] / 2));
        const top = [...w.entries()].sort((x, y) => y[1] - x[1]).slice(0, 4), sum = top.reduce((s, x) => s + x[1], 0);
        while (top.length < 4) top.push([0, 0]);
        k = V.length;
        V.push({mood: A.mood.map((q, j) => (q + C.mood[j]) / 2), p: m.multiplyScalar(0.25).addScaledVector(pa.add(pc), 0.375), n: A.n.clone().add(C.n).normalize(), uv: [(A.uv[0] + C.uv[0]) / 2, (A.uv[1] + C.uv[1]) / 2], si: top.map((x) => x[0]), sw: top.map((x) => x[1] / sum)});
        mid.set(key, k);
      }
      return k;
    };
    const Q: number[] = [];
    for (let i = 0; i < T.length; i += 3) { const [a, b, c] = [T[i], T[i + 1], T[i + 2]], x = half(a, b), y = half(b, c), z = half(c, a); Q.push(a, x, z, x, b, y, z, y, c, x, y, z); }
    T.splice(0, T.length, ...Q);
  }
  return {V, T, out, tex};
};
const geometryOf = (V: Vtx[], T: number[], len: number[], lift?: number, mood = false, /** metres from the hairline */ edge?: number[]) => {
  const g = lift === undefined ? new THREE.InstancedBufferGeometry() : new THREE.BufferGeometry(), n = V.length, f = (k: number, get: (v: Vtx, i: number) => number[]) => new THREE.BufferAttribute(new Float32Array(V.flatMap(get)), k);
  void n;
  g.setAttribute('position', f(3, (v, i) => (lift === undefined ? v.p : v.p.clone().addScaledVector(v.n, len[i] * lift)).toArray()));
  g.setAttribute('normal', f(3, (v) => v.n.toArray()));
  g.setAttribute('uv', f(2, (v) => v.uv));
  if (mood) { g.setAttribute('aBreathe', f(3, (v) => v.mood.slice(0, 3))); g.setAttribute('aFocus', f(3, (v) => v.mood.slice(3))); }
  g.setAttribute('aLen', new THREE.BufferAttribute(new Float32Array(len), 1));
  g.setAttribute('aEdge', new THREE.BufferAttribute(new Float32Array(edge ?? new Array(n).fill(1)), 1));
  g.setAttribute('skinIndex', new THREE.BufferAttribute(new Uint16Array(V.flatMap((v) => v.si)), 4));
  g.setAttribute('skinWeight', f(4, (v) => v.sw));
  g.setIndex(T);
  return g;
};

// ---------------------------------------------------------------- the strands
const HEIGHT = /* glsl */ `
  vec3 e2aHeight(vec3 n, vec3 p, float h) { vec3 sx = dFdx(p), sy = dFdy(p), r1 = cross(sy, n), r2 = cross(n, sx); float d = dot(sx, r1); return normalize(abs(d) * n - sign(d) * (dFdx(h) * r1 + dFdy(h) * r2)); }
`;
/** GLSL: from the root of the hair (vRoot), the height of this shell and the place in space (q) to `tip` = how far the hair reaches here (1 = full length) and `tone` */
const FIELDS: Record<Field, string> = {
  coil: `
    float n1 = (e2aN3(q * 72.0 * uSize) - 0.5) * e2aSee(72.0 * uSize), n2 = (e2aN3(q * 205.0 * uSize + 3.1) - 0.5) * e2aSee(205.0 * uSize), n3 = (e2aN3(q * 610.0 + 7.7) - 0.5) * e2aSee(610.0);
    tip = mix(0.70 + 0.55 * n1 + 0.62 * n2, 0.93 + 0.10 * n2, uK.w) + (0.55 - 0.42 * uK.w) * n3; tone = 1.0 + 0.5 * n3;`,
  curl: `
    vec3 w = q * 74.0 * uSize + 1.6 * vec3(e2aN3(q * 52.0), e2aN3(q * 52.0 + 11.3), e2aN3(q * 52.0 + 23.7));
    float v = e2aN3(w), r = 1.0 - abs(2.0 * v - 1.0), s1 = e2aSee(150.0 * uSize), s3 = e2aSee(520.0), n1 = (e2aN3(q * 40.0 + 1.7) - 0.5);      // r = 1 on the middle line of a lock, the strands run along it
    float hair = sin(v * 74.0 + 5.0 * e2aN3(q * 120.0)) * s3, n3 = (e2aN3(q * 560.0 + 7.7) - 0.5) * s3;
    tip = mix(0.70, 0.42 + 0.56 * smoothstep(0.22, 0.98, r), s1) + 0.42 * n1 + 0.10 * hair + 0.40 * n3; tone = 1.0 + 0.24 * hair + 0.5 * n3 + 1.5 * (e2aN3(q * 84.0 + 3.3) - 0.5) * e2aSee(84.0) * (1.0 - s1);`,
  wave: `
    vec3 o = vRoot - vec3(0.0, uCrown - 0.098, 0.030); float side = smoothstep(0.046, 0.070, abs(o.x));      // on top combed from the forehead over the crown to the nape, on the sides back and down behind the ear
    vec2 w = vec2(0.0);
    if (side < 1.0) w += (1.0 - side) * e2aComb(asin(clamp(o.x / 0.086, -0.96, 0.96)) * 0.084, atan(o.y + 0.02, o.z) * 0.100 - 0.9 * h * vLen);
    if (side > 0.0) w += side * e2aComb(0.82 * o.y - 0.57 * o.z, 0.82 * o.z + 0.57 * o.y - 0.9 * h * vLen);
    tip = 0.70 + w.x; tone = 1.0 + w.y;`,
  stub: `
    float n3 = grain, n2 = (e2aN3(vRoot * 230.0 + 3.1) - 0.5) * e2aSee(230.0);
    tip = 0.70 + 0.80 * n3 + 0.36 * n2; tone = 1.0 + 0.95 * n3 + 0.45 * n2;`,
  row: `
    float a = atan(vRoot.x, max(vRoot.y - uCrown + 0.133, 0.004)) / 0.235, row = abs(fract(a + 0.5) - 0.5) * 2.0, crest = 1.0 - row * row, s3 = e2aSee(620.0);
    float w = cos(vRoot.z * 739.2 + sign(fract(a + 0.5) - 0.5) * row * 2.2), n3 = (e2aN3(vec3(a * 60.0, vRoot.yz * 330.0)) - 0.5) * s3;      // three strands over each other, one turn in 8.5 mm
    tip = (0.12 + 0.88 * smoothstep(0.10, 0.62, crest)) * (0.86 + 0.14 * w * e2aSee(240.0)) + 0.25 * n3; tone = 0.92 + 0.16 * w * e2aSee(240.0) + 0.5 * n3;`,
};
type HairU = {uMask: {value: THREE.Texture}; uShells: {value: number}; uSize: {value: number}; uCrown: {value: number}; uK: {value: THREE.Vector4}; uShape: {value: number}; uMouth: {value: number}; uFill: {value: number}; uBounce: {value: THREE.Color}; uMood: {value: THREE.Vector2}};
/** V3 (styles.ts body.hair, 0 = V2.1): black hair keeps the form of the head from far. Soft light from the roof on the upper side, and no white points on the tips */
export const HAIR_FORM = {value: 0};
/** face = beard and brows (green and blue of the map) instead of the scalp */
const material = (field: Field, face: boolean, ink: string, U: HairU, under = false, skin?: string) => {
  const soft = face || under;                                   // laid over the skin with real transparency (short hair, edges), or cut out of the shells (volume)
  const dk = face ? beardDark(skin) : 0, d3 = (a: number, b: number) => (a + (b - a) * dk).toFixed(3);
  const m = new THREE.MeshPhysicalMaterial({color: new THREE.Color(ink).lerp(liftOf(skin ?? ink, soft ? 0.25 : 0.9), face ? LIFT.beard + BEARD_DARK.lift * dk : under ? LIFT.under : LIFT.hair), roughness: face ? 0.88 - BEARD_DARK.rough * dk : field === 'wave' || field === 'row' ? 0.72 : 0.86, metalness: 0, specularIntensity: soft ? 0.18 + BEARD_DARK.spec * dk : SHINE[field], alphaToCoverage: !soft, transparent: soft, depthWrite: !soft, polygonOffset: soft, polygonOffsetFactor: -1, polygonOffsetUnits: -2});
  m.name = 'E2A_hairshell';
  return patch(m, `hairShell|${field}|${face ? 1 : under ? 2 : 0}${dk > 0 ? `|dk${dk.toFixed(2)}` : ''}`, (sh: Shader) => {
    Object.assign(sh.uniforms, U, {uForm: HAIR_FORM});
    sh.vertexShader = (face ? 'uniform vec2 uMood; attribute vec3 aBreathe; attribute vec3 aFocus; ' : '') + 'uniform float uShells; attribute float aLen; attribute float aEdge; varying float vEdge; varying vec3 vRoot; varying vec3 vNb; varying vec2 vUvH; varying float vH; varying float vLen;\n'
      + rep(sh.vertexShader, '#include <begin_vertex>', `#include <begin_vertex>
      vH = ${face ? '(float(gl_InstanceID) + 0.6) / uShells' : '1.0 - float(gl_InstanceID) / uShells'}; vRoot = position; vNb = normal; vUvH = uv; vLen = aLen; vEdge = aEdge;      // volume: the longest hair first, what lies under it fails the depth test; beards are laid on from the skin outwards
      ${face ? 'transformed += aBreathe * uMood.x + aFocus * uMood.y;' : ''}
      transformed += normal * ${under ? '0.0005' : 'aLen * vH'};`);
    let f = `varying float vEdge; varying vec3 vRoot; varying vec3 vNb; varying vec2 vUvH; varying float vH; varying float vLen;
      uniform sampler2D uMask; uniform float uShells; uniform float uSize; uniform float uCrown; uniform vec4 uK; uniform float uShape; uniform float uMouth; uniform float uFill; uniform vec3 uBounce; uniform float uForm;
      float e2aFw;
      float e2aSee(float freq) { return 1.0 - smoothstep(0.28, 0.80, e2aFw * freq); }      // a detail goes before it is smaller than a pixel: nothing flickers from far
    ` + NOISE + `
      // share of the skin that is covered (0..1) -> hairs from close, their average as soon as one hair is smaller than a pixel: a fade is a fade at every distance
      float e2aHairs(vec3 p, float share) {
        share = clamp(share * (1.0 + 0.55 * (e2aN3(p * 430.0) - 0.5) * e2aSee(430.0)), 0.0, 1.0);
        float g = clamp((e2aN3(p * 1150.0 + 5.3) - 0.5) * 1.75 + 0.5, 0.0, 1.0);
        return mix(share, smoothstep(g - 0.2, g + 0.2, share), 0.8 * e2aSee(1150.0)); }
      // hair that lies: a = across the strands, z = along them (metres) -> relief, tone
      vec2 e2aComb(float a, float z) {
        a += 0.16 * z + 0.0021 * sin(z * 118.0 + 7.0 * e2aN2(vec2(a * 46.0, 3.0)));
        float lock = (e2aN2(vec2(a * 125.0 * uSize, z * 21.0)) - 0.5) * e2aSee(125.0), sub = (e2aN2(vec2(a * 360.0 + 9.0, z * 36.0)) - 0.5) * e2aSee(360.0), hair = (e2aN2(vec2(a * 1100.0, z * 80.0)) - 0.5) * e2aSee(1100.0);
        return vec2(0.52 * lock + 0.46 * sub + 0.42 * hair, 0.55 * hair + 0.35 * sub + 1.2 * (e2aN2(vec2(a * 78.0, z * 14.0)) - 0.5) * e2aSee(78.0) * (1.0 - e2aSee(200.0))); }
    ` + HEIGHT + sh.fragmentShader;
    f = rep(f, '#include <map_fragment>', `
      e2aFw = max(length(dFdx(vRoot)), length(dFdy(vRoot)));
      float tip = 1.0, tone = 1.0, h = vH;
      { vec3 q = vRoot + vNb * (h * vLen);
        vec3 M = texture2D(uMask, vUvH).rgb; float grain = (e2aN3(vRoot * 640.0) - 0.5) * e2aSee(640.0), edge = (e2aN3(vRoot * 260.0) - 0.5) * e2aSee(260.0), on;
        ${face ? `
        float x = abs(vRoot.x), low = smoothstep(0.004, -0.004, vRoot.y - uMouth - 0.055), g = M.g * smoothstep(0.068, 0.092, vRoot.z + 0.012 * edge);      // the map ends in a straight line under the ear
        float rag = 0.5 * edge + 0.5 * (e2aN3(vRoot * 95.0) - 0.5), oval = smoothstep(1.16, 0.74, length(vec2(x / 0.036, (vRoot.y - uMouth + 0.013) / 0.041)) + 0.30 * rag) * smoothstep(0.076, 0.108, vRoot.z);      // a beard thins out over a centimetre, and never along a drawn line
        if (uShape > 2.5) g *= max(smoothstep(-0.003, 0.004, vRoot.y - uMouth - 0.20 * (0.018 - x) + 0.004 * rag) * smoothstep(0.037, 0.023, x + 0.010 * rag), 0.55 * smoothstep(0.015, 0.005, x + 0.006 * rag)) * smoothstep(0.076, 0.108, vRoot.z);          // moustache and a tuft under the lip
        else if (uShape > 1.5) g *= max(smoothstep(0.007, -0.007, vRoot.y - (uMouth - 0.030 + 0.050 * smoothstep(0.120, 0.030, vRoot.z)) + 0.012 * rag), 0.9 * oval * smoothstep(0.004, -0.004, vRoot.y - uMouth));      // chin strap
        else if (uShape > 0.5) g *= oval;                                                                                      // goatee
        on = low > 0.5 ? smoothstep(0.02, 1.0, g + 0.26 * edge * smoothstep(0.02, 0.2, g)) * uK.x : 0.66 * smoothstep(0.08, 0.95, M.b + 0.15 * edge);
        if (on < 0.02) discard;
        float strand = e2aN2(vec2(vRoot.y * 2300.0 - x * 900.0, x * 210.0));                                                   // brows: fine hairs that lie outwards and a little up, over the painted ones
        on = low > 0.5 ? e2aHairs(vRoot * (vLen > 0.002 ? vec3(1.0, 0.30, 1.0) : vec3(1.0)), on) : on * mix(0.80, smoothstep(0.34, 0.74, strand), e2aSee(2300.0));` : `
        float up = smoothstep(uK.y, mix(uK.y, uK.z, 0.5), vRoot.y);                                                                            // 0 at the bottom of the fade, 1 on top
        on = smoothstep(0.02, 0.34, M.r + 0.10 * edge) * mix(uK.x, 1.0, up);
        on *= mix(0.30, 1.0, smoothstep(0.0, 0.011, vEdge + 0.0075 * edge + 0.006 * (e2aN3(vRoot * 105.0) - 0.5)));      // the first centimetre from the hairline is thin and uneven: temples and ears have no drawn border
        if (on < 0.02) discard;
        ${under ? 'on = 0.96 * e2aHairs(vRoot, on);' : 'on = smoothstep(-0.12, 0.12, on - 0.74 - 0.30 * grain - 0.20 * edge);'}`}
        if (on < 0.02) discard;
        ${FIELDS[field]}${face ? `
        if (low < 0.5) { float s = (strand - 0.5) * e2aSee(2300.0); tip = 0.75 + 0.7 * s; tone = 1.0 + 0.6 * s; }` : ''}
        ${under ? 'diffuseColor.a = on; h = 0.45; diffuseColor.rgb *= tone * 0.62;' : `float soft = max(0.10, 0.9 * fwidth(tip));
        diffuseColor.a = ${face ? '(1.0 - pow(1.0 - 0.995 * on, 1.0 / max(1.0, clamp(tip, 0.3, 1.0) * uShells)))' : 'on'} * smoothstep(-0.5 * soft, 0.5 * soft, tip - h + 0.5 / uShells);
        diffuseColor.rgb *= tone * mix(${face ? d3(0.55, BEARD_DARK.root) : '0.34'}, 1.10, smoothstep(0.05, 1.0, h / max(tip, 0.25))) * mix(${face ? '0.70' : '0.42'}, 1.22, smoothstep(0.30, 1.02, tip));      // the light does not reach the roots nor the gaps between the locks`}
        if (diffuseColor.a < ${soft ? '0.01' : '0.06'}) discard;
      }`);
    f = rep(f, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      normal = e2aHeight(normal, -vViewPosition, clamp(tip, 0.0, 1.3) * vLen * ${face ? '0.40' : '0.34'});`);
    f = rep(f, '#include <aomap_fragment>', `{ vec3 nW = inverseTransformDirection(normal, viewMatrix); reflectedLight.indirectDiffuse += uBounce * (0.5 - 0.5 * nW.y) * BRDF_Lambert(material.diffuseColor); }
      #include <aomap_fragment>
      { float deep = mix(${face ? d3(0.30, BEARD_DARK.deep) : '0.30'}, 1.0, smoothstep(0.15, 0.95, h / max(tip, 0.25))); reflectedLight.indirectDiffuse *= uFill * deep; reflectedLight.indirectSpecular *= deep; reflectedLight.directSpecular *= deep;
        if (uForm > 0.0) { float up_ = 0.5 + 0.5 * inverseTransformDirection(nonPerturbedNormal, viewMatrix).y; reflectedLight.indirectDiffuse += uForm * vec3(0.034, 0.031, 0.031) * up_ * up_ * up_ * mix(0.55, 1.0, deep) * mix(0.8, 1.25, clamp(0.5 * tone, 0.0, 1.0));
          reflectedLight.directSpecular = mix(reflectedLight.directSpecular, min(reflectedLight.directSpecular, vec3(0.045)), min(1.0, uForm)); } }`);
    sh.fragmentShader = f;
  });
};

// ---------------------------------------------------------------- one head
/** is a ball of `r` metres about p (metres in front of the lens: z < 0) in the picture? */
export const inPicture = (p: THREE.Vector3, cam: THREE.Camera, r: number) => {
  const e = cam.projectionMatrix.elements, w = -p.z;
  return w > -r && Math.abs(e[0] * p.x + e[8] * p.z) < w + r * (e[0] + 1) && Math.abs(e[5] * p.y + e[9] * p.z) < w + r * (e[5] + 1);
};
export type HairOpts = {cut?: CutLook | null; beard?: BeardName; ink: string; /** colour of his skin: short hair lets it through */ skin?: string; /** morph weights of the face */ morph: Record<string, number>; headband?: boolean; fill: {uFill: {value: number}; uBounce: {value: THREE.Color}}; /** Athlete.look(): breathing, concentration */ mood?: {value: THREE.Vector2}};
/** adds the shells to the skeleton of `body`; returns the meshes. Nothing happens (and the old volumes stay) when the map was not loaded */
export const growHair = (body: THREE.SkinnedMesh, o: HairOpts): THREE.SkinnedMesh[] => {
  if (!mask) return [];
  const M = mask, made: THREE.SkinnedMesh[] = [], host = body.parent!, P = body.geometry.attributes.position;
  const UV = body.geometry.attributes.uv, MP = body.geometry.morphAttributes.position ?? [], D = body.morphTargetDictionary ?? {}, use = Object.entries(o.morph).filter(([k, w]) => w && D[k] !== undefined).map(([k, w]) => [MP[D[k]], w] as const);
  let crown = 0, mouth = 0, near = 1;
  for (let i = 0; i < P.count; i++) {                           // crown and line of the mouth of THIS face (every body has the same UV layout)
    if (P.getY(i) < 1.75) continue;
    const y = use.reduce((q, [a, w]) => q + w * a.getY(i), P.getY(i)), d = Math.hypot(UV.getX(i) - LIPS[0], UV.getY(i) - LIPS[1]);
    crown = Math.max(crown, y);
    if (d < near) { near = d; mouth = y; }
  }
  const hang = (g: THREE.BufferGeometry, m: THREE.Material) => { const s = new THREE.SkinnedMesh(g, m); s.bind(body.skeleton, body.bindMatrix); s.frustumCulled = false; s.position.copy(body.position); s.quaternion.copy(body.quaternion); s.scale.copy(body.scale); host.add(s); made.push(s); return s; };
  const shells = (V: Vtx[], T: number[], len: number[], mat: THREE.Material, U: HairU, most: number, face = false, edge?: number[]) => {
    const g = geometryOf(V, T, len, undefined, face, edge) as THREE.InstancedBufferGeometry, s = hang(g, mat), c = V.reduce((a, v) => a.add(v.p), new THREE.Vector3()).multiplyScalar(1 / V.length), p = new THREE.Vector3(), bone = body.skeleton.bones.findIndex((b) => b.name === 'head'), X = new THREE.Matrix4(), long = Math.max(...len);
    g.instanceCount = most;
    s.name = 'E2A_HairShells';
    s.castShadow = false;
    s.receiveShadow = true;
    s.onBeforeRender = (gl, _s, cam) => {                       // shells by the size of the hair on the screen: one for every 2.4 pixels of its length and one more
      const cm = cam as THREE.PerspectiveCamera;
      X.multiplyMatrices(body.skeleton.bones[bone].matrixWorld, body.skeleton.boneInverses[bone]);
      p.copy(c).applyMatrix4(X).applyMatrix4(cm.matrixWorldInverse);
      if (!inPicture(p, cm, 0.35)) { g.instanceCount = 0; return; }      // a head behind the lens is "near": it used to get every shell
      const rt = gl.getRenderTarget(), H = rt ? rt.height : gl.domElement.height, px = (long * X.getMaxScaleOnAxis() * cm.projectionMatrix.elements[5] * H) / 2 / Math.max(0.1, -p.z);
      g.instanceCount = Math.max(face ? 1 : 2, Math.min(most, Math.ceil(px / 2.4) + (px < 0.8 ? 0 : 1)));
      U.uShells.value = g.instanceCount;
      (mat as any).uniformsNeedUpdate = true;
    };
    return s;
  };
  const uni = (tex: THREE.Texture): HairU => ({uMask: {value: tex}, uShells: {value: 1}, uSize: {value: 1}, uCrown: {value: crown}, uK: {value: new THREE.Vector4()}, uShape: {value: 0}, uMouth: {value: mouth}, uMood: o.mood ?? {value: new THREE.Vector2()}, ...o.fill});
  if (o.cut) {
    const C = o.cut, {V, T, out, tex} = roots(body, o.morph, M, 0, false, !!C.box), U = uni(tex), bn = new THREE.Vector3(0, 1, -0.13).normalize(), bc = new THREE.Vector3(0, crown - 0.0755, 0.035);
    const edge = V.map((v) => Math.sqrt(out.reduce((d, q) => Math.min(d, q.distanceToSquared(v.p)), 1)));
    const len = V.map((v, i) => {
      const d = edge[i];
      let L = (C.side + (C.top - C.side) * ss(crown - C.fade[1], crown - C.fade[0], v.p.y)) * (0.12 + 0.88 * ss(-0.002, C.rise, d));
      if (C.box) L = Math.min(L, Math.max(0.0012, (crown + C.box[0] - v.p.y) / Math.max(0.05, v.n.y)), Math.max(0.0012, (C.box[1] - Math.hypot(v.p.x, (v.p.z - 0.028) * 0.8)) / Math.max(0.05, Math.hypot(v.n.x, v.n.z))));
      if (o.headband) L = Math.min(L, 0.0015 + 0.10 * Math.max(0, v.p.clone().sub(bc).dot(bn) - 0.021));             // the band holds the hair down, above it the volume comes back
      return Math.max(0.0009, L);
    });
    U.uSize.value = C.size ?? 1;
    U.uK.value.set(C.thin, crown - C.fade[1] - 0.012, crown - C.fade[0], C.box ? 1 : 0);      // w = cut to one height
    shells(V, T, len, material(C.field, false, o.ink, U, false, o.skin), U, C.layers, false, edge);
    hang(geometryOf(V, T, len, 0, false, edge), material('stub', false, o.ink, U, true, o.skin)).name = 'E2A_HairUnder';                              // the hair on the skin: soft hairline, fades and nape
    const cap = hang(geometryOf(V, T, len, 0.6), new THREE.MeshBasicMaterial({colorWrite: false, depthWrite: false}));      // only for the shadow map
    cap.name = 'E2A_HairShadow';
    cap.castShadow = true;
    cap.onBeforeShadow = () => cap.geometry.setDrawRange(0, Infinity);
    cap.onBeforeRender = () => cap.geometry.setDrawRange(0, 0);      // it writes neither colour nor depth: in the picture itself it would be drawn for nothing
  }
  const B = o.beard ? BEARDS[o.beard] : null, {V, T, tex} = roots(body, o.morph, M, 1, !!B), U = uni(tex);
  if (T.length) {
    U.uK.value.set(B?.k ?? 0, 0, 0, 0);
    U.uShape.value = B?.shape ?? 0;
    const len = V.map((v) => v.p.y > crown - 0.140 ? BROW : (B?.len ?? 0.001) * (0.35 + 0.65 * ss(0.05, 0.8, at(M, v.uv[0], v.uv[1], 1))));
    shells(V, T, len, material('stub', true, o.ink, U, false, o.skin), U, B && B.len > 0.004 ? 7 : 4, true);
  }
  return made;
};
