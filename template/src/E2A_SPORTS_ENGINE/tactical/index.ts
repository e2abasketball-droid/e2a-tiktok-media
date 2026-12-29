// E2A Sports Engine · tactical layer: draws the list of a shot. The older padel graphics (trail, zone, gap, ring, angle ...) are used as they are, in the colours of the brand.
import * as THREE from 'three';
import {Graphics} from '../../padel/v2/gfx';
import type {Track} from '../../padel/v2/gfx';
import type {Gfx} from '../../padel/v2/spec';
import {smooth} from '../../padel/v2/spec';
import type {Brand} from '../branding';
import type {V3} from '../core/physics/ball';
import {fly, len, PADEL_BALL, unit} from '../core/physics/ball';
import {PADEL_COLLIDERS, playShot} from '../sports/padel/physics';
import {FLAT, paint, PX, quad, Ribbon, v3} from './draw';
import {heat} from './heatmaps';
import type {Tactic} from './spec';

export type TacticContext = Track & {spin: (t: number) => {w: V3}; vel: (t: number, s: 1 | -1) => V3; ghost: (id: string, color: string) => {show: (play: number, move: [number, number], a: number, v: number) => void; hide: () => void}};
type Item = {t: Tactic; o: THREE.Object3D; draw: (v: number, play: number, a: number, cam: THREE.PerspectiveCamera, H: number) => void; off?: () => void};
const DASH = 'uniform float uS, uT, uDash, uHead;\n';
/** core line with a soft halo; dashed ones run slowly towards their end */
const FLIGHT = `float y = abs(vQ.y), s = vQ.x, w = fwidth(vQ.y) + 1e-5; float core = clamp(0.5 - (y - 0.36) / w, 0.0, 1.0), halo = pow(max(0.0, 1.0 - y), 2.4) * 0.26; float cut = cov(s - uS);
  if (uDash > 0.5) { float p = 0.36; core *= cov(abs(mod(s - uT * 0.45, p) - p * 0.5) - p * 0.28); halo *= 0.55; } float tip = uHead * smoothstep(uS - 0.5, uS, s); c = mix(uC, vec3(1.0, 0.98, 0.94) * 1.3, 0.5 * core * tip); a = cut * max(core, halo) * mix(0.75, 1.0, tip) * smoothstep(0.0, 0.25, s);`;
export class TacticalLayer {
  group = new THREE.Group(); private old: Graphics; private items: Item[] = [];
  constructor(gfx: Gfx[], tac: Tactic[], private b: Brand, private C: TacticContext, private k: number) {
    const map: Record<string, string> = {orange: b.colors.primary, petrol: b.colors.signal, white: '#FFFFFF'};
    this.old = new Graphics(gfx.map((g) => ({...g, color: map[g.color ?? (g.k === 'move' || g.k === 'doubt' ? 'petrol' : g.k === 'text' || g.k === 'hit' ? 'white' : 'orange')] ?? g.color})), C, k); PX.value = 1.4 * k; this.group.add(this.old.group);
    // the chevrons of the padel studio run towards +y with their tips back: turned round here, the original stays as it was approved
    this.old.group.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.ShaderMaterial | undefined; if (m?.isShaderMaterial) m.fragmentShader = m.fragmentShader.replace('(y - abs(x) * 0.55 - uT', '(y + abs(x) * 0.55 - uT'); });
    for (const t of tac) { const i = this.make(t); this.items.push(i); this.group.add(i.o); }
  }
  private col(c: string | undefined, k = 1.1) { const b = this.b.colors, m: Record<string, string> = {orange: b.primary, primary: b.primary, petrol: b.signal, signal: b.signal, white: '#FFFFFF'}; return new THREE.Color(m[c ?? 'orange'] ?? c).multiplyScalar(k); }
  private flight(pts: V3[], color: string | undefined, dash: boolean, px: number) {
    const m = paint(FLIGHT, {uS: {value: 1}, uT: {value: 0}, uDash: {value: dash ? 1 : 0}, uHead: {value: dash ? 0 : 1}}, {}, DASH), P = pts.map((p) => v3(p)), al = [0]; for (let i = 1; i < P.length; i++) al.push(al[i - 1] + P[i].distanceTo(P[i - 1])); const R = new Ribbon(P.length, m, 8), L = al[al.length - 1];
    m.uniforms.uC.value = this.col(color); if (m.uniforms.uC.value.b < 0.25 * m.uniforms.uC.value.r) m.uniforms.uK.value = 1.7;
    return {o: R.o, L, draw: (v: number, grow: number, a: number, cam: THREE.PerspectiveCamera, H: number) => { R.set(P, al, () => (px * this.k) / 2 / 0.36, cam, H); m.uniforms.uS.value = L * grow; m.uniforms.uA.value = a; m.uniforms.uT.value = v; }};
  }
  private path(from: V3, to: [number, number], T: number, top = 0, side = 0, after = 0, noWalls = false) { const r = playShot({label: '', from, to, T, top, side, text: ''}, {after, colliders: noWalls ? [PADEL_COLLIDERS[0]] : PADEL_COLLIDERS}), s = r.samples; return s.filter((_, i) => i % 6 === 0 || i === s.length - 1).map((q) => q.p); }
  private landing(p: [number, number], color?: string) { const m = paint('float d = length(vQ); float r = line(d - 0.24, 0.012), dot_ = cov(d - 0.045), w = 1.0 - fract(uT * 0.7); a = max(max(r, dot_), line(d - 0.24 - 0.22 * (1.0 - w), 0.006) * w * 0.7) * uS;', {uS: {value: 1}, uT: {value: 0}}, FLAT, 'uniform float uS, uT;\n'), o = new THREE.Mesh(quad(1.2, 1.2), m); m.uniforms.uC.value = this.col(color); o.position.set(p[0], 0.013, -p[1]); o.renderOrder = 3; return {o, m}; }
  private make(t: Tactic): Item {
    const grown = (v: number, d = 0.7) => (t.grow ? smooth(t.grow[0], t.grow[1], v) : smooth(t.t0, t.t0 + d, v));
    if (t.k === 'flight') { const f = this.flight(this.path(t.from, t.to, t.T, t.top, t.side, t.after ?? 0, t.noWalls), t.color, t.dash !== false, t.px ?? 5), g = new THREE.Group(), l = this.landing(t.to, t.color); g.add(f.o); if (t.mark !== false) g.add(l.o); return {t, o: g, draw: (v, _p, a, cam, H) => { const u = grown(v); f.draw(v, u, a, cam, H); l.m.uniforms.uA.value = a; l.m.uniforms.uS.value = smooth(0.8, 1, u); l.m.uniforms.uT.value = v; }}; }
    if (t.k === 'options') {
      const g = new THREE.Group(), L = t.list.map((q) => { const f = this.flight(this.path(t.from, q.to, q.T, q.top, q.side), q.color ?? (q.chosen ? 'orange' : 'white'), !q.chosen, q.chosen ? 7 : 4.5), l = this.landing(q.to, q.color ?? (q.chosen ? 'orange' : 'white')); g.add(f.o, l.o); return {q, f, l}; }), last = t.t0 + t.step * (L.length - 1);
      return {t, o: g, draw: (v, _p, a, cam, H) => L.forEach(({q, f, l}, i) => { const t0 = t.t0 + i * t.step, u = smooth(t0, t0 + 0.55, v), k = a * (q.chosen ? 1 : 1 - 0.62 * smooth(last, last + 0.4, v)); f.o.visible = l.o.visible = u > 0.001; f.draw(v, u, k, cam, H); l.m.uniforms.uA.value = k; l.m.uniforms.uS.value = smooth(0.75, 1, u); l.m.uniforms.uT.value = v; })};
    }
    if (t.k === 'heat') { const b = this.b.colors, h = heat(this.C.place, t.on, t.from, t.to, b.signal, b.primary, t.radius); return {t, o: h.o, draw: (v, _p, a) => { h.m.uniforms.uA.value = a; h.m.uniforms.uG.value = 0.25 + 0.75 * grown(v, 1.1); }}; }
    if (t.k === 'ghost') { const g = this.C.ghost(t.on, '#' + this.col(t.color ?? 'petrol', 1).getHexString()); return {t, o: new THREE.Group(), off: g.hide, draw: (v, _p, a) => g.show(t.to === undefined ? t.at : t.at + (t.to - t.at) * grown(v, 1.2), [(t.move?.[0] ?? 0) * grown(v, 0.9), (t.move?.[1] ?? 0) * grown(v, 0.9)], a, v)}; }
    if (t.k === 'spin') {
      // two arrows on a great circle square to the axis, and the axis itself
      const R = t.size ?? 0.085, g = new THREE.Group(), m = paint(`float d = length(vQ), an = atan(vQ.y, vQ.x) / 6.2831853 - uT; float s = fract(an * 2.0); float w = mix(0.0018, 0.0058, s) * uR / 0.085; float body = line(d - uR, w) * smoothstep(0.02, 0.35, s) * cov((s - 0.86) * uR * 3.0); float u = (0.98 - s) * uR * 3.1416; float tip = cov(max(abs(d - uR) - u * 0.75, max(-u, u - uR * 0.40))); a = max(body, tip);`, {uR: {value: R}, uT: {value: 0}}, {}, 'uniform float uR, uT;\n'), o = new THREE.Mesh(quad(2.6 * R, 2.6 * R), m), ax = paint('a = line(vQ.y, 0.0012) * smoothstep(1.0, 0.7, abs(vQ.x));'), x = new THREE.Mesh(quad(2, 0.03), ax); m.uniforms.uC.value = this.col(t.color, 1.2); ax.uniforms.uC.value = this.col('white', 0.9); o.renderOrder = x.renderOrder = 8; x.scale.set(R * 1.7, 1, 1); g.add(o, x);
      return {t, o: g, draw: (_v, p, a) => { const w = this.C.spin(p).w, l = len(w); if (l < 5) { g.visible = false; return; } const n = unit(w); g.position.copy(v3(this.C.ball(p))); o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(n[0], n[2], -n[1])); x.quaternion.setFromUnitVectors(new THREE.Vector3(1, 0, 0), new THREE.Vector3(n[0], n[2], -n[1])); m.uniforms.uA.value = a; ax.uniforms.uA.value = a * 0.8; m.uniforms.uT.value = (l * p) / 6.2831853 % 1; }};
    }
    if (t.k === 'impact') {
      const R = t.r ?? 0.16, m = paint('float d = length(vQ); vec2 q = abs(vQ); float cross_ = cov(max(min(q.x, q.y) - 0.0045, max(uR * 0.55 - max(q.x, q.y), max(q.x, q.y) - uR * 0.95))); float dot_ = cov(d - uR * 0.10), ring = line(d - uR * 0.42, 0.0055); float e = 1.0 - pow(1.0 - uP, 3.0), w = 0.0; for (int i = 0; i < 3; i++) { float k = clamp(e * 1.25 - 0.18 * float(i), 0.0, 1.0); w = max(w, line(d - uR * (0.45 + 3.6 * k), 0.007 * (1.0 - k) + 0.0015) * (1.0 - k) * step(0.001, k) * (1.0 - 0.22 * float(i))); } a = max(max(cross_, dot_), max(ring, w));', {uR: {value: R}, uP: {value: 0}}, FLAT, 'uniform float uR, uP;\n'), o = new THREE.Mesh(quad(9 * R, 9 * R), m); m.uniforms.uC.value = this.col(t.color, 1.25); o.renderOrder = 9;
      if (t.n === 'x') { o.rotation.z = Math.PI / 2; o.position.set(t.p[0] - Math.sign(t.p[0]) * 0.004, t.p[2], -t.p[1]); } else if (t.n === 'y') { o.rotation.x = Math.PI / 2; o.position.copy(v3(t.p)); } else o.position.set(t.p[0], 0.014, -t.p[1]);
      return {t, o, draw: (_v, p, a) => { o.visible = p >= t.at - 1e-3; m.uniforms.uA.value = a; m.uniforms.uP.value = Math.min(1, Math.max(0, (p - t.at) / 0.22)); }};
    }
    if (t.k === 'compare') {
      // expected = the flight just before the contact goes on as if the wall were not there; real = the ball of the play after it
      const v0 = t.v ?? this.C.vel(t.at, -1), e = fly(PADEL_BALL, t.p, v0, [0, 0, 0], {until: t.len, colliders: [PADEL_COLLIDERS[0]]}).samples.filter((_, i) => i % 6 === 0).map((s) => s.p), n = Math.max(3, Math.round(t.len * 120)), real = Array.from({length: n}, (_, i) => this.C.ball(t.at + (t.len * i) / (n - 1))), A = this.flight(e, 'white', true, 4.5), B = this.flight(real, t.color, false, 6), g = new THREE.Group(); g.add(A.o, B.o);
      return {t, o: g, draw: (v, _p, a, cam, H) => { A.draw(v, grown(v, 0.6), a * 0.85, cam, H); B.draw(v, smooth(t.t0 + 0.45, t.t0 + 1.2, v), a, cam, H); }};
    }
    // words in the scene
    const c = document.createElement('canvas'), x = c.getContext('2d')!, px = 160, f1 = `800 ${px}px "Barlow Condensed", Inter, sans-serif`, f2 = `600 ${px * 0.42}px Inter, sans-serif`; x.font = f1; const w1 = x.measureText(t.text).width; x.font = f2; const w2 = t.sub ? x.measureText(t.sub).width : 0; c.width = Math.ceil(Math.max(w1, w2)) + 110; c.height = t.sub ? 268 : 196;
    x.fillStyle = 'rgba(3,18,26,0.82)'; x.fillRect(0, 0, c.width, c.height); x.fillStyle = '#' + this.col(t.color, 1).getHexString(); x.fillRect(0, 0, 14, c.height); x.fillStyle = '#FFF'; x.textBaseline = 'middle'; x.font = f1; x.fillText(t.text, 52, 104); if (t.sub) { x.font = f2; x.fillStyle = 'rgba(255,255,255,.82)'; x.fillText(t.sub, 54, 216); }
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; const m = new THREE.MeshBasicMaterial({map: tx, transparent: true, depthWrite: false, depthTest: false, toneMapped: false}), h = (t.h * c.height) / 196, o = new THREE.Mesh(new THREE.PlaneGeometry((h * c.width) / c.height, h), m); o.renderOrder = 12;
    return {t, o, draw: (_v, p, a, cam) => { const at = typeof t.p === 'string' ? this.C.place(t.p, p) : t.p; o.position.copy(v3(at)).add(new THREE.Vector3(0, t.up ?? 0, 0)); o.quaternion.copy(cam.quaternion); m.opacity = a; }};
  }
  draw(v: number, play: number, cam: THREE.PerspectiveCamera, H: number, seen: (at: number) => number) {
    this.old.draw(v, play, cam, H, seen);
    for (const i of this.items) { const t = i.t, a = smooth(t.t0, t.t0 + (t.fadeIn ?? 0.25), v) * (1 - smooth(t.t1 - (t.fadeOut ?? 0.3), t.t1, v)) * (t.alpha ?? 1), on = v >= t.t0 && v <= t.t1 && a > 0.002; i.o.visible = on; if (on) i.draw(v, play, a, cam, H); else i.off?.(); }
  }
  hide() { this.group.visible = false; for (const i of this.items) i.off?.(); }
}
