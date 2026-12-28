// E2A Graphics Engine V2: environments. Original, procedural, instanced: seated crowd that reads as people, LED ribbon and
// courtside boards with E2A text, trusses, lamps, light beams, and a detailed FIBA basket. Six themes as data (ARENAS).
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {staticFile} from 'remotion';
import {brand} from './brandTheme';
import {Basket} from './ball/basket';
import type {BallEvent} from './ball/net';
import {patch, rep, smooth} from './shader';
import type {TrainingCfg} from './TrainingHall';
import {TrainingHall} from './TrainingHall';

export type ArenaCfg = {kind: 'bowl' | 'studio' | 'minimal' | 'lab' | 'hall' | 'training'; /** what the training facility looks like (TrainingHall.ts) */ training?: TrainingCfg; bg: string; bgTop?: string; crowd?: number; seat?: string; step?: string; led?: string; ledText?: string; ledBg?: string; ledK?: number; boards?: boolean; truss?: boolean; wall?: string; accent?: string; phones?: number;
  /** far roof lamps of the bowls: 0 = black roof, 1 = arena with the house lights on */
  roof?: number; roofColor?: string;
  /** what makes a bowl a real house: tunnels beside the basket, table side with benches, photographers, TV cameras, cube, banners */
  house?: boolean;
  /** studio: distance of the side walls (default 13.4): farther out for a camera that looks from the sideline across the whole floor */
  side?: number;
  /** studio: light that climbs the walls (1 = default, 0 = the black walls of V2) */
  wash?: number;
  /** V2.1: how calm the people in the stands are: [colour taken out, contrast taken out (both 0..1), light]. Without it they are as sharp and as colourful as the players and win the eye from above */
  quiet?: [number, number, number];
  /** the first rows also in the mirror of the boards (always so in arenas without `quiet`) */
  mirrorCrowd?: boolean;
  /** false = a set without a basket (portraits) */
  basket?: boolean;
  /** true = a second basket at the other end (full-court drills). Its net does not move; default off: every older film looks the same */
  basket2?: boolean;
  /** V3: `pro` = the stand of a professional portable basket: lettering, plates, bolts, gas spring, lamps in the glass (ball/stand.ts) */
  hoop?: 'pro';
  /** V3: 1 = shoulders that rise to the neck, a hairline where it belongs and hair that takes light in the first rows; benches of players in warm-up tops who watch
   *  the ball and sit as they like. Without it a dark bench is a row of heads on sticks (EXPERIMENT_LOG_V3_PEOPLE.md) */
  people?: number};
export const ARENAS = {
  proArena: {kind: 'bowl', bg: '#070C1A', crowd: 0.86, seat: '#14264D', step: '#1A2238', led: '#F2C14E', ledBg: '#0B1C3D', ledK: 1.6, boards: true, truss: true, house: true},
  darkArena: {kind: 'bowl', bg: '#03060D', crowd: 0.9, seat: '#0D1730', step: '#0C1222', led: '#DCE8FF', ledBg: '#050B1A', ledK: 1.25, boards: true, truss: true, phones: 0.05, roof: 0.35, roofColor: '#BFD2FF', house: true},
  tacticalStudio: {kind: 'studio', bg: '#0A1120', bgTop: '#050912', wall: '#111C34', accent: '#F2C14E'},
  /** the house of signatureV2 and cinematic3d: boards a little quieter, so that they never win against a graphic */
  homeCourt: {kind: 'bowl', bg: '#080E1E', crowd: 0.88, seat: '#14264D', step: '#1A2238', led: '#EDBB4C', ledBg: '#0B1C3D', ledK: 1.2, boards: true, truss: true, roof: 0.85, house: true},
  /** V2.1. The same house for the two final profiles: roof lamps calmer (they compete with the ball in low shots), boards a step quieter; `teachingHall` = the house during a lesson:
   *  stands dim but there, boards as dark as the walls */
  gameHall: {kind: 'bowl', bg: '#0A1226', crowd: 0.9, seat: '#1A2F5C', step: '#26304A', led: '#EDBB4C', ledBg: '#0B1C3D', ledK: 1.05, boards: true, truss: true, roof: 0.6, house: true, quiet: [0.32, 0.24, 0.90]},
  /** Coaching Lab V004, world A: gameHall on the night of a big game. Full house whose people may be seen (V3 people, nearly their own colours and contrast), more lamps under the roof, a few phones, professional stand */
  matchNight: {kind: 'bowl', bg: '#070D1C', crowd: 1.0, seat: '#1A2F5C', step: '#26304A', led: '#F2C14E', ledBg: '#0B1C3D', ledK: 1.25, boards: true, truss: true, roof: 0.95, roofColor: '#FFF0D6', house: true, quiet: [0.12, 0.06, 1.12], phones: 0.02, hoop: 'pro'},
  teachingHall: {kind: 'bowl', quiet: [0.55, 0.46, 0.80], bg: '#0E1830', crowd: 0.8, seat: '#1E3160', step: '#34436A', led: '#C9A24D', ledBg: '#10244A', ledK: 0.62, boards: true, truss: true, roof: 0.35, house: true},
  nightHouse: {kind: 'bowl', bg: '#040813', crowd: 0.92, seat: '#0D1730', step: '#0C1222', led: '#E9C46A', ledBg: '#071229', ledK: 0.95, boards: true, truss: true, phones: 0.015, roof: 0.4, roofColor: '#FFE3B8', house: true},
  /** one quiet navy room */
  drawingRoom: {kind: 'studio', bg: '#0C1426', bgTop: '#070C18', wall: '#15223F', accent: '#8F7534'},
  minimal: {kind: 'minimal', bg: '#0C1730', bgTop: '#050A16'},
  whiteLab: {kind: 'lab', bg: '#C3CBD6', bgTop: '#D8DEE7', wall: '#C9D0DA', accent: '#C9A24D'},
  corporate: {kind: 'hall', bg: '#0B1530', bgTop: '#070D1C', wall: '#14264B', accent: '#F2C14E', led: '#F2C14E', ledBg: '#0B1C3D', ledK: 1.3, boards: true},
  /** iSPORTCOACH prototype: matchNight in the client's colours (LED orange on deep petrol); the words come from brandTheme.ts */
  iscNight: {kind: 'bowl', bg: '#06141C', crowd: 1.0, seat: '#0D3346', step: '#1D3440', led: '#FE6A00', ledBg: '#032E40', ledK: 1.2, boards: true, truss: true, roof: 0.95, roofColor: '#FFF0D6', house: true, quiet: [0.12, 0.06, 1.12], phones: 0.02, hoop: 'pro'},
  /** iSPORTCOACH, the house during the lesson (teachingHall in petrol) */
  iscTeach: {kind: 'bowl', quiet: [0.55, 0.46, 0.80], bg: '#0A1E28', crowd: 0.8, seat: '#123C50', step: '#26404C', led: '#FE6A00', ledBg: '#05303F', ledK: 0.62, boards: true, truss: true, roof: 0.35, house: true},
  /** Coaching Lab, world B: a performance centre with one practice court (TrainingHall.ts) */
  trainingHall: {kind: 'training', bg: '#BDBFC0', bgTop: '#C3C5C6', basket2: true, hoop: 'pro', training: {}},
} satisfies Record<string, ArenaCfg>;
export type ArenaName = keyof typeof ARENAS;

const W = (x: number, y: number, z: number) => new THREE.Vector3(x, z, -y); // play metres -> three.js
const std = (key: string, p: THREE.MeshStandardMaterialParameters) => patch(new THREE.MeshStandardMaterial(p), key);
const glow = (hex: string, k: number, p: THREE.MeshBasicMaterialParameters = {}) => { const m = new THREE.MeshBasicMaterial({...p}); m.color.set(hex).multiplyScalar(k); return m; };

let logoTex: THREE.Texture | null = null, logoOf = '';
/** width / height of the logo of the current brand (brandTheme.ts) */
const LA = () => brand().aspect;
/** display face of the house lettering: Anton for E2A, the brand's own face when it brings one */
const FACE = () => (brand().font ? `'${brand().font}', Anton, Impact, sans-serif` : 'Anton, Impact, sans-serif');
export const loadArenaTextures = async () => {
  const B = brand();
  if (B.fontFile && B.font && ![...document.fonts].some((f) => f.family === B.font)) { const f = new FontFace(B.font, `url(${staticFile(B.fontFile)})`, {weight: '400'}); await f.load(); document.fonts.add(f); }
  if (!logoTex || logoOf !== B.logo) {
    logoOf = B.logo;
    logoTex = await new THREE.TextureLoader().loadAsync(staticFile(B.logo));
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
    g.font = `400 ${i % 2 ? 92 : 112}px ${FACE()}`;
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

/** tunnels in the lower stand, left and right of the basket: centre x, width, height */
const PORTAL = {x: 5.3, w: 2.7, h: 2.35};
const canvasTexture = (w: number, h: number, f: (g: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  f(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
};
/** corridor in one-point perspective: navy walls, light panels, warm light at the end */
const tunnelTexture = () => canvasTexture(512, 446, (g) => {
  g.fillStyle = '#0A1226';
  g.fillRect(0, 0, 512, 446);
  const vx = 256, vy = 205, at = (x: number, y: number, k: number): [number, number] => [vx + (x - vx) * k, vy + (y - vy) * k];
  const quad = (P: [number, number][], fill: string) => { g.fillStyle = fill; g.beginPath(); P.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.fill(); };
  for (let i = 0; i < 7; i++) {
    const a = 1 / (1 + i * 0.55), b = 1 / (1 + (i + 1) * 0.55), k = 1.15 + i * 0.16;
    const mix = (r: number, gg: number, bb: number) => `rgb(${r * k},${gg * k},${bb * k})`;
    quad([at(0, 0, a), at(0, 446, a), at(0, 446, b), at(0, 0, b)], mix(30, 46, 84));
    quad([at(512, 0, a), at(512, 446, a), at(512, 446, b), at(512, 0, b)], mix(24, 38, 72));
    quad([at(0, 0, a), at(512, 0, a), at(512, 0, b), at(0, 0, b)], mix(14, 20, 38));
    quad([at(0, 446, a), at(512, 446, a), at(512, 446, b), at(0, 446, b)], mix(78, 72, 70));
    const m = (a * 2 + b) / 3, n = (a + b * 2) / 3;
    quad([at(170, 0, m), at(342, 0, m), at(342, 0, n), at(170, 0, n)], `rgba(255,236,200,${0.55 + 0.06 * i})`);
    quad([at(0, 190, a), at(0, 206, a), at(0, 206, b), at(0, 190, b)], '#7A6536');
    quad([at(512, 190, a), at(512, 206, a), at(512, 206, b), at(512, 190, b)], '#6B5628');
  }
  const e = g.createRadialGradient(vx, vy, 8, vx, vy, 230);
  e.addColorStop(0, 'rgba(255,226,172,0.95)');
  e.addColorStop(0.35, 'rgba(255,205,130,0.35)');
  e.addColorStop(1, 'rgba(255,190,110,0)');
  g.fillStyle = e;
  g.fillRect(0, 0, 512, 446);
});
const fitText = (g: CanvasRenderingContext2D, s: string, x: number, y: number, px: number, w: number) => { g.font = `400 ${px}px ${FACE()}`; const k = Math.min(1, w / g.measureText(s).width); g.font = `400 ${Math.floor(px * k)}px ${FACE()}`; g.fillText(s, x, y); };
const drawLogo = (g: CanvasRenderingContext2D, x: number, y: number, w: number) => {
  if (!logoTex) return;
  let h = w / LA();
  const P = brand().logoPlate;
  if (P) {                                                  // a logo with dark parts stands on a light plate on dark paint (brandTheme.ts)
    const m = 0.1 * w, r = 0.12 * w;
    g.fillStyle = P; g.beginPath(); g.roundRect(x - w / 2 - m, y - h / 2 - m, w + 2 * m, h + 2 * m, r); g.fill();
  }
  g.drawImage(logoTex.image as CanvasImageSource, x - w / 2, y - h / 2, w, h);
};
/** hanging banner: lines of text, or the logo */
const bannerTexture = (text: string, navy: boolean) => canvasTexture(384, 768, (g) => {
  g.fillStyle = navy ? brand().deep : brand().accent;
  g.fillRect(0, 0, 384, 768);
  g.strokeStyle = navy ? brand().accent : brand().deep;
  g.lineWidth = 8;
  g.strokeRect(18, 18, 348, 732);
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  if (!text) { drawLogo(g, 192, 384, brand().logoPlate ? 230 : 320); return; }
  g.fillStyle = navy ? brand().light : brand().deep;
  const L = text.split('|');
  L.forEach((s, i) => fitText(g, s, 192, 384 + (i - (L.length - 1) / 2) * 170, 170, 290));
});
const cubeTexture = () => canvasTexture(1024, 604, (g) => {
  const b = g.createLinearGradient(0, 0, 0, 604);
  b.addColorStop(0, brand().logoPlate ? brand().deep : '#13306A');
  b.addColorStop(1, brand().logoPlate ? '#0A1A24' : '#081530');
  g.fillStyle = b;
  g.fillRect(0, 0, 1024, 604);
  drawLogo(g, 512, 262, brand().logoPlate ? 300 : 440);
  g.fillStyle = brand().accent;
  g.fillRect(0, 508, 1024, 96);
  g.fillStyle = brand().logoPlate ? '#FFFFFF' : brand().deep;
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  fitText(g, brand().cube, 512, 560, 74, 940);
});

// ---------------------------------------------------------------- seated person (one merged geometry per LOD and pose)
/** p = colour slot, arm = -1 / 1 for the hand of each side (they clap and wave; the forearm goes from 0 to that), 10 + depth of its centre for the head
 *  (it turns), 0 for the rest */
const part = (g: THREE.BufferGeometry, p: number, arm = 0) => {
  const q = g.index ? g.toNonIndexed() : g, n = q.attributes.position.count;
  q.deleteAttribute('uv');
  q.setAttribute('part', new THREE.BufferAttribute(new Float32Array(n).fill(p), 1));
  q.setAttribute('arm', new THREE.BufferAttribute(new Float32Array(n).fill(arm), 1));
  return q;
};
/** open: no end caps, where both ends lie inside other parts */
const limb = (a: number[], b: number[], r0: number, r1: number, seg: number, open = false) => {
  const A = new THREE.Vector3(...(a as [number, number, number])), B = new THREE.Vector3(...(b as [number, number, number]));
  const g = new THREE.CylinderGeometry(r1, r0, A.distanceTo(B), seg, 1, open);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize()));
  g.translate((A.x + B.x) / 2, (A.y + B.y) / 2, (A.z + B.z) / 2);
  return g;
};
/** a flat hand in the direction of the forearm */
const hand = (E: number[], H: number[]) => {
  const d = new THREE.Vector3(H[0] - E[0], H[1] - E[1], H[2] - E[2]).normalize(), g = new THREE.SphereGeometry(0.043, 7, 5).scale(0.95, 1.65, 0.62);
  return g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d)).translate(H[0] + d.x * 0.035, H[1] + d.y * 0.035, H[2] + d.z * 0.035);
};
/** the forearm swings about its elbow: `arm` grows from 0 at the elbow to 1 at the wrist, so it never comes off the upper arm */
const swing = (g: THREE.BufferGeometry, E: number[], H: number[]) => {
  const p = g.attributes.position, a = g.attributes.arm as THREE.BufferAttribute, d = [H[0] - E[0], H[1] - E[1], H[2] - E[2]], n = d[0] * d[0] + d[1] * d[1] + d[2] * d[2];
  for (let i = 0; i < p.count; i++) a.setX(i, a.getX(i) * Math.min(1, Math.max(0, ((p.getX(i) - E[0]) * d[0] + (p.getY(i) - E[1]) * d[1] + (p.getZ(i) - E[2]) * d[2]) / n)));
  return g;
};
/** a capsule has round shoulders: broader at the top, narrower at the waist (h = half height of the straight part and cap) */
const shoulders = (g: THREE.BufferGeometry, h: number) => {
  const p = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) { const k = Math.min(1, Math.max(0, p.getY(i) / h * 0.5 + 0.5)); p.setX(i, p.getX(i) * (0.92 + 0.24 * k)); }
};
/** head and hair of a spectator with its centre at height y and depth z. Near ones have a jaw, ears and a nose, and their hair lies outside of the
 *  skull all round, so the hairline is a line and not the saw of two spheres that cut each other */
const headParts = (y: number, z: number, lod: number, v3 = false) => {
  const head = new THREE.SphereGeometry(0.105, lod ? 7 : 12, lod ? 5 : 10), hair = new THREE.SphereGeometry(0.113, lod ? 7 : 12, lod ? 4 : 6, 0, Math.PI * 2, 0, Math.PI * (lod ? 0.52 : 0.55));
  head.scale(0.86, 1.14, 0.98);
  hair.scale(lod ? 0.9 : v3 ? 0.91 : 0.88, v3 && !lod ? 1.13 : 1.08, lod ? 1.0 : v3 ? 1.06 : 1.03);
  hair.rotateX(lod ? -0.42 : v3 ? -0.60 : -0.72);
  hair.translate(0, lod ? 0.015 : 0.012, lod ? -0.017 : -0.006);
  const L: THREE.BufferGeometry[] = [head];
  if (!lod) {
    const p = head.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) {
      const t = Math.min(1, Math.max(0, -p.getY(i) / 0.12)), f = p.getZ(i) > 0 ? 1 : 0;                       // 0 at the eyes, 1 at the chin
      p.setXYZ(i, p.getX(i) * (1 - 0.30 * t * t), p.getY(i) * (1 - 0.05 * t), p.getZ(i) * (f ? 0.95 : 1 - 0.34 * t) + 0.013 * t * f);
    }
    for (const k of [-1, 1]) L.push(new THREE.SphereGeometry(0.026, 5, 3).scale(0.45, 1.15, 0.8).translate(0.088 * k, -0.012, -0.008));
    const nose = new THREE.ConeGeometry(0.015, 0.046, 4).rotateX(-0.26).translate(0, -0.020, 0.098), q = nose.attributes.position, m = nose.attributes.normal;
    for (let i = 0; i < q.count; i++) { const v = new THREE.Vector3(q.getX(i) * 28, 0.1, 1).normalize(); m.setXYZ(i, v.x, v.y, v.z); }      // lit like the face it stands on
    L.push(nose);
  }
  return [...L.map((g) => part(g.translate(0, y, z), 0, 10 + z)), part(hair.translate(0, y, z), 3, 10 + z)];
};
/** V3: the shoulders of a person: a bar from joint to joint and the muscle that runs down from the neck, under the shirt. A capsule alone ends in a dome 30 cm wide
 *  and the neck stands on it like a stick. y = height of the joints */
const yoke = (y: number, z: number) => mergeGeometries([limb([-0.158, y, z], [0.158, y, z], 0.060, 0.060, 10), new THREE.CylinderGeometry(0.056, 0.128, 0.052, 14, 1, true).scale(1.1, 1, 0.74).translate(0, y + 0.069, z),
  ...[-1, 1].map((k) => new THREE.SphereGeometry(0.060, 10, 6).translate(0.158 * k, y, z))].map((g) => { const q = g.index ? g.toNonIndexed() : g; q.deleteAttribute('uv'); return q; }), false)!;
/** a spectator who gets up: his upper body goes this much higher and this much forward */
const UP = {y: 0.48, z: 0.24};
/** facing +z, seat surface at y = 0.42, metres. parts: 0 skin (0.25 forearm: a long sleeve for most people), 1 shirt, 2 trousers, 3 hair, 4 shoes.
 *  poses: 0 hands on the lap, 1 leaning on the knees, 2 arms up, 3 clapping, 4 one fist up, 5 arms crossed, leaning back.
 *  up = the same person (same vertices, same order) on his feet in front of the seat, arms up or clapping over the head: where he goes after a basket */
const personGeometry = (pose: number, lod: number, up = false, v3 = false) => {
  const s = lod ? 5 : 8, L: THREE.BufferGeometry[] = [];
  const lean = up ? 0 : [0.06, 0.24, -0.02, 0.1, 0.05, -0.06][pose];
  const sh = [0, 0.98, lean + 0.02], T = (g: THREE.BufferGeometry) => (up ? g.translate(0, UP.y, UP.z) : g);
  const torso = new THREE.CapsuleGeometry(0.155, 0.30, lod ? 2 : 4, lod ? 7 : 12);
  torso.scale(1.18, 1, 0.78);
  shoulders(torso, 0.24);
  torso.rotateX(Math.atan2(lean, 0.5));
  torso.translate(0, 0.72, lean * 0.45);
  L.push(part(T(torso), 1));
  const neck = limb([0, 0.95, lean], [0, 1.08, lean + 0.02], 0.055, 0.05, s, true);
  if (!lod) L.push(part(T(neck), 0));
  if (!lod && v3) L.push(part(T(yoke(0.972, lean + 0.008)), 1));
  L.push(...headParts(1.17, lean + 0.045, lod, v3).map((g) => T(g) as typeof g));
  for (const k of [-1, 1]) {
    const hip = up ? [0.09 * k, 0.98, UP.z] : [0.09 * k, 0.5, 0.02], kn = up ? [0.115 * k, 0.53, UP.z + 0.09] : [0.125 * k, 0.5, 0.44];
    L.push(part(limb(hip, kn, 0.088, 0.062, s), 2));
    L.push(part(limb(up ? kn : [0.125 * k, 0.5, 0.43], [0.13 * k, 0.09, up ? 0.36 : 0.42], 0.058, 0.044, s, !lod), 2));
    if (!lod) { const f = new THREE.BoxGeometry(0.085, 0.07, 0.25); f.translate(0.13 * k, 0.045, 0.49); L.push(part(f, 4)); }
    const S = [0.168 * k, sh[1] - (v3 && !lod ? 0.018 : 0.035), sh[2]];
    const [E, H] = up ? (pose % 2 ? [[0.27 * k, 1.06, 0.2], [0.05 * k, 1.3, 0.26]] : [[0.29 * k, 1.2, 0.1], [0.19 * k, 1.47, 0.13]]) // on his feet: clapping high, or both arms up
      : pose === 1 ? [[0.17 * k, 0.6, 0.36], [0.03 * k, 0.72, 0.5]] // leaning on the knees, hands together
      : pose === 2 ? [[0.29 * k, 1.2, 0.12], [0.2 * k, 1.47, 0.12]] // arms up
        : pose === 3 ? [[0.24 * k, 0.72, 0.2], [0.05 * k, 0.88, 0.36]] // clapping
          : pose === 4 && k > 0 ? [[0.3, 1.12, 0.14], [0.24, 1.4, 0.2]] // one fist up
            : pose === 5 ? [[0.26 * k, 0.72, 0.08], [-0.06 * k, 0.77 + 0.03 * k, 0.21]] // arms crossed
              : [[0.245 * k, 0.7, 0.1], [0.12 * k, 0.58, 0.33]]; // hands on the lap
    const arm = up || pose === 3 || pose === 2 || (pose === 4 && k > 0) ? k : 0;
    if (lod) L.push(part(T(limb(S, E, 0.055, 0.045, s)), 1));
    else { const M = S.map((v, i) => v + 0.6 * (E[i] - v)); L.push(part(T(limb(S, M, 0.057, 0.055, s)), 1), part(T(limb(M, E, 0.043, 0.041, s, true)), 0.25)); }      // a short sleeve ends above the elbow
    L.push(T(swing(part(limb(E, H, lod ? 0.04 : 0.043, 0.032, s, !lod), 0.25, arm), E, H)) as THREE.BufferGeometry<THREE.NormalBufferAttributes>);
    if (!lod) L.push(part(T(hand(E, H)), 0, arm));
  }
  const g = mergeGeometries(L, false)!;
  return g;
};
/** standing, 1.80 m, facing +z. arms: 0 crossed (staff, camera crew, coaches), 1 clapping, 2 both up (people in the stands) */
const standingGeometry = (arms = 0, lod = 0, v3 = false) => {
  const L: THREE.BufferGeometry[] = [], s = lod ? 5 : 8;
  const torso = new THREE.CapsuleGeometry(0.16, 0.34, lod ? 2 : 4, lod ? 7 : 12);
  torso.scale(1.16, 1, 0.78);
  shoulders(torso, 0.26);
  torso.translate(0, 1.2, 0);
  L.push(part(torso, 1));
  if (!lod) L.push(part(limb([0, 1.44, 0], [0, 1.58, 0.02], 0.056, 0.05, s), 0));
  if (!lod && v3) L.push(part(yoke(1.452, 0), 1));
  L.push(...headParts(1.67, 0.03, lod, v3));
  for (const k of [-1, 1]) {
    L.push(part(limb([0.09 * k, 0.98, 0], [0.11 * k, 0.52, 0.02], 0.09, 0.066, s), 2), part(limb([0.11 * k, 0.53, 0.02], [0.12 * k, 0.09, -0.01], 0.062, 0.045, s), 2));
    if (!lod) { const f = new THREE.BoxGeometry(0.09, 0.07, 0.26); f.translate(0.12 * k, 0.045, 0.05); L.push(part(f, 4)); }
    const [E, H] = arms === 1 ? [[0.25 * k, 1.2, 0.14], [0.04 * k, 1.36, 0.33]] : arms === 2 ? [[0.3 * k, 1.66, 0.06], [0.22 * k, 1.95, 0.1]] : [[0.25 * k, 1.15, 0.08], [-0.05 * k, 1.2 + 0.03 * k, 0.19]];
    L.push(part(limb([0.168 * k, 1.43, 0], E, 0.058, 0.046, s), 1), swing(part(limb(E, H, 0.042, 0.034, s), arms ? 0.25 : 1, arms ? k : 0), E, H));
  }
  return mergeGeometries(L, false)!;
};
/** hd = how far the head is turned to the play, radians */
type Person = {m: THREE.Matrix4; c: THREE.Color[]; ph: number; hd?: number};
/** x, y, z of every vertex of the same person on his feet with his arms up, and how far it swings with the forearm */
const cheerOf = (g: THREE.BufferGeometry, up: THREE.BufferGeometry) => {
  const p = up.attributes.position, a = up.attributes.arm, n = p.count, d = new Float32Array(4 * n);
  if (n !== g.attributes.position.count) throw new Error('gev2: a spectator changed his vertices while getting up');
  for (let i = 0; i < n; i++) { const w = a.getX(i); d.set([p.getX(i), p.getY(i), p.getZ(i), Math.abs(w) > 5 ? 0 : w], 4 * i); }
  return new THREE.BufferAttribute(d, 4);
};
const rng = (seed: number) => { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
const SHIRTS = ['#0F2450', '#C4C6CB', '#23262E', '#5D6B86', '#1B3A78', '#A9A59B', '#7B869B', '#3A4152', '#2C4A7E', '#5B4A3A', '#0B1C3D', '#6F7C95', '#4B3440', '#96A2B8'];
/** the colours of the house: most of the block behind the basket (a calm, ordered background for the play), a third of the rest */
const FANS = () => brand().fans;
/** people who came together look alike: every group of two to six neighbours takes one of these */
const GROUPS = () => brand().groups;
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

export type ArenaCtx = {t: number; clip: number; cam: THREE.Vector3; make?: number; cube?: boolean; banners?: boolean};
export class Arena {
  group = new THREE.Group();
  private time = {value: 0};
  private camU = {value: new THREE.Vector3()};
  /** people nearer than this to the lens are not drawn. A camera that hangs over the stand on the near side looks across empty rows, not over a wall of heads */
  private near = {value: 3.2};
  private dim = {value: 1};
  private rim = {value: new THREE.Color(0, 0, 0)};
  /** seconds since the ball went in (negative = before it, -99 = no basket): the stands get up */
  private made = {value: -99};
  /** things whose brightness depends on the light of the hall, see dress() */
  private lit: (() => void)[] = [];
  /** direction from the middle of the sky to what is behind the net, and how much the lamps there are dimmed */
  private keep = {value: new THREE.Vector4(0, -1, 0, 0)};
  private lampFaces?: {mesh: THREE.InstancedMesh; at: THREE.Vector3[]; on: boolean[]};
  private cube?: THREE.Group;
  private banners: THREE.Object3D[] = [];
  private base = {dim: 1, rim: new THREE.Color(0, 0, 0)};
  private roofK = {value: 1};
  private beamK?: {u: {value: number}; k: number; c: THREE.Color};
  private led: THREE.Texture[] = [];
  /** ceiling parts: not drawn when the camera is above them (they keep showing in the floor reflection) */
  private ceiling: THREE.Object3D[] = [];
  private room?: TrainingHall;
  private hoop!: Basket;
  private quiet = {value: new THREE.Vector3(0, 0, 1)};
  /** staff and benches stand next to the players: they keep more of their own colour than the stands (grey skin looks dead) */
  private quietCrew = {value: new THREE.Vector3(0, 0, 1)};
  /** the people in the stands and their two materials: sitting (nearly always) and getting up round a basket, which has more to work out per vertex */
  private fans: {all: THREE.InstancedMesh[]; idle?: THREE.Material; up?: THREE.Material; on: boolean} = {all: [], on: true};
  constructor(cfg: ArenaCfg, o: {crowdLight: number; crowdRim?: [string, number]; beams: number; beamColor: string; density: number; focus: [number, number]}) {
    this.dim.value = o.crowdLight;
    if (o.crowdRim) this.rim.value.set(o.crowdRim[0]).multiplyScalar(o.crowdRim[1]);
    this.base = {dim: o.crowdLight, rim: this.rim.value.clone()};
    if (cfg.quiet) { const [a, b, k] = cfg.quiet; this.quiet.value.set(a, b, k); this.quietCrew.value.set(0.3 * a, 0.3 * b, 1 - 0.5 * (1 - k)); }
    this.sky(cfg);
    const first = this.group.children.length;
    this.basket(cfg);
    if (cfg.basket === false) this.group.children.slice(first).forEach((o) => { o.visible = false; });
    if (cfg.kind === 'bowl') this.bowl(cfg, o.density);
    if (cfg.house) this.house(cfg);
    if (cfg.boards) this.boards(cfg);
    if (cfg.kind === 'studio') this.studio(cfg);
    if (cfg.kind === 'training') this.room = new TrainingHall((g, m, p, o) => this.add(g, m, p, o), cfg.training ?? {}, {tex: logoTex, aspect: LA()});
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
    const m = new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false, uniforms: {a: {value: new THREE.Color(c.bg)}, b: {value: new THREE.Color(c.bgTop ?? c.bg)}, k: {value: roof}, lc: {value: new THREE.Color(c.roofColor ?? '#FFE9C8')}, keep: this.keep},
      vertexShader: 'varying vec3 v; void main(){ v = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
      fragmentShader: `varying vec3 v; uniform vec3 a, b, lc; uniform vec4 keep; uniform float k;
        void main(){
          vec3 d = normalize(v); float h = smoothstep(-0.05, 0.75, d.y); vec3 col = mix(a, b, h);
          if (k > 0.0 && d.y > 0.1) {
            const float H = 15.0; vec2 p = d.xz / d.y * H; vec2 cell = vec2(4.2, 7.5);
            vec2 q = floor(p / cell + 0.5) * cell; q = clamp(q, vec2(-25.2, -45.0), vec2(25.2, 45.0));
            vec3 dc = normalize(vec3(q.x, H, q.y)); float r = length(d - dc), dist = length(vec3(q.x, H, q.y));
            float s = max(0.0032, 0.24 / dist);
            float seen = 1.0 - keep.w * (1.0 - smoothstep(0.09, 0.17, length(dc - keep.xyz)));       // none of them exactly behind the net
            float lamp = seen * exp(-r * r / (s * s)), halo = seen * exp(-r / (s * 5.0));
            float inside = smoothstep(31.0, 24.0, abs(p.x)) * smoothstep(54.0, 44.0, abs(p.y));
            // steel of the roof: main girders, thin purlins, panels that catch the light of the lamps between them. Never a black hole
            vec2 fw = fwidth(p) + 1e-4;
            float gy = abs(fract(p.y / 7.5) - 0.5) * 7.5, gx = abs(fract(p.x / 8.4 + 0.5) - 0.5) * 8.4, pu = abs(fract(p.x / 1.4) - 0.5) * 1.4;
            float main = max(smoothstep(0.5 + fw.y, 0.5, gy), 0.8 * smoothstep(0.32 + fw.x, 0.32, gx)), thin = smoothstep(0.07 + fw.x, 0.07, pu) * smoothstep(0.5, 0.15, fw.x);
            float wash = 0.35 + 0.65 * exp(-r * 5.0);
            col += lc * k * (5.5 * lamp + 0.05 * halo) + mix(lc, vec3(0.45, 0.62, 1.0), 0.55) * (0.35 + 0.65 * k) * inside * wash * (0.018 + 0.060 * main + 0.022 * thin);
          }
          gl_FragColor = vec4(col, 1.0); }`});
    const s = this.add(new THREE.SphereGeometry(75, 24, 16), m, W(0, 14, 0));
    s.onBeforeRender = (_g, _s, cam) => { m.uniforms.k.value = cam.layers.isEnabled(0) ? roof * this.roofK.value : 0; m.uniformsNeedUpdate = true; };   // no roof lamps in the mirror
    s.renderOrder = -10;
    s.frustumCulled = false;
    s.layers.enable(1);
  }

  // -------------------------------------------------------------- basket
  /** stanchion, board, ring, net and shot clock: ball/basket.ts */
  private basket(c: ArenaCfg) {
    this.hoop = new Basket(this.group, (g, m, p, o) => this.add(g, m, p, o), {lab: c.kind === 'lab', logo: logoTex, logoAspect: LA(), logoLight: 0.42 + 0.3 * this.dim.value, pro: c.hoop === 'pro'});
    if (c.basket2) {
      // the same basket, turned half a turn round the centre of the court (0, 14)
      const far = new THREE.Group(), own = this.group;
      far.position.copy(W(0, 28, 0));
      far.rotation.y = Math.PI;
      own.add(far);
      this.group = far;
      new Basket(far, (g, m, p, o) => this.add(g, m, p, o), {lab: c.kind === 'lab', logo: logoTex, logoAspect: LA(), logoLight: 0.42 + 0.3 * this.dim.value, pro: c.hoop === 'pro'});
      this.group = own;
    }
  }
  /** net and iron at play time t, driven by the ball and its events (src/gev2/ball/net.ts) */
  setNet(t: number, ball: [number, number, number] | null, events: BallEvent[]) { this.hoop.setNet(t, ball, events); }
  setClock(s: string) { this.hoop.setClock(s); }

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
    this.add(sweep([[-0.36, H0 + 0.36], [-0.36, H0 + 0.40]]), glow(brand().deep === '#0B1C3D' ? '#F2C14E' : brand().accent, 1.7, {side: THREE.DoubleSide}), undefined, {reflect: true});
    this.add(sweep([[-0.32, 0], [-0.32, H0 + 0.44], [-0.24, H0 + 0.44], [-0.24, 0]]), stepM, undefined, {reflect: true});
    // LED ribbon between the decks
    if (c.led) {
      const t = ledTexture(c.ledText ?? brand().ribbon, c.led, c.ledBg ?? '#0B1C3D');
      t.repeat.set(-5, 1);
      this.led.push(t);
      const m = new THREE.MeshBasicMaterial({map: t, side: THREE.DoubleSide});
      m.color.setScalar(c.ledK ?? 1.5);
      this.add(sweep([[dTop + 0.15, top + 0.75], [dTop + 0.15, top + 1.7]]), m, undefined, {reflect: true});
    }
    // people and seats. Nobody sits like his neighbour: groups in similar colours, small gaps, tall and small people, some on their feet,
    // bodies and heads turned to the play
    const R = rng(20261223);
    type P = Person & {pose: number; lod: number; sec: number};
    const ppl: P[] = [], aisles: {m: THREE.Matrix4; row: number}[] = [], seats: {m: THREE.Matrix4; sec: number}[] = [];
    const hash = (n: number) => { const v = Math.sin(n * 12.9898) * 43758.5453; return v - Math.floor(v); };
    const pick = <T,>(l: T[]) => l[Math.floor(R() * l.length)];
    const place = (row: number, d: number, z: number, lod: number, dens: number) => {
      const path = bowlPath(d), n = Math.floor(path.len / 0.56);
      let left = 0, wear = SHIRTS, up = false;
      for (let i = 0; i < n; i++) {
        const q = (i + 0.5) * 0.56;
        if (Math.floor(q / 0.56) % 17 < 2) {                                  // aisle: two seats wide
          left = 0;
          if (Math.floor(q / 0.56) % 17 === 0 && row < rows) { const u = path.at(q + 0.28), a = Math.atan2(-u.n.x, u.n.y); if (!(c.house && u.p.y + 14 < -4 && d < 5.4 && Math.abs(Math.abs(u.p.x) - PORTAL.x) < PORTAL.w / 2 + 0.7)) aisles.push({m: new THREE.Matrix4().makeRotationY(a).setPosition(W(u.p.x, u.p.y + 14, z)), row}); }
          continue;
        }
        const {p, n: nn} = path.at(q);
        const x = p.x, y = p.y + 14;
        if (c.house && y < -4 && d < 4.4 && Math.abs(Math.abs(x) - PORTAL.x) < PORTAL.w / 2 + 0.55) continue;   // tunnel
        const pos = W(x, y, z), yaw = Math.atan2(-nn.x, nn.y);
        const sec = (Math.floor(((Math.atan2(p.y, p.x) / (Math.PI * 2) + 1) % 1) * 12) % 12) + (lod ? 12 : 0);
        seats.push({m: new THREE.Matrix4().makeRotationY(yaw).setPosition(pos), sec});
        if (left-- <= 0) {
          left = 1 + Math.floor(R() * 5);
          const home = y < -4 && Math.abs(x) < 10;
          wear = home && R() < 0.42 ? GROUPS()[0] : R() < (home ? 0.75 : 0.42) ? pick(GROUPS()) : SHIRTS;
          up = row > 1 && R() < 0.03;
        }
        if (R() > Math.min(0.985, dens * (0.8 + 0.36 * hash(Math.floor(i / 5) + row * 131)))) continue;
        // the play is in the half in front of the basket: turn there, the body a little, the head more
        // nobody stands in the last three rows of the lower deck: he would cover the words of the LED ring behind him
        const look = Math.atan2(-x, y - 5.5) - yaw, see = Math.max(-0.8, Math.min(0.8, Math.atan2(Math.sin(look), Math.cos(look)))), kid = R() < 0.06 ? 0.8 : 1, h = kid * (0.92 + 0.15 * R()), w = kid * (0.9 + 0.24 * R());
        const stands = (up || (row > 0 && R() < 0.015)) && (row < rows - 3 || row >= rows), r = R(), pose = stands ? (r < 0.3 ? 6 : r < 0.75 ? 7 : 8) : r < 0.32 ? 0 : r < 0.55 ? 1 : r < 0.72 ? 5 : r < 0.9 ? 3 : r < 0.95 ? 4 : 2;
        const m = new THREE.Matrix4().makeRotationY(yaw + see * 0.3 + (R() - 0.5) * 0.5).scale(new THREE.Vector3(w, h, 0.5 * (w + h))).setPosition(pos.clone()
          .add(new THREE.Vector3(nn.y, 0, nn.x).multiplyScalar((R() - 0.5) * 0.2)).add(new THREE.Vector3(-nn.x, 0, nn.y).multiplyScalar(stands ? 0.2 : (R() - 0.35) * 0.12)));
        const cap = R() < 0.1 ? FANS()[Math.floor(R() * 5)] : '';
        ppl.push({m, lod, sec, ph: R(), hd: see * 0.5 + (R() - 0.5) * 0.9, pose, c: [pick(SK), pick(wear), pick(PANTS), cap || pick(HR)].map((v) => new THREE.Color(v).multiplyScalar(row < 3 ? 0.62 : 1 - 0.028 * (row - 3)))});   // the rows next to the light of the court stay behind the players
      }
    };
    const fine = c.quiet && c.quiet[1] > 0.3 ? 2 : 5;            // rows with fingers and necks; a calm hall is soft from the third row on
    for (let i = 0; i < rows; i++) place(i, (i + 0.45) * D, H0 + i * H, i < fine ? 0 : 1, (c.crowd ?? 0.85) * density);
    for (let i = 0; i < rowsU; i++) place(rows + i, dTop + 0.2 + (i + 0.45) * 0.8, top + 2.1 + i * 0.55, 1, (c.crowd ?? 0.85) * density * 0.8);
    const v3 = !!c.people, kind = v3 ? 'v3' : '';
    const mat = (this.fans.up = this.peopleMaterial(this.dim, true, this.quiet, kind));
    this.fans.idle = this.peopleMaterial(this.dim, false, this.quiet, kind);
    for (let lod = 0; lod < 2; lod++) for (let pose = 0; pose < 9; pose++) {
      const geo = pose < 6 ? personGeometry(pose, lod, false, v3) : standingGeometry(pose - 6, lod, v3);
      geo.setAttribute('up', cheerOf(geo, pose < 6 ? personGeometry(pose, lod, true, v3) : standingGeometry(2, lod, v3)));
      for (let sec = 0; sec < 24; sec++) {
        const L = ppl.filter((p) => p.lod === lod && p.pose === pose && p.sec === sec);
        if (!L.length) continue;
        const im = this.people(geo, mat, L, pose > 5);
        this.fans.all.push(im);
        if (im.boundingSphere) im.boundingSphere.radius += 0.8;      // they get up after a basket
        if (!lod && (!c.quiet || c.mirrorCrowd)) im.layers.enable(1);      // V2.1 looks: the varnish fades out what stands higher than a shoe, the first rows were drawn twice for nothing
      }
    }
    // seats: back + cushion
    const sg = mergeGeometries([(() => { const g = new THREE.BoxGeometry(0.47, 0.44, 0.05); g.translate(0, 0.64, -0.23); return g; })(), (() => { const g = new THREE.BoxGeometry(0.46, 0.07, 0.42); g.translate(0, 0.4, 0); return g; })()], false)!;
    const seatM = patch(new THREE.MeshLambertMaterial({color: c.seat}), 'seat', (sh) => {
      Object.assign(sh.uniforms, {uDim: this.dim, uCam: this.camU, uNear: this.near});
      sh.vertexShader = rep('uniform vec3 uCam; uniform float uNear;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n transformed *= smoothstep(uNear - 0.8, uNear + 0.05, distance((modelMatrix * instanceMatrix * vec4(0.0, 0.8, 0.0, 1.0)).xyz, uCam));');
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
    // aisles: a rail in the middle of the steps, a small warm light on every third one
    const steel = patch(new THREE.MeshStandardMaterial({color: '#4A566E', roughness: 0.45, metalness: 0.4}), 'rail', (sh) => {
      Object.assign(sh.uniforms, {uDim: this.dim, uCam: this.camU, uNear: this.near});
      sh.vertexShader = rep('uniform vec3 uCam; uniform float uNear;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n #ifdef USE_INSTANCING\n transformed *= smoothstep(uNear - 0.8, uNear + 0.05, distance((modelMatrix * instanceMatrix * vec4(0.0, 0.8, 0.0, 1.0)).xyz, uCam));\n #endif');
      sh.fragmentShader = rep('uniform float uDim;\n' + sh.fragmentShader, '#include <opaque_fragment>', 'outgoingLight = max(outgoingLight, diffuseColor.rgb * 0.35) * uDim;\n#include <opaque_fragment>');
    });
    const put = (g: THREE.BufferGeometry, m: THREE.Material, L: {m: THREE.Matrix4}[]) => { if (!L.length) return; const im = new THREE.InstancedMesh(g, m, L.length); L.forEach((q, i) => im.setMatrixAt(i, q.m)); im.computeBoundingSphere(); this.group.add(im); };
    put(mergeGeometries([limb([0, 0, 0.1], [0, 0.94, 0.1], 0.024, 0.024, 6, true), limb([0, 0.93, 0.46], [0, 0.93 + H, 0.46 - D], 0.028, 0.028, 6, true)], false)!, steel, aisles);
    const warm = glow(brand().accent, 0.8);
    const warmK = () => { warm.color.set(brand().accent).multiplyScalar(0.25 + 0.8 * this.dim.value); };
    warmK();
    this.lit.push(warmK);
    put(new THREE.BoxGeometry(0.34, 0.035, 0.03).translate(0, -0.07, 0.40), warm, aisles.filter((q) => q.row % 3 === 0));
    for (const h of [0.55, 1.0]) this.add(sweep([[dTop + 0.14, top + 1.75 + h], [dTop + 0.14, top + 1.79 + h]]), steel);
    // phone lights in the dark arena
    if (c.phones) {
      const L = ppl.filter(() => R() < c.phones!);
      const im = new THREE.InstancedMesh(new THREE.SphereGeometry(0.018, 6, 5), glow('#E8F0FF', 3.2), L.length);
      const m = new THREE.Matrix4(), v = new THREE.Vector3();
      L.forEach((p, i) => { v.set(0.08, 1.02, 0.42).applyMatrix4(p.m); im.setMatrixAt(i, m.makeTranslation(v.x, v.y, v.z)); });
      im.frustumCulled = false;
      this.group.add(im);
    }
  }

  /** one material for everybody who is not playing. Idle motion = pure function of the clip time: sway, nod, claps, waves, the jump after a basket */
  private peopleMaterial(dim: {value: number}, fans = false, quiet = fans ? this.quiet : this.quietCrew, kind: '' | 'v3' | 'bench' = '') {
    const v3 = kind !== '', hairline = v3 ? '0.40, 0.60' : '0.52, 0.74';
    return patch(new THREE.MeshLambertMaterial({color: '#ffffff'}), (fans ? 'crowd|fans' : 'crowd') + (kind && `|${kind}`), (sh) => {
      Object.assign(sh.uniforms, {uQuiet: quiet, uDim: dim, uRim: this.rim, uTime: this.time, uCam: this.camU, uNear: this.near, uMake: fans ? this.made : {value: -99}});
      sh.vertexShader = `attribute float part; attribute float arm; attribute vec3 i0; attribute vec3 i1; attribute vec3 i2; attribute vec3 i3; attribute float iPh; attribute float iHd;${fans ? ' attribute vec4 up;' : ''} uniform float uTime, uMake; uniform vec3 uCam; uniform float uNear; varying vec3 vC; varying vec4 vH;\n` + sh.vertexShader;
      sh.vertexShader = rep(sh.vertexShader, '#include <begin_vertex>', `#include <begin_vertex>
        vC = part < 0.5 ? i0 : part < 1.5 ? i1 : part < 2.5 ? i2 : part < 3.5 ? i3 : vec3(0.05);
        if (part > 0.1 && part < 0.4 && fract(iPh * 11.7) < 0.62) vC = i1;    // long sleeves
        float onFeet = step(5.0, iHd), isHead = step(5.0, arm), side = arm * (1.0 - isHead), stood = position.y - 0.5 * onFeet;
        vC *= mix(0.46, 1.1, smoothstep(0.25, 1.05, stood));                 // the row in front keeps the light away from laps and legs
        ${v3 ? 'if (part < 0.1 && isHead < 0.5 && abs(position.x) < 0.07 && stood > 0.93 && stood < 1.11) vC *= 0.5;      // the head keeps the light off the neck' : ''}
        vH = vec4(position.x / 0.09, (stood - 1.17) / 0.12, (position.z - arm + 10.0) / 0.103, isHead * step(part, 0.5) * (1.0 + step(fract(iPh * 9.13), 0.26)));
        if (isHead > 0.5 && part < 0.5) vC = mix(vC, i3, smoothstep(${hairline}, vH.y - 0.45 * min(vH.z, 0.0)));   // the hair begins on the head: no notch where the cap of hair is thin
        if (part > 0.5 && part < 1.5 && iHd != 0.0 && iHd != 10.0 && fract(iPh * 3.77) < 0.10) vH = vec4(position.x, stood, position.z, -1.0);   // a scarf of the house (not for the crew)
        ${kind === 'bench' ? 'if (part > 0.5 && part < 1.5) vH = vec4(position.x, stood, position.z, fract(iPh * 6.71) < 0.24 ? -3.0 : -2.0);      // a warm-up top; one in four with a towel round the neck' : ''}
        // nobody has the same posture: hair length, turn of the head, lean of the upper body
        float longHair = isHead * step(0.5, part) * step(fract(iPh * 5.31), 0.36);
        transformed.y -= longHair * 0.2 * smoothstep(0.02, -0.06, stood - 1.17);
        transformed.x *= 1.0 + 0.12 * longHair * smoothstep(0.02, -0.06, stood - 1.17);
        if (isHead > 0.5) { float a = iHd - 10.0 * onFeet, z = position.z - arm + 10.0; transformed.xz = vec2(transformed.x * cos(a) + z * sin(a), z * cos(a) - transformed.x * sin(a) + arm - 10.0); }
        float lift = max(stood - 0.5, 0.0);
        transformed.x += lift * 0.22 * (fract(iPh * 31.7) - 0.5);
        transformed.z += lift * 0.3 * (fract(iPh * 23.1) - 0.5);
        float free = smoothstep(0.45, 1.1, position.y);
        transformed.x += free * 0.018 * sin(uTime * (1.3 + iPh) + iPh * 40.0);
        transformed.y += free * 0.012 * sin(uTime * (2.1 + iPh * 1.4) + iPh * 70.0);
        transformed.z += free * 0.03 * sin(uTime * (0.7 + 0.5 * iPh) + iPh * 90.0);
        transformed.x += side * (0.05 + 0.045 * sin(uTime * (5.0 + 3.0 * iPh) + iPh * 50.0)) * step(0.12, fract(iPh * 7.3));
        ${fans ? `// the basket: a third is half up already while the ball is on its way, then 84 % jump to their feet one after the other, arms up or clapping high; after three seconds they sit down again
        { float late = 0.42 * fract(iPh * 17.3), who = step(0.16, fract(iPh * 5.77));
          float s = who * smoothstep(0.04 + late, 0.46 + late, uMake) * (1.0 - smoothstep(2.7 + 2.0 * late, 3.6 + 2.0 * late, uMake));
          s = max(s, 0.30 * step(0.66, fract(iPh * 5.77)) * smoothstep(-0.55, -0.1, uMake) * (1.0 - smoothstep(2.7, 3.4, uMake)));
          vec3 u = up.xyz + vec3(up.w * 0.075 * sin(uTime * (7.0 + 4.0 * iPh) + iPh * 50.0), 0.09 * abs(sin(uTime * (5.2 + 1.5 * iPh) + iPh * 30.0)) * s, 0.0);
          transformed = mix(transformed, u, s); }` : ''}
        transformed *= smoothstep(uNear - 0.8, uNear + 0.05, distance((modelMatrix * instanceMatrix * vec4(0.0, 0.8, 0.0, 1.0)).xyz, uCam));`);
      sh.fragmentShader = 'uniform vec3 uQuiet; uniform float uDim; uniform vec3 uRim; varying vec3 vC; varying vec4 vH;\n' + sh.fragmentShader;
      sh.fragmentShader = rep(sh.fragmentShader, '#include <map_fragment>', `#include <map_fragment>
        diffuseColor.rgb *= vC;
        float fine = 1.0 - smoothstep(0.12, 0.4, fwidth(vH.y));               // below about 8 pixels a head stays plain: no shimmer
        if (vH.w > 0.5) {                                                      // eyes, mouth, a beard for a third
          float front = smoothstep(0.2, 0.6, vH.z) * fine;
          vec2 e = vec2(abs(vH.x) - 0.42, vH.y - 0.08) / vec2(0.26, 0.17), m = vec2(vH.x, vH.y + 0.46) / vec2(0.36, 0.08);
          float dark = 0.62 * exp(-dot(e, e)) + 0.4 * exp(-dot(m, m)) + (vH.w > 1.5 ? 0.20 * smoothstep(-0.30, -0.62, vH.y) : 0.0)${v3 ? ' + 0.45 * smoothstep(-0.72, -0.98, vH.y)' : ''};
          diffuseColor.rgb *= 1.0 - front * min(dark, 0.62);
        }${kind === 'bench' ? ` else if (vH.w < -1.5) {                                            // shoulders and zip in the second colour of the team
          float h = vH.y + 0.30 * abs(vH.x), yoke = smoothstep(0.965, 0.972, h), pipe = smoothstep(0.011, 0.006, abs(h - 0.965)), zip = step(0.0, vH.z) * smoothstep(0.011, 0.007, abs(vH.x)) * step(0.70, vH.y);
          diffuseColor.rgb = mix(diffuseColor.rgb, dot(vC, vec3(0.3333)) > 0.16 ? vec3(0.006, 0.020, 0.075) : vec3(0.040, 0.100, 0.330), yoke);
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.479, 0.291, 0.060), max(pipe, zip));
          float neck = smoothstep(0.945, 0.965, vH.y - 0.35 * abs(vH.x)), ends = step(0.0, vH.z) * smoothstep(0.040, 0.030, abs(abs(vH.x) - 0.070)) * step(0.74, vH.y);
          if (vH.w < -2.5) diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.62, 0.64, 0.68), max(neck, ends));
        }` : ''} else if (vH.w < -0.5) {
          float neck = smoothstep(0.945, 0.965, vH.y - 0.35 * abs(vH.x)), ends = step(0.0, vH.z) * smoothstep(0.034, 0.024, abs(abs(vH.x) - 0.062)) * step(vH.y, 0.97) * smoothstep(0.70, 0.72, vH.y);
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.479, 0.291, 0.060), max(neck, ends));
        }`);
      sh.fragmentShader = rep(sh.fragmentShader, '#include <opaque_fragment>', `outgoingLight = max(outgoingLight, diffuseColor.rgb * 0.30) * uDim;      // light comes back from the boards and from the other stands: no face with a black half
        float upN = max(dot(normal, (viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz), 0.0);
        outgoingLight += uRim * upN * upN * (0.35 + vC);
        ${v3 ? 'outgoingLight += dot(uRim, vec3(0.3333)) * upN * (0.16 + 0.9 * vC);           // the roof on hair and shoulders: a dark head keeps its outline' : ''}
        { float l = dot(outgoingLight, vec3(0.2126, 0.7152, 0.0722)); outgoingLight = mix(outgoingLight, l * vec3(0.86, 0.97, 1.32), uQuiet.x); outgoingLight = mix(outgoingLight, vec3(0.034, 0.042, 0.066) * (0.4 + uDim), uQuiet.y) * uQuiet.z; }      // towards the blue air of the hall, then towards the mean of the stands
        #include <opaque_fragment>`);
    });
  }
  private people(geo: THREE.BufferGeometry, mat: THREE.Material, L: Person[], standing = false) {
    const ig = geo.clone();
    for (let k = 0; k < 4; k++) ig.setAttribute(`i${k}`, new THREE.InstancedBufferAttribute(new Float32Array(L.flatMap((p) => p.c[k].toArray())), 3));
    ig.setAttribute('iPh', new THREE.InstancedBufferAttribute(new Float32Array(L.map((p) => p.ph)), 1));
    ig.setAttribute('iHd', new THREE.InstancedBufferAttribute(new Float32Array(L.map((p) => (p.hd ?? 0) + (standing ? 10 : 0))), 1));
    const im = new THREE.InstancedMesh(ig, mat, L.length);
    L.forEach((p, i) => im.setMatrixAt(i, p.m));
    im.computeBoundingSphere();
    this.group.add(im);
    return im;
  }

  // -------------------------------------------------------------- the house: tunnels, table side, press, cube, banners
  private house(c: ArenaCfg) {
    const R = rng(77), pick = (l: string[]) => new THREE.Color(l[Math.floor(R() * l.length)]);
    const lit = {value: Math.min(1, 0.22 + this.dim.value * 0.95)};
    this.lit.push(() => { lit.value = Math.min(1, 0.22 + this.dim.value * 0.95); });
    const crew = this.peopleMaterial(lit, false, this.quietCrew, c.people ? 'v3' : '');
    const dark = std('house', {color: '#101A33', roughness: 0.8}), steel = std('housesteel', {color: '#20283A', roughness: 0.5, metalness: 0.5}), gold = glow(brand().accent, 0.5 + 0.5 * this.dim.value);
    const at = (x: number, y: number, z: number, dx: number, dy: number, s = 1) => new THREE.Matrix4().makeRotationY(Math.atan2(dx, -dy)).scale(new THREE.Vector3(s, s, s)).setPosition(W(x, y, z));
    const person = (m: THREE.Matrix4, shirt: string[], pants: string[]): Person => ({m, ph: R(), c: [pick(SK), pick(shirt), pick(pants), pick(HR)]});
    const box = (w: number, h: number, d: number, p: THREE.Vector3, m: THREE.Material, reflect = false) => this.add(new THREE.BoxGeometry(w, h, d), m, p, {reflect});
    const sit: Person[][] = [[], [], [], []], stand: Person[] = [];
    // tunnels beside the basket: painted corridor behind a light frame (it is always out of focus: a picture is enough)
    const tun = tunnelTexture();
    for (const sx of [-1, 1]) {
      const x = PORTAL.x * sx, w = PORTAL.w, h = PORTAL.h, y = -4.92;
      const m = new THREE.MeshBasicMaterial({map: tun});
      const glowT = () => { m.color.setScalar(0.5 + 0.7 * this.dim.value); };
      glowT();
      this.lit.push(glowT);
      this.add(new THREE.PlaneGeometry(w, h), m, W(x, y, h / 2), {reflect: true}).rotation.y = Math.PI;
      for (const k of [-1, 1]) { box(0.3, h + 0.62, 4.9, W(x + k * (w / 2 + 0.15), y - 2.42, (h + 0.62) / 2), dark); box(0.028, h, 0.03, W(x + k * (w / 2 - 0.014), y + 0.04, h / 2), gold); }
      box(w + 0.6, 0.6, 4.9, W(x, y - 2.42, h + 0.32), dark);
      box(w, 0.028, 0.03, W(x, y + 0.04, h - 0.014), gold);
      stand.push(person(at(x + sx * 1.15, y + 0.5, 0, 0, 1), ['#15181F', '#0B1C3D'], ['#15181F']));
    }
    // press on the baseline: photographers on low stools behind the boards, one TV camera on each side
    const photo: THREE.Matrix4[] = [], tv: THREE.Matrix4[] = [];
    for (const x of [-7.0, -5.6, -4.4, -3.1, -2.0, 2.1, 3.0, 4.3, 5.7, 6.8]) {
      const dx = -x * 0.12, s = 0.92 + 0.1 * R(), m = at(x, -3.62 - 0.12 * R(), -0.08, dx, 1, s);
      if (R() < 0.5) { sit[3].push(person(m, ['#2B3040', '#3A4152', '#23262E', '#4C5568'], ['#15181F', '#2B3346'])); photo.push(m); } else sit[1].push(person(m, ['#23262E', '#2B3040', '#5D6B86'], ['#15181F']));
    }
    for (const x of [-8.7, 8.7]) { const m = at(x, -3.5, 0, -x * 0.12, 1); tv.push(m); stand.push(person(at(x, -4.15, 0, -x * 0.1, 1), ['#15181F', '#23262E'], ['#15181F'])); }
    const cam = mergeGeometries([new THREE.BoxGeometry(0.15, 0.11, 0.09), new THREE.CylinderGeometry(0.045, 0.05, 0.2, 12).rotateX(Math.PI / 2).translate(0, 0, 0.13)].map((g) => g.toNonIndexed().translate(0, 0.90, 0.27)), false)!;      // at the chest: before the face it looked like a black mask
    const legs = [0, 2.1, 4.2].map((a) => limb([0, 1.32, 0], [0.42 * Math.sin(a), 0.02, 0.42 * Math.cos(a)], 0.022, 0.018, 6).toNonIndexed());
    const big = mergeGeometries([new THREE.BoxGeometry(0.2, 0.26, 0.5).toNonIndexed().translate(0, 1.5, 0), new THREE.BoxGeometry(0.24, 0.2, 0.3).toNonIndexed().translate(0, 1.5, 0.4), new THREE.CylinderGeometry(0.09, 0.1, 0.12, 14).rotateX(Math.PI / 2).toNonIndexed().translate(0, 1.5, 0.6), ...legs], false)!;
    for (const [g, L] of [[cam, photo], [big, tv]] as const) { const im = new THREE.InstancedMesh(g, steel, L.length); L.forEach((m, i) => im.setMatrixAt(i, m)); im.computeBoundingSphere(); this.group.add(im); }
    // table side (x > 0): benches in both halves, scorer's table with a light front at the centre line
    const chairs: THREE.Matrix4[] = [], X = 9.86;
    // V3: nobody on a bench sits like his neighbour, all of them watch the play, players are taller than the staff and wear a top with light shoulders
    const Q = rng(4711), team: Person[][] = [[], [], [], [], [], []], staffs: Person[][] = [[], [], [], [], [], []];
    const seated = (p: Person, y: number, staff: boolean, dark: boolean) => {
      const to = Math.atan2(-1 - X, y - 5) + Math.PI / 2, see = Math.max(-0.75, Math.min(0.75, Math.atan2(Math.sin(to), Math.cos(to)))), h = (staff ? 0.97 : 1.03) + 0.09 * Q(), w = (staff ? 1.02 : 0.98) + 0.1 * Q();
      p.m = new THREE.Matrix4().makeRotationY(-Math.PI / 2 + see * 0.45 + (Q() - 0.5) * 0.5).scale(new THREE.Vector3(w, h, 0.5 * (w + h))).setPosition(W(X + (Q() - 0.6) * 0.14, y + (Q() - 0.5) * 0.12, 0));
      p.hd = see * 0.55 + (Q() - 0.5) * 0.55 || 0.01;
      p.c[1].set(staff ? ['#2B3346', '#3A4152', '#23262E'][Math.floor(Q() * 3)] : dark ? ['#1C3A7A', '#17326B'][Math.floor(Q() * 2)] : ['#D3D2CE', '#C4C6CB'][Math.floor(Q() * 2)]);
      if (!staff) p.c[3].set(HR[Math.floor(Q() * 5)]);                          // no grey heads among the players
      const r = Q();
      (staff ? staffs : team)[r < 0.36 ? 1 : r < 0.62 ? 0 : r < 0.84 ? 5 : 3].push(p);
    };
    for (const [y0, shirt, pants] of (brand().bench ?? [[2.2, ['#12264F', '#0F2450'], ['#12264F']], [19.2, ['#D3D2CE', '#C4C6CB'], ['#C4C6CB']]]) as [number, string[], string[]][]) for (let i = 0; i < 11; i++) {
      const y = y0 + i * 0.64, m = at(X, y, 0, -1, 0, 0.98 + 0.1 * R()), staff = i > 7;
      chairs.push(at(X, y, 0, -1, 0));
      const pose = [0, 1, 1, 0, 3][Math.floor(R() * 5)], p = person(m, staff ? ['#15181F', '#23262E'] : shirt, staff ? ['#15181F'] : pants);
      if (!c.people) sit[pose].push(p);
      else if (i !== 5) seated(p, y, staff, shirt[0][1] < '5');                 // five are on the court: a free chair is left
    }
    stand.push(person(at(9.3, 9.6, 0, -1, -0.5), ['#15181F'], ['#1C2130']), person(at(9.3, 18.6, 0, -1, -0.6), ['#23262E'], ['#1C2130']));
    for (let i = 0; i < 6; i++) { const y = 11.7 + i * 0.92; chairs.push(at(X + 0.42, y, 0, -1, 0)); sit[i % 3 ? 0 : 1].push(person(at(X + 0.42, y, 0, -1, 0), ['#5D6B86', '#3A4152', '#23262E'], ['#15181F'])); }
    box(0.62, 0.04, 6.4, W(X - 0.16, 14, 0.78), dark, true);
    const front = new THREE.MeshBasicMaterial({map: ledTexture(brand().table, c.led ?? '#F2C14E', c.ledBg ?? '#0B1C3D', 6.4 / 0.76)});
    front.color.setScalar(c.ledK ?? 1.4);
    this.add(new THREE.PlaneGeometry(6.4, 0.76), front, W(X - 0.48, 14, 0.39), {reflect: true}).rotation.y = -Math.PI / 2;
    for (let i = 0; i < 4; i++) box(0.05, 0.28, 0.44, W(X - 0.16, 12.2 + i * 1.2, 0.95), steel);
    const ci = new THREE.InstancedMesh(mergeGeometries([new THREE.BoxGeometry(0.47, 0.44, 0.05).translate(0, 0.66, -0.23), new THREE.BoxGeometry(0.46, 0.07, 0.42).translate(0, 0.4, 0), new THREE.BoxGeometry(0.4, 0.36, 0.34).translate(0, 0.18, 0)], false)!, dark, chairs.length);
    chairs.forEach((m, i) => ci.setMatrixAt(i, m));
    ci.computeBoundingSphere();
    this.group.add(ci);
    const v3 = !!c.people;
    sit.forEach((L, pose) => { if (L.length) this.people(personGeometry(pose, 0, false, v3), crew, L).layers.enable(1); });
    if (v3) {
      const top = this.peopleMaterial(lit, false, this.quietCrew, 'bench');
      team.forEach((L, pose) => { if (L.length) this.people(personGeometry(pose, 0, false, true), top, L).layers.enable(1); });
      staffs.forEach((L, pose) => { if (L.length) this.people(personGeometry(pose, 0, false, true), crew, L).layers.enable(1); });
    }
    this.people(standingGeometry(0, 0, v3), crew, stand, true).layers.enable(1);
    // banners under the roof behind both baskets
    const cloth = (t: THREE.Texture) => { const m = new THREE.MeshBasicMaterial({map: t, side: THREE.DoubleSide}), f = () => { m.color.setScalar(0.1 + 0.5 * this.dim.value); }; f(); this.lit.push(f); return m; };
    brand().banners.forEach((t, i) => { const m = cloth(bannerTexture(t, i % 2 === 0)); for (const [y, r] of [[-12.6, Math.PI], [40.6, 0]]) { const b = this.add(new THREE.PlaneGeometry(1.9, 3.8), m, W((i - 2) * 4.1, y, 11.2)); b.rotation.y = r; this.banners.push(b); } });
    // cube over the centre circle: only drawn when the camera is not right under or beside it
    this.cube = new THREE.Group();
    const face = new THREE.MeshBasicMaterial({map: cubeTexture(), side: THREE.DoubleSide});
    face.color.setScalar(0.9);
    for (let i = 0; i < 4; i++) { const p = new THREE.Mesh(new THREE.PlaneGeometry(3.9, 2.3), face); p.position.copy(W(0, 14, 9.4)).add(new THREE.Vector3(Math.sin((i * Math.PI) / 2) * 2, 0, Math.cos((i * Math.PI) / 2) * 2)); p.rotation.y = (i * Math.PI) / 2; this.cube.add(p); }
    for (const [w, h, z] of [[4.1, 0.16, 10.62], [4.1, 0.16, 8.18], [3.0, 0.5, 7.8]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, w), dark); b.position.copy(W(0, 14, z)); this.cube.add(b); }
    const ring = new THREE.Mesh(new THREE.BoxGeometry(3.06, 0.05, 3.06), gold);
    ring.position.copy(W(0, 14, 7.6));
    this.cube.add(ring);
    this.group.add(this.cube);
  }

  // -------------------------------------------------------------- courtside LED boards
  private boards(c: ArenaCfg) {
    const fg = c.led ?? '#F2C14E', bg = c.ledBg ?? '#0B1C3D';
    const t = ledTexture(c.ledText ?? brand().boardsRun, fg, bg);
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
    board([-1.35, -2.75], [-7.6, -2.75], brand().boards[0]);
    board([7.6, -2.75], [1.35, -2.75], c.kind === 'hall' && brand().deep === '#0B1C3D' ? 'E2A BASKETBALL' : brand().boards[1]);   // the baseline lettering already says E2A BASKETBALL
    board([-10.15, -0.6], [-10.15, 28.5]);
    board([10.15, 28.5], [10.15, -0.6]);
  }

  // -------------------------------------------------------------- studio / lab / hall
  private studio(c: ArenaCfg) {
    const wash = c.wash ?? 1;
    const wall = patch(new THREE.MeshStandardMaterial({color: c.wall, roughness: 0.85}), 'swall', (sh) => {      // V2.1: lamps in the floor light the fins from below, the room has an end and a height
      sh.uniforms.uWash = {value: wash};
      sh.vertexShader = rep('varying float vH;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n vH = position.y + 3.75;');
      sh.fragmentShader = rep('varying float vH; uniform float uWash;\n' + sh.fragmentShader, '#include <opaque_fragment>', 'outgoingLight += diffuseColor.rgb * uWash * (0.35 + 2.3 * exp(-vH / 2.4));\n#include <opaque_fragment>');
    });
    // vertical fins with a light line between them, behind the basket and on both sides
    const fin = new THREE.BoxGeometry(0.5, 7.5, 0.35), n = 26;
    const im = new THREE.InstancedMesh(fin, wall, n * 3), m = new THREE.Matrix4(), lines: THREE.Matrix4[] = [], X = c.side ?? 13.4;
    let k = 0;
    const put = (x: number, y: number, r: number) => { im.setMatrixAt(k++, m.makeRotationY(r).setPosition(W(x, y, 3.75))); };
    for (let i = 0; i < n; i++) {
      const u = (i - (n - 1) / 2) * 1.02;
      put(u, -7.2, 0); put(-X, u + 6.5, Math.PI / 2); put(X, u + 6.5, Math.PI / 2);
      if (i % 5 === 2) { lines.push(new THREE.Matrix4().setPosition(W(u + 0.51, -7.1, 3.75)), new THREE.Matrix4().makeRotationY(Math.PI / 2).setPosition(W(0.1 - X, u + 7.01, 3.75)), new THREE.Matrix4().makeRotationY(Math.PI / 2).setPosition(W(X - 0.1, u + 7.01, 3.75))); }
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
      const p = this.add(new THREE.PlaneGeometry(3.6, 3.6 / LA()), new THREE.MeshBasicMaterial({map: logoTex, transparent: true, depthWrite: false}), W(-5.1, -7.05, 3.8), {reflect: true});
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
    const faceAt: THREE.Vector3[] = [];
    let k = 0;
    for (const y of [-3, 5.5, 14]) for (let i = 0; i < 9; i++) { const p = W(-8 + 2 * i, y, Z - 0.28); lamp.setMatrixAt(k, m.makeTranslation(p)); faceAt.push(p.clone().add(new THREE.Vector3(0, -0.16, 0))); face.setMatrixAt(k, m.makeRotationX(Math.PI / 2).setPosition(faceAt[k])); k++; }
    lamp.count = face.count = k;
    lamp.frustumCulled = face.frustumCulled = false;   // not in the mirror: the varnish shows them as sheen (LAMP_GROUPS in Court.tsx), not as dots
    this.group.add(lamp, face);
    this.lampFaces = {mesh: face, at: faceAt, on: faceAt.map(() => true)};
    this.ceiling.push(lamp, face);
  }
  private beams(k: number, hex: string, focus: [number, number]) {
    const H = 11, g = new THREE.CylinderGeometry(0.16, 1.75, H, 28, 1, true);
    g.translate(0, -H / 2, 0);
    const m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: {c: {value: new THREE.Color(hex)}, k: {value: 0.16 * k}},
      vertexShader: 'varying vec3 n; varying vec3 v; varying float h; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); n = normalize(normalMatrix * normal); v = normalize(-mv.xyz); h = -position.y / 11.0; gl_Position = projectionMatrix * mv; }',
      fragmentShader: 'varying vec3 n; varying vec3 v; varying float h; uniform vec3 c; uniform float k; void main(){ float e = pow(clamp(abs(dot(normalize(n), normalize(v))), 0.0, 1.0), 2.2); float a = e * k * pow(clamp(1.0 - h, 0.0, 1.0), 1.3) * smoothstep(0.0, 0.04, h); gl_FragColor = vec4(c * a, 1.0); }'});
    this.beamK = {u: m.uniforms.k as {value: number}, k: 0.16 * k, c: m.uniforms.c.value as THREE.Color};
    const F = W(focus[0], focus[1], 0);
    for (const [x, y] of [[-8, -3], [-4, -3], [4, -3], [8, -3], [-8, 5.5], [8, 5.5]]) {
      const b = this.add(g, m, W(x, y, 10.8));
      const dir = F.clone().add(new THREE.Vector3(x * 0.35, 0, -(y - focus[1]) * 0.25)).sub(b.position).normalize();
      b.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), dir);
      b.renderOrder = 20;
    }
  }

  /** another light preset in the same hall (World.ts `takes`) */
  dress(o: {crowdLight: number; crowdRim?: [string, number]; beams: number; beamColor: string}) {
    this.dim.value = o.crowdLight;
    if (o.crowdRim) this.rim.value.set(o.crowdRim[0]).multiplyScalar(o.crowdRim[1]); else this.rim.value.setScalar(0);
    this.base = {dim: o.crowdLight, rim: this.rim.value.clone()};
    if (this.beamK) { this.beamK.k = this.beamK.u.value = 0.16 * o.beams; this.beamK.c.set(o.beamColor); }
    for (const f of this.lit) f();
  }
  /** a lamp exactly behind the net fights with the ball that falls through it: lamps within 8 degrees of that line of sight go out softly */
  private behindNet(cam: THREE.Vector3) {
    const net = W(0, 1.575, 2.85), d = net.clone().sub(cam), far = d.length();
    if (far < 0.2) return;
    d.divideScalar(far);
    const o = cam.clone().sub(W(0, 14, 0)), b = o.dot(d), q = o.addScaledVector(d, -b + Math.sqrt(Math.max(0, b * b - o.lengthSq() + 75 * 75))).normalize();     // where the line of sight meets the sky
    this.keep.value.set(q.x, q.y, q.z, 1);
    const L = this.lampFaces;
    if (!L) return;
    const m = new THREE.Matrix4(), v = new THREE.Vector3();
    let dirty = false;
    L.at.forEach((p, i) => {
      const on = v.copy(p).sub(cam).normalize().dot(d) < 0.990;
      if (on === L.on[i]) return;
      L.on[i] = on; dirty = true;
      L.mesh.setMatrixAt(i, on ? m.makeRotationX(Math.PI / 2).setPosition(p) : m.makeScale(0, 0, 0).setPosition(p));
    });
    if (dirty) L.mesh.instanceMatrix.needsUpdate = true;
  }

  /** house lights (World.ts `house`): the stands, the roof lamps and the beams follow; boards and scoreboard stay on */
  power(key: number, rim: number, hall: number) {
    this.dim.value = this.base.dim * hall;
    this.rim.value.copy(this.base.rim).multiplyScalar(Math.max(rim, hall));
    this.roofK.value = hall;
    if (this.beamK) this.beamK.u.value = this.beamK.k * key;
  }

  update(c: ArenaCtx) {
    this.time.value = c.clip;
    this.camU.value.copy(c.cam);
    this.near.value = 3.2 + 14 * smooth(0, 1.6, Math.max(Math.abs(c.cam.x) - 11.4, Math.abs(c.cam.z + 14) - 19.6));
    this.room?.update(c.cam);
    for (const o of this.ceiling) if (c.cam.y > 8.6) o.layers.disable(0); else o.layers.enable(0);
    for (const t of this.led) t.offset.x = (c.clip * 0.022) % 1;
    let a = -1;
    this.made.value = c.make === undefined ? -99 : a = c.t - c.make;
    const rise = a > -0.6 && a < 4.7, F = this.fans;
    if (F.on !== rise && F.idle && F.up) { F.on = rise; for (const m of F.all) m.material = rise ? F.up : F.idle; }
    this.behindNet(c.cam);
    for (const b of this.banners) b.visible = c.banners !== false;   // opt-in per shot: a close banner seen from behind shows mirrored letters
    if (this.cube) this.cube.visible = c.cube !== false && (Math.hypot(c.cam.x, c.cam.z + 14) > 7.5 || c.cam.y < 4) && !(c.cam.y > 8 && c.cam.z < -14);   // nor from high behind it: it would hide the play
  }
}
