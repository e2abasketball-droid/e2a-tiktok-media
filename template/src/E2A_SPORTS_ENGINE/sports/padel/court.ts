// E2A Sports Engine · padel: the court at true scale. 10 x 20 m, service lines at 6.95 m from the net, net 0.88 m in the middle and 0.92 m at the posts, back walls
// 3 m of glass plus 1 m of mesh, side walls in steps, an opening on both sides of the net. Glass has a thickness, panes meet in 16 mm joints and are held
// by plates with bolts, posts stand on base plates. Sides are groups: a camera outside the cage looks through a side that steps back instead of vanishing.
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {artificialTurf, galvanizedMetal, glassEdge, MATERIALS, netFabric, paintedSteel, rubber, sportsFabric, temperedGlass, turfFibre} from '../../core/materials/library';
import type {EnvGLSL, TurfField} from '../../core/materials/library';
import type {Overrides} from '../../core/scene/environment';
import {at, many, mesh, rnd} from '../../core/optimization/instancing';
import {COURT, netHeight} from './physics';

export type Side = 'left' | 'right' | 'near' | 'far';
export const SIDES: Side[] = ['left', 'right', 'near', 'far'];
const {W, L, NET, SERVICE} = COURT, GL = 0.012;
/** lines, places where people stand and distance to the walls, as GLSL over court metres P */
export const PADEL_TURF: TurfField = {key: 'padel',
  lines: `step(abs(P.x), 5.0) * step(0.0, P.y) * step(P.y, 20.0) * max(band(abs(P.y - 10.0) - ${(SERVICE - 0.025).toFixed(3)}, 0.025), band(P.x, 0.025) * step(abs(P.y - 10.0), ${(SERVICE + 0.2).toFixed(2)}))`,
  stand: 'exp(-pow((abs(P.y - 10.0) - 7.6) / 1.5, 2.0)) * (0.55 + 0.45 * exp(-pow((abs(P.x) - 2.4) / 1.5, 2.0))) + 0.85 * exp(-pow((abs(P.y - 10.0) - 2.6) / 1.2, 2.0)) * exp(-pow((abs(P.x) - 2.5) / 1.6, 2.0))',
  rim: 'min(min(5.0 - abs(P.x), min(P.y, 20.0 - P.y)), abs(P.y - 10.0) + 0.06)'};
export const COURT_DISTANCE = 'length(max(abs(P - vec2(0.0, 10.0)) - vec2(5.0, 10.0), 0.0))';
/** plane with uv in metres, needed by nets and panes */
const pane = (w: number, h: number) => { const g = new THREE.PlaneGeometry(w, h), u = g.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * w, u.getY(i) * h); return g; };
type Pane = {side: Side; u0: number; u1: number; z0: number; z1: number};
const SQUARE = new THREE.BoxGeometry(1, 1, 1);
export type Mirror = {tex: {value: THREE.Texture | null}; mat: {value: THREE.Matrix4}; k: {value: number}};

export class PadelCourt {
  group = new THREE.Group();
  sides = {} as Record<Side, THREE.Group>;
  net = new THREE.Group();
  /** planar mirror of every wall: filled by the renderer when that wall is chosen */
  mirrors = {} as Record<Side, Mirror>;
  private see = {} as Record<Side, {value: number}>;
  private flat = {} as Record<Side | 'net', THREE.Object3D[]>;
  private wire = {} as Record<Side | 'net', THREE.Object3D[]>;
  private fibre?: THREE.InstancedMesh; private fibreAt = {value: new THREE.Vector4(0, 0, 1, 0)};
  constructor(ov: Overrides, env: EnvGLSL, o: {accent: string; frame: string; fibres: number; wires: boolean}) {
    const M = {...MATERIALS, ...Object.fromEntries(Object.entries(ov).map(([k, v]) => [k, {...(MATERIALS as never)[k] as object, ...v}]))} as typeof MATERIALS, G = this.group;
    const turf = mesh(new THREE.PlaneGeometry(W, L), artificialTurf(M.turf, PADEL_TURF), 0, NET, 0, {rx: -Math.PI / 2}); G.add(turf);
    const steel = paintedSteel({...M.steel, color: o.frame}), rail = paintedSteel({...M.steel, color: o.accent, metal: 0.1, rough: 0.5}), zinc = galvanizedMetal(M.galvanized), pad = rubber(M.rubber), edge = glassEdge(M.glass);
    const wireM = {color: '#262C30', cell: 0.05, cord: 0.004, rough: 0.45, metal: 0.7, ...(ov.net?.color && M.glass.edgeGlow ? {color: ov.net.color} : {})}, meshFlat = netFabric(wireM), wireSteel = paintedSteel({...M.steel, color: wireM.color, metal: 0.7, rough: 0.45, wear: 0.1});
    const boxes = {} as Record<string, THREE.Matrix4[]>, put = (k: string, m: THREE.Matrix4) => { (boxes[k] ??= []).push(m); };
    for (const side of SIDES) {
      const g = this.sides[side] = new THREE.Group(), lat = side === 'left' || side === 'right', sg = side === 'left' || side === 'near' ? -1 : 1, base = lat ? sg * W / 2 : side === 'near' ? 0 : L;
      this.see[side] = {value: 1}; this.flat[side] = []; this.wire[side] = [];
      this.mirrors[side] = {tex: {value: null}, mat: {value: new THREE.Matrix4()}, k: {value: 0}};
      const glass = temperedGlass(M.glass, env, {uMir: this.mirrors[side].tex, uMirM: this.mirrors[side].mat, uMirK: this.mirrors[side].k, uSee: this.see[side]});
      const B: Record<string, THREE.Matrix4[]> = {steel: [], rail: [], zinc: [], pad: [], edge: [], wire: []};
      /** box: u along the wall, d outwards from the playing face, z up */
      const box = (k: string, u: number, d: number, z: number, su: number, sd: number, sz: number) => B[k].push(lat ? at(base + sg * d, u, z, [sd, sz, su]) : at(u, base + sg * d, z, [su, sz, sd]));
      const glassPane = (u0: number, u1: number, z0: number, z1: number) => {
        const w = u1 - u0, h = z1 - z0, c = (u0 + u1) / 2, z = (z0 + z1) / 2;
        g.add(mesh(pane(w, h), glass, lat ? base : c, lat ? c : base, z, {ry: lat ? Math.PI / 2 : 0, order: 6, receive: true}));
        for (const u of [u0, u1]) box('edge', u, GL / 2, z, 0.003, GL, h);
        box('edge', c, GL / 2, z1, w, GL, 0.003);
      };
      const meshPane = (u0: number, u1: number, z0: number, z1: number) => {
        const w = u1 - u0, h = z1 - z0, q = mesh(pane(w, h), meshFlat, lat ? base + sg * 0.02 : (u0 + u1) / 2, lat ? (u0 + u1) / 2 : base + sg * 0.02, (z0 + z1) / 2, {ry: lat ? Math.PI / 2 : 0, order: 5});
        g.add(q); this.flat[side].push(q);
        if (o.wires) { for (let i = 0; i <= Math.round(w / 0.05); i++) box('wire', u0 + i * 0.05, 0.018, (z0 + z1) / 2, 0.004, 0.004, h); for (let i = 0; i <= Math.round(h / 0.05); i++) box('wire', (u0 + u1) / 2, 0.022, z0 + i * 0.05, w, 0.004, 0.004); }
      };
      const post = (u: number, h: number) => {
        box('steel', u, 0.052, h / 2, 0.08, 0.06, h); box('steel', u, 0.052, h + 0.004, 0.086, 0.066, 0.008);
        box('steel', u, 0.085, 0.006, 0.20, 0.17, 0.012);                                                     // base plate and its four anchors
        for (const a of [-0.07, 0.07]) for (const d of [0.03, 0.14]) box('zinc', u + a, d + 0.005, 0.018, 0.018, 0.018, 0.016);
      };
      const beam = (u0: number, u1: number, z: number, h = 0.05, k = 'steel') => box(k, (u0 + u1) / 2, 0.052, z, u1 - u0, 0.05, h);
      /** plate that holds two panes: outer and inner disc plate, bolt head, rubber washer */
      const clampAt = (u: number, zs: number[]) => { for (const z of zs) { box('zinc', u, -0.003, z, 0.10, 0.006, 0.05); box('pad', u, -0.0005, z, 0.106, 0.002, 0.056); for (const a of [-0.03, 0.03]) box('zinc', u + a, -0.008, z, 0.013, 0.006, 0.013); } };
      if (!lat) {
        for (let i = 0; i < 5; i++) { const a = -5 + 2 * i; glassPane(a + 0.008, a + 1.992, 0.012, 2.995); meshPane(a, a + 2, 3, 4); }
        for (let i = 0; i <= 5; i++) { post(-5 + 2 * i, 4); clampAt(Math.max(-4.94, Math.min(4.94, -5 + 2 * i)), [0.35, 1.5, 2.65]); }
        beam(-5, 5, 3.985, 0.05); beam(-5, 5, 3.0, 0.035); beam(-5, 5, 0.045, 0.09, 'rail');
      } else {
        for (const far of [false, true]) {
          const y = (d: number) => (far ? L - d : d), sp = (a: number, c: number): [number, number] => (far ? [y(c), y(a)] : [a, c]), pn = (f: typeof glassPane, a: number, c: number, z0: number, z1: number, j = 0) => { const [p, q] = sp(a, c); f(p + j, q - j, z0, z1); };
          pn(glassPane, 0, 2, 0.012, 2.995, 0.008); pn(meshPane, 0, 2, 3, 4); pn(glassPane, 2, 4, 0.012, 1.995, 0.008); pn(meshPane, 2, 4, 2, 3);
          pn(meshPane, 4, 6, 0.05, 3); pn(meshPane, 6, 8, 0.05, 3); pn(meshPane, 8, 9.1, 0.05, 3); pn(meshPane, 9.1, 10, 2.05, 3);
          for (const [d, h] of [[0.04, 4], [2, 4], [4, 3], [6, 3], [8, 3], [9.1, 3]] as const) post(y(d), h);
          beam(...sp(0, 2), 3.985); beam(...sp(2, 10), 2.985); beam(...sp(0, 2), 3.0, 0.035); beam(...sp(2, 4), 2.0, 0.035); beam(...sp(9.1, 10), 2.05, 0.05); beam(...sp(4, 9.1), 1.5, 0.03); beam(...sp(0, 9.1), 0.045, 0.09, 'rail');
          clampAt(y(2), [0.35, 1.0, 1.65]); clampAt(y(0.06), [0.35, 1.5, 2.65]);
          box('pad', y(9.1), 0.008, 0.95, 0.13, 0.05, 1.8);                                                      // padding of the edge that players run round
        }
      }
      const cast = (k: string) => k === 'steel' || k === 'rail';
      for (const [k, m] of [['steel', steel], ['rail', rail], ['zinc', zinc], ['pad', pad], ['edge', edge]] as const) if (B[k].length) g.add(many(SQUARE, m, B[k], {cast: cast(k)}));
      if (B.wire.length) { const w = many(SQUARE, wireSteel, B.wire, {cast: false}); w.visible = false; g.add(w); this.wire[side].push(w); }
      G.add(g);
    }
    void put;
    this.buildNet(M, steel, zinc, pad, o.wires, ov);
    G.add(this.net);
    if (o.fibres > 0) this.buildFibres(M, o.fibres);
  }
  /** cloth of the net: hangs from the cord and billows a few centimetres, tape on top, strap in the middle, posts with a winch */
  private buildNet(M: typeof MATERIALS, steel: THREE.Material, zinc: THREE.Material, pad: THREE.Material, wires: boolean, ov: Overrides) {
    const N = 64, R = 10, X = 4.93, G = this.net, bell = (x: number, k: number) => 0.020 * Math.sin(Math.PI * k) * (0.6 + 0.4 * Math.sin(x * 2.1)) * (1 - (Math.abs(x) / X) ** 6);
    const sheet = (z0: (x: number) => number, z1: (x: number) => number, d: (x: number, k: number) => number, rows: number) => { const p: number[] = [], q: number[] = [], t: number[] = []; for (let j = 0; j <= rows; j++) for (let i = 0; i <= N; i++) { const x = -X + (2 * X * i) / N, k = j / rows, z = z0(x) + (z1(x) - z0(x)) * k; p.push(x, z, -d(x, k)); q.push(x + X, z); if (i < N && j < rows) { const a = j * (N + 1) + i, b = a + N + 1; t.push(a, a + 1, b, a + 1, b + 1, b); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(q, 2)); g.setIndex(t); g.computeVertexNormals(); return g; };
    const top = (x: number) => netHeight(x) - 0.05, cloth = mesh(sheet(() => 0.01, top, bell, R), netFabric({...M.net}), 0, NET, 0, {order: 5}); G.add(cloth); this.flat.net = [cloth]; this.wire.net = [];
    const tape = sportsFabric({color: '#F1F3F3', thread: 0.0012, ...(ov.fabric ?? {})}), ring: [number, number][] = [[-0.007, -0.052], [-0.008, -0.03], [-0.007, -0.004], [0, 0.001], [0.007, -0.004], [0.008, -0.03], [0.007, -0.052]];
    { const p: number[] = [], u: number[] = [], t: number[] = [], K = ring.length; for (let i = 0; i <= N; i++) { const x = -X + (2 * X * i) / N; ring.forEach(([d, z], j) => { p.push(x, netHeight(x) + z, d); u.push(x, z); if (i < N && j < K - 1) { const a = i * K + j, b = a + K; t.push(a, b, a + 1, a + 1, b, b + 1); } }); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setIndex(t); g.computeVertexNormals(); G.add(mesh(g, tape, 0, NET, 0, {cast: true})); }
    G.add(mesh(new THREE.BoxGeometry(0.05, 0.875, 0.016), tape, 0, NET, 0.437, {cast: true}));
    for (const s of [-1, 1]) { G.add(mesh(new THREE.CylinderGeometry(0.038, 0.038, 0.95, 24), steel, s * 4.96, NET, 0.475, {cast: true}), mesh(new THREE.CylinderGeometry(0.041, 0.041, 0.02, 24), pad, s * 4.96, NET, 0.955), mesh(new THREE.BoxGeometry(0.16, 0.012, 0.16), steel, s * 4.96, NET, 0.006), mesh(new THREE.BoxGeometry(0.05, 0.07, 0.06), zinc, s * 4.96, NET - 0.06, 0.78, {cast: true}), mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.09, 8), zinc, s * 4.96, NET - 0.10, 0.80, {rx: Math.PI / 2})); }
    if (wires) {      // real cords for a lens at the net
      const M4: THREE.Matrix4[] = [], c = 0.042, w = 0.0027, up = new THREE.Vector3(0, 1, 0), seg = (a: THREE.Vector3, b: THREE.Vector3) => { const d = b.clone().sub(a), l = d.length(); M4.push(new THREE.Matrix4().compose(a.clone().add(b).multiplyScalar(0.5), new THREE.Quaternion().setFromUnitVectors(up, d.divideScalar(l)), new THREE.Vector3(w, l, w))); }, P = (x: number, z: number) => new THREE.Vector3(x, z, -NET - bell(x, z / top(x)));
      for (let i = 1; i < (2 * X) / c; i++) { const x = -X + i * c, h = top(x); for (let j = 0; j < 5; j++) seg(P(x, 0.01 + ((h - 0.01) * j) / 5), P(x, 0.01 + ((h - 0.01) * (j + 1)) / 5)); }
      for (let j = 0; j * c < 0.87; j++) for (let i = 0; i < 40; i++) { const a = -X + (2 * X * i) / 40, b = -X + (2 * X * (i + 1)) / 40, z = 0.01 + j * c; if (z < top((a + b) / 2)) seg(P(a, z), P(b, z)); }
      const k = many(new THREE.CylinderGeometry(0.5, 0.5, 1, 5, 1, true), sportsFabric({color: M.net.color, thread: 0.0008, sheenK: 0.1}), M4); k.visible = false; G.add(k); this.wire.net.push(k);
    }
  }
  /** a disc of standing fibres that is moved to where a close-up looks; blades sit on a fixed lattice of the court, so they never crawl */
  private buildFibres(M: typeof MATERIALS, n: number) {
    const parts = [0, 1, 2].map((k) => { const g = new THREE.PlaneGeometry(0.0016, 0.0115, 1, 3), p = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const y = p.getY(i) + 0.00575, u = y / 0.0115; p.setXYZ(i, p.getX(i) * (1 - 0.65 * u) + 0.0015 * (k - 1), y * (1 - 0.18 * u), 0.0050 * u * u * (0.5 + 0.35 * k)); } g.rotateY(k * 2.1); return g; });
    const g = mergeGeometries(parts)!; g.computeVertexNormals();
    const m = turfFibre(M.turf, PADEL_TURF, {uFib: this.fibreAt}), old = m.onBeforeCompile;
    m.onBeforeCompile = (sh, r) => { old.call(m, sh, r); sh.vertexShader = ('uniform vec4 uFib;\n' + sh.vertexShader).replace('#include <begin_vertex>', `#include <begin_vertex>
      { vec2 c = (modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xz; float d = distance(c, uFib.xy) / uFib.z; transformed *= mix(1.0, 0.0, smoothstep(0.45, 1.0, d)); }`);
      // a pile is lit as a field, not blade by blade: the normal leans towards the sky, on both sides of a blade
      sh.fragmentShader = sh.fragmentShader.replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n  normal = normalize(mix(normal, normalize((viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz), 0.74));'); };
    const f = new THREE.InstancedMesh(g, m, n); f.castShadow = false; f.receiveShadow = true; f.frustumCulled = false; f.layers.enable(1); f.visible = false;
    this.fibre = f; this.group.add(f);
  }
  private fibreKey = '';
  /** standing fibres round a point of the turf; r = radius in metres, 0 = none */
  fibres(x: number, y: number, r: number) {
    const f = this.fibre; if (!f) return;
    f.visible = r > 0; if (r <= 0) return;
    const n = f.count, step = Math.sqrt((Math.PI * r * r) / (n * 0.98)), key = [x, y, r].map((v) => v.toFixed(4)).join();
    this.fibreAt.value.set(x, -y, r, 0);
    if (key === this.fibreKey) return; this.fibreKey = key;
    const i0 = Math.floor((x - r) / step), j0 = Math.floor((y - r) / step), k = Math.ceil((2 * r) / step) + 1, M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(); let c = 0;
    for (let i = i0; i < i0 + k; i++) for (let j = j0; j < j0 + k && c < n; j++) { const s = i * 7919 + j * 104729, px = (i + rnd(s, 1)) * step, py = (j + rnd(s, 2)) * step; if (Math.hypot(px - x, py - y) > r || Math.abs(px) > 4.99 || py < 0.01 || py > 19.99) continue; const h = 0.75 + 0.55 * rnd(s, 3); E.set((rnd(s, 5) - 0.5) * 0.9, rnd(s, 4) * 6.283, (rnd(s, 6) - 0.5) * 0.9); M4.compose(new THREE.Vector3(px, 0, -py), Q.setFromEuler(E), new THREE.Vector3(h * 1.1, h, h * 1.1)); f.setMatrixAt(c++, M4); }
    M4.makeScale(0, 0, 0); for (; c < n; c++) f.setMatrixAt(c, M4);
    f.instanceMatrix.needsUpdate = true;
  }
  /** 3D wires where the lens is near, coverage shader where it is far. The choice is made per shot, so nothing switches inside a shot */
  wires(near: Partial<Record<Side | 'net', boolean>>) { for (const k of [...SIDES, 'net'] as const) { const on = !!near[k] && !!this.wire[k]?.length; this.wire[k]?.forEach((o) => { o.visible = on; }); this.flat[k]?.forEach((o) => { o.visible = !on; }); } }
  /** a side between the camera and the play: `see` 1 = as built, 0 = gone; in between only its glass and frames thin out */
  hide(h: string[]) { for (const k of SIDES) { this.sides[k].visible = !h.includes(k); this.see[k].value = 1; } }
  /** glass gives up its reflections when the lens looks through it from outside */
  view(cam: [number, number, number]) { const out: Record<Side, number> = {left: -5 - cam[0], right: cam[0] - 5, near: -cam[1], far: cam[1] - 20}; for (const k of SIDES) this.see[k].value = out[k] > 0 ? 0.35 : 1; }
}
