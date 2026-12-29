// E2A Padel Studio V2: what a mirror in this hall would see (LED ribbons, boards, roof lights, lamps of the court), written as one function.
// Glass walls and the polished floor use it: true reflections at the right place for the price of a few lines, no second render.
export const ARENA = {ribbonX: 8.05, ribbonZ: [0.42, 0.98] as [number, number], boardY: [-1.6, 21.6] as [number, number], roof: 9.88};
export const HALL_GLSL = /* glsl */ `
  float hBox(vec2 p, vec2 c, vec2 h, float s) { vec2 d = abs(p - c) - h; return (1.0 - smoothstep(-s, s, d.x)) * (1.0 - smoothstep(-s, s, d.y)); }
  /** ro, rd in play metres (x across, y along, z up); s = blur of the mirror (metres at the hit per metre of way) */
  vec3 hallAt(vec3 ro, vec3 rd, float s) {
    vec3 c = mix(vec3(0.006, 0.026, 0.038), vec3(0.003, 0.009, 0.013), smoothstep(-0.1, 0.7, rd.z));
    float tx = ((rd.x > 0.0 ? ${ARENA.ribbonX.toFixed(2)} : -${ARENA.ribbonX.toFixed(2)}) - ro.x) / (abs(rd.x) < 1e-4 ? 1e-4 : rd.x);
    if (tx > 0.0) { vec3 p = ro + rd * tx; float b = 0.03 + s * tx; float on = hBox(p.yz, vec2(10.0, ${((ARENA.ribbonZ[0] + ARENA.ribbonZ[1]) / 2).toFixed(3)}), vec2(12.0, ${((ARENA.ribbonZ[1] - ARENA.ribbonZ[0]) / 2).toFixed(3)}), b);
      c += on * vec3(0.004, 0.105, 0.170) + hBox(p.yz, vec2(10.0, ${(ARENA.ribbonZ[0] - 0.03).toFixed(3)}), vec2(12.0, 0.03), b) * vec3(0.95, 0.13, 0.0);
      c += hBox(p.yz, vec2(10.0, 2.4), vec2(12.0, 1.3), 0.5 + b) * vec3(0.010, 0.018, 0.024); }
    float ty = ((rd.y > 0.0 ? ${ARENA.boardY[1].toFixed(2)} : ${ARENA.boardY[0].toFixed(2)}) - ro.y) / (abs(rd.y) < 1e-4 ? 1e-4 : rd.y);
    if (ty > 0.0) { vec3 p = ro + rd * ty; float b = 0.03 + s * ty; c += hBox(p.xz, vec2(0.0, 0.52), vec2(4.8, 0.40), b) * vec3(0.004, 0.120, 0.190) + hBox(p.xz, vec2(0.0, 0.11), vec2(4.8, 0.035), b) * vec3(0.95, 0.13, 0.0); }
    if (rd.z > 0.02) {
      float tz = (${ARENA.roof.toFixed(2)} - ro.z) / rd.z; vec3 p = ro + rd * tz; float b = 0.02 + s * tz;
      for (int i = 0; i < 6; i++) { float y = -6.4 + 7.0 * float(i); for (int j = 0; j < 4; j++) { float x = j == 0 ? -11.0 : j == 1 ? -4.2 : j == 2 ? 4.2 : 11.0; c += hBox(p.xy, vec2(x, y), vec2(1.3, 0.07), b) * vec3(3.0, 3.3, 3.5) * min(1.0, 0.07 / b); } }
      float tl = (6.11 - ro.z) / rd.z; if (tl > 0.0 && s < 0.015) { vec3 q = ro + rd * tl; float bl = 0.02 + s * tl; for (int k = 0; k < 4; k++) { vec2 l = vec2(k < 2 ? -4.47 : 4.47, mod(float(k), 2.0) < 0.5 ? 3.0 : 17.0); c += hBox(q.xy, l, vec2(0.27, 0.21), bl) * vec3(8.6, 8.9, 9.0) * min(1.0, 0.2 / bl); } }
    }
    return c;
  }
`;
