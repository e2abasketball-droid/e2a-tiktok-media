// E2A Graphics Engine V2 / wear: real garments on basketball athletes (tools/gev2/wear): a cotton T-shirt with printed artwork on chest and back, and shorts.
// Opt-in: only specs with `wear` use it, together with the bodies of tools/gev2/wear/build.py. The print is a mask laid out along the surface of the cloth
// (arc length round the trunk), so letters are not stretched at the sides of the chest and move with every fold.
import * as THREE from 'three';
import {staticFile} from 'remotion';
import {BODY} from '../Athlete';
import {LATE, NOISE, patch, rep} from '../shader';

type Block = [number, number];
type Meta = {bones: string[]; chest: number[]; shirtHem: number; parts: Record<'shirt' | 'shorts', {n: number; pos: Block; tri: Block; joint: Block; weight: Block; edge: Block}>; body: {n: number; cover: Block}};
type Drape = {/** play second of its first frame */ from?: number; fps: number; frames: number; rank: number; parts: Record<'shirt' | 'shorts', {n: number; scale: number; mean: Block; shapes: Block; coef: Block}>};
/** artwork: a grey mask (white = ink). w, h = size on the garment, drop = distance from the edge of the collar to the top of the picture (rig units, 2.10 m tall), x = shift of its centre */
export type Print = {src: string; w: number; h: number; drop: number; x?: number; ink?: string};
export type WearKit = {shirt?: string; front?: Print; back?: Print; shorts?: string; stripe?: string};
/** folder = public folder of the wear files; drape = <folder>/<drape>_<player>; kits per team or player */
export type WearSpec = {folder: string; drape?: string; kits: Record<string, WearKit>};
export type WearData = {meta: Meta; bin: ArrayBuffer; drape?: {meta: Drape; bin: ArrayBuffer}; art: Record<string, THREE.Texture>};
const f32 = (b: ArrayBuffer, k: Block) => new Float32Array(b, k[0], k[1]);
const get = async (u: string) => { const r = await fetch(staticFile(u)); if (!r.ok) throw new Error(`gev2 wear: ${u} is missing`); return r; };
const ART = new Map<string, Promise<THREE.Texture>>();
const art = (u: string) => { let p = ART.get(u); if (!p) { p = new THREE.TextureLoader().loadAsync(staticFile(u)).then((t) => { t.anisotropy = 16; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.colorSpace = THREE.NoColorSpace; return t; }); ART.set(u, p); } return p; };
export const kitFor = (s: WearSpec, id: string): WearKit => ({...s.kits[id[0]], ...s.kits[id]});
export const loadWear = async (s: WearSpec, id: string, profile: string): Promise<WearData> => {
  const k = kitFor(s, id), d = s.drape ? `${s.folder}/${s.drape}_${id}` : '';
  const [m, b, dm, db] = await Promise.all([get(`${s.folder}/wear_${profile}.json`).then((r) => r.json()), get(`${s.folder}/wear_${profile}.bin`).then((r) => r.arrayBuffer()), d ? get(`${d}.json`).then((r) => r.json()) : 0, d ? get(`${d}.bin`).then((r) => r.arrayBuffer()) : 0]);
  const a: WearData['art'] = {};
  for (const p of [k.front, k.back]) if (p) a[p.src] = await art(p.src);
  return {meta: m, bin: b, drape: dm ? {meta: dm, bin: db as ArrayBuffer} : undefined, art: a};
};

let hooked = false;
/** skin under the clothes: deep inside it is not drawn, near an opening it lies a little deeper along the ray, so it never comes through a fold */
const hookSkin = () => {
  if (hooked) return;
  hooked = true;
  LATE.push((_m, key, sh) => {
    if (!key.startsWith('skin')) return;
    sh.vertexShader = rep(rep('attribute float aCover; varying float vCover;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n  vCover = aCover;'), '#include <project_vertex>', `#include <project_vertex>
    { float k = smoothstep(0.004, 0.030, aCover); gl_Position = projectionMatrix * vec4(mvPosition.xyz * (1.0 + 0.022 * k / max(length(mvPosition.xyz), 0.2)), 1.0); }`);
    sh.fragmentShader = rep('varying float vCover;\n' + sh.fragmentShader, '#include <map_fragment>', '#include <map_fragment>\n    if (vCover > 0.070) discard;\n    diffuseColor.rgb *= 1.0 - 0.45 * smoothstep(0.0, 0.060, vCover);');
  });
};

/** knitted cotton: matt, a soft fuzz of light at grazing angles that draws the outline of black cloth, single jersey from close */
const cloth = (key: string, uni: Record<string, {value: unknown}>, paint: string, decl: string, under?: number) => {
  const m = new THREE.MeshPhysicalMaterial({color: '#ffffff', roughness: 0.95, metalness: 0, sheen: 0.7, sheenRoughness: 0.42, sheenColor: new THREE.Color('#9FA6B2'), specularIntensity: 0.28, side: THREE.DoubleSide});
  m.name = `wear_${key}`;
  return patch(m, `fabric|wear|${key}|${under ?? ''}`, (sh) => {
    Object.assign(sh.uniforms, BODY, uni);
    sh.vertexShader = rep('attribute vec3 aEdge; attribute vec3 aBind; attribute vec3 aBindN; attribute vec3 aArt; varying vec3 vEdge; varying vec3 vBind; varying vec3 vBindN; varying vec3 vArt;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n  vEdge = aEdge; vBind = aBind; vBindN = aBindN; vArt = aArt;');
    if (under !== undefined) sh.vertexShader = rep(sh.vertexShader, '#include <project_vertex>', `#include <project_vertex>\n  gl_Position = projectionMatrix * vec4(mvPosition.xyz * (1.0 + 0.030 * smoothstep(${under.toFixed(4)}, ${(under + 0.03).toFixed(4)}, aBind.y) / max(length(mvPosition.xyz), 0.2)), 1.0);`);
    let f = `varying vec3 vEdge; varying vec3 vBind; varying vec3 vBindN; varying vec3 vArt; uniform float uFill; uniform vec3 uBounce;\n${decl}` + NOISE + `
      vec3 wearHeight(vec3 n, vec3 p, float h) { vec3 sx = dFdx(p), sy = dFdy(p), r1 = cross(sy, n), r2 = cross(n, sx); float d = dot(sx, r1); return normalize(abs(d) * n - sign(d) * (dFdx(h) * r1 + dFdy(h) * r2)); }
    ` + sh.fragmentShader;
    f = rep(f, '#include <map_fragment>', `#include <map_fragment>
      float hemH = 0.0, hemD = 0.0, ink = 0.0;
      ${paint}
      { vec2 q = vec2(atan(vBind.x, vBind.z) * 0.17, vBind.y) * vec2(560.0, 400.0); float fw = max(fwidth(q.x), fwidth(q.y)), k = 1.0 - smoothstep(0.10, 0.24, fw);      // single jersey: little columns of V, gone before they can alias
        float v = abs(fract(q.x) - 0.5); float st = smoothstep(0.30, 0.0, abs(fract(q.y + v * 1.2) - 0.5)) * smoothstep(0.5, 0.36, v); diffuseColor.rgb *= 1.0 + k * (0.20 * st - 0.06) * (1.0 - 0.75 * ink); hemH += 0.00016 * k * st; }
      diffuseColor.rgb *= 0.95 + 0.10 * e2aN3(vBind * 46.0);
      diffuseColor.rgb *= 1.0 - hemD;
      if (!gl_FrontFacing) diffuseColor.rgb *= 0.55;`);
    f = rep(f, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { float px = length(dFdx(vViewPosition)) + length(dFdy(vViewPosition)); normal = wearHeight(normal, -vViewPosition, hemH * (1.0 - smoothstep(0.0012, 0.0050, px))); }`);
    f = rep(f, '#include <aomap_fragment>', `{ vec3 nW = inverseTransformDirection(normal, viewMatrix); reflectedLight.indirectDiffuse += uBounce * (0.5 - 0.5 * nW.y) * BRDF_Lambert(material.diffuseColor); }
      #include <aomap_fragment>
      reflectedLight.indirectDiffuse *= uFill;`);
    f = rep(f, '#include <lights_physical_pars_fragment>', THREE.ShaderChunk.lights_physical_pars_fragment.replace('reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', `
      reflectedLight.directDiffuse += saturate((dot(geometryNormal, directLight.direction) + 0.14) / 1.14) * directLight.color * BRDF_Lambert(material.diffuseColor);`));
    sh.fragmentShader = f;
  });
};
const col = (h: string) => ({value: new THREE.Color(h)});
const HEM = (d: string, w: number) => `{ float d_ = ${d}; float s1 = exp(-pow((d_ - ${w.toFixed(4)}) / 0.0011, 2.0)), s2 = exp(-pow((d_ - ${(w - 0.006).toFixed(4)}) / 0.0011, 2.0)); hemD = max(hemD, 0.30 * max(s1, s2)); hemH += 0.0012 * (1.0 - smoothstep(${w.toFixed(4)}, ${(w + 0.0015).toFixed(4)}, d_)) - 0.0005 * max(s1, s2); }`;
const NONE = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1);
NONE.needsUpdate = true;
const shirtMaterial = (k: WearKit, a: WearData['art'], collar: [number, number]) => {
  const box = (p: Print | undefined, z: number) => ({value: new THREE.Vector4(p?.x ?? 0, z - (p?.drop ?? 0), p?.w ?? 1, p?.h ?? 1)});
  return cloth('tee', {uA: col(k.shirt ?? '#17181A'), uInk: col(k.front?.ink ?? k.back?.ink ?? '#F4F4F2'), uF: {value: k.front ? a[k.front.src] : NONE}, uB: {value: k.back ? a[k.back.src] : NONE}, uFb: box(k.front, collar[0]), uBb: box(k.back, collar[1])}, `
      diffuseColor.rgb = uA;
      ${HEM('vEdge.z', 0.026)} ${HEM('vEdge.y', 0.024)} ${HEM('vEdge.x', 0.022)}
      { float r = vEdge.x / 0.022; float a = atan(vBind.x, vBind.z + 0.02) * 60.0; if (r < 1.0) hemH += 0.0004 * sin(a * 6.2831853) * (1.0 - smoothstep(0.12, 0.30, fwidth(a))); }                       // ribbed collar
      { bool front = vArt.z > 0.0; vec4 b = front ? uFb : uBb; vec2 q = vec2((front ? vArt.x : -vArt.x) - b.x, vArt.y - b.y) / b.zw + vec2(0.5, 1.0);
        vec2 in_ = step(vec2(0.0), q) * step(q, vec2(1.0)); vec2 gx = dFdx(q), gy = dFdy(q);
        ink = (front ? textureGrad(uF, q, gx, gy).r : textureGrad(uB, q, gx, gy).r) * in_.x * in_.y; if (!gl_FrontFacing) ink = 0.0;
        diffuseColor.rgb = mix(diffuseColor.rgb, uInk, ink); hemH += 0.0003 * ink; }`, 'uniform vec3 uA, uInk; uniform sampler2D uF, uB; uniform vec4 uFb, uBb;\n');
};
const shortsMaterial = (k: WearKit, hem: number) => cloth('shorts', {uA: col(k.shorts ?? '#17181A'), uS: col(k.stripe ?? k.shorts ?? '#17181A')}, `
      { float side = smoothstep(0.24, 0.20, abs(vBindN.z)) * step(0.08, abs(vBind.x)); diffuseColor.rgb = mix(uA, uS, side); }
      ${HEM('vEdge.y', 0.022)} ${HEM('vEdge.x', 0.037)}`, 'uniform vec3 uA, uS;\n', hem);

export class Wear {
  private part: {mesh: THREE.SkinnedMesh; rest: Float32Array; k: 'shirt' | 'shorts'}[] = [];
  constructor(private d: WearData, body: THREE.SkinnedMesh, kit: WearKit) {
    hookSkin();
    const cover = new Float32Array(d.bin, ...d.meta.body.cover);
    if (cover.length !== body.geometry.attributes.position.count) throw new Error('gev2 wear: the clothes were made for another body (GEV2_ATHLETES)');
    body.geometry.setAttribute('aCover', new THREE.BufferAttribute(cover, 1));
    const dm = new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking});       // skin under the clothes throws no shadow on them
    dm.onBeforeCompile = (sh) => { sh.vertexShader = rep('attribute float aCover; varying float vCover;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n  vCover = aCover;'); sh.fragmentShader = rep('varying float vCover;\n' + sh.fragmentShader, '#include <map_fragment>', '#include <map_fragment>\n  if (vCover > 0.004) discard;'); };
    body.customDepthMaterial = dm;
    const sk = body.skeleton, at = d.meta.bones.map((n) => sk.bones.findIndex((b) => b.name === n || b.name === THREE.PropertyBinding.sanitizeNodeName(n)));
    if (at.some((i) => i < 0)) throw new Error('gev2 wear: a bone of the clothes is missing in the athlete');
    for (const k of ['shirt', 'shorts'] as const) {
      const p = d.meta.parts[k], g = new THREE.BufferGeometry(), J = new Uint16Array(d.bin, ...p.joint), rest = f32(d.bin, p.pos), edge = f32(d.bin, p.edge);
      g.setAttribute('position', new THREE.BufferAttribute(rest.slice(), 3));
      g.setAttribute('aBind', new THREE.BufferAttribute(rest, 3));
      g.setAttribute('skinIndex', new THREE.BufferAttribute(J.map((i) => at[i]), 4));
      g.setAttribute('skinWeight', new THREE.BufferAttribute(f32(d.bin, p.weight), 4));
      g.setAttribute('aEdge', new THREE.BufferAttribute(edge, 3));
      g.setIndex(new THREE.BufferAttribute(new Uint32Array(d.bin, ...p.tri), 1));
      g.computeVertexNormals();
      g.setAttribute('aBindN', g.attributes.normal.clone());
      const a = this.layout(rest, edge, d.meta.chest);
      g.setAttribute('aArt', new THREE.BufferAttribute(a.art, 3));
      const m = new THREE.SkinnedMesh(g, k === 'shirt' ? shirtMaterial(kit, d.art, a.collar) : shortsMaterial(kit, d.meta.shirtHem));
      m.name = `wear_${k}`;
      m.castShadow = m.receiveShadow = true;
      m.frustumCulled = false;
      m.layers.enable(1);
      body.parent!.add(m);
      m.bind(sk, body.bindMatrix.clone());
      this.part.push({mesh: m, rest, k});
    }
  }
  /** where a point lies on the flat garment: arc length from the middle (chest slice), height, front (+1) or back (-1) */
  private layout(P: Float32Array, E: Float32Array, chest: number[]) {
    const n = P.length / 3, y0 = chest[2] - 0.15, art = new Float32Array(P.length), collar: [number, number] = [9, -9], mid = -chest[1] + 0.02;
    const line = (s: number) => { const b = Array.from({length: 26}, () => [0, 0]); for (let i = 0; i < n; i++) { const x = Math.abs(P[i * 3]), z = P[i * 3 + 2] - mid; if (Math.abs(P[i * 3 + 1] - y0) < 0.04 && x < 0.24 && z * s > 0 && E[i * 3 + 1] > 0.2) { const c = b[Math.round(x * 100)]; c[0] += z; c[1]++; } }
      const z: number[] = []; b.forEach((c, i) => z.push(c[1] ? c[0] / c[1] : z[i - 1] ?? 0)); const L = [0]; for (let i = 1; i < z.length; i++) L.push(L[i - 1] + Math.min(0.02, Math.hypot(0.01, z[i] - z[i - 1]))); return (x: number) => { const f = Math.min(24.99, x * 100), i = Math.floor(f); return L[i] + (L[i + 1] - L[i]) * (f - i) + Math.max(0, x - 0.25); }; };
    const F = line(1), B = line(-1);
    for (let i = 0; i < n; i++) {
      const x = P[i * 3], y = P[i * 3 + 1], front = P[i * 3 + 2] > mid;
      art.set([Math.sign(x) * (front ? F : B)(Math.abs(x)), y, Math.max(-1, Math.min(1, (P[i * 3 + 2] - mid) / 0.02))], i * 3);
      if (E[i * 3] < 0.003 && Math.abs(x) < 0.02) { if (front) collar[0] = Math.min(collar[0], y); else collar[1] = Math.max(collar[1], y); }
    }
    return {art, collar};
  }
  /** cloth of play second t */
  pose(t: number) {
    const D = this.d.drape;
    if (!D) return;
    const M = D.meta, f = Math.max(0, Math.min(M.frames - 1.001, (t - (M.from ?? 0)) * M.fps)), i = Math.floor(f), u = f - i;
    for (const {mesh, rest, k} of this.part) {
      const p = M.parts[k], S = new Int16Array(D.bin, ...p.shapes), C = f32(D.bin, p.coef), mean = f32(D.bin, p.mean), P = mesh.geometry.attributes.position as THREE.BufferAttribute, a = P.array as Float32Array, n3 = p.n * 3;
      const at = (j: number, r: number) => C[Math.max(0, Math.min(M.frames - 1, j)) * M.rank + r];
      for (let j = 0; j < n3; j++) a[j] = rest[j] + mean[j];
      for (let r = 0; r < M.rank; r++) {
        const p0 = at(i - 1, r), p1 = at(i, r), p2 = at(i + 1, r), p3 = at(i + 2, r), w = (p1 + 0.5 * u * (p2 - p0 + u * (2 * p0 - 5 * p1 + 4 * p2 - p3 + u * (3 * (p1 - p2) + p3 - p0)))) * p.scale, o = r * n3;
        if (Math.abs(w) > 1e-12) for (let j = 0; j < n3; j++) a[j] += w * S[o + j];
      }
      P.needsUpdate = true;
      mesh.geometry.computeVertexNormals();
    }
  }
}
