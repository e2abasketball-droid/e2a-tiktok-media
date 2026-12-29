// E2A Sports Engine · what glass and polished floors see in each place, as one function: vec3 envAt(ro, rd, blur) in play metres. Correct place and size of lamps, LED
// and sky for the price of a few lines; players and turf come from the planar mirror (core/renderer/mirror.ts).
import {lit} from '../../core/shaders/surface';
import type {Brand} from '../../branding';
const BOX = 'float hB(vec2 p, vec2 c, vec2 h, float s) { vec2 d = abs(p - c) - h; return (1.0 - smoothstep(-s, s, d.x)) * (1.0 - smoothstep(-s, s, d.y)); }\n';
export const ARENA_DIM = {ribbonX: 8.3, ribbonZ: [0.30, 1.00] as [number, number], boardY: [-2.2, 22.2] as [number, number], lampZ: 9.4, X: 19, Y0: -15, Y1: 35, H: 11.5};
const A = ARENA_DIM, f = (x: number) => x.toFixed(3);
export const arenaMirror = {key: 'arena3', code: BOX + /* glsl */ `
  vec3 envAt(vec3 ro, vec3 rd, float s) {
    vec3 c = mix(vec3(0.030, 0.036, 0.040), vec3(0.008, 0.010, 0.012), smoothstep(-0.1, 0.6, rd.z));
    float tx = ((rd.x > 0.0 ? ${f(A.ribbonX)} : -${f(A.ribbonX)}) - ro.x) / (abs(rd.x) < 1e-4 ? 1e-4 : rd.x);
    if (tx > 0.0) { vec3 p = ro + rd * tx; float b = 0.03 + s * tx; c += hB(p.yz, vec2(10.0, ${f((A.ribbonZ[0] + A.ribbonZ[1]) / 2)}), vec2(13.0, ${f((A.ribbonZ[1] - A.ribbonZ[0]) / 2)}), b) * mix(vec3(0.02, 0.16, 0.24), vec3(0.55, 0.56, 0.56), step(0.75, fract(p.y / 6.5)));
      vec2 q = vec2(p.y * 1.7, p.z * 1.6); c += hB(p.yz, vec2(10.0, 2.9), vec2(13.0, 1.7), 0.4 + b) * vec3(0.045, 0.042, 0.040) * (0.4 + 1.2 * e2aN2(q)); }
    float ty = ((rd.y > 0.0 ? ${f(A.boardY[1])} : ${f(A.boardY[0])}) - ro.y) / (abs(rd.y) < 1e-4 ? 1e-4 : rd.y);
    if (ty > 0.0) { vec3 p = ro + rd * ty; float b = 0.03 + s * ty; c += hB(p.xz, vec2(0.0, 0.55), vec2(5.4, 0.42), b) * mix(vec3(0.02, 0.16, 0.24), vec3(0.6), step(0.5, fract(p.x / 5.4 + 0.25))); }
    if (rd.z > 0.02) { float tz = (${f(A.lampZ)} - ro.z) / rd.z; vec3 p = ro + rd * tz; float b = 0.03 + s * tz;
      for (int i = 0; i < 5; i++) for (int j = 0; j < 2; j++) c += hB(p.xy, vec2(j == 0 ? -4.6 : 4.6, 2.0 + 4.0 * float(i)), vec2(0.75, 0.30), b) * vec3(6.4, 6.3, 6.0) * min(1.0, 0.25 / b); }
    return c; }`};
export const skyMirror = {key: 'sky3', code: /* glsl */ `
  vec3 skyAt(vec3 rd, float clouds) { float y = clamp(rd.z, 0.0, 1.0); vec3 c = mix(vec3(0.80, 0.90, 0.97), vec3(0.10, 0.28, 0.62), pow(y, 0.50));
    vec3 sun = normalize(vec3(7.5, -5.0, 10.5)); float a = max(dot(rd, sun), 0.0); c += vec3(1.0, 0.86, 0.62) * (0.22 * pow(a, 10.0) + 0.6 * pow(a, 180.0));
    if (clouds > 0.0 && rd.z > 0.01) { vec2 p = rd.xy / (rd.z + 0.12) * 0.75 + vec2(3.1, 1.7); float d = 0.0, k = 0.5; vec2 q = p; for (int i = 0; i < 5; i++) { d += k * e2aN2(q); q = q * 2.07 + 5.3; k *= 0.5; } float m = smoothstep(0.50, 0.78, d) * smoothstep(0.02, 0.22, rd.z); vec3 cc = mix(vec3(0.72, 0.78, 0.84), vec3(1.25, 1.22, 1.16), smoothstep(0.45, 0.95, d + 0.25 * a)); c = mix(c, cc, m * clouds); }
    return c; }
  vec3 envAt(vec3 ro, vec3 rd, float s) { if (rd.z > 0.0) { float az = atan(rd.x, rd.y); float hill = 0.075 + 0.10 * e2aN2(vec2(az * 5.0, 1.0)) + 0.05 * e2aN2(vec2(az * 19.0, 4.0)); vec3 k = skyAt(rd, 0.8); return mix(vec3(0.055, 0.085, 0.040) * (0.6 + 0.9 * e2aN2(vec2(az * 40.0, rd.z * 60.0))), k, smoothstep(hill - 0.01, hill + 0.01, rd.z)); } return vec3(0.16, 0.17, 0.16); }`};
export const studioMirror = (b: Brand) => ({key: `studio3|${b.colors.primary}|${b.colors.signal}`, code: BOX + /* glsl */ `
  vec3 envAt(vec3 ro, vec3 rd, float s) { vec3 c = mix(vec3(0.010, 0.022, 0.030), vec3(0.002, 0.004, 0.006), smoothstep(-0.05, 0.5, rd.z));
    if (rd.z > 0.02) { float tz = (9.0 - ro.z) / rd.z; vec3 p = ro + rd * tz; float b = 0.05 + s * tz; c += (hB(p.xy, vec2(-3.4, 10.0), vec2(0.10, 9.0), b) + hB(p.xy, vec2(3.4, 10.0), vec2(0.10, 9.0), b)) * vec3(3.4, 3.7, 3.9) * min(1.0, 0.10 / b); }
    float r = max(length(rd.xy), 1e-3), t = 26.0 / r; float z = ro.z + rd.z * t; c += ${lit(b.colors.signal, 0.35)} * exp(-pow((z - 0.6) / 0.5, 2.0)); return c; }`});
