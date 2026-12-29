// E2A Sports Engine · core/shaders: one way to write a PBR surface. A material is a MeshPhysicalMaterial plus a short GLSL `paint` block that may change
//   vec3 col (albedo), float rough, float metal, vec3 emit, float h (relief in metres), float shut (0..1 light that reaches a crevice)
// and may read  vec3 W (world m), vec3 Nw (world normal), vec3 Lp (local m), vec2 U (uv), float px (metres per pixel), vec3 eye (to the camera).
// Detail must fade with px: `keep(px, size)` is 1 while a detail of `size` metres is resolved and 0 before it can alias. No texture files: nothing to
// download, nothing that tiles, the same picture on every machine.
import * as THREE from 'three';
import {NOISE, patch, rep} from '../../../gev2/shader';

export type Uniforms = Record<string, {value: unknown}>;
export type SurfaceSpec = {
  key: string; base?: THREE.MeshPhysicalMaterialParameters; uniforms?: Uniforms; decl?: string; paint: string;
  /** strength of the relief normal */ bump?: number; /** GLSL run on `outgoingLight` / `diffuseColor.a` just before output */ finish?: string;
};
export const SURFACE_LIB = /* glsl */ `
  float keep(float px, float size) { return 1.0 - smoothstep(size * 0.35, size * 1.1, px); }
  float fbm2(vec2 p) { return 0.50 * e2aN2(p) + 0.27 * e2aN2(p * 2.03 + 7.1) + 0.15 * e2aN2(p * 4.1 + 3.7) + 0.08 * e2aN2(p * 8.3 + 1.9); }
  float tile(vec2 p, vec2 size, float joint) { vec2 q = abs(fract(p / size) - 0.5) * size; vec2 d = size * 0.5 - q; float m = min(d.x, d.y); float a = fwidth(p.x) + fwidth(p.y) + 1e-5; return 1.0 - smoothstep(joint * 0.5, joint * 0.5 + a, m); }
  vec2 rot2(vec2 p, float a) { float c = cos(a), s = sin(a); return vec2(c * p.x - s * p.y, s * p.x + c * p.y); }
  /** plane coordinates of the face a normal looks out of: cheap triplanar mapping for boxes */
  vec2 faceUv(vec3 p, vec3 n) { vec3 a = abs(n); return a.y > a.x && a.y > a.z ? p.xz : a.x > a.z ? p.zy : p.xy; }
  vec3 reliefNormal(vec3 n, vec3 p, float h, float k) { vec3 sx = dFdx(p), sy = dFdy(p), r1 = cross(sy, n), r2 = cross(n, sx); float d = dot(sx, r1); return normalize(abs(d) * n - sign(d) * k * (dFdx(h) * r1 + dFdy(h) * r2)); }
`;
export const surface = (s: SurfaceSpec) => {
  const m = new THREE.MeshPhysicalMaterial(s.base ?? {});
  m.name = s.key.split('|')[0];
  return patch(m, `e2ase|${s.key}`, (sh) => {
    Object.assign(sh.uniforms, s.uniforms ?? {});
    const inst = 'mat4 e2aM = modelMatrix;\n  #ifdef USE_INSTANCING\n  e2aM = modelMatrix * instanceMatrix;\n  #endif\n';
    sh.vertexShader = rep('varying vec3 vSW; varying vec3 vSN; varying vec3 vSL; varying vec2 vSU;\n' + sh.vertexShader, '#include <begin_vertex>',
      `#include <begin_vertex>\n  ${inst}  vSW = (e2aM * vec4(position, 1.0)).xyz; vSN = mat3(e2aM) * normal; vSL = position; vSU = uv;`);
    let f = `varying vec3 vSW; varying vec3 vSN; varying vec3 vSL; varying vec2 vSU;\n${NOISE}${SURFACE_LIB}${s.decl ?? ''}\n` + sh.fragmentShader;
    f = rep(f, '#include <map_fragment>', `#include <map_fragment>
      vec3 W = vSW, Nw = normalize(vSN), Lp = vSL; vec2 U = vSU; float px = max(length(dFdx(vSW)), length(dFdy(vSW))); vec3 eye = normalize(cameraPosition - vSW);
      vec3 col = diffuseColor.rgb, emit = vec3(0.0); float rough = roughness, metal = metalness, h = 0.0, shut = 1.0;
      { ${s.paint} }
      diffuseColor.rgb = max(col, vec3(0.0));`);
    f = rep(f, '#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(rough, 0.03, 1.0);');
    f = rep(f, '#include <metalnessmap_fragment>', 'float metalnessFactor = clamp(metal, 0.0, 1.0);');
    f = rep(f, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n      ${s.bump === 0 ? '' : `normal = reliefNormal(normal, -vViewPosition, h, ${(s.bump ?? 1).toFixed(3)});`}`);
    f = rep(f, '#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n      totalEmissiveRadiance += emit;');
    f = rep(f, '#include <aomap_fragment>', '#include <aomap_fragment>\n      reflectedLight.indirectDiffuse *= shut; reflectedLight.directDiffuse *= mix(1.0, shut, 0.45); reflectedLight.indirectSpecular *= shut;');
    if (s.finish) f = rep(f, '#include <opaque_fragment>', `{ ${s.finish} }\n      #include <opaque_fragment>`);
    sh.fragmentShader = f;
  });
};
/** a colour as a GLSL literal in linear light */
export const lit = (hex: string | THREE.Color, k = 1) => { const c = new THREE.Color(hex); return `vec3(${(c.r * k).toFixed(5)}, ${(c.g * k).toFixed(5)}, ${(c.b * k).toFixed(5)})`; };
export const num = (x: number, d = 5) => x.toFixed(d);
