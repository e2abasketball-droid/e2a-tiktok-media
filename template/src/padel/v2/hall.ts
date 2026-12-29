// E2A Padel Studio V2: the arena round the court. A dark, warm hall for a final: two stands with public along the sides, LED ribbons in the colours of the
// client, slatted end walls washed with light, a roof with light bars, a polished floor that mirrors all of it. The logo is always the original file on a
// light plate, in its own proportions. Nothing here ever stands between a camera and the ball.
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {NOISE, patch, rep} from '../../gev2/shader';
import {ARENA, HALL_GLSL} from './arena.glsl';
import type {Brand, Side} from './court';
import type {Hide} from './spec';

const glow = (c: string, k: number) => { const m = new THREE.MeshBasicMaterial(); m.color.set(c).multiplyScalar(k); return m; };
const put = (g: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, ry = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, z, -y); o.rotation.y = ry; o.receiveShadow = true; o.layers.enable(1); return o; };
const rnd = (i: number, k: number) => { const s = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return s - Math.floor(s); };

/** a sitting spectator of 260 triangles: colours by part (0 skin, 1 shirt, 2 trousers, 3 hair) */
const fan = () => {
  const part = (g: THREE.BufferGeometry, k: number) => { const q = g.index ? g.toNonIndexed() : g; q.deleteAttribute('uv'); q.setAttribute('aPart', new THREE.Float32BufferAttribute(new Array(q.attributes.position.count).fill(k), 1)); return q; };
  const at = (g: THREE.BufferGeometry, x: number, y: number, z: number, rx = 0, rz = 0, s: [number, number, number] = [1, 1, 1]) => { g.scale(...s); g.rotateX(rx); g.rotateZ(rz); g.translate(x, y, z); return g; };
  return mergeGeometries([
    part(at(new THREE.SphereGeometry(0.105, 8, 6), 0, 0.72, 0.02, 0, 0, [0.88, 1.12, 1]), 0), part(at(new THREE.SphereGeometry(0.110, 8, 5, 0, Math.PI * 2, 0, 1.45), 0, 0.735, 0.0, -0.25, 0, [0.92, 1.12, 1.02]), 3),
    part(at(new THREE.CapsuleGeometry(0.15, 0.30, 3, 9), 0, 0.34, 0, 0.06, 0, [1.22, 1, 0.80]), 1),
    ...[-1, 1].flatMap((s) => [part(at(new THREE.CapsuleGeometry(0.052, 0.24, 2, 6), s * 0.215, 0.40, 0.04, -0.35, s * 0.16), 1), part(at(new THREE.CapsuleGeometry(0.043, 0.20, 2, 6), s * 0.165, 0.22, 0.17, -1.25, -s * 0.25), 0), part(at(new THREE.CapsuleGeometry(0.075, 0.34, 2, 6), s * 0.10, 0.06, 0.22, Math.PI / 2 - 0.05, 0), 2)]),
  ])!;
};
const SKIN = ['#E2B08E', '#C98F6B', '#A8714E', '#7A4E35', '#F0C6A6', '#D9A17B'], HAIR = ['#15100D', '#2B1C12', '#4A3220', '#7B5836', '#1C1A1A', '#8D8781'];

export class Hall {
  group = new THREE.Group();
  /** trusses and bars under the roof: gone for a camera that looks down from above them */
  roof = new THREE.Group();
  plates: THREE.Group[] = [];
  lines = new THREE.Group();
  stands: Record<'left' | 'right', THREE.Group> = {left: new THREE.Group(), right: new THREE.Group()};
  sides: Record<Side, THREE.Group> = {left: new THREE.Group(), right: new THREE.Group(), near: new THREE.Group(), far: new THREE.Group()};
  private time = {value: 0};
  constructor(b: Brand, logo: THREE.Texture) {
    const G = this.group, X = 17, Y0 = -13, Y1 = 33, H = 10.5, cy = (Y0 + Y1) / 2;
    for (const k of Object.keys(this.sides) as Side[]) G.add(this.sides[k]);
    G.add(this.roof, this.lines, this.stands.left, this.stands.right);
    // polished floor round the court
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(2 * X, Y1 - Y0), patch(new THREE.MeshPhysicalMaterial({color: b.surround, roughness: 0.42, metalness: 0, specularIntensity: 0.5, envMapIntensity: 0.25}), 'hallfloor2', (sh) => {
      sh.vertexShader = rep('varying vec3 vW;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n  vW = (modelMatrix * vec4(position, 1.0)).xyz;');
      let f = 'varying vec3 vW;\n' + NOISE + HALL_GLSL + sh.fragmentShader;
      f = rep(f, '#include <map_fragment>', `#include <map_fragment>
        vec2 P = vec2(vW.x, -vW.z); vec2 q = max(abs(P - vec2(0.0, 10.0)) - vec2(5.0, 10.0), 0.0); float dC = length(q);
        diffuseColor.rgb *= mix(0.42, 1.0, exp(-dC * 0.40)) * (0.92 + 0.16 * e2aN2(P * 1.7));
        { vec2 t = abs(fract(P / 1.25) - 0.5) * 1.25; float j = 0.625 - max(t.x, t.y); diffuseColor.rgb *= 1.0 - 0.35 * (1.0 - smoothstep(0.004, 0.004 + fwidth(j) + 1e-5, j)); }
        float shutF = 1.0 - 0.5 * exp(-dC / 0.12);`);
      f = rep(f, '#include <opaque_fragment>', `
        { vec3 I = normalize(vW - cameraPosition), R = reflect(I, vec3(0.0, 1.0, 0.0)); float F = 0.045 + 0.60 * pow(1.0 - max(-I.y, 0.0), 4.0);
          outgoingLight = outgoingLight * shutF + hallAt(vec3(vW.x, -vW.z, 0.0), vec3(R.x, -R.z, R.y), 0.030 + 0.02 * e2aN2(P * 3.0)) * F * smoothstep(0.02, 0.25, dC); }
        #include <opaque_fragment>`);
      sh.fragmentShader = f;
    }));
    floor.rotation.x = -Math.PI / 2;
    floor.position.set(0, -0.012, -cy);
    floor.receiveShadow = true;
    floor.layers.enable(1);
    G.add(floor);
    // walls: vertical slats with a wash of light from the foot, warmer in the middle where the logo hangs
    const wall = (w: number, hero: boolean) => patch(new THREE.MeshStandardMaterial({color: '#0C2430', roughness: 0.8}), `hallwall2|${w}|${hero}`, (sh) => {
      sh.vertexShader = rep('varying vec2 vU;\n' + sh.vertexShader, '#include <begin_vertex>', `#include <begin_vertex>\n  vU = uv * vec2(${w.toFixed(1)}, ${H.toFixed(1)});`);
      sh.fragmentShader = rep(rep('varying vec2 vU;\n' + NOISE + sh.fragmentShader, '#include <map_fragment>', `#include <map_fragment>
        float qs = vU.x / 0.24, sl = fract(qs), aa = fwidth(qs) + 1e-5; float bar = mix(smoothstep(0.0, 0.10, sl) * (1.0 - smoothstep(0.62, 0.74, sl)), 0.62, smoothstep(0.25, 0.8, aa));
        diffuseColor.rgb *= 0.30 + 0.95 * bar;`),
      '#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        { float cx = (vU.x - ${(w / 2).toFixed(2)}); float up = exp(-vU.y * 0.62), wash = 0.55 + 0.45 * cos(cx * 6.2831853 / 3.4);
          vec3 petrol = vec3(0.0020, 0.052, 0.082), warm = vec3(0.095, 0.0135, 0.0008);
          totalEmissiveRadiance += (0.25 + 0.95 * bar) * (petrol * (up * 1.25 * wash + 0.10) + petrol * 0.55 * exp(-(${H.toFixed(1)} - vU.y) * 0.45)) ${hero ? '+ (0.25 + 0.95 * bar) * (petrol * 1.35 + warm * 0.16) * exp(-pow(cx / 4.6, 2.0) - pow((vU.y - 6.0) / 2.6, 2.0))' : ''}; }`);
    });
    G.add(put(new THREE.PlaneGeometry(2 * X, H), wall(2 * X, true), 0, Y1, H / 2), put(new THREE.PlaneGeometry(2 * X, H), wall(2 * X, true), 0, Y0, H / 2, Math.PI), put(new THREE.PlaneGeometry(Y1 - Y0, H), wall(Y1 - Y0, false), -X, cy, H / 2, Math.PI / 2), put(new THREE.PlaneGeometry(Y1 - Y0, H), wall(Y1 - Y0, false), X, cy, H / 2, -Math.PI / 2));
    const roof = new THREE.Mesh(new THREE.PlaneGeometry(2 * X, Y1 - Y0), new THREE.MeshBasicMaterial({color: '#02070A'}));
    roof.rotation.x = Math.PI / 2; roof.position.set(0, H, -cy);
    G.add(roof);
    const line = glow(b.orange, 2.3), cool = glow('#7FD6F2', 1.2), white = glow('#EAF6FA', 3.2), dark = patch(new THREE.MeshStandardMaterial({color: '#0A1116', roughness: 0.55, metalness: 0.5}), 'truss');
    for (const [w, x, y, r] of [[2 * X, 0, Y1 - 0.05, 0], [2 * X, 0, Y0 + 0.05, Math.PI]] as const) { this.lines.add(put(new THREE.PlaneGeometry(w, 0.055), line, x, y, 0.30, r)); this.roof.add(put(new THREE.PlaneGeometry(w, 0.040), cool, x, y, H - 1.1, r)); }
    // roof: light bars hung from trusses with lattice
    for (let i = 0; i < 6; i++) {
      const y = -7 + i * 7;
      for (const z of [H - 0.30, H - 0.72]) this.roof.add(put(new THREE.BoxGeometry(2 * X, 0.07, 0.07), dark, 0, y, z));
      const n = 34, lat = new THREE.InstancedMesh(new THREE.BoxGeometry(0.035, 0.56, 0.035), dark, n), M = new THREE.Matrix4();
      for (let j = 0; j < n; j++) { M.makeRotationZ(j % 2 ? 0.86 : -0.86); M.setPosition(-X + (j + 0.5) * ((2 * X) / n), H - 0.51, -y); lat.setMatrixAt(j, M); }
      lat.layers.enable(1); lat.frustumCulled = false;
      this.roof.add(lat);
      for (const x of [-11, -4.2, 4.2, 11]) { const o = put(new THREE.PlaneGeometry(2.6, 0.14), white, x, y + 0.6, ARENA.roof); o.rotation.x = Math.PI / 2; this.roof.add(o, put(new THREE.BoxGeometry(2.7, 0.06, 0.22), dark, x, y + 0.6, ARENA.roof + 0.04)); }
    }
    // lamp posts of the court: outside the enclosure, heads over it, a faint cone of light in the haze
    const steel = patch(new THREE.MeshStandardMaterial({color: '#15191D', roughness: 0.4, metalness: 0.8}), 'lamppost'), led = glow('#FBFDFF', 9);
    const beam = new THREE.ShaderMaterial({transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: {},
      vertexShader: 'varying float vH; varying vec3 vN; varying vec3 vV; void main(){ vH = uv.y; vec4 p = modelViewMatrix * vec4(position, 1.0); vN = normalize(normalMatrix * normal); vV = normalize(-p.xyz); gl_Position = projectionMatrix * p; }',
      fragmentShader: 'varying float vH; varying vec3 vN; varying vec3 vV; void main(){ float r = pow(abs(dot(vN, vV)), 2.2); gl_FragColor = vec4(vec3(0.60, 0.80, 0.92) * 0.030 * r * pow(vH, 2.6), 1.0); }'});
    for (const s of ['left', 'right'] as Side[]) for (const y of [3.0, 17.0]) {
      const x = s === 'left' ? -5.22 : 5.22, a = s === 'left' ? 1 : -1;
      const p = put(new THREE.BoxGeometry(0.1, 6.2, 0.1), steel, x, y, 3.1), arm = put(new THREE.BoxGeometry(0.9, 0.08, 0.08), steel, x + a * 0.35, y, 6.2), h = put(new THREE.BoxGeometry(0.62, 0.07, 0.5), steel, x + a * 0.75, y, 6.15), l = put(new THREE.PlaneGeometry(0.54, 0.42), led, x + a * 0.75, y, 6.11);
      l.rotation.x = Math.PI / 2;
      p.castShadow = false;
      const c = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 2.5, 6.0, 40, 1, true), beam); c.position.set(x + a * 1.35, 3.12, -y); c.rotation.z = a * 0.20; c.renderOrder = 7;
      this.sides[s].add(p, arm, h, l, c);
    }
    // brand: boards behind the back glass, ribbons in front of the stands, plates with the logo high on the walls
    const board = (w: number, h: number, words: string[], k: number) => {
      const c = document.createElement('canvas'); c.width = 4096; c.height = Math.round((4096 * h) / w);
      const g = c.getContext('2d')!, W = c.width, HH = c.height;
      g.fillStyle = b.deep; g.fillRect(0, 0, W, HH);
      const gr = g.createLinearGradient(0, 0, W, 0); gr.addColorStop(0, 'rgba(0,104,143,0)'); gr.addColorStop(0.5, 'rgba(0,136,186,.55)'); gr.addColorStop(1, 'rgba(0,104,143,0)');
      g.fillStyle = gr; g.fillRect(0, 0, W, HH);
      g.fillStyle = b.orange; g.fillRect(0, HH - HH * 0.08, W, HH * 0.08);
      const chev = (x: number, dir: number, a: number) => { g.globalAlpha = a; g.beginPath(); const t = HH * 0.16, q = HH * 0.28, y0 = HH * 0.2, y1 = HH * 0.76, m = (y0 + y1) / 2; g.moveTo(x, y0); g.lineTo(x + dir * t, y0); g.lineTo(x + dir * (t + q), m); g.lineTo(x + dir * t, y1); g.lineTo(x, y1); g.lineTo(x + dir * q, m); g.closePath(); g.fill(); g.globalAlpha = 1; };
      const n = words.length;
      words.forEach((word, i) => {
        const cx = (W * (i + 0.5)) / n, half = W / n / 2;
        for (let j = 0; j < 4; j++) { g.fillStyle = b.orange; chev(cx - half * 0.92 + j * HH * 0.40, 1, 0.25 + 0.2 * j); chev(cx + half * 0.92 - j * HH * 0.40, -1, 0.25 + 0.2 * j); }
        g.fillStyle = '#FFFFFF'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `800 ${Math.round(HH * 0.48)}px "Barlow Condensed", Inter, sans-serif`; (g as unknown as {letterSpacing: string}).letterSpacing = `${Math.round(HH * 0.05)}px`;
        g.fillText(word, cx, HH * 0.47);
      });
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16;
      const m = new THREE.MeshBasicMaterial({map: t}); m.color.setScalar(k);
      return m;
    };
    const bm = board(9.6, 0.86, ['CONSTRUYE EL PUNTO'], 0.70);
    this.sides.far.add(put(new THREE.PlaneGeometry(9.6, 0.86), bm, 0, 21.6, 0.5), put(new THREE.BoxGeometry(9.7, 0.92, 0.12), dark, 0, 21.68, 0.48));
    this.sides.near.add(put(new THREE.PlaneGeometry(9.6, 0.86), bm, 0, -1.6, 0.5, Math.PI), put(new THREE.BoxGeometry(9.7, 0.92, 0.12), dark, 0, -1.68, 0.48));
    // stands: six rows, seats, public
    const RZ = ARENA.ribbonZ, rib = board(24, RZ[1] - RZ[0], ['CONSTRUYE EL PUNTO', 'JUEGA CON INTENCIÓN', 'CONSTRUYE EL PUNTO', 'JUEGA CON INTENCIÓN'], 0.62), concrete = patch(new THREE.MeshStandardMaterial({color: '#0B1A22', roughness: 0.9}), 'tier'), geo = fan();
    const seatG = mergeGeometries([(() => { const g = new THREE.BoxGeometry(0.42, 0.05, 0.40); g.translate(0, 0.0, 0.10); return g; })(), (() => { const g = new THREE.BoxGeometry(0.42, 0.40, 0.045); g.rotateX(-0.14); g.translate(0, 0.22, -0.13); return g; })()])!;
    const seatM = patch(new THREE.MeshStandardMaterial({color: '#0D3D52', roughness: 0.7}), 'seat');
    const people = () => patch(new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.95}), 'fans', (sh) => {
      sh.uniforms.uT = this.time;
      sh.vertexShader = rep(`attribute float aPart; attribute vec3 iSkin; attribute vec3 iShirt; attribute vec3 iLeg; attribute vec3 iHair; attribute float iPh; uniform float uT; varying vec3 vC;\n` + sh.vertexShader, '#include <begin_vertex>', `#include <begin_vertex>
        vC = aPart < 0.5 ? iSkin : aPart < 1.5 ? iShirt : aPart < 2.5 ? iLeg : iHair;
        { float k = smoothstep(0.05, 0.75, position.y); transformed.x += k * 0.018 * sin(uT * (0.6 + 0.5 * fract(iPh * 7.0)) + iPh * 40.0); transformed.z += k * (0.05 * fract(iPh * 13.0) + 0.012 * sin(uT * 0.8 + iPh * 90.0)); }`);
      sh.fragmentShader = rep('varying vec3 vC;\n' + sh.fragmentShader, '#include <map_fragment>', '#include <map_fragment>\n  diffuseColor.rgb = vC;');
    });
    for (const s of ['left', 'right'] as const) {
      const S = this.stands[s], d = s === 'left' ? -1 : 1, x0 = ARENA.ribbonX, ry = s === 'left' ? Math.PI / 2 : -Math.PI / 2, rows = 6, deep = 0.82, rise = 0.42, base = 0.55;
      S.add(put(new THREE.PlaneGeometry(24, RZ[1] - RZ[0]), rib, d * x0, 10, (RZ[0] + RZ[1]) / 2, ry), put(new THREE.BoxGeometry(0.10, RZ[1] + 0.03, 24.1), dark, d * (x0 + 0.06), 10, (RZ[1] + 0.03) / 2));
      const seats: THREE.Matrix4[] = [], fans: {m: THREE.Matrix4; i: number}[] = [], Q = new THREE.Quaternion(), U = new THREE.Vector3(0, 1, 0);
      for (let r = 0; r < rows; r++) {
        const z = base + r * rise, x = d * (x0 + 0.75 + r * deep);
        S.add(put(new THREE.BoxGeometry(deep, z, 24), concrete, x, 10, z / 2));
        for (let j = 0; j < 46; j++) {
          const y = -1.6 + j * 0.505, i = r * 101 + j + (d > 0 ? 5000 : 0);
          if (Math.abs(((j + 4) % 16) - 0.5) < 1) continue;                                          // stairs
          Q.setFromAxisAngle(U, ry);
          seats.push(new THREE.Matrix4().compose(new THREE.Vector3(x + d * 0.06, z + 0.36, -y), Q, new THREE.Vector3(1, 1, 1)));
          if (rnd(i, 1) < 0.80) { const h = 0.92 + 0.16 * rnd(i, 2); Q.setFromAxisAngle(U, ry + (rnd(i, 3) - 0.5) * 0.35 + (y - 10) * 0.018 * d); fans.push({i, m: new THREE.Matrix4().compose(new THREE.Vector3(x + d * 0.02, z + 0.40, -y + (rnd(i, 4) - 0.5) * 0.06), Q, new THREE.Vector3(h, h, h))}); }
        }
      }
      const sm = new THREE.InstancedMesh(seatG, seatM, seats.length), pg = geo.clone(), C = new THREE.Color(), n = fans.length;
      seats.forEach((m, i) => sm.setMatrixAt(i, m));
      const col = (k: string, pick: (i: number) => string | THREE.Color, dim: number) => { const a = new Float32Array(n * 3); fans.forEach((f, j) => { C.set(pick(f.i) as string).multiplyScalar(dim); C.toArray(a, j * 3); }); pg.setAttribute(k, new THREE.InstancedBufferAttribute(a, 3)); };
      const shirts = ['#FE6A00', '#F3F5F6', '#00688F', '#20262B', '#C7CDD1', '#0B2F3E', '#8FA1AB', '#D8DEE1', '#3B4850', '#B8560D', '#E8E2D6', '#1E4C62'];
      col('iSkin', (i) => SKIN[Math.floor(rnd(i, 5) * SKIN.length)], 0.34); col('iHair', (i) => HAIR[Math.floor(rnd(i, 6) * HAIR.length)], 0.45); col('iShirt', (i) => shirts[Math.floor(rnd(i, 7) * shirts.length)], 0.22); col('iLeg', (i) => ['#141B21', '#26323B', '#1D2A3D', '#39424A'][Math.floor(rnd(i, 8) * 4)], 0.4);
      pg.setAttribute('iPh', new THREE.InstancedBufferAttribute(new Float32Array(fans.map((f) => rnd(f.i, 9))), 1));
      const pm = new THREE.InstancedMesh(pg, people(), n);
      fans.forEach((f, i) => pm.setMatrixAt(i, f.m));
      for (const o of [sm, pm]) { o.receiveShadow = false; o.castShadow = false; o.frustumCulled = false; o.layers.enable(1); S.add(o); }
    }
    const img = logo.image as {width: number; height: number}, ar = img.width / img.height;
    const plate = (h: number) => {      // white rounded plate, logo inside in its own proportions
      const pw = h * ar + 0.55, ph = h + 0.55, r = 0.22, s = new THREE.Shape(), g = new THREE.Group();
      s.moveTo(-pw / 2 + r, -ph / 2); s.lineTo(pw / 2 - r, -ph / 2); s.quadraticCurveTo(pw / 2, -ph / 2, pw / 2, -ph / 2 + r); s.lineTo(pw / 2, ph / 2 - r); s.quadraticCurveTo(pw / 2, ph / 2, pw / 2 - r, ph / 2); s.lineTo(-pw / 2 + r, ph / 2); s.quadraticCurveTo(-pw / 2, ph / 2, -pw / 2, ph / 2 - r); s.lineTo(-pw / 2, -ph / 2 + r); s.quadraticCurveTo(-pw / 2, -ph / 2, -pw / 2 + r, -ph / 2);
      const back = new THREE.Mesh(new THREE.ShapeGeometry(s, 10), new THREE.MeshBasicMaterial({color: new THREE.Color(0.80, 0.82, 0.83)}));
      const lm = new THREE.MeshBasicMaterial({map: logo, transparent: true, depthWrite: false}); lm.color.setScalar(0.86);
      const l = new THREE.Mesh(new THREE.PlaneGeometry(h * ar, h), lm); l.position.z = 0.03; l.renderOrder = 1;
      const halo = new THREE.Mesh(new THREE.ShapeGeometry(s, 10), glow(b.orange, 1.5)); halo.scale.set(1.030, 1.036, 1); halo.position.z = -0.03;
      g.add(halo, back, l);
      return g;
    };
    const a = plate(2.1); a.position.set(0, 6.2, -(Y1 - 0.12)); G.add(a);
    const c = plate(2.1); c.position.set(0, 6.2, -(Y0 + 0.12)); c.rotation.y = Math.PI; G.add(c);
    const d = plate(1.9); d.position.set(-X + 0.12, 6.4, -10); d.rotation.y = Math.PI / 2; G.add(d);
    const e = plate(1.9); e.position.set(X - 0.12, 6.4, -10); e.rotation.y = -Math.PI / 2; G.add(e);
    this.plates.push(a, c, d, e);
  }
  /** 'plates' leaves the logo plates of the walls out of a shot that would cut them or show the logo twice; 'lines' the LED at the foot of the walls, 'roof' the
   *  roof lights where they would run through a title. A stand the camera is in is taken away */
  hide(h: Hide[], cam: [number, number, number], t = 0) {
    this.time.value = t;
    this.roof.visible = cam[2] < 9.2 && !h.includes('roof');
    this.lines.visible = !h.includes('lines');
    this.stands.left.visible = !(cam[0] < -7.7 || h.includes('stands') || (h.includes('left') && cam[0] < -4.9));
    this.stands.right.visible = !(cam[0] > 7.7 || h.includes('stands') || (h.includes('right') && cam[0] > 4.9));
    for (const p of this.plates) p.visible = !h.includes('plates');
    for (const k of Object.keys(this.sides) as Side[]) this.sides[k].visible = !h.includes(k);
  }
}
