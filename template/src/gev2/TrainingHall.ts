// E2A Graphics Engine V2: the TRAINING FACILITY (Coaching Lab, "world B"). A European performance centre and not an arena: one practice court of maple from wall to wall, plastered walls over birch
// slats, wall pads behind the baskets, a band of windows on one side, linear LED lamps under a pale roof, and the things a coach uses: ball racks, benches with bottles and towels, a tactics
// board on wheels, a wall clock, a shelf with bibs. No crowd, no LED boards, no scoreboard. Everything is procedural and original.
//   Walls are drawn from the inside only, so a camera outside of the room looks through them; furniture of a wall is hidden while the camera stands behind or beside it.
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {patch, rep} from './shader';

export type TrainingCfg = {
  /** plaster, slats, pads, roof, accent (thin lines) */
  plaster?: string; slats?: string; pads?: string; roofTone?: string; gold?: string; /** colours of the painted lettering: big words, small line (default E2A navy and deep gold) */ ink?: string; ink2?: string; /** small line under the motto on both end walls */ moto2?: string;
  /** lettering of the long wall: big word and small line under it; of the end walls */
  sign?: [string, string]; motto?: string;
  /** text of the wall clock */ clock?: string;
  /** light of the windows and of the lamps */ day?: number; lamps?: number;
  /** the play is written towards the other basket (Coaching Lab: mirrored phase): turn the room round the centre circle, so that every wall stays where it was */ flip?: boolean;
  /** what stands in the hall */ racks?: boolean; benches?: boolean; board?: boolean; shelf?: boolean;
};
/** inner size of the room, play metres: |x| <= X, Y0 <= y <= Y1, height H */
export const ROOM = {X: 12.6, Y0: -5.4, Y1: 33.4, H: 9.2};
type Add = (g: THREE.BufferGeometry, m: THREE.Material, p?: THREE.Vector3, o?: {reflect?: boolean; shadow?: boolean}) => THREE.Mesh;
type Logo = {tex: THREE.Texture | null; aspect: number};
const W = (x: number, y: number, z: number) => new THREE.Vector3(x, z, -y);
const lit = (key: string, p: THREE.MeshStandardMaterialParameters) => patch(new THREE.MeshStandardMaterial(p), key);
const glow = (hex: string, k: number, p: THREE.MeshBasicMaterialParameters = {}) => { const m = new THREE.MeshBasicMaterial(p); m.color.set(hex).multiplyScalar(k); return m; };
const canvasTex = (w: number, h: number, f: (g: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  f(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
};
const box = (w: number, h: number, d: number, x: number, y: number, z: number) => { const g = new THREE.BoxGeometry(w, h, d); const p = W(x, y, z); return g.translate(p.x, p.y, p.z); };       // w along x, h up, d along y
const rod = (a: [number, number, number], b: [number, number, number], r: number, seg = 8) => {
  const A = W(...a), B = W(...b), g = new THREE.CylinderGeometry(r, r, A.distanceTo(B), seg, 1);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize()));
  return g.translate((A.x + B.x) / 2, (A.y + B.y) / 2, (A.z + B.z) / 2);
};
const one = (L: THREE.BufferGeometry[]) => mergeGeometries(L.map((g) => { const q = g.index ? g.toNonIndexed() : g; return q; }), false)!;

/** the drawing on the tactics board: half a court, three attackers in their lanes, two defenders (the set-up of the drill, legible from close only) */
const boardTex = () => canvasTex(1024, 680, (g) => {
  g.fillStyle = '#F4F6F8'; g.fillRect(0, 0, 1024, 680);
  g.strokeStyle = '#0B1C3D'; g.lineWidth = 7;
  g.strokeRect(262, 40, 500, 600);
  g.strokeRect(430, 40, 164, 196);
  g.beginPath(); g.arc(512, 236, 60, 0, Math.PI); g.stroke();
  g.beginPath(); g.moveTo(292, 40); g.lineTo(292, 140); g.arc(512, 92, 226, Math.PI - 0.21, 0.21, true); g.lineTo(732, 40); g.stroke();
  g.beginPath(); g.arc(512, 640, 60, Math.PI, 0); g.stroke();
  g.font = '700 54px Inter, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (const [x, y, s] of [[512, 560, '1'], [320, 560, '2'], [704, 560, '3']] as const) { g.strokeStyle = '#A9842F'; g.lineWidth = 8; g.beginPath(); g.arc(x, y, 32, 0, 7); g.stroke(); g.fillStyle = '#A9842F'; g.fillText(s, x, y + 3); }
  g.strokeStyle = '#0B1C3D'; g.lineWidth = 11;
  for (const [x, y] of [[512, 306], [512, 160]]) { g.beginPath(); g.moveTo(x - 24, y - 24); g.lineTo(x + 24, y + 24); g.moveTo(x + 24, y - 24); g.lineTo(x - 24, y + 24); g.stroke(); }
  g.strokeStyle = '#A9842F'; g.lineWidth = 7; g.setLineDash([20, 14]);
  for (const x of [320, 512, 704]) { g.beginPath(); g.moveTo(x, 515); g.lineTo(x, x === 512 ? 372 : 330); g.stroke(); }
});
/** windows: sky that gets lighter towards the horizon, soft trees, frames */
const windowTex = () => canvasTex(2048, 200, (g) => {
  const s = g.createLinearGradient(0, 0, 0, 200);
  s.addColorStop(0, '#BCD3EC'); s.addColorStop(0.6, '#E6EEF6'); s.addColorStop(1, '#F3F2EA');
  g.fillStyle = s; g.fillRect(0, 0, 2048, 200);
  g.filter = 'blur(9px)';
  for (let i = 0; i < 90; i++) { const x = (i * 397) % 2048, h = 24 + ((i * 61) % 46); g.fillStyle = i % 3 ? 'rgba(120,146,120,.55)' : 'rgba(150,168,150,.5)'; g.beginPath(); g.ellipse(x, 204, 60, h, 0, 0, 7); g.fill(); }
  g.filter = 'none';
});
const wordTex = (big: string, small: string, ink: string, accent: string) => canvasTex(2048, 360, (g) => {
  g.clearRect(0, 0, 2048, 360);
  g.textBaseline = 'middle'; g.textAlign = 'left';
  g.fillStyle = ink; g.font = '400 196px Anton, Impact, sans-serif'; g.letterSpacing = '8px'; g.fillText(big, 8, 118, 2030);
  g.fillStyle = accent; g.font = '600 78px Inter, sans-serif'; g.letterSpacing = '20px'; g.fillText(small, 12, 286, 2030);
});
const clockTex = (s: string) => canvasTex(512, 200, (g) => {
  g.fillStyle = '#0C1018'; g.fillRect(0, 0, 512, 200);
  g.fillStyle = '#F2B23A'; g.font = '700 150px Inter, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.letterSpacing = '6px'; g.fillText(s, 256, 108);
});

export class TrainingHall {
  /** furniture and things on a wall, hidden while the camera is behind or beside them: side = -1 / 1 (long walls), 'A' (y < 0), 'B' (y > 28) */
  private sets: {on: -1 | 1 | 'A' | 'B'; obj: THREE.Object3D[]}[] = [];
  /** parts of the roof: not drawn for a camera above them */
  readonly ceiling: THREE.Object3D[] = [];
  private flip = false;
  constructor(add0: Add, c: TrainingCfg, logo: Logo) {
    const all: THREE.Mesh[] = [], add: Add = (...a) => { const m = add0(...a); all.push(m); return m; };
    this.flip = !!c.flip;
    const {X, Y0, Y1, H} = ROOM, L = Y1 - Y0, mid = (Y0 + Y1) / 2, gold = c.gold ?? '#C9A24D', NAVY = c.ink ?? '#0F2447', INK2 = c.ink2 ?? '#8D6F28';
    // light that falls off a little towards the roof and the corners: a wall is never one flat colour
    const wall = (key: string, hex: string, rough: number, slat = 0) => patch(new THREE.MeshStandardMaterial({color: hex, roughness: rough}), `tr${key}`, (sh) => {
      sh.vertexShader = rep('varying vec3 vWp;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n vWp = (modelMatrix * vec4(position, 1.0)).xyz;');
      sh.fragmentShader = rep(rep('varying vec3 vWp;\n' + sh.fragmentShader, '#include <map_fragment>', `#include <map_fragment>
        { float along = abs(normalize(cross(dFdx(vWp), dFdy(vWp))).x) > 0.5 ? vWp.z : vWp.x;
          ${slat ? `float q = along / 0.115, a = fwidth(q), d = abs(fract(q) - 0.5); float gap = smoothstep(0.34 - a, 0.34 + a, d) * (1.0 - smoothstep(0.35, 0.9, a));
          float b = fract(sin(floor(q) * 12.9898) * 43758.5453); diffuseColor.rgb *= mix(1.0, 0.92 + 0.16 * b, 1.0 - smoothstep(0.4, 1.0, a)); diffuseColor.rgb *= 1.0 - 0.72 * gap - 0.24 * smoothstep(0.35, 0.9, a);`
          : `float q = along / 3.2, a = fwidth(q); diffuseColor.rgb *= 1.0 - 0.10 * (1.0 - smoothstep(0.004, 0.004 + a * 1.5, abs(fract(q) - 0.5)));`} }`),
      '#include <opaque_fragment>', `outgoingLight += diffuseColor.rgb * ${slat ? '0.10' : '0.16'};
        outgoingLight *= mix(0.80, 1.0, smoothstep(0.0, 1.1, vWp.y)) * mix(1.0, 0.86, smoothstep(6.0, 9.2, vWp.y)) * mix(0.84, 1.0, smoothstep(0.0, 2.4, min(${X.toFixed(1)} - abs(vWp.x) + 1.2, min(-vWp.z - (${Y0.toFixed(1)}), ${Y1.toFixed(1)} + vWp.z) + 1.2)));
        #include <opaque_fragment>`);
    });
    const plaster = wall('plaster', c.plaster ?? '#D2D1CC', 0.92), slats = wall('slats', c.slats ?? '#C39B69', 0.72, 1), Z0 = 2.7;
    const plane = (w: number, h: number, m: THREE.Material, x: number, y: number, z: number, ry: number) => { const p = add(new THREE.PlaneGeometry(w, h), m, W(x, y, z), {reflect: true}); p.rotation.y = ry; return p; };
    const inward = {'-1': Math.PI / 2, '1': -Math.PI / 2, A: Math.PI, B: 0} as const;                       // a plane faces +z (three) = -y (play): the wall at Y0 looks towards +y
    // ---- walls: plaster above, birch slats below
    for (const s of [-1, 1] as const) { plane(L, H - Z0, plaster, X * s, mid, (H + Z0) / 2, inward[`${s}`]); plane(L, Z0, slats, X * s, mid, Z0 / 2, inward[`${s}`]); }
    plane(2 * X, H, plaster, 0, Y0, H / 2, inward.A); plane(2 * X, H, plaster, 0, Y1, H / 2, inward.B);
    // ---- skirting, thin gold line between slats and plaster
    const trim = lit('trtrim', {color: '#26324A', roughness: 0.7}), line = lit('trline', {color: gold, roughness: 0.45, metalness: 0.55});
    const sides: Record<string, THREE.Object3D[]> = {'-1': [], '1': [], A: [], B: []}, keep = (k: -1 | 1 | 'A' | 'B', ...o: THREE.Object3D[]) => { sides[`${k}`].push(...o); };
    for (const s of [-1, 1] as const) keep(s, add(box(0.04, 0.05, L, (X - 0.03) * s, mid, Z0), line, undefined, {reflect: true}), add(box(0.05, 0.12, L, (X - 0.03) * s, mid, 0.06), trim, undefined, {reflect: true}));
    // ---- wall pads behind both baskets, 2.2 m high, in panels
    const pad = lit('trpad', {color: c.pads ?? '#17315F', roughness: 0.62});
    for (const [k, y] of [['A', Y0 + 0.07], ['B', Y1 - 0.07]] as const) {
      const G: THREE.BufferGeometry[] = [];
      for (let i = -4; i <= 4; i++) { const g = new RoundedBoxGeometry(1.36, 2.15, 0.14, 2, 0.045), p = W(i * 1.40, y, 1.2); G.push(g.translate(p.x, p.y, p.z)); }
      keep(k, add(one(G), pad, undefined, {reflect: true}));
      keep(k, add(box(2 * X, 0.12, 0.05, 0, y, 0.06), trim), add(box(2 * X, 0.04, 0.04, 0, y, 2.52), line));
    }
    // ---- lettering and logo, painted on the wall (matt: it takes the light of the room)
    const paint = (t: THREE.Texture) => lit('trpaint', {map: t, transparent: true, depthWrite: false, roughness: 0.9});
    const [big, small] = c.sign ?? ['E2A SPORTS ACADEMY', 'BASKETBALL PERFORMANCE CENTRE'];
    { const h = 1.55, w = (h * 2048) / 360, p = plane(w, h, paint(wordTex(big, small, NAVY, INK2)), -X + 0.03, 15.6, 5.35, inward['-1']); p.renderOrder = 2; keep(-1, p);
      if (logo.tex) { const q = plane(1.9, 1.9 / logo.aspect, paint(logo.tex), -X + 0.03, 9.6, 5.35, inward['-1']); q.renderOrder = 2; keep(-1, q); } }
    for (const [k, y] of [['A', Y0 + 0.03], ['B', Y1 - 0.03]] as const) {
      const t = wordTex(c.motto ?? 'MORE THAN A GAME', c.moto2 ?? 'TRAIN  ·  DECIDE  ·  COMPETE', NAVY, INK2), p = plane(6.8, (6.8 * 360) / 2048, paint(t), k === 'A' ? -6.6 : 6.6, y, 5.9, inward[k]);
      p.renderOrder = 2; keep(k, p);
      const f = plane(1.5, 0.58, lit('trclockbox', {color: '#0C1018', roughness: 0.5}), k === 'A' ? 6.9 : -6.9, y + (k === 'A' ? 0.02 : -0.02), 7.3, inward[k]), n = plane(1.38, 0.5, glow('#FFFFFF', 0.85, {map: clockTex(c.clock ?? '18:30')}), k === 'A' ? 6.9 : -6.9, y + (k === 'A' ? 0.04 : -0.04), 7.3, inward[k]);
      keep(k, f, n);
    }
    // ---- a band of windows on the right-hand side
    { const wl = L - 5, z = 6.05, h = 2.5, t = windowTex(); t.wrapS = THREE.RepeatWrapping;
      const p = plane(wl, h, glow('#FFFFFF', c.day ?? 1.25, {map: t}), X - 0.02, mid, z, inward['1']), F: THREE.BufferGeometry[] = [];
      for (let i = 0; i <= 12; i++) F.push(box(0.09, h, 0.10, X - 0.05, mid - wl / 2 + (wl * i) / 12, z));
      for (const q of [-h / 2, 0.45, h / 2]) F.push(box(0.10, 0.10, wl + 0.1, X - 0.05, mid, z + q));
      keep(1, p, add(one(F), lit('trframe', {color: '#39455C', roughness: 0.55}), undefined, {reflect: true})); }
    // ---- roof: pale deck, white steel beams, long lamps
    { const deck = patch(new THREE.MeshStandardMaterial({color: c.roofTone ?? '#B9C0C9', roughness: 0.95}), 'trdeck', (sh) => { sh.fragmentShader = rep(sh.fragmentShader, '#include <opaque_fragment>', 'outgoingLight += diffuseColor.rgb * 0.30;\n#include <opaque_fragment>'); });
      const d = add(new THREE.PlaneGeometry(2 * X, L), deck, W(0, mid, H)); d.rotation.x = Math.PI / 2;
      const B: THREE.BufferGeometry[] = [], lampsAt: THREE.BufferGeometry[] = [], cases: THREE.BufferGeometry[] = [];
      for (let i = 0; i < 8; i++) {
        const y = Y0 + 2.4 + (i * (L - 4.8)) / 7, z = H - 1.05;
        B.push(rod([-X, y, z], [X, y, z], 0.06), rod([-X, y, H - 0.12], [X, y, H - 0.12], 0.05));
        for (let j = 0; j < 14; j++) { const a = -X + (j * 2 * X) / 14, b = a + X / 7; B.push(rod([a, y, j % 2 ? H - 0.12 : z], [b, y, j % 2 ? z : H - 0.12], 0.028, 5)); }
      }
      for (const x of [-7.6, -2.6, 2.6, 7.6]) for (let i = 0; i < 7; i++) { const y = Y0 + 4.8 + (i * (L - 9.6)) / 6; lampsAt.push(box(0.26, 0.02, 3.0, x, y, H - 1.32)); cases.push(box(0.34, 0.12, 3.1, x, y, H - 1.24)); }
      const steel = lit('trsteel', {color: '#D5DAE0', roughness: 0.6});
      this.ceiling.push(d, add(one(B), steel), add(one(lampsAt), glow('#FFFDF6', c.lamps ?? 3.2)), add(one(cases), steel)); }
    // ---- furniture. Left (coach's side): racks, board, benches. Right (the side of the queue): bench. End B: shelf with bibs
    const metal = lit('trmetal', {color: '#2A3345', roughness: 0.45, metalness: 0.5}), orange = lit('trball', {color: '#B9551D', roughness: 0.66}), birch = lit('trbirch', {color: '#D2AF7F', roughness: 0.6}), cloth = lit('trtowel', {color: '#EDEFF2', roughness: 0.95}),
      navy = lit('trnavy', {color: NAVY, roughness: 0.75}), gildet = lit('trbib', {color: '#D79B1E', roughness: 0.9});
    const ball = (x: number, y: number, z: number) => { const p = W(x, y, z); return new THREE.SphereGeometry(0.121, 20, 14).translate(p.x, p.y, p.z); };
    const rack = (x: number, y: number, s: -1 | 1) => {
      const F: THREE.BufferGeometry[] = [], Q: THREE.BufferGeometry[] = [], w = 0.36, l = 1.5;
      for (const z of [0.42, 0.80, 1.18]) for (const k of [-0.11, 0.11]) F.push(rod([x + k, y - l / 2, z], [x + k, y + l / 2, z], 0.013));
      for (const e of [-1, 1]) for (const k of [-1, 1]) F.push(rod([x + k * w / 2, y + (e * l) / 2, 0.08], [x + k * w / 2, y + (e * l) / 2, 1.36], 0.018));
      for (const e of [-1, 1]) for (const z of [0.40, 0.78, 1.16]) F.push(rod([x - w / 2, y + (e * l) / 2, z], [x + w / 2, y + (e * l) / 2, z], 0.013));
      for (const e of [-1, 1]) for (const k of [-1, 1]) { const p = W(x + k * w / 2, y + (e * l) / 2, 0.05); F.push(new THREE.SphereGeometry(0.05, 10, 8).translate(p.x, p.y, p.z)); }
      for (const [r, z] of [0.42, 0.80, 1.18].entries()) for (let i = 0; i < 5; i++) if (!(r === 2 && i > 2)) Q.push(ball(x, y - 0.56 + i * 0.28, z + 0.075));
      keep(s, add(one(F), metal, undefined, {shadow: true, reflect: true}), add(one(Q), orange, undefined, {shadow: true, reflect: true}));
    };
    const bench = (x: number, y: number, s: -1 | 1, l = 3.2) => {
      const F: THREE.BufferGeometry[] = [box(0.36, 0.05, l, x, y, 0.45)], G: THREE.BufferGeometry[] = [], T: THREE.BufferGeometry[] = [], P: THREE.BufferGeometry[] = [];
      for (const e of [-0.42, 0, 0.42]) G.push(box(0.05, 0.43, 0.05, x - 0.13, y + e * l, 0.215), box(0.05, 0.43, 0.05, x + 0.13, y + e * l, 0.215), box(0.30, 0.04, 0.05, x, y + e * l, 0.40));
      for (const e of [-0.33, 0.10]) { const g = new RoundedBoxGeometry(0.30, 0.09, 0.40, 2, 0.03), p = W(x, y + e * l, 0.52); T.push(g.translate(p.x, p.y, p.z)); }
      for (const e of [-0.12, -0.07, 0.30, 0.35, 0.40]) { const p = W(x + 0.03, y + e * l, 0.585); P.push(new THREE.CylinderGeometry(0.036, 0.036, 0.20, 14).translate(p.x, p.y, p.z), new THREE.CylinderGeometry(0.018, 0.030, 0.05, 12).translate(p.x, p.y + 0.125, p.z)); }
      keep(s, add(one(F), birch, undefined, {shadow: true, reflect: true}), add(one(G), metal, undefined, {shadow: true}), add(one(T), cloth, undefined, {shadow: true, reflect: true}), add(one(P), navy, undefined, {shadow: true, reflect: true}));
    };
    if (c.racks !== false) { rack(-10.9, 15.9, -1); rack(-10.9, 17.7, -1); }
    if (c.benches !== false) { bench(-12.1, 6.2, -1); bench(-12.1, 21.6, -1); bench(12.1, 10.4, 1); bench(12.1, 20.2, 1); }
    if (c.board !== false) {
      const x = -11.3, y = 11.9, F: THREE.BufferGeometry[] = [rod([x, y - 0.85, 0.06], [x, y - 0.85, 2.02], 0.022), rod([x, y + 0.85, 0.06], [x, y + 0.85, 2.02], 0.022), rod([x, y - 0.85, 0.32], [x, y + 0.85, 0.32], 0.018)];
      for (const e of [-0.85, 0.85]) F.push(rod([x - 0.3, y + e, 0.06], [x + 0.3, y + e, 0.06], 0.022));
      F.push(box(0.035, 1.16, 1.72, x, y, 1.42));
      const q = plane(1.62, 1.07, lit('trboard', {map: boardTex(), roughness: 0.35}), x + 0.025, y, 1.42, inward['-1']);
      keep(-1, add(one(F), metal, undefined, {shadow: true, reflect: true}), q);
    }
    if (c.shelf !== false) for (const [k, y] of [['A', Y0 + 0.45], ['B', Y1 - 0.45]] as const) {
      const x = k === 'A' ? 9.6 : -9.6, F: THREE.BufferGeometry[] = [], Q: THREE.BufferGeometry[] = [], B: THREE.BufferGeometry[] = [], T: THREE.BufferGeometry[] = [];
      for (const z of [0.25, 0.85, 1.45, 2.05]) F.push(box(2.4, 0.04, 0.5, x, y, z));
      for (const e of [-1.18, 1.18]) for (const q of [-0.22, 0.22]) F.push(rod([x + e, y + q, 0], [x + e, y + q, 2.1], 0.02));
      for (let i = 0; i < 8; i++) Q.push(ball(x - 0.98 + i * 0.28, y, 0.395));
      for (let i = 0; i < 4; i++) { const g = new RoundedBoxGeometry(0.40, 0.26, 0.34, 2, 0.05), p = W(x - 0.85 + i * 0.52, y, 1.0); (i % 2 ? T : B).push(g.translate(p.x, p.y, p.z)); }
      for (let i = 0; i < 3; i++) { const g = new RoundedBoxGeometry(0.6, 0.34, 0.40, 2, 0.06), p = W(x - 0.75 + i * 0.75, y, 1.65); T.push(g.translate(p.x, p.y, p.z)); }
      keep(k, add(one(F), metal, undefined, {shadow: true, reflect: true}), add(one(Q), orange), add(one(B), gildet), add(one(T), navy));
    }
    for (const k of [-1, 1, 'A', 'B'] as const) this.sets.push({on: k, obj: sides[`${k}`]});
    if (c.flip) for (const m of all) { m.position.set(-m.position.x, m.position.y, -28 - m.position.z); m.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI)); }
  }
  /** cam in three.js space */
  update(cam: THREE.Vector3) {
    const g = this.flip ? -1 : 1, x = cam.x * g, y = this.flip ? 28 + cam.z : -cam.z, near = {'-1': x < -ROOM.X + 1.6, '1': x > ROOM.X - 1.6, A: y < ROOM.Y0 + 1.2, B: y > ROOM.Y1 - 1.2};
    for (const s of this.sets) for (const o of s.obj) o.visible = !near[`${s.on}`];
    for (const o of this.ceiling) o.visible = cam.y < ROOM.H - 1.5;
  }
}
