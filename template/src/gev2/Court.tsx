// E2A Graphics Engine V2: the court. One quad, everything analytic in the fragment shader (FIBA lines as signed distances:
// crisp at any zoom), hardwood from a neutral board texture coloured by the wood preset, varnish, planar reflection with Fresnel,
// and the FLOOR PROJECTION LAYER (floorLayer.ts) composited as light. Units: court metres (x, y from the baseline, y up).
import * as THREE from 'three';
import {staticFile} from 'remotion';
import {LOGO, LOGO_ASPECT} from '../brand.ts';
import {FLOOR, floorSize} from './floorLayer';
import {NOISE, patch, rep} from './shader';

export type Wood = {light: string; dark: string; tone: number; grain: number; gap: number; rough: number; reflect: number; sat?: number};
export const WOODS = {
  honeyMaple: {light: '#DDAE74', dark: '#BC8347', tone: 0.62, grain: 0.42, gap: 0.42, rough: 0.34, reflect: 1.0},
  naturalOak: {light: '#D3B48A', dark: '#A98558', tone: 0.75, grain: 0.75, gap: 0.5, rough: 0.42, reflect: 0.8},
  darkWalnut: {light: '#6E4A32', dark: '#3F281A', tone: 0.8, grain: 0.7, gap: 0.6, rough: 0.3, reflect: 1.35},
  ash: {light: '#C3B193', dark: '#9C8867', tone: 0.55, grain: 0.7, gap: 0.45, rough: 0.4, reflect: 0.85},
  whiteLab: {light: '#D3D7DD', dark: '#B4BBC6', tone: 0.45, grain: 0.22, gap: 0.45, rough: 0.28, reflect: 1.0},
  charcoal: {light: '#6B7180', dark: '#434956', tone: 0.75, grain: 0.7, gap: 0.6, rough: 0.3, reflect: 1.15},
  navyGlass: {light: '#113156', dark: '#0C2645', tone: 0.1, grain: 0.0, gap: 0.0, rough: 0.12, reflect: 2.4},
} satisfies Record<string, Wood>;
export type WoodName = keyof typeof WOODS;

export type CourtCfg = {
  wood: WoodName | Wood;
  /** line colour, painted areas ('' = bare wood); a = paint opacity */
  line: string; key: string; apron: string; circle: string; three?: string; paint?: number;
  surround: string;
  /** half width / depth of the painted apron beyond the lines */
  apronW?: number;
  logo?: {center?: number; key?: number; tint?: string; opacity?: number};
  word?: string; wordColor?: string;
  /** 'nba' = three-point line at 7.24 / 6.71 m and dashed free-throw circle; the court stays 28 x 15 m so FIBA plays fit */
  rules?: 'fiba' | 'nba';
  /** projection gain: emitted light and how much the floor darkens under the graphics */
  proj?: {gain?: number; under?: number; /** 0 = light on the floor, 1 = paint on it (needed on light floors, where light has no contrast) */ ink?: number};
  reflect?: number;
  /** lines glow (emissive), for the dark glass floors; grid = luminous 1 m measuring grid */
  lineGlow?: number; grid?: number;
};

const V = (h: string) => new THREE.Color(h);
const lum = (c: THREE.Color) => 0.3 * c.r + 0.6 * c.g + 0.1 * c.b;
let tex: {wood?: THREE.Texture; logo?: THREE.Texture} = {};
export const loadCourtTextures = async () => {
  if (tex.wood) return tex;
  const L = new THREE.TextureLoader();
  const [wood, logo] = await Promise.all([L.loadAsync(staticFile('gev2/floor/wood-detail.jpg')), L.loadAsync(staticFile(LOGO))]);
  wood.wrapS = wood.wrapT = THREE.RepeatWrapping;
  wood.anisotropy = 8;
  logo.colorSpace = THREE.SRGBColorSpace;
  logo.anisotropy = 8;
  tex = {wood, logo};
  return tex;
};

/** apron lettering (baseline + sidelines), painted once */
const wordTexture = (text: string) => {
  const c = document.createElement('canvas');
  c.width = 2048;
  c.height = 256;
  const g = c.getContext('2d')!;
  g.fillStyle = '#fff';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.letterSpacing = '14px';
  g.font = '400 208px Anton, Impact, sans-serif';
  g.fillText(text, 1024, 136, 2000);
  const t = new THREE.CanvasTexture(c);
  t.anisotropy = 8;
  return t;
};

const FRAG_PARS = /* glsl */ `
  varying vec3 vWP;
  uniform sampler2D uWood, uLogo, uWord, uProj, uRefl;
  uniform vec3 uLight, uDark, uLineC, uKeyC, uApronC, uCircleC, uThreeC, uSurround, uWordC;
  uniform vec4 uPaint;      // opacity of key, apron, circle, three
  uniform vec4 uWoodK;      // tone, grain, gap, roughness
  uniform vec4 uLogoK;      // centre width, key width, opacity, aspect
  uniform vec4 uProjR;      // x0, y0, w, h of the projected canvas
  uniform vec3 uProjK;      // gain, under, ink
  uniform vec4 uPool;       // light pool: centre x, y, r0, r1
  uniform float uPoolMin, uApronW, uReflK, uLineGlow, uWordOn, uGrid, uLineAuto;
  uniform mat4 uReflM;
  uniform vec2 uRules;      // corner three x, three radius
  uniform float uNba;
  uniform vec4 uFoot[20];   // contact shadows: ankle x, y, toe x, y of every shoe
  uniform float uFootK[20]; // 1 = on the floor, 0 = in the air
  uniform vec4 uBody[10];   // pelvis x, y, strength, radius
  float e2aAA(vec2 g) { return abs(dot(g, dFdx(vec2(vWP.x, -vWP.z)))) + abs(dot(g, dFdy(vec2(vWP.x, -vWP.z)))) + 1e-5; }
  // band of half width h around distance 0 with pixel footprint a (keeps its energy when thinner than a pixel)
  float e2aBand(float d, float h, float a) { return clamp((h - abs(d)) / a + 0.5, 0.0, 1.0) * min(1.0, 2.0 * h / a + 0.15); }
  float e2aIn(float d, float a) { return clamp(0.5 - d / a, 0.0, 1.0); }
  float e2aSeg(vec2 p, vec2 a, vec2 b) { vec2 q = p - a, d = b - a; return length(q - d * clamp(dot(q, d) / dot(d, d), 0.0, 1.0)); }
`;
const FRAG_COLOR = /* glsl */ `
  vec2 P = vec2(vWP.x, -vWP.z);
  float yN = min(P.y, 28.0 - P.y);              // both halves share the markings
  float aX = e2aAA(vec2(1.0, 0.0)), aY = e2aAA(vec2(0.0, 1.0));
  // ---- wood
  vec4 wd = texture2D(uWood, P / vec2(3.84, 7.68));
  float slow = e2aN2(P * vec2(0.55, 0.22)) - 0.5;
  float tone = clamp(0.5 + (wd.r - 0.5) * 1.6 * uWoodK.x + slow * 0.22, 0.0, 1.0);
  vec3 wood = mix(uDark, uLight, tone);
  wood *= 1.0 + (wd.g - 0.5) * 1.5 * uWoodK.y;
  wood *= mix(1.0, wd.b, uWoodK.z);
  vec3 C = wood;
  float woodRough = uWoodK.w * (0.82 + 0.5 * e2aN2(P * 1.7) * (0.6 + 0.8 * (1.0 - wd.g)));
  // ---- signed distances
  float dEdge = max(abs(P.x) - 7.5, -yN);                              // outside the court > 0
  float aE = max(aX, aY);
  float rB = length(vec2(P.x, yN - 1.575)); vec2 gB = vec2(P.x, yN - 1.575) / max(rB, 1e-4);
  float aB = e2aAA(gB);
  float dKey = max(abs(P.x) - 2.45, yN - 5.8);
  float rC = length(P - vec2(0.0, 14.0)); float aC = e2aAA((P - vec2(0.0, 14.0)) / max(rC, 1e-4));
  float rF = length(vec2(P.x, yN - 5.8)); float aF = e2aAA(vec2(P.x, yN - 5.8) / max(rF, 1e-4));
  float joinY = 1.575 + sqrt(uRules.y * uRules.y - uRules.x * uRules.x);
  float dThree = yN < joinY ? abs(P.x) - uRules.x : rB - uRules.y;     // > 0 = behind the line
  // ---- painted areas (paint keeps a little of the grain: it is on wood)
  float grainThrough = 0.90 + 0.10 * wd.b + (wd.g - 0.5) * 0.10;
  C = mix(C, uThreeC * grainThrough, uPaint.w * e2aIn(dThree, aB) * e2aIn(dEdge, aE));
  C = mix(C, uKeyC * grainThrough, uPaint.x * e2aIn(dKey, aE) * e2aIn(-yN, aY));
  C = mix(C, uCircleC * grainThrough, uPaint.z * e2aIn(rC - 1.8, aC));
  float inApron = e2aIn(-dEdge, aE);
  C = mix(C, uApronC * grainThrough, uPaint.y * inApron);
  float painted = max(max(uPaint.x * e2aIn(dKey, aE), uPaint.z * e2aIn(rC - 1.8, aC)), uPaint.y * inApron);
  woodRough = mix(woodRough, uWoodK.w * 1.12, painted * 0.6);
  // ---- logo decals
  if (uLogoK.z > 0.0) {
    vec2 q = 0.5 - vec2(P.x, P.y - 14.0) / vec2(uLogoK.x, uLogoK.x / uLogoK.w);   // readable from behind half court
    if (uLogoK.x > 0.0 && q.x > 0.0 && q.x < 1.0 && q.y > 0.0 && q.y < 1.0) { vec4 l = texture2D(uLogo, q); C = mix(C, l.rgb * grainThrough, l.a * uLogoK.z); }
    q = 0.5 - vec2(P.x, yN - 3.75) / vec2(uLogoK.y, uLogoK.y / uLogoK.w);
    if (uLogoK.y > 0.0 && P.y < 14.0 && q.x > 0.0 && q.x < 1.0 && q.y > 0.0 && q.y < 1.0) { vec4 l = texture2D(uLogo, q); C = mix(C, l.rgb * grainThrough, l.a * uLogoK.z); }
  }
  // ---- lettering on the apron
  if (uWordOn > 0.0) {
    float w = 0.0;
    vec2 q = vec2(0.5 - P.x / 9.6, (-P.y - 0.42) / 1.2);
    if (P.y < 0.0 && q.x > 0.0 && q.x < 1.0 && q.y > 0.0 && q.y < 1.0) w = texture2D(uWord, q).a;
    vec2 r = vec2(0.5 - sign(P.x) * (P.y - 7.0) / 9.6, (abs(P.x) - 7.95) / 1.2);
    if (abs(P.x) > 7.6 && r.x > 0.0 && r.x < 1.0 && r.y > 0.0 && r.y < 1.0) w = max(w, texture2D(uWord, r).a);
    C = mix(C, uWordC * grainThrough, w * uWordOn);
  }
  // ---- lines, 5 cm
  float L = 0.0; float h = 0.025;
  L = max(L, e2aBand(max(abs(P.x) - 7.525, abs(P.y - 14.0) - 14.025), h, aE));                      // boundary (outside the court)
  if (abs(P.x) < 7.5) L = max(L, e2aBand(P.y - 14.0, h, aY));                                         // centre line
  L = max(L, e2aBand(rC - 1.775, h, aC));                                                              // centre circle
  if (yN > 0.0) {
    L = max(L, e2aBand(max(abs(P.x) - 2.425, yN - 5.775), h, aE));                                    // key + free-throw line
    if (yN > 5.8) L = max(L, e2aBand(rF - 1.775, h, aF));                                              // free-throw semicircle
    else if (uNba > 0.5) L = max(L, e2aBand(rF - 1.775, h, aF) * smoothstep(0.0, 0.03, 0.197 - abs(fract(atan(P.x, 5.8 - yN) * 1.775 / 0.788) - 0.5) * 0.788));   // NBA: dashed half inside the key
    if (yN < joinY) L = max(L, e2aBand(abs(P.x) - uRules.x + 0.025, h, aX)); else L = max(L, e2aBand(rB - uRules.y + 0.025, h, aB));
    if (yN > 1.575) L = max(L, e2aBand(rB - 1.275, h, aB)); else if (yN > 1.2) L = max(L, e2aBand(abs(P.x) - 1.275, h, aX));
    float mx = abs(P.x) - 2.5;                                                                         // rebound places
    if (mx > -0.05 && mx < 0.12) {
      float m = 0.0;
      m = max(m, e2aBand(yN - 1.775, h, aY)); m = max(m, e2aBand(yN - 2.675 - 0.2, 0.2, aY)); m = max(m, e2aBand(yN - 3.95, h, aY)); m = max(m, e2aBand(yN - 4.825, h, aY));
      L = max(L, m * e2aIn(mx - 0.1, aX));
    }
    if (abs(P.x) > 7.5 && abs(P.x) < 7.72) L = max(L, e2aBand(yN - 8.325, h, aY));                    // throw-in mark
  }
  // a light line on light boards would vanish: there (and only there) it turns navy
  vec3 lineC = mix(uLineC, vec3(0.0033, 0.0116, 0.0467), uLineAuto * smoothstep(0.25, 0.4, dot(C, vec3(0.3, 0.6, 0.1))));
  C = mix(C, lineC * (0.93 + 0.07 * wd.b), L);
  woodRough = mix(woodRough, uWoodK.w * 1.15, L);
  // ---- beyond the apron
  float dOut = max(abs(P.x) - 7.5 - uApronW, abs(P.y - 14.0) - 14.0 - uApronW);
  float outside = e2aIn(-dOut, aE);
  C = mix(C, uSurround, outside);
  woodRough = mix(woodRough, 0.7, outside);
  // ---- floor projection layer: darken the wood under the graphics, then add their light
  vec2 qp = (P - uProjR.xy) / uProjR.zw;
  vec4 proj = vec4(0.0);
  if (qp.x > 0.0 && qp.x < 1.0 && qp.y > 0.0 && qp.y < 1.0) proj = texture2D(uProj, qp);
  C *= 1.0 - uProjK.y * proj.a * (1.0 - uProjK.z);
  C = mix(C, proj.rgb / max(1e-3, pow(proj.a, 2.2)), min(1.0, proj.a * 1.5) * uProjK.z);
  // ---- analytic contact shadows (stable: no screen-space noise): under each shoe and a wide one under the body
  float contact = 1.0;
  for (int i = 0; i < 20; i++) if (uFootK[i] > 0.01) {
    float d = e2aSeg(P, uFoot[i].xy, uFoot[i].zw);
    contact *= 1.0 - uFootK[i] * (0.62 * exp(-d * d / 0.0045) + 0.30 * exp(-d * d / 0.032));
  }
  for (int i = 0; i < 10; i++) if (uBody[i].z > 0.01) { vec2 q = P - uBody[i].xy; contact *= 1.0 - uBody[i].z * exp(-dot(q, q) / (uBody[i].w * uBody[i].w)); }
  diffuseColor.rgb = C;
  float poolD = length((P - uPool.xy) * vec2(1.0, 0.82));
  float pool = mix(uPoolMin, 1.0, 1.0 - smoothstep(uPool.z, uPool.w, poolD));
`;

/** mean colour of the boards (linear), for the light the floor sends back */
export const floorColor = (cfg: CourtCfg) => { const w: Wood = typeof cfg.wood === 'string' ? WOODS[cfg.wood] : cfg.wood; return new THREE.Color(w.light).lerp(new THREE.Color(w.dark), 0.5); };

export class Court {
  mesh: THREE.Mesh;
  canvas: HTMLCanvasElement;
  g: CanvasRenderingContext2D;
  private tProj: THREE.CanvasTexture;
  private dirty = true;
  u: Record<string, {value: any}>;
  constructor(cfg: CourtCfg, pool: {c: [number, number]; r0: number; r1: number; min: number}) {
    const w: Wood = typeof cfg.wood === 'string' ? WOODS[cfg.wood] : cfg.wood;
    const [cw, ch] = floorSize();
    this.canvas = document.createElement('canvas');
    this.canvas.width = cw;
    this.canvas.height = ch;
    this.g = this.canvas.getContext('2d')!;
    this.tProj = new THREE.CanvasTexture(this.canvas);
    this.tProj.colorSpace = THREE.SRGBColorSpace;
    this.tProj.anisotropy = 4;
    this.tProj.premultiplyAlpha = true;
    const paint = cfg.paint ?? 0.94;
    const nba = cfg.rules === 'nba';
    this.u = {
      uWood: {value: tex.wood}, uLogo: {value: tex.logo}, uWord: {value: cfg.word ? wordTexture(cfg.word) : null}, uProj: {value: this.tProj}, uRefl: {value: null},
      uLight: {value: V(w.light)}, uDark: {value: V(w.dark)}, uLineC: {value: V(cfg.line)}, uKeyC: {value: V(cfg.key || '#000000')}, uApronC: {value: V(cfg.apron || '#000000')},
      uCircleC: {value: V(cfg.circle || '#000000')}, uThreeC: {value: V(cfg.three || '#000000')}, uSurround: {value: V(cfg.surround)}, uWordC: {value: V(cfg.wordColor ?? cfg.line)},
      uPaint: {value: new THREE.Vector4(cfg.key ? paint : 0, cfg.apron ? paint : 0, cfg.circle ? paint : 0, cfg.three ? 0.55 : 0)},
      uWoodK: {value: new THREE.Vector4(w.tone, w.grain, w.gap, w.rough)},
      uLogoK: {value: new THREE.Vector4(cfg.logo?.center ?? 0, cfg.logo?.key ?? 0, cfg.logo ? cfg.logo.opacity ?? 0.95 : 0, LOGO_ASPECT)},
      uProjR: {value: new THREE.Vector4(FLOOR.x0, FLOOR.y0, FLOOR.x1 - FLOOR.x0, FLOOR.y1 - FLOOR.y0)},
      uProjK: {value: new THREE.Vector3(cfg.proj?.gain ?? 1.5, cfg.proj?.under ?? 0.72, cfg.proj?.ink ?? 0)},
      uPool: {value: new THREE.Vector4(pool.c[0], pool.c[1], pool.r0, pool.r1)}, uPoolMin: {value: pool.min}, uApronW: {value: cfg.apronW ?? 2.1},
      uReflK: {value: (cfg.reflect ?? 1) * w.reflect}, uLineGlow: {value: cfg.lineGlow ?? 0}, uLineAuto: {value: lum(V(w.light)) > 0.5 && lum(V(cfg.line)) > 0.5 ? 1 : 0}, uGrid: {value: cfg.grid ?? 0}, uWordOn: {value: cfg.word ? 0.9 : 0}, uReflM: {value: new THREE.Matrix4()},
      uFoot: {value: Array.from({length: 20}, () => new THREE.Vector4(99, 99, 99, 99))}, uFootK: {value: new Array(20).fill(0)}, uBody: {value: Array.from({length: 10}, () => new THREE.Vector4(99, 99, 0, 1))},
      uNba: {value: nba ? 1 : 0},
      uRules: {value: nba ? new THREE.Vector2(6.7056, 7.239) : new THREE.Vector2(6.6, 6.75)},
    };
    const m = patch(new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.4, metalness: 0}), 'court', (sh) => {
      Object.assign(sh.uniforms, this.u);
      sh.vertexShader = rep('varying vec3 vWP;\n' + sh.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\n vWP = (modelMatrix * vec4(position, 1.0)).xyz;');
      let f = NOISE + FRAG_PARS + sh.fragmentShader;
      f = rep(f, '#include <map_fragment>', FRAG_COLOR);
      f = rep(f, '#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(woodRough, 0.05, 1.0);');
      // the rims are there for the bodies: on the floor only the shadowed keys count, or the shadows wash out
      f = rep(f, '#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replace(/(vDirectionalShadowCoord\[ i \] \) : 1\.0;\s*)#endif/, '$1#else\n\t\tdirectLight.color *= 0.16;\n\t\t#endif'));
      f = rep(f, '#include <opaque_fragment>', /* glsl */ `
  outgoingLight = totalDiffuse * contact + reflectedLight.directSpecular * 0.6 * contact;
  { // planar reflection: the board normals break the mirror a little, Fresnel from the varnish
    vec4 rp = uReflM * vec4(vWP, 1.0);
    vec2 ruv = rp.xy / rp.w;
    float board = (wd.r - 0.5) * 0.010 + (wd.g - 0.5) * 0.004;
    ruv += vec2(board, board * 0.4) * (1.0 - outside);
    float cosV = saturate(dot(normalize(cameraPosition - vWP), vec3(0.0, 1.0, 0.0)));
    float F = 0.045 + 0.955 * pow(1.0 - cosV, 5.0);
    vec3 R = texture2D(uRefl, clamp(ruv, 0.002, 0.998)).rgb;
    // seen from above, the lamps in the varnish would compete with the graphics: their peaks are calmed there, the grazing shine stays
    float pk = max(R.r, max(R.g, R.b));
    R *= mix(1.0, (0.9 + 0.2 * max(0.0, pk - 0.9)) / max(pk, 0.9), smoothstep(0.35, 0.65, cosV));
    float k = uReflK * (1.0 - 0.75 * outside) * mix(1.0, wd.b, 0.5) * (1.12 - 0.5 * woodRough);
    outgoingLight = outgoingLight * (1.0 - min(0.6, F * k)) + R * min(1.0, F * 2.4 + 0.02) * k;
  }
  outgoingLight *= pool;
  if (uGrid > 0.0) { vec2 gq = abs(fract(P + 0.5) - 0.5); float gl = max(e2aBand(gq.x, 0.007, aX), e2aBand(gq.y, 0.007, aY)); outgoingLight += uLineC * gl * uGrid * (1.0 - outside) * (1.0 - L) * pool; }
  outgoingLight += proj.rgb * uProjK.x * (1.0 - uProjK.z) + uLineC * L * uLineGlow * (1.0 - outside);
  #include <opaque_fragment>`);
      sh.fragmentShader = f;
    });
    const geo = new THREE.PlaneGeometry(90, 90);
    geo.rotateX(-Math.PI / 2);
    this.mesh = new THREE.Mesh(geo, m);
    this.mesh.position.set(0, 0, -14);
    this.mesh.receiveShadow = true;
    this.mesh.name = 'court';
  }
  /** call after painting this.g */
  commit(painted: number) {
    if (painted || this.dirty) this.tProj.needsUpdate = true;
    this.dirty = painted > 0;
  }
}
