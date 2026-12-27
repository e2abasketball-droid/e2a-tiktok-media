// E2A Graphics Engine V2: athlete = skinned GLB + materials + kit, posed from the baked animation (anim.ts). One instance per
// player. The mesh is swappable by data (MODELS or spec.athletes): material names are the API (docs/graphics-engine-v2/CONTRACTS.md).
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/examples/jsm/utils/SkeletonUtils.js';
import {staticFile} from 'remotion';
import type {Pose2, RigDesc} from './anim';
import {P3, RIGS} from './anim';
import type {Kit} from './kits';
import type {Character, Finish} from './cast';
import {beardOf, noseOf, castTexture, cutOf, extrasOf, hairOf, irisOf, lookMorphs, ownFace, ownHair, toneOf} from './cast';
import {eyeMaterial, eyeU, lookAt, growMouth, NOSE_VERT} from './face';
import type {Nose} from './face';
import type {EyeU, FaceNow} from './face';
import {growHair} from './hair';
import {HAIRS, jerseyTexture, shortsTexture, SKINS} from './kits';
import {armChain, armOffsets} from './hands';
import {NOISE, patch, rep} from './shader';
import type {Shader} from './shader';
import {CREASE_DECL, CREASE_FRAG, GROIN, setTubes, tubeKit, TRUNK_DECL, TUBE_DECL, TUBE_VERT, tubeAttr, tubeDepth, tubeU} from './cloth';
import type {TubeU} from './cloth';
import {armUp, WRINKLE_DECL, WRINKLE_LEGS, WRINKLE_TRUNK} from './wrinkles';
import {DEEP, LIGHT, MUSCLE_PARS, NO_SPECKS, SKIN_BLOOD, SKIN_DRY, SKIN_FILL, SKIN_ZONES, SKIN_PAINT, SKIN_LIMIT, SKIN, SKIN_DIFFUSE, SKIN_PARS, SKIN_RELIEF, skinLook} from './skin';
import type {SkinLook} from './skin';

/** glb / rig: path under public/ or a URL; bias: view-space depth bias for meshes whose skin pokes through the cloth (v32) */
export type AthleteModel = {glb: string; rig?: string; bias?: boolean; frontU?: number; /** a4: the mesh brings its own maps (normal, occlusion, painted skins) */ kind?: 'v32' | 'a4'; /** optional accessories and other hair on the same skeleton */ extras?: string};
export const MODELS: Record<string, AthleteModel> = {
  'e2a-off-v32': {glb: 'players3d/e2a_player_off_v32_straps.glb', bias: true},
  'e2a-def-v32': {glb: 'players3d/e2a_player_def_v32_straps.glb', bias: true},
};
export type AthleteLook = {kit: Kit; num: string; skin: number | string; hair: number | string; character?: Character};

const urlOf = (s: string) => (s.startsWith('http') ? s : staticFile(s));
const glbCache = new Map<string, Promise<THREE.Group>>();
export const loadGlb = (src: string) => {
  let p = glbCache.get(src);
  if (!p) {
    p = new GLTFLoader().loadAsync(urlOf(src)).then((r) => r.scene as unknown as THREE.Group);
    glbCache.set(src, p);
  }
  return p;
};
const rigCache = new Map<string, Promise<RigDesc>>();
export const loadRig = (name: string, src?: string): Promise<RigDesc> => {
  if (!src && RIGS[name]) return Promise.resolve(RIGS[name]);
  const k = src ?? name;
  let p = rigCache.get(k);
  if (!p) {
    p = fetch(urlOf(k)).then((r) => { if (!r.ok) throw new Error(`gev2: rig ${k} -> HTTP ${r.status}`); return r.json(); });
    rigCache.set(k, p);
  }
  return p;
};

// ---------------------------------------------------------------- materials
type ClothU = {uSway: {value: THREE.Vector3}; uTwist: {value: number}; uFlutter: {value: number}; uPhase: {value: number}; uPelvis: {value: THREE.Vector3}; uMaxDisp: {value: number}};
const clothU = (): ClothU => ({uSway: {value: new THREE.Vector3()}, uTwist: {value: 0}, uFlutter: {value: 0}, uPhase: {value: 0}, uPelvis: {value: new THREE.Vector3()}, uMaxDisp: {value: 0.06}});

const CLOTH_VERT = (panel: number) => /* glsl */ `
  { float hem = _e2a_hem;
    if (hem > 0.0) {
      vec3 n = normalize(objectNormal);
      vec2 r = transformed.xz - uPelvis.xz;
      float a = uTwist * hem; float ca = cos(a); float sa = sin(a);
      vec2 rr = vec2(r.x * ca + r.y * sa, -r.x * sa + r.y * ca);
      vec3 d = vec3(rr.x - r.x, 0.0, rr.y - r.y) + uSway * hem;
      { vec2 s2 = uSway.xz; float sl = length(s2); float rl = length(r);
        if (sl > 1e-5 && rl > 1e-5) d.xz += s2 * hem * ${panel.toFixed(3)} * dot(r / rl, s2 / sl) * min(1.0, sl / 0.03); }
      float ang = atan(-r.y, r.x);
      d += n * (uFlutter * hem * sin(6.0 * ang + 6.2831853 * uPhase));
      { float dl = length(d); float lim = uMaxDisp * hem; if (dl > lim && dl > 1e-6) d *= lim / dl; }
      vec2 nh = n.xz; float nl = length(nh);
      if (nl > 1e-5) { nh /= nl; float inward = -dot(d.xz, nh); float lim = 0.85 * _e2a_ease; if (inward > lim) d.xz += nh * (inward - lim); }
      transformed += d;
    } }`;
const BIAS_VERT = (bias: number, strap: number) => /* glsl */ `
  { vec4 mvB = mvPosition; mvB.z += ${bias.toFixed(4)}${strap ? ` + ${strap.toFixed(4)} * e2aStrap` : ''};
    vec4 pB = projectionMatrix * mvB; gl_Position.z = pB.z / pB.w * gl_Position.w; }`;

/** light that comes back from the lit floor (the strongest fill in a real arena), then the character light; softer baked occlusion */
const fill = (f: string) => rep(rep(f, '#include <aomap_fragment>', `{ vec3 nW = inverseTransformDirection(normal, viewMatrix); reflectedLight.indirectDiffuse += uBounce * (0.5 - 0.5 * nW.y) * BRDF_Lambert(material.diffuseColor); }
  #include <aomap_fragment>
  reflectedLight.indirectDiffuse *= uFill;`), '#include <color_fragment>', `
  #if defined( USE_COLOR_ALPHA )
    diffuseColor.rgb *= mix(vec3(1.0), vColor.rgb, 0.6);
  #elif defined( USE_COLOR )
    diffuseColor.rgb *= mix(vec3(1.0), vColor, 0.6);
  #endif`);
/** GLSL: tilt `normal` by a height field h in metres (screen derivatives); only where a millimetre is worth a pixel */
const HEIGHT = /* glsl */ `
  vec3 e2aHeight(vec3 n, vec3 p, float h) { vec3 sx = dFdx(p), sy = dFdy(p), r1 = cross(sy, n), r2 = cross(n, sx); float d = dot(sx, r1); return normalize(abs(d) * n - sign(d) * (dFdx(h) * r1 + dFdy(h) * r2)); }
`;
type VertOpts = {cloth?: ClothU; /** the mesh has aTube: legs of the shorts, trunk of the jersey */ tube?: TubeU; trunk?: boolean; panel?: number; bias?: number; strap?: number};
/** bind-space position for procedural detail that is glued to the body + cloth motion + depth bias */
const vert = (sh: Shader, o: VertOpts) => {
  let v = 'varying vec3 vBind;\n' + sh.vertexShader;
  if (o.cloth) {
    Object.assign(sh.uniforms, o.cloth);
    v = 'uniform vec3 uSway; uniform float uTwist; uniform float uFlutter; uniform float uPhase; uniform vec3 uPelvis; uniform float uMaxDisp;\nattribute float _e2a_hem; attribute float _e2a_ease;\n' + v;
  }
  if (o.tube) { Object.assign(sh.uniforms, o.tube); v = (o.trunk ? TRUNK_DECL : TUBE_DECL) + v; }
  if (o.strap) v = 'attribute float e2aStrap;\n' + v;
  v = rep(v, '#include <begin_vertex>', '#include <begin_vertex>\n  vBind = position;');
  if (o.cloth) v = rep(v, '#include <skinning_vertex>', `#include <skinning_vertex>${o.tube ? `\n  if (uDrapeOn < 0.5)${CLOTH_VERT(o.panel ?? 0)}${TUBE_VERT(true, o.trunk)}` : CLOTH_VERT(o.panel ?? 0)}`);
  if (o.bias) v = rep(v, '#include <project_vertex>', `#include <project_vertex>${BIAS_VERT(o.bias, o.strap ?? 0)}`);
  sh.vertexShader = v;
};
/** character light: ambient multiplier for bodies only (light preset `body`), so players read on dark floors without lifting the floor */
export const BODY = {uFill: {value: 1}, uBounce: {value: new THREE.Color(0, 0, 0)}};
const RIM = /* glsl */ `
  { float e2aF = pow(1.0 - saturate(dot(normal, normalize(vViewPosition))), 3.2);
    outgoingLight += uRimK * e2aF * (reflectedLight.indirectDiffuse * 2.2 + reflectedLight.directDiffuse * 0.6); }
  #include <opaque_fragment>`;

/** take over the maps an athlete mesh brings (tangent-space normal, occlusion, roughness) */
const own = (m: THREE.MeshPhysicalMaterial, src: THREE.MeshPhysicalMaterial) => {
  m.normalMap = src.normalMap;
  m.normalScale.copy(src.normalScale);
  m.aoMap = src.aoMap;
  m.aoMapIntensity = src.aoMapIntensity;
  m.roughnessMap = src.roughnessMap;
  m.vertexColors = src.vertexColors;
};

/** the three finishes of the A4 athletes (character.finish; compared in docs/graphics-engine-v2/ATHLETES_V2.md). skin: skin.ts; cloth: folds, sheen, knit; hair and shoes */
type FinishLook = {skin: SkinLook; cloth: {normal: number; sheen: number; rough: number; knit: number}; hair: {normal: number; rough: number}; shoe: {rough: number; coat: number}};
export const FINISH: Record<Finish, FinishLook> = {
  stylised: {skin: SKIN.stylised, cloth: {normal: 0.75, sheen: 0.16, rough: 1, knit: 0}, hair: {normal: 0.5, rough: 0.92}, shoe: {rough: 0.6, coat: 0}},
  semi: {skin: SKIN.semi, cloth: {normal: 1, sheen: 0.18, rough: 1.04, knit: 0.55}, hair: {normal: 1, rough: 0.82}, shoe: {rough: 0.46, coat: 0.3}},
  realistic: {skin: SKIN.realistic, cloth: {normal: 1.25, sheen: 0.24, rough: 1, knit: 1}, hair: {normal: 1.3, rough: 0.74}, shoe: {rough: 0.38, coat: 0.45}},
};
export const DEFAULT_FINISH: Finish = 'semi';
const f2 = (x: number) => x.toFixed(3);

/** skin: soft terminator (cheap subsurface look), fine relief from close, damp patches, tone variation glued to the body (skin.ts); look = changes of one character */
export const skinMaterial = (hex: string, o: VertOpts = {}, map?: THREE.Texture | null, src?: THREE.MeshPhysicalMaterial, finish: Finish = DEFAULT_FINISH, look?: Partial<SkinLook>, tone = 1, nose?: Nose, load?: {value: THREE.Vector4}, dress?: Dress) => {
  const m = new THREE.MeshPhysicalMaterial({color: map ? new THREE.Color('#ffffff') : new THREE.Color(hex), roughness: 0.52, metalness: 0, clearcoat: 0.22, clearcoatRoughness: 0.36, map: map ?? null});
  m.envMapIntensity = 1;
  const F = skinLook(finish, look);
  if (src) { own(m, src); m.normalScale.multiplyScalar(F.normal); m.roughness = F.rough; m.specularIntensity = F.spec; m.clearcoat = F.coat; m.clearcoatRoughness = 0.45; }
  const k = src ? 0.62 : 1, L: SkinLook = src ? F : {...F, pores: 0, bleed: 0, through: 0, limit: 0, fold: 0, muscle: 0};      // the old player (v32) keeps its skin
  return patch(m, `skin|${o.bias ?? 0}|${map ? 1 : 0}|${src ? finish + (look ? JSON.stringify(look) : '') : 0}${src && nose ? '|nose' : ''}${dress ? '|dress' : ''}`, (sh) => {
    vert(sh, o);
    if (dress) { sh.uniforms.uTee = {value: new THREE.Color(dress.tee ?? '#000000')}; sh.uniforms.uLegsC = {value: new THREE.Color(dress.trousers ?? '#000000')};
      sh.vertexShader = rep('attribute vec3 aDress; varying vec2 vDress;\n' + sh.vertexShader, '#include <morphtarget_vertex>', `#include <morphtarget_vertex>${DRESS_VERT}`); }
    if (src && nose) { sh.uniforms.uNose = {value: new THREE.Vector3(...nose)}; sh.vertexShader = rep('uniform vec3 uNose;\n' + sh.vertexShader, '#include <morphtarget_vertex>', '#include <morphtarget_vertex>' + NOSE_VERT); }
    Object.assign(sh.uniforms, BODY);
    let f = 'varying vec3 vBind;\nuniform float uRimK; uniform float uDeep; uniform float uLight; uniform float uFill; uniform vec3 uBounce;\n' + NOISE + SKIN_PARS + MUSCLE_PARS(L) + fill(sh.fragmentShader);
    sh.uniforms.uLoad = load ?? {value: new THREE.Vector4()};      // V3 muscle relief: knee and elbow bend of this frame (pose())
    sh.uniforms.uRimK = {value: src ? F.rim : 0.55};
    sh.uniforms.uDeep = {value: DEEP[tone] ?? 0}; sh.uniforms.uLight = {value: LIGHT[tone] ?? 0};
    if (src) { for (const x of NO_SPECKS) f = rep(f, ...x); f = rep(f, 'reflectedLight.indirectDiffuse *= uFill;', SKIN_FILL(L)); }
    f = rep(f, '#include <map_fragment>', `#include <map_fragment>
      { float n1 = e2aN3(vBind * 9.0); float n2 = e2aN3(vBind * 42.0);
        diffuseColor.rgb *= mix(1.0, 0.90 + 0.16 * n1 + 0.05 * n2, ${k.toFixed(2)});
        diffuseColor.rgb *= mix(vec3(1.0), vec3(1.10, 0.95, 0.90), smoothstep(0.45, 0.8, n1) * ${(0.6 * k).toFixed(2)});${src ? '\n        float n3 = (e2aN3(vBind * 140.0) - 0.5) * (1.0 - smoothstep(0.30, 0.62, length(fwidth(vBind)) * 140.0)); diffuseColor.rgb *= 1.0 + 0.13 * n3 * vec3(0.55, 1.0, 1.15);      // blood under the skin: 7 mm patches, a little redder or paler\n        diffuseColor.rgb *= 0.56 + 0.44 * smoothstep(0.286, 0.306, vBind.y);   // the sock lies on the calf\n        if (vBind.y < 1.1 && abs(vBind.x) < 0.32) diffuseColor.rgb *= 1.0 - 0.52 * smoothstep(0.655, 0.715, vBind.y);   // the thigh goes into the shade of the shorts\n     ' : ''} }
      ${src ? `float e2aL = dot(diffuseColor.rgb, vec3(0.30, 0.59, 0.11)); float e2aHair = 1.0 - smoothstep(0.006, 0.016, e2aL);   // painted hair is matte
      ${SKIN_PAINT(F)}${SKIN_ZONES(F)}
      ${SKIN_BLOOD(F)}
      ${F.detail < 0.8 ? `{ vec3 flat_ = textureLod(map, vMapUv, 6.0).rgb; diffuseColor.rgb = mix(mix(flat_, diffuseColor.rgb, ${f2(F.detail)}), diffuseColor.rgb, e2aHair); }` : ''}` : 'const float e2aHair = 0.0;'}`);
    if (dress) f = 'varying vec2 vDress; uniform vec3 uTee, uLegsC;\n' + rep(f, '#include <alphamap_fragment>', `#include <alphamap_fragment>${DRESS_FRAG}`);
    f = rep(f, '#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n  #ifdef USE_CLEARCOAT\n    material.clearcoat *= 1.0 - e2aHair;\n  #endif');
    f = rep(f, '#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
      ${src ? `{ float a_ = e2aN3(vBind * 13.0);                          // broken highlight: damp patches, never one even glossy film
        roughnessFactor *= 0.94 + 0.12 * a_ - ${f2(F.sweat)} * smoothstep(0.58, 0.88, a_)${F.zones > 0 ? ' * (0.35 + 0.65 * e2aWet)' : ''}; }
      ${SKIN_DRY(F)}
      roughnessFactor = clamp(roughnessFactor, 0.30, 1.0);` : 'roughnessFactor *= 0.86 + 0.28 * e2aN3(vBind * 26.0);'} roughnessFactor = mix(roughnessFactor, 0.95, e2aHair);`);
    f = rep(f, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>${SKIN_RELIEF(L)}`);
    f = rep(f, '#include <lights_physical_pars_fragment>', THREE.ShaderChunk.lights_physical_pars_fragment.replace('reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', SKIN_DIFFUSE(L, !!src)));
    f = rep(f, '#include <opaque_fragment>', RIM.replace('#include <opaque_fragment>', SKIN_LIMIT(L) + '#include <opaque_fragment>'));
    sh.fragmentShader = f;
  });
};

/** practice wear painted on the body mesh. aDress = [metres to the edge of the T-shirt (> 0 = cloth), metres to the lower edge of the trousers, how far the cloth is lifted off the skin].
 *  bones = name -> bind position (three.js space of the geometry); part = what the strongest bone of a vertex belongs to */
const DRESS_VERT = '\n  vDress = aDress.xy; transformed += normalize(objectNormal) * aDress.z * smoothstep(-0.002, 0.010, max(aDress.x, aDress.y));';
const DRESS_FRAG = /* glsl */ `
  { float e = max(vDress.x, vDress.y), a = fwidth(e) + 1e-5, k = smoothstep(-a, a, e); vec3 c = vDress.x > vDress.y ? uTee : uLegsC;
    float px = length(dFdx(vViewPosition)) + length(dFdy(vViewPosition)), n = e2aN3(vBind * vec3(34.0, 11.0, 34.0));
    c *= (0.90 + 0.18 * n) * (1.0 - 0.30 * exp(-pow((e - 0.016) / 0.0016, 2.0)) * (1.0 - smoothstep(0.002, 0.006, px)));       // soft folds, stitched hem
    diffuseColor.rgb = mix(diffuseColor.rgb, c, k); e2aHair = max(e2aHair, k); }`;
export type Dress = {tee?: string; len: number; trousers?: string};
const dressAttr = (g: THREE.BufferGeometry, sk: THREE.Skeleton, bindM: THREE.Matrix4, name: (b: THREE.Bone) => string, d: Dress) => {
  const key = `e2aDress${d.tee ? d.len : 0}${d.trousers ? 'L' : ''}`, had = g.userData[key] as THREE.BufferAttribute | undefined;
  if (had) return had;
  const inv = bindM.clone().invert(), at = new Map<string, THREE.Vector3>(), names = sk.bones.map(name), of = sk.bones.map((_, i) => new THREE.Vector3().setFromMatrixPosition(sk.boneInverses[i].clone().invert()).applyMatrix4(inv));
  names.forEach((n, i) => at.set(n, of[i]));
  const need = (n: string) => { const v = at.get(n); if (!v) throw new Error(`gev2: practice wear needs the bone ${n}`); return v; };
  const ARM = /^(upperarm|forearm|hand|thumb|index|middle|ring|pinky|finger|f_|palm)/, LEG = /^(thigh|shin|foot|toe)/;
  const P = g.attributes.position, I = g.attributes.skinIndex, Q = g.attributes.skinWeight, out = new Float32Array(P.count * 3), v = new THREE.Vector3(), q = new THREE.Vector3(), nk = need('neck');
  const arm = {L: [need('upperarm.L'), need('forearm.L')], R: [need('upperarm.R'), need('forearm.R')]};
  for (let i = 0; i < P.count; i++) {
    let wa = 0, wl = 0;
    for (let j = 0; j < 4; j++) { const n = names[I.getComponent(i, j)], w = Q.getComponent(i, j); if (ARM.test(n)) wa += w; else if (LEG.test(n)) wl += w; }
    v.fromBufferAttribute(P, i);
    const [S, E] = Math.abs(v.x - arm.L[0].x) < Math.abs(v.x - arm.R[0].x) ? arm.L : arm.R, L = E.distanceTo(S), t = q.copy(v).sub(S).dot(E.clone().sub(S)) / (L * L);
    const collar = nk.y + 0.030 - 0.42 * (v.z - nk.z) - v.y;                      // a round neck: higher at the back than at the throat
    let tee = wl > 0.5 ? -1 : wa > 0.35 ? (d.len - t) * L : 0.12;
    tee = Math.min(tee, collar);
    out[3 * i] = d.tee ? tee : -1;
    out[3 * i + 1] = d.trousers && wl > 0.3 ? v.y - 0.115 : -1;
    out[3 * i + 2] = wl > 0.3 ? 0.013 : 0.011 * Math.min(1, wa * 2);
  }
  return (g.userData[key] = new THREE.BufferAttribute(out, 3));
};

let relief: Record<string, THREE.Texture> = {};
export const loadRelief = async () => {
  if (relief.jersey) return relief;
  const L = new THREE.TextureLoader();
  const [jersey, shorts] = await Promise.all(['gev2/athletes/jersey-relief.jpg', 'gev2/athletes/shorts-relief.jpg'].map((s) => L.loadAsync(staticFile(s))));
  for (const t of [jersey, shorts]) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.flipY = false;
    t.anisotropy = 4;
  }
  relief = {jersey, shorts};
  return relief;
};

/** knitted sports fabric: fold relief (normal + cavity), hexagonal mesh that fades out before it can alias, sheen, dark inside */
export const fabricMaterial = (o: {map?: THREE.Texture | null; color?: string; relief?: THREE.Texture; folds?: number; mesh?: number; double?: boolean; src?: THREE.MeshPhysicalMaterial; /** a4: cells of the knit round and along the garment */ knit?: [number, number]; finish?: Finish; /** a4: the sock (folds over the shoe, ribbed cuff), a sleeve (v of its uv = distance to the edge / 5 cm: hem and stitches) or the elastic of the shorts (gathers and four rows of stitches) */ piece?: 'sock' | 'sleeve' | 'waist'; /** a4 shorts: it gets dark up the leg */ leg?: boolean; /** strength of the pose folds (wrinkles.ts), from the kit */ wrinkle?: number; /** 0..1: dry cloth, less light on the edge and in the folds (kit.matte) */ matte?: number} & VertOpts) => {
  const m = new THREE.MeshPhysicalMaterial({color: new THREE.Color(o.color ?? '#ffffff'), map: o.map ?? null, roughness: 0.86, metalness: 0, sheen: 0.55, sheenRoughness: 0.5, sheenColor: new THREE.Color('#BFC9DD'), side: o.double ? THREE.DoubleSide : THREE.FrontSide});
  const F = FINISH[o.finish ?? DEFAULT_FINISH].cloth, knit = o.src && o.knit && F.knit > 0 ? F.knit : 0;
  if (o.src) { own(m, o.src); m.normalScale.multiplyScalar(F.normal); m.roughness = o.src.roughnessMap ? F.rough : 0.86; m.sheen = F.sheen; m.specularIntensity = 0.45; m.aoMapIntensity *= 0.45; }     // full occlusion in every fold reads as dirt on a white kit; a strong highlight as satin
  if (o.matte) { m.sheen *= 1 - 0.6 * o.matte; m.sheenRoughness += 0.4 * o.matte; m.specularIntensity *= 1 - 0.7 * o.matte; }
  const uvOn = !!o.map;
  return patch(m, `fabric|${uvOn ? 1 : 0}|${o.relief ? 1 : 0}|${o.bias ?? 0}|${o.strap ?? 0}|${o.panel ?? 0}|${o.cloth ? 1 : 0}|${o.mesh ?? 0}|${o.src ? 1 : 0}|${knit ? `${knit}x${o.knit}` : 0}|${o.double ? 1 : 0}|${o.piece ?? ''}|${o.leg ? 1 : 0}|${o.tube ? (o.trunk ? 2 : 1) : 0}${o.wrinkle ? `|w${o.wrinkle}` : ''}`, (sh) => {
    vert(sh, o);
    sh.uniforms.uRelief = {value: o.relief ?? null};
    sh.uniforms.uFolds = {value: o.folds ?? 1};
    sh.uniforms.uRimK = {value: o.src ? 0.32 : 0.7};
    Object.assign(sh.uniforms, BODY);
    let f = 'varying vec3 vBind;\nuniform sampler2D uRelief; uniform float uFolds; uniform float uRimK; uniform float uFill; uniform vec3 uBounce;\n' + NOISE + `
      float e2aHex(vec2 p) { p.x *= 1.1547; p.y += mod(floor(p.x), 2.0) * 0.5; p = abs(fract(p) - 0.5); return abs(max(p.x * 1.5 + p.y, p.y * 2.0) - 1.0); }
    ` + (o.piece || o.leg || o.wrinkle ? HEIGHT : '') + (o.leg && o.tube ? 'uniform vec2 uFlex;\n' : '') + (o.tube && o.wrinkle ? WRINKLE_DECL : '') + fill(sh.fragmentShader);
    if (o.leg && o.tube) f = rep(f, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>${GROIN}`);
    if (o.tube && o.wrinkle && uvOn) f = rep(f, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>${o.trunk ? WRINKLE_TRUNK(o.wrinkle) : WRINKLE_LEGS(o.wrinkle)}`);
    if (o.tube) f = CREASE_DECL + rep(f, '#include <alphamap_fragment>', `#include <alphamap_fragment>${CREASE_FRAG}`);      // V3 cloth.ts: shade in the pose folds
    if (uvOn && o.relief) {
      f = rep(f, '#include <map_fragment>', `#include <map_fragment>
      vec4 e2aR = texture2D(uRelief, vMapUv);
      diffuseColor.rgb *= mix(1.0, e2aR.b, min(0.4, 0.24 * uFolds));
      ${o.mesh ? `{ vec2 q = vMapUv * vec2(${(o.mesh * 1.7).toFixed(1)}, ${o.mesh.toFixed(1)}); float fw = max(fwidth(q.x), fwidth(q.y)); float k = 1.0 - smoothstep(0.18, 0.55, fw);
        if (k > 0.0) diffuseColor.rgb *= 1.0 - 0.34 * k * (1.0 - smoothstep(0.0, 0.34, e2aHex(q))); }` : ''}`);
      f = rep(f, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { vec2 s = (e2aR.rg * 2.0 - 1.0) * uFolds;
        vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec2 st0 = dFdx(vMapUv), st1 = dFdy(vMapUv);
        vec3 q1p = cross(q1, normal), q0p = cross(normal, q0);
        vec3 T = q1p * st0.x + q0p * st1.x, B = q1p * st0.y + q0p * st1.y;
        float det = max(dot(T, T), dot(B, B));
        if (det > 0.0) normal = normalize(normal + (T * s.x + B * s.y) * inversesqrt(det) * faceDirection); }`);
    } else {
      f = rep(f, '#include <map_fragment>', `#include <map_fragment>
      diffuseColor.rgb *= ${o.src ? '0.985 + 0.03' : '0.92 + 0.12'} * e2aN3(vBind * 60.0);
      ${knit && uvOn ? `{ vec2 q = vMapUv * vec2(${o.knit![0].toFixed(1)}, ${o.knit![1].toFixed(1)}); float fw = max(fwidth(q.x), fwidth(q.y)), k = 1.0 - smoothstep(0.20, 0.46, fw);   // gone before a cell is 2 pixels: no moire
        if (k > 0.0) { q.x += 0.5 * mod(floor(q.y), 2.0); vec2 c = fract(q) - 0.5; diffuseColor.rgb *= 1.0 - ${f2(0.5 * knit)} * k * (1.0 - smoothstep(0.06, 0.34, length(c * vec2(1.0, 0.8)))); } }` : ''}`);
    }
    // a sock hangs in two or three soft folds over the shoe and ends in a thicker cuff; a sleeve ends in a stitched hem
    if (o.piece) f = rep(f, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { float px = length(dFdx(vViewPosition)) + length(dFdy(vViewPosition)), h, dark;
        ${o.piece === 'sock' ? `float y = vBind.y, w = smoothstep(0.112, 0.132, y) * (1.0 - smoothstep(0.158, 0.222, y)), s = sin(y * 300.0 + 7.0 * e2aN3(vBind * vec3(17.0, 9.0, 17.0)));
        h = 0.0017 * w * s + 0.0011 * smoothstep(0.2590, 0.2625, y); dark = 0.13 * w * smoothstep(0.1, -0.9, s) + 0.20 * exp(-pow((y - 0.2600) / 0.0018, 2.0));`
        : o.piece === 'waist' ? `float y = 1.2925 - vBind.y, q = abs(fract(y * 100.0) - 0.5) * 0.01, st = exp(-q * q * 1.0e6), g = e2aN3(vec3(atan(vBind.z, vBind.x) * 32.0, y * 28.0, 3.0));      // metres below the upper edge
        h = 0.0012 * g * (1.0 - 0.7 * st) - 0.0006 * st; dark = 0.05 + 0.20 * st + 0.16 * (1.0 - g) + 0.22 * smoothstep(0.0385, 0.0430, y);`
        : `float d = 1.0, on = 0.0;
        #ifdef USE_NORMALMAP_TANGENTSPACE
          d = vNormalMapUv.y * 0.05; on = step(fwidth(vNormalMapUv.x), 1e-7);      // knitted bands run round the limb: no hem
        #endif
        h = on * 0.0010 * (1.0 - smoothstep(0.0120, 0.0145, d)); dark = on * (0.26 * exp(-pow((d - 0.0135) / 0.0012, 2.0)) + 0.20 * exp(-pow(d / 0.0016, 2.0)));`}
        float k = 1.0 - smoothstep(0.0016, 0.0060, px);
        normal = e2aHeight(normal, -vViewPosition, h * k); diffuseColor.rgb *= 1.0 - dark * k; }`);
    // thin knitted cloth lets light through: the edge between light and shade is soft, a fold is never a hard patch
    if (o.src) f = rep(f, '#include <lights_physical_pars_fragment>', THREE.ShaderChunk.lights_physical_pars_fragment.replace('reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', `
      reflectedLight.directDiffuse += saturate((dot(geometryNormal, directLight.direction) + 0.12) / 1.12) * directLight.color * BRDF_Lambert(material.diffuseColor);`));
    // inside of the garment: a little darker than outside (it is lit through the cloth), never a black hole
    if (o.double) f = rep(f, '#include <alphamap_fragment>', `#include <alphamap_fragment>\n  if (!gl_FrontFacing) diffuseColor.rgb *= ${o.leg ? 'mix(0.46, 0.07, smoothstep(0.700, 0.840, vBind.y))' : o.src ? '0.62' : '0.35'};`);
    if (o.leg) f = rep(f, '#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n  #ifdef USE_SHEEN\n    if (!gl_FrontFacing) material.sheenColor *= 0.15;\n  #endif');
    f = rep(f, '#include <opaque_fragment>', RIM);
    sh.fragmentShader = f;
    // a sleeve or a band lies over the skin in every pose: its points move 12 mm along the ray towards the eye, so the picture stays the same and the skin of a bent elbow no longer comes through
    if (o.piece === 'sleeve') sh.vertexShader = rep(sh.vertexShader, '#include <project_vertex>', '#include <project_vertex>\n  gl_Position = projectionMatrix * vec4(mvPosition.xyz * (1.0 - 0.012 / max(length(mvPosition.xyz), 0.2)), 1.0);');
  });
};
const simple = (key: string, p: THREE.MeshPhysicalMaterialParameters, o: VertOpts & {src?: THREE.MeshPhysicalMaterial; /** own uniforms and their declarations */ uni?: Record<string, {value: unknown}>; decl?: string} = {}, frag?: string) => patch((() => { const m = new THREE.MeshPhysicalMaterial(p); if (o.src) own(m, o.src); return m; })(), `${key}|${o.bias ?? 0}|${o.strap ?? 0}|${o.cloth ? 1 : 0}|${o.panel ?? 0}|${o.tube ? (o.trunk ? 2 : 1) : 0}`, (sh) => {
  vert(sh, o);
  Object.assign(sh.uniforms, BODY, o.uni);
  sh.fragmentShader = fill(sh.fragmentShader);
  sh.fragmentShader = `varying vec3 vBind;\nuniform float uFill; uniform vec3 uBounce;\n${o.decl ?? ''}` + NOISE + (frag ? rep(sh.fragmentShader, '#include <map_fragment>', `#include <map_fragment>\n${frag}`) : sh.fragmentShader);
});

// ---------------------------------------------------------------- mesh helpers for the v32 garments
const strapWeights = (g: THREE.BufferGeometry) => {
  if (g.getAttribute('e2aStrap')) return;
  const P = g.attributes.position;
  let top = -1e9;
  for (let i = 0; i < P.count; i++) top = Math.max(top, P.getY(i));
  const w = new Float32Array(P.count);
  for (let i = 0; i < P.count; i++) { const dy = top - P.getY(i); w[i] = dy <= 0.12 ? 1 : Math.max(0, 1 - (dy - 0.12) / 0.08); }
  g.setAttribute('e2aStrap', new THREE.BufferAttribute(w, 1));
};
const copyAttrs = (src: THREE.BufferGeometry, dst: THREE.BufferGeometry) => {
  const S = src.attributes.position, H = src.getAttribute('_e2a_hem'), E = src.getAttribute('_e2a_ease');
  if (!H || !E || dst.getAttribute('_e2a_hem')) return;
  const D = dst.attributes.position;
  const h = new Float32Array(D.count), e = new Float32Array(D.count);
  for (let i = 0; i < D.count; i++) {
    let best = 1e9, k = 0;
    for (let j = 0; j < S.count; j++) {
      const d = (S.getX(j) - D.getX(i)) ** 2 + (S.getY(j) - D.getY(i)) ** 2 + (S.getZ(j) - D.getZ(i)) ** 2;
      if (d < best) { best = d; k = j; }
    }
    h[i] = H.getX(k);
    e[i] = E.getX(k);
  }
  dst.setAttribute('_e2a_hem', new THREE.BufferAttribute(h, 1));
  dst.setAttribute('_e2a_ease', new THREE.BufferAttribute(e, 1));
};
/** which u is the chest: the bind pose faces +z in three.js space */
const frontUOf = (g?: THREE.BufferGeometry) => {
  const U = g?.getAttribute('uv'), P = g?.attributes.position;
  if (!U || !P) return 0.25;
  let a = 0, na = 0, b = 0, nb = 0;
  for (let i = 0; i < U.count; i++) {
    const u = ((U.getX(i) % 1) + 1) % 1;
    if (Math.abs(u - 0.25) < 0.05) { a += P.getZ(i); na++; }
    if (Math.abs(u - 0.75) < 0.05) { b += P.getZ(i); nb++; }
  }
  return a / Math.max(1, na) >= b / Math.max(1, nb) ? 0.25 : 0.75;
};

const qInv = new THREE.Quaternion(), qW = new THREE.Quaternion(), vW = new THREE.Vector3();
const mW = new THREE.Matrix4(), REACH = 1.9;      // metres from the hips to the farthest finger tip of the tallest man, with air
export class Athlete {
  obj: THREE.Object3D;
  /** after pose(): [ankle x, y, toe x, y, contact 0..1] of the L and R shoe and [x, y, height] of the pelvis, play metres */
  contacts(): {feet: number[][]; body: number[]} {
    const at = (n: string) => { const o = this.order.find((q) => q.name === n)!; return vW.setFromMatrixPosition(o.bone.matrixWorld).toArray(); };
    const feet = ['L', 'R'].map((s) => {
      const f = at(`foot.${s}`), t = at(`toe.${s}`), dx = t[0] - f[0], dz = t[2] - f[2], L = Math.hypot(dx, dz) || 1;
      const h = Math.max(0, Math.min(f[1] - 0.09, t[1] - 0.03));
      return [f[0] - (dx / L) * 0.03, -(f[2] - (dz / L) * 0.03), t[0] + (dx / L) * 0.05, -(t[2] + (dz / L) * 0.05), Math.exp(-h / 0.07)];
    });
    const b = at('hips');
    return {feet, body: [b[0], -b[2], b[1]]};
  }
  private order: {name: string; bone: THREE.Bone; parent: number; rest: THREE.Quaternion; idx: number}[] = [];
  private morphs: THREE.Mesh[] = [];
  /** morphs that never change during a shot (the face, hair under the headband) */
  private fixed: Record<string, number> = {};
  /** x = breathes through the mouth, y = concentration (brows): skin, beard and brows move together */
  private mood = {value: new THREE.Vector2()};
  /** every skinned piece of him: who is not in the picture (nor in the reach of a lamp) costs no vertices */
  private parts: THREE.SkinnedMesh[] = [];
  /** V3 muscle relief (skin.ts RELIEF): bend of knee L, R and elbow L, R, 0 straight .. 1 at 90 degrees */
  private load = {value: new THREE.Vector4()};
  private uj = clothU();
  private us = clothU();
  private legs = tubeU();
  /** inverse rest rotation of hips and chest */
  private R0: Record<string, THREE.Quaternion> = {};
  private rootQ = new THREE.Quaternion();
  private eye?: {u: EyeU; head: THREE.Bone; inverse: THREE.Matrix4};
  /** arms of this body and of the body the animation was made on, see reach() */
  private arms: {idx: number[]; own: THREE.Vector3[]; diff: THREE.Vector3[]}[] = [];
  /** src = rig of the animation: when it is another body, the arms are fitted so that the hands (and the ball in them) stay where it put them */
  constructor(template: THREE.Object3D, rig: RigDesc, boneOrder: string[], model: AthleteModel, look: AthleteLook, extras?: THREE.Object3D, src?: RigDesc) {
    this.obj = SkeletonUtils.clone(template);
    for (const n of extras ? extrasOf(look.character, model.glb) : []) {
      // hang the accessory on the bones of this athlete
      const src = extras!.getObjectByName(n) as THREE.SkinnedMesh | undefined;
      if (!src?.isSkinnedMesh) continue;
      const m = src.clone(), bones = src.skeleton.bones.map((b) => this.obj.getObjectByName(b.name) as THREE.Bone);
      let host: THREE.Object3D = this.obj;
      this.obj.traverse((o) => { if ((o as THREE.SkinnedMesh).isSkinnedMesh && o.parent) host = o.parent; });
      host.add(m);
      m.bind(new THREE.Skeleton(bones, src.skeleton.boneInverses), src.bindMatrix.clone());
    }
    this.obj.updateMatrixWorld(true);
    const at = new Map<string, number>();
    for (const b of rig.bones) {
      const bone = (this.obj.getObjectByName(b.name) ?? this.obj.getObjectByName(THREE.PropertyBinding.sanitizeNodeName(b.name))) as THREE.Bone | undefined;
      if (!bone) throw new Error(`gev2: bone ${b.name} missing in ${model.glb}`);
      const R = new THREE.Quaternion(b.R[0], b.R[2], -b.R[1], b.R[3]).normalize();
      if (b.name === 'hips' || b.name === 'chest') this.R0[b.name] = R.clone().invert();
      // rest = R^-1 * rest world orientation of the glb bone: world = q * rest
      const rest = R.invert().multiply(bone.getWorldQuaternion(new THREE.Quaternion()));
      at.set(b.name, this.order.length);
      this.order.push({name: b.name, bone, parent: b.parent ? at.get(b.parent)! : -1, rest, idx: boneOrder.indexOf(b.name)});
    }
    this.order[0].bone.parent!.getWorldQuaternion(this.rootQ);
    if (src && src !== rig && model.kind === 'a4') for (const s of ['L', 'R'] as const) {
      const a = armOffsets(rig, s, 0.92).map((v) => new THREE.Vector3(...P3(v))), b = armOffsets(src, s, 0.92).map((v) => new THREE.Vector3(...P3(v)));
      this.arms.push({idx: armChain(s).map((n) => boneOrder.indexOf(n)), own: a, diff: b.map((v, i) => v.clone().sub(a[i]))});
    }
    this.dress(model, look);
  }

  /** two-bone reach: upper arm and forearm turn by a few degrees until the ball point of this hand lies where the rig of the animation has it */
  private reach(p: Pose2, sc: number) {
    const v = new THREE.Vector3(), q = new THREE.Quaternion();
    for (const {idx, own, diff} of this.arms) {
      const Q = idx.map((i) => p.quats[i]), at = [new THREE.Vector3(...P3(p.hips))], d = new THREE.Vector3();
      for (let i = 0; i < 7; i++) {
        if (i < 6) at.push(at[i].clone().add(v.copy(own[i]).applyQuaternion(Q[i]).multiplyScalar(sc)));
        d.add(v.copy(diff[i]).applyQuaternion(Q[i]).multiplyScalar(sc));
      }
      const S = at[4], E = at[5], W = at[6], T = W.clone().add(d.clampLength(0, 0.06));
      const a = E.distanceTo(S), b = W.distanceTo(E), n = T.clone().sub(S), L = Math.min(n.length(), (a + b) * 0.9995);
      n.normalize();
      const c = Math.max(-1, Math.min(1, (a * a + L * L - b * b) / (2 * a * L)));
      const side = E.clone().sub(S).addScaledVector(n, -E.clone().sub(S).dot(n));
      if (side.length() < 1e-5) continue;
      const E2 = S.clone().addScaledVector(n, a * c).addScaledVector(side.normalize(), a * Math.sqrt(1 - c * c)), T2 = S.clone().addScaledVector(n, L);
      Q[4].premultiply(q.setFromUnitVectors(E.clone().sub(S).normalize(), E2.clone().sub(S).normalize()));
      Q[5].premultiply(q.setFromUnitVectors(W.clone().sub(E).normalize(), T2.sub(E2).normalize()));
    }
  }

  private dress(model: AthleteModel, look: AthleteLook) {
    const kit = look.kit;
    const skin = typeof look.skin === 'number' ? SKINS[look.skin % SKINS.length] : look.skin;
    const hair = typeof look.hair === 'number' ? HAIRS[look.hair % HAIRS.length] : look.hair;
    const meshes: THREE.Mesh[] = [];
    this.obj.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) meshes.push(m); });
    const nameOf = (m: THREE.Mesh) => (Array.isArray(m.material) ? m.material[0] : m.material).name;
    const jersey = meshes.find((m) => nameOf(m).startsWith('E2A_jersey')), shorts = meshes.find((m) => nameOf(m).startsWith('E2A_shorts'));
    const frontU = model.frontU ?? frontUOf(jersey?.geometry);
    const A4 = model.kind === 'a4', ch = look.character, finish = ch?.finish ?? DEFAULT_FINISH, F = FINISH[finish];
    if (A4) this.fixed = lookMorphs(ch);
    const wear: Dress | undefined = kit.tee || kit.trousers ? {tee: kit.tee, len: kit.teeLen ?? 0.6, trousers: kit.trousers} : undefined;
    const lum = (h: string) => { const c = new THREE.Color(h); return 0.21 * c.r + 0.72 * c.g + 0.07 * c.b; };
    const shoeC = new THREE.Color(kit.shoe), shoeTex = lum(kit.shoe) > 0.35 ? 'shoe_white' : shoeC.b - shoeC.r < 0.01 ? 'shoe_black' : 'shoe_navy';
    const bias = model.bias ? 1 : 0;
    for (const m of meshes) {
      m.castShadow = true;
      m.receiveShadow = true;
      m.frustumCulled = false;
      m.layers.enable(1);
      if (m.name === 'E2A_Hair' && !ownHair(ch, model.glb)) m.visible = false;
      if (nameOf(m) === 'E2A_lens') { m.castShadow = false; m.renderOrder = 2; }
      if (m.morphTargetDictionary && m.morphTargetInfluences) this.morphs.push(m);
      const isJ = m === jersey || (m.name.includes('Jersey') && m !== shorts), isS = m === shorts || m.name.includes('Shorts') || m.name.includes('Waistband');
      const src = isJ ? jersey?.geometry : isS ? shorts?.geometry : undefined;
      if (src && m.geometry !== src) copyAttrs(src, m.geometry);
      const cloth = src && m.geometry.getAttribute('_e2a_hem') ? (isJ ? this.uj : this.us) : undefined;
      if (isJ && bias) strapWeights(m.geometry);
      const trunk = isJ, tube = A4 && src && !m.name.includes('Waistband') ? this.legs : undefined;
      if (tube) { tubeAttr(src!, m.geometry, trunk); m.customDepthMaterial = tubeDepth(tube, trunk); tubeKit(tube, kit.fold); }
      const one = (mt: THREE.Material): THREE.Material => {
        const old = mt as THREE.MeshStandardMaterial, n = mt.name;
        let r: THREE.Material;
        const src = old as THREE.MeshPhysicalMaterial;
        if (A4) {
          if (n === 'E2A_skin') {
            r = skinMaterial('#ffffff', {}, (ch && castTexture(`skin_${ch.skin}`)) || old.map, src, finish, (ch as {look?: Partial<SkinLook>} | undefined)?.look, ch?.tone, ch ? noseOf(ch) : undefined, this.load, wear);
            if (wear) { const sk = (m as THREE.SkinnedMesh), nm = new Map(this.order.map((o) => [o.bone, o.name] as const)); m.geometry = Object.assign(m.geometry.clone(), {userData: m.geometry.userData}); m.geometry.setAttribute('aDress', dressAttr(m.geometry, sk.skeleton, sk.bindMatrix, (b) => nm.get(b) ?? b.name, wear)); }
          }
          else if (n === 'E2A_jersey') r = fabricMaterial({map: jerseyTexture(kit, look.num, frontU, 'a4'), src, double: true, cloth, tube, trunk, panel: 0.15, knit: [300, 200], finish, wrinkle: kit.wrinkle, matte: kit.matte});
          else if (n === 'E2A_shorts') r = fabricMaterial({map: shortsTexture(kit), src, double: true, leg: true, cloth, tube, knit: [330, 150], finish, wrinkle: kit.wrinkle, matte: kit.matte});
          else if (n === 'E2A_trim') r = simple('trim', {color: isS ? kit.stripe : kit.trim, roughness: 0.8, sheen: 0.4, sheenRoughness: 0.5}, isJ ? {src, cloth, tube, trunk, panel: 0.15} : {src, cloth, tube});
          else if (n === 'E2A_trim_waist') r = fabricMaterial({color: kit.shorts, src, cloth, piece: 'waist'});
          else if (n === 'E2A_sock' || n === 'E2A_accessory') r = fabricMaterial({color: n === 'E2A_sock' ? kit.sock : kit.trim, src, piece: n === 'E2A_sock' ? 'sock' : 'sleeve'});
          else if (n === 'E2A_shoe') r = simple(`shoeA4${finish}`, {map: castTexture(shoeTex) ?? old.map, roughness: F.shoe.rough, clearcoat: F.shoe.coat, clearcoatRoughness: 0.3}, {src, uni: {uAccent: {value: new THREE.Color(kit.shoeAccent)}}, decl: 'uniform vec3 uAccent;\n'}, `
            { vec3 gold = vec3(0.5841, 0.3613, 0.0742); float a = saturate((diffuseColor.r - diffuseColor.b) / (gold.r - gold.b));                 // the painted accent is gold; it takes the accent of the kit
              diffuseColor.rgb = max(diffuseColor.rgb + a * (uAccent - gold), 0.0); }`);
          else if (n === 'E2A_shoe_lace') r = simple('shoeS', {color: '#F4F3EE', roughness: 0.8}, {src});
          else if (n === 'E2A_shoe_lining') r = simple('shoeS', {color: '#1B1D22', roughness: 0.9}, {src});
          else if (n === 'E2A_sole_mid') r = simple('shoeS', {color: '#F6F5F1', roughness: 0.5, clearcoat: 0.12, clearcoatRoughness: 0.35}, {src});
          else if (n === 'E2A_sole') r = simple('soleA4', {color: kit.shoeAccent, roughness: 0.62}, {src}, `
            { float zz = vBind.z * 110.0 + abs(fract(vBind.x * 28.0) - 0.5) * 3.0, k = 1.0 - smoothstep(0.25, 0.7, fwidth(zz));   // herringbone tread, 9 mm, fades out before it can alias
              diffuseColor.rgb *= 1.0 - 0.34 * k * smoothstep(0.30, 0.42, abs(fract(zz) - 0.5)); }`);
          else if (n === 'E2A_hair') {
            r = simple(`hairA4${finish}`, {color: ch ? hairOf(ch) : hair, roughness: Math.min(1, F.hair.rough + 0.1), specularIntensity: 0.45, side: THREE.DoubleSide, sheen: 0.08, sheenRoughness: 0.5, sheenColor: new THREE.Color('#8A7A6A')}, {src}, `
            { vec3 w = fwidth(vBind); float fw = max(w.x, max(w.y, w.z)), k1 = 1.0 - smoothstep(0.3, 0.8, fw * 95.0), k2 = 1.0 - smoothstep(0.3, 0.8, fw * 420.0);
              diffuseColor.rgb *= 0.92 + 0.44 * k1 * (e2aN3(vBind * 95.0) - 0.5) + 0.75 * k2 * (e2aN3(vBind * vec3(420.0, 230.0, 420.0)) - 0.5); }     // locks and strands, so a curl is not a smooth bead; both fade out before they can flicker`);
            (r as THREE.MeshPhysicalMaterial).normalScale.multiplyScalar(F.hair.normal);
          }
          else if (n === 'E2A_frame') r = simple('frameA4', {color: '#15171C', roughness: 0.42, clearcoat: 0.3, clearcoatRoughness: 0.2}, {src});
          else if (n === 'E2A_lens') r = simple('lensA4', {color: '#E8EEF6', roughness: 0.08, transparent: true, opacity: 0.14, depthWrite: false, side: THREE.DoubleSide, specularIntensity: 1});
          else if (n === 'E2A_eye') {
            const u = eyeU(m.geometry, irisOf(ch), this.fixed, ownFace(model.glb)), sk = (m as THREE.SkinnedMesh).skeleton, i = sk.bones.findIndex((b) => b.name === 'head');
            u.uSkinMap.value = (ch && castTexture(`skin_${ch.skin}`)) || (meshes.map((q) => q.material as THREE.MeshStandardMaterial).find((q) => q.name === 'E2A_skin')?.map ?? null);
            this.eye = {u, head: sk.bones[i], inverse: sk.boneInverses[i]};
            r = eyeMaterial(u);
          }
          else r = patch(old.clone(), `other|${n}`);
        } else if (n.startsWith('E2A_skin')) r = skinMaterial(skin, {}, old.map && !old.map.name.startsWith('jersey') ? old.map : null);
        else if (n.startsWith('E2A_jersey')) r = fabricMaterial({map: jerseyTexture(kit, look.num, frontU), relief: relief.jersey, folds: 1.7, mesh: 150, double: true, cloth, panel: 0.15, bias: bias * 0.012, strap: bias * 0.03});
        else if (n.startsWith('E2A_shorts')) r = fabricMaterial({map: shortsTexture(kit), relief: relief.shorts, folds: 1.5, mesh: 120, cloth, bias: bias * 0.05});
        else if (n.startsWith('E2A_trim')) r = simple('trim', {color: isS ? kit.stripe : kit.trim, roughness: 0.7, sheen: 0.4, sheenRoughness: 0.5}, isJ ? {cloth, panel: 0.15, bias: bias * 0.016, strap: bias * 0.03} : {cloth, bias: bias * 0.036});
        else if (n.startsWith('E2A_sock')) r = fabricMaterial({color: kit.sock});
        else if (n.startsWith('E2A_shoe')) r = simple('shoe', {color: kit.shoe, roughness: 0.42, clearcoat: 0.55, clearcoatRoughness: 0.25}, {}, `
          { vec3 acc = vec3(${new THREE.Color(kit.shoeAccent).toArray().map((x) => x.toFixed(4)).join(',')});
            float band = smoothstep(0.012, 0.009, abs(vBind.y - 0.062 - 0.22 * (vBind.z - 0.06))) * step(-0.03, vBind.z) * step(vBind.z, 0.15);
            float heel = smoothstep(-0.052, -0.058, vBind.z);
            diffuseColor.rgb = mix(diffuseColor.rgb, acc, max(band, heel)); }`);
        else if (n.startsWith('E2A_sole')) r = simple('sole', {color: kit.sole, roughness: 0.6});
        else if (n.startsWith('E2A_hair') || n.startsWith('E2A_brow')) r = simple('hair', {color: hair, roughness: 0.72, sheen: 0.35, sheenRoughness: 0.4, sheenColor: new THREE.Color('#8A7A6A')}, {}, 'diffuseColor.rgb *= 0.55 + 0.9 * e2aN3(vBind * vec3(420.0, 260.0, 420.0));');
        else if (n.startsWith('E2A_eye')) { const e = old.clone(); (e as THREE.MeshStandardMaterial).roughness = 0.12; (e as THREE.MeshStandardMaterial).envMapIntensity = 1.2; r = patch(e, 'eye'); }
        else r = patch(old.clone(), `other|${n}`);
        if (A4 && kit.fold && (n === 'E2A_jersey' || n === 'E2A_shorts')) { const q = r as THREE.MeshPhysicalMaterial; q.aoMapIntensity *= kit.fold; q.normalScale.multiplyScalar(Math.sqrt(kit.fold)); }     // V3 kits.ts fold: the shade of the folds of the model
        r.name = n;
        return r;
      };
      m.material = Array.isArray(m.material) ? m.material.map(one) : one(m.material);
    }
    const body = meshes.find((m) => m.name === 'E2A_Body') as THREE.SkinnedMesh | undefined, cut = cutOf(ch);
    if (A4 && ch && body && cut !== undefined) growHair(body, {cut, beard: beardOf(ch), ink: hairOf(ch), skin: toneOf(ch), morph: this.fixed, headband: !!ch.wear?.includes('Headband'), fill: BODY, mood: this.mood});
    if (A4 && ch && body?.morphTargetDictionary?.['face.breathe'] !== undefined) growMouth(body, this.fixed);
    this.obj.traverse((o) => { const m = o as THREE.SkinnedMesh; if (m.isSkinnedMesh) { m.frustumCulled = true; m.boundingSphere = new THREE.Sphere(); this.parts.push(m); } });
  }

  /** the eyes of this moment (face.ts: faceAt), after pose(). Without this call he looks straight ahead and never blinks */
  look(f: FaceNow | null) {
    if (this.eye) lookAt(this.eye.u, this.eye.head, this.eye.inverse, f);
    const b = f?.breathe ?? 0, c = f?.focus ?? 0;
    this.mood.value.set(b, c);
    for (const m of this.morphs) { const d = m.morphTargetDictionary!, w = m.morphTargetInfluences!; if (d['face.zero'] !== undefined) { w[d['face.breathe']] = b; w[d['face.focus']] = c; w[d['face.zero']] = -b - c; } }      // zero = the face of the body itself: what is left is the expression alone, on top of any face
  }

  /** hands = weights of the hand morphs at this moment (hands.ts) */
  pose(p: Pose2, sc: number, hands?: Record<string, number>) {
    const {obj, order} = this;
    if (this.arms.length) this.reach(p, sc);
    obj.scale.setScalar(sc);
    const h = P3(p.hips);
    for (let i = 0; i < order.length; i++) {
      const o = order[i];
      qW.copy(p.quats[o.idx]).multiply(o.rest);
      // parent world orientation (orthonormal: the instance has no rotation of its own)
      if (o.parent < 0) qInv.copy(this.rootQ).invert();
      else { const q = order[o.parent]; qInv.copy(p.quats[q.idx]).multiply(q.rest).invert(); }
      o.bone.quaternion.copy(qInv.multiply(qW));
    }
    obj.updateMatrixWorld(true);
    const root = order[0].bone;
    root.parent!.worldToLocal(vW.set(h[0], h[1], h[2]));
    root.position.copy(vW);
    obj.updateMatrixWorld(true);
    { const bend = (a: string, b: string, c: string) => { const o = order.find((q) => q.name === a), m = order.find((q) => q.name === b), e = order.find((q) => q.name === c); if (!o || !m || !e) return 0;
        const p0 = new THREE.Vector3().setFromMatrixPosition(o.bone.matrixWorld), p1 = new THREE.Vector3().setFromMatrixPosition(m.bone.matrixWorld), p2 = new THREE.Vector3().setFromMatrixPosition(e.bone.matrixWorld);
        return Math.min(1, p1.clone().sub(p0).angleTo(p2.sub(p1)) / (Math.PI / 2)); };
      this.load.value.set(bend('thigh.L', 'shin.L', 'foot.L'), bend('thigh.R', 'shin.R', 'foot.R'), bend('upperarm.L', 'forearm.L', 'hand.L'), bend('upperarm.R', 'forearm.R', 'hand.R')); }
    for (const m of this.parts) { m.boundingSphere!.center.set(h[0], h[1], h[2]).applyMatrix4(mW.copy(m.matrixWorld).invert()); m.boundingSphere!.radius = REACH / m.matrixWorld.getMaxScaleOnAxis(); }
    for (const m of this.morphs) for (const [k, i] of Object.entries(m.morphTargetDictionary!)) m.morphTargetInfluences![i] = this.fixed[k] ?? hands?.[k] ?? p.morph[k] ?? 0;
    const setU = (u: ClothU, o: number) => {
      const s = P3(p.cloth, o);
      u.uSway.value.set(s[0] / sc, s[1] / sc, s[2] / sc);
      u.uTwist.value = p.cloth[o + 3];
      u.uFlutter.value = p.cloth[o + 4] / sc;
      u.uPhase.value = p.cloth[o + 5] % 1;
      u.uPelvis.value.set(h[0] / sc, h[1] / sc, h[2] / sc);
      u.uMaxDisp.value = 0.06 / sc;
    };
    setU(this.uj, 0);
    setU(this.us, 6);
    const at = (n: string) => order.find((o) => o.name === n)!, turn = (n: string) => p.quats[at(n).idx].clone().multiply(this.R0[n]);
    this.legs.uFlex.value.set(p.morph['hip.L'] ?? 0, p.morph['hip.R'] ?? 0);
    { const w = (n: string) => new THREE.Vector3().setFromMatrixPosition(at(n).bone.matrixWorld), down = w('hips').sub(w('chest')).normalize(), arm = (e: string) => armUp(w(`forearm.${e}`).sub(w(`upperarm.${e}`)).normalize(), down);
      const nod = new THREE.Vector3(0, 0, 1).applyQuaternion(turn('hips').invert().multiply(turn('chest')));      // where the chest looks, seen from the hips
      this.legs.uPull.value.set(arm('L'), arm('R'), THREE.MathUtils.clamp(-nod.y / 0.55, 0, 1), 0); }
    setTubes(this.legs, p.cloth, 12, [['thigh.L', 'shin.L'], ['thigh.R', 'shin.R'], ['chest', 'hips']].map(([a, b]) => [at(a).bone, at(b).bone]), sc, [turn('hips'), turn('chest')]);
  }
}
