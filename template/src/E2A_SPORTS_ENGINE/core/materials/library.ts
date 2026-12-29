// E2A Sports Engine · core/materials: the twelve materials of every sport. Each one is a function of a small parameter object; the defaults are a finished
// look, a client or a scene overrides single values (engine config `materials`). MATERIAL_LIBRARY.md explains every parameter.
import * as THREE from 'three';
import {lit, num, surface} from '../shaders/surface';
import type {Uniforms} from '../shaders/surface';

export type TurfParams = {
  color: string; /** second tone of the pile */ dry: string; sand: string; /** 0..1 how much sand lies in the pile */ sandAmount: number; /** 0..1 worn lanes where people stand */ wear: number; lines: string;
  /** width of a brushed lane (m) and its contrast */ lane: number; laneK: number; /** 1 = lines give light (tactical studio) */ glow: number; rough: number;
};
export type GlassParams = {tint: string; edge: string; /** strength of what is mirrored */ mirror: number; dust: number; /** light of the edges (tactical studio) */ edgeGlow: number};
export type SteelParams = {color: string; rough: number; metal: number; /** orange peel of the powder coat */ peel: number; /** scratches and dust */ wear: number};
export type GalvanizedParams = {color: string; rough: number; spangle: number};
export type CarbonParams = {color: string; tow: number; rough: number; clearcoat: number; kevlar: string; kevlarAmount: number};
export type RubberParams = {color: string; rough: number; grain: number};
export type FabricParams = {color: string; thread: number; sheen: string; sheenK: number; rough: number};
export type FeltParams = {color: string; seam: string; fuzz: number; wear: number};
export type NetParams = {color: string; cell: number; cord: number; rough: number; metal: number};
export type LedParams = {gain: number; pitch: number; /** 0..1 visibility of single diodes from close */ dots: number};
export type ConcreteParams = {color: string; panel: [number, number]; joint: number; stain: number; rough: number};
export type FlooringParams = {color: string; tile: number; rough: number; speck: number; mirror: number};
export type MaterialParams = {turf: TurfParams; glass: GlassParams; steel: SteelParams; galvanized: GalvanizedParams; carbon: CarbonParams; rubber: RubberParams; fabric: FabricParams; felt: FeltParams; net: NetParams; led: LedParams; concrete: ConcreteParams; flooring: FlooringParams};

export const MATERIALS: MaterialParams = {
  turf: {color: '#0F5A7C', dry: '#2A7C9C', sand: '#B9AF98', sandAmount: 0.5, wear: 0.6, lines: '#E9EEF0', lane: 1.25, laneK: 0.10, glow: 0, rough: 0.94},
  glass: {tint: '#DDF3F8', edge: '#3FA79B', mirror: 1, dust: 1, edgeGlow: 0},
  steel: {color: '#15191D', rough: 0.42, metal: 0.55, peel: 1, wear: 0.4},
  galvanized: {color: '#9DA6AB', rough: 0.38, spangle: 0.5},
  carbon: {color: '#14181B', tow: 0.0022, rough: 0.36, clearcoat: 0.55, kevlar: '#FE6A00', kevlarAmount: 0},
  rubber: {color: '#17191B', rough: 0.86, grain: 1},
  fabric: {color: '#F2F4F5', thread: 0.0016, sheen: '#C9D6E4', sheenK: 0.25, rough: 0.92},
  felt: {color: '#C9E01A', seam: '#E6EADC', fuzz: 1, wear: 0.15},
  net: {color: '#0E1114', cell: 0.042, cord: 0.0026, rough: 0.9, metal: 0},
  led: {gain: 1, pitch: 0.008, dots: 0.6},
  concrete: {color: '#A9ABA8', panel: [2.4, 1.2], joint: 0.012, stain: 0.5, rough: 0.86},
  flooring: {color: '#22282C', tile: 1, rough: 0.5, speck: 0.5, mirror: 0.35},
};

/** hooks a sport gives to the turf, in GLSL over vec2 P (court metres): lines (0..1 coverage), stand (0..1 where people stand), rim (metres to the next wall) */
export type TurfField = {key: string; lines: string; stand: string; rim: string};
const PLAIN: TurfField = {key: 'plain', lines: '0.0', stand: '0.0', rim: '9.0'};
/** shared by the flat turf and by the standing fibres, so that a blade has the colour of the ground it grows from */
export const turfColour = (p: TurfParams, F: TurfField) => /* glsl */ `
  float band(float d, float hw) { float a = max(fwidth(d), 1e-5); return clamp((min(d + 0.5 * a, hw) - max(d - 0.5 * a, -hw)) / a, 0.0, 1.0); }
  float turfLines(vec2 P) { return clamp(${F.lines}, 0.0, 1.0); }
  float turfStand(vec2 P) { return ${F.stand}; }
  /** x = sand 0..1, y = tone -1..1, z = worn 0..1 */
  vec3 turfField(vec2 P) {
    float cloud = fbm2(P * 0.36 + 3.0), patchy = fbm2(P * 3.1 + 9.0), fine = fbm2(P * vec2(17.0, 11.0) + 1.0);
    float stand = clamp(turfStand(P), 0.0, 1.0);
    float worn = ${num(p.wear)} * stand * smoothstep(0.30, 0.72, 0.6 * patchy + 0.4 * fine);
    float sand = ${num(p.sandAmount)} * (0.12 * smoothstep(0.34, 0.80, cloud) + 0.30 * smoothstep(0.42, 0.80, fine) * patchy) * (0.40 + 0.95 * stand) + 0.26 * worn;
    return vec3(clamp(sand, 0.0, 0.8), (cloud - 0.5) * 0.8 + (patchy - 0.5) * 0.55 + (fine - 0.5) * 0.5, worn);
  }
  vec3 turfTone(vec2 P, vec3 q) { return mix(${lit(p.color)}, ${lit(p.dry)}, clamp(0.20 + 0.42 * q.y + 0.25 * q.z, 0.0, 1.0)); }
`;
export const artificialTurf = (o: Partial<TurfParams> = {}, F: TurfField = PLAIN) => {
  const p = {...MATERIALS.turf, ...o};
  return surface({key: `turf|${F.key}|${JSON.stringify(p)}`, base: {color: '#ffffff', roughness: p.rough, metalness: 0, sheen: 0.35, sheenRoughness: 0.6, sheenColor: new THREE.Color(p.dry), specularIntensity: 0.18}, bump: 0.85,
    decl: turfColour(p, F) + /* glsl */ `
      float blades(vec2 p) { float n = 0.0; n = max(n, e2aN2(rot2(p, 0.35) * vec2(640.0, 85.0))); n = max(n, 0.96 * e2aN2(rot2(p, -0.55) * vec2(590.0, 80.0) + 7.0)); n = max(n, 0.92 * e2aN2(rot2(p, 1.45) * vec2(610.0, 90.0) + 19.0)); return n; }
      float tufts(vec2 p) { return 0.30 * e2aN2(p * 38.0 + 5.0) + 0.38 * e2aN2(p * 95.0) + 0.32 * e2aN2(p * 210.0 + 3.0); }`,
    paint: /* glsl */ `
      vec2 P = vec2(W.x, -W.z); vec3 q = turfField(P);
      float nearK = keep(px, 0.0034), midK = keep(px, 0.014), farK = keep(px, 0.09);
      float lane = smoothstep(-0.10, 0.10, sin(P.x * 3.14159265 / ${num(p.lane)} + 0.14 * sin(P.y * 0.9)));
      float comb = (lane - 0.5) * 2.0 * clamp(-eye.z * 1.25, -1.0, 1.0);
      float bl = blades(P), th = tufts(P), clump = e2aN2(P * 15.0);
      col = turfTone(P, q) * (1.0 + ${num(p.laneK)} * comb);
      col *= mix(1.0, 0.90 + 0.20 * clump, farK) * mix(1.0, 0.66 + 0.68 * th, midK) * mix(1.0, 0.42 + 0.98 * bl, nearK);
      col *= 0.80 + 0.20 * clamp(eye.y * 1.6, 0.0, 1.0) + 0.10 * pow(1.0 - clamp(eye.y, 0.0, 1.0), 3.0);                 // a pile seen from above shows its dark foot less
      // sand: a pale veil from far, single grains between the blades from close
      float grain = smoothstep(0.62, 0.95, e2aN2(P * 820.0)) * (1.0 - smoothstep(0.50, 0.82, bl));
      col = mix(col, ${lit(p.sand)} * (0.86 + 0.28 * e2aN2(P * 300.0)), clamp(mix(q.x * 0.52, q.x * 0.18 + 0.85 * grain * (0.30 + q.x), nearK), 0.0, 0.85));
      float ln = turfLines(P) * (1.0 - 0.30 * q.z) * mix(0.95, 0.72 + 0.34 * bl, nearK) * mix(1.0, 0.90 + 0.14 * th, midK);
      col = mix(col, ${lit(p.lines)} * mix(1.0, 0.70 + 0.42 * bl, nearK), clamp(ln, 0.0, 1.0));
      ${p.glow > 0 ? `emit += ${lit(p.lines)} * ln * ${num(p.glow)};` : ''}
      float rim = ${F.rim}; shut = 1.0 - 0.42 * exp(-max(rim, 0.0) / 0.16) - 0.16 * exp(-max(rim, 0.0) / 0.9);
      h = 0.0011 * bl * nearK + 0.0022 * th * midK + 0.0020 * clump * farK;`});
};
/** fibres that really stand up: short curved blades for the metre around a close-up. Colour, lines and sand come from the ground under each blade */
export const turfFibre = (o: Partial<TurfParams> = {}, F: TurfField = PLAIN, u: Uniforms = {}) => {
  const p = {...MATERIALS.turf, ...o};
  return surface({key: `fibre|${F.key}|${JSON.stringify(p)}`, bump: 0, uniforms: u, base: {color: '#ffffff', roughness: 0.62, metalness: 0, side: THREE.DoubleSide, sheen: 0.5, sheenRoughness: 0.5, sheenColor: new THREE.Color(p.dry), specularIntensity: 0.4}, decl: turfColour(p, F),
    paint: /* glsl */ `
      vec2 P = vec2(W.x, -W.z); vec3 q = turfField(P); float tip = clamp(U.y, 0.0, 1.0), id = e2aH2(floor(P * 700.0));
      col = turfTone(P, q) * mix(1.0, 1.52, id); col = mix(col, ${lit(p.lines)}, turfLines(P) * (1.0 - 0.3 * q.z));
      ${p.glow > 0 ? `emit += ${lit(p.lines)} * turfLines(P) * ${num(p.glow * 0.8)} * tip;` : ''}
      col = mix(col, ${lit(p.sand)}, 0.35 * q.x * (1.0 - tip)); shut = mix(0.36, 1.12, tip);`});
};
/** GLSL `vec3 envAt(vec3 ro, vec3 rd, float blur)`: what a mirror sees in a place, in play metres. Every environment brings its own */
export type EnvGLSL = {key: string; code: string};
export const temperedGlass = (o: Partial<GlassParams>, env: EnvGLSL, u: Uniforms) => {
  const p = {...MATERIALS.glass, ...o};
  // premultiplied by hand: a pane adds its mirror image and takes a few percent of what lies behind. One draw call per pane, no refraction pass
  return surface({key: `glass|${env.key}|${JSON.stringify(p)}`, bump: 0, uniforms: u, base: {color: p.tint, roughness: 0.05, metalness: 0, transparent: true, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 0, specularIntensity: 1},
    decl: env.code + 'uniform sampler2D uMir; uniform mat4 uMirM; uniform float uMirK, uSee;\n',
    paint: '',
    finish: /* glsl */ `
      vec3 I = normalize(vSW - cameraPosition), Ng = normalize(vSN); float cs = abs(dot(I, Ng));
      vec3 R = reflect(I, Ng), ro = vec3(vSW.x, -vSW.z, vSW.y), rd = vec3(R.x, -R.z, R.y);
      float F = 2.0 * (0.04 + 0.96 * pow(1.0 - cs, 5.0)); F = F / (1.0 + F);                       // both faces of the pane
      // rolled glass is not a perfect plane: the image bends by a few millimetres over a pane
      vec3 mir = envAt(ro, normalize(rd + 0.004 * vec3(e2aN2(vSW.xy * 0.8) - 0.5, 0.0, e2aN2(vSW.zy * 0.7) - 0.5)), 0.004);
      if (uMirK > 0.0) { vec4 q = uMirM * vec4(vSW, 1.0); vec2 s = q.xy / q.w; vec4 m = texture2D(uMir, s); vec2 bd = smoothstep(vec2(0.0), vec2(0.02), min(s, 1.0 - s)); float k = m.a * bd.x * bd.y * uMirK * step(0.0, q.w); mir = mix(mir, m.rgb / max(m.a, 1e-3), clamp(k, 0.0, 1.0)); }
      vec3 dust = (reflectedLight.directDiffuse + reflectedLight.indirectDiffuse) * ${num(0.012 * p.dust)} * (0.4 + 0.9 * fbm2(vec2(vSW.x + vSW.z, vSW.y) * vec2(1.3, 0.8))) * (1.0 + 1.6 * exp(-vSW.y / 0.35));
      float mk = ${num(p.mirror)};
      outgoingLight = (mir * F * 1.75 * mk + dust + reflectedLight.directSpecular * 0.4) * uSee;
      float block = clamp((0.030 + 0.72 * F) * uSee, 0.004, 0.92);
      outgoingLight /= block; diffuseColor.a = block;`});
};
/** the cut edge of a 10-12 mm pane: green, bright, solid */
export const glassEdge = (o: Partial<GlassParams> = {}) => { const p = {...MATERIALS.glass, ...o}; return surface({key: `glassedge|${JSON.stringify(p)}`, bump: 0, base: {color: p.edge, roughness: 0.18, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.1}, paint: `emit += ${lit(p.edge)} * ${num(0.06 + p.edgeGlow)}; col *= 0.8 + 0.4 * e2aN2(W.xy * 6.0);`}); };
export const paintedSteel = (o: Partial<SteelParams> = {}) => {
  const p = {...MATERIALS.steel, ...o};
  return surface({key: `steel|${JSON.stringify(p)}`, base: {color: p.color, roughness: p.rough, metalness: p.metal, clearcoat: 0.25, clearcoatRoughness: 0.35}, bump: 0.6, paint: /* glsl */ `
    vec2 q = faceUv(W, Nw); float k = keep(px, 0.004); h = 0.00005 * ${num(p.peel)} * e2aN2(q * 420.0) * k;
    float dust = fbm2(q * vec2(5.0, 1.6)); rough += 0.16 * (dust - 0.45); col *= 0.92 + 0.16 * dust;
    float chip = smoothstep(0.86, 0.90, e2aN2(q * 95.0)) * smoothstep(0.62, 0.80, fbm2(q * 3.0)) * ${num(p.wear)} * keep(px, 0.02); col = mix(col, vec3(0.34, 0.35, 0.36), chip * 0.6);
    col += vec3(0.10, 0.095, 0.085) * ${num(p.wear)} * exp(-W.y / 0.12) * (0.4 + 0.6 * dust) * step(0.0, W.y);`});
};
export const galvanizedMetal = (o: Partial<GalvanizedParams> = {}) => {
  const p = {...MATERIALS.galvanized, ...o};
  return surface({key: `galva|${JSON.stringify(p)}`, base: {color: p.color, roughness: p.rough, metalness: 0.92}, bump: 0.3, paint: /* glsl */ `
    vec2 q = faceUv(W, Nw) * 46.0, i = floor(q); float best = 9.0, id = 0.0;                                  // zinc spangle: one tone per crystal
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = i + vec2(float(x), float(y)); vec2 o_ = c + vec2(e2aH2(c), e2aH2(c + 5.3)); float d = distance(q, o_); if (d < best) { best = d; id = e2aH2(c + 1.7); } }
    float k = ${num(p.spangle)} * keep(px, 0.02); col *= 1.0 + 0.30 * k * (id - 0.5); rough += 0.18 * k * (id - 0.5) + 0.10 * (fbm2(q * 0.1) - 0.5);`});
};
/** 3K twill in local coordinates of the part (x, y = the plane of the face) */
export const CARBON_GLSL = /* glsl */ `
  /** returns albedo factor in x, highlight direction factor in y */
  vec2 twill(vec2 p, float tow) { vec2 q = p / tow, c = floor(q), f = fract(q) - 0.5; float over = step(1.5, mod(c.x + c.y, 4.0)); float across = over > 0.5 ? f.x : f.y; float along = over > 0.5 ? f.y : f.x;
    float tone = (over > 0.5 ? 1.30 : 0.70) * (1.0 - 0.42 * pow(abs(across) * 2.0, 4.0)) * (0.95 + 0.10 * sin(across * 40.0)); return vec2(tone, (over > 0.5 ? 1.0 : -1.0) * (1.0 - abs(along))); }
`;
export const carbonFiber = (o: Partial<CarbonParams> = {}) => {
  const p = {...MATERIALS.carbon, ...o};
  return surface({key: `carbon|${JSON.stringify(p)}`, base: {color: p.color, roughness: p.rough, metalness: 0.15, clearcoat: p.clearcoat, clearcoatRoughness: 0.12}, bump: 0.4, decl: CARBON_GLSL, paint: /* glsl */ `
    vec2 t = twill(Lp.xy, ${num(p.tow)}); float k = keep(px, ${num(p.tow * 0.8)}); col *= mix(1.0, t.x, k); rough += 0.10 * t.y * k; h = 0.00004 * t.x * k;
    col = mix(col, ${lit(p.kevlar)} * mix(1.0, t.x, k), ${num(p.kevlarAmount)} * step(0.0, t.y));`});
};
export const rubber = (o: Partial<RubberParams> = {}) => { const p = {...MATERIALS.rubber, ...o}; return surface({key: `rubber|${JSON.stringify(p)}`, base: {color: p.color, roughness: p.rough, metalness: 0, specularIntensity: 0.4}, bump: 0.8, paint: `vec2 q = faceUv(Lp, Nw); float k = keep(px, 0.003); h = 0.00012 * ${num(p.grain)} * e2aN2(q * 900.0) * k; col *= 0.92 + 0.16 * fbm2(q * 18.0); rough += 0.06 * (e2aN2(q * 60.0) - 0.5);`}); };
export const sportsFabric = (o: Partial<FabricParams> = {}) => {
  const p = {...MATERIALS.fabric, ...o};
  return surface({key: `cloth|${JSON.stringify(p)}`, base: {color: p.color, roughness: p.rough, metalness: 0, sheen: p.sheenK, sheenRoughness: 0.55, sheenColor: new THREE.Color(p.sheen), specularIntensity: 0.3, side: THREE.DoubleSide}, bump: 0.9, paint: `
    vec2 q = faceUv(Lp, Nw) / ${num(p.thread)}; float k = keep(px, ${num(p.thread)}); q.x += 0.5 * mod(floor(q.y), 2.0); float d = 1.0 - smoothstep(0.10, 0.45, length(fract(q) - 0.5)); col *= 1.0 - 0.22 * k * d; h = -0.0002 * k * d; col *= 0.96 + 0.08 * fbm2(q * 0.03);`});
};
/** ball felt in the local frame of a ball of radius R; the seam is the closed curve of a tennis or padel ball */
export const tennisBallFelt = (R: number, o: Partial<FeltParams> = {}, shell = 0) => {
  const p = {...MATERIALS.felt, ...o};
  return surface({key: `felt|${shell}|${JSON.stringify(p)}`, base: {color: p.color, roughness: 0.97, metalness: 0, sheen: 0.6, sheenRoughness: 0.45, sheenColor: new THREE.Color('#EFFF9A'), specularIntensity: 0.15, ...(shell ? {alphaTest: 0.5, side: THREE.DoubleSide} : {})}, bump: 0.9, paint: /* glsl */ `
    vec3 n = normalize(Lp); float s = abs(n.z * 1.02 - 0.86 * (n.x * n.x - n.y * n.y)); float k = keep(px, 0.0020), a = fwidth(s) + 1e-4; float seam = 1.0 - smoothstep(0.050, 0.056 + a, s);
    float woolly = 0.5 * e2aN3(n * 26.0) + 0.3 * e2aN3(n * 70.0) + 0.2 * e2aN3(n * 160.0);
    col *= mix(1.0, 0.72 + 0.50 * woolly, 0.35 + 0.65 * k); col = mix(col, col * vec3(0.80, 0.76, 0.62), ${num(p.wear)} * smoothstep(0.45, 0.75, e2aN3(n * 5.0)));
    col = mix(col, ${lit(p.seam)} * (0.86 + 0.2 * e2aN3(n * 90.0)), seam); h = (0.0006 * ${num(p.fuzz)} * woolly - 0.0009 * seam) * (0.3 + 0.7 * k);
    float fres = pow(1.0 - clamp(dot(Nw, eye), 0.0, 1.0), 2.0); emit += col * (0.05 + 0.16 * fres);
    ${shell ? `float hair = e2aH(floor(n * 210.0) + 3.0); vec2 bend = vec2(e2aN3(n * 30.0), e2aN3(n * 30.0 + 9.0)); hair *= 0.75 + 0.5 * bend.x; if (hair < ${num(0.60 + 0.38 * shell)} || seam > 0.3 || k < 0.05) discard; col *= 1.10; shut = 1.0;` : 'shut = 0.86;'}`});
};
const WIRES = /* glsl */ `
  float wI(float x, float w) { return floor(x) * w + min(fract(x), w); }
  float wires(float x, float w) { float a = max(fwidth(x), 1e-5); return clamp((wI(x + 0.5 * a, w) - wI(x - 0.5 * a, w)) / a, 0.0, 1.0); }
`;
/** net or welded mesh drawn as coverage: from far wires turn to an even grey, never to flicker. `U` must carry metres. From close the engine swaps in real cords */
export const netFabric = (o: Partial<NetParams> = {}) => {
  const p = {...MATERIALS.net, ...o}, w = num(p.cord / p.cell), c = num(p.cell);
  return surface({key: `net|${JSON.stringify(p)}`, base: {color: p.color, roughness: p.rough, metalness: p.metal, transparent: true, depthWrite: false, side: THREE.DoubleSide}, bump: 0, decl: WIRES, paint: `
    float a = 1.0 - (1.0 - wires(U.x / ${c}, ${w})) * (1.0 - wires(U.y / ${c}, ${w})); diffuseColor.a = a;`});
};
/** any picture on a LED wall: single diodes from close, an even picture from far */
export const ledDisplay = (map: THREE.Texture, size: [number, number], o: Partial<LedParams> = {}, u: Uniforms = {}) => {
  const p = {...MATERIALS.led, ...o};
  return surface({key: `led|${size}|${JSON.stringify(p)}`, base: {color: '#050607', roughness: 0.45, metalness: 0}, bump: 0, uniforms: {uLed: {value: map}, uLedK: {value: 1}, ...u}, decl: 'uniform sampler2D uLed; uniform float uLedK;\n', paint: `
    vec2 q = U * vec2(${num(size[0])}, ${num(size[1])}) / ${num(p.pitch)}; float k = keep(px, ${num(p.pitch)}) * ${num(p.dots)}; vec2 c = (floor(q) + 0.5) * ${num(p.pitch)} / vec2(${num(size[0])}, ${num(size[1])});
    vec3 t = mix(texture2D(uLed, U).rgb, texture2D(uLed, c).rgb, k); float d = 1.0 - smoothstep(0.28, 0.44, length(fract(q) - 0.5)); emit += t * uLedK * ${num(p.gain)} * mix(1.0, d * 1.9, k); col = vec3(0.012);`});
};
export const concrete = (o: Partial<ConcreteParams> = {}) => {
  const p = {...MATERIALS.concrete, ...o};
  return surface({key: `concrete|${JSON.stringify(p)}`, base: {color: p.color, roughness: p.rough, metalness: 0, specularIntensity: 0.35}, bump: 0.8, paint: /* glsl */ `
    vec2 q = faceUv(W, Nw); vec2 size = vec2(${num(p.panel[0])}, ${num(p.panel[1])}); float j = tile(q, size, ${num(p.joint)}); float id = e2aH2(floor(q / size));
    float st = fbm2(q * 0.9 + id * 7.0), pores = smoothstep(0.80, 0.90, e2aN2(q * 140.0)) * keep(px, 0.006); col *= (0.94 + 0.12 * id) * (1.0 - ${num(p.stain)} * 0.35 * (st - 0.35)) * (1.0 - 0.30 * pores);
    col *= 0.96 + 0.08 * e2aN2(q * 55.0); col *= 1.0 - 0.55 * j; h = -0.0010 * pores - 0.003 * j; shut = 1.0 - 0.5 * j;`});
};
/** running floor around a court: rubber granulate or polished vinyl, with an optional mirror of the place */
export const sportsFlooring = (o: Partial<FlooringParams>, env?: EnvGLSL, dist = '9.0') => {
  const p = {...MATERIALS.flooring, ...o};
  return surface({key: `floor|${env?.key ?? ''}|${dist}|${JSON.stringify(p)}`, base: {color: p.color, roughness: p.rough, metalness: 0, specularIntensity: 0.5, envMapIntensity: 0.4}, bump: 0.5, decl: env?.code, paint: /* glsl */ `
    vec2 P = vec2(W.x, -W.z); float dC = ${dist}; float gr = e2aN2(P * 260.0); col *= 0.94 + 0.12 * fbm2(P * 0.8); col = mix(col, col * 2.2 + 0.02, ${num(p.speck)} * smoothstep(0.80, 0.88, gr) * keep(px, 0.006));
    ${p.tile > 0 ? `float j = tile(P, vec2(${num(p.tile)}), 0.006); col *= 1.0 - 0.35 * j; h = -0.0008 * j;` : ''} rough += 0.14 * (fbm2(P * 2.3) - 0.5); shut = 1.0 - 0.5 * exp(-max(dC, 0.0) / 0.12);`,
    finish: env && p.mirror > 0 ? `vec3 I = normalize(vSW - cameraPosition), R = reflect(I, vec3(0.0, 1.0, 0.0)); float F = 0.045 + 0.60 * pow(1.0 - max(-I.y, 0.0), 4.0); outgoingLight += envAt(vec3(vSW.x, -vSW.z, 0.0), vec3(R.x, -R.z, R.y), 0.030 + 0.02 * e2aN2(vSW.xz * 3.0)) * F * ${num(p.mirror)};` : undefined});
};
