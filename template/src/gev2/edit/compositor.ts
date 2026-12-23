// E2A Graphics Engine V2 · editing layer: the compositor. One extra WebGL canvas per piece, used only while a transition lasts: both
// scenes hand over their finished frame (Gev2Scene onFrame), the transition shader mixes them. A pure function of the two pictures and p.
import * as THREE from 'three';
import {FullScreenQuad} from 'three/examples/jsm/postprocessing/Pass.js';
import type {TCtx, U} from './transitions';
import {COLOURS, GLSL, MAIN, TRANSITIONS} from './transitions';

type Pic = HTMLCanvasElement | HTMLImageElement;
type Job = {frame: number; type: string; p: number; dp: number; set: (tex: Pick<TCtx, 'text' | 'mask' | 'logo' | 'wood'>) => U; done: () => void};
const plain = (t: THREE.Texture) => { t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.minFilter = t.magFilter = THREE.LinearFilter; return t; };

export class Compositor {
  readonly canvas = document.createElement('canvas');
  private gl?: THREE.WebGLRenderer;
  private q = new FullScreenQuad();
  private mats = new Map<string, THREE.ShaderMaterial>();
  private pic: Record<'A' | 'B', THREE.Texture> = {A: plain(new THREE.Texture()), B: plain(new THREE.Texture())};
  private seen: Record<'A' | 'B', number> = {A: -1, B: -1};
  private froze = -1;
  private job?: Job;
  private words = new Map<string, {tex: THREE.Texture; asp: number; solid: [number, number]}>();
  private rt?: THREE.WebGLRenderTarget;
  /** draws one athlete in white on black with the camera of shot A (set by the editor when a transition needs it) */
  maskScene?: (id: string) => {scene: THREE.Scene; camera: THREE.PerspectiveCamera} | null;
  logo?: {tex: THREE.Texture; asp: number};
  wood?: THREE.Texture;
  constructor(readonly W: number, readonly H: number) { this.canvas.width = W; this.canvas.height = H; this.canvas.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%'; }
  private renderer() {
    if (!this.gl) {
      this.gl = new THREE.WebGLRenderer({canvas: this.canvas, antialias: false, alpha: false, depth: false, stencil: false, preserveDrawingBuffer: true});
      this.gl.setPixelRatio(1);
      this.gl.setSize(this.W, this.H, false);
      this.gl.outputColorSpace = THREE.LinearSRGBColorSpace;
    }
    return this.gl;
  }
  /** a scene has just drawn: its picture is only valid inside this call, so it is uploaded here */
  put(side: 'A' | 'B', frame: number, pic: Pic, freezeAt?: number) {
    if (!(side === 'A' && freezeAt !== undefined && this.froze === freezeAt)) {
      const t = this.pic[side], w = (pic as HTMLImageElement).naturalWidth ?? pic.width, h = (pic as HTMLImageElement).naturalHeight ?? pic.height, o = t.image as Pic | undefined;
      if (o && (((o as HTMLImageElement).naturalWidth ?? o.width) !== w || ((o as HTMLImageElement).naturalHeight ?? o.height) !== h)) t.dispose();
      t.image = pic;
      t.needsUpdate = true;
      this.renderer().initTexture(t);
      if (side === 'A') this.froze = freezeAt ?? -1;
    }
    this.seen[side] = frame;
    this.run();
  }
  expect(job: Job) { this.job = job; this.run(); }
  private run() {
    const j = this.job;
    if (!j || this.seen.A !== j.frame || this.seen.B !== j.frame) return;
    this.job = undefined;
    this.draw(j);
    j.done();
  }
  private mat(type: string) {
    let m = this.mats.get(type);
    if (!m) {
      const t = TRANSITIONS[type];
      if (!t) throw new Error(`gev2 edit: unknown transition "${type}" (known: cut, ${Object.keys(TRANSITIONS).join(', ')})`);
      const v4 = () => ({value: new THREE.Vector4()}), c = (h: string) => ({value: new THREE.Color(h)});
      m = new THREE.ShaderMaterial({depthTest: false, depthWrite: false, toneMapped: false, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }', fragmentShader: GLSL + t.glsl + MAIN(t.shutter ?? 1),
        uniforms: {A: {value: null}, B: {value: null}, T: {value: null}, N: {value: null}, P: {value: 0}, dp: {value: 0.1}, asp: {value: this.W / this.H}, seed: {value: 0}, u0: v4(), u1: v4(), u2: v4(), navy: c(COLOURS.navy), gold: c(COLOURS.gold), goldL: c(COLOURS.goldL), white: c(COLOURS.white)}});
      this.mats.set(type, m);
    }
    return m;
  }
  private draw(j: Job) {
    const gl = this.renderer(), m = this.mat(j.type), u = m.uniforms;
    const v = j.set({text: (s) => this.word(s), mask: (id) => this.mask(id), logo: () => this.logo ?? null, wood: () => this.wood ?? null});
    u.A.value = this.pic.A; u.B.value = this.pic.B; u.T.value = v.T ?? null; u.N.value = v.N ?? null; u.P.value = j.p; u.dp.value = j.dp; u.seed.value = j.frame % 61;
    for (const k of ['u0', 'u1', 'u2'] as const) { const a = v[k] ?? []; u[k].value.set(a[0] ?? 0, a[1] ?? 0, a[2] ?? 0, a[3] ?? 0); }
    gl.setRenderTarget(null);
    this.q.material = m;
    this.q.render(gl);
  }
  /** Anton letters as a texture: R = fill, G = outline around it; solid = a point deep inside a stroke (the letters grow from there) */
  private word(s: string) {
    let w = this.words.get(s);
    if (!w) {
      const c = document.createElement('canvas'), S = 620, pad = 40;
      let g = c.getContext('2d')!;
      g.font = `400 ${S}px Anton`;
      const n = Math.ceil(g.measureText(s).width);
      c.width = Math.min(4096, n + pad * 2); c.height = Math.round(S * 0.86 + pad * 2);
      g = c.getContext('2d', {willReadFrequently: true})!;
      g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height);
      g.font = `400 ${S}px Anton`; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.lineJoin = 'round'; g.globalCompositeOperation = 'lighter';
      const x = c.width / 2, y = c.height - pad, mw = c.width - pad * 2;
      g.strokeStyle = '#0F0'; g.lineWidth = 26; g.strokeText(s, x, y, mw);
      g.fillStyle = '#F00'; g.fillText(s, x, y, mw);
      const d = g.getImageData(0, 0, c.width, c.height).data, on = (i: number, k: number) => { i = Math.round(i); k = Math.round(k); return i >= 0 && k >= 0 && i < c.width && k < c.height && d[(k * c.width + i) * 4] > 127; };
      let best = -1, at: [number, number] = [0.5, 0.5];
      for (let k = 0; k < c.height; k += 12) for (let i = 0; i < c.width; i += 12) {
        if (!on(i, k)) continue;
        let r = 0;
        while (r < 200 && on(i + r, k) && on(i - r, k) && on(i, k + r) && on(i, k - r) && on(i + r * 0.7, k + r * 0.7) && on(i - r * 0.7, k - r * 0.7) && on(i + r * 0.7, k - r * 0.7) && on(i - r * 0.7, k + r * 0.7)) r += 4;
        const q = r - 0.06 * Math.hypot(i - c.width / 2, k - c.height / 2);
        if (q > best) { best = q; at = [i / c.width, 1 - k / c.height]; }
      }
      w = {tex: plain(new THREE.CanvasTexture(c)), asp: c.width / c.height, solid: at};
      this.words.set(s, w);
    }
    return w;
  }
  private mask(id: string) {
    const s = this.maskScene?.(id), gl = this.renderer();
    if (!s) return null;
    if (!this.rt) this.rt = new THREE.WebGLRenderTarget(Math.round(this.W * 0.75), Math.round(this.H * 0.75), {samples: 4, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter});
    gl.setClearColor(0x000000, 1);
    gl.setRenderTarget(this.rt);
    gl.clear();
    gl.render(s.scene, s.camera);
    gl.setRenderTarget(null);
    return this.rt.texture;
  }
  dispose() { this.rt?.dispose(); this.pic.A.dispose(); this.pic.B.dispose(); this.gl?.dispose(); }
}
