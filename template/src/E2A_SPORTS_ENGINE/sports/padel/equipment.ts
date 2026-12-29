// E2A Sports Engine · padel: racket and ball. Racket inside the FIP limits (45.5 x 26 cm, 38 mm): moulded frame, carbon faces with drilled holes and chamfers, open
// bridge, wound overgrip, butt cap with cord. Frame of reference: origin = centre of the grip, +Y = to the head, +Z = face normal, centre of the face at y = 0.215.
import * as THREE from 'three';
import {CARBON_GLSL, MATERIALS, rubber, tennisBallFelt} from '../../core/materials/library';
import {lit, num, surface} from '../../core/shaders/surface';
import type {Kit} from '../../branding';
import {PADEL_BALL} from '../../core/physics/ball';

const TOP = 0.350, BOT = 0.070, HALF = 0.130, THICK = 0.0375;
const half = (y: number) => { const c = 0.222; if (y >= c) return HALF * Math.sqrt(Math.max(0, 1 - ((y - c) / (TOP - c)) ** 2.15)); const u = (c - y) / (c - BOT); return HALF * (1 - 0.80 * u ** 2.4); };
const contour = (inset: number, n = 56) => { const r: THREE.Vector2[] = []; for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI, y = (TOP + BOT) / 2 - ((TOP - BOT) / 2) * Math.cos(a); r.push(new THREE.Vector2(half(y), y)); } const all = [...r, ...r.slice(1, -1).reverse().map((p) => new THREE.Vector2(-p.x, p.y))]; if (!inset) return all; return all.map((p, i) => { const a = all[(i - 1 + all.length) % all.length], b = all[(i + 1) % all.length], t = b.clone().sub(a).normalize(); return new THREE.Vector2(p.x - t.y * inset, p.y + t.x * inset); }); };
/** real holes: 13 mm pitch fields, 11 mm bore, edge distance kept */
export const HOLES = (() => { const h: [number, number, number][] = []; for (let j = 0; j < 9; j++) for (let i = -5; i <= 5; i++) { const y = 0.146 + j * 0.0205, x = (i + (j % 2 ? 0.5 : 0)) * 0.0235; if (Math.abs(x) > half(y) - 0.032 || y > TOP - 0.036) continue; h.push([x, y, 0.0056]); } return h; })();
let cache: {head: THREE.BufferGeometry; frame: THREE.BufferGeometry; grip: THREE.BufferGeometry; rim: THREE.BufferGeometry} | undefined;
const geo = () => {
  if (cache) return cache;
  const s = new THREE.Shape(contour(0.007)), br = new THREE.Path(); br.moveTo(0, 0.0835); br.lineTo(0.0185, 0.116); br.quadraticCurveTo(0, 0.127, -0.0185, 0.116); br.closePath(); s.holes.push(br);
  for (const [x, y, r] of HOLES) { const c = new THREE.Path(); c.absellipse(x, y, r, r, 0, Math.PI * 2, true); s.holes.push(c); }
  const b = 0.0011, head = new THREE.ExtrudeGeometry(s, {depth: THICK - 0.002 - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelOffset: -b, bevelSegments: 2, curveSegments: 12, steps: 1}); head.translate(0, 0, -(THICK - 0.002 - 2 * b) / 2);
  // frame: a rounded box section swept round the head
  const path = contour(0.0055, 72), K: [number, number][] = []; for (let i = 0; i < 20; i++) { const a = (i / 20) * Math.PI * 2, c = Math.cos(a), q = Math.sin(a), p = 0.42; K.push([Math.sign(c) * Math.abs(c) ** p * 0.0056, Math.sign(q) * Math.abs(q) ** p * THICK / 2]); }
  const P: number[] = [], I: number[] = [], U: number[] = [], n = path.length; let len = 0;
  path.forEach((p, i) => { const a = path[(i - 1 + n) % n], c = path[(i + 1) % n], t = c.clone().sub(a).normalize(); if (i) len += p.distanceTo(path[i - 1]); K.forEach(([o, z], j) => { P.push(p.x + t.y * o, p.y - t.x * o, z); U.push(len, j / K.length); const q = ((i + 1) % n) * K.length, k = (j + 1) % K.length; I.push(i * K.length + j, q + j, i * K.length + k, i * K.length + k, q + j, q + k); }); });
  const frame = new THREE.BufferGeometry(); frame.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); frame.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); frame.setIndex(I); frame.computeVertexNormals();
  // overgrip: a tape wound upwards, every turn lies on the one below
  const gp: number[] = [], gi: number[] = [], gu: number[] = [], R = 150, A = 26; for (let j = 0; j <= R; j++) for (let i = 0; i <= A; i++) { const y = -0.058 + (0.138 * j) / R, a = (i / A) * Math.PI * 2, turn = (((y / 0.0165 - i / A) % 1) + 1) % 1, r = 0.0156 + 0.0009 * (1 - turn) - 0.0007 * Math.exp(-((turn / 0.05) ** 2)) + (y < -0.045 ? 0.0014 * ((-0.045 - y) / 0.013) : 0); gp.push(Math.cos(a) * r * 1.07, y, Math.sin(a) * r * 0.93); gu.push(turn, y); if (i < A && j < R) { const q = j * (A + 1) + i; gi.push(q, q + A + 1, q + 1, q + 1, q + A + 1, q + A + 2); } }
  const grip = new THREE.BufferGeometry(); grip.setAttribute('position', new THREE.Float32BufferAttribute(gp, 3)); grip.setAttribute('uv', new THREE.Float32BufferAttribute(gu, 2)); grip.setIndex(gi); grip.computeVertexNormals();
  const rim = new THREE.CylinderGeometry(0.0188, 0.0162, 0.018, 28);
  return (cache = {head, frame, grip, rim});
};
export type RacketLook = Kit['racket'];
export const buildRacket = (l: RacketLook) => {
  const G = geo(), g = new THREE.Group(), C = MATERIALS.carbon;
  const face = surface({key: `racketface|${JSON.stringify(l)}`, bump: 0.7, base: {color: l.face, roughness: 0.48, metalness: 0.10, clearcoat: 0.22, clearcoatRoughness: 0.42, specularIntensity: 0.6}, decl: CARBON_GLSL, paint: /* glsl */ `
      vec2 t = twill(Lp.xy, ${num(C.tow)}); float k = keep(px, ${num(C.tow * 0.8)}), w = max(fwidth(Lp.x), fwidth(Lp.y)) + 1e-5, side = smoothstep(0.75, 0.45, abs(normalize(vSN).z * 0.0 + (abs(Lp.z) > ${num((THICK - 0.002) / 2 - 0.0014)} ? 1.0 : 0.0)));
      col *= mix(1.0, t.x, 0.65 * k); rough += 0.08 * t.y * k; vec3 acc = ${lit(l.accent)};
      float d = Lp.x * 0.78 + (Lp.y - 0.215) * 0.62; float s1 = smoothstep(w, -w, abs(d - 0.052) - 0.0135), s2 = smoothstep(w, -w, abs(d - 0.081) - 0.0036), s3 = smoothstep(w, -w, abs(d + 0.075) - 0.0060);
      col = mix(col, acc, max(s1, max(s2, s3)));
      float gr = e2aN2(Lp.xy * 2600.0); h = 0.00008 * gr * keep(px, 0.0006); rough += 0.10 * (gr - 0.5) * keep(px, 0.0006);                 // sanded paint that bites the ball
      col *= 0.94 + 0.10 * fbm2(Lp.xy * 24.0); rough += 0.10 * smoothstep(0.55, 0.75, fbm2(Lp.xy * vec2(60.0, 22.0)));                             // use marks
      col = mix(col, vec3(0.012), side); shut = mix(1.0, 0.45, side);`});
  const frame = surface({key: `racketframe|${l.edge}`, bump: 0.3, base: {color: l.edge, roughness: 0.34, metalness: 0.05, clearcoat: 0.6, clearcoatRoughness: 0.18}, paint: 'float b_ = smoothstep(0.0128, 0.0120, abs(Lp.z)) * smoothstep(0.24, 0.26, Lp.y); col = mix(col, vec3(0.015, 0.017, 0.02), b_ * 0.92); rough += 0.15 * b_; h = 0.0002 * e2aN2(vec2(U.x * 900.0, U.y * 90.0)) * b_ * keep(px, 0.002);'});
  const tape = surface({key: `overgrip|${l.grip}`, bump: 0.8, base: {color: l.grip, roughness: 0.90, metalness: 0}, paint: 'float hole = 1.0 - smoothstep(0.10, 0.22, length(fract(vec2(U.x * 5.0, atan(Lp.z, Lp.x) * 5.0)) - 0.5)); float k = keep(px, 0.0025); col *= 1.0 - 0.28 * hole * k; h = -0.0002 * hole * k; col *= 1.0 - 0.45 * exp(-U.x / 0.035); col *= 0.90 + 0.14 * fbm2(vec2(U.y * 60.0, atan(Lp.z, Lp.x) * 2.0));'});
  const m = (q: THREE.BufferGeometry, k: THREE.Material, y = 0) => { const o = new THREE.Mesh(q, k); o.position.y = y; g.add(o); return o; }, cap = rubber({color: '#101315', rough: 0.6});
  m(G.head, face); m(G.frame, frame); m(G.grip, tape); m(G.rim, rubber({color: l.edge, rough: 0.5}), 0.082).scale.z = 0.95; m(new THREE.CylinderGeometry(0.0182, 0.0186, 0.010, 28), cap, -0.063); const ring = m(new THREE.TorusGeometry(0.0042, 0.0012, 8, 18), cap, -0.0705); ring.rotation.y = Math.PI / 2;
  g.traverse((o) => { const q = o as THREE.Mesh; if (q.isMesh) { q.castShadow = q.receiveShadow = true; q.layers.enable(1); q.frustumCulled = false; } });
  return g;
};
/** ball: core with relief, plus shells of single hairs that are only drawn when the ball is large in the picture */
export class PadelBall {
  group = new THREE.Group();
  private hair: THREE.Mesh[] = [];
  readonly radius = PADEL_BALL.radius;
  constructor(shells: number, color?: string) {
    const o = color ? {color} : {}, R = this.radius, core = new THREE.Mesh(new THREE.SphereGeometry(R, 64, 40), tennisBallFelt(R, o)); core.castShadow = true; core.receiveShadow = true; core.layers.enable(1); this.group.add(core);
    for (let i = 1; i <= shells; i++) { const u = i / shells, h = new THREE.Mesh(new THREE.SphereGeometry(R * (1 + 0.030 * u), 64, 40), tennisBallFelt(R, o, u)); h.layers.enable(1); h.receiveShadow = true; this.hair.push(h); this.group.add(h); }
  }
  /** px = diameter on the screen */
  detail(px: number) { for (const h of this.hair) h.visible = px > 70; }
}
