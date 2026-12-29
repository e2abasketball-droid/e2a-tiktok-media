// E2A Padel Studio V2: tactical graphics that belong to the court. They lie on the turf, on the glass or along the true flight of the ball, so perspective,
// occlusion by the players and scale are right by themselves. One language: thin lines of light, solid = it happened, dashed = it could happen;
// orange = the team that builds the point, petrol = the team that defends. Nothing is filled heavily: the players and the ball stay the brightest things.
import * as THREE from 'three';
import type {Gfx, V2, V3} from './spec';
import {smooth} from './spec';

export type Track = {place: (id: string, t: number) => V3; ball: (t: number) => V3};
const VS = 'varying vec2 vQ; varying vec3 vC; attribute vec2 q; void main(){ vQ = q; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }';
type U = Record<string, {value: unknown}>;
/** thinnest half line, in pixels of the picture that is drawn: a phone shows every line */
const PX = {value: 1.4};
const LIB = /* glsl */ `varying vec2 vQ; uniform vec3 uC; uniform float uA, uK, uPx;
  float cov(float d) { float a = fwidth(d) + 1e-5; return clamp(0.5 - d / a, 0.0, 1.0); }                       // share of the pixel inside d < 0
  float line(float d, float h) { float a = max(fwidth(d), 1e-5); h = max(h, uPx * a); return clamp((min(d + 0.5 * a, h) - max(d - 0.5 * a, -h)) / a, 0.0, 1.0); }
`;
const mat = (fs: string, u: U, extra: Partial<THREE.ShaderMaterialParameters> = {}) => new THREE.ShaderMaterial({vertexShader: VS.replace('varying vec3 vC; ', ''), fragmentShader: `${LIB}\n${fs.replace(/void main\(\)/, 'void paint()')}\nvoid main() { paint(); float a = gl_FragColor.a; gl_FragColor = vec4(gl_FragColor.rgb * a, min(1.0, a * uK)); }`,
  uniforms: {uC: {value: new THREE.Color()}, uA: {value: 1}, uK: {value: 1}, uPx: PX, ...u},
  // the paint takes a little more of the turf away than it adds: orange stays orange on a blue court instead of turning pink
  blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, toneMapped: false, ...extra});
/** quad on the turf, corners in metres relative to its centre; q = metres from the centre */
const quad = (w: number, d: number) => {
  const g = new THREE.BufferGeometry(), x = w / 2, y = d / 2;
  g.setAttribute('position', new THREE.Float32BufferAttribute([-x, 0, y, x, 0, y, x, 0, -y, -x, 0, -y], 3));
  g.setAttribute('q', new THREE.Float32BufferAttribute([-x, -y, x, -y, x, y, -x, y], 2));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  return g;
};
const COL: Record<string, string> = {orange: '#FF7010', petrol: '#35C3F0', white: '#FFFFFF'};
const colour = (c: string | undefined, k = 1) => new THREE.Color(COL[c ?? 'orange'] ?? c).multiplyScalar(k);
const ORDER = 2, Z = 0.012;
type Made = {o: THREE.Object3D; draw: (v: number, t: number, a: number, cam: THREE.PerspectiveCamera, H: number) => void};
/** ribbon with room for MAX points, rewritten every frame */
const strip = (MAX: number, m: THREE.Material, order: number) => {
  const geo = new THREE.BufferGeometry(), P = new Float32Array(MAX * 6), Q = new Float32Array(MAX * 4), I: number[] = [];
  for (let i = 0; i < MAX - 1; i++) I.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
  geo.setAttribute('position', new THREE.BufferAttribute(P, 3).setUsage(THREE.DynamicDrawUsage)); geo.setAttribute('q', new THREE.BufferAttribute(Q, 2).setUsage(THREE.DynamicDrawUsage)); geo.setIndex(I);
  const o = new THREE.Mesh(geo, m); o.frustumCulled = false; o.renderOrder = order;
  const A = new THREE.Vector3(), E = new THREE.Vector3(), eye = new THREE.Vector3();
  return {o,
    /** points in scene metres; width in px facing the lens, or in metres lying on the turf */
    set(p: THREE.Vector3[], along: number[], half: (i: number) => number, cam?: THREE.PerspectiveCamera, H = 1) {
      const n = Math.min(MAX, p.length), k = cam ? (2 * Math.tan((cam.fov * Math.PI) / 360)) / H : 0;
      if (cam) eye.setFromMatrixPosition(cam.matrixWorld);
      for (let i = 0; i < n; i++) {
        A.copy(p[i]); const a = p[Math.max(0, i - 1)], b = p[Math.min(n - 1, i + 1)];
        E.copy(b).sub(a);
        if (cam) { E.cross(eye.clone().sub(A)).normalize().multiplyScalar(half(i) * k * A.distanceTo(eye)); } else E.set(-(b.z - a.z), 0, b.x - a.x).normalize().multiplyScalar(half(i));
        P.set([A.x + E.x, A.y + E.y, A.z + E.z, A.x - E.x, A.y - E.y, A.z - E.z], i * 6);
        Q.set([along[i], 1, along[i], -1], i * 4);
      }
      geo.setDrawRange(0, Math.max(0, n - 1) * 6);
      geo.attributes.position.needsUpdate = geo.attributes.q.needsUpdate = true;
    }};
};
const V = (p: V3 | V2, z?: number) => new THREE.Vector3(p[0], z ?? (p as V3)[2] ?? Z, -p[1]);
/** ribbon on the turf from a to b, q.x = metres from a, q.y = metres from the middle */
const straight = (L: number, w: number) => { const g = quad(1, 1); g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, w, L, 0, w, L, 0, -w, 0, 0, -w], 3)); g.setAttribute('q', new THREE.Float32BufferAttribute([0, -w, L, -w, L, w, 0, w], 2)); return g; };
const LINE = `uniform float uW, uS, uL, uDash, uHead, uT;
  void main(){ float s = vQ.x, y = abs(vQ.y); float hd = uHead * min(1.0, uS / 0.5); float body = line(vQ.y, uW) * cov(s - (uS - hd * 0.65)) * cov(-s);
    if (uDash > 0.5) { float p = 0.34; body *= cov(abs(mod(s - uT * 0.35, p) - p * 0.5) - p * 0.27); }
    float u = uS - s; float tip = hd > 0.0 ? cov(max(abs(y - u * 0.55) - uW * 1.25, max(u - hd, -u))) : 0.0;                    // open chevron, not a filled triangle
    gl_FragColor = vec4(uC, uA * max(body * mix(0.35, 1.0, clamp(s / max(uS, 0.01), 0.0, 1.0)), tip)); }`;

export class Graphics {
  group = new THREE.Group();
  private items: (Made & {g: Gfx})[] = [];
  constructor(list: Gfx[], private T: Track, /** size of the picture against 1080 px */ private k = 1) { PX.value = 1.4 * k; for (const g of list) this.items.push({...this.make(g), g}); this.group.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.ShaderMaterial | undefined, c = m?.uniforms?.uC?.value as THREE.Color | undefined; if (m && c && c.b < 0.25 * c.r) m.uniforms.uK.value = 1.9; }); for (const i of this.items) this.group.add(i.o); }
  private make(g: Gfx): Made {
    const T = this.T, grown = (v: number, d = 0.7) => (g.grow ? smooth(g.grow[0], g.grow[1], v) : smooth(g.t0, g.t0 + d, v));
    if (g.k === 'ring') {
      const R = g.r ?? 0.44, m = mat(`uniform float uR, uT, uP; void main(){ float d = length(vQ), an = atan(vQ.y, vQ.x) / 6.2831853; float r = line(d - uR, 0.011);
        float seg = smoothstep(0.0, 0.02, abs(fract(an * 3.0 + uT * 0.05) - 0.5) - 0.06); float wide = line(d - uR * 1.16, 0.005) * step(0.5, fract(an * 3.0 - uT * 0.09)) * 0.75;
        float in_ = smoothstep(uR * 0.45, uR, d) * cov(d - uR) * 0.20; float go = uP * line(d - uR * (1.0 + 0.55 * fract(uT * 1.1)), 0.008) * (1.0 - fract(uT * 1.1));
        gl_FragColor = vec4(uC, uA * max(max(r * seg, wide), max(in_, go))); }`, {uR: {value: R}, uT: {value: 0}, uP: {value: g.pulse ? 1 : 0}}), o = new THREE.Mesh(quad(3.4 * R, 3.4 * R), m);
      m.uniforms.uC.value = colour(g.color, 1.15); o.renderOrder = ORDER;
      return {o, draw: (v, t, a) => { const p = T.place(g.on, t); o.position.set(p[0], Z, -p[1]); m.uniforms.uA.value = a; m.uniforms.uT.value = v; m.uniforms.uR.value = R * (1.35 - 0.35 * a); }};
    }
    if (g.k === 'bounce' || g.k === 'hit') {
      const wall = g.k === 'bounce' && g.wall, air = g.k === 'hit', R = g.r ?? (air ? 0.055 : 0.13);
      const m = mat(`uniform float uR, uP, uAir; void main(){ float d = length(vQ); float dotc = cov(d - uR * 0.26) * (1.0 - uAir); float r1 = line(d - uR, 0.0075) * (1.0 - uAir);
        vec2 c = abs(vQ); float tick = cov(max(min(c.x, c.y) - 0.0065, max(uR * 1.18 - max(c.x, c.y), max(c.x, c.y) - uR * 1.62))) * (1.0 - uAir);
        float e = 1.0 - pow(1.0 - uP, 3.0); float w1 = line(d - uR * (0.4 + 3.4 * e), 0.010 * (1.0 - uP) + 0.002) * (1.0 - uP); float w2 = line(d - uR * (0.3 + 2.1 * e), 0.007 * (1.0 - uP) + 0.001) * (1.0 - uP) * 0.6;
        gl_FragColor = vec4(uC, uA * max(max(max(dotc, r1), tick), max(w1, w2))); }`, {uR: {value: R}, uP: {value: 0}, uAir: {value: air ? 1 : 0}}, air ? {polygonOffset: false} : {}), o = new THREE.Mesh(quad(9 * R, 9 * R), m);
      m.uniforms.uC.value = colour(g.color ?? (air ? 'white' : 'orange'), 1.3); o.renderOrder = ORDER + 1;
      if (wall) { o.rotation.z = Math.PI / 2; o.position.set(g.p[0], g.p[2], -g.p[1]); } else o.position.set(g.p[0], air ? g.p[2] : Z + 0.002, -g.p[1]);
      return {o, draw: (v, t, a, cam) => { const u = t - g.at; o.visible = o.visible && u >= -1e-3; if (air) { o.quaternion.copy(cam.quaternion); o.rotateX(Math.PI / 2); o.scale.setScalar((0.030 * 2 * Math.tan((cam.fov * Math.PI) / 360) * Math.min(1, cam.aspect) * o.position.distanceTo(cam.position)) / (2 * R)); }
        m.uniforms.uA.value = a; const st = (o.userData.st as number | undefined) ?? g.t0; m.uniforms.uP.value = Math.min(1, Math.max(0, (v - st) / (air ? 0.55 : 0.8))); }};
    }
    if (g.k === 'zone') {
      const w = g.size[0], d = g.size[1], m = mat(`uniform vec2 uH; uniform float uT, uP; void main(){ vec2 h = uH * mix(1.18, 1.0, uP), c = abs(vQ), e = h - c; float in_ = cov(max(c.x - h.x, c.y - h.y));
          float edge = min(e.x, e.y), rim = line(edge - 0.012, 0.010) * in_; float corner = step(h.x - 0.42, c.x) * step(h.y - 0.42, c.y) * line(edge - 0.022, 0.022) * in_;
          float wash = in_ * (0.09 + 0.24 * exp(-edge * 3.0)); float sc = fract((vQ.y + h.y) / (2.0 * h.y) - uT * 0.30); float scan = in_ * 0.16 * smoothstep(0.80, 1.0, sc);
          gl_FragColor = vec4(uC, uA * max(max(corner, rim * 0.42), wash + scan)); }`, {uH: {value: new THREE.Vector2(w / 2, d / 2)}, uT: {value: 0}, uP: {value: 1}}), o = new THREE.Mesh(quad(w * 1.3, d * 1.3), m);
      m.uniforms.uC.value = colour(g.color, 1.05); o.renderOrder = ORDER; o.position.set(g.c[0], Z - 0.002, -g.c[1]);
      return {o, draw: (v, _t, a) => { m.uniforms.uA.value = a; m.uniforms.uT.value = v; m.uniforms.uP.value = grown(v, 0.6); }};
    }
    if (g.k === 'gap') {
      const o = new THREE.Group(), d = g.y[1] - g.y[0], cy = (g.y[0] + g.y[1]) / 2, mk = colour(g.color, 1.05);
      const floor = mat(`uniform vec2 uH; uniform float uT, uP; void main(){ vec2 h = uH; float x = vQ.x * 2.0 * h.x, y = vQ.y * 2.0 * h.y, open = cov(abs(x) - h.x * uP); float yy = vQ.y + 0.5; float ends = smoothstep(0.0, 0.16, yy) * smoothstep(1.0, 0.72, yy);
          float s = (y - abs(x) * 0.55 - uT * 0.55) / 0.62; float lane = cov(abs(x) - min(0.52, h.x * 0.55)); float chev = cov(abs(fract(s) - 0.5) - 0.10) * lane;
          float e = h.x * uP - abs(x); float side = line(e - 0.012, 0.010); float wash = 0.26 + 0.30 * exp(-e * 2.6);
          gl_FragColor = vec4(uC, uA * open * ends * max(side, max(wash, chev * 0.92))); }`, {uH: {value: new THREE.Vector2(1, 1)}, uT: {value: 0}, uP: {value: 1}});
      const veil = mat('uniform float uP; void main(){ float y = vQ.y + 0.5, z = vQ.x + 0.5; float ends = smoothstep(0.0, 0.16, y) * smoothstep(1.0, 0.72, y); gl_FragColor = vec4(uC, uA * ends * (0.42 * pow(1.0 - z, 2.4)) * uP); }', {uP: {value: 1}}, {polygonOffset: false});
      floor.uniforms.uC.value = mk; veil.uniforms.uC.value = mk;
      const f = new THREE.Mesh(quad(1, 1), floor), W = [-1, 1].map(() => { const w = new THREE.Mesh(quad(1, 1), veil); w.rotation.z = Math.PI / 2; return w; });
      f.renderOrder = ORDER; W.forEach((w) => { w.renderOrder = 6; }); o.add(f, ...W);
      return {o, draw: (v, t, a) => {
        const p = T.place(g.a, t), q = T.place(g.b, t), l = p[0] < q[0] ? p : q, r = p[0] < q[0] ? q : p, mg = g.margin ?? 0.62, x0 = l[0] + mg, x1 = r[0] - mg, w = Math.max(0.2, x1 - x0), u = grown(v, 0.8), hz = 0.85;
        f.scale.set(w, 1, d); f.position.set((x0 + x1) / 2, Z - 0.001, -cy); floor.uniforms.uH.value = new THREE.Vector2(w / 2, d / 2);
        W.forEach((o2, i) => { o2.scale.set(hz, 1, d); o2.position.set((x0 + x1) / 2 + (i ? 1 : -1) * (w / 2) * u, hz / 2, -cy); });
        floor.uniforms.uA.value = veil.uniforms.uA.value = a; floor.uniforms.uT.value = v; floor.uniforms.uP.value = u; veil.uniforms.uP.value = u;
      }};
    }
    if (g.k === 'line') {
      const L = Math.hypot(g.b[0] - g.a[0], g.b[1] - g.a[1]), w = g.w ?? 0.035, m = mat(LINE, {uW: {value: w / 2}, uS: {value: L}, uL: {value: L}, uDash: {value: g.dash ? 1 : 0}, uHead: {value: g.head ? 0.30 : 0}, uT: {value: 0}}), o = new THREE.Mesh(straight(L, 0.25), m);
      m.uniforms.uC.value = colour(g.color, 1.1); o.position.copy(V(g.a, Z)); o.rotation.y = Math.atan2(g.b[1] - g.a[1], g.b[0] - g.a[0]); o.renderOrder = ORDER + 1;
      return {o, draw: (v, _t, a) => { m.uniforms.uA.value = a; m.uniforms.uS.value = Math.max(0.01, L * grown(v)); m.uniforms.uT.value = v; }};
    }
    if (g.k === 'doubt') {
      // each of them starts towards the ball, stops, looks at the partner and gives way: the dashes never reach the ball
      const o = new THREE.Group(), M = [g.a, g.b].map(() => mat(LINE, {uW: {value: 0.017}, uS: {value: 1}, uL: {value: 1}, uDash: {value: 1}, uHead: {value: 0.20}, uT: {value: 0}})), R = M.map((m) => { const q = new THREE.Mesh(straight(4, 0.25), m); q.renderOrder = ORDER + 1; m.uniforms.uC.value = colour(g.color ?? 'petrol', 1.15); o.add(q); return q; });
      return {o, draw: (v, t, a) => { [g.a, g.b].forEach((id, i) => { const p = T.place(id, t), dx = g.to[0] - p[0], dy = g.to[1] - p[1], L = Math.hypot(dx, dy), s0 = 0.50, u = v - g.t0 - i * 0.16, go = smooth(0, 0.45, u) * (0.72 - 0.20 * smooth(0.55, 0.95, u) + 0.14 * smooth(1.15, 1.45, u) - 0.16 * smooth(1.7, 2.1, u));
        R[i].position.set(p[0] + (dx / L) * s0, Z + 0.001, -(p[1] + (dy / L) * s0)); R[i].rotation.y = Math.atan2(dy, dx); M[i].uniforms.uS.value = Math.max(0.05, (L - s0 - 0.12) * go); M[i].uniforms.uA.value = a; M[i].uniforms.uT.value = 0; }); }};
    }
    if (g.k === 'move') {
      const m = mat(`uniform float uS, uT; void main(){ float s = vQ.x, y = vQ.y * 0.16; float e = clamp(s / max(uS, 0.05), 0.0, 1.0); float c = line(y, 0.013) * cov(s - uS + 0.10) * mix(0.25, 0.9, e);
          float w = s - abs(y) * 0.9; float ch = cov(abs(fract(w / 0.30) - 0.5) - 0.14) * cov(abs(y) - 0.085) * smoothstep(0.0, 0.2, s) * cov(s - uS + 0.12) * e * 0.55;
          float u = uS - s; float tip = cov(max(abs(abs(y) - u * 0.62) - 0.018, max(u - 0.21, -u)));
          gl_FragColor = vec4(uC, uA * max(max(c, ch), tip)); }`, {uS: {value: 1}, uT: {value: 0}}), S = strip(200, m, ORDER);
      m.uniforms.uC.value = colour(g.color ?? 'petrol', 1.15);
      const soft = (t: number): V3 => { let x = 0, y = 0, w = 0; for (let i = -4; i <= 4; i++) { const p = T.place(g.on, t + i * 0.035), k = 5 - Math.abs(i); x += p[0] * k; y += p[1] * k; w += k; } return [x / w, y / w, 0]; };
      return {o: S.o, draw: (v, t, a) => {
        const end = Math.min(g.to, t), n = Math.max(2, Math.min(200, Math.ceil((end - g.from) * 90))), pts: THREE.Vector3[] = [], al: number[] = []; let s = 0;
        if (end - g.from < 0.05) { S.o.visible = false; return; }
        for (let i = 0; i < n; i++) { const p = V(soft(g.from + ((end - g.from) * i) / (n - 1)), Z); if (i) { const st = p.distanceTo(pts[pts.length - 1]); if (st < 0.012) continue; s += st; } pts.push(p); al.push(s); }
        if (pts.length < 3 || s < 0.15) { S.o.visible = false; return; }
        S.set(pts, al, () => 0.16); m.uniforms.uS.value = s; m.uniforms.uA.value = a; m.uniforms.uT.value = v;
      }};
    }
    if (g.k === 'angle') {
      const a0 = (g.a0 * Math.PI) / 180, a1 = (g.a1 * Math.PI) / 180, n = 64, pos: number[] = [0, 0, 0], q: number[] = [0, 0.5], idx: number[] = [], span = Math.abs(a1 - a0);
      for (let i = 0; i <= n; i++) { const a = a0 + ((a1 - a0) * i) / n; pos.push(g.r * Math.cos(a), 0, -g.r * Math.sin(a)); q.push(1, i / n); if (i < n) idx.push(0, i + 1, i + 2); }
      const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('q', new THREE.Float32BufferAttribute(q, 2)); geo.setIndex(idx);
      // the angle is measured where the ball is: one thin arc with ticks, two rays, a fill that dies out with the distance
      const m = mat(`uniform float uP, uR, uSp, uT; void main(){ float r = vQ.x * uR, th = vQ.y * uSp; float shown = cov((vQ.y - uP) * uSp * r); float rayA = line(th * r, 0.013), end = uP * uSp; float rayB = line((end - th) * r, 0.013) ;
          float dash = cov(abs(mod(r - uT * 0.35, 0.34) - 0.17) - 0.09); float far = smoothstep(uR, uR * 0.72, r), arc = line(r - 1.55, 0.011), tick = 0.0;
          float fill = 0.30 * pow(1.0 - r / uR, 1.3) + 0.07 * smoothstep(uR, 0.0, r);
          gl_FragColor = vec4(uC, uA * shown * max(max((rayA + rayB) * dash * far, arc), fill + 0.20 * cov(r - 1.55))); }`, {uP: {value: 1}, uR: {value: g.r}, uSp: {value: span}, uT: {value: 0}}), o = new THREE.Mesh(geo, m);
      o.position.set(g.at[0], Z - 0.003, -g.at[1]); m.uniforms.uC.value = colour(g.color, 1.1); o.renderOrder = ORDER;
      return {o, draw: (v, _t, a) => { m.uniforms.uA.value = a; m.uniforms.uP.value = grown(v, 0.8); m.uniforms.uT.value = v; }};
    }
    if (g.k === 'text') {
      const c = document.createElement('canvas'), px = 200, x = c.getContext('2d')!, font = `800 ${px}px "Barlow Condensed", Inter, sans-serif`;
      x.font = font; (x as unknown as {letterSpacing: string}).letterSpacing = '10px'; const w = Math.ceil(x.measureText(g.text).width) + 40;
      c.width = w; c.height = Math.round(px * 1.12); x.font = font; (x as unknown as {letterSpacing: string}).letterSpacing = '10px'; x.fillStyle = '#FFF'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(g.text, w / 2 + 5, c.height * 0.53);
      const tx = new THREE.CanvasTexture(c); tx.anisotropy = 16; tx.generateMipmaps = true; tx.minFilter = THREE.LinearMipmapLinearFilter;
      const hh = g.h * 1.55, ww = (hh * w) / c.height, m = mat('uniform sampler2D uTx; uniform float uP; void main(){ vec2 uv = vQ + 0.5; float a = texture2D(uTx, uv).a; float wipe = smoothstep(0.0, 0.08, uP * 1.1 - uv.x); gl_FragColor = vec4(uC, uA * a * wipe); }', {uTx: {value: tx}, uP: {value: 1}}), o = new THREE.Mesh(quad(1, 1), m), in_ = new THREE.Group();
      o.scale.set(ww, 1, hh); in_.add(o); in_.position.set(g.p[0], Z + 0.003, -g.p[1]); in_.rotation.y = (((g.rot ?? 90) - 90) * Math.PI) / 180; o.renderOrder = ORDER + 2; m.uniforms.uC.value = colour(g.color ?? 'white', 1.0);
      return {o: in_, draw: (v, _t, a) => { m.uniforms.uA.value = a * 0.94; m.uniforms.uP.value = grown(v, 0.5); }};
    }
    if (g.k === 'arc') {
      const m = mat(`uniform float uS, uT; void main(){ float d = cov(abs(mod(vQ.x - uT * 0.5, 0.42) - 0.21) - 0.12); gl_FragColor = vec4(uC, uA * d * cov(vQ.x - uS) * line(vQ.y, 0.5)); }`, {uS: {value: 1}, uT: {value: 0}}, {polygonOffset: false}), S = strip(90, m, 8), pts: THREE.Vector3[] = [], al: number[] = []; let s = 0;
      for (let i = 0; i < 90; i++) { const u = i / 89, z0 = g.a[2], z1 = g.b[2], p = V([g.a[0] + (g.b[0] - g.a[0]) * u, g.a[1] + (g.b[1] - g.a[1]) * u, z0 + (z1 - z0) * u + 4 * Math.max(0, g.h - (z0 + z1) / 2) * u * (1 - u)]); if (i) s += p.distanceTo(pts[i - 1]); pts.push(p); al.push(s); }
      m.uniforms.uC.value = colour(g.color, 1.05);
      return {o: S.o, draw: (v, _t, a, cam, H) => { S.set(pts, al, () => (g.px ?? 5) * this.k, cam, H); m.uniforms.uA.value = a; m.uniforms.uS.value = s * grown(v); m.uniforms.uT.value = v; }};
    }
    // trail: a thread of light through the baked flight, thin where it began, full at the ball; under it a fine foot line on the turf gives its height
    const o = new THREE.Group(), MAX = 420, m = mat('void main(){ float y = abs(vQ.y), a = fwidth(vQ.y) + 1e-5; float core = clamp(0.5 - (y - 0.34) / a, 0.0, 1.0); float halo = pow(max(0.0, 1.0 - y), 2.6) * 0.30; gl_FragColor = vec4(mix(uC, vec3(1.0, 0.98, 0.94) * 1.25, 0.55 * core * smoothstep(0.86, 1.0, vQ.x)), uA * mix(0.10, 1.0, vQ.x) * max(core, halo)); }', {}, {polygonOffset: false});
    const gm = mat('void main(){ gl_FragColor = vec4(uC, uA * vQ.x * line(vQ.y, 0.5)); }', {}), S = strip(MAX, m, 8), F = strip(MAX, gm, ORDER);
    m.uniforms.uC.value = colour(g.color, 1.05); gm.uniforms.uC.value = colour(g.color, 0.8); o.add(S.o, F.o);
    return {o, draw: (v, t, a, cam, H) => {
      const end = g.grow ? g.from + (g.to - g.from) * smooth(g.grow[0], g.grow[1], v) : g.full ? g.to : Math.min(g.to, t), start = g.tail ? Math.max(g.from, end - g.tail) : g.from, len = end - start;
      if (len < 0.006) { o.visible = false; return; }
      const n = Math.max(3, Math.min(MAX, Math.ceil(len * 190) + 1)), pts: THREE.Vector3[] = [], fl: THREE.Vector3[] = [], al: number[] = [], fa: number[] = [];
      for (let i = 0; i < n; i++) { const u = i / (n - 1), p = T.ball(start + len * u); pts.push(V(p)); fl.push(V(p, Z)); const age = g.tail ? smooth(0, 0.75, u) : 0.45 + 0.55 * u; al.push(age); fa.push(age * smooth(0.06, 0.5, p[2])); }
      S.set(pts, al, (i) => ((g.px ?? 7) * this.k * (0.40 + 0.60 * al[i])) / 2 / 0.34, cam, H); m.uniforms.uA.value = a;
      const gr = g.ground ?? 0.30; F.o.visible = gr > 0; if (gr > 0) { F.set(fl, fa, () => 0.016); gm.uniforms.uA.value = a * gr; }
    }};
  }
  /** v = video second, t = play second, seen = the video second at which a play second is shown (for contact waves) */
  draw(v: number, t: number, cam: THREE.PerspectiveCamera, H: number, seen: (at: number) => number) {
    for (const i of this.items) {
      const {g} = i, a = smooth(g.t0, g.t0 + (g.fadeIn ?? 0.25), v) * (1 - smooth(g.t1 - (g.fadeOut ?? 0.3), g.t1, v)) * (g.alpha ?? 1) * (g.dim === undefined ? 1 : 1 - 0.68 * smooth(g.dim, g.dim + 0.5, v));
      i.o.visible = v >= g.t0 && v <= g.t1 && a > 0.002;
      if (g.k === 'bounce' || g.k === 'hit') i.o.userData.st = Math.max(g.t0, seen(g.at));
      if (i.o.visible) i.draw(v, t, a, cam, H);
    }
  }
}
export type {V2};
