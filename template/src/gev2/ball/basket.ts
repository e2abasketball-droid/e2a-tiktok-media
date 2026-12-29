// E2A Graphics Engine V2 / ball: the basket. Stanchion, glass board, breakaway ring with its hooks, net of twelve cords, shot clock.
// Measures (metres): board 1.80 x 1.05 with its lower edge at 2.90 and its face at y = 1.20; ring 0.45 inside, tube 18 mm, 0.15 from the board, top 3.05.
// The movement of net and ring is netResponse() of ./net.ts, a pure function of play time, ball and events: any frame order, the same in every camera.
// Arena.tsx builds one (`new Basket(...)`) and passes setNet() and setClock() on.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {patch} from '../shader';
import {NET, netPaths, netResponse} from './net';
import {proStand} from './stand';
import type {BallEvent, V3} from './net';

const W = (x: number, y: number, z: number) => new THREE.Vector3(x, z, -y); // play metres -> three.js
const std = (key: string, p: THREE.MeshStandardMaterialParameters) => patch(new THREE.MeshStandardMaterial(p), key);
type Add = (g: THREE.BufferGeometry, m: THREE.Material, p?: THREE.Vector3, o?: {reflect?: boolean; shadow?: boolean}) => THREE.Mesh;
export type BasketLook = {/** colour of the padding */ pad?: string; lab: boolean; logo: THREE.Texture | null; logoAspect: number; logoLight: number;
  /** V3: the stand of a professional portable basket (./stand.ts) in the place of the plain beams */
  pro?: boolean};

/** ring: tube and centre line are the ones of the physics (tools/gev2/ball/common.py), so a hand that closes on it closes on what is drawn */
export const RING = {tube: 0.009, centre: 0.234, hinge: 1.2, y: 1.575, z: 3.05};
const CORD = 0.0030, SIDES = 6, STEPS = 4, DROP = 0.017;      // radius of a cord, its polygon, pieces between two knots, how low the hooks hold it

/** two-ply twisted cord, tiled: light on the plies, darker in the groove */
const cordTexture = () => {
  const n = 32, d = new Uint8Array(n * n * 4);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const k = Math.abs(Math.sin(Math.PI * ((2 * x) / n + y / n))), v = Math.round(255 * (0.62 + 0.38 * Math.pow(k, 0.6)));
    d.set([v, v, v, 255], 4 * (y * n + x));
  }
  const t = new THREE.DataTexture(d, n, n);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true;
  return t;
};

export class Basket {
  private iron = new THREE.Group();
  private cords: THREE.Mesh;
  private knots: THREE.InstancedMesh;
  private lamp: THREE.MeshBasicMaterial;
  private clock: {tex: THREE.CanvasTexture; g: CanvasRenderingContext2D; last: string};

  constructor(group: THREE.Group, add: Add, o: BasketLook) {
    const steel = std('steel', {color: o.lab ? '#C9CED6' : '#2A3245', roughness: 0.38, metalness: 0.75}), pad = std('pad', {color: o.pad ?? '#0F2450', roughness: 0.62}), white = std('bwhite', {color: '#F4F5F7', roughness: 0.4});
    const box = (w: number, h: number, d: number, r: number, m: THREE.Material, p: THREE.Vector3, rx = 0) => { const x = add(new RoundedBoxGeometry(w, h, d, 3, r), m, p, {reflect: true, shadow: true}); x.rotation.x = rx; return x; };
    // base, post and arm (behind the baseline)
    if (o.pro) proStand(group, add, o);
    else {
      box(1.15, 0.95, 1.7, 0.09, pad, W(0, -3.3, 0.49));
      box(0.5, 1.75, 0.42, 0.06, pad, W(0, -2.62, 1.55), -0.32);
    }
    // the logo on the pad of the stanchion: in the picture whenever the basket is
    if (o.logo) { const p = add(new THREE.PlaneGeometry(0.98, 0.98 / o.logoAspect), new THREE.MeshBasicMaterial({map: o.logo, transparent: true, depthWrite: false}), W(0, -2.435, 0.5), {reflect: true}); p.rotation.y = Math.PI; p.renderOrder = 2; (p.material as THREE.MeshBasicMaterial).color.setScalar(o.logoLight); }
    const beam = (a: THREE.Vector3, b: THREE.Vector3, w: number, h: number) => { const x = add(new THREE.BoxGeometry(w, h, a.distanceTo(b)), steel, a.clone().lerp(b, 0.5), {reflect: true, shadow: true}); x.lookAt(b); return x; };
    if (!o.pro) {
      beam(W(0, -2.9, 1.0), W(0, 0.55, 3.42), 0.17, 0.2);
      beam(W(0, -3.4, 0.9), W(0, 0.2, 2.95), 0.09, 0.1);
      beam(W(0, 0.5, 3.42), W(0, 1.12, 3.42), 0.16, 0.16);
      for (const s of [-1, 1]) { beam(W(0.05 * s, 0.4, 3.38), W(0.72 * s, 1.13, 3.78), 0.045, 0.045); beam(W(0.05 * s, 0.4, 3.38), W(0.72 * s, 1.13, 3.05), 0.045, 0.045); }
    }
    // glass board, front face at y = 1.2
    const glass = new THREE.MeshPhysicalMaterial({color: '#BFD2EA', roughness: 0.04, metalness: 0, transparent: true, opacity: o.lab ? 0.2 : 0.13, envMapIntensity: 2.2, depthWrite: false, side: THREE.DoubleSide});
    add(new THREE.BoxGeometry(1.8, 1.05, 0.03), glass, W(0, 1.18, 3.425), {reflect: true}).renderOrder = 5;
    const bar = (w: number, h: number, x: number, z: number) => add(new THREE.BoxGeometry(w, h, 0.008), white, W(x, 1.202, z), {reflect: true, shadow: true});
    bar(1.8, 0.05, 0, 3.925); bar(1.8, 0.05, 0, 2.925); bar(0.05, 1.05, -0.875, 3.425); bar(0.05, 1.05, 0.875, 3.425);
    bar(0.59, 0.05, 0, 3.475); bar(0.59, 0.05, 0, 3.075); bar(0.05, 0.45, -0.27, 3.275); bar(0.05, 0.45, 0.27, 3.275);
    // padding on the lower edge and the strip along the top of the board. It is a clock lamp, not a goal lamp: amber while the shot clock shows 0, dark otherwise
    box(1.88, 0.09, 0.1, 0.04, pad, W(0, 1.18, 2.885));
    for (const s of [-1, 1]) box(0.09, 0.4, 0.1, 0.04, pad, W(0.915 * s, 1.18, 3.07));
    this.lamp = new THREE.MeshBasicMaterial();
    for (const [w, h, x, z] of [[1.86, 0.018, 0, 3.962], [0.018, 0.86, -0.915, 3.53], [0.018, 0.86, 0.915, 3.53]] as const) add(new THREE.BoxGeometry(w, h, 0.02), this.lamp, W(x, 1.19, z), {reflect: true});
    this.light(false);

    // the iron hangs from a hinge at the board (y = 1.2): a hit or two hands drop its front edge
    const rim = std('rim', {color: '#E2571E', roughness: 0.34, metalness: 0.35});
    this.iron.position.copy(W(0, RING.hinge, RING.z));
    const L = (x: number, y: number, z: number) => W(x, y - RING.hinge, z - RING.z);
    const parts: THREE.BufferGeometry[] = [];
    const part = (g: THREE.BufferGeometry, p: THREE.Vector3, q?: THREE.Quaternion) => { const x = g.index ? g.toNonIndexed() : g; if (q) x.applyQuaternion(q); x.translate(p.x, p.y, p.z); parts.push(x); };
    part(new THREE.TorusGeometry(RING.centre, RING.tube, 14, 72), L(0, RING.y, RING.z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), Math.PI / 2));
    // breakaway unit: plate on the glass, housing of the spring, bridge to the ring, two braces under it
    part(new RoundedBoxGeometry(0.19, 0.15, 0.016, 2, 0.006), L(0, 1.209, 2.985));
    part(new RoundedBoxGeometry(0.13, 0.085, 0.085, 2, 0.012), L(0, 1.255, 2.985));
    part(new RoundedBoxGeometry(0.15, 0.012, 0.13, 2, 0.005), L(0, 1.285, 3.041));
    const up = new THREE.Vector3(0, 1, 0);
    for (const s of [-1, 1]) {
      const a = L(0.055 * s, 1.275, 2.965), b = L(RING.centre * Math.sin(0.92) * s, RING.y - RING.centre * Math.cos(0.92), 3.043), d = b.clone().sub(a);
      part(new THREE.CylinderGeometry(0.0065, 0.0065, d.length(), 8, 1), a.clone().lerp(b, 0.5), new THREE.Quaternion().setFromUnitVectors(up, d.normalize()));
    }
    // twelve hooks under the tube, one for every loop of the net
    for (let k = 0; k < NET.loops; k++) {
      const a = (2 * Math.PI * k) / NET.loops, g = new THREE.TorusGeometry(0.0085, 0.0021, 5, 8, Math.PI);
      const m = new THREE.Matrix4().makeBasis(W(-Math.sin(a), Math.cos(a), 0), W(0, 0, -1), new THREE.Vector3().crossVectors(W(-Math.sin(a), Math.cos(a), 0), W(0, 0, -1)));
      part(g, L(0.229 * Math.cos(a), RING.y + 0.229 * Math.sin(a), RING.z - 0.0075), new THREE.Quaternion().setFromRotationMatrix(m));
    }
    const body = new THREE.Mesh(mergeGeometries(parts.map((g) => { g.deleteAttribute('uv'); return g; }))!, rim);
    body.layers.enable(1); body.castShadow = true;
    this.iron.add(body);
    group.add(this.iron);

    // net: one mesh, every cord a closed run of rings from knot to knot, so that no joint opens when it bends
    const n = NET.rows * NET.loops * 2, V = STEPS + 1, S = SIDES + 1, geo = new THREE.BufferGeometry(), idx: number[] = [], uv = new Float32Array(n * V * S * 2);
    for (let c = 0; c < n; c++) for (let i = 0; i < V; i++) for (let j = 0; j < S; j++) {
      const a = (c * V + i) * S + j;
      uv[2 * a] = j / SIDES; uv[2 * a + 1] = 9 * (i / STEPS);
      if (i < STEPS && j < SIDES) idx.push(a, a + S, a + 1, a + 1, a + S, a + S + 1);
    }
    geo.setIndex(idx);
    geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    for (const k of ['position', 'normal']) geo.setAttribute(k, new THREE.BufferAttribute(new Float32Array(n * V * S * 3), 3).setUsage(THREE.DynamicDrawUsage));
    const yarn = std('net', {color: '#F6F5F1', roughness: 0.88, map: cordTexture()});
    this.cords = new THREE.Mesh(geo, yarn);
    const ball = new THREE.SphereGeometry(1, 8, 6);
    this.knots = new THREE.InstancedMesh(ball, std('net', {color: '#E9E7DF', roughness: 0.9}), NET.rows * NET.loops);
    for (const m of [this.cords, this.knots]) { m.frustumCulled = false; m.castShadow = true; m.layers.enable(1); group.add(m); }
    this.setNet(0, null, []);

    // shot clock
    const cv = document.createElement('canvas');
    cv.width = 256;
    cv.height = 192;
    const t = new THREE.CanvasTexture(cv);
    t.colorSpace = THREE.SRGBColorSpace;
    this.clock = {tex: t, g: cv.getContext('2d')!, last: ''};
    box(0.66, 0.5, 0.12, 0.03, std('clock', {color: '#0A0D14', roughness: 0.5}), W(0, 0.9, 4.42));
    const lit = new THREE.MeshBasicMaterial({map: t});
    lit.color.setScalar(2.2);
    add(new THREE.PlaneGeometry(0.6, 0.45), lit, W(0, 0.965, 4.42), {reflect: true}).rotation.y = Math.PI;   // towards the court
    beam(W(0, 0.88, 3.45), W(0, 0.88, 4.2), 0.05, 0.05);
  }

  /** net and iron at play time t, driven by the ball and its events */
  setNet(t: number, ball: V3 | null, events: BallEvent[]) {
    const r = netResponse(t, ball, events), ways = netPaths(t, r, STEPS), P = this.cords.geometry.getAttribute('position') as THREE.BufferAttribute, N = this.cords.geometry.getAttribute('normal') as THREE.BufferAttribute;
    const p = P.array as Float32Array, nn = N.array as Float32Array, a = new THREE.Vector3(), b = new THREE.Vector3(), tg = new THREE.Vector3(), n1 = new THREE.Vector3(), n2 = new THREE.Vector3();
    const low = ([x, y, z]: V3) => W(x, y, z - DROP * Math.max(0, 1 - (RING.z - z) / 0.2)), m = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3();
    let o = 0;
    ways.forEach((way, c) => {
      const w = way.map(low);
      for (let i = 0; i <= STEPS; i++) {
        tg.copy(w[Math.min(STEPS, i + 1)]).sub(w[Math.max(0, i - 1)]).normalize();
        n1.set(w[i].x, 0, w[i].z + RING.y);
        n1.addScaledVector(tg, -n1.dot(tg)).normalize();
        n2.crossVectors(tg, n1);
        for (let j = 0; j <= SIDES; j++, o += 3) {
          const f = (2 * Math.PI * j) / SIDES;
          a.copy(n1).multiplyScalar(Math.cos(f)).addScaledVector(n2, Math.sin(f));
          b.copy(w[i]).addScaledVector(a, CORD);
          p[o] = b.x; p[o + 1] = b.y; p[o + 2] = b.z; nn[o] = a.x; nn[o + 1] = a.y; nn[o + 2] = a.z;
        }
      }
      if (c % 2 === 0) {                                      // the knot at the lower end of every other cord: long the way the cords pull
        q.setFromUnitVectors(b.set(0, 1, 0), tg.set(0, -1, 0).lerp(a.copy(w[STEPS]).sub(w[STEPS - 1]).normalize(), 0.4).normalize());
        this.knots.setMatrixAt(c / 2, m.compose(w[STEPS], q, s.set(CORD * 1.75, CORD * 2.5, CORD * 1.75)));
      }
    });
    P.needsUpdate = N.needsUpdate = true;
    this.knots.instanceMatrix.needsUpdate = true;
    this.iron.position.copy(W(r.rim[0], RING.hinge + r.rim[1], RING.z));
    this.iron.rotation.x = r.rim[2] / 0.6;
    this.iron.updateMatrix();
  }

  /** amber strip of the board */
  light(on: boolean) { this.lamp.color.set('#F2A93B').multiplyScalar(on ? 5 : 0.02); }

  setClock(s: string) {
    const c = this.clock;
    if (c.last === s) return;
    c.last = s;
    this.light(s === '0');
    c.g.fillStyle = '#05070C';
    c.g.fillRect(0, 0, 256, 192);
    c.g.fillStyle = '#FFB53A';
    c.g.textAlign = 'center';
    c.g.textBaseline = 'middle';
    c.g.font = '400 168px Anton, Impact, sans-serif';
    c.g.fillText(s, 128, 104);
    c.tex.needsUpdate = true;
  }
}
