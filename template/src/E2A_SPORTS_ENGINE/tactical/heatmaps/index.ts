// Heatmap: time spent on every spot of the court, taken from the real positions of the play, spread with a Gaussian and drawn in five steps with contour lines.
import * as THREE from 'three';
import {FLAT, paint, quad} from '../draw';
export const heat = (place: (id: string, t: number) => readonly number[], ids: string[], from: number, to: number, cool: string, hot: string, radius = 0.55) => {
  const W = 80, H = 160, a = new Float32Array(W * H), N = Math.max(2, Math.round((to - from) * 60)); let max = 0;
  for (const id of ids) for (let i = 0; i < N; i++) { const p = place(id, from + ((to - from) * i) / (N - 1)), cx = ((p[0] + 5) / 10) * W, cy = (p[1] / 20) * H, r = Math.ceil((radius * 3 * W) / 10); for (let y = Math.max(0, Math.floor(cy) - r); y < Math.min(H, cy + r); y++) for (let x = Math.max(0, Math.floor(cx) - r); x < Math.min(W, cx + r); x++) { const d2 = (((x + 0.5 - cx) * 10) / W) ** 2 + (((y + 0.5 - cy) * 20) / H) ** 2; a[y * W + x] += Math.exp(-d2 / (2 * radius * radius)); } }
  for (const v of a) max = Math.max(max, v);
  const b = new Uint8Array(W * H * 4); a.forEach((v, i) => { b[i * 4] = Math.round((255 * v) / max); b[i * 4 + 3] = 255; });
  const t = new THREE.DataTexture(b, W, H); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
  const m = paint(`vec2 uv = vec2(vQ.x / 10.0 + 0.5, vQ.y / 20.0 + 0.5); float v = texture2D(uT, uv).r * uG; float s = v * 5.0, w = fwidth(s) + 1e-4; float step_ = (floor(s) + smoothstep(0.5 - w, 0.5 + w, fract(s) * 0.0 + fract(s))) / 5.0; float iso = 1.0 - smoothstep(0.0, 1.6 * w, abs(fract(s + 0.5) - 0.5));
    vec3 cold = uCold, warm = uC; c = mix(cold, warm, smoothstep(0.30, 0.75, v)); c = mix(c, vec3(1.0, 0.95, 0.86), 0.55 * smoothstep(0.80, 1.0, v)); float in_ = smoothstep(0.06, 0.16, v); a = in_ * (0.20 + 0.46 * v + 0.40 * iso * step(0.15, v));`, {uT: {value: t}, uG: {value: 1}, uCold: {value: new THREE.Color(cool)}}, FLAT, 'uniform sampler2D uT; uniform float uG; uniform vec3 uCold;\n');
  m.uniforms.uC.value = new THREE.Color(hot); m.uniforms.uK.value = 1.25; const o = new THREE.Mesh(quad(10, 20), m); o.position.set(0, 0.009, -10); o.renderOrder = 2; return {o, m};
};
