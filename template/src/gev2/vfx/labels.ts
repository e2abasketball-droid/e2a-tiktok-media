// E2A Graphics Engine V2, tactical effects: WORDS IN THE SCENE. Short words that stand above a player (thin stem, small rule in the colour of the
// idea) or lie on the floor turned to the camera. Size is set on the screen (cap height in px of a 1080 wide frame, never under 34), the
// place comes from place.ts. They write depth, so the lens blur leaves them sharp.
import * as THREE from 'three';
import type {Anim, RigDesc} from '../anim';
import {ballAt, headsOf, hipsAt, P3, poseOf} from '../anim';
import type {Palette} from '../floorLayer';
import {clamp, easeOut, groundAt, smooth} from './geom';
import type {V2} from './geom';
import type {Place, Sample} from './place';
import {placeLabel, SAFE} from './place';
import {LIMIT, NOW} from './lines';

/** on = player, point of the floor or 'ball'; kind stand (above a player) or floor; px = cap height for a 1080 wide frame, never under the px of the profile (lines.ts: 56 tactical, 64 social) */
export type LabelItem = {text: string; beat?: string; on: string | number[]; kind?: 'stand' | 'floor'; clip?: [number, number]; t0?: number; t1?: number; role?: keyof Palette; px?: number; in?: number; out?: number; at?: 'head' | 'feet'; dx?: number; dy?: number};
export const MIN_PX = LIMIT.px;
/** landscape (16:9 Learn) pictures: px stay in units of 1080 wide but the frame is 1920 wide and seen on a screen, not a phone, so the phone floor
 *  (56) would make words 100 real px high; here the floor is 20 (36 real px on 1920 x 1080) */
export const WIDE_MIN_PX = 20;
const CAP = 0.86, FS = 150, PAD = 60;
/** glyphs in white on a soft dark halo (light floors: navy on a light halo) and the small rule under them */
const texture = (text: string, color: string, rule: string, ink: number) => {
  const c = document.createElement('canvas');
  let g = c.getContext('2d')!;
  const font = `400 ${FS}px Anton, Impact, sans-serif`;
  g.font = font;
  g.letterSpacing = '5px';
  const w = Math.ceil(g.measureText(text).width), cap = FS * CAP;
  c.width = w + PAD * 2;
  c.height = Math.ceil(cap + PAD * 2 + 26);
  g = c.getContext('2d')!;
  g.font = font;
  g.letterSpacing = '5px';
  g.textBaseline = 'alphabetic';
  g.textAlign = 'left';
  g.lineJoin = 'round';
  const x = PAD + 2, y = PAD + cap;
  g.strokeStyle = ink > 0.5 ? '#FFFFFF' : '#030814';
  for (const [k, a] of [[52, 0.07], [34, 0.12], [18, 0.22], [8, 0.4]]) { g.lineWidth = k; g.globalAlpha = a; g.strokeText(text, x, y); }
  g.globalAlpha = 1;
  g.fillStyle = color;
  g.fillText(text, x, y);
  g.fillStyle = rule;
  g.fillRect(PAD + w / 2 - Math.min(w * 0.5, 62), y + 20, Math.min(w, 124), 9);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return {t, w: c.width / cap, h: c.height / cap, tw: w / cap, cy: (PAD + cap / 2) / c.height};
};
type One = {it: LabelItem; g: THREE.Group; face: THREE.Mesh; mask: THREE.Mesh; stem?: THREE.Mesh; T: ReturnType<typeof texture>; place: Place; px: number; m: THREE.MeshBasicMaterial; sm?: THREE.MeshBasicMaterial};
export type LabelEnv = {anim: Anim; rigs: Record<string, RigDesc>; pal: Palette; ink: number; W: number; H: number; /** camera and play time at a clip second */ cam: (clip: number) => THREE.PerspectiveCamera; time: (clip: number) => number; dur: number};

export class Labels {
  group = new THREE.Group();
  private L: One[] = [];
  private heads = new Map<string, [number, number, number]>();
  constructor(items: LabelItem[], private e: LabelEnv) {
    for (const it of items) this.L.push(this.build(it));
  }
  /** centre of the head of the drawn body, play metres */
  private head(id: string, t: number): [number, number, number] {
    const k = `${id}|${t.toFixed(4)}`;
    let h = this.heads.get(k);
    if (!h) { const a = this.e.anim, J = headsOf(this.e.rigs[id], a.bones, poseOf(a, id, t), a.players[id].sc), q = J.head; h = [q[0], q[1], q[2] + 0.1]; this.heads.set(k, h); if (this.heads.size > 4000) this.heads.clear(); }
    return h;
  }
  /** steady point above the head: mean over +-0.2 s */
  private top(id: string, t: number): THREE.Vector3 {
    const v = new THREE.Vector3();
    let s = 0;
    for (let j = -4; j <= 4; j++) { const w = Math.exp(-0.5 * (j / 2) ** 2), h = this.head(id, clamp(t + j * 0.05, 0, this.e.anim.duration)); v.addScaledVector(new THREE.Vector3(...P3([h[0], h[1], h[2] + 0.15])), w); s += w; }
    return v.multiplyScalar(1 / s);
  }
  private life(it: LabelItem): [number, number] {
    if (it.clip) return it.clip;
    // play seconds -> clip seconds, by search over the monotone time map
    const f = (t: number | undefined, d: number) => { if (t === undefined) return d; let a = 0, b = this.e.dur; for (let i = 0; i < 24; i++) { const m = (a + b) / 2; if (this.e.time(m) < t) a = m; else b = m; } return (a + b) / 2; };
    return [f(it.t0, 0), f(it.t1, this.e.dur)];
  }
  private px(cam: THREE.PerspectiveCamera, p: THREE.Vector3) { const v = p.clone().project(cam); return {x: (v.x * 0.5 + 0.5) * 1080, y: (0.5 - v.y * 0.5) * 1080 * (this.e.H / this.e.W)}; }
  private build(it: LabelItem): One {
    const {pal, ink, anim} = this.e, T = texture(it.text, ink > 0.5 ? pal.ink : '#FFFFFF', pal[it.role ?? 'attack'], ink), wide = this.e.W > this.e.H, px = wide ? Math.max(WIDE_MIN_PX, it.px ?? 24) : Math.max(MIN_PX, NOW.p.px, it.px ?? 60);
    const [a, b] = this.life(it), S: Sample[] = [], ids = Object.keys(anim.players), scale = this.e.H / this.e.W;
    it.clip = [a, b];
    if (it.kind !== 'floor') for (let i = 0; i < 7; i++) {
      const cs = a + ((b - a) * (i + 0.5)) / 7, t = clamp(this.e.time(cs), 0, anim.duration), cam = this.e.cam(cs), avoid = [], soft: Sample['avoid'] = [];
      for (const id of ids) { const h = new THREE.Vector3(...P3(this.head(id, t))), q = this.px(cam, h), d = cam.position.distanceTo(h), r = (0.15 / (d * Math.tan((cam.fov * Math.PI) / 360))) * 540 * scale; if (h.clone().applyMatrix4(cam.matrixWorldInverse).z < 0) avoid.push({x: q.x, y: q.y, r: r + 6}); }
      for (const id of ids) if (id !== it.on) { const A = this.head(id, t), B = hipsAt(anim, id, t); for (const u of [0.35, 0.8, 1.25]) { const p = new THREE.Vector3(...P3([A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u, A[2] + (B[2] - A[2]) * u])), q = this.px(cam, p); soft.push({x: q.x, y: q.y, r: (0.24 / (cam.position.distanceTo(p) * Math.tan((cam.fov * Math.PI) / 360))) * 540 * scale}); } }
      const bl = new THREE.Vector3(...P3(ballAt(anim, t))), bq = this.px(cam, bl);
      avoid.push({x: bq.x, y: bq.y, r: (0.125 / (cam.position.distanceTo(bl) * Math.tan((cam.fov * Math.PI) / 360))) * 540 * scale + 6});
      // ring, net and board: letters on them read as part of the picture and hide what the ball does there
      for (const [z, r, hard] of [[2.85, 0.34, 1], [3.4, 0.62, 0]]) { const p = new THREE.Vector3(...P3([0, hard ? 1.575 : 1.2, z])); if (p.clone().applyMatrix4(cam.matrixWorldInverse).z > 0) continue; const q = this.px(cam, p); (hard ? avoid : soft).push({x: q.x, y: q.y, r: (r / (cam.position.distanceTo(p) * Math.tan((cam.fov * Math.PI) / 360))) * 540 * scale}); }
      const f = this.foot(it.on, t), F = this.px(cam, new THREE.Vector3(...P3([f[0], f[1], 0]))), top = typeof it.on === 'string' && it.on !== 'ball' ? this.px(cam, this.top(it.on, t)) : this.px(cam, new THREE.Vector3(...P3([f[0], f[1], 0.4])));
      const taken = this.L.filter((o) => o.it.kind !== 'floor' && o.it.clip![0] < b && o.it.clip![1] > a && cs >= o.it.clip![0] && cs <= o.it.clip![1]).map((o) => { const A = o.place.at, q = typeof o.it.on === 'string' && A === 'head' ? this.px(cam, this.top(o.it.on, t)) : this.px(cam, new THREE.Vector3(...P3([...this.foot(o.it.on, t), 0]))), w = o.T.tw * o.px + 24, h = o.px + 30; return [q.x + o.place.dx - w / 2, q.y + o.place.dy - h / 2, q.x + o.place.dx + w / 2, q.y + o.place.dy + h / 2]; });
      S.push({x: top.x, y: top.y, fx: F.x, fy: F.y, avoid, soft, taken});
    }
    const place: Place = it.dx !== undefined || it.dy !== undefined || !S.length ? {dx: it.dx ?? 0, dy: it.dy ?? 0, at: it.at ?? 'head', cost: 0, hits: 0, out: 0} : placeLabel(S, T.tw * px + 10, px + 26, {...SAFE, y1: SAFE.y1 * (scale / (16 / 9)), y0: SAFE.y0 * (scale / (16 / 9))});
    if (place.hits || place.out > 4) console.log(`gev2 label "${it.text}": ${place.hits} overlaps with a face, the ball or the net, ${place.out.toFixed(0)} px outside the safe area`);
    const m = new THREE.MeshBasicMaterial({map: T.t, transparent: true, depthWrite: false, toneMapped: false, depthFunc: it.kind === 'floor' ? THREE.LessEqualDepth : THREE.AlwaysDepth, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8});
    m.color.setScalar(ink > 0.5 ? 1 : 1.7);
    const geo = new THREE.PlaneGeometry(T.w, T.h);
    geo.translate(0, (T.cy - 0.5) * T.h, 0);
    const face = new THREE.Mesh(geo, m), mask = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({map: T.t, alphaTest: 0.82, colorWrite: false, depthFunc: m.depthFunc, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8})), g = new THREE.Group();
    face.renderOrder = 60;
    mask.renderOrder = 61;
    (mask.material as THREE.Material).transparent = true;
    g.add(face, mask);
    const one: One = {it, g, face, mask, T, place, px, m};
    if (it.kind !== 'floor' && place.at === 'head' && place.dy < -40) {
      one.sm = new THREE.MeshBasicMaterial({color: pal[it.role ?? 'attack'], transparent: true, depthWrite: false, depthFunc: THREE.AlwaysDepth, toneMapped: false});
      one.stem = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), one.sm);
      one.stem.renderOrder = 59;
      this.group.add(one.stem);
    }
    g.traverse((o) => { o.frustumCulled = false; });
    this.group.add(g);
    return one;
  }
  private foot(on: string | number[], t: number): V2 { return Array.isArray(on) ? [on[0], on[1]] : on === 'ball' ? (ballAt(this.e.anim, t).slice(0, 2) as V2) : groundAt(this.e.anim, on, t); }
  /** worst case over all words, for quality control */
  report() { return this.L.map((o) => ({text: o.it.text, clip: o.it.clip, px: o.px, ...o.place})); }

  update(t: number, clip: number, cam: THREE.PerspectiveCamera) {
    const R = new THREE.Vector3(), U = new THREE.Vector3(), B = new THREE.Vector3();
    cam.matrixWorld.extractBasis(R, U, B);
    for (const o of this.L) {
      const [a, b] = o.it.clip!, k = Math.min(easeOut((clip - a) / (o.it.in ?? 0.3)), smooth(0, o.it.out ?? 0.24, b - clip));
      o.g.visible = k > 0.002;
      if (o.stem) o.stem.visible = o.g.visible;
      if (!o.g.visible) continue;
      o.m.opacity = k;
      (o.mask.material as THREE.MeshBasicMaterial).alphaTest = 0.82;
      o.mask.visible = k > 0.6;
      const f = this.foot(o.it.on, t);
      if (o.it.kind === 'floor') {
        // on the wood, turned to the camera; size so that the cap height on screen is px, whatever the pitch
        const p = new THREE.Vector3(...P3([f[0] + (o.it.dx ?? 0), f[1] + (o.it.dy ?? 0), 0.005])), d = cam.position.distanceTo(p), sinE = Math.max(0.25, Math.abs(cam.position.y - p.y) / d);
        const s = (o.px * 2 * d * Math.tan((cam.fov * Math.PI) / 360)) / (1080 * (this.e.H / this.e.W)) / sinE, yaw = Math.atan2(B.x, B.z);
        o.g.position.copy(p);
        o.g.quaternion.setFromEuler(new THREE.Euler(-Math.PI / 2, yaw, 0, 'YXZ'));
        o.g.scale.set(s * Math.max(0.62, sinE ** 0.35), s, s);
        continue;
      }
      const on = o.it.on, base = o.place.at === 'head' && typeof on === 'string' && on !== 'ball' ? this.top(on, t) : new THREE.Vector3(...P3([f[0], f[1], 0]));
      const z = -base.clone().applyMatrix4(cam.matrixWorldInverse).z, wpp = (2 * z * Math.tan((cam.fov * Math.PI) / 360)) / (1080 * (this.e.H / this.e.W)), rise = (1 - k) * 12;
      o.g.position.copy(base).addScaledVector(R, o.place.dx * wpp).addScaledVector(U, (-o.place.dy - rise) * wpp);
      o.g.quaternion.setFromRotationMatrix(cam.matrixWorld);
      o.g.scale.setScalar(o.px * wpp);
      if (o.stem && o.sm) {
        // thin line from the word to the head, also when the word had to step aside; it grows out of the word
        const x = o.place.dx, y = -o.place.dy - rise - o.px * 0.5 - 34, n = Math.hypot(x, y) || 1, L = Math.max(0, n) * k, m = 8 + (y * (n - L / 2)) / n;
        o.stem.visible = L > 6 && y > 6;
        o.stem.position.copy(base).addScaledVector(R, ((x * (n - L / 2)) / n) * wpp).addScaledVector(U, m * wpp);
        o.stem.quaternion.copy(o.g.quaternion).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), Math.atan2(-x, y)));
        o.stem.scale.set(3.2 * wpp, L * wpp, 1);
        o.sm.opacity = 0.9 * k;
      }
    }
  }
}
