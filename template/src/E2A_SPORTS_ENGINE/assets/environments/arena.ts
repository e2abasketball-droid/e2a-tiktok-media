// ENV_01 PROFESSIONAL PADEL ARENA: a hall for a final. Neutral greys and warm wood carry the place, the colours of the client live on LED, seats and kits only.
import * as THREE from 'three';
import {concrete, ledDisplay, paintedSteel, rubber, sportsFlooring} from '../../core/materials/library';
import {surface} from '../../core/shaders/surface';
import {at, many, mesh, rnd} from '../../core/optimization/instancing';
import type {EnvironmentDef} from '../../core/scene/environment';
import {crowd} from '../../core/scene/crowd';
import type {Seat} from '../../core/scene/crowd';
import {boardTexture, glow, plate} from '../../core/scene/signage';
import {ARENA_DIM as D, arenaMirror} from './mirrors.glsl';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';

export const ENV_01: EnvironmentDef = {id: 'ENV_01', label: 'Professional padel arena', rig: 'B_PROFESSIONAL_ARENA', mirror: arenaMirror,
  materials: (b) => ({turf: {color: b.court.turf, dry: b.court.turfDry, sandAmount: 0.62, wear: 0.7}, steel: {color: b.court.frame}}),
  build: ({brand: b, logo, density, courtDistance}) => {
    const G = new THREE.Group(), {X, Y0, Y1, H} = D, cy = (Y0 + Y1) / 2, time = {value: 0}, box = new THREE.BoxGeometry(1, 1, 1);
    const parts = {left: new THREE.Group(), right: new THREE.Group(), near: new THREE.Group(), far: new THREE.Group(), roof: new THREE.Group(), plates: new THREE.Group()}; G.add(...Object.values(parts));
    G.add(mesh(new THREE.PlaneGeometry(2 * X, Y1 - Y0), sportsFlooring({color: b.court.surround, tile: 0, rough: 0.52, speck: 0.35, mirror: 0.34}, arenaMirror, courtDistance), 0, cy, -0.012, {rx: -Math.PI / 2}));
    // walls: concrete base, warm timber slats above it washed by a line of light
    const slats = (w: number) => surface({key: `slats|${w}`, bump: 0, base: {color: '#6E4B31', roughness: 0.62, metalness: 0}, paint: `
      float q = U.x * ${w.toFixed(2)} / 0.16, z = U.y * ${(H - 2.6).toFixed(2)}, a = fwidth(q) + 1e-5, s = fract(q); float bar = mix(smoothstep(0.0, 0.08, s) * (1.0 - smoothstep(0.62, 0.72, s)), 0.60, smoothstep(0.25, 0.8, a));
      float id = e2aH2(vec2(floor(q), 3.0)), grain = e2aN2(vec2(U.x * ${(w * 60).toFixed(1)}, z * 1.6 + id * 30.0)); col *= (0.16 + 0.90 * bar) * (0.78 + 0.32 * id) * (0.85 + 0.30 * grain);
      emit += col * vec3(1.0, 0.80, 0.58) * (0.85 * exp(-z * 0.55) + 0.05) * (0.75 + 0.25 * cos(U.x * ${(w / 3.6 * 6.2832).toFixed(3)}));`});
    const base = concrete({color: '#5B6063', panel: [2.4, 1.3]});
    for (const [w, x, y, r] of [[2 * X, 0, Y1, 0], [2 * X, 0, Y0, Math.PI], [Y1 - Y0, -X, cy, Math.PI / 2], [Y1 - Y0, X, cy, -Math.PI / 2]] as const) G.add(mesh(new THREE.PlaneGeometry(w, H - 2.6), slats(w), x, y, 2.6 + (H - 2.6) / 2, {ry: r}), mesh(new THREE.PlaneGeometry(w, 2.6), base, x, y, 1.3, {ry: r}), mesh(new THREE.PlaneGeometry(w, 0.05), glow('#FFD9A8', 1.5), x, y - Math.sign(y - cy) * (r % Math.PI ? 0 : 0.03), 2.62, {ry: r, receive: false}));
    // roof: dark deck, two trusses, ten lamps over the court
    const dark = paintedSteel({color: '#1A1E21', rough: 0.6, metal: 0.4, wear: 0}), R: THREE.Matrix4[] = [], lamp: THREE.Matrix4[] = [], face: THREE.Matrix4[] = [];
    G.add(mesh(new THREE.PlaneGeometry(2 * X, Y1 - Y0), new THREE.MeshBasicMaterial({color: '#07090A'}), 0, cy, H, {rx: Math.PI / 2}));
    for (const x of [-4.6, 4.6]) { for (const [dx, z] of [[-0.22, 0], [0.22, 0], [0, 0.40]]) R.push(at(x + dx, 10, D.lampZ + 0.32 + z, [0.05, 0.05, 30])); for (let i = 0; i < 60; i++) for (const s of [-1, 1]) R.push(at(x + s * 0.11, -5 + i * 0.5, D.lampZ + 0.52, [0.025, 0.46, 0.025], [i % 2 ? 0.55 : -0.55, 0, s * 0.5])); }
    for (let i = 0; i < 7; i++) R.push(at(0, -11 + i * 7, H - 0.35, [2 * X, 0.30, 0.16]));
    for (let i = 0; i < 5; i++) for (const x of [-4.6, 4.6]) { const y = 2 + 4 * i; lamp.push(at(x, y, D.lampZ + 0.09, [1.6, 0.12, 0.70])); face.push(at(x, y, D.lampZ, [1.5, 1, 0.60])); }
    const down = new THREE.PlaneGeometry(1, 1); down.rotateX(Math.PI / 2);
    parts.roof.add(many(box, dark, R, {receive: false}), many(box, dark, lamp, {receive: false}), many(down, glow('#FFFBF2', 7), face, {receive: false}));
    const beam = new THREE.ShaderMaterial({transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: 'varying float vH; varying vec3 vN, vV; void main(){ vH = uv.y; vec4 p = modelViewMatrix * vec4(position, 1.0); vN = normalize(normalMatrix * normal); vV = normalize(-p.xyz); gl_Position = projectionMatrix * p; }', fragmentShader: 'varying float vH; varying vec3 vN, vV; void main(){ gl_FragColor = vec4(vec3(0.86, 0.88, 0.90) * 0.020 * pow(abs(dot(vN, vV)), 2.4) * pow(vH, 2.2), 1.0); }'});
    for (let i = 0; i < 5; i++) for (const x of [-4.6, 4.6]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 2.4, 8, 32, 1, true), beam); c.position.set(x * 0.92, D.lampZ - 4, -(2 + 4 * i)); c.renderOrder = 7; parts.roof.add(c); }
    // stands with rails, seats and people; LED ribbon in front
    const RZ = D.ribbonZ, rh = RZ[1] - RZ[0], c0 = b.claims[0], c1 = b.claims[1] ?? c0, ribbon = ledDisplay(boardTexture(b, logo, 26, rh, [c0, '@logo', c1, '@logo']), [26, rh], {gain: 0.62}), tier = concrete({color: '#4A4F52', panel: [2, 0.4], stain: 0.3});
    const seatG = mergeGeometries([(() => { const g = new THREE.BoxGeometry(0.42, 0.045, 0.40); g.translate(0, 0, 0.10); return g; })(), (() => { const g = new THREE.BoxGeometry(0.42, 0.40, 0.04); g.rotateX(-0.14); g.translate(0, 0.22, -0.13); return g; })()])!, plastic = rubber({color: b.colors.deep, rough: 0.55, grain: 0.3}), Q = new THREE.Quaternion(), U = new THREE.Vector3(0, 1, 0);
    const shirts = ['#C9CDCE', '#F1F2F0', '#2B3035', '#5A6167', '#8E3B2E', '#2F4B63', '#B9A88B', '#50604B', '#D9D4C7', '#3B3F45', b.colors.primary, b.colors.secondary, '#A7AFB5', '#6B4B3A'];
    for (const s of ['left', 'right'] as const) {
      const S = parts[s], d = s === 'left' ? -1 : 1, ry = s === 'left' ? Math.PI / 2 : -Math.PI / 2, x0 = D.ribbonX, rows = 8, seats: THREE.Matrix4[] = [], fans: Seat[] = [], T: THREE.Matrix4[] = [], rail: THREE.Matrix4[] = [];
      S.add(mesh(new THREE.PlaneGeometry(26, rh), ribbon, d * x0, 10, (RZ[0] + RZ[1]) / 2, {ry}), mesh(new THREE.BoxGeometry(0.12, 1.06, 26.1), dark, d * (x0 + 0.07), 10, 0.53));
      for (let r = 0; r < rows; r++) {
        const z = 0.62 + r * 0.44, x = d * (x0 + 0.95 + r * 0.84); T.push(at(x, 10, z / 2, [0.84, z, 26]));
        for (let j = 0; j < 50; j++) { const y = -2.4 + j * 0.506, i = r * 101 + j + (d > 0 ? 5000 : 0); if ((j + 4) % 17 < 2) continue; Q.setFromAxisAngle(U, ry); seats.push(new THREE.Matrix4().compose(new THREE.Vector3(x + d * 0.06, z + 0.36, -y), Q, new THREE.Vector3(1, 1, 1))); if (rnd(i, 1) < 0.86 * density) { const h = 0.92 + 0.16 * rnd(i, 2); Q.setFromAxisAngle(U, ry + (rnd(i, 3) - 0.5) * 0.35 + (y - 10) * 0.018 * d); fans.push({i, m: new THREE.Matrix4().compose(new THREE.Vector3(x + d * 0.02, z + 0.40, -y + (rnd(i, 4) - 0.5) * 0.06), Q, new THREE.Vector3(h, h, h))}); } }
      }
      for (let i = 0; i <= 13; i++) rail.push(at(d * (x0 + 0.16), -3 + i * 2, 1.32, [0.035, 0.56, 0.035])); for (const z of [1.34, 1.6]) rail.push(at(d * (x0 + 0.16), 10, z, [0.035, 0.035, 26]));
      S.add(many(box, tier, T), many(box, dark, rail), many(seatG, plastic, seats), crowd(fans, shirts, time, 0.42));
    }
    // boards behind the glass, screen over the far end, logo plates
    const bw = 10.8, bh = 0.86, board = ledDisplay(boardTexture(b, logo, bw, bh, [c0, '@logo']), [bw, bh], {gain: 0.66});
    parts.far.add(mesh(new THREE.PlaneGeometry(bw, bh), board, 0, D.boardY[1], 0.55), mesh(new THREE.BoxGeometry(bw + 0.1, bh + 0.08, 0.14), dark, 0, D.boardY[1] + 0.08, 0.53));
    parts.near.add(mesh(new THREE.PlaneGeometry(bw, bh), board, 0, D.boardY[0], 0.55, {ry: Math.PI}), mesh(new THREE.BoxGeometry(bw + 0.1, bh + 0.08, 0.14), dark, 0, D.boardY[0] - 0.08, 0.53));
    for (const [x, y, r] of [[0, Y1 - 0.12, 0], [0, Y0 + 0.12, Math.PI], [-X + 0.12, 10, Math.PI / 2], [X - 0.12, 10, -Math.PI / 2]] as const) { const p = plate(b, logo, 1.25, 0.72); p.position.set(x, 6.6, -y); p.rotation.y = r; parts.plates.add(p); }
    return {group: G, update: (t, cam, hide) => {
      time.value = t; parts.roof.visible = cam[2] < 9.2 && !hide.includes('roof'); parts.plates.visible = !hide.includes('plates'); parts.near.visible = !hide.includes('near') && cam[1] > -2; parts.far.visible = cam[1] < 22;
      parts.left.visible = !(cam[0] < -7.8 || hide.includes('stands')); parts.right.visible = !(cam[0] > 7.8 || hide.includes('stands'));
    }};
  }};
