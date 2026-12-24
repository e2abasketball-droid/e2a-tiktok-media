// E2A Graphics Engine V2.1: how skin is lit. Numbers per finish (SKIN) and the GLSL that Athlete.tsx skinMaterial() puts into three.js' physical shader.
// Everything is glued to the body (vBind = bind-space metres) and is a pure function of the picture: no clock, no texture of its own.
// Tests and measurements: docs/graphics-engine-v2/ATHLETES_V2.md, section Skin V2.1. No imports: glsl_dump.mjs, the engine and the tests read the same file.

export type SkinLook = {
  /** strength of the painted relief (muscles, tendons, veins, nails): normal map */ normal: number;
  /** factor over the painted gloss map */ rough: number;
  /** specular intensity (1 = plastic, skin is about 0.7) */ spec: number;
  /** second glossy coat (three.js clearcoat; 0 = none, it costs 25 % of the shader) */ coat: number;
  /** how much of the painted detail stays */ detail: number;
  /** width of the soft terminator (cheap subsurface look), red further than green and blue */ wrap: number;
  /** damp patches */ sweat: number;
  /** fine relief of the skin (two grains, 2.6 and 1.3 mm), height in hundredths of a millimetre; close only: gone before a grain is two pixels wide */ pores: number;
  /** colour of the paint that stays, 1 = all of it */ sat: number;
  /** density of the pigment of DEEP skin (tones 3 to 6): its paint to this power and with all its colour, so it stays brown and deep under the white fill light of V2.1
   *  (without it, 1, the darkest four of the ten came out pale and grey). Light skin keeps `sat` */ pigment: number;
  /** V3: zones of the body. Shine only where a player really sweats (forehead, nose, tops of the shoulders), arms, legs and cheeks drier; a little blood in nose,
   *  cheeks and ears (less on deep skin). 0 = V2.1 (one even sheen everywhere) */ zones: number;
  /** V3, LIGHT skin only (tones 1 and 2, table LIGHT): all of its paint colour and a little density, so it stays warm and does not go pale grey-pink (E10). 0 = V2.1 */ warm: number;
  /** how far light runs under the skin: the red part sees the form, the blue part sees every pore (0 = all see the same) */ bleed: number;
  /** light that shines through ears and fingers from behind */ through: number;
  /** bright edge against the dark (0.55 in V2: looked like wax) */ rim: number;
  /** more fill light on dark skin only, like the white board of a portrait photographer: its shadows keep their form */ open: number;
  /** brightest that lit skin gets in scene light (film shoulder that starts at 45 % of it, hue stays); 0 = no limit */ limit: number;
  /** how much of the painted relief goes away on the front of the shoulder: with the arm forward its triangles are squeezed and the relief turned over there
   *  (facets and black specks under a side light, seen on the close-up of a face) */ fold: number;
  /** V3: muscle and tendon relief of arms and legs (calf, vastus medialis, knee, hamstring tendons, deltoid, biceps, triceps, forearm), glued to the bones
   *  (table MUSCLES, times RELIEF.k), stronger on a bent, loaded leg. 0 = V2.1 (smooth tubes) */ muscle: number;
};
export const SKIN: Record<'stylised' | 'semi' | 'realistic', SkinLook> = {
  stylised: {normal: 0.25, rough: 1.35, spec: 0.45, coat: 0, detail: 0.4, wrap: 1.5, sweat: 0, pores: 0, sat: 0.8, pigment: 1, zones: 0, warm: 0, bleed: 0, through: 0, rim: 0.55, open: 0, limit: 0, fold: 0, muscle: 0},
  semi: {normal: 1.22, rough: 1.12, spec: 0.66, coat: 0, detail: 0.9, wrap: 1.05, sweat: 0.38, pores: 8, sat: 0.88, pigment: 1.25, zones: 1, warm: 1, bleed: 0.7, through: 0.5, rim: 0.30, open: 0.7, limit: 1.3, fold: 1, muscle: 0},
  realistic: {normal: 1.45, rough: 1, spec: 0.8, coat: 0.1, detail: 1, wrap: 0.75, sweat: 0.5, pores: 0, sat: 0.8, pigment: 1, zones: 0, warm: 0, bleed: 0, through: 0, rim: 0.55, open: 0, limit: 0, fold: 0, muscle: 0},
};
/** the look of one player: the finish, changed by character.look of the spec (portraits, tests) */
export const skinLook = (finish: keyof typeof SKIN, look?: Partial<SkinLook>): SkinLook => (look ? {...SKIN[finish], ...look} : SKIN[finish]);

const n3 = (x: number) => x.toFixed(4);
/** how much of `pigment` a tone gets (1 light .. 6 dark). One number per person, not per pixel: with the brightness of the pixel a face of tone 3 came out in patches */
export const DEEP = [0, 0, 0.08, 0.45, 1, 1, 1];
/** the paint before any light; uDeep = DEEP of the person, e2aL = luminance of the paint */
/** V3: how much of `warm` a tone gets. Deep tones get none (their look is `pigment`'s): a change for light skin can never turn a dark player pale (lesson of V2.1) */
export const LIGHT = [0, 1, 1, 0.5, 0, 0, 0];
/** density that `warm` adds to light paint (power over the paint: 1.08 = a little deeper and more coloured) */
const WARM_DENSITY = 0.08;
export const SKIN_PAINT = (o: SkinLook) => {
  const less = (k: string) => `mix(vec3(e2aL) * vec3(1.05, 1.0, 0.95), diffuseColor.rgb, ${k})`;
  const sat = o.warm > 0 ? `mix(${n3(o.sat)}, 1.0, max(uDeep, ${n3(o.warm)} * uLight))` : `mix(${n3(o.sat)}, 1.0, uDeep)`, dens = o.warm > 0 ? ` + ${n3(WARM_DENSITY * o.warm)} * uLight` : '';
  return o.pigment === 1 ? `diffuseColor.rgb = ${less(n3(o.sat))};` : `diffuseColor.rgb = pow(max(${less(sat)}, vec3(0.0)), vec3(mix(1.0, ${n3(o.pigment)}, uDeep)${dens}));`;
};
/** V3 `zones`: e2aWet (1 = where sweat shines) and e2aBlood (1 = nose, cheeks, ears) from the bind-space position (metres, the same body for every profile) */
export const SKIN_ZONES = (o: SkinLook) => (o.zones > 0 ? /* glsl */ `
      float e2aWet, e2aBlood;
      { vec3 b = vec3(abs(vBind.x), vBind.yz);
        float nose = 1.0 - smoothstep(0.012, 0.030, distance(b, vec3(0.0, 1.925, 0.188))), brow = smoothstep(1.990, 2.010, b.y) * smoothstep(2.085, 2.060, b.y) * smoothstep(0.120, 0.140, b.z) * smoothstep(0.065, 0.045, b.x);
        float cheek = 1.0 - smoothstep(0.012, 0.032, distance(b, vec3(0.048, 1.930, 0.148))), ear = smoothstep(0.072, 0.084, b.x) * step(1.89, b.y) * smoothstep(0.10, 0.06, b.z);
        float top = 1.0 - smoothstep(0.04, 0.10, distance(b.xy, vec2(0.165, 1.725)));
        e2aWet = ${n3(o.zones)} * max(max(nose, brow), 0.8 * top); e2aBlood = ${n3(o.zones)} * max(max(0.8 * nose, cheek), 0.9 * ear); }${LIP.k > 0 ? `
      float e2aLip, e2aSeam, e2aLow;
      { float du = vMapUv.x - ${LIP_UV[0].toFixed(4)}, dv = abs(vMapUv.y - ${LIP_UV[1].toFixed(4)}) / 0.0188, env = sqrt(max(0.0, 1.0 - dv * dv)), side = 1.0 - smoothstep(0.88, 1.04, dv);
        e2aLip = ${n3(LIP.k * o.zones)} * smoothstep(-0.0063 * env - 0.0008, -0.0063 * env + 0.0010, du) * (1.0 - smoothstep(0.0165 * env - 0.0030, 0.0165 * env + 0.0010, du)) * side;
        e2aSeam = ${n3(LIP.k * o.zones)} * exp(-du * du / 1.0e-6) * (1.0 - smoothstep(0.75, 1.0, dv)); e2aLow = step(0.0, du); }` : ''}` : '');
/** V3 `zones` in the paint (after SKIN_PAINT): redder blood, 6 % at most on light skin and a third of it on deep skin */
export const SKIN_BLOOD = (o: SkinLook) => (o.zones > 0 ? 'diffuseColor.rgb *= mix(vec3(1.0), vec3(1.05, 0.955, 0.94), e2aBlood * (1.0 - 0.65 * uDeep) * (1.0 - e2aHair));' + (LIP.k > 0 ? `
      { float l = e2aLip * (1.0 - e2aHair); diffuseColor.rgb *= mix(vec3(1.0), mix(vec3(0.86, 0.64, 0.63), vec3(0.70, 0.56, 0.60), uDeep) * mix(0.78, 1.0, e2aLow), l) * (1.0 - 0.55 * e2aSeam * (1.0 - e2aHair)); }` : '') : '');
/** V3 lips (face close-ups): the red of the lips, the upper one a little darker, a dark seam between them and a moist lower lip, found by uv (same layout on
 *  every body; centre of the seam = LIPS of hair.ts). Needs zones; k 0 = V2.1 */
export const LIP = {k: 1};
const LIP_UV = [0.9031, 0.5168];
/** V3 `zones` in the gloss: drier off the wet zones (+0.09 roughness, +0.04 on deep skin), the damp patches only inside them */
export const SKIN_DRY = (o: SkinLook) => (o.zones > 0 ? `roughnessFactor = mix(min(1.0, roughnessFactor + ${n3(0.09 * o.zones)} * (1.0 - 0.55 * uDeep)), roughnessFactor, e2aWet);${LIP.k > 0 ? ' roughnessFactor = mix(roughnessFactor, 0.55 * roughnessFactor, e2aLip * mix(0.4, 1.0, e2aLow) * (1.0 - e2aHair));' : ''}` : '');      // deep skin lives on its highlights: half as dry, or the face sinks
/** declarations: e2aForm = normal before the fine relief, e2aThin = 1 where the body is thin enough for light from behind */
export const SKIN_PARS = /* glsl */ `
  vec3 e2aForm = vec3(0.0, 0.0, 1.0); float e2aThin = 0.0;
  /** value noise and its exact gradient: no 2 x 2 pixel steps, as dFdx of a height has them */
  vec4 e2aNd(vec3 x) { vec3 i = floor(x), f = fract(x), u = f * f * (3.0 - 2.0 * f), du = 6.0 * f * (1.0 - f);
    float a = e2aH(i), b = e2aH(i + vec3(1,0,0)), c = e2aH(i + vec3(0,1,0)), d = e2aH(i + vec3(1,1,0)), e = e2aH(i + vec3(0,0,1)), g = e2aH(i + vec3(1,0,1)), h = e2aH(i + vec3(0,1,1)), k = e2aH(i + vec3(1,1,1));
    float k1 = b - a, k2 = c - a, k3 = e - a, k4 = a - b - c + d, k5 = a - c - e + h, k6 = a - b - e + g, k7 = b - a + c - d + e - g - h + k;
    return vec4(a + k1 * u.x + k2 * u.y + k3 * u.z + k4 * u.x * u.y + k5 * u.y * u.z + k6 * u.z * u.x + k7 * u.x * u.y * u.z,
      du * vec3(k1 + k4 * u.y + k6 * u.z + k7 * u.y * u.z, k2 + k5 * u.z + k4 * u.x + k7 * u.z * u.x, k3 + k6 * u.x + k5 * u.y + k7 * u.x * u.y)); }
`;
/** V3 muscle relief: k = height scale over the table (0 = V2.1, no code at all), tone = belly/rim tint (0 = light only), halo = how much of a
 *  muscle twice as wide is taken off for the tint (0.6: the tint is zero on average, players do not get lighter), rest / bent = gain of a leg muscle on a
 *  straight / a bent leg (knee flexion of this frame, uniform uLoad of Athlete.tsx: x, y = knee L, R; z, w = elbow L, R, 0 straight .. 1 = 90 degrees) */
export const RELIEF = {k: 6, tone: 0.2, rest: 0.75, bent: 1.3, halo: 0.6};      // k: 6 = the look of round 3 (EXPERIMENT_LOG_V3_MUSCLE.md M3-04); it is drawn only when the style asks for it (styles.ts body.muscle: 1), else the shader is that of V2.1
/** front of the shoulder (bind space: centre, no relief up to the first distance, all of it from the second on). An arm that reaches forward folds the skin here and every
 *  triangle would tilt the relief its own way: broken facets in a portrait (CB-15). By place and not by pose: a test per triangle leaves a patchwork.
 *  Behind the shoulder (z below 0) the skin does not fold and the muscle stays */
const ARMPIT = [0.235, 1.66, 0.07, 0.12, 0.2];
/** muscles of the LEFT side (the right one is its mirror) in bind space (metres; A4 base body, the other four profiles are within 2.5 cm): centre a little under
 *  the skin, long axis (the bone), half-length, half-width, height in mm, group (0 = leg, gain by the knee; 1 = arm, gain by the elbow). Placed by
 *  /tmp tools of round 3 on the skin vertices of a4_base.glb (median radius of the limb in that direction) */
export const MUSCLES: [number, number, number, number, number, number, number, number, number, number][] = [
  [0.1156, 0.7113, 0.0562, 0.0952, -0.9932, 0.0666, 0.070, 0.040, 5.0, 0],  // vastus medialis (drop above the knee, inside)
  [0.1877, 0.7505, 0.0374, 0.0952, -0.9932, 0.0666, 0.100, 0.045, 3.5, 0],  // vastus lateralis, low end
  [0.1646, 0.6337, 0.0809, 0.1076, -0.9928, -0.0523, 0.032, 0.030, 3.5, 0], // knee cap
  [0.1282, 0.6853, -0.0160, 0.0952, -0.9932, 0.0666, 0.090, 0.016, 3.0, 0], // hamstring tendons, inner
  [0.1835, 0.6913, -0.0059, 0.0952, -0.9932, 0.0666, 0.090, 0.016, 3.0, 0], // hamstring tendon, outer (biceps femoris)
  [0.1642, 0.6382, -0.0206, 0.0952, -0.9932, 0.0666, 0.040, 0.025, -3.0, 0], // hollow of the knee
  [0.1373, 0.4910, -0.0258, 0.1076, -0.9928, -0.0523, 0.095, 0.040, 7.0, 0], // calf, inner head (lower)
  [0.2199, 0.5219, -0.0351, 0.1076, -0.9928, -0.0523, 0.080, 0.034, 5.5, 0], // calf, outer head
  [0.1570, 0.3673, 0.0120, 0.1076, -0.9928, -0.0523, 0.080, 0.025, 2.5, 0],  // soleus, inner
  [0.2535, 0.3890, 0.0024, 0.1076, -0.9928, -0.0523, 0.080, 0.025, 2.5, 0],  // soleus, outer
  [0.1797, 0.4215, 0.0507, 0.1076, -0.9928, -0.0523, 0.180, 0.014, 1.8, 0],  // edge of the shin bone
  [0.3090, 1.7117, 0.0230, 0.6576, -0.7530, 0.0211, 0.085, 0.055, 6.0, 1],   // deltoid
  [0.2921, 1.6897, 0.0649, 0.6576, -0.7530, 0.0211, 0.075, 0.035, 3.5, 1],   // deltoid, front
  [0.2960, 1.6906, -0.0262, 0.6576, -0.7530, 0.0211, 0.075, 0.035, 3.5, 1],  // deltoid, rear
  [0.3606, 1.5817, 0.0672, 0.6576, -0.7530, 0.0211, 0.095, 0.032, 5.0, 1],   // biceps
  [0.3523, 1.6310, -0.0125, 0.6576, -0.7530, 0.0211, 0.090, 0.030, 4.5, 1],  // triceps, outer head
  [0.3296, 1.5774, -0.0199, 0.6576, -0.7530, 0.0211, 0.110, 0.032, 4.5, 1],  // triceps, long head
  [0.4156, 1.5186, -0.0054, 0.6576, -0.7530, 0.0211, 0.050, 0.030, -2.0, 1], // flat tendon of the triceps above the elbow
  [0.5068, 1.4697, 0.0826, 0.4962, -0.4815, 0.7224, 0.090, 0.030, 4.0, 1],   // brachioradialis
  [0.4618, 1.4148, 0.0900, 0.4962, -0.4815, 0.7224, 0.085, 0.032, 3.5, 1],   // forearm flexors
  [0.5207, 1.4243, 0.0775, 0.4962, -0.4815, 0.7224, 0.090, 0.026, 3.0, 1],   // forearm extensors
];
/** declarations of the muscle relief (after SKIN_PARS): one gaussian ellipsoid, its height and exact gradient (no dFdx of a height: no 2 x 2 steps, no shimmer) */
export const MUSCLE_PARS = (o: SkinLook) => (o.muscle > 0 && RELIEF.k > 0 ? /* glsl */ `
  uniform vec4 uLoad;
  float e2aHalo = 0.0;      // the same muscles, twice as wide: belly minus halo = a lighter belly in a darker rim, zero on average (tone)
  void e2aMus(vec3 d, vec3 a, float ra, float rb, float amp, inout float h, inout vec3 g) {
    float s = dot(d, a); vec3 q = d - s * a, x = vec3(s * s / (ra * ra), dot(q, q) / (rb * rb), 0.0); float e = amp * exp(-x.x - x.y);
    h += e; g -= 2.0 * e * (s * a / (ra * ra) + q / (rb * rb)); e2aHalo += amp * exp(-0.5 * (x.x + x.y)); }
` : '');
const MUSCLE_GLSL = (o: SkinLook) => { const f = (x: number) => x.toFixed(4); return /* glsl */ `
  { vec3 p = vec3(abs(vBind.x), vBind.yz); bool left = vBind.x > 0.0; float h = 0.0; vec3 g = vec3(0.0);
    vec2 ld = left ? uLoad.xz : uLoad.yw; float lg = mix(${f(RELIEF.rest)}, ${f(RELIEF.bent)}, smoothstep(0.05, 0.65, ld.x)), ga = 1.0 + 0.15 * smoothstep(0.1, 0.8, ld.y);
    if (p.y < 0.86 && p.x < 0.33) {
${MUSCLES.filter((m) => m[9] === 0).map((m) => `      e2aMus(p - vec3(${f(m[0])}, ${f(m[1])}, ${f(m[2])}), vec3(${f(m[3])}, ${f(m[4])}, ${f(m[5])}), ${f(m[6])}, ${f(m[7])}, ${f(m[8] * 1e-3 * RELIEF.k * o.muscle)} * lg, h, g);`).join('\n')}
    } else if (p.x > 0.2 && p.y > 1.3) {
${MUSCLES.filter((m) => m[9] === 1).map((m) => `      e2aMus(p - vec3(${f(m[0])}, ${f(m[1])}, ${f(m[2])}), vec3(${f(m[3])}, ${f(m[4])}, ${f(m[5])}), ${f(m[6])}, ${f(m[7])}, ${f(m[8] * 1e-3 * RELIEF.k * o.muscle)} * ga, h, g);`).join('\n')}
    }
    if (h != 0.0) {
      if (!left) g.x = -g.x;
      vec3 bx = dFdx(vBind), by = dFdy(vBind), sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition), r1 = cross(sy, normal), r2 = cross(normal, sx); float d = dot(sx, r1);
      if (p.y > 1.3) { float ok = max(smoothstep(${f(ARMPIT[3])}, ${f(ARMPIT[4])}, distance(p, vec3(${f(ARMPIT[0])}, ${f(ARMPIT[1])}, ${f(ARMPIT[2])}))), smoothstep(0.015, -0.025, p.z)); g *= ok; h *= ok; e2aHalo *= ok; }
      normal = normalize(abs(d) * normal - sign(d) * (dot(g, bx) * r1 + dot(g, by) * r2));${RELIEF.tone > 0 ? `
      diffuseColor.rgb *= 1.0 + ${f(RELIEF.tone)} * clamp((h - ${f(RELIEF.halo)} * e2aHalo) / ${f(5e-3 * RELIEF.k * o.muscle)}, -1.0, 1.0);` : ''}
    } }`; };
/** after the normal map: the fine relief. Plateaus with narrow grooves; the grooves are a little darker and matte, so a highlight breaks up */
export const SKIN_RELIEF = (o: SkinLook) => /* glsl */ `${o.fold > 0 ? `
  float e2aFold = ${n3(o.fold)} * (1.0 - smoothstep(0.11, 0.18, distance(vec3(abs(vBind.x), vBind.yz), vec3(0.235, 1.66, 0.07))));
  normal = normalize(mix(normal, nonPerturbedNormal, e2aFold));` : ''}${o.muscle > 0 && RELIEF.k > 0 ? MUSCLE_GLSL(o) : ''}
  e2aForm = normal;${o.pores > 0 ? `
  { vec3 bx = dFdx(vBind), by = dFdy(vBind); float px = max(length(bx), length(by)), k1 = 1.0 - smoothstep(0.30, 0.62, px * 380.0), k2 = 1.0 - smoothstep(0.30, 0.62, px * 800.0);
    k1 *= 1.0 - 0.8 * e2aHair;${o.fold > 0 ? ' k1 *= 1.0 - e2aFold; k2 *= 1.0 - e2aFold;' : ''}
    if (k1 > 0.0) {
      vec4 q = e2aNd(vBind * 380.0); float v = q.x; vec3 gr = q.yzw * (2.0 * (1.0 - v)) * (380.0 * ${n3(o.pores * 1e-5)} * k1); float gv = (1.0 - v) * (1.0 - v) * k1;
      if (k2 > 0.0) { q = e2aNd(vBind * 800.0 + 7.3); gr += q.yzw * (2.0 * (1.0 - q.x)) * (800.0 * ${n3(o.pores * 0.55e-5)} * k2); gv = mix(gv, (1.0 - q.x) * (1.0 - q.x), 0.4 * k2); }
      vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition), r1 = cross(sy, normal), r2 = cross(normal, sx); float d = dot(sx, r1);
      normal = normalize(abs(d) * normal - sign(d) * (dot(gr, bx) * r1 + dot(gr, by) * r2));
      roughnessFactor = min(1.0, roughnessFactor + 0.20 * gv); diffuseColor.rgb *= 1.0 - 0.16 * gv;
    } }` : ''}${o.through > 0 ? `
  e2aThin = ${n3(o.through)} * max(smoothstep(0.076, 0.088, abs(vBind.x)) * step(1.89, vBind.y), step(0.50, abs(vBind.x)) * smoothstep(1.262, 1.215, vBind.y));` : ''}`;
/** in RE_Direct: replaces the Lambert line of three.js; the last term is light from behind through an ear or a finger, where only red comes out */
export const SKIN_DIFFUSE = (o: SkinLook, a4: boolean) => { const w = a4 ? [0.375, 0.21, 0.145] : [0.40, 0.20, 0.13]; return /* glsl */ `
      { float raw = dot(geometryNormal, directLight.direction);
        ${o.bleed > 0 ? `float form = dot(e2aForm, directLight.direction); vec3 nl = mix(vec3(raw), vec3(form), ${n3(o.bleed)} * vec3(1.0, 0.55, 0.30));` : 'vec3 nl = vec3(raw);'}
        vec3 w = vec3(${w.map((x) => n3(x * (a4 ? o.wrap : 1))).join(', ')});      // a4: less red, under warm light the edge of the shadow looked like wax
        vec3 e = saturate((nl + w) / (1.0 + w));
        reflectedLight.directDiffuse += e * mix(vec3(1.0), e, 0.35) * directLight.color * BRDF_Lambert(material.diffuseColor);${o.through > 0 ? `
        reflectedLight.directDiffuse += e2aThin * saturate(0.05 - 0.95 * raw) * (0.08 + 0.55 * material.diffuseColor.r) * vec3(0.90, 0.24, 0.12) * directLight.color * RECIPROCAL_PI;` : ''} }`; };
/** replaces the fill line of skinMaterial(); e2aL = luminance of the paint, so light skin does not change */
export const SKIN_FILL = (o: SkinLook) => (o.open > 0 ? `reflectedLight.indirectDiffuse *= uFill * (1.0 + ${n3(o.open)} * (1.0 - smoothstep(0.05, 0.26, e2aL)) * (1.0 - e2aHair));` : 'reflectedLight.indirectDiffuse *= uFill;');
/** last thing before the picture: strong keys (1.45 in the openings) burnt light shoulders to 250 of 255 */
export const SKIN_LIMIT = (o: SkinLook) => (o.limit > 0 ? `
  { float q = max(outgoingLight.r, max(outgoingLight.g, outgoingLight.b)), a = ${n3(o.limit * 0.45)}, b = ${n3(o.limit * 0.55)}; if (q > a) outgoingLight *= (a + b * (1.0 - exp((a - q) / b))) / q; }
` : '');
/** shader.ts PCSS: ten taps on a wide disc often miss a thin or far caster; such a pixel came out fully lit beside dark ones (white specks on the neck under
 *  the jaw). The tap in the middle counts as three, and a FAR caster that only one or two taps have seen gives a weak shadow: no jump from 0 to 1. Near casters
 *  (folds of the armpit) stay as they were. Exact patch for shader.ts: the same lines */
export const NO_SPECKS: [string, string][] = [
  ['if (nb < 0.5) return 1.0;', `{ float d = unpackRGBAToDepth(texture2D(shadowMap, shadowCoord.xy)); if (d < shadowCoord.z - 0.0002) { zb += 3.0 * d; nb += 3.0; } }
    if (nb < 0.5) return 1.0;`],
  ['shadowIntensity);', 'shadowIntensity * mix(1.0, min(1.0, nb / 3.0), smoothstep(min(3.0 * px, 0.5 * search), search, (shadowCoord.z - zb) * shadowRadius)));'],
];
