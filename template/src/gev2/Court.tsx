// E2A Graphics Engine V2: the court. One quad, everything analytic in the fragment shader (FIBA lines as signed distances:
// crisp at any zoom), hardwood from a neutral board texture coloured by the wood preset, varnish, planar reflection with Fresnel,
// and the FLOOR PROJECTION LAYER (floorLayer.ts) composited as light. Units: court metres (x, y from the baseline, y up).
import * as THREE from 'three';
import {staticFile} from 'remotion';
import {brand} from './brandTheme';
import {BALL_AT} from './ball/leather';
import {floorSize, floorWindow, type FloorWindow} from './floorLayer';
import {NOISE, patch, rep} from './shader';

export type Wood = {light: string; dark: string; tone: number; grain: number; gap: number; rough: number; reflect: number; sat?: number};
export const WOODS = {
  honeyMaple: {light: '#DDAE74', dark: '#BC8347', tone: 0.62, grain: 0.42, gap: 0.42, rough: 0.34, reflect: 1.0},
  naturalOak: {light: '#D3B48A', dark: '#A98558', tone: 0.75, grain: 0.75, gap: 0.5, rough: 0.42, reflect: 0.8},
  darkWalnut: {light: '#6E4A32', dark: '#3F281A', tone: 0.8, grain: 0.7, gap: 0.6, rough: 0.3, reflect: 1.35},
  ash: {light: '#C3B193', dark: '#9C8867', tone: 0.55, grain: 0.7, gap: 0.45, rough: 0.4, reflect: 0.85},
  /** honey maple with less orange: still warm, but the ball stands out from it (LOOK.md) */
  clearMaple: {light: '#DBB483', dark: '#B98B57', tone: 0.6, grain: 0.42, gap: 0.42, rough: 0.33, reflect: 1.0},
  /** amber brown, between oak and walnut: dark enough for light kits to glow, light enough for a midnight kit */
  smokedOak: {light: '#A8794B', dark: '#704A2A', tone: 0.72, grain: 0.62, gap: 0.55, rough: 0.3, reflect: 1.2},
  /** pale, matt, quiet boards: the floor of a drawing table */
  mattMaple: {light: '#CDB48C', dark: '#B79C74', tone: 0.34, grain: 0.3, gap: 0.34, rough: 0.72, reflect: 0.5},
  /** V2.1: maple as it lies in a hall: strips of 57 mm, a satin varnish that spreads the light, tones between straw and honey */
  courtMaple: {light: '#D8B286', dark: '#B48A5B', tone: 0.72, grain: 0.5, gap: 0.5, rough: 0.46, reflect: 0.9},
  /** the same boards, matt: nothing shines under the graphics */
  courtMatt: {light: '#D2B48A', dark: '#B4946A', tone: 0.5, grain: 0.36, gap: 0.42, rough: 0.7, reflect: 0.5},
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
  logo?: {center?: number; key?: number; /** width of the two logos beside the baseline lettering */ apron?: number; tint?: string; opacity?: number};
  word?: string; wordColor?: string; /** false = lettering on the baseline only: from the weak side the word of the near sideline stands on its head */ wordSides?: boolean;
  /** E2A identity in the floor, always quieter than the graphics. inlay: thin line inside the key, round the centre circle and along the
   *  apron; motto: rows of text in the paint (contrast 0..1); seams: a giant ball in the boards round the centre logo; stain: boards
   *  outside the three-point line are this much darker (spacing reads at a glance) */
  identity?: {inlay?: string; motto?: number; text?: string; seams?: number; stain?: number};
  /** follow light: how much the dark paint is lifted round every player (navy kit on navy paint) */
  halo?: number;
  /** floor graphics as far as this many metres from the baseline (default 15.6 = half court; 29.6 = the whole court) */
  reach?: number;
  /** 'nba' = three-point line at 7.24 / 6.71 m and dashed free-throw circle; the court stays 28 x 15 m so FIBA plays fit */
  rules?: 'fiba' | 'nba';
  /** projection gain: emitted light and how much the floor darkens under the graphics */
  proj?: {gain?: number; under?: number; /** 0 = light on the floor, 1 = paint on it (needed on light floors, where light has no contrast) */ ink?: number};
  reflect?: number;
  /** varnish: lobe = roughness of the lamp sheen (0.05 gloss, 0.075 satin, 0.12 to 0.2 matt), sheen = its strength, mirror = share of the mirror image */
  /** ... cap = the mirror image never carries more than this share of the light of the thing (V2.1, default 0.32; 1 = as in V2), fade = height in metres over which it dies away
   *  (default 0.9), paint = share left on painted areas (default 0.5) */
  varnish?: {lobe?: number; sheen?: number; mirror?: number; cap?: number; fade?: number; paint?: number};
  /** boards: width factor (1 = 60 mm, 0.95 = 57 mm maple strips), colour variation from board to board 0..1, across = laid from sideline to sideline instead of along the court */
  boards?: {width?: number; hue?: number; across?: boolean};
  /** V3: the plates of a portable floor. w, l = size in metres (1.22 x 2.44 = 4 x 8 feet), tone = difference in colour from plate to plate (0.03 to 0.08), seam = how dark the joint is 0..1 */
  panels?: {w?: number; l?: number; tone?: number; seam?: number};
  /** V3: the light banks of the roof as the varnish shows them: soft rectangles that travel with the camera, broken by the boards and hidden where a player stands in the way.
   *  sx, sy = distance between banks across / along the court, hx, hy = half size of a bank, h = height, k = strength (0 = off), blur = metres of blur per metre of way (0.05 gloss, 0.1 satin),
   *  wear = how uneven the coat is 0..1, cap = the sheen never adds more light than this,
   *  field = half size of the field of banks round the centre of the court (default 10 x 18 m; 16 x 32 also puts them over the stands: the key shines too),
   *  paint = share of them on painted floor 0..1 (default 1; on dark paint a soft white light reads as haze),
   *  high = share of them for a camera that looks down on the floor 0..1 (default 1; 0 = they come only as the camera goes down to court level, as the sheen of a satin coat does) */
  banks?: {sx?: number; sy?: number; hx?: number; hy?: number; h?: number; k?: number; blur?: number; wear?: number; cap?: number; field?: [number, number]; paint?: number; high?: number};
  /** lines glow (emissive), for the dark glass floors; grid = luminous 1 m measuring grid */
  lineGlow?: number; grid?: number;
};

/** lamps the varnish shows: groups of the truss and roof lamps, few on purpose (play x, y, height, strength) */
export type Lamps = {at: [number, number, number, number][]; color?: string; k?: number};
const LAMPS = 8;
export const LAMP_GROUPS: Lamps = {at: [[-8.4, -15, 15, 0.8], [-2.4, -15, 15, 1], [4.6, -15, 15, 0.9], [10.5, -15, 15, 0.7], [-6, -3, 11, 0.55], [1.2, -3, 11, 0.7], [7, -3, 11, 0.5], [0, 5.5, 11, 0.4]]};

const V = (h: string) => new THREE.Color(h);
const lum = (c: THREE.Color) => 0.3 * c.r + 0.6 * c.g + 0.1 * c.b;
let tex: {wood?: THREE.Texture; logo?: THREE.Texture; of?: string} = {};
export const loadCourtTextures = async () => {
  if (tex.wood && tex.of === brand().logo) return tex;
  const L = new THREE.TextureLoader();
  const [wood, logo] = await Promise.all([tex.wood ?? L.loadAsync(staticFile('gev2/floor/wood-detail.jpg')), L.loadAsync(staticFile(brand().logo))]);
  wood.wrapS = wood.wrapT = THREE.RepeatWrapping;
  wood.anisotropy = 8;
  logo.colorSpace = THREE.SRGBColorSpace;
  logo.anisotropy = 8;
  tex = {wood, logo, of: brand().logo};
  return tex;
};

/** rows of the motto for the tone-on-tone pattern in the paint: seamless tile, every second row shifted by half */
const mottoTexture = (text: string) => {
  const c = document.createElement('canvas');
  c.width = 1024;
  c.height = 512;
  const g = c.getContext('2d')!;
  g.fillStyle = '#000';
  g.fillRect(0, 0, 1024, 512);
  g.fillStyle = '#fff';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.font = '400 118px Anton, Impact, sans-serif';
  const w = g.measureText(text).width, k = Math.min(1, 900 / w);
  for (const [y, xs] of [[128, [512]], [384, [0, 1024]]] as [number, number[]][]) for (const x of xs) { g.save(); g.translate(x, y); g.scale(k, 1); g.fillText(text, 0, 8); g.restore(); }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  return t;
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
  #define LAMPS ${LAMPS}
  varying vec3 vWP; varying float vLogo; varying vec2 vPool;
  uniform sampler2D uWood, uLogo, uWord, uProj, uRefl, uMotto;
  uniform vec3 uInlayC; uniform vec4 uIdent;   // inlay, motto, seams, stain
  uniform vec4 uLamp[LAMPS];                   // lamp groups in the roof: play x, y, height, strength
  uniform vec3 uLampC; uniform vec4 uVarnish;  // lobe, sheen, mirror, width of the apron logos
  uniform float uHalo;
  uniform vec4 uMirror;     // cap, fade height, share on paint, colour variation of the boards
  uniform vec2 uBoard;      // board size factor across, along
  uniform vec4 uPanel;      // V3 plates: 1 / width, 1 / length, tone, seam
  uniform vec4 uBankG, uBankK; uniform float uBankC, uBankP, uBankH; uniform vec2 uBankW;  // V3 light banks: spacing x, y, half size x, y | height, strength, blur per metre, wear | cap | half size of the field of banks | uBankP share on painted floor, uBankH share from above
  uniform vec4 uBallP;      // ball: x, y, height of its centre, radius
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
  float e2aBox(float d, float h, float s) { return 0.5 * (tanh(1.2 * (h - d) / s) + tanh(1.2 * (h + d) / s)); }   // a slab of half width h, blurred by s
  float e2aRow(float q, float cell, float h, float s) { float d = (fract(q / cell + 0.5) - 0.5) * cell; return e2aBox(d, h, s) + e2aBox(d - cell, h, s) + e2aBox(d + cell, h, s); }
  float e2aSeg(vec2 p, vec2 a, vec2 b) { vec2 q = p - a, d = b - a; return length(q - d * clamp(dot(q, d) / dot(d, d), 0.0, 1.0)); }
`;
const FRAG_COLOR = /* glsl */ `
  vec2 P = vec2(vWP.x, -vWP.z);
  float yN = min(P.y, 28.0 - P.y);              // both halves share the markings
  float aX = e2aAA(vec2(1.0, 0.0)), aY = e2aAA(vec2(0.0, 1.0));
  // ---- wood
  vec4 wd = texture2D(uWood, (uBoard.y < 0.0 ? P.yx : P) / (vec2(3.84, 7.68) * abs(uBoard)));
  float slow = e2aN2(P * vec2(0.55, 0.22)) - 0.5;
  float tone = clamp(0.5 + (wd.r - 0.5) * 1.6 * uWoodK.x + slow * 0.22, 0.0, 1.0);
  vec3 wood = mix(uDark, uLight, tone);
  wood *= 1.0 + (wd.g - 0.5) * 1.5 * uWoodK.y;
  wood *= mix(1.0, wd.b, uWoodK.z);
  if (uMirror.w > 0.0) { float hq = fract(wd.r * 7.31); wood *= mix(vec3(1.0), hq < 0.5 ? vec3(1.06, 0.985, 0.90) : vec3(0.97, 1.0, 1.05), uMirror.w * abs(2.0 * hq - 1.0)); }   // some boards are redder, some paler
  if (uPanel.z > 0.0) {   // the plates of a portable floor, laid like bricks: every plate comes from another pack of maple
    vec2 pq = P.yx * uPanel.yx; pq.x += 0.5 * mod(floor(pq.y), 2.0); vec2 pc = floor(pq), pf = 0.5 - abs(fract(pq) - 0.5);
    float ph = fract(sin(dot(pc, vec2(12.9898, 78.233))) * 43758.5453), pw = fract(ph * 57.31);
    wood *= (1.0 + uPanel.z * (2.0 * ph - 1.0)) * mix(vec3(1.0), pw < 0.5 ? vec3(1.05, 0.99, 0.91) : vec3(0.97, 1.0, 1.06), uPanel.z * 6.0 * abs(2.0 * pw - 1.0));
    wood *= 1.0 - uPanel.w * max(e2aBand(pf.x / uPanel.y, 0.0016, aY), e2aBand(pf.y / uPanel.x, 0.0016, aX));
  }
  float rH = length(P - vec2(0.0, 14.0));
  if (uIdent.z > 0.0) {   // a giant ball round the centre logo, like a darker stain of the boards
    // radius 5.2 m: it stays between the two three-point lines, so no seam can be read as a line of the play
    vec2 b = vec2(P.x, P.y - 14.0) / 5.2; float hb = 0.011, ab = max(aX, aY) / 5.2;
    float sm = e2aBand(rH / 5.2 - 1.0, hb, ab);
    if (rH < 5.2) sm = max(sm, e2aBand(length(b - vec2(sign(b.x) * 1.42, 0.0)) - 0.98, hb, ab));
    wood *= 1.0 - uIdent.z * sm * smoothstep(1.95, 2.1, rH);
  }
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
  C *= 1.0 - uIdent.w * e2aIn(-dThree, aB) * e2aIn(dEdge, aE);
  // ---- painted areas (paint keeps a little of the grain: it is on wood)
  float grainThrough = 0.90 + 0.10 * wd.b + (wd.g - 0.5) * 0.10;
  C = mix(C, uThreeC * grainThrough, uPaint.w * e2aIn(dThree, aB) * e2aIn(dEdge, aE));
  C = mix(C, uKeyC * grainThrough, uPaint.x * e2aIn(dKey, aE) * e2aIn(-yN, aY));
  C = mix(C, uCircleC * grainThrough, uPaint.z * e2aIn(rC - 1.8, aC));
  float inApron = e2aIn(-dEdge, aE);
  C = mix(C, uApronC * grainThrough, uPaint.y * inApron);
  float painted = max(max(uPaint.x * e2aIn(dKey, aE), uPaint.z * e2aIn(rC - 1.8, aC)), uPaint.y * inApron);
  woodRough = mix(woodRough, uWoodK.w * 1.12, painted * 0.6);
  if (uIdent.y > 0.0) {   // the motto, tone on tone in key and circle; it fades out before the letters get smaller than a few pixels
    vec2 mq = vec2(-P.x * 0.94 - P.y * 0.34, P.x * 0.34 - P.y * 0.94) / vec2(2.56, 1.28);   // reads from behind half court, rising to the right
    float in2 = max(uPaint.x * e2aIn(dKey + 0.16, aE) * e2aIn(0.1 - yN, aY), uPaint.z * e2aIn(rC - 1.7, aC));
    C *= 1.0 + uIdent.y * texture2D(uMotto, mq).r * in2 * (1.0 - smoothstep(0.02, 0.05, aE));
  }
  // ---- logo decals
  if (uLogoK.z > 0.0) {
    vec2 q = 0.5 - vec2(P.x, P.y - 14.0) / vec2(uLogoK.x, uLogoK.x / uLogoK.w);   // readable from behind half court
    if (uLogoK.x > 0.0 && q.x > 0.0 && q.x < 1.0 && q.y > 0.0 && q.y < 1.0) { vec4 l = texture2D(uLogo, q); C = mix(C, l.rgb * grainThrough, l.a * uLogoK.z * vLogo); }
    q = 0.5 - vec2(P.x, yN - 3.75) / vec2(uLogoK.y, uLogoK.y / uLogoK.w);
    if (uLogoK.y > 0.0 && P.y < 14.0 && q.x > 0.0 && q.x < 1.0 && q.y > 0.0 && q.y < 1.0) { vec4 l = texture2D(uLogo, q); C = mix(C, l.rgb * grainThrough, l.a * uLogoK.z); }
  }
  if (uVarnish.w > 0.0 && P.y < 0.0) {   // logo left and right of the baseline lettering
    vec2 q = 0.5 - vec2(abs(P.x) - 6.35, -P.y - 1.04) * vec2(sign(P.x), -1.0) / vec2(uVarnish.w, uVarnish.w / uLogoK.w);
    if (q.x > 0.0 && q.x < 1.0 && q.y > 0.0 && q.y < 1.0) { vec4 l = texture2D(uLogo, q); C = mix(C, l.rgb * grainThrough, l.a * 0.95); }
  }
  // ---- lettering on the apron
  if (uWordOn > 0.0) {
    float w = 0.0;
    vec2 q = vec2(0.5 - P.x / 9.6, (-P.y - 0.42) / 1.2);
    if (P.y < 0.0 && q.x > 0.0 && q.x < 1.0 && q.y > 0.0 && q.y < 1.0) w = texture2D(uWord, q).a;
    vec2 r = vec2(0.5 - sign(P.x) * (P.y - 7.0) / 9.6, (abs(P.x) - 7.95) / 1.2);
    if (abs(P.x) > 7.6 && uWordOn > 0.89 && r.x > 0.0 && r.x < 1.0 && r.y > 0.0 && r.y < 1.0) w = max(w, texture2D(uWord, r).a);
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
  if (uIdent.x > 0.0) {   // gold inlay: inside the key, round the centre circle, along the outer edge of the apron
    float I = e2aBand(max(abs(P.x) - 2.25, max(yN - 5.6, 0.2 - yN)), 0.014, aE) * step(0.001, uPaint.x);
    I = max(I, e2aBand(rC - 1.92, 0.016, aC));
    I = max(I, e2aBand(max(abs(P.x) - 7.5, abs(P.y - 14.0) - 14.0) - uApronW + 0.13, 0.022, aE));
    C = mix(C, uInlayC * grainThrough, I * uIdent.x * (1.0 - L));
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
  float contact = 1.0, follow = 0.0;
  for (int i = 0; i < 20; i++) if (uFootK[i] > 0.01) {
    // V2.1: dark up to the edge of the sole (half width 4.2 cm) and a line of 2 cm outside of it, then the soft one: the shoe stands ON the boards
    float d = e2aSeg(P, uFoot[i].xy, uFoot[i].zw - 0.035 * normalize(uFoot[i].zw - uFoot[i].xy + 1e-5)), o = max(0.0, d - 0.042);
    contact *= 1.0 - uFootK[i] * (0.56 * exp(-o * o / 0.00050) + 0.34 * exp(-d * d / 0.032));
  }
  { vec2 q = P - uBallP.xy; float h = max(uBallP.z, uBallP.w), r = uBallP.w; contact *= 1.0 - 0.93 * clamp(r * r * h / pow(dot(q, q) + h * h, 1.5), 0.0, 1.0); }   // a sphere over a plane: exact
  for (int i = 0; i < 10; i++) if (uBody[i].z > 0.01) { vec2 q = P - uBody[i].xy; contact *= 1.0 - uBody[i].z * exp(-dot(q, q) / (uBody[i].w * uBody[i].w)); follow += exp(-dot(q, q) / 1.1); }
  contact = max(contact, 0.16);                                          // shade of a hall full of light, never a hole
  C *= 1.0 + uHalo * min(1.0, follow) * (1.0 - smoothstep(0.02, 0.16, dot(C, vec3(0.3, 0.6, 0.1))));
  diffuseColor.rgb = C;
  float poolD = length((P - vPool) * vec2(1.0, 0.82));
  float pool = mix(uPoolMin, 1.0, 1.0 - smoothstep(uPool.z, uPool.w, poolD));
`;

/** mean colour of the boards (linear), for the light the floor sends back */
export const floorColor = (cfg: CourtCfg) => { const w: Wood = typeof cfg.wood === 'string' ? WOODS[cfg.wood] : cfg.wood; return new THREE.Color(w.light).lerp(new THREE.Color(w.dark), 0.5); };

export class Court {
  mesh: THREE.Mesh;
  canvas: HTMLCanvasElement;
  g: CanvasRenderingContext2D;
  /** part of the floor that graphics can be drawn on */
  window: FloorWindow;
  private tProj: THREE.CanvasTexture;
  private dirty = true;
  u: Record<string, {value: any}>;
  private lampC?: THREE.Color;
  constructor(cfg: CourtCfg, pool: {c: [number, number]; r0: number; r1: number; min: number; lamps?: Lamps; follow?: number}) {
    const w: Wood = typeof cfg.wood === 'string' ? WOODS[cfg.wood] : cfg.wood;
    const F = (this.window = floorWindow(cfg.reach)), [cw, ch] = floorSize(F);
    this.canvas = document.createElement('canvas');
    this.canvas.width = cw;
    this.canvas.height = ch;
    this.g = this.canvas.getContext('2d')!;
    this.tProj = new THREE.CanvasTexture(this.canvas);
    this.tProj.colorSpace = THREE.SRGBColorSpace;
    this.tProj.anisotropy = 4;
    this.tProj.premultiplyAlpha = true;
    const paint = cfg.paint ?? 0.94;
    const nba = cfg.rules === 'nba', id = cfg.identity ?? {}, vn = cfg.varnish ?? {}, lamps = pool.lamps ?? LAMP_GROUPS, pn = cfg.panels, bk = cfg.banks;
    this.u = {
      uWood: {value: tex.wood}, uLogo: {value: tex.logo}, uWord: {value: cfg.word ? wordTexture(cfg.word) : null}, uProj: {value: this.tProj}, uRefl: {value: null},
      uLight: {value: V(w.light)}, uDark: {value: V(w.dark)}, uLineC: {value: V(cfg.line)}, uKeyC: {value: V(cfg.key || '#000000')}, uApronC: {value: V(cfg.apron || '#000000')},
      uCircleC: {value: V(cfg.circle || '#000000')}, uThreeC: {value: V(cfg.three || '#000000')}, uSurround: {value: V(cfg.surround)}, uWordC: {value: V(cfg.wordColor ?? cfg.line)},
      uPaint: {value: new THREE.Vector4(cfg.key ? paint : 0, cfg.apron ? paint : 0, cfg.circle ? paint : 0, cfg.three ? 0.55 : 0)},
      uWoodK: {value: new THREE.Vector4(w.tone, w.grain, w.gap, w.rough)},
      uLogoK: {value: new THREE.Vector4(cfg.logo?.center ?? 0, cfg.logo?.key ?? 0, cfg.logo ? cfg.logo.opacity ?? 0.95 : 0, brand().aspect)},
      uProjR: {value: new THREE.Vector4(F.x0, F.y0, F.x1 - F.x0, F.y1 - F.y0)},
      uProjK: {value: new THREE.Vector3(cfg.proj?.gain ?? 1.5, cfg.proj?.under ?? 0.72, cfg.proj?.ink ?? 0)},
      uPool: {value: new THREE.Vector4(pool.c[0], pool.c[1], pool.r0, pool.r1)}, uPoolMin: {value: pool.min}, uFollow: {value: pool.follow ?? 0}, uApronW: {value: cfg.apronW ?? 2.1},
      uReflK: {value: (cfg.reflect ?? 1) * w.reflect}, uLineGlow: {value: cfg.lineGlow ?? 0}, uLineAuto: {value: lum(V(w.light)) > 0.6 && lum(V(cfg.line)) > 0.5 ? 1 : 0}, uGrid: {value: cfg.grid ?? 0}, uWordOn: {value: cfg.word ? (cfg.wordSides === false ? 0.88 : 0.9) : 0}, uReflM: {value: new THREE.Matrix4()},
      uFoot: {value: Array.from({length: 20}, () => new THREE.Vector4(99, 99, 99, 99))}, uFootK: {value: new Array(20).fill(0)}, uBody: {value: Array.from({length: 10}, () => new THREE.Vector4(99, 99, 0, 1))},
      uMotto: {value: id.motto ? mottoTexture(id.text ?? brand().motto) : null}, uInlayC: {value: V(id.inlay ?? '#C9A24D')}, uIdent: {value: new THREE.Vector4(id.inlay ? 1 : 0, id.motto ?? 0, id.seams ?? 0, id.stain ?? 0)}, uHalo: {value: cfg.halo ?? 0},
      uLamp: {value: Array.from({length: LAMPS}, (_, i) => new THREE.Vector4(...(lamps.at[i] ?? [0, 0, 10, 0])))}, uLampC: {value: V(lamps.color ?? '#FFF1DC')},
      uVarnish: {value: new THREE.Vector4(vn.lobe ?? 0.075, (vn.sheen ?? 1) * (lamps.k ?? 1), vn.mirror ?? 1, cfg.logo?.apron ?? 0)},
      uNba: {value: nba ? 1 : 0},
      uPanel: {value: new THREE.Vector4(1 / (pn?.w ?? 1.22), 1 / (pn?.l ?? 2.44), pn ? pn.tone ?? 0.05 : 0, pn?.seam ?? 0.25)},
      uBankG: {value: new THREE.Vector4(bk?.sx ?? 4.2, bk?.sy ?? 5.2, bk?.hx ?? 0.45, bk?.hy ?? 1.1)}, uBankK: {value: new THREE.Vector4(bk?.h ?? 12, bk?.k ?? 0, bk?.blur ?? 0.075, bk?.wear ?? 0.5)}, uBankC: {value: bk?.cap ?? 0.5}, uBankP: {value: bk?.paint ?? 1}, uBankH: {value: bk?.high ?? 1}, uBankW: {value: new THREE.Vector2(...(bk?.field ?? [10, 18]))},
      uMirror: {value: new THREE.Vector4(vn.cap ?? 0.32, vn.fade ?? 0.9, vn.paint ?? 0.5, cfg.boards?.hue ?? 0)}, uBoard: {value: new THREE.Vector2(cfg.boards?.width ?? 1, cfg.boards?.across ? -1 : 1)}, uBallP: BALL_AT,
      uRules: {value: nba ? new THREE.Vector2(6.7056, 7.239) : new THREE.Vector2(6.6, 6.75)},
    };
    const m = patch(new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.4, metalness: 0}), 'court', (sh) => {
      Object.assign(sh.uniforms, this.u);
      sh.vertexShader = rep('varying vec3 vWP; varying float vLogo; varying vec2 vPool; uniform vec4 uLogoK, uPool, uBody[10]; uniform float uFollow;\n' + sh.vertexShader, '#include <begin_vertex>', `#include <begin_vertex>
        vWP = (modelMatrix * vec4(position, 1.0)).xyz;
        { vec3 m = vec3(0.0); for (int i = 0; i < 10; i++) if (uBody[i].z > 0.01) m += vec3(clamp(uBody[i].xy, vec2(-7.5, 0.0), vec2(7.5, 14.0)), 1.0);      // mean place of the players
          vPool = m.z > 3.5 ? mix(uPool.xy, m.xy / m.z, uFollow) : uPool.xy; }
        vLogo = 1.0;                                              // a centre logo cut by the edge of the picture goes quiet; it comes back as soon as all of it is in
        for (int i = 0; i < 4 && uLogoK.x > 0.0; i++) {
          vec4 c = projectionMatrix * viewMatrix * vec4(uLogoK.x * (i < 2 ? 0.5 : -0.5), 0.0, uLogoK.x / uLogoK.w * (i % 2 == 0 ? 0.5 : -0.5) - 14.0, 1.0);
          vLogo = min(vLogo, 1.0 - 0.62 * smoothstep(0.93, 1.04, c.w > 0.0 ? max(abs(c.x), abs(c.y)) / c.w : 2.0));
        }`);
      let f = NOISE + FRAG_PARS + sh.fragmentShader;
      f = rep(f, '#include <map_fragment>', FRAG_COLOR);
      f = rep(f, '#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(woodRough, 0.05, 1.0);');
      // the rims are there for the bodies: on the floor only the shadowed keys count, or the shadows wash out
      f = rep(f, '#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replace(/(vDirectionalShadowCoord\[ i \] \) : 1\.0;\s*)#endif/, '$1#else\n\t\tdirectLight.color *= 0.16;\n\t\t#endif'));
      f = rep(f, '#include <opaque_fragment>', /* glsl */ `
  outgoingLight = totalDiffuse * contact + reflectedLight.directSpecular * 0.6 * contact;
  { // varnish. Mirror image: every board lies a little differently and breaks it, Fresnel makes it strong at court level and faint from above
    vec4 rp = uReflM * vec4(vWP, 1.0);
    vec2 ruv = rp.xy / rp.w;
    vec2 tilt = vec2((wd.r - 0.5) * 0.9 + (wd.g - 0.5) * 0.35, (wd.r - 0.5) * 0.35) * (1.0 - outside);
    ruv += tilt * 0.010;
    vec3 Vn = normalize(cameraPosition - vWP);
    float cosV = saturate(Vn.y), graze = 1.0 - smoothstep(0.18, 0.62, cosV);
    float F = 0.045 + 0.955 * pow(1.0 - cosV, 5.0);
    vec3 R = texture2D(uRefl, clamp(ruv, 0.002, 0.998)).rgb;
    // boards and lamps never outshine the graphics on the floor: their peaks are compressed, more so from above
    float pk = max(R.r, max(R.g, R.b));
    R *= 1.0 / (1.0 + max(0.0, pk - mix(0.35, 0.8, graze)) * mix(2.6, 0.7, graze));
    float gloss = (1.0 - 0.75 * outside) * mix(1.0, wd.b, 0.5) * (1.12 - 0.5 * woodRough) * mix(1.0, uMirror.z, painted * (1.0 - outside));
    // the painted apron lies right under the boards: from above their text would be readable in it
    float k = uReflK * uVarnish.z * gloss * mix(1.0, mix(0.3, 1.0, graze), inApron);
    // sheen of the lamps: one lobe per lamp group in slope space; a grazing view stretches it along the view by itself, as on real varnish
    float sh = 0.0, a2 = uVarnish.x * uVarnish.x * (0.7 + 1.2 * woodRough);
    for (int i = 0; i < LAMPS; i++) {
      vec3 Hv = normalize(vec3(uLamp[i].x, uLamp[i].z, -uLamp[i].y) - vWP) + Vn;
      vec2 sl = Hv.xz / Hv.y + tilt * 0.11; float g = 1.0 + dot(sl, sl) / a2;
      sh += uLamp[i].w / (g * g);
    }
    float bank = 0.0;
    if (uBankK.y > 0.0) {   // V3: follow the mirrored ray up to the roof; the banks there are rectangles, blurred by the coat and by the length of the way
      float fine = 1.0 / (1.0 + aE * aE / 0.0002);                                             // boards of a few pixels must not glitter when the camera moves
      vec2 tb = tilt * mix(0.045, 0.008, painted * (1.0 - outside)) * fine;                    // bare boards break the image, paint and its thicker coat keep it whole
      vec3 Rb = reflect(-Vn, normalize(vec3(tb.x, 1.0, tb.y)));
      vec2 dir = vec2(Rb.x, -Rb.z) / max(0.08, Rb.y), Q = P + dir * uBankK.x;
      float way = uBankK.x * length(vec3(dir, 1.0));
      float gl = way * uBankK.z * (0.55 + 0.9 * woodRough + uBankK.w * (e2aN2(P * vec2(0.8, 0.3) + 7.0) - 0.5 + 0.6 * (e2aN2(P * vec2(3.1, 0.9)) - 0.5)));
      vec2 vd = normalize(dir + 1e-4), as = mix(vec2(gl), vec2(gl * length(vec3(dir, 1.0))), abs(vd));   // a slanting ray smears the bank along the view
      // two lobes, as on a real coat: the clear top (sharp) over the satin one (four times wider)
      vec2 a1 = as * 0.45, a2b = as * 1.8;
      bank = 0.62 * e2aRow(Q.x, uBankG.x, uBankG.z, a1.x) * e2aRow(Q.y - 14.0, uBankG.y, uBankG.w, a1.y) + 0.38 * e2aRow(Q.x, uBankG.x, uBankG.z, a2b.x) * e2aRow(Q.y - 14.0, uBankG.y, uBankG.w, a2b.y);
      bank *= e2aBox(Q.x, uBankW.x, as.x + 1.5) * e2aBox(Q.y - 14.0, uBankW.y, as.y + 1.5);
      float bl = 1.0;                                                                          // players stand in the way of the light: dark streaks from the feet towards the eye
      for (int i = 0; i < 10; i++) if (uBody[i].z > 0.01) { float d = e2aSeg(uBody[i].xy, P, P + dir * 1.75); bl *= 1.0 - 0.85 * exp(-d * d / 0.05); }
      bank *= uBankK.y * F * gloss * bl * mix(1.0, uBankP, painted) * mix(uBankH, 1.0, graze); bank = bank / (1.0 + bank / uBankC) * contact;          // rounds off towards the cap: a light, never a grey tile
    }
    float mir = min(uMirror.x, min(0.9, F * mix(1.0, 2.5, graze) + 0.012) * k);      // V2.1: never brighter than a third of the thing itself, and nothing shines out of a contact shadow
    outgoingLight = outgoingLight * (1.0 - min(0.55, F * k) * min(1.0, uMirror.x / 0.55)) + R * mir * contact
      + uLampC * bank + uLampC * sh * uVarnish.y * uReflK * gloss * (0.14 + 1.5 * graze) * min(1.0, F * 2.0);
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
  /** share of the roof lamps that burn (World.ts `house`): sheen of the varnish */
  power(hall: number) {
    this.lampC ??= (this.u.uLampC.value as THREE.Color).clone();
    (this.u.uLampC.value as THREE.Color).copy(this.lampC).multiplyScalar(hall);
  }
  commit(painted: number) {
    if (painted || this.dirty) this.tProj.needsUpdate = true;
    this.dirty = painted > 0;
  }
}
