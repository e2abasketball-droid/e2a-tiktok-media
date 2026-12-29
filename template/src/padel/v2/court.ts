// E2A Padel Studio: the court. Regulation 20 x 10 m, service lines 6.95 m from the net, net 0.88 m in the middle and 0.92 m at the posts, glass and
// mesh enclosure with steel posts, artificial turf. Play metres (x across, y along, z up) become three.js (x, z, -y) through P3, as in gev2.
// Everything a camera outside the court would look through is grouped by side, so a shot can take a side away (hide: ['right']).
import * as THREE from 'three';
import {NOISE, patch, rep} from '../../gev2/shader';
import {HALL_GLSL} from './arena.glsl';

export type Side = 'left' | 'right' | 'near' | 'far';
export type Brand = {orange: string; petrol: string; deep: string; ink: string; white: string; turf: string; surround: string};
export const CLIENT_001: Brand = {orange: '#FE6A00', petrol: '#00688F', deep: '#03465F', ink: '#0A1A24', white: '#FFFFFF', turf: '#0D4E69', surround: '#0C2733'};

const W = 10, L = 20, NET = 10, SERVICE = 6.95;
/** coverage of a periodic line pattern, box-filtered over one pixel: fine wires become grey, they never flicker */
const WIRES = /* glsl */ `
  float wI(float x, float w) { return floor(x) * w + min(fract(x), w); }
  float wires(float x, float w) { float a = max(fwidth(x), 1e-5); return clamp((wI(x + 0.5 * a, w) - wI(x - 0.5 * a, w)) / a, 0.0, 1.0); }
`;
const std = (p: THREE.MeshStandardMaterialParameters, key: string) => patch(new THREE.MeshStandardMaterial(p), key);
const box = (w: number, h: number, d: number, m: THREE.Material, x: number, y: number, z: number, shadow = true) => {
  const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
  o.position.set(x, z, -y);
  o.castShadow = shadow;
  o.receiveShadow = true;
  o.layers.enable(1);
  return o;
};

/** artificial turf: fibres, sand between them, lanes of the brush that shine or stay dull with the direction of the look, feet marks where people stand.
 *  The lines are part of the turf (box-filtered, so they stay clean at any distance) */
const turfMaterial = (b: Brand) => {
  const m = new THREE.MeshPhysicalMaterial({color: b.turf, roughness: 0.94, metalness: 0, sheen: 0.30, sheenRoughness: 0.55, sheenColor: new THREE.Color('#8FCBE2'), specularIntensity: 0.22});
  return patch(m, 'turf2', (sh) => {
    sh.vertexShader = rep('varying vec3 vW;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n  vW = (modelMatrix * vec4(position, 1.0)).xyz;');
    let f = 'varying vec3 vW;\n' + NOISE + `
      float band(float d, float h) { float a = max(fwidth(d), 1e-5); return clamp((min(d + 0.5 * a, h) - max(d - 0.5 * a, -h)) / a, 0.0, 1.0); }
      vec2 rot2(vec2 p, float a) { float c = cos(a), s = sin(a); return vec2(c * p.x - s * p.y, s * p.x + c * p.y); }
      /** tufts: short blades that lie in three directions, 1.5 mm wide, 12 mm long */
      float blades(vec2 p) { float n = 0.0; n = max(n, e2aN2(rot2(p, 0.35) * vec2(640.0, 85.0))); n = max(n, 0.96 * e2aN2(rot2(p, -0.55) * vec2(590.0, 80.0) + 7.0)); n = max(n, 0.92 * e2aN2(rot2(p, 1.45) * vec2(610.0, 90.0) + 19.0)); return n; }
      float tufts(vec2 p) { return 0.30 * e2aN2(p * 38.0 + 5.0) + 0.38 * e2aN2(p * 95.0) + 0.32 * e2aN2(p * 210.0 + 3.0); }
    ` + sh.fragmentShader;
    f = rep(f, '#include <map_fragment>', `#include <map_fragment>
      vec2 P = vec2(vW.x, -vW.z);
      float px = max(length(dFdx(vW)), length(dFdy(vW)));
      float nearK = 1.0 - smoothstep(0.0010, 0.0036, px), midK = 1.0 - smoothstep(0.0040, 0.0140, px);
      vec3 toEye = normalize(cameraPosition - vW);
      float big = 0.55 * e2aN2(P * 0.55 + 3.0) + 0.30 * e2aN2(P * 1.9) + 0.15 * e2aN2(P * 6.0);
      // the brush combs one lane up and the next one down the court: seen along the fibres they are light, against them dark
      float lane = smoothstep(-0.10, 0.10, sin(P.x * 3.14159265 / 1.25 + 0.14 * sin(P.y * 0.9)));
      float comb = (lane - 0.5) * 2.0 * clamp(-toEye.z * 1.25, -1.0, 1.0);
      diffuseColor.rgb *= 0.915 + 0.06 * big + 0.085 * comb;
      float th = mix(0.62, tufts(P), midK), bl = blades(P);
      diffuseColor.rgb *= mix(1.0, 0.70 + 0.48 * th, midK);
      diffuseColor.rgb *= mix(1.0, 0.52 + 0.80 * bl, nearK);
      // sand: more of it where players stand (service lines, net)
      float worn = 0.34 * e2aN2(P * 0.9 + 11.0) + 0.26 * e2aN2(P * 3.1) + 0.22 * e2aN2(P * vec2(14.0, 9.0)) + 0.18 * e2aN2(P * vec2(46.0, 24.0));
      float stand = exp(-pow((abs(P.y - 10.0) - 7.6) / 1.5, 2.0)) + 0.8 * exp(-pow((abs(P.y - 10.0) - 2.6) / 1.2, 2.0));
      float grain = smoothstep(0.70, 0.95, e2aN2(P * 900.0)) * nearK * (1.0 - smoothstep(0.55, 0.80, bl));
      float sand = 0.055 * smoothstep(0.40, 0.80, worn) * (0.35 + 0.65 * stand) + 0.28 * grain * (0.4 + 0.6 * worn);
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.56, 0.55, 0.49), sand);
      float ln = 0.0;
      ln = max(ln, band(abs(P.y - ${NET.toFixed(1)}) - ${(SERVICE - 0.025).toFixed(3)}, 0.025));
      ln = max(ln, band(P.x, 0.025) * step(abs(P.y - ${NET.toFixed(1)}), ${(SERVICE + 0.2).toFixed(2)}));
      ln *= mix(0.95, 0.80 + 0.28 * bl, nearK) * mix(1.0, 0.90 + 0.14 * th, midK);
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.80, 0.83, 0.84), clamp(ln, 0.0, 1.0));
      // the foot of the walls and of the net keeps the light out
      float wallD = min(5.0 - abs(P.x), min(P.y, 20.0 - P.y));
      float shut = 1.0 - 0.42 * exp(-max(wallD, 0.0) / 0.16) - 0.16 * exp(-max(wallD, 0.0) / 0.9) - 0.20 * exp(-abs(P.y - 10.0) / 0.10);`);
    f = rep(f, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      if (midK > 0.0) { float e = 0.0012; float h0 = 0.5 * th * midK + bl * nearK; float hx = 0.5 * tufts(P + vec2(e, 0.0)) * midK + blades(P + vec2(e, 0.0)) * nearK - h0, hy = 0.5 * tufts(P + vec2(0.0, e)) * midK + blades(P + vec2(0.0, e)) * nearK - h0;
        vec3 nw = normalize(vec3(-hx * 0.75, 1.0, hy * 0.75)); normal = normalize((viewMatrix * vec4(nw, 0.0)).xyz); }`);
    f = rep(f, '#include <aomap_fragment>', '#include <aomap_fragment>\n      reflectedLight.indirectDiffuse *= shut; reflectedLight.directDiffuse *= mix(1.0, shut, 0.45);');
    sh.fragmentShader = f;
  });
};

/** tempered glass, 10 mm: a true mirror image of the hall (arena.glsl.ts) that grows towards grazing angles, green edges, a trace of dust where the light hits it */
const glassMaterial = () => {
  const m = new THREE.MeshPhysicalMaterial({color: '#DDF3F8', roughness: 0.05, metalness: 0, transparent: true, opacity: 1, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 0.0, specularIntensity: 1});
  return patch(m, 'glass2', (sh) => {
    sh.vertexShader = rep('varying vec2 vG; attribute vec2 size; varying vec2 vS; varying vec3 vWg; varying vec3 vNg;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n  vG = uv * size; vS = size; vWg = (modelMatrix * vec4(position, 1.0)).xyz; vNg = normalize(mat3(modelMatrix) * normal);');
    let f = 'varying vec2 vG; varying vec2 vS; varying vec3 vWg; varying vec3 vNg;\n' + NOISE + HALL_GLSL + sh.fragmentShader;
    f = rep(f, '#include <opaque_fragment>', `
      vec3 I = normalize(vWg - cameraPosition), Ng = normalize(vNg); float cs = abs(dot(I, Ng));
      vec3 R = reflect(I, Ng); vec3 ro = vec3(vWg.x, -vWg.z, vWg.y), rd = vec3(R.x, -R.z, R.y);
      float F = 2.0 * (0.04 + 0.96 * pow(1.0 - cs, 5.0)); F = F / (1.0 + F);                                   // both faces of the pane
      vec3 mir = hallAt(ro, rd, 0.004);
      vec2 e = min(vG, vS - vG); float ed = min(e.x, e.y); float edge = 1.0 - smoothstep(0.007, 0.007 + max(fwidth(ed), 0.004), ed);
      float smear = 0.5 + 0.5 * e2aN2(vec2(vG.x * 1.7 + vG.y * 0.5, vG.y * 1.1));
      vec3 dust = (reflectedLight.directDiffuse + reflectedLight.indirectDiffuse) * 0.010 * smear;
      vec3 add = mir * F * 1.6 + dust + reflectedLight.directSpecular * 0.5 + vec3(0.10, 0.34, 0.33) * edge * 0.55;
      float block = clamp(0.030 + 0.70 * F + 0.42 * edge, 0.0, 0.9);
      outgoingLight = add / block; diffuseColor.a = block;
      #include <opaque_fragment>`);
    sh.fragmentShader = f;
  });
};
/** welded mesh, 5 cm cells, 4 mm wire; net: 4.2 cm cells, 2.4 mm cord */
const wireMaterial = (key: string, color: string, cell: number, wire: number, rough: number, metal: number) => patch(new THREE.MeshStandardMaterial({color, roughness: rough, metalness: metal, transparent: true, depthWrite: false, side: THREE.DoubleSide}), `wire|${key}`, (sh) => {
  sh.vertexShader = rep('varying vec2 vG; attribute vec2 size;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n  vG = uv * size;');
  sh.fragmentShader = rep('varying vec2 vG;\n' + WIRES + sh.fragmentShader, '#include <map_fragment>', `#include <map_fragment>
    float w1 = wires(vG.x / ${cell.toFixed(4)}, ${(wire / cell).toFixed(4)}), w2 = wires(vG.y / ${cell.toFixed(4)}, ${(wire / cell).toFixed(4)});
    diffuseColor.a = 1.0 - (1.0 - w1) * (1.0 - w2);`);
});
const sized = (g: THREE.BufferGeometry, w: number, h: number) => {
  const n = g.attributes.position.count, a = new Float32Array(n * 2);
  for (let i = 0; i < n; i++) { a[i * 2] = w; a[i * 2 + 1] = h; }
  g.setAttribute('size', new THREE.BufferAttribute(a, 2));
  return g;
};
export const netH = (x: number) => 0.88 + 0.04 * (Math.abs(x) / 5) ** 2;

export class Court {
  group = new THREE.Group();
  sides: Record<Side, THREE.Group> = {left: new THREE.Group(), right: new THREE.Group(), near: new THREE.Group(), far: new THREE.Group()};
  net = new THREE.Group();
  constructor(b: Brand, detail = true) {
    const turf = new THREE.Mesh(new THREE.PlaneGeometry(W, L), turfMaterial(b));
    turf.rotation.x = -Math.PI / 2;
    turf.position.set(0, 0, -NET);
    turf.receiveShadow = true;
    turf.layers.enable(1);
    this.group.add(turf);
    const steel = std({color: '#15191D', roughness: 0.42, metalness: 0.75}, 'steel'), rail = std({color: b.orange, roughness: 0.5, metalness: 0.1}, 'rail');
    const glass = glassMaterial(), mesh = wireMaterial('fence', '#23292E', 0.05, 0.004, 0.45, 0.7), clamp = std({color: '#9AA5AB', roughness: 0.3, metalness: 0.9}, 'clamp');
    /** a plane that stands on the side: u along the wall */
    const panel = (side: Side, m: THREE.Material, u0: number, u1: number, z0: number, z1: number) => {
      const w = u1 - u0, h = z1 - z0, o = new THREE.Mesh(sized(new THREE.PlaneGeometry(w, h), w, h), m), c = (u0 + u1) / 2, z = (z0 + z1) / 2;
      if (side === 'left' || side === 'right') { o.rotation.y = Math.PI / 2; o.position.set(side === 'left' ? -W / 2 : W / 2, z, -c); } else o.position.set(c, z, side === 'near' ? 0 : -L);
      o.renderOrder = m === glass ? 6 : 5;
      this.sides[side].add(o);
    };
    const T = 0.05;       // posts stand outside the playing face
    const post = (side: Side, u: number, h: number, w = 0.07) => this.sides[side].add(side === 'left' || side === 'right' ? box(T, h, w, steel, (side === 'left' ? -1 : 1) * (W / 2 + T / 2 + 0.012), u, h / 2) : box(w, h, T, steel, u, side === 'near' ? -T / 2 - 0.012 : L + T / 2 + 0.012, h / 2));
    const beam = (side: Side, u0: number, u1: number, z: number, m: THREE.Material = steel, h = 0.05) => this.sides[side].add(side === 'left' || side === 'right' ? box(T, h, u1 - u0, m, (side === 'left' ? -1 : 1) * (W / 2 + T / 2 + 0.012), (u0 + u1) / 2, z, m === steel) : box(u1 - u0, h, T, m, (u0 + u1) / 2, side === 'near' ? -T / 2 - 0.012 : L + T / 2 + 0.012, z, m === steel));
    for (const side of ['near', 'far'] as Side[]) {
      for (let i = 0; i < 5; i++) { panel(side, glass, -5 + 2 * i + 0.008, -3 + 2 * i - 0.008, 0.012, 2.995); panel(side, mesh, -5 + 2 * i, -3 + 2 * i, 3.0, 4.0); }
      for (let i = 0; i <= 5; i++) post(side, -5 + 2 * i, 4);
      beam(side, -5, 5, 4.0); beam(side, -5, 5, 3.02, steel, 0.03); beam(side, -5, 5, 0.0, rail, 0.09);
      for (let i = 0; i <= 5; i++) for (const z of [0.35, 1.5, 2.65]) this.sides[side].add(box(0.09, 0.05, 0.014, clamp, -5 + 2 * i, side === 'near' ? 0.004 : L - 0.004, z, false));
    }
    for (const side of ['left', 'right'] as Side[]) {
      for (const far of [false, true]) {
        const y = (d: number) => (far ? L - d : d), span = (a: number, c: number): [number, number] => (far ? [y(c), y(a)] : [a, c]);
        const [a0, a1] = span(0, 2), [b0, b1] = span(2, 4);
        panel(side, glass, a0 + 0.008, a1 - 0.008, 0.012, 2.995); panel(side, mesh, a0, a1, 3.0, 4.0);
        panel(side, glass, b0 + 0.008, b1 - 0.008, 0.012, 1.995); panel(side, mesh, b0, b1, 2.0, 3.0);
        for (const [c0, c1] of [[4, 6], [6, 8], [8, 9.1]]) { const [p0, p1] = span(c0, c1); panel(side, mesh, p0, p1, 0.02, 3.0); }
        const [g0, g1] = span(9.1, 10); panel(side, mesh, g0, g1, 2.05, 3.0); beam(side, g0, g1, 2.05, steel, 0.04);   // access opening beside the net
        for (const [d, h] of [[0, 4], [2, 4], [4, 3], [6, 3], [8, 3], [9.1, 3]] as const) post(side, y(d), h);
        beam(side, a0, a1, 4.0); beam(side, ...span(2, 10), 3.0); beam(side, a0, a1, 3.02, steel, 0.03); beam(side, b0, b1, 2.02, steel, 0.03);
        beam(side, ...span(0, 9.1), 0.0, rail, 0.09); beam(side, ...span(4, 9.1), 1.5, steel, 0.03);
        for (const z of [0.35, 1.0, 1.65]) this.sides[side].add(box(0.014, 0.05, 0.09, clamp, side === 'left' ? -4.996 : 4.996, y(2), z, false));
      }
      post(side, NET, 3);
    }
    // net
    const N = 48, cord = wireMaterial('net', '#0E1114', 0.042, 0.0026, 0.9, 0), pos: number[] = [], uv: number[] = [], idx: number[] = [], bp: number[] = [];
    const band = (z0: (x: number) => number, z1: (x: number) => number, m: THREE.Material, d: number, order: number) => {
      const p: number[] = [], q: number[] = [], t: number[] = [];
      for (let i = 0; i <= N; i++) { const x = -4.93 + (9.86 * i) / N; p.push(x, z0(x), 0, x, z1(x), 0); q.push(x + 5, z0(x), x + 5, z1(x)); if (i < N) t.push(2 * i, 2 * i + 2, 2 * i + 1, 2 * i + 1, 2 * i + 2, 2 * i + 3); }
      for (const s of d ? [-d, d] : [0]) {
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(p.map((v, i) => (i % 3 === 2 ? s : v)), 3));
        g.setAttribute('uv', new THREE.Float32BufferAttribute(q, 2));
        g.setIndex(t); g.computeVertexNormals(); sized(g, 1, 1);
        const o = new THREE.Mesh(g, m);
        o.position.z = -NET; o.renderOrder = order; o.castShadow = m !== cord; o.receiveShadow = true;
        this.net.add(o);
      }
    };
    void pos; void uv; void idx; void bp;
    band(() => 0.01, (x) => netH(x) - 0.045, cord, 0, 5);
    const tape = std({color: '#F4F6F6', roughness: 0.8, side: THREE.DoubleSide}, 'tape');
    band((x) => netH(x) - 0.055, (x) => netH(x), tape, 0.006, 0);
    this.net.add(box(0.05, 0.87, 0.014, tape, 0, NET, 0.435));
    for (const x of [-4.95, 4.95]) this.net.add(box(0.07, 0.94, 0.07, steel, x, NET, 0.47));
    this.group.add(this.net);
    if (detail) for (const k of Object.keys(this.sides) as Side[]) this.group.add(this.sides[k]);
  }
  hide(h: string[]) { for (const k of Object.keys(this.sides) as Side[]) this.sides[k].visible = !h.includes(k); }
}
