// E2A Graphics Engine V2: environments. Original, procedural, instanced: seated crowd that reads as people, LED ribbon and
// courtside boards with E2A text, trusses, lamps, light beams, and a detailed FIBA basket. Six themes as data (ARENAS).
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {staticFile} from 'remotion';
import {LOGO, LOGO_ASPECT} from '../brand.ts';
import {NET, netCords, netKnots, netResponse} from './ball/net';
import type {BallEvent} from './ball/net';
import {patch, rep} from './shader';

export type ArenaCfg = {kind: 'bowl' | 'studio' | 'minimal' | 'lab' | 'hall'; bg: string; bgTop?: string; crowd?: number; seat?: string; step?: string; led?: string; ledText?: string; ledBg?: string; ledK?: number; boards?: boolean; truss?: boolean; wall?: string; accent?: string; phones?: number;
  /** far roof lamps of the bowls: 0 = black roof, 1 = arena with the house lights on */
  roof?: number; roofColor?: string};
export const ARENAS = {
  proArena: {kind: 'bowl', bg: '#070C1A', crowd: 0.86, seat: '#14264D', step: '#1A2238', led: '#F2C14E', ledBg: '#0B1C3D', ledK: 1.6, boards: true, truss: true},
  darkArena: {kind: 'bowl', bg: '#03060D', crowd: 0.9, seat: '#0D1730', step: '#0C1222', led: '#DCE8FF', ledBg: '#050B1A', ledK: 1.25, boards: true, truss: true, phones: 0.05, roof: 0.22, roofColor: '#BFD2FF'},
  tacticalStudio: {kind: 'studio', bg: '#0A1120', bgTop: '#050912', wall: '#111C34', accent: '#F2C14E'},
  minimal: {kind: 'minimal', bg: '#0C1730', bgTop: '#050A16'},
  whiteLab: {kind: 'lab', bg: '#C3CBD6', bgTop: '#D8DEE7', wall: '#C9D0DA', accent: '#C9A24D'},
  corporate: {kind: 'hall', bg: '#0B1530', bgTop: '#070D1C', wall: '#14264B', accent: '#F2C14E', led: '#F2C14E', ledBg: '#0B1C3D', ledK: 1.3, boards: true},
} satisfies Record<string, ArenaCfg>;
export type ArenaName = keyof typeof ARENAS;

const W = (x: number, y: number, z: number) => new THREE.Vector3(x, z, -y); // play metres -> three.js
const std = (key: string, p: THREE.MeshStandardMaterialParameters) => patch(new THREE.MeshStandardMaterial(p), key);
const glow = (hex: string, k: number, p: THREE.MeshBasicMaterialParameters = {}) => { const m = new THREE.MeshBasicMaterial({...p}); m.color.set(hex).multiplyScalar(k); return m; };

let logoTex: THREE.Texture | null = null;
export const loadArenaTextures = async () => {
  if (!logoTex) {
    logoTex = await new THREE.TextureLoader().loadAsync(staticFile(LOGO));
    logoTex.colorSpace = THREE.SRGBColorSpace;
    logoTex.anisotropy = 8;
  }
};

const ledTexture = (text: string, fg: string, bg: string, aspect?: number) => {
  const c = document.createElement('canvas');
  c.width = aspect ? Math.round(160 * aspect) : 4096;
  c.height = 160;
  const g = c.getContext('2d')!;
  g.fillStyle = bg;
  g.fillRect(0, 0, c.width, c.height);
  g.textBaseline = 'middle';
  g.textAlign = 'center';
  const items = text.split('|');
  items.forEach((s, i) => {
    g.font = `400 ${i % 2 ? 92 : 112}px Anton, Impact, sans-serif`;
    g.letterSpacing = '7px';
    g.fillStyle = i % 2 ? '#FFFFFF' : fg;
    g.fillText(s, ((i + 0.5) / items.length) * c.width, 86);
    if (items.length < 2) return;
    g.fillStyle = fg;
    g.fillRect((i / items.length) * c.width - 3, 50, 6, 60);
  });
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = THREE.RepeatWrapping;
  t.anisotropy = 8;
  return t;
};

// ---------------------------------------------------------------- seated person (one merged geometry per LOD and pose)
const part = (g: THREE.BufferGeometry, p: number) => {
  const q = g.index ? g.toNonIndexed() : g;
  q.deleteAttribute('uv');
  q.setAttribute('part', new THREE.BufferAttribute(new Float32Array(q.attributes.position.count).fill(p), 1));
  return q;
};
const limb = (a: number[], b: number[], r0: number, r1: number, seg: number) => {
  const A = new THREE.Vector3(...(a as [number, number, number])), B = new THREE.Vector3(...(b as [number, number, number]));
  const g = new THREE.CylinderGeometry(r1, r0, A.distanceTo(B), seg, 1, false);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize()));
  g.translate((A.x + B.x) / 2, (A.y + B.y) / 2, (A.z + B.z) / 2);
  return g;
};
/** facing +z, seat surface at y = 0.42, metres. parts: 0 skin, 1 shirt, 2 trousers, 3 hair, 4 shoes */
const personGeometry = (pose: number, lod: number) => {
  const s = lod ? 5 : 8, L: THREE.BufferGeometry[] = [];
  const lean = [0.06, 0.24, -0.02, 0.1][pose];
  const sh = [0, 0.98, lean + 0.02];
  const torso = new THREE.CapsuleGeometry(0.155, 0.30, lod ? 2 : 4, lod ? 7 : 12);
  torso.scale(1.18, 1, 0.78);
  torso.rotateX(Math.atan2(lean, 0.5));
  torso.translate(0, 0.72, lean * 0.45);
  L.push(part(torso, 1));
  const neck = limb([0, 0.95, lean], [0, 1.08, lean + 0.02], 0.055, 0.05, s);
  if (!lod) L.push(part(neck, 0));
  const head = new THREE.SphereGeometry(0.105, lod ? 7 : 12, lod ? 5 : 9);
  head.scale(0.86, 1.14, 0.98);
  head.translate(0, 1.17, lean + 0.045);
  L.push(part(head, 0));
  const hair = new THREE.SphereGeometry(0.113, lod ? 7 : 12, lod ? 4 : 6, 0, Math.PI * 2, 0, Math.PI * 0.52);
  hair.scale(0.9, 1.08, 1.0);
  hair.rotateX(-0.42);
  hair.translate(0, 1.185, lean + 0.028);
  L.push(part(hair, 3));
  for (const k of [-1, 1]) {
    L.push(part(limb([0.09 * k, 0.5, 0.02], [0.125 * k, 0.5, 0.44], 0.088, 0.062, s), 2));
    L.push(part(limb([0.125 * k, 0.5, 0.43], [0.13 * k, 0.09, 0.42], 0.058, 0.044, s), 2));
    if (!lod) { const f = new THREE.BoxGeometry(0.085, 0.07, 0.25); f.translate(0.13 * k, 0.045, 0.49); L.push(part(f, 4)); }
    const S = [0.2 * k, sh[1] - 0.05, sh[2]];
    const [E, H] = pose === 1 ? [[0.17 * k, 0.6, 0.36], [0.03 * k, 0.72, 0.5]] // leaning on the knees, hands together
      : pose === 2 ? [[0.29 * k, 1.2, 0.12], [0.2 * k, 1.47, 0.12]] // arms up
        : pose === 3 ? [[0.24 * k, 0.72, 0.2], [0.05 * k, 0.88, 0.36]] // clapping
          : [[0.245 * k, 0.7, 0.1], [0.12 * k, 0.58, 0.33]]; // hands on the lap
    L.push(part(limb(S, E, 0.055, 0.045, s), 1));
    L.push(part(limb(E, H, 0.04, 0.032, s), 0));
    if (!lod) { const h = new THREE.SphereGeometry(0.043, 6, 5); h.translate(H[0], H[1], H[2]); L.push(part(h, 0)); }
  }
  const g = mergeGeometries(L, false)!;
  return g;
};
const rng = (seed: number) => { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
const SHIRTS = ['#0F2450', '#F0EEE8', '#C9A24D', '#23262E', '#5D6B86', '#1B3A78', '#D9D4C8', '#8893A8', '#3A4152', '#A9842F', '#EDEBE5', '#0B1C3D', '#6F7C95', '#B9C3D4'];
const PANTS = ['#1C2130', '#2B3346', '#3E4A63', '#15181F', '#5A5F6B', '#232838'];
const SK = ['#6E4630', '#C48C62', '#8A5636', '#DCAA84', '#50311F', '#B3784F', '#E2B793', '#D2996F'];
const HR = ['#0E0B0A', '#17100C', '#241812', '#3A2618', '#5B4128', '#8A6A40', '#77716A', '#0D0A09'];

/** rounded rectangle around the court, offset outwards by d: point, inward normal and arc length parameterisation */
const bowlPath = (d: number) => {
  const hx = 11.2 + d, hy = 19.4 + d, r = 6 + d, P: {p: THREE.Vector2; n: THREE.Vector2; s: number}[] = [];
  const cs: [number, number, number][] = [[hx - r, hy - r, 0], [-(hx - r), hy - r, 90], [-(hx - r), -(hy - r), 180], [hx - r, -(hy - r), 270]];
  const pts: [THREE.Vector2, THREE.Vector2][] = [];
  for (const [cx, cy, a0] of cs) for (let i = 0; i <= 14; i++) { const a = ((a0 + (i / 14) * 90) * Math.PI) / 180, n = new THREE.Vector2(Math.cos(a), Math.sin(a)); pts.push([new THREE.Vector2(cx, cy).addScaledVector(n, r), n]); }
  pts.push(pts[0]);
  let s = 0;
  const fine: {p: THREE.Vector2; n: THREE.Vector2; s: number}[] = [];
  for (let i = 0; i < pts.length; i++) {
    if (i) s += pts[i][0].distanceTo(pts[i - 1][0]);
    fine.push({p: pts[i][0], n: pts[i][1], s});
  }
  P.push(...fine);
  return {pts: P, len: s, at: (q: number) => {
    let i = 1;
    while (i < P.length - 1 && P[i].s < q) i++;
    const a = P[i - 1], b = P[i], u = (q - a.s) / Math.max(1e-6, b.s - a.s);
    return {p: a.p.clone().lerp(b.p, u), n: a.n.clone().lerp(b.n, u).normalize()};
  }};
};
/** sweep a profile [offset d, height z] along the bowl path (centre of the court = (0, 14)) */
const sweep = (prof: [number, number][]) => {
  const pos: number[] = [], uv: number[] = [], idx: number[] = [];
  const rows = prof.map(([d]) => bowlPath(d));
  const n = rows[0].pts.length;
  prof.forEach(([, z], j) => rows[j].pts.forEach((q) => { pos.push(q.p.x, z, -(q.p.y + 14)); uv.push(q.s / rows[j].len, j / Math.max(1, prof.length - 1)); }));
  for (let j = 0; j < prof.length - 1; j++) for (let i = 0; i < n - 1; i++) { const a = j * n + i, b = a + 1, c = a + n, d = c + 1; idx.push(a, b, c, b, d, c); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  const f = g.toNonIndexed();
  f.computeVertexNormals();
  return f;
};

export type ArenaCtx = {t: number; clip: number; cam: THREE.Vector3; make?: number};
export class Arena {
  group = new THREE.Group();
  private time = {value: 0};
  private camU = {value: new THREE.Vector3()};
  private dim = {value: 1};
  private rim = {value: new THREE.Color(0, 0, 0)};
  private led: THREE.Texture[] = [];
  private boardGlow?: THREE.MeshBasicMaterial;
  /** ceiling parts: not drawn when the camera is above them (they keep showing in the floor reflection) */
  private ceiling: THREE.Object3D[] = [];
  private net!: THREE.InstancedMesh;
  private cords = netCords();
  private iron!: THREE.Group;
  private clock?: {tex: THREE.CanvasTexture; g: CanvasRenderingContext2D; last: string};
  constructor(cfg: ArenaCfg, o: {crowdLight: number; crowdRim?: [string, number]; beams: number; beamColor: string; density: number; focus: [number, number]}) {
    this.dim.value = o.crowdLight;
    if (o.crowdRim) this.rim.value.set(o.crowdRim[0]).multiplyScalar(o.crowdRim[1]);
    this.sky(cfg);
    this.basket(cfg);
    if (cfg.kind === 'bowl') this.bowl(cfg, o.density);
    if (cfg.boards) this.boards(cfg);
    if (cfg.kind === 'studio') this.studio(cfg);
    if (cfg.kind === 'lab' || cfg.kind === 'hall') this.hall(cfg);
    if (cfg.truss || cfg.kind === 'hall') this.rig(cfg);
    if (o.beams > 0) this.beams(o.beams, o.beamColor, o.focus);
    this.group.traverse((x) => { x.matrixAutoUpdate = false; x.updateMatrix(); });
  }

  private add(g: THREE.BufferGeometry, m: THREE.Material, p?: THREE.Vector3, o: {reflect?: boolean; shadow?: boolean} = {}) {
    const x = new THREE.Mesh(g, m);
    if (p) x.position.copy(p);
    if (o.reflect) x.layers.enable(1);
    x.castShadow = !!o.shadow;
    this.group.add(x);
    return x;
  }

  /** background sphere; in the bowls it carries a far roof: rows of lamps with a soft halo and faint beams (large, never aliasing) */
  private sky(c: ArenaCfg) {
    const roof = c.kind === 'bowl' ? c.roof ?? 1 : 0;
    const m = new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false, uniforms: {a: {value: new THREE.Color(c.bg)}, b: {value: new THREE.Color(c.bgTop ?? c.bg)}, k: {value: roof}, lc: {value: new THREE.Color(c.roofColor ?? '#FFE9C8')}},
      vertexShader: 'varying vec3 v; void main(){ v = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
      fragmentShader: `varying vec3 v; uniform vec3 a, b, lc; uniform float k;
        void main(){
          vec3 d = normalize(v); float h = smoothstep(-0.05, 0.75, d.y); vec3 col = mix(a, b, h);
          if (k > 0.0 && d.y > 0.1) {
            const float H = 15.0; vec2 p = d.xz / d.y * H; vec2 cell = vec2(4.2, 7.5);
            vec2 q = floor(p / cell + 0.5) * cell; q = clamp(q, vec2(-25.2, -45.0), vec2(25.2, 45.0));
            vec3 dc = normalize(vec3(q.x, H, q.y)); float r = length(d - dc), dist = length(vec3(q.x, H, q.y));
            float s = max(0.0032, 0.24 / dist);
            float lamp = exp(-r * r / (s * s)), halo = exp(-r / (s * 5.0));
            float inside = smoothstep(29.0, 25.0, abs(p.x)) * smoothstep(50.0, 46.0, abs(p.y));
            float rib = smoothstep(0.5, 0.0, abs(p.y / cell.y - floor(p.y / cell.y + 0.5)) * cell.y - 0.1);
            col += lc * k * (5.5 * lamp + 0.05 * halo + 0.006 * inside * (0.6 + rib));
          }
          gl_FragColor = vec4(col, 1.0); }`});
    const s = this.add(new THREE.SphereGeometry(75, 24, 16), m, W(0, 14, 0));
    s.renderOrder = -10;
    s.frustumCulled = false;
    s.layers.enable(1);
  }

  // -------------------------------------------------------------- basket
  private basket(c: ArenaCfg) {
    const lab = c.kind === 'lab';
    const steel = std('steel', {color: lab ? '#C9CED6' : '#2A3245', roughness: 0.38, metalness: 0.75});
    const pad = std('pad', {color: '#0F2450', roughness: 0.62});
    const white = std('bwhite', {color: '#F4F5F7', roughness: 0.4});
    const g = this.group;
    const box = (w: number, h: number, d: number, r: number, m: THREE.Material, p: THREE.Vector3, rx = 0) => { const x = this.add(new RoundedBoxGeometry(w, h, d, 3, r), m, p, {reflect: true, shadow: true}); x.rotation.x = rx; return x; };
    // base, post and arm (behind the baseline)
    box(1.15, 0.95, 1.7, 0.09, pad, W(0, -3.3, 0.49));
    box(0.5, 1.75, 0.42, 0.06, pad, W(0, -2.62, 1.55), -0.32);
    const beam = (a: THREE.Vector3, b: THREE.Vector3, w: number, h: number) => {
      const x = this.add(new THREE.BoxGeometry(w, h, a.distanceTo(b)), steel, a.clone().lerp(b, 0.5), {reflect: true, shadow: true});
      x.lookAt(b);
      return x;
    };
    beam(W(0, -2.9, 1.0), W(0, 0.55, 3.42), 0.17, 0.2);
    beam(W(0, -3.4, 0.9), W(0, 0.2, 2.95), 0.09, 0.1);
    beam(W(0, 0.5, 3.42), W(0, 1.12, 3.42), 0.16, 0.16);
    for (const s of [-1, 1]) { beam(W(0.05 * s, 0.4, 3.38), W(0.72 * s, 1.13, 3.78), 0.045, 0.045); beam(W(0.05 * s, 0.4, 3.38), W(0.72 * s, 1.13, 3.05), 0.045, 0.045); }
    // glass board: 1.80 x 1.05 m, front face at y = 1.2
    const glass = new THREE.MeshPhysicalMaterial({color: '#BFD2EA', roughness: 0.04, metalness: 0, transparent: true, opacity: lab ? 0.2 : 0.13, envMapIntensity: 2.2, depthWrite: false, side: THREE.DoubleSide});
    const gl = this.add(new THREE.BoxGeometry(1.8, 1.05, 0.03), glass, W(0, 1.18, 3.425), {reflect: true});
    gl.renderOrder = 5;
    const bar = (w: number, h: number, x: number, z: number, m: THREE.Material = white, d = 0.008, y = 1.2) => this.add(new THREE.BoxGeometry(w, h, d), m, W(x, y + 0.002, z), {reflect: true, shadow: true});
    bar(1.8, 0.05, 0, 3.925); bar(1.8, 0.05, 0, 2.925); bar(0.05, 1.05, -0.875, 3.425); bar(0.05, 1.05, 0.875, 3.425);
    bar(0.59, 0.05, 0, 3.475); bar(0.59, 0.05, 0, 3.075); bar(0.05, 0.45, -0.27, 3.275); bar(0.05, 0.45, 0.27, 3.275);
    // padding on the lower edge + light strip (E2A gold when the basket counts)
    box(1.88, 0.09, 0.1, 0.04, pad, W(0, 1.18, 2.885));
    for (const s of [-1, 1]) box(0.09, 0.4, 0.1, 0.04, pad, W(0.915 * s, 1.18, 3.07));
    this.boardGlow = glow('#F2C14E', 0.02);
    for (const [w, h, x, z] of [[1.86, 0.018, 0, 3.962], [0.018, 0.86, -0.915, 3.53], [0.018, 0.86, 0.915, 3.53]] as const) this.add(new THREE.BoxGeometry(w, h, 0.02), this.boardGlow, W(x, 1.19, z), {reflect: true});
    // ring and net
    const rim = std('rim', {color: '#E2571E', roughness: 0.34, metalness: 0.35});
    // the iron hangs from a hinge at the board (y = 1.2), so a hit can drop its front edge
    this.iron = new THREE.Group();
    this.iron.position.copy(W(0, 1.2, 3.05));
    const iron = (g: THREE.BufferGeometry, y: number, z: number) => { const x = new THREE.Mesh(g, rim); x.position.copy(W(0, y - 1.2, z - 3.05)); x.layers.enable(1); x.castShadow = true; this.iron.add(x); return x; };
    iron(new THREE.TorusGeometry(0.234, 0.0095, 10, 48), 1.575, 3.05).rotation.x = Math.PI / 2;
    iron(new THREE.BoxGeometry(0.16, 0.012, 0.16), 1.27, 3.046);
    iron(new THREE.BoxGeometry(0.18, 0.13, 0.02), 1.21, 3.0);
    this.group.add(this.iron);
    this.net = new THREE.InstancedMesh(new THREE.CylinderGeometry(NET.cord * 0.62, NET.cord * 0.62, 1, 5, 1, true), std('net', {color: '#F6F5F1', roughness: 0.85}), this.cords.length);
    this.net.frustumCulled = false;
    this.net.castShadow = true;
    this.net.layers.enable(1);
    this.group.add(this.net);
    this.setNet(0, null, []);
    // shot clock
    const cv = document.createElement('canvas');
    cv.width = 256;
    cv.height = 192;
    const t = new THREE.CanvasTexture(cv);
    t.colorSpace = THREE.SRGBColorSpace;
    this.clock = {tex: t, g: cv.getContext('2d')!, last: ''};
    box(0.66, 0.5, 0.12, 0.03, std('clock', {color: '#0A0D14', roughness: 0.5}), W(0, 0.9, 4.42));
    const face = this.add(new THREE.PlaneGeometry(0.6, 0.45), (() => { const m = new THREE.MeshBasicMaterial({map: t}); m.color.setScalar(2.2); return m; })(), W(0, 0.965, 4.42), {reflect: true});
    face.rotation.y = Math.PI;   // towards the court
    beam(W(0, 0.88, 3.45), W(0, 0.88, 4.2), 0.05, 0.05);
    void g;
  }
  /** net and iron at play time t, driven by the ball and its events (src/gev2/ball/net.ts) */
  setNet(t: number, ball: [number, number, number] | null, events: BallEvent[]) {
    const r = netResponse(t, ball, events), K = netKnots(t, r).map((k) => W(...k)), up = new THREE.Vector3(0, 1, 0), d = new THREE.Vector3(), q = new THREE.Quaternion(), m = new THREE.Matrix4();
    this.cords.forEach(([a, b], i) => {
      d.copy(K[b]).sub(K[a]);
      const L = d.length();
      q.setFromUnitVectors(up, d.multiplyScalar(1 / Math.max(1e-6, L)));
      this.net.setMatrixAt(i, m.compose(K[a].clone().add(K[b]).multiplyScalar(0.5), q, new THREE.Vector3(1, L * 1.03, 1)));
    });
    this.net.instanceMatrix.needsUpdate = true;
    this.iron.position.copy(W(r.rim[0], 1.2 + r.rim[1], 3.05));
    this.iron.rotation.x = r.rim[2] / 0.6;
    this.iron.updateMatrix();
  }
  setClock(s: string) {
    const c = this.clock;
    if (!c || c.last === s) return;
    c.last = s;
    c.g.fillStyle = '#05070C';
    c.g.fillRect(0, 0, 256, 192);
    c.g.fillStyle = '#FFB53A';
    c.g.textAlign = 'center';
    c.g.textBaseline = 'middle';
    c.g.font = '400 168px Anton, Impact, sans-serif';
    c.g.fillText(s, 128, 104);
    c.tex.needsUpdate = true;
  }

  // -------------------------------------------------------------- bowl with a seated crowd
  private bowl(c: ArenaCfg, density: number) {
    const rows = 13, D = 0.84, H0 = 0.55, H = 0.42;
    const step: [number, number][] = [[0, 0], [0, H0]];
    for (let i = 0; i < rows; i++) step.push([(i + 1) * D, H0 + i * H], [(i + 1) * D, H0 + (i + 1) * H]);
    const top = H0 + rows * H, dTop = rows * D;
    step.push([dTop + 0.6, top], [dTop + 0.6, top + 0.6]);
    const upper: [number, number][] = [[dTop + 0.2, top + 1.75], [dTop + 0.2, top + 2.1]];
    const rowsU = 9;
    for (let i = 0; i < rowsU; i++) upper.push([dTop + 0.2 + (i + 1) * 0.8, top + 2.1 + i * 0.55], [dTop + 0.2 + (i + 1) * 0.8, top + 2.1 + (i + 1) * 0.55]);
    const dim = this.dim;
    const stepM = patch(new THREE.MeshStandardMaterial({color: c.step, roughness: 0.9, side: THREE.DoubleSide}), 'step', (sh) => {
      sh.uniforms.uDim = dim;
      sh.fragmentShader = rep('uniform float uDim;\n' + sh.fragmentShader, '#include <opaque_fragment>', 'outgoingLight *= uDim;\n#include <opaque_fragment>');
    });
    this.add(sweep(step), stepM, undefined, {reflect: true});
    this.add(sweep(upper), stepM);
    // E2A gold line on the front wall of the lower deck
    this.add(sweep([[-0.36, H0 + 0.36], [-0.36, H0 + 0.40]]), glow('#F2C14E', 1.7, {side: THREE.DoubleSide}), undefined, {reflect: true});
    this.add(sweep([[-0.32, 0], [-0.32, H0 + 0.44], [-0.24, H0 + 0.44], [-0.24, 0]]), stepM, undefined, {reflect: true});
    // LED ribbon between the decks
    if (c.led) {
      const t = ledTexture(c.ledText ?? 'E2A SPORTS|MORE THAN A GAME|E2A BASKETBALL|MORE THAN A GAME', c.led, c.ledBg ?? '#0B1C3D');
      t.repeat.set(-5, 1);
      this.led.push(t);
      const m = new THREE.MeshBasicMaterial({map: t, side: THREE.DoubleSide});
      m.color.setScalar(c.ledK ?? 1.5);
      this.add(sweep([[dTop + 0.15, top + 0.75], [dTop + 0.15, top + 1.7]]), m, undefined, {reflect: true});
    }
    // people and seats
    const R = rng(20261223);
    type P = {m: THREE.Matrix4; c: THREE.Color[]; ph: number; pose: number; lod: number; sec: number};
    const ppl: P[] = [], seats: {m: THREE.Matrix4; sec: number}[] = [];
    const place = (d: number, z: number, lod: number, dens: number) => {
      const path = bowlPath(d), n = Math.floor(path.len / 0.56);
      for (let i = 0; i < n; i++) {
        const q = (i + 0.5) * 0.56;
        if (Math.floor(q / 0.56) % 17 === 0) continue; // aisle
        const {p, n: nn} = path.at(q);
        const x = p.x, y = p.y + 14;
        const pos = W(x, y, z), yaw = Math.atan2(-nn.x, nn.y);
        const sec = (Math.floor(((Math.atan2(p.y, p.x) / (Math.PI * 2) + 1) % 1) * 12) % 12) + (lod ? 12 : 0);
        const base = new THREE.Matrix4().makeRotationY(yaw).setPosition(pos);
        seats.push({m: base.clone(), sec});
        if (R() > dens) { R(); continue; }
        const s = 0.93 + 0.14 * R();
        const m = new THREE.Matrix4().makeRotationY(yaw + (R() - 0.5) * 0.5).scale(new THREE.Vector3(s, s, s)).setPosition(pos.clone().add(new THREE.Vector3((R() - 0.5) * 0.08, 0, (R() - 0.5) * 0.08)));
        const r = R();
        ppl.push({m, lod, sec, ph: R(), pose: r < 0.5 ? 0 : r < 0.78 ? 1 : r < 0.93 ? 3 : 2, c: [SK[Math.floor(R() * SK.length)], SHIRTS[Math.floor(R() * SHIRTS.length)], PANTS[Math.floor(R() * PANTS.length)], HR[Math.floor(R() * HR.length)]].map((h) => new THREE.Color(h))});
      }
    };
    for (let i = 0; i < rows; i++) place((i + 0.45) * D, H0 + i * H, i < 5 ? 0 : 1, (c.crowd ?? 0.85) * density);
    for (let i = 0; i < rowsU; i++) place(dTop + 0.2 + (i + 0.45) * 0.8, top + 2.1 + i * 0.55, 1, (c.crowd ?? 0.85) * density * 0.8);
    const mat = patch(new THREE.MeshLambertMaterial({color: '#ffffff'}), 'crowd', (sh) => {
      Object.assign(sh.uniforms, {uDim: this.dim, uRim: this.rim, uTime: this.time, uCam: this.camU});
      sh.vertexShader = 'attribute float part; attribute vec3 i0; attribute vec3 i1; attribute vec3 i2; attribute vec3 i3; attribute float iPh; uniform float uTime; uniform vec3 uCam; varying vec3 vC;\n' + sh.vertexShader;
      sh.vertexShader = rep(sh.vertexShader, '#include <begin_vertex>', `#include <begin_vertex>
        vC = part < 0.5 ? i0 : part < 1.5 ? i1 : part < 2.5 ? i2 : part < 3.5 ? i3 : vec3(0.05);
        float up = smoothstep(0.45, 1.1, position.y);
        transformed.x += up * 0.018 * sin(uTime * (1.3 + iPh) + iPh * 40.0);
        transformed.y += up * 0.012 * sin(uTime * (2.1 + iPh * 1.4) + iPh * 70.0);
        if (distance((modelMatrix * instanceMatrix * vec4(0.0, 0.8, 0.0, 1.0)).xyz, uCam) < 3.2) transformed *= 0.0;`);
      sh.fragmentShader = 'uniform float uDim; uniform vec3 uRim; varying vec3 vC;\n' + sh.fragmentShader;
      sh.fragmentShader = rep(sh.fragmentShader, '#include <map_fragment>', '#include <map_fragment>\n diffuseColor.rgb *= vC;');
      sh.fragmentShader = rep(sh.fragmentShader, '#include <opaque_fragment>', `outgoingLight *= uDim;
        float upN = max(dot(normal, (viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz), 0.0);
        outgoingLight += uRim * upN * upN * (0.35 + vC);
        #include <opaque_fragment>`);
    });
    for (let lod = 0; lod < 2; lod++) for (let pose = 0; pose < 4; pose++) {
      const geo = personGeometry(pose, lod);
      for (let sec = 0; sec < 24; sec++) {
        const L = ppl.filter((p) => p.lod === lod && p.pose === pose && p.sec === sec);
        if (!L.length) continue;
        const ig = geo.clone();
        for (let k = 0; k < 4; k++) ig.setAttribute(`i${k}`, new THREE.InstancedBufferAttribute(new Float32Array(L.flatMap((p) => p.c[k].toArray())), 3));
        ig.setAttribute('iPh', new THREE.InstancedBufferAttribute(new Float32Array(L.map((p) => p.ph)), 1));
        const im = new THREE.InstancedMesh(ig, mat, L.length);
        L.forEach((p, i) => im.setMatrixAt(i, p.m));
        im.computeBoundingSphere();
        if (!lod) im.layers.enable(1);
        this.group.add(im);
      }
    }
    // seats: back + cushion
    const sg = mergeGeometries([(() => { const g = new THREE.BoxGeometry(0.47, 0.44, 0.05); g.translate(0, 0.64, -0.23); return g; })(), (() => { const g = new THREE.BoxGeometry(0.46, 0.07, 0.42); g.translate(0, 0.4, 0); return g; })()], false)!;
    const seatM = patch(new THREE.MeshLambertMaterial({color: c.seat}), 'seat', (sh) => {
      Object.assign(sh.uniforms, {uDim: this.dim, uCam: this.camU});
      sh.vertexShader = rep('uniform vec3 uCam;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n if (distance((modelMatrix * instanceMatrix * vec4(0.0, 0.8, 0.0, 1.0)).xyz, uCam) < 3.2) transformed *= 0.0;');
      sh.fragmentShader = rep('uniform float uDim;\n' + sh.fragmentShader, '#include <opaque_fragment>', 'outgoingLight *= uDim;\n#include <opaque_fragment>');
    });
    for (let sec = 0; sec < 24; sec++) {
      const L = seats.filter((s) => s.sec === sec);
      if (!L.length) continue;
      const im = new THREE.InstancedMesh(sg, seatM, L.length);
      L.forEach((s, i) => im.setMatrixAt(i, s.m));
      im.computeBoundingSphere();
      this.group.add(im);
    }
    // phone lights in the dark arena
    if (c.phones) {
      const L = ppl.filter(() => R() < c.phones!);
      const im = new THREE.InstancedMesh(new THREE.SphereGeometry(0.022, 6, 5), glow('#E8F0FF', 5), L.length);
      const m = new THREE.Matrix4(), v = new THREE.Vector3();
      L.forEach((p, i) => { v.set(0.08, 1.02, 0.42).applyMatrix4(p.m); im.setMatrixAt(i, m.makeTranslation(v.x, v.y, v.z)); });
      im.frustumCulled = false;
      this.group.add(im);
    }
  }

  // -------------------------------------------------------------- courtside LED boards
  private boards(c: ArenaCfg) {
    const fg = c.led ?? '#F2C14E', bg = c.ledBg ?? '#0B1C3D';
    const t = ledTexture(c.ledText ?? 'E2A BASKETBALL|MORE THAN A GAME|E2A SPORTS|MORE THAN A GAME', fg, bg);
    const back = std('boardback', {color: '#0A0F1C', roughness: 0.7});
    // word given: one phrase, still, fitted to the board; otherwise the running text
    const board = (a: [number, number], b: [number, number], word?: string) => {
      const L = Math.hypot(b[0] - a[0], b[1] - a[1]), tx = word ? ledTexture(word, fg, bg, L / 0.78) : t.clone();
      if (!word) {
        tx.needsUpdate = true;
        tx.repeat.set(L / 20, 1);
        this.led.push(tx);
      }
      const m = new THREE.MeshBasicMaterial({map: tx});
      m.color.setScalar(c.ledK ?? 1.4);
      const face = this.add(new THREE.PlaneGeometry(L, 0.78), m, W((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.45), {reflect: true});
      const yaw = Math.atan2(b[1] - a[1], b[0] - a[0]); // the readable side is on the right of a -> b
      face.rotation.y = yaw;
      const bk = this.add(new THREE.BoxGeometry(L + 0.04, 0.88, 0.1), back, W((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.44).add(new THREE.Vector3(-Math.sin(yaw) * 0.06, 0, -Math.cos(yaw) * 0.06)), {reflect: true, shadow: false});
      bk.rotation.y = yaw;
    };
    board([-1.35, -2.75], [-7.6, -2.75], c.kind === 'hall' ? 'E2A SPORTS' : 'MORE THAN A GAME');
    board([7.6, -2.75], [1.35, -2.75], 'E2A BASKETBALL');
    board([-10.15, -0.6], [-10.15, 28.5]);
    board([10.15, 28.5], [10.15, -0.6]);
  }

  // -------------------------------------------------------------- studio / lab / hall
  private studio(c: ArenaCfg) {
    const wall = std('swall', {color: c.wall, roughness: 0.85});
    // vertical fins with a light line between them, behind the basket and on both sides
    const fin = new THREE.BoxGeometry(0.5, 7.5, 0.35), n = 26;
    const im = new THREE.InstancedMesh(fin, wall, n * 3), m = new THREE.Matrix4(), lines: THREE.Matrix4[] = [];
    let k = 0;
    const put = (x: number, y: number, r: number) => { im.setMatrixAt(k++, m.makeRotationY(r).setPosition(W(x, y, 3.75))); };
    for (let i = 0; i < n; i++) {
      const u = (i - (n - 1) / 2) * 1.02;
      put(u, -7.2, 0); put(-13.4, u + 6.5, Math.PI / 2); put(13.4, u + 6.5, Math.PI / 2);
      if (i % 5 === 2) { lines.push(new THREE.Matrix4().setPosition(W(u + 0.51, -7.1, 3.75)), new THREE.Matrix4().makeRotationY(Math.PI / 2).setPosition(W(-13.3, u + 7.01, 3.75)), new THREE.Matrix4().makeRotationY(Math.PI / 2).setPosition(W(13.3, u + 7.01, 3.75))); }
    }
    im.layers.enable(1);
    im.frustumCulled = false;
    this.group.add(im);
    const li = new THREE.InstancedMesh(new THREE.BoxGeometry(0.05, 7.2, 0.05), glow(c.accent ?? '#F2C14E', 2.4), lines.length);
    lines.forEach((q, i) => li.setMatrixAt(i, q));
    li.layers.enable(1);
    li.frustumCulled = false;
    this.group.add(li);
    this.softboxes('#FFF6E6', 7);
    this.edge(c.accent ?? '#F2C14E', 2.2);
  }
  /** thin light line around the court island */
  private edge(hex: string, k: number) {
    const m = glow(hex, k), z = 0.02;
    for (const [w, d, x, y] of [[20, 0.05, 0, -2.3], [0.05, 32.8, -10, 14], [0.05, 32.8, 10, 14]] as const) this.add(new THREE.BoxGeometry(w, 0.03, d), m, W(x, y, z), {reflect: true});
  }
  private softboxes(hex: string, k: number) {
    const m = glow(hex, k), fr = std('sbframe', {color: '#11151F', roughness: 0.6});
    for (const x of [-4.2, 4.2]) for (const y of [1.5, 8, 14.5]) {
      const p = this.add(new THREE.PlaneGeometry(3.2, 1.3), m, W(x, y, 9.6));
      p.rotation.x = Math.PI / 2;
      this.ceiling.push(p, this.add(new THREE.BoxGeometry(3.4, 0.22, 1.5), fr, W(x, y, 9.74)));
    }
  }
  private hall(c: ArenaCfg) {
    const lab = c.kind === 'lab';
    const wall = std(lab ? 'labwall' : 'hallwall', {color: c.wall, roughness: lab ? 0.75 : 0.8});
    const back = this.add(new THREE.PlaneGeometry(34, 9), wall, W(0, -7.4, 4.5), {reflect: true});
    void back;
    for (const s of [-1, 1]) { const w = this.add(new THREE.PlaneGeometry(46, 9), wall, W(13.6 * s, 14, 4.5), {reflect: true}); w.rotation.y = (-s * Math.PI) / 2; }
    // ribs / slats
    const slat = new THREE.InstancedMesh(new THREE.BoxGeometry(lab ? 0.09 : 0.07, 9, 0.14), std(lab ? 'labrib' : 'hallslat', {color: lab ? '#DDE3EC' : '#B5854F', roughness: 0.7}), 180), m = new THREE.Matrix4();
    let k = 0;
    for (let i = 0; i < 90; i++) { const u = (i - 44.5) * 0.17; if (Math.abs(u) < 7.65) slat.setMatrixAt(k++, m.makeTranslation(W((lab ? 1.7 : 1) * u, -7.3, 4.5))); }
    slat.count = k;
    slat.frustumCulled = false;
    slat.layers.enable(1);
    this.group.add(slat);
    // horizontal light lines and the logo sign
    const line = glow(lab ? '#FFFFFF' : (c.accent ?? '#F2C14E'), lab ? 1.5 : 2.6);
    this.add(new THREE.BoxGeometry(33, 0.06, 0.06), line, W(0, -7.15, 5.9), {reflect: true});
    for (const s of [-1, 1]) this.add(new THREE.BoxGeometry(0.06, 0.06, 45), line, W(13.45 * s, 14, 5.9), {reflect: true});
    if (logoTex) {
      const p = this.add(new THREE.PlaneGeometry(3.6, 3.6 / LOGO_ASPECT), new THREE.MeshBasicMaterial({map: logoTex, transparent: true, depthWrite: false}), W(-5.1, -7.05, 3.8), {reflect: true});
      p.renderOrder = 2;
    }
    this.softboxes(lab ? '#FFFFFF' : '#FFF4E0', lab ? 2.4 : 6);
  }

  // -------------------------------------------------------------- trusses and lamps
  private rig(_c: ArenaCfg) {
    const metal = std('truss', {color: '#1B2233', roughness: 0.5, metalness: 0.6});
    const bars: THREE.BufferGeometry[] = [];
    const bar = (a: THREE.Vector3, b: THREE.Vector3, r = 0.03) => { const g = new THREE.CylinderGeometry(r, r, a.distanceTo(b), 5, 1, true); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize())); g.translate((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2); bars.push(g); };
    const Z = 11.2, S = 0.42;
    const truss = (a: [number, number], b: [number, number]) => {
      const L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.round(L / 0.9), nx = -(b[1] - a[1]) / L, ny = (b[0] - a[0]) / L;
      const at = (i: number, s: number, z: number) => W(a[0] + ((b[0] - a[0]) * i) / n + (nx * s * S) / 2, a[1] + ((b[1] - a[1]) * i) / n + (ny * s * S) / 2, Z + z);
      for (const [s, z] of [[-1, 0], [1, 0], [0, S]] as const) bar(at(0, s, z), at(n, s, z), 0.035);
      for (let i = 0; i < n; i++) { bar(at(i, -1, 0), at(i + 1, 0, S), 0.018); bar(at(i, 0, S), at(i + 1, 1, 0), 0.018); }
    };
    truss([-9, -3], [9, -3]); truss([-9, 14], [9, 14]); truss([-9, -3], [-9, 30]); truss([9, -3], [9, 30]); truss([-9, 5.5], [9, 5.5]);
    this.ceiling.push(this.add(mergeGeometries(bars, false)!, metal));
    const lamp = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.17, 0.12, 0.3, 12), std('lamp', {color: '#0D111B', roughness: 0.5}), 40), face = new THREE.InstancedMesh(new THREE.CircleGeometry(0.15, 16), glow('#FFF4DF', 9), 40), m = new THREE.Matrix4();
    let k = 0;
    for (const y of [-3, 5.5, 14]) for (let i = 0; i < 9; i++) { const p = W(-8 + 2 * i, y, Z - 0.28); lamp.setMatrixAt(k, m.makeTranslation(p)); face.setMatrixAt(k, m.makeRotationX(Math.PI / 2).setPosition(p.clone().add(new THREE.Vector3(0, -0.16, 0)))); k++; }
    lamp.count = face.count = k;
    lamp.frustumCulled = face.frustumCulled = false;
    face.layers.enable(1);
    this.group.add(lamp, face);
    this.ceiling.push(lamp, face);
  }
  private beams(k: number, hex: string, focus: [number, number]) {
    const H = 11, g = new THREE.CylinderGeometry(0.16, 1.75, H, 28, 1, true);
    g.translate(0, -H / 2, 0);
    const m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: {c: {value: new THREE.Color(hex)}, k: {value: 0.16 * k}},
      vertexShader: 'varying vec3 n; varying vec3 v; varying float h; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); n = normalize(normalMatrix * normal); v = normalize(-mv.xyz); h = -position.y / 11.0; gl_Position = projectionMatrix * mv; }',
      fragmentShader: 'varying vec3 n; varying vec3 v; varying float h; uniform vec3 c; uniform float k; void main(){ float e = pow(clamp(abs(dot(normalize(n), normalize(v))), 0.0, 1.0), 2.2); float a = e * k * pow(clamp(1.0 - h, 0.0, 1.0), 1.3) * smoothstep(0.0, 0.04, h); gl_FragColor = vec4(c * a, 1.0); }'});
    const F = W(focus[0], focus[1], 0);
    for (const [x, y] of [[-8, -3], [-4, -3], [4, -3], [8, -3], [-8, 5.5], [8, 5.5]]) {
      const b = this.add(g, m, W(x, y, 10.8));
      const dir = F.clone().add(new THREE.Vector3(x * 0.35, 0, -(y - focus[1]) * 0.25)).sub(b.position).normalize();
      b.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), dir);
      b.renderOrder = 20;
    }
  }

  update(c: ArenaCtx) {
    this.time.value = c.clip;
    this.camU.value.copy(c.cam);
    for (const o of this.ceiling) if (c.cam.y > 8.6) o.layers.disable(0); else o.layers.enable(0);
    for (const t of this.led) t.offset.x = (c.clip * 0.022) % 1;
    const a = c.make === undefined ? -1 : c.t - c.make;
    this.boardGlow?.color.set('#F2C14E').multiplyScalar(a >= 0 && a < 1.6 ? 7 * (1 - a / 1.6) : 0.02);
  }
}
