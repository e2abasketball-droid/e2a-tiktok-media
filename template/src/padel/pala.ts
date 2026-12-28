// E2A Padel Studio: the padel racket ("pala"). FIP limits: 45.5 cm long, 26 cm wide, 38 mm thick, solid head with holes, short handle, wrist cord.
// Local frame: origin = centre of the grip, +Y = from the handle to the head, +Z = face normal. The centre of the face is at y = 0.215.
import * as THREE from 'three';
import {NOISE, patch, rep} from '../gev2/shader';

export type PalaLook = {face: string; accent: string; edge: string; grip: string};
export const PALAS = {
  orange: {face: '#14181C', accent: '#FE6A00', edge: '#FE6A00', grip: '#F2F2EF'},
  petrol: {face: '#0B2C3A', accent: '#FFFFFF', edge: '#00789F', grip: '#15191D'},
} satisfies Record<string, PalaLook>;
const TOP = 0.350, BOT = 0.070, HALF = 0.130, THICK = 0.038;
/** half width of the head at height y: round on top, tapering into the bridge */
const half = (y: number) => {
  const c = 0.222;
  if (y >= c) return HALF * Math.sqrt(Math.max(0, 1 - ((y - c) / (TOP - c)) ** 2.15));
  const u = (c - y) / (c - BOT);
  return HALF * (1 - 0.80 * u ** 2.4);
};
const outline = () => {
  const s = new THREE.Shape(), n = 40, r: [number, number][] = [];
  for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI, y = (TOP + BOT) / 2 - ((TOP - BOT) / 2) * Math.cos(a); r.push([half(y), y]); }
  s.moveTo(r[0][0], r[0][1]);
  for (let i = 1; i <= n; i++) s.lineTo(r[i][0], r[i][1]);
  for (let i = n - 1; i >= 0; i--) s.lineTo(-r[i][0], r[i][1]);
  s.closePath();
  // open bridge above the handle
  const h = new THREE.Path();
  h.moveTo(0, 0.082); h.lineTo(0.0165, 0.112); h.quadraticCurveTo(0, 0.122, -0.0165, 0.112); h.closePath();
  s.holes.push(h);
  for (let j = 0; j < 8; j++) for (let i = -4; i <= 4; i++) {
    const y = 0.152 + j * 0.0215, x = (i + (j % 2 ? 0.5 : 0)) * 0.024;
    if (Math.abs(x) > half(y) - 0.034 || y > TOP - 0.036) continue;
    const c = new THREE.Path();
    c.absellipse(x, y, 0.0056, 0.0056, 0, Math.PI * 2, true);
    s.holes.push(c);
  }
  return s;
};
let geo: THREE.BufferGeometry | undefined;
const headGeometry = () => {
  if (!geo) {
    const b = 0.006;
    geo = new THREE.ExtrudeGeometry(outline(), {depth: THICK - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: 0.0016, bevelOffset: -0.0016, bevelSegments: 3, curveSegments: 10, steps: 1});
    geo.translate(0, 0, -(THICK - 2 * b) / 2);
  }
  return geo;
};
export const makePala = (l: PalaLook) => {
  const g = new THREE.Group();
  const face = patch(new THREE.MeshPhysicalMaterial({color: '#ffffff', roughness: 0.42, metalness: 0.0, clearcoat: 0.55, clearcoatRoughness: 0.22}), `pala|${JSON.stringify(l)}`, (sh) => {
    sh.vertexShader = rep('varying vec3 vP; varying vec3 vNo;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n  vP = position; vNo = normal;');
    const c = (h: string) => { const k = new THREE.Color(h); return `vec3(${k.r.toFixed(4)}, ${k.g.toFixed(4)}, ${k.b.toFixed(4)})`; };
    sh.fragmentShader = rep('varying vec3 vP; varying vec3 vNo;\n' + NOISE + sh.fragmentShader, '#include <map_fragment>', `#include <map_fragment>
      { float w = max(fwidth(vP.x), fwidth(vP.y)) + 1e-5; vec3 base = ${c(l.face)}, acc = ${c(l.accent)};
        float weave = 0.5 + 0.5 * sin(vP.x * 2600.0) * sin(vP.y * 2600.0); base *= 1.0 + 0.35 * (weave - 0.5) * (1.0 - smoothstep(0.0004, 0.0012, w));
        float d = vP.x * 0.78 + (vP.y - 0.215) * 0.62;
        float s1 = smoothstep(w, -w, abs(d - 0.052) - 0.0135), s2 = smoothstep(w, -w, abs(d - 0.081) - 0.0042), s3 = smoothstep(w, -w, abs(d + 0.075) - 0.0070);
        vec3 col = mix(base, acc, max(s1, max(s2, s3)));
        float side = smoothstep(0.72, 0.45, abs(vNo.z)); col = mix(col, ${c(l.edge)}, side);
        diffuseColor.rgb = col; }`);
  });
  const head = new THREE.Mesh(headGeometry(), face);
  const wrap = patch(new THREE.MeshStandardMaterial({color: l.grip, roughness: 0.88}), `grip|${l.grip}`, (sh) => {
    sh.vertexShader = rep('varying vec3 vP;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n  vP = position;');
    sh.fragmentShader = rep('varying vec3 vP;\n' + sh.fragmentShader, '#include <map_fragment>', `#include <map_fragment>
      { float q = fract(vP.y / 0.017 + atan(vP.z, vP.x) / 6.2831853); diffuseColor.rgb *= 1.0 - 0.30 * smoothstep(0.10, 0.0, min(q, 1.0 - q)); }`);
  });
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.0155, 0.0165, 0.140, 18), wrap);
  handle.scale.set(1.08, 1, 0.92);
  handle.position.y = 0.010;
  const dark = patch(new THREE.MeshStandardMaterial({color: '#0F1215', roughness: 0.6}), 'butt');
  const butt = new THREE.Mesh(new THREE.CylinderGeometry(0.0185, 0.0180, 0.014, 18), dark);
  butt.position.y = -0.062;
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.0195, 0.0160, 0.020, 18), patch(new THREE.MeshStandardMaterial({color: l.edge, roughness: 0.5}), 'neck'));
  neck.position.y = 0.078; neck.scale.z = 0.95;
  g.add(head, handle, butt, neck);
  g.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { m.castShadow = m.receiveShadow = true; m.layers.enable(1); m.frustumCulled = false; } });
  return g;
};
/** the cord from the butt around the wrist (compulsory in padel). Built once per player in the frame of the paddle; `wrist` = centre and axis of the wrist there */
export const makeCord = (color: string, wrist: THREE.Vector3, axis: THREE.Vector3, r = 0.036) => {
  const n = axis.clone().normalize(), butt = new THREE.Vector3(0, -0.068, 0), u = butt.clone().sub(wrist);
  u.addScaledVector(n, -u.dot(n)).normalize();
  const v = new THREE.Vector3().crossVectors(n, u), pts: THREE.Vector3[] = [];
  for (let i = 0; i <= 20; i++) { const a = (i / 20) * Math.PI * 2; pts.push(wrist.clone().addScaledVector(u, r * Math.cos(a)).addScaledVector(v, r * Math.sin(a))); }
  const m = patch(new THREE.MeshStandardMaterial({color, roughness: 0.85}), 'cord'), g = new THREE.Group();
  g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, true), 40, 0.0028, 6, true), m));
  const a = wrist.clone().addScaledVector(u, r), mid = a.clone().lerp(butt, 0.5).addScaledVector(n, -0.012);
  g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([a, mid, butt]), 14, 0.0026, 6), m));
  g.traverse((o) => { o.layers.enable(1); (o as THREE.Mesh).frustumCulled = false; (o as THREE.Mesh).castShadow = true; });
  return g;
};
