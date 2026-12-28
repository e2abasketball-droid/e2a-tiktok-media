// E2A Graphics Engine V2: frame pipeline. Pure function of the frame (no temporal accumulation across frames):
//   shadows -> planar reflection (mirrored camera, blur grows with the distance from the floor) -> HDR beauty (MSAA) -> AO (N8AO)
//   -> optional gather DOF -> bloom -> exposure, tone map, grade, vignette, grain.  CINEMATIC_GL accumulates sub-frames
//   (motion blur over the shutter + sub-pixel anti-aliasing + true lens blur) before the same finishing pass.
import * as THREE from 'three';
import {FullScreenQuad} from 'three/examples/jsm/postprocessing/Pass.js';
// @ts-expect-error n8ao ships no types
import {N8AOPass} from 'n8ao';

export type Tier = {
  id: string; ss: number; msaa: number; shadowMap: number; blocker: number; taps: number; reflect: number; ao: false | {samples: number; denoise: number; half: boolean};
  bloom: number; dof: 'off' | 'gather'; sub: number; shutter: number; crowd: number; anisotropy: number;
  /** V3 ULTRA: the sub-frames share the expensive passes. Each sub-frame draws the HDR beauty only (shadows too unless `shareShadow`); the floor mirror is drawn once (first sub-frame)
   *  and AO once, on the mean of the sub-frames with the depth of the middle one (it goes last) */
  share?: boolean;
  /** with `share`: the shadow maps are drawn for the first sub-frame only */
  /** V3 round 3 (ULTRA_ADAPT): the number of sub-frames follows the measured screen motion of the frame (World.adapt): about `px` pixels of a 1080 px wide
   *  frame between two sub-frames, `min`..`max` sub-frames; past `max` the shutter closes instead, so a fast camera turn never shows separate copies */
  adapt?: {px: number; min: number; max: number};
  shareShadow?: boolean;
};
export const TIERS: Record<'DEVELOPMENT' | 'PRODUCTION' | 'CINEMATIC_GL' | 'ULTRA' | 'ULTRA_ADAPT', Tier> = {
  /** motion and camera checks */
  DEVELOPMENT: {id: 'DEVELOPMENT', ss: 0.6, msaa: 4, shadowMap: 1024, blocker: 6, taps: 10, reflect: 0.25, ao: false, bloom: 4, dof: 'off', sub: 1, shutter: 0, crowd: 0.6, anisotropy: 4},
  /** default for finished reels */
  PRODUCTION: {id: 'PRODUCTION', ss: 1, msaa: 4, shadowMap: 2048, blocker: 10, taps: 20, reflect: 0.5, ao: {samples: 16, denoise: 8, half: true}, bloom: 6, dof: 'gather', sub: 1, shutter: 0, crowd: 1, anisotropy: 8},
  /** hero shots: 12 sub-frames over a 180 degree shutter, lens blur by sampling the aperture */
  CINEMATIC_GL: {id: 'CINEMATIC_GL', ss: 1, msaa: 4, shadowMap: 3072, blocker: 12, taps: 24, reflect: 0.5, ao: {samples: 16, denoise: 8, half: true}, bloom: 6, dof: 'gather', sub: 12, shutter: 0.5, crowd: 1, anisotropy: 8},
  /** V3: real motion blur a night can pay for (opt-in, `--tier ULTRA`): 5 jittered sub-frames over a 126 degree shutter (0.35: at 0.5 a sprinting head shows
   *  copies with only 5 samples) that share shadow maps, floor mirror and AO. No MSAA: the 5 jittered sub-frames are the anti-aliasing (same edges as MSAA 4 by eye) */
  /** V3 round 3 (opt-in, `--tier ULTRA_ADAPT`): ULTRA whose sub-frame count (4..8) and shutter follow the screen motion, so slow shots cost less and fast ones show no copies */
  ULTRA_ADAPT: {id: 'ULTRA_ADAPT', ss: 1, msaa: 0, shadowMap: 2048, blocker: 10, taps: 20, reflect: 0.5, ao: {samples: 16, denoise: 8, half: true}, bloom: 6, dof: 'gather', sub: 5, shutter: 0.35, crowd: 1, anisotropy: 8, share: true, shareShadow: true, adapt: {px: 2, min: 4, max: 8}},
  ULTRA: {id: 'ULTRA', ss: 1, msaa: 0, shadowMap: 2048, blocker: 10, taps: 20, reflect: 0.5, ao: {samples: 16, denoise: 8, half: true}, bloom: 6, dof: 'gather', sub: 5, shutter: 0.35, crowd: 1, anisotropy: 8, share: true, shareShadow: true},
};

export type Grade = {exposure: number; tone: 'filmic' | 'neutral' | 'agx'; contrast: number; sat: number; lift: [number, number, number]; gamma: [number, number, number]; gain: [number, number, number];
  shadowTint: string; highTint: string; split: number; vignette: number; grain: number; bloom: number; bloomThr: number; sharpen?: number};
/** seven looks as data */
export const GRADES = {
  signature: {exposure: 1.0, tone: 'filmic', contrast: 1.06, sat: 1.06, lift: [0, 0.002, 0.008], gamma: [1, 1, 1.01], gain: [1.02, 1.0, 0.98], shadowTint: '#16294F', highTint: '#FFE3AE', split: 0.16, vignette: 0.34, grain: 0.022, bloom: 0.55, bloomThr: 1.05},
  cinematic: {exposure: 1.04, tone: 'filmic', contrast: 1.09, sat: 1.0, lift: [0.0, 0.004, 0.014], gamma: [1.0, 1.0, 1.03], gain: [1.05, 1.0, 0.94], shadowTint: '#0E2F4A', highTint: '#FFD08A', split: 0.3, vignette: 0.52, grain: 0.034, bloom: 0.85, bloomThr: 0.9},
  studio: {exposure: 1.04, tone: 'neutral', contrast: 1.0, sat: 1.04, lift: [0, 0, 0.002], gamma: [1.02, 1.02, 1.03], gain: [1, 1, 1], shadowTint: '#24304A', highTint: '#FFF1D8', split: 0.08, vignette: 0.18, grain: 0.012, bloom: 0.35, bloomThr: 1.2},
  darkElite: {exposure: 1.05, tone: 'filmic', contrast: 1.08, sat: 0.98, lift: [0.002, 0.004, 0.012], gamma: [1.0, 1.0, 1.03], gain: [1.02, 1.0, 1.0], shadowTint: '#0A1C45', highTint: '#E9EEFF', split: 0.24, vignette: 0.6, grain: 0.03, bloom: 0.8, bloomThr: 0.95},
  whiteLab: {exposure: 0.86, tone: 'neutral', contrast: 1.06, sat: 1.02, lift: [0, 0, 0.002], gamma: [0.98, 0.98, 0.99], gain: [1, 1, 1.01], shadowTint: '#5B6C8C', highTint: '#FFFFFF', split: 0.08, vignette: 0.1, grain: 0.008, bloom: 0.2, bloomThr: 2.2},
  broadcast: {exposure: 1.04, tone: 'filmic', contrast: 1.03, sat: 1.14, lift: [0.002, 0.002, 0.004], gamma: [1.02, 1.02, 1.02], gain: [1.0, 1.0, 1.0], shadowTint: '#1F2C44', highTint: '#FFF6E6', split: 0.06, vignette: 0.16, grain: 0.012, bloom: 0.4, bloomThr: 1.15},
  heritage: {exposure: 1.02, tone: 'filmic', contrast: 1.02, sat: 0.9, lift: [0.010, 0.007, 0.004], gamma: [1.02, 1, 0.97], gain: [1.05, 1.0, 0.91], shadowTint: '#3A2B22', highTint: '#FFD9A0', split: 0.28, vignette: 0.42, grain: 0.045, bloom: 0.6, bloomThr: 1.0},
  signatureV2: {exposure: 1.03, tone: 'filmic', contrast: 1.05, sat: 1.05, lift: [0.002, 0.004, 0.012], gamma: [1.01, 1.01, 1.03], gain: [1.02, 1.0, 0.98], shadowTint: '#16294F', highTint: '#FFE6B8', split: 0.18, vignette: 0.3, grain: 0.018, bloom: 0.5, bloomThr: 1.05, sharpen: 0.3},
  cinematic3d: {exposure: 1.08, tone: 'filmic', contrast: 1.1, sat: 0.98, lift: [0.002, 0.007, 0.020], gamma: [1.0, 1.01, 1.04], gain: [1.06, 1.0, 0.92], shadowTint: '#0C3350', highTint: '#FFCF8E', split: 0.34, vignette: 0.5, grain: 0.032, bloom: 1.0, bloomThr: 0.85, sharpen: 0.2},
  tacticalPro: {exposure: 1.03, tone: 'neutral', contrast: 1.03, sat: 1.04, lift: [0, 0.001, 0.004], gamma: [1.01, 1.01, 1.02], gain: [1, 1, 1], shadowTint: '#22304E', highTint: '#FFF4E0', split: 0.08, vignette: 0.12, grain: 0.008, bloom: 0.28, bloomThr: 1.25, sharpen: 0.4},
  /** V2.1 */
  socialV21: {exposure: 1.06, tone: 'filmic', contrast: 1.04, sat: 1.02, lift: [0.004, 0.007, 0.016], gamma: [1.02, 1.02, 1.04], gain: [1.01, 1.0, 0.985], shadowTint: '#1A2E56', highTint: '#FFEBC8', split: 0.16, vignette: 0.24, grain: 0.014, bloom: 0.42, bloomThr: 1.1, sharpen: 0.3},
  /** Coaching Lab, world B: neutral, clean, a little open */
  trainingHall: {exposure: 0.92, tone: 'neutral', contrast: 1.05, sat: 1.04, lift: [0.002, 0.003, 0.005], gamma: [1.0, 1.0, 1.0], gain: [1, 1, 1], shadowTint: '#2A3448', highTint: '#FFFBF2', split: 0.04, vignette: 0.08, grain: 0.005, bloom: 0.16, bloomThr: 1.4, sharpen: 0.4},
  tacticalV21: {exposure: 1.04, tone: 'neutral', contrast: 1.03, sat: 1.04, lift: [0.004, 0.007, 0.014], gamma: [1.02, 1.02, 1.03], gain: [1, 1, 1], shadowTint: '#22304E', highTint: '#FFF4E0', split: 0.08, vignette: 0.14, grain: 0.006, bloom: 0.24, bloomThr: 1.3, sharpen: 0.4},
  /** V3 · A, D, F (styles.ts LIGHTING) */
  broadcastV3: {exposure: 0.84, tone: 'neutral', contrast: 1.02, sat: 1.03, lift: [0.002, 0.003, 0.006], gamma: [1.02, 1.02, 1.02], gain: [1, 1, 1], shadowTint: '#24304A', highTint: '#FFF7EC', split: 0.05, vignette: 0.1, grain: 0.008, bloom: 0.3, bloomThr: 1.25, sharpen: 0.35},
  hyperrealV3: {exposure: 0.82, tone: 'agx', contrast: 1.08, sat: 1.04, lift: [0.002, 0.003, 0.005], gamma: [1, 1, 1], gain: [1, 1, 1], shadowTint: '#202B44', highTint: '#FFF4E4', split: 0.04, vignette: 0.14, grain: 0.012, bloom: 0.32, bloomThr: 1.2, sharpen: 0.25},
  hybridV3: {exposure: 1.05, tone: 'filmic', contrast: 1.04, sat: 1.03, lift: [0.003, 0.006, 0.013], gamma: [1.02, 1.02, 1.035], gain: [1.01, 1.0, 0.99], shadowTint: '#1C3058', highTint: '#FFEDCF', split: 0.12, vignette: 0.18, grain: 0.012, bloom: 0.38, bloomThr: 1.15, sharpen: 0.35},
} satisfies Record<string, Grade>;
export type GradeName = keyof typeof GRADES;

const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const mat = (fs: string, uniforms: Record<string, {value: unknown}>, extra: Partial<THREE.ShaderMaterialParameters> = {}) => new THREE.ShaderMaterial({vertexShader: VS, fragmentShader: `varying vec2 vUv;\n${fs}`, uniforms, depthTest: false, depthWrite: false, toneMapped: false, ...extra});
const HF = {type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false} as const;

export type Focus = {dist: number; aperture: number; range?: number};
/** blur of everything outside the court (stands, boards, walls), whatever the focus: the eye stays on the play. World position from depth */
/** V3 (opt-in `standsNear`, 0 = V2.1): the blur grows as the stands come closer than 10 m to the lens (x 10 / z, at most 4x), as a real lens blurs what is near: a court-level camera
 *  beside the first rows no longer shows them as sharp dolls (E07) */
const STANDS = `uniform vec3 uC, uF, uR, uU; uniform float stands, standsNear;
      float outside(vec2 u, float z){ vec3 w = uC + z * (uF + uR * (u.x * 2.0 - 1.0) + uU * (u.y * 2.0 - 1.0)); return stands * mix(1.0, clamp(10.0 / max(z, 0.1), 1.0, 4.0), standsNear) * smoothstep(1.6, 5.0, max(abs(w.x) - 7.5, max(w.z, -w.z - 28.0))); }\n`;
const standsU = () => ({uC: {value: new THREE.Vector3()}, uF: {value: new THREE.Vector3()}, uR: {value: new THREE.Vector3()}, uU: {value: new THREE.Vector3()}, stands: {value: 0}, standsNear: {value: 0}});
export type FrameArgs = {scene: THREE.Scene; camera: THREE.PerspectiveCamera; court: {u: Record<string, {value: any}>}; grade: Grade; focus?: Focus; /** blur radius outside the court, in screen widths */ stands?: number; /** 0..1, V3: more of it where the stands are near the lens (STANDS) */ standsNear?: number; seed: number; reflect: boolean;
  /** called for each sub-frame with the time offset in -0.5..0.5 of the shutter; CINEMATIC_GL only */
  sub?: (offset: number) => void;
  /** world shift: x, y (play metres), radius, strength of the gold edge */ front?: [number, number, number, number];
  /** sub-frames of this frame (ULTRA_ADAPT); the tier's `sub` otherwise */
  n?: number};

/** what a frame shows instead of the picture; 'mask' belongs to legibility.py, the others are for compositing (EDIT.md) */
export type PassName = 'mask' | 'team' | 'id' | 'depth';
export const DEPTH_REACH = 40;
export const PLAYER_ID: Record<string, [number, number, number]> = {O1: [1, 0, 0], O2: [1, 0.5, 0], O3: [1, 1, 0], O4: [1, 0, 0.5], O5: [1, 0.5, 1], X1: [0, 0, 1], X2: [0, 0.5, 1], X3: [0, 1, 1], X4: [0, 1, 0], X5: [0.5, 0, 1]};

export class Pipeline {
  private q = new FullScreenQuad();
  private beauty: THREE.WebGLRenderTarget;
  private a: THREE.WebGLRenderTarget;
  private b: THREE.WebGLRenderTarget;
  private acc?: THREE.WebGLRenderTarget;
  private refl: THREE.WebGLRenderTarget;
  private r1: THREE.WebGLRenderTarget;
  private r2: THREE.WebGLRenderTarget;
  private down: THREE.WebGLRenderTarget[] = [];
  private up: THREE.WebGLRenderTarget[] = [];
  private ao: any;
  private mirror = new THREE.PerspectiveCamera();
  private mDepth?: THREE.ShaderMaterial;
  private mBlur; private mBlur1; private mDown; private mUp; private mDof; private mFill; private mOut; private mAcc;
  constructor(private gl: THREE.WebGLRenderer, private w: number, private h: number, readonly tier: Tier) {
    const W = Math.round(w * tier.ss), H = Math.round(h * tier.ss);
    this.beauty = new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: tier.msaa, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter});
    this.beauty.depthTexture = new THREE.DepthTexture(W, H, THREE.UnsignedIntType);
    this.a = new THREE.WebGLRenderTarget(W, H, HF);
    this.b = new THREE.WebGLRenderTarget(W, H, HF);
    const rw = Math.max(8, Math.round(W * Math.max(0.05, tier.reflect))), rh = Math.max(8, Math.round(H * Math.max(0.05, tier.reflect)));
    this.refl = new THREE.WebGLRenderTarget(rw, rh, {type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter});
    this.refl.depthTexture = new THREE.DepthTexture(rw, rh, THREE.UnsignedIntType);
    this.r1 = new THREE.WebGLRenderTarget(rw, rh, HF);
    this.r2 = new THREE.WebGLRenderTarget(rw, rh, HF);
    let bw = W, bh = H;
    for (let i = 0; i < tier.bloom; i++) {
      bw = Math.max(2, bw >> 1);
      bh = Math.max(2, bh >> 1);
      this.down.push(new THREE.WebGLRenderTarget(bw, bh, HF));
      this.up.push(new THREE.WebGLRenderTarget(bw, bh, HF));
    }
    if (tier.sub > 1) this.acc = new THREE.WebGLRenderTarget(W, H, {...HF, type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter});
    if (tier.ao) {
      const ao = new N8AOPass(new THREE.Scene(), new THREE.PerspectiveCamera(), W, H);
      Object.assign(ao.configuration, {autoRenderBeauty: false, gammaCorrection: false, transparencyAware: false, aoSamples: tier.ao.samples, denoiseSamples: tier.ao.denoise, denoiseRadius: 8, halfRes: tier.ao.half, depthAwareUpsampling: true, aoRadius: 0.62, distanceFalloff: 0.7, intensity: 2.6});
      ao.configuration.color = new THREE.Color('#0A0F1E');
      this.ao = ao;
    }
    // mirrored view: the lobe of the varnish. Blur grows with the length of the reflected ray (sharp at the feet, soft at the head) and is
    // longer along the view than across it, by 1 / tan(elevation): lamps, boards and players turn into soft vertical streaks at court level.
    // Three passes: long vertical, horizontal, short vertical (closes the gaps between the taps of the first one)
    // V2.1: what is mirrored fades with its height over the floor (first pass, tap by tap): shoes and shins stay, faces, boards and stands do not come back out of the boards
    const blur = (dies: boolean) => mat(`uniform sampler2D t, d; uniform vec2 dir; uniform mat4 ip, cw; uniform vec3 eye; uniform float aspect, lobe, fade; uniform vec4 hy, hw;
      float up(vec2 u){ vec4 q = vec4(u * 2.0 - 1.0, texture2D(d, u).x * 2.0 - 1.0, 1.0); return max(0.0, dot(hy, q) / dot(hw, q)); }
      void main(){
        float z = texture2D(d, vUv).x; vec4 v = ip * vec4(vUv * 2.0 - 1.0, z * 2.0 - 1.0, 1.0); vec3 p = (cw * vec4(v.xyz / v.w, 1.0)).xyz;
        vec3 r = p - eye; float tp = -eye.y / (abs(r.y) < 1e-5 ? 1e-5 : r.y); float L = length(r); float dl = max(0.0, L * (1.0 - clamp(tp, 0.0, 1.0)));
        float rad = clamp(dl / max(L, 0.1), 0.0, 1.0), se = clamp(abs(r.y) / max(L, 0.1), 0.06, 1.0), te = se / sqrt(max(1e-3, 1.0 - se * se));
        float across = 0.0008 + lobe * min(te, 1.0) * rad, along = 0.0010 + lobe * 1.35 * rad;
        vec2 st = dir.y == 0.0 ? vec2(across * dir.x, 0.0) : vec2(0.0, along * dir.y * aspect);
        vec3 c = vec3(0.0); float w = 0.0;
        for (int i = -7; i <= 7; i++) { float f = float(i) / 7.0; float g = exp(-2.6 * f * f); vec2 u = vUv + st * f; c += min(texture2D(t, u).rgb, vec3(2.5)) * g ${dies ? ' * exp(-up(u) / fade)' : ''}; w += g; }
        gl_FragColor = vec4(c / w, 1.0); }`, {t: {value: null}, d: {value: this.refl.depthTexture}, dir: {value: new THREE.Vector2()}, ip: {value: new THREE.Matrix4()}, cw: {value: new THREE.Matrix4()}, eye: {value: new THREE.Vector3()}, aspect: {value: w / h}, lobe: {value: 0.16}, fade: {value: 0}, hy: {value: new THREE.Vector4()}, hw: {value: new THREE.Vector4(0, 0, 0, 1)}});
    this.mBlur = blur(false); this.mBlur1 = blur(true); this.mBlur1.uniforms = this.mBlur.uniforms;      // only the first of the three passes reads the height of every tap: in one program all three paid for it
    this.mDown = mat(`uniform sampler2D t; uniform vec2 px; uniform float thr, first;
      vec3 S(vec2 o){ vec3 c = min(texture2D(t, vUv + o * px).rgb, vec3(24.0)); if (first > 0.5) { float l = max(c.r, max(c.g, c.b)); float k = clamp(l - thr + 0.25, 0.0, 0.5); k = k * k / 1.0001; c *= max(k, l - thr) / max(l, 1e-4); c /= 1.0 + 0.08 * l; } return c; }
      void main(){ vec3 c = S(vec2(0.0)) * 0.125; c += (S(vec2(-1.0,-1.0)) + S(vec2(1.0,-1.0)) + S(vec2(-1.0,1.0)) + S(vec2(1.0,1.0))) * 0.125;
        c += (S(vec2(-2.0,0.0)) + S(vec2(2.0,0.0)) + S(vec2(0.0,-2.0)) + S(vec2(0.0,2.0))) * 0.0625; c += (S(vec2(-2.0,-2.0)) + S(vec2(2.0,-2.0)) + S(vec2(-2.0,2.0)) + S(vec2(2.0,2.0))) * 0.03125; gl_FragColor = vec4(c, 1.0); }`,
    {t: {value: null}, px: {value: new THREE.Vector2()}, thr: {value: 1}, first: {value: 0}});
    this.mUp = mat(`uniform sampler2D t, s; uniform vec2 px; uniform float k;
      void main(){ vec3 c = texture2D(t, vUv).rgb * 4.0; c += (texture2D(t, vUv + vec2(px.x, 0.0)).rgb + texture2D(t, vUv - vec2(px.x, 0.0)).rgb + texture2D(t, vUv + vec2(0.0, px.y)).rgb + texture2D(t, vUv - vec2(0.0, px.y)).rgb) * 2.0;
        c += texture2D(t, vUv + px).rgb + texture2D(t, vUv - px).rgb + texture2D(t, vUv + vec2(px.x, -px.y)).rgb + texture2D(t, vUv + vec2(-px.x, px.y)).rgb; gl_FragColor = vec4(texture2D(s, vUv).rgb + c / 16.0 * k, 1.0); }`,
    {t: {value: null}, s: {value: null}, px: {value: new THREE.Vector2()}, k: {value: 1}});
    this.mDof = mat(STANDS + `uniform sampler2D t, d; uniform float near, far, focus, ap, aspect, maxR, range; uniform vec2 res;
      float lin(float z){ float n = z * 2.0 - 1.0; return 2.0 * near * far / (far + near - n * (far - near)); }
      float coc(float z){ float q = z - focus; q = sign(q) * max(0.0, abs(q) - range); return clamp(ap * q / z, -maxR, maxR); }
      void main(){ float z0 = lin(texture2D(d, vUv).x); float r0 = min(maxR, max(abs(coc(z0)), outside(vUv, z0)));
        vec3 c = texture2D(t, vUv).rgb; float w = 1.0; float phi = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) * 6.2831853;
        float R = maxR;
        if (r0 < maxR) R = min(maxR, max(r0, 0.35 * maxR));
        for (int i = 0; i < 28; i++) { float f = sqrt((float(i) + 0.5) / 28.0); float th = float(i) * 2.39996323 + phi; vec2 o = vec2(cos(th), sin(th)) * f * R; vec2 u = vUv + vec2(o.x, o.y * aspect);
          float z = lin(texture2D(d, u).x); float cz = min(maxR, max(abs(coc(z)), outside(u, z))); if (z > z0) cz = min(cz, r0 * 2.0); float k = smoothstep(f * R - 0.0012, f * R + 0.0012, cz);
          vec3 s = texture2D(t, u).rgb; k *= 1.0 + 0.35 * min(4.0, max(0.0, max(s.r, max(s.g, s.b)) - 1.0)); c += s * k; w += k; }
        gl_FragColor = vec4(c / w, 1.0); }`, {t: {value: null}, d: {value: this.beauty.depthTexture}, near: {value: 0.1}, far: {value: 120}, focus: {value: 10}, ap: {value: 0}, aspect: {value: w / h}, maxR: {value: 0.011}, range: {value: 0}, res: {value: new THREE.Vector2(W, H)}, ...standsU()});
    // second DOF pass: a small blur scaled by the local circle of confusion closes the gaps between the samples of the first one
    this.mFill = mat(STANDS + `uniform sampler2D t, d; uniform float near, far, focus, ap, aspect, maxR, range, k;
      float lin(float z){ float n = z * 2.0 - 1.0; return 2.0 * near * far / (far + near - n * (far - near)); }
      float coc(vec2 u){ float z = lin(texture2D(d, u).x); float q = z - focus; q = max(0.0, abs(q) - range); return min(max(ap * q / z, outside(u, z)), maxR); }
      void main(){ float c0 = coc(vUv); vec3 c = texture2D(t, vUv).rgb; float w = 1.0; float R = c0 * k;
        if (R > 0.0004) for (int i = 0; i < 12; i++) { float f = sqrt((float(i) + 0.5) / 12.0); float th = float(i) * 2.39996323; vec2 u = vUv + vec2(cos(th), sin(th) * aspect) * f * R; float g = smoothstep(0.2, 0.7, coc(u) / c0); c += texture2D(t, u).rgb * g; w += g; }
        gl_FragColor = vec4(c / w, 1.0); }`, {t: {value: null}, d: {value: this.beauty.depthTexture}, near: {value: 0.1}, far: {value: 120}, focus: {value: 10}, ap: {value: 0}, aspect: {value: w / h}, maxR: {value: 0.011}, range: {value: 0}, k: {value: 0.42}, ...standsU()});
    this.mAcc = mat('uniform sampler2D t; uniform float k; void main(){ gl_FragColor = vec4(min(texture2D(t, vUv).rgb, vec3(30.0)) * k, 1.0); }', {t: {value: null}, k: {value: 1}}, {blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation, transparent: true});
    this.mOut = mat(`uniform sampler2D t, bl, d; uniform vec4 front; uniform vec3 uC, uF, uR, uU; uniform vec2 px; uniform float ex, contrast, sat, split, vig, grain, bk, seed, aspect, near, far, sharp, hazeK; uniform vec3 lift, gam, gain, sT, hT, hazeC; uniform int tone;
      float h1(vec2 p){ vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
      vec3 filmic(vec3 x){ mat3 m1 = mat3(0.59719,0.07600,0.02840,0.35458,0.90834,0.13383,0.04823,0.01566,0.83777); mat3 m2 = mat3(1.60475,-0.10208,-0.00327,-0.53108,1.10813,-0.07276,-0.07367,-0.00605,1.07602);
        vec3 v = m1 * (x * 0.92); vec3 a = v * (v + 0.0245786) - 0.000090537; vec3 b = v * (0.983729 * v + 0.4329510) + 0.238081; return clamp(m2 * (a / b), 0.0, 1.0); }
      vec3 neutral(vec3 c){ float s = 0.8 - 0.04, de = 0.15; float x = min(c.r, min(c.g, c.b)); float o = x < 0.08 ? x - 6.25 * x * x : 0.04; c -= o; float p = max(c.r, max(c.g, c.b)); if (p < s) return c; float dd = 1.0 - s; float np = 1.0 - dd * dd / (p + dd - s); c *= np / p; float g = 1.0 - 1.0 / (de * (p - np) + 1.0); return mix(c, vec3(np), g); }
      vec3 agx(vec3 c){ mat3 m = mat3(0.842479062253094,0.0423282422610123,0.0423756549057051,0.0784335999999992,0.878468636469772,0.0784336,0.0792237451477643,0.0791661274605434,0.879142973793104); c = m * max(c, 1e-10); c = clamp((log2(c) + 12.47393) / 16.5, 0.0, 1.0); vec3 x2 = c * c, x4 = x2 * x2; c = 15.5 * x4 * x2 - 40.14 * x4 * c + 31.96 * x4 - 6.868 * x2 * c + 0.4298 * x2 + 0.1191 * c - 0.00232;
        mat3 n = mat3(1.19687900512017,-0.0528968517574562,-0.0529716355144438,-0.0980208811401368,1.15190312990417,-0.0980434501171241,-0.0990297440797205,-0.0989611768448433,1.15107367264116); return pow(max(n * c, 0.0), vec3(2.2)); }
      float lin(float z){ float n = z * 2.0 - 1.0; return 2.0 * near * far / (far + near - n * (far - near)); }
      void main(){
        vec3 c = texture2D(t, vUv).rgb;
        if (sharp > 0.0) { vec3 n = texture2D(t, vUv + vec2(px.x, 0.0)).rgb + texture2D(t, vUv - vec2(px.x, 0.0)).rgb + texture2D(t, vUv + vec2(0.0, px.y)).rgb + texture2D(t, vUv - vec2(0.0, px.y)).rgb; vec3 m = n * 0.25; vec3 q = c / (1.0 + c), r = m / (1.0 + m); q = clamp(q + (q - r) * sharp, 0.0, 0.985); c = q / (1.0 - q); }
        if (hazeK > 0.0) { float z = min(lin(texture2D(d, vUv).x), 60.0); c = mix(c, hazeC, (1.0 - exp(-hazeK * max(0.0, z - 6.0)))); }
        c += texture2D(bl, vUv).rgb * bk;
        vec2 e = (vUv - 0.5) * vec2(mix(1.0, aspect, 0.45), 1.0); float vg = 1.0 - vig * smoothstep(0.22, 0.86, length(e) * 1.18);
        c *= ex * vg;
        c = tone == 0 ? filmic(c) : tone == 1 ? neutral(c) : agx(c);
        c = mix(c * 12.92, 1.055 * pow(max(c, vec3(0.0)), vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));    // display space from here
        float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
        c = mix(vec3(l), c, sat);
        c = (c - 0.45) * contrast + 0.45;
        c = pow(max(c * gain + lift * (1.0 - c), 0.0), 1.0 / gam);
        l = dot(c, vec3(0.2126, 0.7152, 0.0722));
        vec3 sc = c + (sT - 0.5 * (sT.r + sT.g + sT.b) / 1.5) * (1.0 - smoothstep(0.0, 0.55, l)) * split * 0.5; vec3 hc = sc * mix(vec3(1.0), hT, smoothstep(0.4, 1.0, l) * split); c = hc;
        float g = h1(gl_FragCoord.xy + seed * vec2(37.7, 91.3)) + h1(gl_FragCoord.xy * 1.01 + seed * vec2(11.1, 53.9)) - 1.0;
        c += g * grain * (0.35 + 0.65 * (1.0 - abs(2.0 * l - 1.0)));
        // world shift: only what stands within front.z metres of front.xy is drawn; the rest is the key colour KEY, which the editing layer replaces with the other world (transitions.ts worldShift)
        if (front.z >= 0.0) { vec2 s = vUv * 2.0 - 1.0; vec3 w = uC + (uF + uR * s.x + uU * s.y) * lin(texture2D(d, vUv).x);
          float q = length(vec2(w.x, -w.z) - front.xy) - front.z, a = 0.018 + 0.0022 * lin(texture2D(d, vUv).x);
          c = q > 0.0 ? vec3(1.0, 0.0, 1.0) : mix(min(c, vec3(0.985)), vec3(0.98, 0.86, 0.56), front.w * (1.0 - 0.88 * smoothstep(0.04, 0.3, w.y)) * (0.92 * (1.0 - smoothstep(a, a * 1.6, -q)) + 0.16 * exp(q / 0.42))); }
        gl_FragColor = vec4(clamp(c, 0.0, 1.0), 1.0); }`, {front: {value: new THREE.Vector4(0, 0, -1, 0)}, uC: {value: new THREE.Vector3()}, uF: {value: new THREE.Vector3()}, uR: {value: new THREE.Vector3()}, uU: {value: new THREE.Vector3()}, t: {value: null}, bl: {value: null}, d: {value: this.beauty.depthTexture}, px: {value: new THREE.Vector2(1 / W, 1 / H)}, ex: {value: 1}, contrast: {value: 1}, sat: {value: 1}, split: {value: 0}, vig: {value: 0}, grain: {value: 0}, bk: {value: 0}, seed: {value: 0}, aspect: {value: w / h},
      near: {value: 0.1}, far: {value: 120}, sharp: {value: 0}, hazeK: {value: 0}, hazeC: {value: new THREE.Color()}, lift: {value: new THREE.Vector3()}, gam: {value: new THREE.Vector3(1, 1, 1)}, gain: {value: new THREE.Vector3(1, 1, 1)}, sT: {value: new THREE.Vector3()}, hT: {value: new THREE.Vector3(1, 1, 1)}, tone: {value: 0}});
  }
  /** set by spec.profile: GPU-complete milliseconds per stage, printed by World */
  prof?: Record<string, number>;
  private lap = 0;
  private mark(name: string) {
    if (!this.prof) return;
    const g = this.gl.getContext();
    g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, new Uint8Array(4));
    g.finish();
    const t = performance.now();
    if (name) this.prof[name] = (this.prof[name] ?? 0) + t - this.lap;
    this.lap = t;
  }
  private pass(m: THREE.ShaderMaterial, to: THREE.WebGLRenderTarget | null) {
    this.gl.setRenderTarget(to);
    this.q.material = m;
    this.q.render(this.gl);
  }

  /** `mirror` false = keep the floor mirror of the sub-frame before; `out` null = HDR beauty only (no AO, nothing copied) */
  private view(o: FrameArgs, out: THREE.WebGLRenderTarget | null, mirror = true, shadow = true) {
    const {gl, tier} = this;
    this.mark('');
    gl.shadowMap.autoUpdate = false;
    gl.shadowMap.needsUpdate = tier.shadowMap > 0 && shadow;
    o.scene.updateMatrixWorld();
    o.scene.matrixWorldAutoUpdate = false;
    if (o.reflect && tier.reflect > 0 && mirror) {
      const c = o.camera, m = this.mirror;
      m.fov = c.fov; m.aspect = c.aspect; m.near = c.near; m.far = c.far;
      m.projectionMatrix.copy(c.projectionMatrix);
      m.projectionMatrixInverse.copy(c.projectionMatrixInverse);
      const p = new THREE.Vector3().setFromMatrixPosition(c.matrixWorld), f = new THREE.Vector3(0, 0, -1).transformDirection(c.matrixWorld), u = new THREE.Vector3(0, 1, 0).transformDirection(c.matrixWorld);
      m.position.set(p.x, -p.y, p.z);
      m.up.set(u.x, -u.y, u.z);
      m.lookAt(p.x + f.x, -(p.y + f.y), p.z + f.z);
      m.updateMatrixWorld(true);
      m.layers.set(1);
      const bias = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
      o.court.u.uReflM.value.copy(bias).multiply(m.projectionMatrix).multiply(m.matrixWorldInverse);
      gl.setRenderTarget(this.refl);
      gl.render(o.scene, m);
      const b = this.mBlur.uniforms as any;
      b.ip.value.copy(m.projectionMatrixInverse);
      b.cw.value.copy(m.matrixWorld);
      b.eye.value.copy(m.position);
      const lobe = o.court.u.uVarnish?.value.x ?? 0.075;
      b.lobe.value = 2.1 * lobe;
      const M = new THREE.Matrix4().multiplyMatrices(m.matrixWorld, m.projectionMatrixInverse).elements, fade = o.court.u.uMirror?.value.y ?? 0;
      b.hy.value.set(M[1], M[5], M[9], M[13]); b.hw.value.set(M[3], M[7], M[11], M[15]);
      for (const [from, x, y, to] of [[this.refl, 0, 1, this.r1], [this.r1, 1, 0, this.r2], [this.r2, 0, 0.16, this.r1]] as const) {
        b.t.value = from.texture;
        b.dir.value.set(x, y);
        b.fade.value = from === this.refl ? fade : 0;
        this.pass(b.fade.value > 0 ? this.mBlur1 : this.mBlur, to);
      }
      o.court.u.uRefl.value = this.r1.texture;
      gl.setRenderTarget(null);
      this.mark('shadow+reflection');
    }
    gl.setRenderTarget(this.beauty);
    gl.render(o.scene, o.camera);
    o.scene.matrixWorldAutoUpdate = true;
    gl.setRenderTarget(null);
    this.mark('beauty');
    if (!out) return;
    this.ao2(o, out);
  }
  private ao2(o: FrameArgs, out: THREE.WebGLRenderTarget) {
    const {gl} = this;
    if (this.ao) {
      this.ao.camera = o.camera;
      this.ao.scene = o.scene;
      this.ao.beautyRenderTarget = this.beauty;
      this.ao.renderToScreen = false;
      this.ao.render(gl, out, null, 0, false);
    } else {
      this.mAcc.blending = THREE.NoBlending;
      (this.mAcc.uniforms as any).t.value = this.beauty.texture;
      (this.mAcc.uniforms as any).k.value = 1;
      this.pass(this.mAcc, out);
      this.mAcc.blending = THREE.CustomBlending;
    }
    gl.setRenderTarget(null);
    this.mark('ao');
  }

  /** pictures for another program instead of the film, same camera and same second (tools/gev2/passes.py writes the edit):
   *  'team' = red attack, green defence, blue ball; 'id' = one flat colour per player (PLAYER_ID), ball white; 'depth' = white at the lens, black at DEPTH_REACH metres.
   *  'mask' = measuring frame for tools/gev2/legibility.py: flat colours, no light. red = attack, green = defence (cloth 255, digits + blue 255, body
   *  128), blue = ball, floor blue 64, rest black. Kits must be the two mask kits (kits.ts) so that the digits can be told apart */
  mask(scene: THREE.Scene, camera: THREE.PerspectiveCamera, teams: {id: string; obj: THREE.Object3D; team: 'O' | 'X'}[], ball: THREE.Object3D, floor: THREE.Object3D, kind: PassName = 'mask') {
    const {gl} = this, flat = (r: number, g: number, b: number, map?: THREE.Texture | null) => { const m = new THREE.MeshBasicMaterial({side: THREE.DoubleSide, map: map ?? null}); m.color.setRGB(r, g, b, THREE.LinearSRGBColorSpace); return m; };
    const black = flat(0, 0, 0), keep = new Map<THREE.Object3D, THREE.Mesh['material']>(), vis = new Map<THREE.Object3D, boolean>();
    const put = (o: THREE.Object3D, f: (m: THREE.Mesh) => THREE.Material) => o.traverse((x) => { const m = x as THREE.Mesh; if (!m.isMesh) return; if (!keep.has(m)) keep.set(m, m.material); m.material = f(m); });
    put(scene, () => black);
    scene.traverse((x) => { const m = keep.get(x) as THREE.Material | undefined; if (m && !Array.isArray(m) && (m.transparent || m.depthWrite === false)) { vis.set(x, x.visible); x.visible = false; } });
    const whole = (t: {id: string; team: 'O' | 'X'}) => kind === 'id' ? flat(...PLAYER_ID[t.id] ?? [1, 1, 1]) : t.team === 'O' ? flat(1, 0, 0) : flat(0, 1, 0);
    for (const t of teams) if (kind !== 'mask') { const one = whole(t); put(t.obj, () => one); } else put(t.obj, (m) => { const old = keep.get(m) as THREE.MeshStandardMaterial; const cloth = /jersey|shorts/i.test(old.name); return cloth && old.map ? flat(1, 1, 1, old.map) : t.team === 'O' ? flat(0.5, 0, 0) : flat(0, 0.5, 0); });
    put(ball, () => (kind === 'id' ? flat(1, 1, 1) : flat(0, 0, 1)));
    if (kind === 'mask') put(floor, () => flat(0, 0, 0.25));
    gl.toneMapping = THREE.NoToneMapping;
    gl.outputColorSpace = THREE.LinearSRGBColorSpace;
    const env = scene.environment, sh = gl.shadowMap.enabled;
    scene.environment = null;
    gl.shadowMap.enabled = false;
    gl.setRenderTarget(this.beauty);   // the canvas itself has no depth buffer
    gl.setClearColor(0x000000, 1);
    gl.clear();
    gl.render(scene, camera);
    if (kind === 'depth') {
      const z = (this.mDepth ??= mat(`uniform sampler2D d; uniform float near, far, reach;
        void main(){ float n = texture2D(d, vUv).r * 2.0 - 1.0, z = 2.0 * near * far / (far + near - n * (far - near)); gl_FragColor = vec4(vec3(clamp(1.0 - z / reach, 0.0, 1.0)), 1.0); }`,
        {d: {value: this.beauty.depthTexture}, near: {value: 0.1}, far: {value: 120}, reach: {value: DEPTH_REACH}}));
      z.uniforms.near.value = camera.near; z.uniforms.far.value = camera.far;
      this.pass(z, null);
    } else {
      this.mAcc.blending = THREE.NoBlending;
      (this.mAcc.uniforms as any).t.value = this.beauty.texture;
      (this.mAcc.uniforms as any).k.value = 1;
      this.pass(this.mAcc, null);
      this.mAcc.blending = THREE.CustomBlending;
    }
    scene.environment = env;
    gl.shadowMap.enabled = sh;
    keep.forEach((m, o) => { (o as THREE.Mesh).material = m; });
    vis.forEach((v, o) => { o.visible = v; });
  }

  render(o: FrameArgs, haze?: {color: string; k: number}) {
    const {gl, tier} = this;
    gl.toneMapping = THREE.NoToneMapping;
    gl.outputColorSpace = THREE.LinearSRGBColorSpace; // the finishing pass writes display values itself
    gl.autoClear = true;
    let src = this.a;
    if (tier.sub > 1 && o.sub && this.acc && tier.share) {
      // ULTRA: accumulate the HDR beauty of every sub-frame, the middle one last; then write the mean back into the beauty target (its depth = the middle
      // sub-frame stays) and run AO once on it
      const N = Math.max(1, Math.round(o.n ?? tier.sub)), cam = o.camera, W = this.beauty.width, H = this.beauty.height, mid = N >> 1, A = this.mAcc.uniforms as any;
      gl.setRenderTarget(this.acc);
      gl.setClearColor(0x000000, 0);
      gl.clear();
      for (let j = 0; j < N; j++) {
        const i = j === N - 1 ? mid : j >= mid ? j + 1 : j;
        o.sub((i + 0.5) / N - 0.5);
        cam.setViewOffset(W, H, ((i * 0.754877666) % 1) - 0.5, ((i * 0.569840296) % 1) - 0.5, W, H);
        this.view(o, null, j === 0, j === 0 || !tier.shareShadow);
        const au: boolean = gl.autoClear;
        gl.autoClear = false;
        A.t.value = this.beauty.texture; A.k.value = 1 / N;
        this.pass(this.mAcc, this.acc);
        gl.autoClear = au;
      }
      cam.clearViewOffset();
      const au: boolean = gl.autoClear;
      gl.autoClear = false;
      this.mAcc.blending = THREE.NoBlending;
      A.t.value = this.acc.texture; A.k.value = 1;
      this.pass(this.mAcc, this.beauty);
      this.mAcc.blending = THREE.CustomBlending;
      gl.autoClear = au;
      this.ao2(o, this.a);
      this.mark('ultra');
    } else if (tier.sub > 1 && o.sub && this.acc) {
      // sub-frames = motion blur of the shutter + sub-pixel antialiasing. The one in the middle goes last: its depth drives the lens blur
      const cam = o.camera, W = this.beauty.width, H = this.beauty.height, mid = tier.sub >> 1;
      gl.setRenderTarget(this.acc);
      gl.setClearColor(0x000000, 0);
      gl.clear();
      for (let j = 0; j < tier.sub; j++) {
        const i = j === tier.sub - 1 ? mid : j >= mid ? j + 1 : j;
        o.sub((i + 0.5) / tier.sub - 0.5);
        cam.setViewOffset(W, H, ((i * 0.754877666) % 1) - 0.5, ((i * 0.569840296) % 1) - 0.5, W, H);
        this.view(o, this.a);
        const au: boolean = gl.autoClear;
        gl.autoClear = false;
        (this.mAcc.uniforms as any).t.value = this.a.texture;
        (this.mAcc.uniforms as any).k.value = 1 / tier.sub;
        this.pass(this.mAcc, this.acc);
        gl.autoClear = au;
      }
      cam.clearViewOffset();
      src = this.acc;
    } else this.view(o, this.a);
    const lens = o.focus && o.focus.aperture > 0 ? o.focus : null, stands = o.stands ?? 0;
    if (tier.dof === 'gather' && (lens || stands > 0)) {
      // circle of confusion in screen widths: A * f' / z * |z - zf| / z, f' = 1 / (2 tan(hfov / 2))
      const cam = o.camera, th = Math.tan((cam.fov * Math.PI) / 360), e = cam.matrixWorld.elements;
      const ap = lens ? lens.aperture / (lens.dist * 2 * th * cam.aspect) : 0;
      const set = (m: THREE.ShaderMaterial, t: THREE.WebGLRenderTarget) => {
        const d = m.uniforms as any;
        d.t.value = t.texture; d.near.value = cam.near; d.far.value = cam.far; d.focus.value = lens?.dist ?? 10; d.range.value = lens?.range ?? 0; d.ap.value = ap; d.stands.value = stands; d.standsNear.value = o.standsNear ?? 0;
        d.uC.value.setFromMatrixPosition(cam.matrixWorld); d.uF.value.set(-e[8], -e[9], -e[10]); d.uR.value.set(e[0], e[1], e[2]).multiplyScalar(th * cam.aspect); d.uU.value.set(e[4], e[5], e[6]).multiplyScalar(th);
      };
      set(this.mDof, src);
      this.pass(this.mDof, this.b);
      set(this.mFill, this.b);
      this.pass(this.mFill, this.a);
      src = this.a;
    }
    // bloom
    const g = o.grade, dn = this.mDown.uniforms as any, up = this.mUp.uniforms as any;
    let prev: THREE.WebGLRenderTarget = src;
    this.down.forEach((r, i) => { dn.t.value = prev.texture; dn.px.value.set(1 / prev.width, 1 / prev.height); dn.thr.value = g.bloomThr / g.exposure; dn.first.value = i ? 0 : 1; this.pass(this.mDown, r); prev = r; });
    for (let i = this.down.length - 2; i >= 0; i--) { up.t.value = prev.texture; up.s.value = this.down[i].texture; up.px.value.set(1 / prev.width, 1 / prev.height); up.k.value = 0.85; this.pass(this.mUp, this.up[i]); prev = this.up[i]; }
    const f = this.mOut.uniforms as any;
    f.t.value = src.texture;
    f.bl.value = prev.texture;
    f.ex.value = g.exposure; f.contrast.value = g.contrast; f.sat.value = g.sat; f.split.value = g.split; f.vig.value = g.vignette; f.grain.value = g.grain; f.bk.value = g.bloom * 0.16;
    f.seed.value = o.seed % 997; f.near.value = o.camera.near; f.far.value = o.camera.far; f.sharp.value = g.sharpen ?? 0.25;
    if (o.front) {
      const e = o.camera.matrixWorld.elements, h = Math.tan((o.camera.fov * Math.PI) / 360);
      f.uC.value.setFromMatrixPosition(o.camera.matrixWorld); f.uF.value.set(-e[8], -e[9], -e[10]); f.uR.value.set(e[0], e[1], e[2]).multiplyScalar(h * o.camera.aspect); f.uU.value.set(e[4], e[5], e[6]).multiplyScalar(h);
    }
    f.front.value.set(...(o.front ?? [0, 0, -1, 0]));
    f.hazeK.value = haze?.k ?? 0;
    if (haze) f.hazeC.value.set(haze.color).multiplyScalar(0.35);
    f.lift.value.set(...g.lift); f.gam.value.set(...g.gamma); f.gain.value.set(...g.gain);
    const srgb = (h: string) => { const c = new THREE.Color(h); return c.convertLinearToSRGB(); };
    const s = srgb(g.shadowTint), hh = srgb(g.highTint);
    f.sT.value.set(s.r, s.g, s.b); f.hT.value.set(hh.r, hh.g, hh.b);
    f.tone.value = g.tone === 'filmic' ? 0 : g.tone === 'neutral' ? 1 : 2;
    this.pass(this.mOut, null);
    this.mark('post');
  }
  dispose() {
    for (const r of [this.beauty, this.a, this.b, this.acc, this.refl, this.r1, this.r2, ...this.down, ...this.up]) r?.dispose();
    this.ao?.dispose?.();
  }
}
