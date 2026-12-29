// E2A Sports Engine · padel: surfaces, enclosure and the eleven strokes. Court rules come from the FIP; coefficients marked (a) are approximations chosen to look
// and time right against the rule for the ball (rebound 135-145 cm from 254 cm on a hard floor), not laboratory values.
import type {BallSpec, Collider, Hit, Sample, Surface, V3} from '../../core/physics/ball';
import {aim, cross, fly, mul, PADEL_BALL, unit} from '../../core/physics/ball';

export const COURT = {W: 10, L: 20, NET: 10, SERVICE: 6.95, netMid: 0.88, netPost: 0.92, glass: 3, back: 4};
export const netHeight = (x: number) => COURT.netMid + (COURT.netPost - COURT.netMid) * (Math.abs(x) / 5) ** 2;
export const SURFACES = {
  /** hard reference floor of the ball test */ test: {name: 'hard', e: 0.812, eDrop: 0.0055, mu: 0.6},
  turf: {name: 'turf', e: 0.790, eDrop: 0.0085, mu: 0.52},      // (a) sand-dressed turf: a little deader than the test floor
  glass: {name: 'glass', e: 0.76, eDrop: 0.0070, mu: 0.22},       // (a) smooth: the ball slides, keeps most of its spin
  mesh: {name: 'mesh', e: 0.45, eDrop: 0.0060, mu: 0.60},        // (a) gives way; the real rebound is irregular, this one is its mean
  net: {name: 'net', e: 0.10, eDrop: 0, mu: 0.5},                // (a)
  racket: {name: 'racket', e: 0.72, eDrop: 0.0060, mu: 0.45},     // (a) EVA core, rough face
} satisfies Record<string, Surface>;
/** what a wall is made of at a height, `d` = distance from the back wall for side walls */
export const wallSurface = (side: boolean, d: number, z: number): Surface | null => {
  if (!side) return z < 3 ? SURFACES.glass : z < 4 ? SURFACES.mesh : null;
  if (d < 2) return z < 3 ? SURFACES.glass : z < 4 ? SURFACES.mesh : null;
  if (d < 4) return z < 2 ? SURFACES.glass : z < 3 ? SURFACES.mesh : null;
  if (d > 9.1 && z < 2.05) return null;      // access opening beside the net
  return z < 3 ? SURFACES.mesh : null;
};
const plane = (axis: 0 | 1 | 2, at: number, dir: 1 | -1, name: string, surf: (p: V3) => Surface | null, stop?: number): Collider => ({name, sweep: (a, b, r) => {
  const lim = at + dir * r, da = (a[axis] - lim) * dir, db = (b[axis] - lim) * dir;
  if (db >= 0 || da < -r) return null;
  const u = da <= 0 ? 0 : da / (da - db), p = [0, 1, 2].map((i) => a[i] + (b[i] - a[i]) * u) as V3, s = surf(p); if (!s) return null;
  const n: V3 = [0, 0, 0]; n[axis] = dir; return {u, n, surface: s, stop};
}});
export const PADEL_COLLIDERS: Collider[] = [
  plane(2, 0, 1, 'floor', () => SURFACES.turf),
  plane(0, -5, 1, 'wall', (p) => (p[1] < 0 || p[1] > 20 ? null : wallSurface(true, Math.min(p[1], 20 - p[1]), p[2]))), plane(0, 5, -1, 'wall', (p) => (p[1] < 0 || p[1] > 20 ? null : wallSurface(true, Math.min(p[1], 20 - p[1]), p[2]))),
  plane(1, 0, 1, 'wall', (p) => (Math.abs(p[0]) > 5 ? null : wallSurface(false, 0, p[2]))), plane(1, 20, -1, 'wall', (p) => (Math.abs(p[0]) > 5 ? null : wallSurface(false, 0, p[2]))),
  {name: 'net', sweep: (a, b, r) => { const s = a[1] < 10 ? -1 : 1, lim = 10 + s * r, da = (a[1] - lim) * s, db = (b[1] - lim) * s; if (db >= 0 || da < -2 * r) return null; const u = da <= 0 ? 0 : da / (da - db), x = a[0] + (b[0] - a[0]) * u, z = a[2] + (b[2] - a[2]) * u; return Math.abs(x) < 5 && z - r < netHeight(x) ? {u, n: [0, s, 0], surface: SURFACES.net, stop: 0.35} : null; }},
];
export type ShotName = 'flat' | 'topspin' | 'backspin' | 'sidespin' | 'lob' | 'volley' | 'bandeja' | 'vibora' | 'smash' | 'chiquita' | 'bajada';
/** height of the contact, flight time to the bounce, spin in rpm: top (+) / back (-), side (+ = the ball curves to the left of its way), and the target that suits the stroke.
 *  Speeds follow from distance and time. All are (a): typical amateur-to-advanced strokes, meant to be told apart, not measured players */
export type Shot = {label: string; from: V3; to: [number, number]; T: number; top: number; side: number; text: string};
export const SHOTS: Record<ShotName, Shot> = {
  flat: {label: 'PLANO', from: [1.2, 3.2, 0.95], to: [-1.6, 16.4], T: 0.98, top: 150, side: 0, text: 'Casi sin efecto: la trayectoria la mandan gravedad y aire'},
  topspin: {label: 'LIFTADO', from: [1.2, 3.2, 0.85], to: [-1.6, 15.6], T: 0.92, top: 1900, side: 0, text: 'El efecto empuja la bola hacia abajo y acelera el bote'},
  backspin: {label: 'CORTADO', from: [1.2, 3.2, 1.05], to: [-1.6, 16.0], T: 1.12, top: -1700, side: 0, text: 'La bola flota y el bote sale bajo y lento'},
  sidespin: {label: 'LATERAL', from: [1.2, 3.2, 1.05], to: [-1.6, 16.0], T: 1.08, top: -300, side: 1900, text: 'Curva en el aire y cambio de dirección en el cristal'},
  lob: {label: 'GLOBO', from: [1.6, 2.2, 0.7], to: [-2.6, 18.2], T: 2.05, top: 350, side: 0, text: 'Altura y tiempo: gana la red'},
  volley: {label: 'VOLEA', from: [1.6, 7.4, 1.05], to: [0.2, 15.95], T: 0.64, top: -700, side: 0, text: 'Contacto corto, sin preparación larga'},
  bandeja: {label: 'BANDEJA', from: [1.8, 6.2, 2.25], to: [-2.9, 17.3], T: 0.92, top: -900, side: 700, text: 'Golpe alto cortado para conservar la red'},
  vibora: {label: 'VÍBORA', from: [1.8, 6.4, 2.10], to: [-3.4, 17.0], T: 0.80, top: -500, side: 2100, text: 'Lateral y cortado: muerde en el cristal'},
  smash: {label: 'REMATE', from: [0.6, 6.8, 2.75], to: [0.8, 14.0], T: 0.34, top: 900, side: 0, text: 'Potencia desde arriba'},
  chiquita: {label: 'CHIQUITA', from: [-1.4, 3.0, 0.55], to: [0.3, 12.6], T: 0.94, top: 250, side: 0, text: 'Lenta y baja, a los pies'},
  bajada: {label: 'BAJADA DE PARED', from: [-1.8, 2.6, 1.95], to: [1.8, 16.2], T: 0.80, top: 700, side: 0, text: 'Desde el rebote alto del cristal, hacia delante'},
};
const RPM = (2 * Math.PI) / 60;
/** spin vector for a direction of flight: topspin turns about the axis on the left of the way, sidespin about the vertical */
export const spinOf = (dir: V3, top: number, side: number): V3 => { const l = unit(cross([0, 0, 1], dir)), t = mul(l, top * RPM); return [t[0], t[1], t[2] + side * RPM]; };
export type Played = {samples: Sample[]; hits: Hit[]; v0: V3; w0: V3};
export const playShot = (s: Shot, o: {after?: number; ball?: BallSpec; colliders?: Collider[]} = {}): Played => {
  const b = o.ball ?? PADEL_BALL, w0 = spinOf([s.to[0] - s.from[0], s.to[1] - s.from[1], 0], s.top, s.side), v0 = aim(b, s.from, w0, s.to, s.T);
  return {...fly(b, s.from, v0, w0, {until: s.T + (o.after ?? 0.9), colliders: o.colliders ?? PADEL_COLLIDERS}), v0, w0};
};
