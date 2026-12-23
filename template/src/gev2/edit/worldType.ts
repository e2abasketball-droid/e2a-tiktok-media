// E2A Graphics Engine V2 · WORLD TYPE: words that belong to the arena. Real letters (Anton outlines, extruded, bevelled) that stand on
// the floor: lit by the lamps of the shot, casting and receiving its shadows, hidden by the players, mirrored in the varnish.
//   "fx": [{"fx": "worldType", "args": {"lines": ["SPAIN"], "at": [0, -0.9], "h": 2.6, "yaw": 0, "look": "signature", "from": 0.2, "to": 2.8}}]
// and words that lie on the floor (floor projection layer, under the feet):
//   "floor": [{"painter": "worldTypeFloor", "args": {"text": "THE READ", "at": [0, 10.6], "w": 9, "yaw": 0, "from": 0.2, "to": 3}}]
// at = metres on the court, h = cap height in metres, yaw in degrees (0 = faces half court, same sense as the cameras), from / to = seconds of the SHOT.
import * as THREE from 'three';
import type {FxCtx} from '../fx';
import {registerFx} from '../fx';
import {registerPainter} from '../floorLayer';
import {patch, rep} from '../shader';
import raw from './anton-outlines.json';
import {DUR, EASE, clamp, go, INK} from './design';

type Font = {em: number; cap: number; g: Record<string, [number, string]>; k: Record<string, number>};
const F = raw as unknown as Font;
/** outline of a glyph as three.js shapes (holes found by three.js from the winding), 1 unit = 1 em */
const shapesOf = (ch: string): THREE.Shape[] => {
  const g = F.g[ch];
  if (!g || !g[1]) return [];
  const p = new THREE.ShapePath(), s = 1 / F.em, t = g[1].split(' ');
  for (let i = 0; i < t.length;) {
    const c = t[i++], n = () => Number(t[i++]) * s;
    if (c === 'M') { const x = n(), y = n(); p.moveTo(x, y); }
    else if (c === 'L') { const x = n(), y = n(), q = p.currentPath?.currentPoint; if (!q || q.x !== x || q.y !== y) p.lineTo(x, y); }
    else if (c === 'Q') { const a = n(), b = n(), x = n(), y = n(); p.quadraticCurveTo(a, b, x, y); }
    else if (c === 'C') { const a = n(), b = n(), d = n(), e = n(), x = n(), y = n(); p.bezierCurveTo(a, b, d, e, x, y); }
  }
  return p.toShapes(false);
};
/** letters of a line with their pen position, in cap heights */
export const setLine = (text: string, track = 0.012) => {
  const k = F.em / F.cap, out: {ch: string; x: number; w: number}[] = [], s = text.toUpperCase();
  let x = 0;
  for (let i = 0; i < s.length; i++) {
    const g = F.g[s[i]];
    if (!g) throw new Error(`gev2 worldType: no letter "${s[i]}"`);
    x += (F.k[(s[i - 1] ?? '') + s[i]] ?? 0) / F.cap;
    const w = (g[0] / F.em) * k;
    out.push({ch: s[i], x, w});
    x += w + track * k;
  }
  return {letters: out, width: x - track * k};
};
const geos = new Map<string, THREE.ExtrudeGeometry>();
const geoOf = (ch: string, depth: number) => {
  const key = `${ch}|${depth}`;
  let g = geos.get(key);
  if (!g) {
    const k = F.em / F.cap; // cap height = 1
    g = new THREE.ExtrudeGeometry(shapesOf(ch), {depth: depth / k, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.0085, bevelOffset: -0.0085, bevelSegments: 3, curveSegments: 7});
    g.scale(k, k, k);
    geos.set(key, g);
  }
  return g;
};

export type Look = {front: string; side: string; metal: number; rough: number; sideRough: number; glow: number; sideGlow: number};
export const LOOKS: Record<string, Look> = {
  /** ivory faces, gold flanks: the E2A look on wood and in the dark */
  signature: {front: '#EFEAE0', side: '#C9962F', metal: 0, rough: 0.5, sideRough: 0.3, glow: 0.16, sideGlow: 0.10},
  gold: {front: '#D9A642', side: '#8A6420', metal: 1, rough: 0.34, sideRough: 0.4, glow: 0.10, sideGlow: 0.03},
  /** for light floors and halls */
  navy: {front: '#0E2C57', side: '#C9962F', metal: 0, rough: 0.38, sideRough: 0.3, glow: 0.03, sideGlow: 0.06},
  /** letters made of light: dark arenas */
  light: {front: '#FFE2A0', side: '#5A421A', metal: 0, rough: 0.6, sideRough: 0.5, glow: 1.5, sideGlow: 0.15},
};
/** faces lit by the arena; nothing below the floor is drawn (the mirror camera looks from there), a soft light runs over the word once */
const material = (color: string, metal: number, rough: number, glow: number, u: Record<string, THREE.IUniform>) => patch(new THREE.MeshPhysicalMaterial({color, metalness: metal, roughness: rough, emissive: color, emissiveIntensity: glow, clearcoat: 0.25, clearcoatRoughness: 0.35, envMapIntensity: 1.1}), 'worldType', (sh) => {
  Object.assign(sh.uniforms, u);
  sh.vertexShader = rep('varying vec3 vWT; varying float vAcross;\nuniform vec4 uSpan;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n vWT = (modelMatrix * vec4(position, 1.0)).xyz; vAcross = dot(vWT.xz - uSpan.xy, uSpan.zw) + vWT.y * 0.25;');
  let f = 'varying vec3 vWT; varying float vAcross; uniform float uGleam, uDim;\n' + sh.fragmentShader;
  f = rep(f, '#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\n if (vWT.y < 0.0015) discard;');
  f = rep(f, '#include <opaque_fragment>', /* glsl */ `
    { float q = (vAcross - uGleam) / 0.55; outgoingLight += diffuseColor.rgb * 0.9 * exp(-q * q); }
    outgoingLight *= uDim * mix(0.55, 1.0, smoothstep(0.0, 0.55, vWT.y));          // the foot of the letters sinks into the floor
    #include <opaque_fragment>`);
  sh.fragmentShader = f;
});

/** how a word comes and goes, for every letter: 1 = stands, 0 = under the floor. Tested: starts at 0, ends at 0, never above 1 */
export const riseOf = (clip: number, i: number, n: number, a: {from?: number; to?: number; in?: number; out?: number; stagger?: number}) => {
  const from = a.from ?? 0, st = Math.min(a.stagger ?? 0.055, 0.5 / Math.max(1, n)), u = go(clip, from + i * st, a.in ?? 0.7, 'out');
  return a.to === undefined ? u : u * (1 - go(clip, a.to - (a.out ?? 0.4) - st * n * 0.4 + i * st * 0.4, a.out ?? 0.4, 'in'));
};

registerFx('worldType', (a) => {
  const lines: string[] = a.lines ?? [a.text ?? 'E2A'], h = a.h ?? 2.2, look: Look = {...LOOKS[a.look ?? 'signature'], ...(a.colors ?? {})}, depth = (a.depth ?? 0.16) / h;
  const yaw = ((a.yaw ?? 0) * Math.PI) / 180, u = {uGleam: {value: -99}, uDim: {value: 1}, uSpan: {value: new THREE.Vector4()}};
  const mats = [material(look.front, look.metal, look.rough, look.glow, u), material(look.side, 1, look.sideRough, look.sideGlow, u)];
  const root = new THREE.Group(), letters: {o: THREE.Mesh; y: number; i: number}[] = [], gap = a.leading ?? 0.14, set = lines.map((l) => setLine(l, a.track ?? 0.012)), W = Math.max(...set.map((l) => l.width));
  let n = 0;
  set.forEach((l, r) => {
    const y = (lines.length - 1 - r) * (1 + gap), off = a.align === 'left' ? -W / 2 : a.align === 'right' ? W / 2 - l.width : -l.width / 2;
    for (const c of l.letters) {
      if (c.ch === ' ') continue;
      const o = new THREE.Mesh(geoOf(c.ch, depth), mats);
      o.position.set(c.x + off, y, -depth / 2);
      o.castShadow = o.receiveShadow = true;
      root.add(o);
      letters.push({o, y, i: n++});
    }
  });
  root.scale.setScalar(h);
  root.position.set(a.at?.[0] ?? 0, a.z ?? 0, -(a.at?.[1] ?? -0.9));
  root.rotation.y = yaw + Math.PI; // yaw 0 reads from half court, same sense as the cameras
  const dir = new THREE.Vector3(1, 0, 0).applyAxisAngle(new THREE.Vector3(0, 1, 0), root.rotation.y), half = (W * h) / 2, top = h * (lines.length + (lines.length - 1) * gap);
  u.uSpan.value.set(root.position.x, root.position.z, dir.x, dir.z);
  return {object: root, update: (c: FxCtx) => {
    const from = a.from ?? 0;
    for (const l of letters) {
      const k = riseOf(c.clip, l.i, n, a);
      l.o.visible = k > 0.001;
      l.o.position.y = l.y - (1 - k) * (l.y + 1.06);
    }
    const g = go(c.clip, from + 0.35, a.gleam ?? 1.1, 'io');
    u.uGleam.value = a.gleam === 0 ? -99 : -half - 1.2 + g * (2 * half + 2.6 + top * 0.25);
    u.uDim.value = a.dim ?? 1;
  }};
});

/** a word that lies on the floor like light on the wood: {text, at, w (width in m) or size (cap height in m), yaw, color, from, to, outline} */
registerPainter('worldTypeFloor', (g, c, a) => {
  const from = a.from ?? 0, text = String(a.text ?? 'E2A'), l = setLine(text, a.track ?? 0.02), size = a.size ?? (a.w ?? 8) / l.width, W = l.width * size;
  const out = a.to === undefined ? 0 : go(c.clip, a.to - 0.35, 0.35, 'in');
  g.save();
  g.translate(a.at?.[0] ?? 0, a.at?.[1] ?? 10.5);
  g.rotate(((a.yaw ?? c.yaw) * Math.PI) / 180 + Math.PI);
  g.scale(size, size);
  const x0 = -l.width / 2, base = g.globalAlpha;
  l.letters.forEach((q, i) => {
    const k = go(c.clip, from + i * Math.min(0.05, 0.45 / l.letters.length), 0.6, 'out');
    if (k <= 0 || q.ch === ' ' || out >= 1) return;
    g.save();
    g.beginPath();                                   // mask of one letter: it slides up from its own baseline
    g.rect(x0 + q.x - 0.02, -0.03, q.w + 0.04, 1.06);
    g.clip();
    g.translate(x0 + q.x, -(1 - k) * 1.05 + out * 1.05);
    g.beginPath();
    pathOf(g, q.ch);
    g.globalAlpha = base * (a.alpha ?? 0.92);
    if (a.outline) { g.strokeStyle = a.color ?? INK.white; g.lineWidth = 0.022; g.stroke(); } else { g.fillStyle = a.color ?? INK.white; g.fill('evenodd'); }
    g.restore();
  });
  if (a.rule !== false) {                            // thin gold rule under the word
    const k = go(c.clip, from, 0.55, 'io') * (1 - out);
    g.globalAlpha = base;
    g.fillStyle = a.ruleColor ?? '#F2C14E';
    g.fillRect(x0, -0.13, l.width * k, 0.026);
  }
  g.restore();
  void W;
});
const pathOf = (g: CanvasRenderingContext2D, ch: string) => {
  const s = 1 / F.cap, t = (F.g[ch]?.[1] ?? '').split(' ');
  for (let i = 0; i < t.length;) {
    const c = t[i++], n = () => Number(t[i++]) * s;
    if (c === 'M') g.moveTo(n(), n()); else if (c === 'L') g.lineTo(n(), n()); else if (c === 'Q') g.quadraticCurveTo(n(), n(), n(), n()); else if (c === 'C') g.bezierCurveTo(n(), n(), n(), n(), n(), n()); else if (c === 'Z') g.closePath();
  }
};
void DUR; void EASE; void clamp;
