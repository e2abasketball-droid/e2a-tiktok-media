// E2A Graphics Engine V2: light presets as data. Positions in play metres relative to the focus (x, y towards half court, z up).
// Every preset = environment (softbox rig baked to a PMREM), key lights with contact-hardening shadows, two rims, light pool.
import * as THREE from 'three';

export type LightDef = {color: string; k: number; from: [number, number, number]; shadow?: number};
export type EnvRig = {top: string; horizon: string; floor: string; boxes: number; boxK: number; boxColor?: string; ribbon?: string; ribbonK?: number; front?: number; k: number};
export type LightPreset = {env: EnvRig; hemi: [string, string, number]; lights: LightDef[]; pool: {r0: number; r1: number; min: number; c?: [number, number]}; crowd: number; haze?: {color: string; k: number}; beams?: number; beamColor?: string};

const GOLD = '#FFC766', COOL = '#A9C8FF', WARM = '#FFF1DC', NEUT = '#FFFFFF';
export const LIGHTS = {
  /** E2A signature: neutral overhead key, gold rim left-back, cool rim right-back */
  signature: {env: {top: '#0A1226', horizon: '#121C34', floor: '#3A2A1A', boxes: 4, boxK: 7, ribbon: GOLD, ribbonK: 3, front: 0.7, k: 0.85}, hemi: ['#C9D6F2', '#6B4A2C', 0.55],
    lights: [{color: WARM, k: 2.7, from: [2.5, 3.5, 17], shadow: 0.075}, {color: '#EAF0FF', k: 0.9, from: [-7, 7, 14], shadow: 0.1}, {color: GOLD, k: 2.1, from: [-9, -9, 5.5]}, {color: COOL, k: 2.0, from: [10, -8, 6]}],
    pool: {r0: 7, r1: 15, min: 0.18}, crowd: 0.42, haze: {color: '#1B2C55', k: 0.010}, beams: 0.5, beamColor: '#BFD0FF'},
  arenaBroadcast: {env: {top: '#1A2030', horizon: '#232B3E', floor: '#5A4026', boxes: 6, boxK: 7, front: 1.0, k: 1.05}, hemi: ['#E8EEFA', '#8A6440', 0.85],
    lights: [{color: NEUT, k: 2.1, from: [6, 4, 16], shadow: 0.08}, {color: NEUT, k: 1.3, from: [-6, 5, 16], shadow: 0.08}, {color: WARM, k: 1.0, from: [-9, -9, 8]}, {color: COOL, k: 1.0, from: [9, -9, 8]}],
    pool: {r0: 10, r1: 19, min: 0.4}, crowd: 0.8, haze: {color: '#2A3550', k: 0.006}, beams: 0.15},
  theatre: {env: {top: '#04060C', horizon: '#070B16', floor: '#2A1C10', boxes: 2, boxK: 7, ribbon: GOLD, ribbonK: 1.6, front: 0.3, k: 0.55}, hemi: ['#8FA6D8', '#4A2F18', 0.3],
    lights: [{color: '#FFF3E2', k: 3.5, from: [1, 2, 18], shadow: 0.06}, {color: GOLD, k: 2.4, from: [-9, -8, 5]}, {color: COOL, k: 2.6, from: [9, -9, 6]}],
    pool: {r0: 4.6, r1: 10.5, min: 0.05}, crowd: 0.14, haze: {color: '#14203F', k: 0.014}, beams: 1, beamColor: '#CFDCFF'},
  eliteCool: {env: {top: '#050912', horizon: '#0A1530', floor: '#0E1A33', boxes: 3, boxK: 8, boxColor: '#CFE0FF', ribbon: '#6FA5FF', ribbonK: 2.6, front: 0.35, k: 0.75}, hemi: ['#A9C2F5', '#16233F', 0.45],
    lights: [{color: '#E4EDFF', k: 2.7, from: [-3, 3, 17], shadow: 0.07}, {color: '#7FB0FF', k: 2.8, from: [10, -9, 5]}, {color: GOLD, k: 2.3, from: [-10, -8, 5]}],
    pool: {r0: 5.5, r1: 13, min: 0.1}, crowd: 0.16, haze: {color: '#10214A', k: 0.013}, beams: 0.8, beamColor: '#9DBEFF'},
  goldenHour: {env: {top: '#1C1626', horizon: '#5A3A20', floor: '#5B3A1C', boxes: 3, boxK: 6, boxColor: '#FFDFAE', ribbon: '#FFB65A', ribbonK: 5, front: 0.7, k: 0.9}, hemi: ['#D8CDE8', '#8A5A30', 0.5],
    lights: [{color: '#FFD9A0', k: 3.2, from: [9, 5, 9], shadow: 0.06}, {color: '#FFB45E', k: 2.4, from: [-9, -9, 5]}, {color: '#9FB6F0', k: 1.4, from: [9, -9, 7]}],
    pool: {r0: 8, r1: 17, min: 0.28}, crowd: 0.4, haze: {color: '#4A3320', k: 0.012}, beams: 0.6, beamColor: '#FFD79A'},
  studioSoft: {env: {top: '#2A2F3B', horizon: '#3B4150', floor: '#4A3B2A', boxes: 6, boxK: 5.5, front: 1.5, k: 1.2}, hemi: ['#F2F5FC', '#9A7A58', 0.8],
    lights: [{color: '#FFF8EE', k: 2.2, from: [4, 6, 15], shadow: 0.14}, {color: '#FFFFFF', k: 0.9, from: [-8, 3, 12], shadow: 0.16}, {color: '#FFE6BD', k: 1.2, from: [-8, -9, 6]}, {color: '#D7E4FF', k: 1.2, from: [9, -8, 6]}],
    pool: {r0: 9, r1: 18, min: 0.35}, crowd: 0.5, haze: {color: '#39415A', k: 0.004}},
  whiteLab: {env: {top: '#EEF2F8', horizon: '#E2E8F1', floor: '#C9CED6', boxes: 6, boxK: 3.2, front: 1.6, k: 1.05}, hemi: ['#FFFFFF', '#C8CDD6', 1.25],
    lights: [{color: '#FFFFFF', k: 1.75, from: [4, 5, 16], shadow: 0.12}, {color: '#F3F7FF', k: 0.7, from: [-7, 3, 13], shadow: 0.15}, {color: '#FFE9C6', k: 0.9, from: [-9, -9, 6]}, {color: '#D6E6FF', k: 0.9, from: [9, -9, 6]}],
    pool: {r0: 30, r1: 50, min: 1}, crowd: 1, haze: {color: '#E6ECF4', k: 0.006}},
  noirRim: {env: {top: '#020306', horizon: '#05070D', floor: '#120D08', boxes: 1, boxK: 5, front: 0.12, k: 0.35}, hemi: ['#5C6E9A', '#1E140B', 0.16],
    lights: [{color: '#FFEBD0', k: 1.7, from: [-2, 1, 18], shadow: 0.05}, {color: GOLD, k: 4.6, from: [-9, -9, 4.5]}, {color: COOL, k: 4.4, from: [9, -9, 4.5]}],
    pool: {r0: 3.6, r1: 9, min: 0.04}, crowd: 0.05, haze: {color: '#0C1428', k: 0.018}, beams: 1.2, beamColor: '#FFE0AE'},
  daylight: {env: {top: '#7FA0D0', horizon: '#DCE6F2', floor: '#8A6B48', boxes: 2, boxK: 3, front: 1.2, k: 1.1}, hemi: ['#CFE0F8', '#A07A50', 0.9],
    lights: [{color: '#FFF1D6', k: 3.3, from: [12, 6, 12], shadow: 0.035}, {color: '#CFE0FF', k: 0.9, from: [-10, -6, 9]}],
    pool: {r0: 20, r1: 34, min: 0.7}, crowd: 0.9, haze: {color: '#B8C8DC', k: 0.006}},
  fourPoint: {env: {top: '#0C1120', horizon: '#141D33', floor: '#4A331E', boxes: 4, boxK: 6, front: 0.6, k: 0.8}, hemi: ['#C9D6F2', '#6B4A2C', 0.45],
    lights: [{color: NEUT, k: 1.35, from: [8, 8, 14], shadow: 0.06}, {color: NEUT, k: 1.35, from: [-8, 8, 14], shadow: 0.06}, {color: '#FFF0D8', k: 1.2, from: [8, -8, 14], shadow: 0.06}, {color: '#FFF0D8', k: 1.2, from: [-8, -8, 14], shadow: 0.06}],
    pool: {r0: 8, r1: 16, min: 0.25}, crowd: 0.45, haze: {color: '#1B2848', k: 0.008}, beams: 0.4},
  corporate: {env: {top: '#101A33', horizon: '#1A2745', floor: '#4B3722', boxes: 5, boxK: 6, ribbon: GOLD, ribbonK: 4, front: 1.0, k: 0.95}, hemi: ['#DCE5F8', '#7A5936', 0.65],
    lights: [{color: '#FFF6E8', k: 2.5, from: [4, 5, 15], shadow: 0.1}, {color: '#E6EEFF', k: 0.9, from: [-8, 4, 12], shadow: 0.12}, {color: GOLD, k: 1.8, from: [-9, -8, 6]}, {color: COOL, k: 1.3, from: [9, -8, 6]}],
    pool: {r0: 9, r1: 17, min: 0.3}, crowd: 0.5, haze: {color: '#1D2B50', k: 0.007}, beams: 0.2},
} satisfies Record<string, LightPreset>;
export type LightName = keyof typeof LIGHTS;
export const lightOf = (l: LightName | LightPreset): LightPreset => (typeof l === 'string' ? LIGHTS[l] : l);

/** procedural softbox arena -> PMREM (diffuse fill, eye glints, shoe and glass reflections) */
export const buildEnv = (gl: THREE.WebGLRenderer, e: EnvRig) => {
  const s = new THREE.Scene();
  const basic = (c: string, k = 1, side: THREE.Side = THREE.DoubleSide) => { const m = new THREE.MeshBasicMaterial({side}); m.color.set(c).multiplyScalar(k); return m; };
  const add = (g: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, look = true) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); if (look) o.lookAt(0, 0, 0); s.add(o); return o; };
  add(new THREE.SphereGeometry(40, 24, 16), basic(e.horizon, 1, THREE.BackSide), 0, 0, 0, false);
  add(new THREE.CircleGeometry(36, 32), basic(e.top), 0, 19, 0);
  add(new THREE.CircleGeometry(36, 32), basic(e.floor), 0, -8, 0);
  for (let i = 0; i < e.boxes; i++) {
    const a = ((i + 0.5) / e.boxes) * Math.PI * 2;
    add(new THREE.PlaneGeometry(6, 2.6), basic(e.boxColor ?? '#FFF8EC', e.boxK), Math.cos(a) * 9, 14, Math.sin(a) * 9);
  }
  if (e.ribbon) for (let i = 0; i < 4; i++) add(new THREE.PlaneGeometry(22, 0.8), basic(e.ribbon, e.ribbonK ?? 2), [0, 20, 0, -20][i], 3.2, [20, 0, -20, 0][i]);
  if (e.front) add(new THREE.PlaneGeometry(12, 7), basic('#F2F4FF', e.front), 0, 5, 18);
  const p = new THREE.PMREMGenerator(gl);
  const rt = p.fromScene(s, 0.035, 0.1, 100);
  p.dispose();
  return rt.texture;
};

/** shadow window: square of `half` metres around the focus, DEPTH metres deep */
export const buildLights = (p: LightPreset, focus: [number, number], o: {map: number; half: number}) => {
  const g = new THREE.Group();
  const h = new THREE.HemisphereLight(p.hemi[0], p.hemi[1], p.hemi[2]);
  h.layers.enable(1);
  g.add(h);
  const F = new THREE.Vector3(focus[0], 0, -focus[1]);
  for (const l of p.lights) {
    const d = new THREE.DirectionalLight(l.color, l.k);
    d.layers.enable(1);
    const dir = new THREE.Vector3(l.from[0], l.from[2], -l.from[1]).normalize();
    d.position.copy(F).addScaledVector(dir, 26);
    d.target.position.copy(F);
    g.add(d, d.target);
    if (l.shadow && o.map > 0) {
      d.castShadow = true;
      d.shadow.mapSize.set(o.map, o.map);
      const c = d.shadow.camera;
      c.left = c.bottom = -o.half;
      c.right = c.top = o.half;
      c.near = 8;
      c.far = 42;
      d.shadow.bias = -0.0006;
      d.shadow.normalBias = 0.018;
      d.shadow.radius = (l.shadow * (c.far - c.near)) / (2 * o.half);
    }
  }
  return g;
};
