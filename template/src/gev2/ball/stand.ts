// E2A Graphics Engine V3 / ball: the stand of a professional portable basket (opt-in: arena {hoop: 'pro'}). Same places as the simple one of basket.ts, so nothing of the play changes:
// a padded base with gold piping, a tapered arm in the colours of the house with its lettering, two parallel arms under it, a gas spring with a chrome rod, the plates and bolts of the joints,
// an aluminium frame behind the glass and the lamps of the roof in the glass. Metres of the play: x across, y into the court, z up.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {patch} from '../shader';

const W = (x: number, y: number, z: number) => new THREE.Vector3(x, z, -y);
const UP = new THREE.Vector3(0, 1, 0);
/** bluer and lighter than the navy of the house: the lamps over the baseline are warm and turn a dark navy into black */
const PAINT = '#1C4A9C';
type Add = (g: THREE.BufferGeometry, m: THREE.Material, p?: THREE.Vector3, o?: {reflect?: boolean; shadow?: boolean}) => THREE.Mesh;
const std = (key: string, p: THREE.MeshStandardMaterialParameters) => patch(new THREE.MeshStandardMaterial(p), key);

/** frame of a part that runs from a to b: its z axis goes to b, its x axis stays level */
const frame = (a: THREE.Vector3, b: THREE.Vector3) => new THREE.Matrix4().lookAt(b, a, UP).setPosition(a.clone().lerp(b, 0.5));
/** a bar from a to b with a rounded section w x h that ends k times as thick */
const bar = (a: THREE.Vector3, b: THREE.Vector3, w: number, h: number, k = 1, r = 0.02) => {
  const n = a.distanceTo(b), g = new RoundedBoxGeometry(w, h, n, 3, Math.min(r, w * 0.45, h * 0.45)), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const s = 1 + (k - 1) * (p.getZ(i) / n + 0.5); p.setXY(i, p.getX(i) * s, p.getY(i) * s); }
  return g.applyMatrix4(frame(a, b));
};
const tube = (a: THREE.Vector3, b: THREE.Vector3, r: number, n = 14) => new THREE.CylinderGeometry(r, r, a.distanceTo(b), n, 1).rotateX(Math.PI / 2).applyMatrix4(frame(a, b));
/** the two long sides of such a bar, u from the left to the right of whoever stands in front of the side */
const sides = (a: THREE.Vector3, b: THREE.Vector3, w: number, h: number, k: number, from = 0, to = 1) => {
  const n = a.distanceTo(b), L: THREE.BufferGeometry[] = [];
  for (const s of [1, -1]) {
    const g = new THREE.PlaneGeometry(n * (to - from), h * 0.8).rotateY((s * Math.PI) / 2).translate(s * (w / 2 + 0.0015), 0, n * ((from + to) / 2 - 0.5)), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const q = 1 + (k - 1) * (p.getZ(i) / n + 0.5); p.setXY(i, p.getX(i) * q, p.getY(i) * q); }
    L.push(g.applyMatrix4(frame(a, b)));
  }
  return mergeGeometries(L, false)!;
};
const merged = (L: THREE.BufferGeometry[]) => mergeGeometries(L.map((g) => { const q = g.index ? g.toNonIndexed() : g; q.deleteAttribute('uv'); return q; }), false)!;
const round = (hx: number, hy: number, r: number, f: (u: number, v: number) => THREE.Vector3) => {
  const P: THREE.Vector3[] = [];
  for (const [cx, cy, a0] of [[hx - r, hy - r, 0], [r - hx, hy - r, 90], [r - hx, r - hy, 180], [hx - r, r - hy, 270]]) for (let i = 0; i <= 5; i++) { const a = ((a0 + i * 18) * Math.PI) / 180; P.push(f(cx + r * Math.cos(a), cy + r * Math.sin(a))); }
  return new THREE.CatmullRomCurve3(P, true, 'chordal');
};
const lettering = () => {
  const c = document.createElement('canvas');
  c.width = 2048; c.height = 144;
  const g = c.getContext('2d')!;
  g.fillStyle = PAINT; g.fillRect(0, 0, 2048, 144);
  g.fillStyle = '#C9A24D'; g.fillRect(0, 5, 2048, 9); g.fillRect(0, 130, 2048, 9);
  g.font = '400 92px Anton, Impact, sans-serif'; g.letterSpacing = '10px'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = '#FFFFFF'; g.fillText('E2A BASKETBALL', 1024, 77);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
};

/** lamps of the roof (rows of soft banks 15 m up) in the glass of the board: hardly there from the front, more the flatter one looks at it */
const sheen = (k: number) => new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: {k: {value: k}},
  vertexShader: 'varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
  fragmentShader: `varying vec3 vW; uniform float k;
    void main(){
      vec3 i = normalize(vW - cameraPosition), r = vec3(i.xy, -i.z);                      // the board stands across the length of the court
      float c = abs(i.z), f = 0.05 + 0.95 * pow(1.0 - c, 5.0);
      float a = 0.0;
      if (r.y > 0.02) {
        vec2 p = vW.xz + r.xz * ((15.0 - vW.y) / r.y), q = p / vec2(4.2, 5.4);
        vec2 d = (fract(q) - 0.5) * vec2(4.2, 5.4);
        float on = step(abs(p.x), 15.0) * step(abs(p.y + 14.0), 24.0);
        a = on * smoothstep(1.55, 1.05, abs(d.x)) * smoothstep(0.62, 0.30, abs(d.y));
      }
      float haze = smoothstep(2.9, 3.95, vW.y);                                            // the far stands, a breath more at the top
      gl_FragColor = vec4(vec3(1.0, 0.95, 0.86) * k * f * a * 7.0 + vec3(0.55, 0.70, 1.0) * k * 0.035 * haze, 1.0);
    }`});

export const proStand = (group: THREE.Group, add: Add, o: {logoLight: number}) => {
  const solid = {reflect: true, shadow: true};
  const paint = std('hooppaint', {color: PAINT, roughness: 0.36, metalness: 0.05}), alu = std('hoopalu', {color: '#8096BE', roughness: 0.36, metalness: 0.45}), dark = std('hoopdark', {color: '#1A2233', roughness: 0.5, metalness: 0.35});
  const chrome = std('hoopchrome', {color: '#B9C4D4', roughness: 0.30, metalness: 0.9}), pad = std('pad', {color: '#0F2450', roughness: 0.58}), gold = std('hooppiping', {color: '#C9A24D', roughness: 0.45, metalness: 0.25});
  // base on its rollers, padded; the slanted pad in front of the post. Gold piping along the seams, as on a sewn cover
  const base = new RoundedBoxGeometry(1.15, 0.87, 1.7, 4, 0.09).translate(0, 0, 0), front = new RoundedBoxGeometry(0.52, 1.75, 0.42, 4, 0.07);
  add(base, pad, W(0, -3.3, 0.53), solid);
  const lean = new THREE.Matrix4().makeRotationX(-0.32).setPosition(W(0, -2.62, 1.55));
  add(front.applyMatrix4(lean), pad, undefined, solid);
  add(merged([bar(W(-0.5, -4.0, 0.06), W(-0.5, -2.6, 0.06), 0.1, 0.09), bar(W(0.5, -4.0, 0.06), W(0.5, -2.6, 0.06), 0.1, 0.09)]), dark, undefined, solid);
  const cord = (c: THREE.Curve<THREE.Vector3>, n: number, closed: boolean) => new THREE.TubeGeometry(c, n, 0.0075, 6, closed);
  const L = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z).applyMatrix4(lean);
  add(merged([
    cord(round(0.578, 0.853, 0.09, (u, v) => W(u, -3.3 + v, 0.88)), 96, true), cord(round(0.578, 0.853, 0.09, (u, v) => W(u, -3.3 + v, 0.18)), 96, true),
    cord(round(0.256, 0.872, 0.07, (u, v) => L(u, v, -0.196)), 72, true),
  ]), gold, undefined, {reflect: true});
  // the arm, its lettering on both sides, the two lower arms, the gas spring
  const A = W(0, -2.9, 1.0), B = W(0, 0.55, 3.42), w = 0.2, h = 0.27, k = 0.74;
  add(bar(A, B, w, h, k, 0.03), paint, undefined, solid);
  add(sides(A, B, w, h, k, 0.30, 0.95), std('hooptext', {map: lettering(), roughness: 0.42}), undefined, {reflect: true});
  add(merged([-1, 1].flatMap((s) => [bar(W(0.13 * s, -3.4, 0.9), W(0.13 * s, 0.22, 2.97), 0.055, 0.085, 0.9, 0.02), bar(W(0.13 * s, 0.22, 2.97), W(0.1 * s, 0.56, 3.36), 0.05, 0.07, 1, 0.015)])), alu, undefined, solid);
  add(tube(W(0, -2.75, 0.95), W(0, -1.92, 1.42), 0.044), dark, undefined, solid);
  add(tube(W(0, -1.95, 1.40), W(0, -0.86, 2.40), 0.021), chrome, undefined, solid);
  // the head: plates on both sides of the joint, the bridge to the board, the H-frame and the aluminium frame behind the glass
  const plate = (x: number, y: number, z: number, d: number, t: number) => new RoundedBoxGeometry(0.014, t, d, 2, 0.006).translate(x, z, -y);
  add(merged([bar(W(0, 0.42, 3.42), W(0, 1.10, 3.42), 0.15, 0.17, 1, 0.02), ...[-1, 1].flatMap((s) => [plate(0.088 * s, 0.52, 3.36, 0.34, 0.30), plate(0.105 * s, -2.86, 1.05, 0.34, 0.34)])]), paint, undefined, solid);
  const rail = (x0: number, z0: number, x1: number, z1: number, y = 1.142, t = 0.042) => bar(W(x0, y, z0), W(x1, y, z1), t, 0.034, 1, 0.006);
  add(merged([
    rail(-0.875, 3.925, 0.875, 3.925), rail(-0.875, 2.94, 0.875, 2.94), rail(-0.875, 2.94, -0.875, 3.925), rail(0.875, 2.94, 0.875, 3.925),
    rail(-0.3, 2.95, -0.3, 3.92, 1.125, 0.03), rail(0.3, 2.95, 0.3, 3.92, 1.125, 0.03),
    ...[-1, 1].flatMap((s) => [tube(W(0.07 * s, 0.46, 3.40), W(0.80 * s, 1.11, 3.84), 0.017), tube(W(0.07 * s, 0.46, 3.38), W(0.80 * s, 1.11, 3.02), 0.017)]),
  ]), alu, undefined, solid);
  // bolts: four that hold the ring, four on each plate of the head
  const spots: [THREE.Vector3, THREE.Vector3][] = [];
  for (const s of [-1, 1]) {
    for (const [y, z] of [[0.42, 3.27], [0.62, 3.27], [0.42, 3.45], [0.62, 3.45]]) spots.push([W(0.097 * s, y, z), new THREE.Vector3(s, 0, 0)]);
    for (const [y, z] of [[-2.98, 0.94], [-2.74, 0.94], [-2.98, 1.16], [-2.74, 1.16]]) spots.push([W(0.114 * s, y, z), new THREE.Vector3(s, 0, 0)]);
    for (const z of [2.945, 3.03]) spots.push([W(0.07 * s, 1.222, z), W(0, 1, 0)]);
  }
  const nut = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.0125, 0.0125, 0.012, 6), chrome, spots.length), m = new THREE.Matrix4(), one = new THREE.Vector3(1, 1, 1);
  spots.forEach(([p, n], i) => nut.setMatrixAt(i, m.compose(p, new THREE.Quaternion().setFromUnitVectors(UP, n), one)));
  nut.computeBoundingSphere();
  group.add(nut);
  const glass = add(new THREE.PlaneGeometry(1.74, 0.99).rotateY(Math.PI), sheen(0.55 + 0.6 * o.logoLight), W(0, 1.2085, 3.425));
  glass.renderOrder = 6;
};
