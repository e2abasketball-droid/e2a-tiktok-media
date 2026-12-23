// E2A Graphics Engine V2: shared shader plumbing. Every GEV2 material goes through patch(): contact-hardening soft shadows are
// installed PER MATERIAL (the global three.js shader chunks stay untouched, so nothing else in the repo changes).
import * as THREE from 'three';

export type Shader = {uniforms: Record<string, {value: unknown}>; vertexShader: string; fragmentShader: string};

/** PCSS: light.shadow.radius carries (penumbra width in shadow uv) / (depth difference in shadow z), see lights.ts */
const PCSS = (blocker: number, taps: number) => /* glsl */ `
  float e2aIGN(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
  vec2 e2aVogel(int i, float n, float phi) { float r = sqrt((float(i) + 0.5) / n); float th = float(i) * 2.39996323 + phi; return r * vec2(cos(th), sin(th)); }
  float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
    shadowCoord.xyz /= shadowCoord.w;
    shadowCoord.z += shadowBias;
    if (shadowCoord.x < 0.0 || shadowCoord.x > 1.0 || shadowCoord.y < 0.0 || shadowCoord.y > 1.0 || shadowCoord.z > 1.0) return 1.0;
    float phi = e2aIGN(gl_FragCoord.xy) * 6.2831853;
    float px = 1.0 / shadowMapSize.x;
    float search = max(shadowRadius * 0.05, 2.0 * px);
    float zb = 0.0; float nb = 0.0;
    for (int i = 0; i < ${blocker}; i++) {
      float d = unpackRGBAToDepth(texture2D(shadowMap, shadowCoord.xy + e2aVogel(i, ${blocker}.0, phi) * search));
      if (d < shadowCoord.z - 0.0002) { zb += d; nb += 1.0; }
    }
    if (nb < 0.5) return 1.0;
    zb /= nb;
    float r = clamp((shadowCoord.z - zb) * shadowRadius, 1.3 * px, search * 1.6);
    float s = 0.0;
    for (int i = 0; i < ${taps}; i++) s += step(shadowCoord.z, unpackRGBAToDepth(texture2D(shadowMap, shadowCoord.xy + e2aVogel(i, ${taps}.0, phi + 1.7) * r)));
    return mix(1.0, s / ${taps}.0, shadowIntensity);
  }
  `;
export const SHADOW = {blocker: 10, taps: 20};
const shadowChunk = () => {
  const src = THREE.ShaderChunk.shadowmap_pars_fragment;
  const out = src.replace(/float getShadow\([\s\S]*?(?=vec2 cubeToUV)/, PCSS(SHADOW.blocker, SHADOW.taps));
  if (out === src) throw new Error('gev2: shadow chunk not patched (three.js changed)');
  return out;
};

/** hooks that run after the material's own changes (vfx/calm.ts) */
export const LATE: ((m: THREE.Material, key: string, sh: Shader) => void)[] = [];
export const patch = <M extends THREE.Material>(m: M, key: string, f?: (sh: Shader) => void): M => {
  m.onBeforeCompile = (sh) => {
    sh.fragmentShader = sh.fragmentShader.replace('#include <shadowmap_pars_fragment>', shadowChunk());
    f?.(sh as unknown as Shader);
    for (const h of LATE) h(m, key, sh as unknown as Shader);
  };
  m.customProgramCacheKey = () => `gev2|${key}|${SHADOW.blocker}|${SHADOW.taps}`;
  return m;
};
/** replace that refuses to fail silently */
export const rep = (src: string, from: string, to: string) => {
  if (!src.includes(from)) throw new Error(`gev2: shader hook not found: ${from}`);
  return src.replace(from, to);
};

export const NOISE = /* glsl */ `
  float e2aH(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
  float e2aN3(vec3 x) { vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(e2aH(i), e2aH(i + vec3(1,0,0)), f.x), mix(e2aH(i + vec3(0,1,0)), e2aH(i + vec3(1,1,0)), f.x), f.y),
               mix(mix(e2aH(i + vec3(0,0,1)), e2aH(i + vec3(1,0,1)), f.x), mix(e2aH(i + vec3(0,1,1)), e2aH(i + vec3(1,1,1)), f.x), f.y), f.z); }
  float e2aH2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
  float e2aN2(vec2 x) { vec2 i = floor(x); vec2 f = fract(x); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(e2aH2(i), e2aH2(i + vec2(1,0)), f.x), mix(e2aH2(i + vec2(0,1)), e2aH2(i + vec2(1,1)), f.x), f.y); }
`;
export const col = (hex: string) => new THREE.Color(hex);
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (a: number, b: number, x: number) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
