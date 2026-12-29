// E2A Sports Engine · core/lighting: the light rig of a film. Four directional lights that never change in number (a change would recompile every shader):
// a preset is a set of values, a transition is a mix of two sets.
import * as THREE from 'three';
import {buildEnv} from '../../../gev2/lights';
import type {Rig, SunSky} from './presets';

/** daylight dome for picture based light: gradient, bright haze round the sun; the disc itself is the key light, not part of the dome */
const buildSky = (gl: THREE.WebGLRenderer, s: SunSky, dir: THREE.Vector3) => {
  const c = (h: string) => new THREE.Color(h), m = new THREE.ShaderMaterial({side: THREE.BackSide, uniforms: {z: {value: c(s.zenith)}, h: {value: c(s.horizon)}, g: {value: c(s.ground)}, s: {value: c(s.sun)}, k: {value: s.sunK}, d: {value: dir}},
    vertexShader: 'varying vec3 v; void main(){ v = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'varying vec3 v; uniform vec3 z, h, g, s, d; uniform float k; void main(){ vec3 r = normalize(v); float y = r.y; vec3 c = y > 0.0 ? mix(h * 1.25, z, pow(clamp(y, 0.0, 1.0), 0.55)) : mix(h * 0.8, g * 0.55, smoothstep(0.0, 0.18, -y)); float a = max(dot(r, d), 0.0); c += s * (k * pow(a, 60.0) + 0.5 * pow(a, 8.0)) * step(-0.05, y); gl_FragColor = vec4(c, 1.0); }'});
  const sc = new THREE.Scene(), p = new THREE.PMREMGenerator(gl);
  sc.add(new THREE.Mesh(new THREE.SphereGeometry(50, 48, 24), m));
  const rt = p.fromScene(sc, 0.02, 0.1, 100);
  p.dispose();
  return rt.texture;
};
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export type ShadowWindow = {at: [number, number]; half: number};
export class LightRig {
  group = new THREE.Group();
  private d: THREE.DirectionalLight[] = [];
  private hemi = new THREE.HemisphereLight();
  private env = new Map<string, THREE.Texture>();
  constructor(private gl: THREE.WebGLRenderer, private scene: THREE.Scene, map: number) {
    this.hemi.layers.enableAll();
    this.group.add(this.hemi);
    for (let i = 0; i < 4; i++) {
      const l = new THREE.DirectionalLight();
      l.layers.enableAll();
      if (i < 2 && map > 0) { l.castShadow = true; l.shadow.mapSize.set(map, map); l.shadow.bias = -0.0006; }
      this.d.push(l); this.group.add(l, l.target);
    }
    scene.add(this.group);
  }
  private ibl(r: Rig) {
    let t = this.env.get(r.id);
    if (!t) {
      const f = r.lights[0].from;
      t = r.ibl.kind === 'sky' ? buildSky(this.gl, r.ibl, new THREE.Vector3(f[0], f[2], -f[1]).normalize()) : buildEnv(this.gl, {...r.ibl, k: 1});
      this.env.set(r.id, t);
    }
    return t;
  }
  /** values of preset a, or of a mix of a and b. The picture based light changes at the middle, where it is weakest */
  apply(a: Rig, b: Rig = a, u = 0, w: ShadowWindow = {at: [0, 10], half: 11.4}) {
    const C = (x: string, y: string) => new THREE.Color(x).lerp(new THREE.Color(y), u), dip = a === b ? 1 : 0.55 + 0.45 * Math.abs(1 - 2 * u);
    this.scene.environment = this.ibl(u < 0.5 ? a : b);
    this.scene.environmentIntensity = lerp(a.iblK, b.iblK, u) * dip;
    this.hemi.color.copy(C(a.hemi[0], b.hemi[0])); this.hemi.groundColor.copy(C(a.hemi[1], b.hemi[1])); this.hemi.intensity = lerp(a.hemi[2], b.hemi[2], u);
    const F = new THREE.Vector3(w.at[0], 0, -w.at[1]);
    let E = 0;
    this.d.forEach((l, i) => {
      const p = a.lights[i], q = b.lights[i], dir = new THREE.Vector3(p.from[0], p.from[2], -p.from[1]).normalize().lerp(new THREE.Vector3(q.from[0], q.from[2], -q.from[1]).normalize(), u).normalize();
      l.color.copy(C(p.color, q.color)); l.intensity = lerp(p.k, q.k, u);
      l.position.copy(F).addScaledVector(dir, 26); l.target.position.copy(F); l.target.updateMatrixWorld();
      if (l.castShadow) {
        const c = l.shadow.camera; c.left = c.bottom = -w.half; c.right = c.top = w.half; c.near = 8; c.far = 42; c.updateProjectionMatrix();
        l.shadow.normalBias = 0.03 * Math.min(1, w.half / 11.4) + 0.004;
        l.shadow.radius = (lerp(p.soft, q.soft, u) * (c.far - c.near)) / (2 * w.half);
        E += l.intensity * dir.y;
      }
    });
    return E;
  }
  dispose() { for (const t of this.env.values()) t.dispose(); for (const l of this.d) l.dispose(); }
}
/** grade of a transition: numbers are mixed, the tone curve of the nearer side is used */
export const mixRig = (a: Rig, b: Rig, u: number) => {
  if (a === b || u <= 0) return {grade: a.grade, haze: a.haze, body: a.body, bounce: a.bounce, front: a.front, pure: a.pure};
  const near = u < 0.5 ? a : b, g = {...near.grade} as Record<string, unknown>;
  for (const k of Object.keys(g)) { const x = (a.grade as never)[k] as unknown, y = (b.grade as never)[k] as unknown; if (typeof x === 'number' && typeof y === 'number') g[k] = lerp(x, y, u); else if (Array.isArray(x) && Array.isArray(y)) g[k] = x.map((v, i) => lerp(v, y[i], u)); }
  return {grade: g as Rig['grade'], haze: {color: near.haze.color, k: lerp(a.haze.k, b.haze.k, u)}, body: lerp(a.body, b.body, u), bounce: lerp(a.bounce, b.bounce, u), front: lerp(a.front, b.front, u), pure: [lerp(a.pure[0], b.pure[0], u), lerp(a.pure[1], b.pure[1], u)] as [number, number]};
};
