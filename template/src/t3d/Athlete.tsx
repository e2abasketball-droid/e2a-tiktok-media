// E2A 3D engine — RealisticBasketballPlayer: a stylised but anatomical athlete built from smooth
// lathe-profiled limbs (thigh/calf/upper arm/forearm muscle shapes), a V-tapered torso wearing a
// textured jersey (trim, side panels, number front and back), loose shorts, socks and basketball
// shoes. Every part is placed from the procedural rig pose (rig.ts), so animation and anatomy stay
// in one place. No faces by design (brand rule for recreations); team colours come from `kit`.
import React from 'react';
import * as THREE from 'three';
import type {V3} from '../tactical/geometry.ts';
import type {Pose} from './rig.ts';

/** play world (x across, y from baseline, z up) -> three.js (x, y up, z toward the camera side) */
export const W3 = (p: V3): [number, number, number] => [p[0], p[2], -p[1]];

export type Kit = {jersey: string; trim: string; number: string; shorts: string; shoe: string; sole: string; sock: string};

export const KITS: Record<'O' | 'X', Kit> = {
  // E2A: navy with gold
  O: {jersey: '#0E2147', trim: '#C9A24D', number: '#E3BE68', shorts: '#0E2147', shoe: '#F2F2F0', sole: '#1A1A1A', sock: '#F4F4F4'},
  // opponent: white with crimson
  X: {jersey: '#F3F1EC', trim: '#B8322A', number: '#B8322A', shorts: '#F3F1EC', shoe: '#1D1F24', sole: '#F2F2F2', sock: '#1D1F24'},
};
/** 2026-11-26 (Basketball IQ 01, opt-in per play: play.kitSet = 'iq'): attack in LIGHT kits with gold trim, defence in
 *  E2A navy with white trim (owner brief: attackers gold/light, defenders navy). Default kits unchanged. */
export const KITS_IQ: Record<'O' | 'X', Kit> = {
  O: {jersey: '#F3F1EC', trim: '#C9A24D', number: '#B8892F', shorts: '#F3F1EC', shoe: '#F2F2F0', sole: '#1A1A1A', sock: '#F4F4F4'},
  X: {jersey: '#0E2147', trim: '#FFFFFF', number: '#FFFFFF', shorts: '#0E2147', shoe: '#1D1F24', sole: '#F2F2F2', sock: '#1D1F24'},
};
/** 2026-12-03 (FBCV pilot, opt-in per play: play.kitSet = 'fbcv'): attack in a concept FBCV kit inspired by the 25-26
 *  Valencian selection home kit seen in FBCV photos (royal blue, red-orange trim and numbers; no sponsor or maker marks);
 *  defence in a neutral white/charcoal kit that is no real team. `full` asks the skinned athlete to recolour shorts, trim,
 *  socks and shoes too (the legacy GLB bakes E2A navy/gold into them). Default kits unchanged. */
export const KITS_FBCV: Record<'O' | 'X', Kit & {full?: string; numOutline?: string; vCollar?: string}> = {
  O: {jersey: '#1446A8', trim: '#F24F00', number: '#FF5A0F', numOutline: '#FFFFFF', vCollar: '1', shorts: '#1446A8', shoe: '#F2F2F0', sole: '#1A1A1A', sock: '#F4F4F4', full: '1'},
  X: {jersey: '#F3F2EF', trim: '#3A3F4A', number: '#2B2F38', shorts: '#F3F2EF', shoe: '#2B2F38', sole: '#F2F2F2', sock: '#F3F2EF', full: '1'},
};
/** 2026-12-04 (Rebound IQ, opt-in play.kitSet = 'iqfull'): the IQ kits with every part recoloured (the straps garment
 *  meshes bake the default shorts colours: a navy jersey over white shorts otherwise) */
export const KITS_IQF: Record<'O' | 'X', Kit & {full?: string}> = {
  O: {...KITS_IQ.O, shorts: '#F3F1EC', shoe: '#F2F2F0', sock: '#F4F4F4', full: '1'},
  X: {...KITS_IQ.X, shorts: '#0E2147', shoe: '#1D1F24', sock: '#1D1F24', full: '1'},
};
/** 2026-12-14 (E2A Originals EP03 Hammer Action, opt-in play.kitSet = 'sas'): concept kits for the 2014 reconstruction,
 *  no team marks: attack in a plain white home kit with black numbers and silver trim, defence in a plain blue kit with
 *  orange-free white numbers. Every part recoloured (full). Default kits unchanged. */
export const KITS_SAS: Record<'O' | 'X', Kit & {full?: string; numOutline?: string}> = {
  O: {jersey: '#F2F2F0', trim: '#1A1A1C', number: '#151517', numOutline: '#9EA3A8', shorts: '#F2F2F0', shoe: '#1A1A1C', sole: '#F2F2F2', sock: '#F4F4F4', full: '1'},
  X: {jersey: '#1F68B5', trim: '#F2F2F0', number: '#F2F2F0', shorts: '#1F68B5', shoe: '#F2F2F0', sole: '#1A1A1A', sock: '#F4F4F4', full: '1'},
};
/** 2026-12-14 (E2A Originals EP04 Triangle Offense, opt-in play.kitSet = 'chi'): concept kits for the didactic 1990s
 *  reconstruction, no team marks: attack in a plain white home kit with red numbers and black trim (reads like the real
 *  footage, where Chicago wears white at home), defence in a plain charcoal kit with silver numbers (no real team; red stays
 *  free for the defensive-reaction graphics). Every part recoloured (full). Default kits unchanged. */
export const KITS_CHI: Record<'O' | 'X', Kit & {full?: string; numOutline?: string}> = {
  O: {jersey: '#F4F3F0', trim: '#111113', number: '#C8102E', numOutline: '#111113', shorts: '#F4F3F0', shoe: '#111113', sole: '#F2F2F2', sock: '#F4F4F4', full: '1'},
  X: {jersey: '#2A2D33', trim: '#BFC0C2', number: '#D9DADC', shorts: '#2A2D33', shoe: '#F2F2F0', sole: '#1A1A1A', sock: '#2A2D33', full: '1'},
};
/** 2026-12-15 (The Veer Action, Graphics Engine 2.0, opt-in play.kitSet = 'veer'): E2A identity kits. Attack in deep E2A
 *  navy with gold trim and gold numbers outlined in white (dark kit, reads against the bright maple); defence in a warm
 *  off-white kit with graphite trim and numbers (light kit, high contrast with the attack; no red, which stays reserved
 *  for the defensive-commitment graphics). Every part recoloured (full). Default kits unchanged. */
export const KITS_VEER: Record<'O' | 'X', Kit & {full?: string; numOutline?: string}> = {
  O: {jersey: '#0D1E42', trim: '#C9A24D', number: '#D8B25A', numOutline: '#F4F1E8', shorts: '#0D1E42', shoe: '#F2F2F0', sole: '#1A1A1A', sock: '#F4F4F4', full: '1'},
  X: {jersey: '#EEECE6', trim: '#2B3038', number: '#262A31', numOutline: '#B9BDC4', shorts: '#EEECE6', shoe: '#2B3038', sole: '#F2F2F2', sock: '#2B3038', full: '1'},
};
/** 2026-12-17 (E2A Studio V2 campaign, opt-in play.kitSet): kits of the three FICTIONAL concept clubs designed by E2A
 *  (Vallencourt BC, Vertex Hoops Academy, Meridian Basketball). Concept work only, not real clients. Defaults unchanged. */
export const KITS_BRAND: Record<string, Record<'O' | 'X', Kit & {full?: string; numOutline?: string}>> = {
  vallencourt: {
    O: {jersey: '#F2EBDD', trim: '#13213F', number: '#13213F', numOutline: '#B8995A', shorts: '#F2EBDD', shoe: '#13213F', sole: '#F2F2F2', sock: '#F2EBDD', full: '1'},
    X: {jersey: '#2B2B2E', trim: '#8A8D93', number: '#D9DADC', shorts: '#2B2B2E', shoe: '#F2F2F0', sole: '#1A1A1A', sock: '#2B2B2E', full: '1'},
  },
  // 2026-12-18 (E2A Studio V3, opt-in kitSet 'vallencourt3'): redesigned concept identity, dark navy home kit
  vallencourt3: {
    O: {jersey: '#13213F', trim: '#C8A15A', number: '#F2EBDD', numOutline: '#C8A15A', shorts: '#13213F', shoe: '#F2EBDD', sole: '#1A1A1A', sock: '#13213F', full: '1'},
    X: {jersey: '#ECEAE4', trim: '#5A5F68', number: '#2B2F36', numOutline: '#B9BDC4', shorts: '#ECEAE4', shoe: '#2B2F36', sole: '#F2F2F2', sock: '#ECEAE4', full: '1'},
  },
  // 2026-12-18 (E2A Studio V4, opt-in kitSet 'northgate'): FICTIONAL concept club. Home = red jersey, charcoal shorts;
  // the rival wears a neutral slate kit so the red identity reads at a glance
  northgate: {
    O: {jersey: '#C8102E', trim: '#151517', number: '#F3EEE4', numOutline: '#151517', shorts: '#151517', shoe: '#151517', sole: '#F3EEE4', sock: '#C8102E', full: '1'},
    X: {jersey: '#5B6068', trim: '#2A2D33', number: '#F3EEE4', numOutline: '#2A2D33', shorts: '#5B6068', shoe: '#F2F2F0', sole: '#1A1A1A', sock: '#5B6068', full: '1'},
  },
  // away: off-white jersey with red trim and numbers (Northgate identity pack; not used in the V4 master)
  northgate_away: {
    O: {jersey: '#F3EEE4', trim: '#C8102E', number: '#C8102E', numOutline: '#151517', shorts: '#F3EEE4', shoe: '#151517', sole: '#F3EEE4', sock: '#F3EEE4', full: '1'},
    X: {jersey: '#5B6068', trim: '#2A2D33', number: '#F3EEE4', numOutline: '#2A2D33', shorts: '#5B6068', shoe: '#F2F2F0', sole: '#1A1A1A', sock: '#5B6068', full: '1'},
  },
  vertex: {
    O: {jersey: '#0C0C0D', trim: '#C6FF3D', number: '#C6FF3D', numOutline: '#FFFFFF', shorts: '#0C0C0D', shoe: '#F2F2F0', sole: '#1A1A1A', sock: '#F4F4F4', full: '1'},
    X: {jersey: '#EEECE6', trim: '#2B3038', number: '#262A31', numOutline: '#B9BDC4', shorts: '#EEECE6', shoe: '#2B3038', sole: '#F2F2F2', sock: '#2B3038', full: '1'},
  },
  meridian: {
    O: {jersey: '#5E1A2B', trim: '#F1E6D2', number: '#F1E6D2', numOutline: '#2B2B2E', shorts: '#5E1A2B', shoe: '#F1E6D2', sole: '#1A1A1A', sock: '#F1E6D2', full: '1'},
    X: {jersey: '#F1E6D2', trim: '#2B2B2E', number: '#2B2B2E', numOutline: '#B9BDC4', shorts: '#F1E6D2', shoe: '#2B2B2E', sole: '#F2F2F2', sock: '#2B2B2E', full: '1'},
  },
};
const kitBase = (play: {kitSet?: string} | undefined, team: 'O' | 'X'): Kit => (play?.kitSet && KITS_BRAND[play.kitSet] ? KITS_BRAND[play.kitSet] : play?.kitSet === 'veer' ? KITS_VEER : play?.kitSet === 'chi' ? KITS_CHI : play?.kitSet === 'sas' ? KITS_SAS : play?.kitSet === 'fbcv' ? KITS_FBCV : play?.kitSet === 'iqfull' ? KITS_IQF : play?.kitSet === 'iq' ? KITS_IQ : KITS)[team];
/** 2026-12-18 (Master Your Position EP01 Point Guard, opt-in play.kitSet = '<set>Swap', e.g. 'iqfullSwap'): the same kits with
 *  the teams swapped, for DEFENSIVE scenes where our team defends: the defenders (X ids) wear the attack kit of <set>, so the
 *  protagonist keeps his jersey from the offensive scenes. Without the suffix nothing changes. */
/** 2026-12-21 (Coaching Lab 001, opt-in per player p.kitTeam = 'C'): neutral coach / feeder outfit (graphite training top,
 *  black shorts, number in the jersey colour = no visible number). Never a team colour, so it never reads as a 3rd team. */
export const KIT_COACH: Kit & {full?: string} = {jersey: '#3B4049', trim: '#3B4049', number: '#3B4049', shorts: '#16181C', shoe: '#16181C', sole: '#E8E8E8', sock: '#16181C', full: '1'};
export const kitOf = (play: {kitSet?: string} | undefined, team: 'O' | 'X' | 'C'): Kit => {
  if (team === 'C') return KIT_COACH;
  const ks = play?.kitSet;
  if (ks && ks.endsWith('Swap')) return kitBase({kitSet: ks.slice(0, -4)}, team === 'O' ? 'X' : 'O');
  return kitBase(play, team);
};

export const SKINS = ['#6B4630', '#C68E63', '#8D5A3B', '#E0B08A', '#4E3122', '#B57A52', '#9C6847', '#D9A27A', '#5C3B28', '#A87250'];

// ---------- geometry (built once) ----------
const prof = (pts: [number, number][], seg = 22, cap = 0) => {
  const all: [number, number][] = [...pts];
  if (cap > 0) {
    const r0 = pts[0][1];
    const r1 = pts[pts.length - 1][1];
    for (let i = 1; i <= 5; i++) {
      const a = (i / 5) * (Math.PI / 2);
      all.unshift([-Math.sin(a) * cap * 0.5, r0 * Math.cos(a)]);
      all.push([1 + Math.sin(a) * cap * 0.5, r1 * Math.cos(a)]);
    }
  }
  return new THREE.LatheGeometry(
    all.map(([v, r]) => new THREE.Vector2(Math.max(0.0005, r), v)),
    seg,
    Math.PI, // so u = 0.5 is the front (+Z)
  );
};

const smoothProfile = (keys: [number, number][], n = 14): [number, number][] => {
  const out: [number, number][] = [];
  for (let i = 0; i <= n; i++) {
    const v = i / n;
    let j = 0;
    while (j < keys.length - 2 && v > keys[j + 1][0]) j++;
    const [v0, r0] = keys[j];
    const [v1, r1] = keys[j + 1];
    const u = Math.max(0, Math.min(1, (v - v0) / (v1 - v0)));
    const e = u * u * (3 - 2 * u);
    out.push([v, r0 + (r1 - r0) * e]);
  }
  return out;
};

const G = (() => {
  // radii in metres for a 2.00 m athlete; length along +Y is 1 (scaled to the bone length)
  const thigh = prof(smoothProfile([[0, 0.088], [0.25, 0.094], [0.62, 0.076], [0.9, 0.058], [1, 0.054]]), 24, 0.2);
  const shin = prof(smoothProfile([[0, 0.054], [0.22, 0.066], [0.5, 0.052], [0.85, 0.036], [1, 0.034]]), 24, 0.14);
  const upper = prof(smoothProfile([[0, 0.062], [0.3, 0.058], [0.55, 0.051], [0.85, 0.042], [1, 0.038]]), 22, 0.26);
  const fore = prof(smoothProfile([[0, 0.038], [0.22, 0.045], [0.7, 0.031], [1, 0.026]]));
  const neck = prof(smoothProfile([[0, 0.07], [0.5, 0.06], [1, 0.056]], 6), 18);
  // torso from the waist (0) to the base of the neck (1): hips, waist, lats/chest, shoulder slope
  const torso = prof(
    smoothProfile([[0, 0.162], [0.18, 0.145], [0.42, 0.155], [0.66, 0.188], [0.8, 0.186], [0.92, 0.15], [1, 0.072]], 20),
    40,
  );
  const shortsBody = prof(smoothProfile([[0, 0.17], [0.5, 0.166], [0.8, 0.15], [1, 0.06]], 8), 32);
  const shortsLeg = prof(smoothProfile([[0, 0.128], [0.3, 0.122], [1, 0.112]], 6), 20);
  const sock = prof(smoothProfile([[0, 0.04], [1, 0.044]], 3), 14);
  const sphere = new THREE.SphereGeometry(1, 28, 20);
  const hair = new THREE.SphereGeometry(1, 28, 14, 0, Math.PI * 2, 0, Math.PI * 0.52);
  const shoe = new THREE.CapsuleGeometry(1, 1, 6, 16);
  return {thigh, shin, upper, fore, neck, torso, shortsBody, shortsLeg, sock, sphere, hair, shoe};
})();

// ---------- sculpted head (no facial detail, but a real skull, jaw, brow, nose and hairline) ----------
const headCache = new Map<string, THREE.BufferGeometry>();
const gauss = (d2: number, s: number) => Math.exp(-d2 / (2 * s * s));
export const headGeo = (skin: string, hair = '#16100B') => {
  const hit = headCache.get(skin);
  if (hit) return hit;
  const g = new THREE.SphereGeometry(1, 48, 36);
  const pos = g.attributes.position as THREE.BufferAttribute;
  const cols: number[] = [];
  const cs = new THREE.Color(skin);
  const ch = new THREE.Color(hair);
  for (let i = 0; i < pos.count; i++) {
    let x = pos.getX(i);
    let y = pos.getY(i);
    let z = pos.getZ(i);
    // jaw narrows toward the chin, chin forward, back of skull fuller
    if (y < -0.1) x *= 1 - 0.32 * Math.min(1, (-y - 0.1) / 0.9);
    if (y < -0.35 && z > 0) z *= 1 - 0.18 * ((-y - 0.35) / 0.65);
    if (y > 0.0 && z < 0) z *= 1.08;
    let r = 1;
    // brow ridge, nose, cheekbones, eye sockets (front = +z)
    if (z > 0) {
      r += 0.05 * gauss(x * x + (y - 0.2) ** 2 * 6, 0.35) * z;
      r += 0.13 * gauss(x * x * 9 + (y + 0.08) ** 2 * 2.2, 0.16) * z;
      r -= 0.04 * (gauss((x - 0.36) ** 2 + (y - 0.08) ** 2, 0.12) + gauss((x + 0.36) ** 2 + (y - 0.08) ** 2, 0.12)) * z;
      r += 0.03 * (gauss((x - 0.55) ** 2 + (y + 0.12) ** 2, 0.15) + gauss((x + 0.55) ** 2 + (y + 0.12) ** 2, 0.15));
      r += 0.05 * gauss(x * x * 3 + (y + 0.82) ** 2 * 2, 0.2) * z; // chin
    }
    pos.setXYZ(i, x * r, y * r, z * r);
    // hairline: short cropped hair on the top/back of the skull
    const hairLine = z > 0 ? 0.42 - 0.1 * Math.abs(x) : -0.05 - 0.25 * Math.max(0, -z);
    const hairW = Math.min(1, Math.max(0, (y - hairLine) / 0.08));
    const c = cs.clone().lerp(ch, hairW * 0.92);
    cols.push(c.r, c.g, c.b);
  }
  g.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3));
  g.computeVertexNormals();
  headCache.set(skin, g);
  return g;
};

// ---------- jersey texture (per team + number) ----------
const texCache = new Map<string, THREE.Texture>();
const jerseyTex = (kit: Kit, num: string, kind: 'jersey' | 'shorts', wide = false) => {
  const key = `${kind}|${kit.jersey}|${kit.trim}|${num}|${wide}`;
  const hit = texCache.get(key);
  if (hit) return hit;
  const W = 1024;
  const H = 512;
  const c = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(W, H) : (document.createElement('canvas') as unknown as OffscreenCanvas);
  c.width = W;
  c.height = H;
  const g = c.getContext('2d') as OffscreenCanvasRenderingContext2D;
  g.fillStyle = kind === 'jersey' ? kit.jersey : kit.shorts;
  g.fillRect(0, 0, W, H);
  // fabric: fine mesh noise
  for (let i = 0; i < 9000; i++) {
    const x = (i * 7919) % W;
    const y = ((i * 104729) % H) | 0;
    g.fillStyle = i % 2 ? 'rgba(255,255,255,0.035)' : 'rgba(0,0,0,0.05)';
    g.fillRect(x, y, 2, 2);
  }
  if (kind === 'jersey') {
    // v = 1 is the top of the texture (lathe v grows with height) -> canvas y = (1 - v) * H
    // side panels (under the arms: u = 0.25 and 0.75)
    g.fillStyle = kit.trim;
    for (const u of [0.25, 0.75]) g.fillRect(u * W - 14, H * 0.08, 28, H * 0.9);
    // armholes + collar trim near the top
    g.fillRect(0, 0, W, 16);
    // V-neck at the front (u = 0.5)
    g.beginPath();
    g.moveTo(W * 0.5 - 70, 0);
    g.lineTo(W * 0.5, 70);
    g.lineTo(W * 0.5 + 70, 0);
    g.lineTo(W * 0.5 + 52, 0);
    g.lineTo(W * 0.5, 50);
    g.lineTo(W * 0.5 - 52, 0);
    g.closePath();
    g.fill();
    // numbers: front (u = 0.5) and back (u = 0 / 1)
    g.font = '900 150px Anton, Impact, sans-serif';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    const drawNum = (x: number, s: number) => {
      g.save();
      g.translate(x, H * 0.42);
      g.scale(0.62 * s, 1);
      g.lineWidth = 10;
      g.strokeStyle = kit.trim === kit.number ? kit.jersey : kit.trim;
      g.strokeText(num, 0, 0);
      g.fillStyle = kit.number;
      g.fillText(num, 0, 0);
      g.restore();
    };
    drawNum(W * 0.5, wide ? 1.7 : 1);
    drawNum(0, 1.2);
    drawNum(W, 1.2);
    // hem
    g.fillStyle = 'rgba(0,0,0,0.12)';
    g.fillRect(0, H - 10, W, 10);
  } else {
    g.fillStyle = kit.trim;
    for (const u of [0.25, 0.75]) g.fillRect(u * W - 10, 0, 20, H);
    g.fillRect(0, 0, W, 24); // waistband
  }
  const t = new THREE.CanvasTexture(c as unknown as HTMLCanvasElement);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  texCache.set(key, t);
  return t;
};

const matCache = new Map<string, THREE.Material>();
const mat = (key: string, make: () => THREE.Material) => {
  const hit = matCache.get(key);
  if (hit) return hit;
  const m = make();
  matCache.set(key, m);
  return m;
};

// ---------- placing segments ----------
const UP = new THREE.Vector3(0, 1, 0);
const tmpA = new THREE.Vector3();
const tmpB = new THREE.Vector3();

type Seg = {pos: [number, number, number]; quat: THREE.Quaternion; len: number};
const seg = (a: V3, b: V3): Seg => {
  const A = W3(a);
  const B = W3(b);
  tmpA.set(A[0], A[1], A[2]);
  tmpB.set(B[0] - A[0], B[1] - A[1], B[2] - A[2]);
  const len = tmpB.length();
  const q = new THREE.Quaternion().setFromUnitVectors(UP, tmpB.normalize());
  return {pos: A, quat: q, len};
};

/** quaternion for a frame: +Y along `upDir`, +Z toward `fwdDir` (world play coordinates) */
const frameQuat = (upDir: V3, fwdDir: V3) => {
  const u = new THREE.Vector3(...W3(upDir)).normalize();
  const f0 = new THREE.Vector3(...W3(fwdDir));
  const f = f0.sub(u.clone().multiplyScalar(f0.dot(u))).normalize();
  const r = new THREE.Vector3().crossVectors(u, f).normalize();
  const m = new THREE.Matrix4().makeBasis(r, u, f);
  return new THREE.Quaternion().setFromRotationMatrix(m);
};

/** stylised character face (2026-11-17, opt-in per episode): everything resolved from scene time, so renders repeat.
 *  gaze = world point the eyes look at; brow -1 worried (inner ends up) .. +1 determined (inner ends down);
 *  blink 0..1; smile 0..1 (neutral .. slight smile); open 0..1 (mouth open, calling for the ball). */
export type FaceState = {gaze?: V3; brow: number; blink: number; smile: number; open: number; headScale: number; hair: string};

type Props = {pose: Pose; team: 'O' | 'X'; num: string; skin: string; opacity?: number; highlight?: number; face?: FaceState};

const FACE_G = (() => ({
  eye: new THREE.SphereGeometry(1, 20, 14),
  brow: new THREE.CapsuleGeometry(1, 2.2, 4, 8),
  mouth: new THREE.TorusGeometry(1, 0.2, 8, 20, Math.PI),
  cap: new THREE.SphereGeometry(1, 28, 16, 0, Math.PI * 2, 0, Math.PI * 0.56),
  lid: new THREE.SphereGeometry(1, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2),
}))();
const faceM = (c: string, r = 0.5) => mat(`face${c}${r}`, () => new THREE.MeshStandardMaterial({color: c, roughness: r}));

/** eyes, brows, nose, mouth and a hair cap on a head group (local frame: +Z front, +Y up, radii rx/ry/rz) */
const Face: React.FC<{f: FaceState; rx: number; ry: number; rz: number; skinM: THREE.Material; q: THREE.Quaternion; at: [number, number, number]}> = ({f, rx, ry, rz, skinM, q, at}) => {
  // gaze in the head frame
  let gx = 0;
  let gy = 0;
  if (f.gaze) {
    const d = new THREE.Vector3(...W3(f.gaze)).sub(new THREE.Vector3(...at)).applyQuaternion(q.clone().invert());
    if (d.z > 0.05) {
      gx = Math.max(-1, Math.min(1, d.x / d.z / 0.9));
      gy = Math.max(-1, Math.min(1, d.y / d.z / 0.7));
    } else gx = Math.sign(d.x) * 1;
  }
  const white = faceM('#F7F4EE', 0.35);
  const iris = faceM('#2A1A10', 0.3);
  const brow = faceM(f.hair, 0.8);
  const lip = faceM('#5A2A22', 0.6);
  const open = Math.max(0, Math.min(1, f.open));
  // upper eyelids (2026-11-17 V3): a skin dome over each eye that rotates down from behind the eye. At rest it covers the
  // top ~third (soft, relaxed lids instead of round staring eyes); worry adds a little weight; a blink closes it.
  const blink = Math.max(0, Math.min(1, f.blink));
  // V4: a little more lid at rest and smaller whites/irises so the eyes stop dominating the face
  const rest = 0.36 + 0.08 * Math.max(0, -f.brow) + Math.max(0, -gy) * 0.12;
  const closure = rest + (1 - rest) * blink;
  const lidRot = -Math.PI / 2 + closure * (Math.PI / 2 + 0.95);
  const parts: React.ReactNode[] = [];
  for (const s of [-1, 1]) {
    const ex = s * 0.36 * rx;
    const ey = 0.1 * ry;
    const ez = 0.86 * rz;
    parts.push(
      <group key={`eye${s}`} position={[ex, ey, ez]}>
        <mesh geometry={FACE_G.eye} material={white} scale={[0.17 * rx, 0.2 * ry, 0.11 * rz]} />
        <mesh geometry={FACE_G.lid} material={skinM} rotation={[lidRot, 0, 0]} scale={[0.178 * rx, 0.208 * ry, 0.126 * rz]} />
        <mesh geometry={FACE_G.eye} material={iris} position={[gx * 0.06 * rx, gy * 0.06 * ry, 0.072 * rz]} scale={[0.088 * rx, 0.104 * ry, 0.042 * rz]} />
        <mesh geometry={FACE_G.eye} material={white} position={[gx * 0.06 * rx + 0.028 * rx, gy * 0.06 * ry + 0.036 * ry, 0.104 * rz]} scale={[0.02 * rx, 0.02 * ry, 0.01 * rz]} />
      </group>,
    );
    // brow: worried = inner end up (rotation toward the centre), determined = inner end down
    const tilt = s * 0.42 * f.brow;
    parts.push(<mesh key={`brow${s}`} geometry={FACE_G.brow} material={brow} position={[s * 0.36 * rx, (0.4 + 0.06 * Math.max(0, -f.brow)) * ry, 0.9 * rz]} rotation={[0, 0, Math.PI / 2 + tilt]} scale={[0.036 * ry, 0.072 * rx, 0.034 * rz]} />);
  }
  // nose
  parts.push(<mesh key="nose" geometry={FACE_G.eye} material={skinM} position={[0, -0.12 * ry, 0.98 * rz]} scale={[0.1 * rx, 0.11 * ry, 0.08 * rz]} />);
  // mouth: an arc (smile) or an open oval when calling for the ball
  const my = -0.46 * ry;
  if (open > 0.05) parts.push(<mesh key="mo" geometry={FACE_G.eye} material={lip} position={[0, my, 0.86 * rz]} scale={[0.14 * rx, 0.14 * ry * open + 0.02 * ry, 0.06 * rz]} />);
  const curve = 0.12 + 0.9 * Math.max(0, f.smile);
  parts.push(<mesh key="ml" geometry={FACE_G.mouth} material={lip} position={[0, my + 0.04 * ry * curve, 0.88 * rz]} rotation={[0, 0, Math.PI]} scale={[0.17 * rx * (1 - 0.3 * open), 0.17 * ry * curve, 0.06 * rz]} />);
  // hair cap (young, full on top). V4: tilted back and a touch tighter so the fringe sits on the hairline, not over the brows
  parts.push(<mesh key="hair" geometry={FACE_G.cap} material={brow} position={[0, 0.07 * ry, -0.06 * rz]} rotation={[-0.78, 0, 0]} scale={[1.055 * rx, 1.04 * ry, 1.065 * rz]} castShadow />);
  return <group position={at} quaternion={q}>{parts}</group>;
};

const Limb: React.FC<{a: V3; b: V3; geo: THREE.BufferGeometry; m: THREE.Material; s: number; from?: number; to?: number}> = ({a, b, geo, m, s, from = 0, to = 1}) => {
  const S = seg(a, b);
  const off = new THREE.Vector3(0, S.len * from, 0).applyQuaternion(S.quat);
  return (
    <mesh geometry={geo} material={m} position={[S.pos[0] + off.x, S.pos[1] + off.y, S.pos[2] + off.z]} quaternion={S.quat} scale={[s, S.len * (to - from), s]} castShadow receiveShadow />
  );
};

export const Athlete: React.FC<Props> = ({pose: P, team, num, skin, face}) => {
  const kit = KITS[team];
  const k = P.dims.H / 2;
  // girth: limbs and trunk thicken with the build (lean guard ~0.92, strong big ~1.14); length stays with height
  const b = P.dims.build ?? 1;
  const kb = k * b;
  // V2 materials (2026-11-13): matte skin with a soft sheen instead of a plastic clearcoat; fabric = rough + sheen
  const skinM = mat(`skinV2${skin}`, () => new THREE.MeshPhysicalMaterial({color: skin, roughness: 0.64, metalness: 0.0, clearcoat: 0.04, clearcoatRoughness: 0.7, sheen: 0.25, sheenRoughness: 0.6, sheenColor: new THREE.Color('#f3d9c4')}));
  const jerseyM = mat(`jerseyV2b${team}${num}${face ? 'w' : ''}`, () => new THREE.MeshPhysicalMaterial({map: jerseyTex(kit, num, 'jersey', !!face), roughness: 0.86, metalness: 0.0, sheen: 0.3, sheenRoughness: 0.8, sheenColor: new THREE.Color(kit.jersey).lerp(new THREE.Color('#ffffff'), 0.3), side: THREE.DoubleSide}));
  const shortsM = mat(`shortsV2b${team}`, () => new THREE.MeshPhysicalMaterial({map: jerseyTex(kit, num, 'shorts'), roughness: 0.88, sheen: 0.3, sheenRoughness: 0.8, sheenColor: new THREE.Color(kit.shorts).lerp(new THREE.Color('#ffffff'), 0.3), side: THREE.DoubleSide}));
  const shoeM = mat(`shoe${team}`, () => new THREE.MeshStandardMaterial({color: kit.shoe, roughness: 0.42}));
  const soleM = mat(`sole${team}`, () => new THREE.MeshStandardMaterial({color: kit.sole, roughness: 0.6}));
  const sockM = mat(`sock${team}`, () => new THREE.MeshStandardMaterial({color: kit.sock, roughness: 0.85}));
  const hairM = mat('hairCap', () => new THREE.MeshStandardMaterial({color: '#15100C', roughness: 0.92, metalness: 0}));
  const headM = mat('headV2', () => new THREE.MeshPhysicalMaterial({vertexColors: true, roughness: 0.62, clearcoat: 0.05, clearcoatRoughness: 0.7, sheen: 0.2, sheenRoughness: 0.6}));

  const up: V3 = [P.chest[0] - P.pelvis[0], P.chest[1] - P.pelvis[1], P.chest[2] - P.pelvis[2]];
  const chestFwd: V3 = [Math.cos(P.chestYaw), Math.sin(P.chestYaw), 0];
  const hipFwd: V3 = [Math.cos(P.heading), Math.sin(P.heading), 0];
  const torsoQ = frameQuat(up, chestFwd);
  const hipQ = frameQuat([0, 0, 1], hipFwd);
  const waist: V3 = [P.pelvis[0], P.pelvis[1], P.pelvis[2] - 0.05 * k];
  const torsoLen = Math.hypot(...up) + 0.11 * k;
  const Wp = W3(waist);
  const headW = W3(P.head);
  const neckBase: V3 = P.chest;
  const headYaw = P.headYaw ?? P.chestYaw;
  const headFwd: V3 = [Math.cos(headYaw), Math.sin(headYaw), 0];
  const headQ = frameQuat([P.head[0] - P.chest[0], P.head[1] - P.chest[1], P.head[2] - P.chest[2]], headFwd);
  if (P.headPitch) headQ.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), P.headPitch));

  const parts: React.ReactNode[] = [];
  // torso (jersey) — elliptical: wide across the shoulders, shallow front-to-back
  parts.push(<mesh key="torso" geometry={G.torso} material={jerseyM} position={Wp} quaternion={torsoQ} scale={[1.0 * k * (0.55 + 0.45 * b), torsoLen, 0.66 * k * (0.4 + 0.6 * b)]} castShadow receiveShadow />);
  // shorts body around the hips
  const sb: V3 = [P.pelvis[0], P.pelvis[1], P.pelvis[2] - 0.2 * k];
  // loose basketball shorts: wider than the hips (observed 5438 front/back, 5449–5452)
  parts.push(<mesh key="shorts" geometry={G.shortsBody} material={shortsM} position={W3(sb)} quaternion={hipQ} scale={[1.1 * k * (0.6 + 0.4 * b), 0.25 * k, 1.02 * k * (0.6 + 0.4 * b)]} castShadow receiveShadow />);
  // neck + head + hair
  parts.push(<Limb key="neck" a={[neckBase[0], neckBase[1], neckBase[2] - 0.04 * k]} b={P.head} geo={G.neck} m={skinM} s={k * (0.7 + 0.3 * b)} to={0.62} />);
  // head size follows dims.headR (0.12·k since 2026-11-18: head ≈ 1/7.6 of standing height in 5438/5440, was 1/8.6)
  const hs = face ? 1 : P.dims.headR / (0.112 * k);
  if (face) {
    // stylised young head: rounder and bigger, lifted so the bigger skull sits on the neck
    const fs = face.headScale;
    const up = new THREE.Vector3(0, 1, 0).applyQuaternion(headQ).multiplyScalar(0.1 * k * (fs - 1));
    const at: [number, number, number] = [headW[0] + up.x, headW[1] + up.y, headW[2] + up.z];
    const rx = 0.092 * k * fs;
    const ry = 0.108 * k * fs;
    const rz = 0.1 * k * fs;
    parts.push(<mesh key="head" geometry={G.sphere} material={skinM} position={at} quaternion={headQ} scale={[rx, ry, rz]} castShadow />);
    parts.push(<Face key="face" f={face} rx={rx} ry={ry} rz={rz} skinM={skinM} q={headQ} at={at} />);
  } else {
    parts.push(<mesh key="head" geometry={headGeo(skin)} material={headM} position={headW} quaternion={headQ} scale={[0.082 * k * hs, 0.112 * k * hs, 0.098 * k * hs]} castShadow />);
    // hair volume on top, short at the sides and nape (observed 5440 frente 0.36–0.85, perfil 2.16–2.60, nuca 4.15–4.70)
    const hu = new THREE.Vector3(0, 1, 0).applyQuaternion(headQ);
    const hf = new THREE.Vector3(0, 0, 1).applyQuaternion(headQ);
    const o = 0.048 * k * hs;
    const hb = -0.012 * k * hs;
    parts.push(<mesh key="hair" geometry={G.hair} material={hairM} position={[headW[0] + hu.x * o + hf.x * hb, headW[1] + hu.y * o + hf.y * hb, headW[2] + hu.z * o + hf.z * hb]} quaternion={headQ} scale={[0.08 * k * hs, 0.082 * k * hs, 0.094 * k * hs]} castShadow />);
  }
  // ears / jaw hint (gives the head a readable orientation without a face)
  for (const s of [-1, 1]) {
    const r: V3 = [Math.sin(headYaw) * s, -Math.cos(headYaw) * s, 0];
    const eo = face ? 0.094 * face.headScale : 0.08 * hs;
    const e: V3 = [P.head[0] + r[0] * eo * k, P.head[1] + r[1] * eo * k, P.head[2] + (face ? 0.1 * k * (face.headScale - 1) : 0)];
    parts.push(<mesh key={`ear${s}`} geometry={G.sphere} material={skinM} position={W3(e)} scale={[0.018 * k, 0.03 * k, 0.022 * k]} />);
  }
  for (let i = 0; i < 2; i++) {
    const sfx = i === 0 ? 'L' : 'R';
    // legs
    parts.push(<Limb key={`th${sfx}`} a={P.hip[i]} b={P.knee[i]} geo={G.thigh} m={skinM} s={kb} from={0.12} />);
    parts.push(<Limb key={`sl${sfx}`} a={P.hip[i]} b={P.knee[i]} geo={G.shortsLeg} m={shortsM} s={kb} from={0.0} to={0.56} />);
    parts.push(<Limb key={`sh${sfx}`} a={P.knee[i]} b={P.ankle[i]} geo={G.shin} m={skinM} s={kb} />);
    // knee: a cap that keeps the joint round when it bends (no pinched cylinder ends)
    parts.push(<mesh key={`kn${sfx}`} geometry={G.sphere} material={skinM} position={W3(P.knee[i])} scale={[0.052 * kb, 0.056 * kb, 0.052 * kb]} castShadow />);
    parts.push(<Limb key={`so${sfx}`} a={P.knee[i]} b={P.ankle[i]} geo={G.sock} m={sockM} s={kb} from={0.78} to={1.03} />);
    // shoe: capsule along heel -> toe, flattened
    const heel: V3 = [P.ankle[i][0] - (P.toe[i][0] - P.ankle[i][0]) * 0.32, P.ankle[i][1] - (P.toe[i][1] - P.ankle[i][1]) * 0.32, P.ankle[i][2] - 0.045 * k];
    const S = seg(heel, P.toe[i]);
    const mid = W3([(heel[0] + P.toe[i][0]) / 2, (heel[1] + P.toe[i][1]) / 2, (heel[2] + P.toe[i][2]) / 2]);
    const shoeQ = S.quat;
    parts.push(<mesh key={`shoe${sfx}`} geometry={G.shoe} material={shoeM} position={mid} quaternion={shoeQ} scale={[0.052 * k, S.len * 0.42, 0.06 * k]} castShadow receiveShadow />);
    parts.push(<mesh key={`sole${sfx}`} geometry={G.shoe} material={soleM} position={[mid[0], mid[1] - 0.026 * k, mid[2]]} quaternion={shoeQ} scale={[0.056 * k, S.len * 0.45, 0.03 * k]} castShadow />);
    // arms: deltoid, upper arm, elbow, forearm, hand
    {
      // deltoid (2026-11-17 V3): an ellipsoid along the upper arm, centred a little down the arm, so the shoulder flows
      // into the arm instead of reading as a ball on a stick
      const DS = seg(P.shoulder[i], P.elbow[i]);
      const dc: V3 = [P.shoulder[i][0] + (P.elbow[i][0] - P.shoulder[i][0]) * 0.16, P.shoulder[i][1] + (P.elbow[i][1] - P.shoulder[i][1]) * 0.16, P.shoulder[i][2] + (P.elbow[i][2] - P.shoulder[i][2]) * 0.16];
      parts.push(<mesh key={`dl${sfx}`} geometry={G.sphere} material={skinM} position={W3(dc)} quaternion={DS.quat} scale={[0.058 * kb, 0.1 * kb, 0.055 * kb]} castShadow />);
    }
    // trapezius: shoulder joined to the base of the neck (reads as one torso, not a pinned arm)
    parts.push(<Limb key={`tr${sfx}`} a={[P.chest[0], P.chest[1], P.chest[2] - 0.02 * k]} b={P.shoulder[i]} geo={G.upper} m={jerseyM} s={kb * 1.15} to={1.0} />);
    parts.push(<Limb key={`ua${sfx}`} a={P.shoulder[i]} b={P.elbow[i]} geo={G.upper} m={skinM} s={kb} />);
    parts.push(<mesh key={`el${sfx}`} geometry={G.sphere} material={skinM} position={W3(P.elbow[i])} scale={[0.036 * kb, 0.036 * kb, 0.036 * kb]} castShadow />);
    parts.push(<Limb key={`fa${sfx}`} a={P.elbow[i]} b={P.wrist[i]} geo={G.fore} m={skinM} s={kb} />);
    // wrist joint: closes the forearm-to-hand break seen in close shots (2026-11-17 V2)
    parts.push(<mesh key={`wr${sfx}`} geometry={G.sphere} material={skinM} position={W3(P.wrist[i])} scale={[0.029 * kb, 0.029 * kb, 0.029 * kb]} castShadow />);
    const hm: V3 = [(P.wrist[i][0] + P.hand[i][0]) / 2, (P.wrist[i][1] + P.hand[i][1]) / 2, (P.wrist[i][2] + P.hand[i][2]) / 2];
    const HS = seg(P.wrist[i], P.hand[i]);
    parts.push(<mesh key={`hd${sfx}`} geometry={G.sphere} material={skinM} position={W3(hm)} quaternion={HS.quat} scale={[0.046 * k, 0.074 * k, 0.034 * k]} castShadow />);
    // thumb: a small lobe on the inside of the palm (gives the hand volume and a readable grip)
    const th: V3 = [P.wrist[i][0] + (P.hand[i][0] - P.wrist[i][0]) * 0.35 + Math.sin(P.chestYaw) * (i === 0 ? 0.03 : -0.03) * k, P.wrist[i][1] + (P.hand[i][1] - P.wrist[i][1]) * 0.35 - Math.cos(P.chestYaw) * (i === 0 ? 0.03 : -0.03) * k, P.wrist[i][2] + (P.hand[i][2] - P.wrist[i][2]) * 0.35];
    parts.push(<mesh key={`tb${sfx}`} geometry={G.sphere} material={skinM} position={W3(th)} quaternion={HS.quat} scale={[0.017 * k, 0.034 * k, 0.017 * k]} />);
  }
  return <group>{parts}</group>;
};
