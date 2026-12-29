// E2A Padel Studio V2: the clothes. T-shirt and shorts are separate garments (tools/padel/athlete/garment.py) that hang on the athlete's own skeleton;
// on top of the skinning comes the cloth simulation of the play (drape file: a mean and a few dozen shapes, so slow motion stays smooth).
// Kits are data: colours, tonal pattern, badge with the logo of the client (the original file, never redrawn).
import * as THREE from 'three';
import {staticFile} from 'remotion';
import {BODY} from '../../gev2/Athlete';
import {NOISE, patch, rep} from '../../gev2/shader';

type Block = [number, number];
type Meta = {bones: string[]; chest: number[]; /** height of the hem of the shirt in the rest pose */ shirtHem: number; parts: Record<'shirt' | 'shorts', {n: number; pos: Block; tri: Block; joint: Block; weight: Block; edge: Block}>; body: {n: number; cover: Block}};
type Drape = {fps: number; frames: number; rank: number; parts: Record<'shirt' | 'shorts', {n: number; scale: number; mean: Block; shapes: Block; coef: Block}>};
export type WearData = {meta: Meta; bin: ArrayBuffer; drape?: {meta: Drape; bin: ArrayBuffer}};
export type PadelKit = {
  shirt: string; shirt2: string; /** tonal pattern */ tone: string; collar: string; shorts: string; shorts2: string; stripe: string;
  badge?: {w: number; at: [number, number]; plate: string; back?: boolean};
};
const get = async (u: string) => { const r = await fetch(staticFile(u)); return r.ok ? r : undefined; };
export const loadWear = async (pid: string, drape?: string): Promise<WearData> => {
  const [m, b] = await Promise.all([get(`padel/cloth/wear_${pid}.json`), get(`padel/cloth/wear_${pid}.bin`)]);
  if (!m || !b) throw new Error(`padel: clothes of ${pid} are missing (tools/padel/athlete/export_wear.py)`);
  const d: WearData = {meta: await m.json(), bin: await b.arrayBuffer()};
  if (drape) {
    const [dm, db] = await Promise.all([get(`${drape}_${pid}.json`), get(`${drape}_${pid}.bin`)]);
    if (dm && db) d.drape = {meta: await dm.json(), bin: await db.arrayBuffer()};
  }
  return d;
};
const f32 = (b: ArrayBuffer, k: Block) => new Float32Array(b, k[0], k[1]);

/** shared look of knitted sports cloth in this film: soft terminator, fine piqué relief from close, no plastic highlight */
const cloth = (key: string, uni: Record<string, {value: unknown}>, paint: string, decl = '', under?: number) => {
  const m = new THREE.MeshPhysicalMaterial({color: '#ffffff', roughness: 0.92, metalness: 0, sheen: 0.22, sheenRoughness: 0.55, sheenColor: new THREE.Color('#C9D6E4'), specularIntensity: 0.35, side: THREE.DoubleSide});
  m.name = `wear_${key}`;
  return patch(m, `fabric|padel|${key}|${under ?? ''}`, (sh) => {
    Object.assign(sh.uniforms, BODY, uni);
    sh.vertexShader = rep('attribute vec3 aEdge; attribute vec3 aBind; attribute vec3 aBindN; varying vec3 vEdge; varying vec3 vBind; varying vec3 vBindN;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n  vEdge = aEdge; vBind = aBind; vBindN = aBindN;');
    // what lies under another garment is drawn a little deeper along the ray: it can never come through a fold
    if (under !== undefined) sh.vertexShader = rep(sh.vertexShader, '#include <project_vertex>', `#include <project_vertex>\n  gl_Position = projectionMatrix * vec4(mvPosition.xyz * (1.0 + 0.030 * smoothstep(${under.toFixed(4)}, ${(under + 0.03).toFixed(4)}, aBind.y) / max(length(mvPosition.xyz), 0.2)), 1.0);`);
    let f = `varying vec3 vEdge; varying vec3 vBind; varying vec3 vBindN; uniform float uFill; uniform vec3 uBounce;\n${decl}` + NOISE + `
      vec3 wearHeight(vec3 n, vec3 p, float h) { vec3 sx = dFdx(p), sy = dFdy(p), r1 = cross(sy, n), r2 = cross(n, sx); float d = dot(sx, r1); return normalize(abs(d) * n - sign(d) * (dFdx(h) * r1 + dFdy(h) * r2)); }
      float wearBand(float d, float a, float b) { float w = min(fwidth(d), 0.004) + 1e-5; return smoothstep(a - w, a + w, d) * (1.0 - smoothstep(b - w, b + w, d)); }
    ` + sh.fragmentShader;
    f = rep(f, '#include <map_fragment>', `#include <map_fragment>
      float hemH = 0.0, hemD = 0.0;
      ${paint}
      { float ang = atan(vBind.x, vBind.z) * 0.17; vec2 q = vec2(ang, vBind.y) * 620.0; float fw = max(fwidth(q.x), fwidth(q.y)), k = 1.0 - smoothstep(0.22, 0.55, fw);      // piqué, 1.6 mm, gone before it can alias
        q.x += 0.5 * mod(floor(q.y), 2.0); vec2 c = fract(q) - 0.5; float dot_ = 1.0 - smoothstep(0.10, 0.42, length(c)); diffuseColor.rgb *= 1.0 - 0.22 * k * dot_; hemH -= 0.00022 * k * dot_; }
      diffuseColor.rgb *= 0.97 + 0.06 * e2aN3(vBind * 46.0);
      diffuseColor.rgb *= 1.0 - hemD;
      if (!gl_FrontFacing) diffuseColor.rgb *= 0.45;`);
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
/** stitched hem: two seams and a slightly thicker edge, at distance d (m) from the rim */
const HEM = (d: string, w: number) => `{ float d_ = ${d}; float s1 = exp(-pow((d_ - ${w.toFixed(4)}) / 0.0011, 2.0)), s2 = exp(-pow((d_ - ${(w - 0.006).toFixed(4)}) / 0.0011, 2.0)); hemD = max(hemD, 0.20 * max(s1, s2)); hemH += 0.0010 * (1.0 - smoothstep(${w.toFixed(4)}, ${(w + 0.0015).toFixed(4)}, d_)) - 0.0005 * max(s1, s2); }`;

export const shirtMaterial = (k: PadelKit, logo: THREE.Texture, chest: number[]) => {
  const img = logo.image as {width: number; height: number}, b = k.badge, w = b?.w ?? 0.07, h = (w * img.height) / img.width;
  return cloth(`shirt${b ? (b.back ? 2 : 1) : 0}`, {uA: col(k.shirt), uB: col(k.shirt2), uT: col(k.tone), uC: col(k.collar), uLogo: {value: logo}, uPlate: col(b?.plate ?? '#ffffff'),
    uBox: {value: new THREE.Vector4(b?.at[0] ?? 0, chest[2] - (b?.at[1] ?? 0), w, h)}, uNape: {value: chest[2]}}, `
      vec3 base = uA; float x = abs(vBind.x), y = vBind.y, up = vEdge.z;
      { float w1 = fwidth(up) + 1e-5;                                                             // tonal chevrons that rise from the hem and fade on the chest
        float t = (up + x * 0.62) / 0.085, fw = fwidth(t) + 1e-5, c = abs(fract(t) - 0.5) * 2.0, n = floor(t);
        float width = clamp(0.86 - n * 0.15, 0.0, 1.0); float bar = smoothstep(1.0 - width - fw, 1.0 - width + fw, c) * step(0.02, width); base = mix(base, uT, bar * 0.55 * (1.0 - smoothstep(0.10, 0.50, up))); }
      { float side = smoothstep(0.30, 0.18, abs(vBindN.z)) * (1.0 - smoothstep(0.36, 0.40, up)) * step(0.045, vEdge.y); base = mix(base, uB, side * 0.85); }      // side panel
      base = mix(base, uB, wearBand(vEdge.y, 0.0, 0.0165) * 0.9);                                 // cuff of the sleeve
      float col_ = 1.0 - smoothstep(0.0165, 0.0165 + min(fwidth(vEdge.x), 0.004) + 1e-5, vEdge.x); base = mix(base, uC, col_);
      ${HEM('vEdge.z', 0.019)} ${HEM('vEdge.y', 0.0175)} ${HEM('vEdge.x', 0.0165)}
      diffuseColor.rgb = base;
      ${b ? `{ vec2 q = (vec2(vBind.x, vBind.y) - uBox.xy) / uBox.zw; bool front = vBindN.z > 0.0;
        ${b.back ? `if (!front) { q = (vec2(-vBind.x, vBind.y) - vec2(0.0, uNape - 0.085)) / (uBox.zw * 0.86); }` : ''}
        vec2 m = abs(q * uBox.zw) - uBox.zw * 0.5 - 0.0035 + 0.0105; float d = length(max(m, 0.0)) + min(max(m.x, m.y), 0.0) - 0.0105; float a = fwidth(d) + 1e-5;
        if (${b.back ? 'true' : 'front'}) { float on = smoothstep(a, -a, d); vec4 L = texture2D(uLogo, q + 0.5); vec2 in_ = step(abs(q), vec2(0.5)); float la = L.a * in_.x * in_.y;
          diffuseColor.rgb = mix(diffuseColor.rgb, mix(uPlate, L.rgb, la), on); hemH += 0.0005 * on; hemD *= 1.0 - on; } }` : ''}`,
  'uniform vec3 uA, uB, uT, uC, uPlate; uniform sampler2D uLogo; uniform vec4 uBox; uniform float uNape;\n');
};
export const shortsMaterial = (k: PadelKit, shirtHem: number) => cloth('shorts', {uA: col(k.shorts), uB: col(k.shorts2), uS: col(k.stripe)}, `
      vec3 base = uA; float side = smoothstep(0.26, 0.20, abs(vBindN.z)) * step(0.08, abs(vBind.x));
      base = mix(base, uB, smoothstep(0.40, 0.30, abs(vBindN.z)) * step(0.08, abs(vBind.x))); base = mix(base, uS, side * smoothstep(0.004, 0.006, vEdge.y));
      base = mix(base, uB, 0.8 * (1.0 - smoothstep(0.036, 0.038, vEdge.x)));
      ${HEM('vEdge.y', 0.019)} ${HEM('vEdge.x', 0.037)}
      { float q = vEdge.x * 150.0; hemH += 0.0006 * (1.0 - smoothstep(0.034, 0.037, vEdge.x)) * sin(q * 6.2831853); }
      diffuseColor.rgb = base;`, 'uniform vec3 uA, uB, uS;\n', shirtHem);

export class Wear {
  private part: {mesh: THREE.SkinnedMesh; rest: Float32Array; k: 'shirt' | 'shorts'}[] = [];
  constructor(private d: WearData, body: THREE.SkinnedMesh, kit: PadelKit, logo: THREE.Texture) {
    const sk = body.skeleton, at = d.meta.bones.map((n) => sk.bones.findIndex((b) => b.name === n || b.name === THREE.PropertyBinding.sanitizeNodeName(n)));
    if (at.some((i) => i < 0)) throw new Error('padel: a bone of the clothes is missing in the athlete');
    for (const k of ['shirt', 'shorts'] as const) {
      const p = d.meta.parts[k], g = new THREE.BufferGeometry(), J = new Uint16Array(d.bin, ...p.joint), rest = f32(d.bin, p.pos);
      g.setAttribute('position', new THREE.BufferAttribute(rest.slice(), 3));
      g.setAttribute('aBind', new THREE.BufferAttribute(rest, 3));
      g.setAttribute('skinIndex', new THREE.BufferAttribute(J.map((i) => at[i]), 4));
      g.setAttribute('skinWeight', new THREE.BufferAttribute(f32(d.bin, p.weight), 4));
      g.setAttribute('aEdge', new THREE.BufferAttribute(f32(d.bin, p.edge), 3));
      g.setIndex(new THREE.BufferAttribute(new Uint32Array(d.bin, ...p.tri), 1));
      g.computeVertexNormals();
      g.setAttribute('aBindN', g.attributes.normal.clone());
      const m = new THREE.SkinnedMesh(g, k === 'shirt' ? shirtMaterial(kit, logo, d.meta.chest) : shortsMaterial(kit, d.meta.shirtHem));
      m.name = `padel_${k}`;
      m.castShadow = m.receiveShadow = true;
      m.frustumCulled = false;
      m.layers.enable(1);
      body.parent!.add(m);
      m.bind(sk, body.bindMatrix.clone());
      this.part.push({mesh: m, rest, k});
    }
  }
  /** cloth of play second t */
  pose(t: number) {
    const D = this.d.drape;
    if (!D) return;
    const M = D.meta, f = Math.max(0, Math.min(M.frames - 1.001, t * M.fps)), i = Math.floor(f), u = f - i;
    for (const {mesh, rest, k} of this.part) {
      const p = M.parts[k], S = new Int16Array(D.bin, ...p.shapes), C = f32(D.bin, p.coef), mean = f32(D.bin, p.mean), P = mesh.geometry.attributes.position as THREE.BufferAttribute, a = P.array as Float32Array, n3 = p.n * 3;
      const c = new Float32Array(M.rank), at = (j: number, r: number) => C[Math.max(0, Math.min(M.frames - 1, j)) * M.rank + r];
      for (let r = 0; r < M.rank; r++) { const p0 = at(i - 1, r), p1 = at(i, r), p2 = at(i + 1, r), p3 = at(i + 2, r); c[r] = (p1 + 0.5 * u * (p2 - p0 + u * (2 * p0 - 5 * p1 + 4 * p2 - p3 + u * (3 * (p1 - p2) + p3 - p0)))) * p.scale; }
      for (let j = 0; j < n3; j++) a[j] = rest[j] + mean[j];
      for (let r = 0; r < M.rank; r++) { const w = c[r], o = r * n3; if (Math.abs(w) < 1e-12) continue; for (let j = 0; j < n3; j++) a[j] += w * S[o + j]; }
      P.needsUpdate = true;
      mesh.geometry.computeVertexNormals();
    }
  }
}
