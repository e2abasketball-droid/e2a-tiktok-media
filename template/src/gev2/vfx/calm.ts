// E2A Graphics Engine V2, tactical effects: CALM ("Freeze & Explain", spotlight). While one idea is explained everything that does not matter
// steps back: a third darker at the most, same hue, in half a second or slower. One uniform per material, applied at the end of the normal
// shaders: no extra render pass, antialiased like the rest. SKIN, eyes and hair are never touched (V2 turned them grey), of the others only the
// kit steps back. The floor keeps soft pools of light around the players of the idea, and the graphics are added afterwards, so they stand out.
import * as THREE from 'three';
import type {Anim} from '../anim';
import {LATE, patch, rep} from '../shader';
import type {Shader} from '../shader';
import {clamp, groundAt, smooth} from './geom';
import type {Span} from './time';
import {spread} from './time';

/** clip = life in clip seconds (or t0 / t1 in play seconds). players keep their light; at: more floor that keeps it, [x, y], [x, y, r], [x, y, x2, y2] or
 *  [x, y, x2, y2, r]; k = strength 0..1 */
export type CalmItem = {beat?: string; clip?: [number, number]; t0?: number; t1?: number; players?: string[]; at?: number[][]; r?: number; k?: number; in?: number; out?: number};
const N = 8;
export const CALM = {
  world: {value: 0},
  /** how much light and how much colour is taken away at full strength (LIMIT.calm of lines.ts): V2 took 0.6 and 0.55, the hall pumped and the wood turned mauve */
  look: {value: new THREE.Vector2(0.35, 0.1)},
  /** the floor layer is a premultiplied sRGB canvas: decoded, a soft edge of alpha a gives only a^2.2 of the light while it takes 0.7 a of the wood
   *  away, so halos and areas look dirty. Dividing by a^soft gives the light back (1.2 = exactly proportional to alpha) */
  soft: {value: 0.8},
  p: {value: Array.from({length: N}, () => new THREE.Vector4())}, r: {value: Array.from({length: N}, () => new THREE.Vector2(1, 0))},
};
const GLSL = /* glsl */ `
  uniform float uCalm; uniform vec2 uCalmK;
  vec3 e2aCalm(vec3 c, float k) { float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); return mix(c, vec3(l), uCalmK.y * k) * (1.0 - uCalmK.x * k); }
`;
const POOLS = /* glsl */ `
  uniform vec4 uCalmP[${N}]; uniform vec2 uCalmR[${N}];
  float e2aPools(vec2 p) { float s = 0.0;
    for (int i = 0; i < ${N}; i++) if (uCalmR[i].y > 0.001) { vec2 a = uCalmP[i].xy, d = uCalmP[i].zw - a, q = p - a; float l = length(q - d * clamp(dot(q, d) / max(dot(d, d), 1e-6), 0.0, 1.0)); s = max(s, uCalmR[i].y * (1.0 - smoothstep(uCalmR[i].x * 0.4, uCalmR[i].x * 1.45, l))); }
    return s; }
`;
/** halos are strokes on an 8-bit canvas: they come in steps that show as contour lines on the dark key. Where the neighbours differ little take their mean; edges of lines stay sharp */
const SMOOTH = /* glsl */ `{ proj = texture2D(uProj, qp); vec4 e2aB = proj; vec2 e2aT = 2.6 / vec2(textureSize(uProj, 0));
    for (int i = 0; i < 8; i++) { float w = 0.7853982 * float(i); e2aB += texture2D(uProj, qp + vec2(cos(w), sin(w)) * e2aT); }
    e2aB /= 9.0; proj = mix(e2aB, proj, smoothstep(0.04, 0.12, abs(e2aB.a - proj.a))); }`;
/** what belongs to a face or a hand keeps its light and its colour, also on a player who does not matter now */
const BODY = /^(skin|eye|hair|brow|lash|beard|lip|teeth|other\|.*(hair|brow|beard|lash|skin|eye))/i;
LATE.push((m: THREE.Material, key: string, sh: Shader) => {
  if (BODY.test(key)) return;
  sh.uniforms.uCalm = m.userData.calm ?? CALM.world;
  sh.uniforms.uCalmK = CALM.look;
  if (key === 'court') {
    // before the projection layer is added: the graphics keep their light
    Object.assign(sh.uniforms, {uCalmP: CALM.p, uCalmR: CALM.r, uLightSoft: CALM.soft});
    sh.fragmentShader = `uniform float uLightSoft;\n${GLSL}${POOLS}` + rep(rep(sh.fragmentShader, 'proj = texture2D(uProj, qp);', SMOOTH), 'outgoingLight += proj.rgb', '{ float e2aS = e2aPools(P); outgoingLight = e2aCalm(outgoingLight, uCalm * (1.0 - e2aS)) * (1.0 + 0.22 * uCalm * e2aS); }\n  outgoingLight += proj.rgb * smoothstep(0.002, 0.03, proj.a) / max(0.02, pow(max(proj.a, 1e-4), uLightSoft))');
  } else if (sh.fragmentShader.includes('#include <opaque_fragment>')) sh.fragmentShader = GLSL + rep(sh.fragmentShader, '#include <opaque_fragment>', '#include <opaque_fragment>\n  gl_FragColor.rgb = e2aCalm(gl_FragColor.rgb, uCalm);');
});
const each = (o: THREE.Object3D, f: (m: THREE.Material) => void) => o.traverse((q) => { const m = (q as THREE.Mesh).material; if (m) (Array.isArray(m) ? m : [m]).forEach(f); });

export class Calm {
  private own: Record<string, {value: number}> = {};
  /** call before the first frame: the uniform of a material is bound when its shader is compiled */
  constructor(private items: CalmItem[], private anim: Anim, o: {arena: THREE.Object3D; ball: THREE.Object3D; athletes: Record<string, {obj: THREE.Object3D}>}, private ink = 0) {
    CALM.world.value = 0;
    if (!items.length) return;
    each(o.ball, (m) => { m.userData.calm = {value: 0}; });
    for (const [id, a] of Object.entries(o.athletes)) { const u = (this.own[id] = {value: 0}); each(a.obj, (m) => { m.userData.calm = u; }); }
    const seen = new Set<THREE.Material>();
    each(o.arena, (m) => {
      if (seen.has(m)) return;
      seen.add(m);
      const s = m as THREE.ShaderMaterial;
      if (s.isShaderMaterial) {
        s.uniforms.uCalm = CALM.world;
        s.uniforms.uCalmK = CALM.look;
        s.fragmentShader = GLSL + s.fragmentShader.replace(/\}\s*$/, ' gl_FragColor.rgb = e2aCalm(gl_FragColor.rgb, uCalm); }');
        s.needsUpdate = true;
      } else if (m.onBeforeCompile === THREE.Material.prototype.onBeforeCompile) patch(m, `calm|${m.type}`);
    });
  }
  update(t: number, clip: number) {
    const pools: {p: number[]; r: number; k: number}[] = [], own: Record<string, number> = {};
    // strength of every item now. Items that follow each other are one stretch of quiet light: it does not come back between two ideas
    const S: Span[] = this.items.map((it) => (it.clip ? {a: it.clip[0], b: it.clip[1], in: it.in, out: it.out} : {a: it.t0 ?? -1e9, b: it.t1 ?? 1e9, in: it.in, out: it.out, play: true})), E = spread(S, clip, t);
    let w = 0;
    this.items.forEach((it, i) => {
      const k = E[i], e = k * (it.k ?? 1);
      if (e < 0.001) return;
      w += e;
      for (const id of Object.keys(this.own)) if (!it.players?.includes(id)) own[id] = (own[id] ?? 0) + e;
      for (const id of it.players ?? []) { const q = groundAt(this.anim, id, t); pools.push({p: [q[0], q[1], q[0], q[1]], r: it.r ?? 1.25, k}); }
      for (const q of it.at ?? []) pools.push({p: q.length > 3 ? q : [q[0], q[1], q[0], q[1]], r: q.length === 3 ? q[2] : q[4] ?? it.r ?? 1.25, k});
    });
    CALM.world.value = clamp(w);
    // a white floor turns grey and tired long before a wooden one: take less light, more colour (set here: several worlds can live at the same time)
    CALM.look.value.set(this.ink > 0.5 ? 0.24 : 0.35, this.ink > 0.5 ? 0.3 : 0.1);
    for (const [id, u] of Object.entries(this.own)) u.value = clamp(own[id] ?? 0);
    pools.sort((a, b) => b.k - a.k);
    for (let i = 0; i < N; i++) { const q = pools[i]; if (q) { CALM.p.value[i].set(q.p[0], q.p[1], q.p[2], q.p[3]); CALM.r.value[i].set(q.r, q.k); } else CALM.r.value[i].set(1, 0); }
  }
}
