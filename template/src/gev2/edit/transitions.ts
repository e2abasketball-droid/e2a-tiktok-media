// E2A Graphics Engine V2 · editing layer: transitions. Each one is a small GLSL function `vec3 tr(vec2 u, float p)` over the two pictures
// A (leaves) and B (arrives), in linear light. The compositor evaluates it several times inside the shutter of every frame, so whatever
// moves gets a real motion blur, not a filter. `why` = the reason to use it; without a reason the right cut is a hard cut.
//   u  0..1, y up      p  progress 0..1      a(u) b(u)  the pictures (mirrored outside of the frame)      asp  width / height
import type * as THREE from 'three';
import {INK} from './design';

export type P2 = [number, number];
export type Side = {/** play point in metres -> picture coordinates (0..1, y up) */ uv: (p: [number, number, number]) => P2; ball?: {uv: P2; /** radius in frame widths */ r: number}; player: (id: string, z?: number) => P2 | undefined; rim: P2; tilt: number};
export type TCtx = {W: number; H: number; a: Side; b: Side; p: number; /** big letters: R = fill, G = outline */ text: (s: string) => {tex: THREE.Texture; asp: number; solid: P2}; mask: (id: string) => THREE.Texture | null; logo: () => {tex: THREE.Texture; asp: number} | null; wood: () => THREE.Texture | null};
export type U = {T?: THREE.Texture | null; N?: THREE.Texture | null; u0?: number[]; u1?: number[]; u2?: number[]};
export type Transition = {frames: number; why: string; /** samples inside the shutter */ shutter?: number; /** part of the frame time the shutter is open */ open?: number; /** picture A stops at the first frame of the transition */ freeze?: boolean; glsl: string; set?: (c: TCtx, a: any) => U};

export const GLSL = /* glsl */ `
  varying vec2 vUv;
  uniform sampler2D A, B, T, N; uniform float P, dp, asp, seed; uniform vec4 u0, u1, u2; uniform vec3 navy, gold, goldL, white;
  const float PI = 3.14159265;
  vec3 lin(vec3 c){ return pow(max(c, vec3(0.0)), vec3(2.2)); }
  vec3 dsp(vec3 c){ return pow(clamp(c, 0.0, 1.0), vec3(1.0 / 2.2)); }
  vec2 mir(vec2 u){ vec2 m = mod(u, 2.0); return mix(m, 2.0 - m, step(1.0, m)); }
  vec3 a(vec2 u){ return lin(texture2D(A, mir(u)).rgb); }
  vec3 b(vec2 u){ return lin(texture2D(B, mir(u)).rgb); }
  float ign(vec2 q){ return fract(52.9829189 * fract(dot(q, vec2(0.06711056, 0.00583715)))); }
  float h1(float x){ return fract(sin(x * 127.1) * 43758.5453); }
  float c01(float x){ return clamp(x, 0.0, 1.0); }
  float io(float x){ x = c01(x); return x < 0.5 ? 4.0 * x * x * x : 1.0 - pow(2.0 - 2.0 * x, 3.0) * 0.5; }
  float eo(float x){ x = c01(x); return 1.0 - pow(1.0 - x, 3.0); }
  float ei(float x){ x = c01(x); return x * x * x; }
  vec2 wide(vec2 d){ return d * vec2(1.0, 1.0 / asp); }            // to frame widths
  float line(float d, float w){ return 1.0 - smoothstep(w * 0.5, w * 0.5 + 0.0016, abs(d)); }
`;
export const MAIN = (shutter: number, open = 0.6) => /* glsl */ `
  void main(){
    vec3 c = vec3(0.0); float j = ign(gl_FragCoord.xy + seed);
    for (int i = 0; i < ${shutter}; i++) c += tr(vUv, c01(P + ((float(i) + j) / ${shutter}.0 - 0.5) * ${(shutter > 1 ? open : 0).toFixed(2)} * dp));
    c = dsp(c / ${shutter}.0);
    gl_FragColor = vec4(c + (ign(gl_FragCoord.yx + seed) - 0.5) / 255.0, 1.0);
  }`;

const ballOf = (s: Side) => (s.ball ? [...s.ball.uv, Math.max(0.012, s.ball.r), 0] : [0.5, 0.5, 0.03, 0]);
const point = (s: Side, on: any, z = 1.1): P2 => (Array.isArray(on) ? (on.length === 2 ? [on[0], on[1]] : s.uv(on as [number, number, number])) : on === 'ball' ? s.ball?.uv ?? [0.5, 0.5] : on === 'rim' ? s.rim : typeof on === 'string' ? s.player(on, z) ?? [0.5, 0.5] : [0.5, 0.5]);

export const TRANSITIONS: Record<string, Transition> = {
  goldSweep: {frames: 12, shutter: 14, why: 'the good news: the same action, one step further (advantage found, answer shown)', glsl: /* glsl */ `
    vec3 tr(vec2 u, float p){
      float w = u.x + (u.y - 0.5) * 0.30, e = mix(-0.42, 1.42, mix(p, io(p), 0.55)), d = w - e;
      float lens = exp(-d * d / 0.010) * 0.022;                       // the pictures bend under the light
      vec3 c = mix(b(u - vec2(lens, 0.0)), a(u + vec2(lens, 0.0)), smoothstep(-0.006, 0.006, d));
      float core = exp(-d * d / 0.00016), halo = exp(-abs(d) / 0.050), tail = d < 0.0 ? exp(d / 0.20) : 0.0;
      c = c * (1.0 + 0.5 * halo) + goldL * (1.9 * core + 0.34 * halo + 0.10 * tail);
      return c + goldL * 0.5 * line(d - 0.085, 0.003) + goldL * 0.22 * line(d - 0.115, 0.0016);
    }`},
  worldShift: {frames: 45, shutter: 1, why: 'one moment, two worlds: the game becomes the practice court round the player who made the mistake (shot B carries `front`; both shots: same play second, same camera)', glsl: /* glsl */ `
    vec3 tr(vec2 u, float p){ vec3 k = texture2D(B, u).rgb; return k.r > 0.992 && k.g < 0.008 && k.b > 0.992 ? a(u) : b(u); }`},
  navyCurtain: {frames: 14, shutter: 16, why: 'new chapter: the subject changes, the eye rests on navy for two frames (args.logo: identity version)', set: (c, a) => { const l = a.logo ? c.logo() : null; return {T: l?.tex, u0: [l ? 1 : 0, l?.asp ?? 1, 0.46, 0]}; }, glsl: /* glsl */ `
    vec3 tr(vec2 u, float p){
      float w = u.x + (u.y - 0.5) * 0.24, L = mix(-0.18, 1.22, io(p / 0.62)), R = mix(-0.18, 1.22, io((p - 0.38) / 0.62));
      vec3 A1 = a(u - vec2(0.10 * io(p / 0.62), 0.0)) * (1.0 - 0.55 * exp(-max(0.0, w - L) / 0.06)), B1 = b(u + vec2(0.10 * (1.0 - io((p - 0.38) / 0.62)), 0.0)) * (1.0 - 0.55 * exp(-max(0.0, R - w) / 0.06));
      vec2 q = wide(u - vec2(0.5, 0.5)); float r = length(q - vec2(0.0, -0.62));
      vec3 N1 = navy * (0.72 + 0.5 * exp(-dot(q, q) / 0.35)) + gold * 0.030 * (line(r - 0.74, 0.004) + line(length(q - vec2(0.0, 0.10)) - 0.27, 0.003) + line(length(q - vec2(0.0, 0.10)) - 0.285, 0.0016)) * (1.0 - u0.x);
      if (u0.x > 0.5) { vec2 t = q / vec2(u0.z, u0.z / u0.y) + 0.5; if (t.x > 0.0 && t.x < 1.0 && t.y > 0.0 && t.y < 1.0) { vec4 l = texture2D(T, t); N1 = mix(N1, lin(l.rgb), l.a); } }
      vec3 c = w > L ? A1 : w < R ? B1 : N1;
      c = mix(c, goldL, line(w - L, 0.007) + line(w - R, 0.007));
      return mix(c, gold, 0.75 * (line(w - L + 0.022, 0.0022) + line(w - R - 0.022, 0.0022)));
    }`},
  courtLine: {frames: 13, shutter: 14, open: 0.32, why: 'the action moves to another area of the floor: the three-point line itself opens the next picture', set: (c, a) => { const m = point(c.a, a.at ?? 'rim', 0); return {u0: [m[0], Math.max(-0.1, Math.min(1.1, m[1])), c.a.tilt, 0]}; }, glsl: /* glsl */ `
    vec3 tr(vec2 u, float p){
      float q = mix(p, io(p), 0.6), sq = mix(u0.z, 1.0, smoothstep(0.35, 1.0, q)), R = 0.02 + 2.35 * q * q * mix(1.0, 1.1, q);
      vec2 d = wide(u - u0.xy); d.y /= sq; float r = length(d) - R, th = 0.016 + 0.02 * q;
      vec3 c = r > 0.0 ? a(u) * (1.0 - 0.4 * exp(-r / 0.05)) : b(u) * (1.0 - 0.45 * exp(r / 0.05));
      c = mix(c, white * 0.92, 1.0 - smoothstep(th * 0.5, th * 0.5 + 0.0025, abs(r + th * 0.5)));
      return mix(c, goldL, line(r + th * 2.1, 0.0045));
    }`},
  ballMatch: {frames: 14, shutter: 18, why: 'the ball connects both shots: same ball, other angle or other play', set: (c, a) => ({u0: ballOf(c.a), u1: ballOf(c.b), u2: [a.zoom ?? 1.7, 0, 0, 0]}), glsl: /* glsl */ `
    // a picture with zoom z >= 1 still covers the frame when the ball stands at m: the path bends as far as that needs
    vec2 cover(vec2 m, vec2 ball, float z){ return clamp(m, 1.0 - z * (1.0 - ball), z * ball); }
    vec3 tr(vec2 u, float p){
      float q = io(p), r = exp(mix(log(u0.z), log(u1.z), q)) * (1.0 + u2.x * pow(sin(PI * p), 1.5)), za = max(1.0, r / u0.z), zb = max(1.0, r / u1.z);
      vec2 way = mix(u0.xy, u1.xy, q), ma = cover(way, u0.xy, za), m = mix(ma, cover(way, u1.xy, zb), smoothstep(0.22, 0.50, p));
      float k = length(wide(u - m)), open = ei((p - 0.24) / 0.76), R = r * 1.02 * smoothstep(0.20, 0.34, p) + 2.4 * open * open;
      vec3 ca = a(u0.xy + (u - ma) / za), cb = b(u1.xy + (u - m) / zb);
      vec3 c = mix(cb, ca * (1.0 - 0.35 * smoothstep(0.1, 0.5, p)), smoothstep(-0.0016, 0.0016, k - R));
      float w = 0.004 + 0.008 * open; return mix(c, goldL, line(k - R, w) * smoothstep(0.18, 0.30, p) * (1.0 - smoothstep(0.8, 1.0, p)));
    }`},
  whip: {frames: 10, shutter: 28, why: 'same moment, other place: the head turns to the weak side (dir 1 = to the right, -1 = to the left)', set: (_c, a) => ({u0: [a.dir ?? 1, a.strip ?? 2.1, 0, 0]}), glsl: /* glsl */ `
    // a strip: picture A, streaks of its edge that become the edge of B, picture B. Nothing is mirrored, no body appears twice
    vec2 on(float k, float y){ return vec2(u0.x > 0.0 ? k : 1.0 - k, y); }
    vec3 tr(vec2 u, float p){
      float D = u0.y, X = D * io(p) + (u0.x > 0.0 ? u.x : 1.0 - u.x), y = u.y + 0.010 * sin(PI * p), g = 0.42 * fract(p * 173.31);
      if (X < 1.0) return a(on(X, y));
      if (X > D) return b(on(X - D, y));
      return mix(a(on(1.0 - g, y)), b(on(g, y)), smoothstep(1.0, D, X));
    }`},
  depthPush: {frames: 12, shutter: 16, why: 'from the whole to the detail: we go in', set: (c, a) => ({u0: [...point(c.a, a.at, 1.1), 0, 0], u1: [...point(c.b, a.to), 0, 0]}), glsl: /* glsl */ `
    vec3 tr(vec2 u, float p){
      float q = io(p), par = mix(1.30, 0.80, u.y);                    // the floor (near) passes faster than the stands (far)
      vec2 ca = u0.xy, cb = u1.xy; float za = 1.0 / (1.0 + 2.6 * q * par), zb = 1.0 + 0.55 * (1.0 - q) * par;
      // the next picture opens where we are heading, the first one flies past at the sides
      float R = mix(-0.30, 2.1, pow(c01((p - 0.26) / 0.52), 1.4)), k = 1.0 - smoothstep(R - 0.05 - 0.22 * p, R + 0.05, length(wide(u - ca)));
      return mix(a(ca + (u - ca) * za) * (1.0 - 0.3 * smoothstep(0.2, 0.6, p)), b(cb + (u - cb) * zb), k);
    }`},
  focusShift: {frames: 14, shutter: 1, why: 'the thought changes, not the place: one idea goes out of focus, the next one arrives sharp', glsl: /* glsl */ `
    vec3 tr(vec2 u, float p){
      float s = sin(PI * p), R = 0.046 * s * s, phi = ign(gl_FragCoord.xy) * 6.2831853, k = smoothstep(0.34, 0.66, p); vec3 c = vec3(0.0); float w = 0.0;
      for (int i = 0; i < 56; i++) { float f = sqrt((float(i) + 0.5) / 56.0), t = float(i) * 2.39996323 + phi; vec2 o = vec2(cos(t), sin(t) * asp) * f * R;
        vec2 v = (u - 0.5) * (1.0 - 0.035 * s) + 0.5 + o; vec3 q = mix(a(v), b(v), k); float g = 1.0 + 5.0 * smoothstep(0.35, 0.9, max(q.r, max(q.g, q.b))) * s; c += q * g; w += g; }
      return c / w;
    }`},
  freezeFlash: {frames: 12, shutter: 1, freeze: true, why: 'remember this picture: a photograph is taken, the lesson starts from it. One flash, never two', glsl: /* glsl */ `
    vec3 tr(vec2 u, float p){
      float f = p < 0.16 ? p / 0.16 : exp(-(p - 0.16) * 6.5), k = smoothstep(0.16, 0.46, p), s = 1.0 + 0.05 * eo(p);
      vec3 ca = a((u - 0.5) / s + 0.5); float l = dot(ca, vec3(0.2126, 0.7152, 0.0722)); ca = mix(ca, vec3(l) * vec3(1.06, 1.0, 0.90), 0.55 * smoothstep(0.0, 0.2, p));
      vec3 c = mix(ca, b((u - 0.5) / (1.0 + 0.04 * (1.0 - eo(p))) + 0.5), k);
      vec2 q = abs(u - 0.5) * vec2(1.0, 1.0 / asp); float fr = max(q.x - 0.5 + 0.030, q.y - 0.5 / asp + 0.030);
      c = c * (1.0 + 0.9 * f) + vec3(1.0, 0.93, 0.80) * 0.46 * f;
      return mix(c, goldL, line(fr, 0.004) * (1.0 - k));
    }`},
  jersey: {frames: 14, shutter: 10, why: 'introduces one player: we enter the next shot through his number (args.num)', set: (c, a) => { const t = c.text(String(a.num ?? '15')); return {T: t.tex, u0: [t.solid[0], t.solid[1], t.asp, a.size ?? 0.40]}; }, glsl: /* glsl */ `
    vec3 tr(vec2 u, float p){
      float s = exp(pow(c01((p - 0.22) / 0.78), 2.1) * 4.6), h = u0.w; vec2 size = vec2(h * u0.z / asp, h), c0 = 0.5 + (u0.xy - 0.5) * size;
      vec2 t = u0.xy + (u - mix(c0, vec2(0.5), smoothstep(0.3, 1.0, p))) / size / s; vec3 m = t.x > 0.0 && t.x < 1.0 && t.y > 0.0 && t.y < 1.0 ? texture2D(T, t).rgb : vec3(0.0);
      float rise = smoothstep(0.0, 0.02, eo(p / 0.24) * 1.04 - t.y); vec3 c = a(u) * (1.0 - 0.62 * smoothstep(0.0, 0.25, p));
      c = mix(c, goldL, smoothstep(0.35, 0.65, m.g) * rise * (1.0 - smoothstep(0.38, 0.60, p)));   // the outline is a line, never a wall
      return mix(c, b((u - 0.5) * (1.0 + 0.10 * (1.0 - eo(p))) + 0.5), smoothstep(0.4, 0.6, m.r) * rise);
    }`},
  typeWipe: {frames: 14, shutter: 10, open: 0.34, why: 'a headline turns the page (args.text, one or two words)', set: (c, a) => { const t = c.text(String(a.text ?? 'READ').toUpperCase()); return {T: t.tex, u0: [t.asp, a.width ?? 0.84, 0, 0]}; }, glsl: /* glsl */ `
    vec3 tr(vec2 u, float p){
      float w = u0.y, h = w * asp / u0.x; if (h > 0.24) { w *= 0.24 / h; h = 0.24; }
      float e = mix(-h - 0.03, 1.02, p + 0.105 * sin(2.0 * PI * p)), d = u.y - e;       // slow in the middle, where it is read
      vec3 c = d > 0.0 ? a(u) * (1.0 - 0.50 * exp(-max(0.0, d - h * 0.2) / 0.10)) : b(u + vec2(0.0, 0.10 * (1.0 - eo(p)))) * (1.0 - 0.35 * exp(d / 0.03));
      vec2 t = vec2((u.x - 0.0667) / w, (d - 0.012) / h);
      if (t.x > 0.0 && t.x < 1.0 && t.y > 0.0 && t.y < 1.0) c = mix(c, white, smoothstep(0.4, 0.6, texture2D(T, t).r));
      return mix(c, goldL, line(d, 0.0032));
    }`},
  playerMask: {frames: 14, shutter: 12, why: 'the next picture is what this player sees or causes: his silhouette opens it (args.id)', set: (c, a) => ({T: c.mask(a.id ?? 'O1'), u0: [...(c.a.player(a.id ?? 'O1', a.z ?? 1.18) ?? [0.5, 0.5]), a.scale ?? 26, 0]}), glsl: /* glsl */ `
    float M(vec2 u){ return u.x > 0.0 && u.x < 1.0 && u.y > 0.0 && u.y < 1.0 ? texture2D(T, u).r : 0.0; }
    vec3 tr(vec2 u, float p){
      float q = pow(c01((p - 0.16) / 0.84), 1.9), s = exp(q * log(u0.z)); vec2 c0 = mix(u0.xy, vec2(0.5), smoothstep(0.3, 1.0, p) * 0.9), t = u0.xy + (u - c0) / s;
      float m = M(t), k = smoothstep(0.42, 0.58, m), o = 0.0; for (int i = 0; i < 8; i++) { float g = float(i) * 0.785398; o = max(o, M(t + vec2(cos(g), sin(g) * asp) * 0.0042)); }
      vec3 c = a(u) * (1.0 - 0.60 * smoothstep(0.0, 0.3, p)); c = mix(c, goldL, smoothstep(0.42, 0.58, o) * smoothstep(0.0, 0.14, p));
      return mix(c, mix(goldL, b((u - 0.5) * (1.0 + 0.12 * (1.0 - eo(p))) + 0.5), smoothstep(0.04, 0.16, p)), k * smoothstep(0.0, 0.10, p));
    }`},
  woodGrain: {frames: 14, shutter: 1, why: 'time passes on the same floor: board by board (practice, next possession, before and after)', set: (c) => ({N: c.wood()}), glsl: /* glsl */ `
    vec3 tr(vec2 u, float p){
      vec2 q = vec2(u.x * 0.62 + 0.13, u.y / asp * 0.31); vec3 n = texture2D(N, q).rgb; float board = floor(u.x * 11.0), row = floor(u.y / asp * 1.1 + h1(board) * 1.7);
      float th = 0.05 + 0.90 * (0.36 * h1(board * 3.1 + row * 17.3 + 2.0) + 0.06 * (n.g * 1.4 - 0.2) + 0.58 * u.y), d = p * 1.12 - 0.05 - th, k = smoothstep(-0.012, 0.012, d);   // laid from the near side of the floor to the far one
      float seam = smoothstep(0.012, 0.0, abs(fract(u.x * 11.0) - 0.5) - 0.488);
      vec3 c = mix(a(u), b(u), k); c += goldL * 0.55 * exp(-d * d / 0.0007) * (0.55 + 0.45 * n.g); return c * (1.0 - 0.35 * (1.0 - seam) * exp(-d * d / 0.02));
    }`},
  perspective: {frames: 10, shutter: 18, why: 'cut on action: the camera jumps to the other side while the same movement goes on (dir)', set: (c, a) => ({u0: [...point(c.a, a.at ?? 'ball'), a.dir ?? 1, 0], u1: [...point(c.b, a.to ?? 'ball'), 0, 0]}), glsl: /* glsl */ `
    vec2 turn(vec2 u, vec2 c, float g, float z){ vec2 q = wide(u - c) / z; float d = 1.25, x = q.x * d / max(0.22, d * cos(g) - q.x * sin(g)), s = (d + x * sin(g)) / d; return c + vec2(x, q.y * s) * vec2(1.0, asp); }
    vec3 tr(vec2 u, float p){
      if (p < 0.5) { float k = ei(p * 2.0); return a(turn(u, u0.xy, -1.02 * u0.z * k, 1.0 + 0.55 * k)); }
      float k = ei(2.0 - 2.0 * p); return b(turn(u, u1.xy, 1.02 * u0.z * k, 1.0 + 0.55 * k));
    }`},
  speedRamp: {frames: 8, shutter: 18, why: 'dead time: play accelerates, jumps over what teaches nothing and lands on the next useful second (the time maps of both shots are ramped too)', set: (c, a) => ({u0: [...point(c.a, a.at ?? 'ball'), 0, 0], u1: [...point(c.b, a.to ?? 'ball'), 0, 0]}), glsl: /* glsl */ `
    vec3 tr(vec2 u, float p){
      if (p < 0.5) return a(u0.xy + (u - u0.xy) / (1.0 + 0.55 * ei(p * 2.0)));
      return b(u1.xy + (u - u1.xy) / (1.0 - 0.26 * ei(2.0 - 2.0 * p)));
    }`},
};
export const FRAMES: Record<string, number> = Object.fromEntries(Object.entries(TRANSITIONS).map(([k, t]) => [k, t.frames]));
export const COLOURS = {navy: INK.navy, gold: INK.gold, goldL: INK.goldLight, white: INK.white};
