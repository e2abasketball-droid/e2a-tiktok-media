// E2A Sports Engine · padel: turns a baked flight (positions only) into a ball that also spins. Between two contacts the spin is the one the stroke gives (config),
// at a contact it follows from friction with the surface (core/physics bounce). Orientation is integrated once before the first frame.
import * as THREE from 'three';
import type {V3} from '../../core/physics/ball';
import {bounce, len, PADEL_BALL, sub} from '../../core/physics/ball';
import {spinOf, SURFACES} from './physics';
export type FlightEvent = {k: string; t: number; p: V3; surf: string; wall?: string};
export type StrokeSpin = Record<string, {top: number; side: number}>;
export class SpinTrack {
  private q: Float32Array; private seg: {t: number; w: V3; why: string}[] = []; readonly fps = 240; private n: number;
  constructor(ball: (t: number) => V3, end: number, events: FlightEvent[], hits: Record<string, [number, V3]>, strokes: StrokeSpin) {
    const vel = (t: number, s: 1 | -1): V3 => { const a = ball(t + s * 0.004), b = ball(t + s * 0.016), d = sub(b, a); return [d[0] / (s * 0.012), d[1] / (s * 0.012), d[2] / (s * 0.012)]; };
    const all = [...events.filter((e) => e.k !== 'roll').map((e) => ({t: e.t, e, hit: ''})), ...Object.entries(hits).map(([k, h]) => ({t: h[0], e: null, hit: k}))].sort((a, b) => a.t - b.t); let w: V3 = [0, 0, 0]; this.seg.push({t: 0, w, why: 'hand'});
    for (const c of all) {
      if (c.e) { const v = vel(c.t, -1), n: V3 = c.e.k === 'bounce' ? [0, 0, 1] : c.e.k === 'net' ? [0, -Math.sign(v[1]) || 1, 0] : c.e.wall === 'back' ? [0, -Math.sign(v[1]), 0] : [-Math.sign(c.e.p[0]), 0, 0], s = c.e.k === 'bounce' ? SURFACES.turf : c.e.k === 'net' ? SURFACES.net : SURFACES.glass; w = bounce(PADEL_BALL, v, w, n, s).w; if (c.e.k === 'net') w = [w[0] * 0.4, w[1] * 0.4, w[2] * 0.4]; }
      else { const v = vel(c.t, 1), s = strokes[c.hit]; w = s ? spinOf([v[0], v[1], 0], s.top, s.side) : [0, 0, 0]; }
      this.seg.push({t: c.t, w, why: c.hit || c.e!.k});
    }
    const roll = events.find((e) => e.k === 'roll'), N = (this.n = Math.ceil(end * this.fps) + 2), Q = new THREE.Quaternion(), D = new THREE.Quaternion(), A = new THREE.Vector3(); this.q = new Float32Array(N * 4);
    for (let i = 0; i < N; i++) { Q.toArray(this.q, i * 4); const t = i / this.fps, dt = 1 / this.fps; let o = this.at(t).w; if (roll && t >= roll.t) { const v = vel(t, 1), k = 1 / PADEL_BALL.radius; o = [-v[1] * k, v[0] * k, 0]; } const l = len(o); if (l > 1e-6) { A.set(o[0] / l, o[2] / l, -o[1] / l); Q.premultiply(D.setFromAxisAngle(A, l * dt)).normalize(); } }
  }
  /** spin in rad/s and where it comes from */
  at(t: number) { let s = this.seg[0]; for (const q of this.seg) if (q.t <= t) s = q; const k = Math.exp(-PADEL_BALL.spinDecay * (t - s.t)); return {w: [s.w[0] * k, s.w[1] * k, s.w[2] * k] as V3, why: s.why}; }
  orient(t: number, o: THREE.Quaternion) { const x = Math.max(0, Math.min(this.n - 1.001, t * this.fps)), i = Math.floor(x), a = new THREE.Quaternion().fromArray(this.q, i * 4), b = new THREE.Quaternion().fromArray(this.q, i * 4 + 4); return o.slerpQuaternions(a, b, x - i); }
}
