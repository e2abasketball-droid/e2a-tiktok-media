// E2A Padel Studio: tactical graphics that live in the scene. Everything lies on the turf, on the glass or along the true flight of the ball, so perspective,
// occlusion by the players and scale are right by themselves. Colours: orange = ball and attack, petrol / cyan = defence.
import * as THREE from 'three';
import type {Gfx, V2, V3} from './spec';
import {smooth} from './spec';

export type Track = {place: (id: string, t: number) => V3; ball: (t: number) => V3};
const VS = 'varying vec2 vQ; attribute vec2 q; void main(){ vQ = q; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }';
const mat = (fs: string, u: Record<string, {value: unknown}>, extra: Partial<THREE.ShaderMaterialParameters> = {}) => new THREE.ShaderMaterial({vertexShader: VS, fragmentShader: `varying vec2 vQ; uniform vec3 uC; uniform float uA;\n${fs}`, uniforms: {uC: {value: new THREE.Color()}, uA: {value: 1}, ...u},
  transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, toneMapped: false, ...extra});
/** quad on the turf, corners in metres relative to its centre; q = metres from the centre */
const quad = (w: number, d: number) => {
  const g = new THREE.BufferGeometry(), x = w / 2, y = d / 2;
  g.setAttribute('position', new THREE.Float32BufferAttribute([-x, 0, y, x, 0, y, x, 0, -y, -x, 0, -y], 3));
  g.setAttribute('q', new THREE.Float32BufferAttribute([-x, -y, x, -y, x, y, -x, y], 2));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  return g;
};
const COL: Record<string, string> = {orange: '#FF7A00', petrol: '#1FB4E6', white: '#FFFFFF'};
const colour = (c: string | undefined, k = 1) => new THREE.Color(COL[c ?? 'orange'] ?? c).multiplyScalar(k);
const ORDER = 2;

type Item = {o: THREE.Object3D; draw: (v: number, t: number, a: number, cam: THREE.PerspectiveCamera, H: number) => void; g: Gfx};
const RING = `uniform float uR, uW, uT, uFill;
  void main(){ float d = length(vQ), a = fwidth(d) + 1e-5; float r = smoothstep(a, -a, abs(d - uR) - uW); float f = smoothstep(a, -a, d - uR) * uFill;
    float ang = atan(vQ.y, vQ.x); float seg = smoothstep(0.0, 0.06, abs(fract(ang / 6.2831853 * 2.0 + uT * 0.06) - 0.5) - 0.045);
    gl_FragColor = vec4(uC, uA * max(r * mix(0.55, 1.0, seg), f)); }`;

export class Graphics {
  group = new THREE.Group();
  private items: Item[] = [];
  constructor(list: Gfx[], private T: Track, /** size of the picture against 1080 px */ private k = 1) { for (const g of list) this.items.push({...this.make(g), g}); for (const i of this.items) this.group.add(i.o); }
  private make(g: Gfx): Omit<Item, 'g'> {
    const T = this.T;
    if (g.k === 'ring') {
      const R = g.r ?? 0.46, m = mat(RING, {uR: {value: R}, uW: {value: 0.026}, uT: {value: 0}, uFill: {value: 0.16}}), o = new THREE.Mesh(quad(2.6 * R, 2.6 * R), m);
      m.uniforms.uC.value = colour(g.color, 1.15); o.renderOrder = ORDER;
      return {o, draw: (v, t, a) => { const p = T.place(g.on, t); o.position.set(p[0], 0.012, -p[1]); m.uniforms.uA.value = a; m.uniforms.uT.value = v; m.uniforms.uR.value = R * (0.75 + 0.25 * a); }};
    }
    if (g.k === 'bounce') {
      const R = g.r ?? 0.17, m = mat(`uniform float uR, uP; void main(){ float d = length(vQ), a = fwidth(d) + 1e-5; float dot_ = smoothstep(a, -a, d - uR * 0.34); float r1 = smoothstep(a, -a, abs(d - uR) - 0.018);
        float R2 = uR * (1.0 + 3.0 * uP); float r2 = smoothstep(a, -a, abs(d - R2) - 0.014) * (1.0 - uP); gl_FragColor = vec4(uC, uA * max(max(dot_, r1), r2)); }`, {uR: {value: R}, uP: {value: 0}}), o = new THREE.Mesh(quad(9 * R, 9 * R), m);
      m.uniforms.uC.value = colour(g.color, 1.25); o.renderOrder = ORDER + 1;
      if (g.wall) { o.rotation.z = Math.PI / 2; o.position.set(g.p[0], g.p[2], -g.p[1]); } else o.position.set(g.p[0], 0.014, -g.p[1]);
      return {o, draw: (v, t, a) => { const u = t - g.at; o.visible = o.visible && u >= -1e-3; m.uniforms.uA.value = a * smooth(0, 0.03, u + 0.02); m.uniforms.uP.value = Math.min(1, Math.max(0, (v - g.t0) / 0.9)); }};
    }
    if (g.k === 'zone' || g.k === 'gap') {
      const m = mat(`uniform vec2 uH; uniform float uT, uP, uHatch;
        void main(){ vec2 h = uH; vec2 q = abs(vQ * 2.0 * uH) - h + 0.14; float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - 0.14; float a = fwidth(d) + 1e-5; vec2 P = vQ * 2.0 * uH;
          float inside = smoothstep(a, -a, d), line = smoothstep(a, -a, abs(d + 0.022) - 0.020); float s = (P.x + P.y) / 0.34 - uT * 0.35; float hw = fwidth(s) + 1e-5; float hs = smoothstep(hw, -hw, abs(fract(s) - 0.5) - 0.17);
          hs = mix(hs, 0.34, smoothstep(0.25, 0.7, hw));
          float open = smoothstep(0.0, 0.02, uP - (0.5 + 0.5 * abs(vQ.x) * 2.0 - 0.5));
          float glow = exp(-max(0.0, -d) * 2.6);
          float in_ = inside * (1.0 - line); gl_FragColor = vec4(uC * mix(1.0, 0.62 + 0.30 * glow + 1.1 * uHatch * hs, in_), uA * open * max(line, inside * 0.70)); }`, {uH: {value: new THREE.Vector2(1, 1)}, uT: {value: 0}, uP: {value: 1}, uHatch: {value: 0.12}});
      const geo = quad(1, 1), o = new THREE.Mesh(geo, m);
      m.uniforms.uC.value = colour(g.color, 1.0); o.renderOrder = ORDER;
      if (g.k === 'zone') {
        o.scale.set(g.size[0], 1, g.size[1]); o.position.set(g.c[0], 0.010, -g.c[1]); o.rotation.y = g.rot ?? 0;
        m.uniforms.uH.value.set(g.size[0] / 2, g.size[1] / 2); m.uniforms.uHatch.value = g.hatch ?? 0.12;
        return {o, draw: (v, _t, a) => { m.uniforms.uA.value = a; m.uniforms.uT.value = v; m.uniforms.uP.value = smooth(g.t0, g.t0 + 0.6, v); }};
      }
      return {o, draw: (v, t, a) => {
        // from one man to the other, half a metre of air left beside each of them
        const p = T.place(g.a, t), q = T.place(g.b, t), dx = q[0] - p[0], dy = q[1] - p[1], L = Math.hypot(dx, dy), w = Math.max(0.3, L - 1.25), d = g.depth ?? 2.1;
        o.scale.set(w, 1, d); o.position.set((p[0] + q[0]) / 2, 0.010, -((p[1] + q[1]) / 2)); o.rotation.y = Math.atan2(dy, dx);
        m.uniforms.uH.value.set(w / 2, d / 2); m.uniforms.uHatch.value = 0.20; m.uniforms.uA.value = a * (0.94 + 0.06 * Math.sin(v * 5)); m.uniforms.uT.value = v; m.uniforms.uP.value = smooth(g.t0, g.t0 + 0.7, v);
      }};
    }
    if (g.k === 'arrow') {
      const w = g.w ?? 0.13, pts = new THREE.CatmullRomCurve3(g.pts.map((p) => new THREE.Vector3(p[0], 0.013, -p[1])), false, 'centripetal').getSpacedPoints(60), L = pts.reduce((s, p, i) => (i ? s + p.distanceTo(pts[i - 1]) : 0), 0);
      const pos: number[] = [], q: number[] = [], idx: number[] = [], head = w * 3.0;
      pts.forEach((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(60, i + 1)], n = new THREE.Vector3(-(b.z - a.z), 0, b.x - a.x).normalize(), s = (i / 60) * L, W = head; for (const sd of [-1, 1]) { pos.push(p.x + n.x * W * sd, p.y, p.z + n.z * W * sd); q.push(s, W * sd); } if (i < 60) idx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2); });
      const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('q', new THREE.Float32BufferAttribute(q, 2)); geo.setIndex(idx);
      const m = mat(`uniform float uW, uL, uS, uHd, uT, uDash, uTwo; void main(){ float s = vQ.x, y = abs(vQ.y), a = fwidth(vQ.y) + 1e-5, b = fwidth(s) + 1e-5; float tip = uS; float hs = tip - s;
          float shaft = smoothstep(a, -a, y - uW * 0.5) * step(uHd * 0.9, hs) * smoothstep(-b, b, s); if (uTwo > 0.5) shaft *= step(uHd * 0.9, s);
          if (uDash > 0.5) shaft *= smoothstep(-b, b, abs(fract((s - uT * 0.5) / 0.42) - 0.5) - 0.14);
          float hd = step(0.0, hs) * step(hs, uHd) * smoothstep(a, -a, y - uW * 1.75 * hs / uHd * 0.95); if (uTwo > 0.5) hd = max(hd, step(0.0, s) * step(s, uHd) * smoothstep(a, -a, y - uW * 1.75 * s / uHd * 0.95));
          gl_FragColor = vec4(uC, uA * max(shaft, hd)); }`, {uW: {value: w}, uL: {value: L}, uS: {value: L}, uHd: {value: head * 0.95}, uT: {value: 0}, uDash: {value: g.dash ? 1 : 0}, uTwo: {value: g.two ? 1 : 0}});
      m.uniforms.uC.value = colour(g.color, 1.1);
      const o = new THREE.Mesh(geo, m); o.renderOrder = ORDER + 1;
      return {o, draw: (v, _t, a) => { m.uniforms.uA.value = a; m.uniforms.uS.value = L * smooth(g.t0, g.t0 + (g.grow ?? 0.7), v); m.uniforms.uT.value = v; }};
    }
    if (g.k === 'pair') {
      const m = mat('uniform float uT, uL; void main(){ float y = abs(vQ.y * 0.10), a = fwidth(vQ.y * 0.10) + 1e-5; float s = vQ.x * uL, b = fwidth(s) + 1e-5; float d = smoothstep(-b, b, abs(fract(s / 0.36 - uT * 0.4) - 0.5) - 0.15); gl_FragColor = vec4(uC, uA * d * smoothstep(a, -a, y - 0.020)); }', {uT: {value: 0}, uL: {value: 1}}), o = new THREE.Mesh(quad(1, 1), m);
      m.uniforms.uC.value = colour(g.color, 1.1); o.renderOrder = ORDER;
      return {o, draw: (v, t, a) => { const p = T.place(g.a, t), q = T.place(g.b, t), dx = q[0] - p[0], dy = q[1] - p[1], L = Math.max(0.1, Math.hypot(dx, dy) - 1.0); o.scale.set(L, 1, 0.1); o.position.set((p[0] + q[0]) / 2, 0.011, -((p[1] + q[1]) / 2)); o.rotation.y = Math.atan2(dy, dx); m.uniforms.uA.value = a; m.uniforms.uT.value = v; m.uniforms.uL.value = L; }};
    }
    if (g.k === 'fan') {
      const a0 = (g.a0 * Math.PI) / 180, a1 = (g.a1 * Math.PI) / 180, n = 40, pos: number[] = [0, 0, 0], q: number[] = [0, 0.5], idx: number[] = [];
      for (let i = 0; i <= n; i++) { const a = a0 + ((a1 - a0) * i) / n; pos.push(g.r * Math.cos(a), 0, -g.r * Math.sin(a)); q.push(1, i / n); if (i < n) idx.push(0, i + 1, i + 2); }
      const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('q', new THREE.Float32BufferAttribute(q, 2)); geo.setIndex(idx);
      const m = mat('uniform float uP; void main(){ float r = vQ.x; float b = fwidth(r) + 1e-5; float e = min(vQ.y, 1.0 - vQ.y), ae = fwidth(vQ.y) + 1e-5; float edge = smoothstep(2.4 * ae, 0.4 * ae, e); float show = smoothstep(b, -b, r - uP); gl_FragColor = vec4(uC, uA * show * max(edge * 0.9, 0.34 * (1.0 - 0.55 * r))); }', {uP: {value: 1}}), o = new THREE.Mesh(geo, m);
      o.position.set(g.at[0], 0.009, -g.at[1]); m.uniforms.uC.value = colour(g.color, 1.05); o.renderOrder = ORDER;
      return {o, draw: (v, _t, a) => { m.uniforms.uA.value = a; m.uniforms.uP.value = smooth(g.t0, g.t0 + 0.6, v); }};
    }
    // trail: a ribbon that always faces the lens, as wide in every view, drawn through the baked flight
    const MAX = 420, geo = new THREE.BufferGeometry(), P = new Float32Array(MAX * 6), Q = new Float32Array(MAX * 4), I: number[] = [];
    for (let i = 0; i < MAX - 1; i++) I.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
    geo.setAttribute('position', new THREE.BufferAttribute(P, 3).setUsage(THREE.DynamicDrawUsage)); geo.setAttribute('q', new THREE.BufferAttribute(Q, 2).setUsage(THREE.DynamicDrawUsage)); geo.setIndex(I);
    const m = mat('void main(){ float y = abs(vQ.y), a = fwidth(vQ.y) + 1e-5; float core = smoothstep(0.42 + a, 0.42 - a, y); float halo = pow(max(0.0, 1.0 - y), 2.2) * 0.42; gl_FragColor = vec4(uC, uA * vQ.x * max(core, halo)); }', {}, {polygonOffset: false}), o = new THREE.Mesh(geo, m);
    o.frustumCulled = false; o.renderOrder = 8; m.uniforms.uC.value = colour(g.color, 1.0);
    const A = new THREE.Vector3(), B = new THREE.Vector3(), D = new THREE.Vector3(), E = new THREE.Vector3(), eye = new THREE.Vector3();
    return {o, draw: (_v, t, a, cam, H) => {
      const end = g.full ? g.to : Math.min(g.to, t), len = end - g.from;
      o.visible = o.visible && len > 0.004;
      if (!o.visible) return;
      const n = Math.max(2, Math.min(MAX, Math.ceil(len * 160) + 1)), k = (2 * Math.tan((cam.fov * Math.PI) / 360)) / H;
      eye.setFromMatrixPosition(cam.matrixWorld);
      const at = (i: number, V: THREE.Vector3) => { const p = T.ball(g.from + (len * i) / (n - 1)); return V.set(p[0], p[2], -p[1]); };
      for (let i = 0; i < n; i++) {
        at(i, A); at(Math.min(n - 1, i + 1), B); at(Math.max(0, i - 1), D);
        const dist = A.distanceTo(eye), w = ((g.px ?? 9) * this.k * k * dist) / 2 / 0.42;
        E.copy(B).sub(D).cross(eye.clone().sub(A)).normalize().multiplyScalar(w);
        P.set([A.x + E.x, A.y + E.y, A.z + E.z, A.x - E.x, A.y - E.y, A.z - E.z], i * 6);
        const s = g.from + (len * i) / (n - 1), f = g.tail ? smooth(end - g.tail, end - g.tail * 0.35, s) : smooth(g.from - 0.001, g.from + 0.06, s) * 0.55 + 0.45;
        Q.set([f, 1, f, -1], i * 4);
      }
      geo.setDrawRange(0, (n - 1) * 6);
      geo.attributes.position.needsUpdate = geo.attributes.q.needsUpdate = true;
      m.uniforms.uA.value = a;
    }};
  }
  /** v = video second, t = play second */
  draw(v: number, t: number, cam: THREE.PerspectiveCamera, H: number) {
    for (const i of this.items) {
      const {g} = i, a = smooth(g.t0, g.t0 + (g.fadeIn ?? 0.25), v) * (1 - smooth(g.t1 - (g.fadeOut ?? 0.3), g.t1, v)) * (g.alpha ?? 1);
      i.o.visible = v >= g.t0 && v <= g.t1 && a > 0.002;
      if (i.o.visible) i.draw(v, t, a, cam, H);
    }
  }
}
export type {V2};
