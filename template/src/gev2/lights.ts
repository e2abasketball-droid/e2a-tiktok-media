// E2A Graphics Engine V2: light presets as data. Positions in play metres relative to the focus (x, y towards half court, z up).
// Every preset = environment (softbox rig baked to a PMREM), key lights with contact-hardening shadows, two rims, light pool.
import * as THREE from 'three';

export type LightDef = {color: string; k: number; from: [number, number, number]; shadow?: number};
export type EnvRig = {top: string; horizon: string; floor: string; boxes: number; boxK: number; boxColor?: string; ribbon?: string; ribbonK?: number; front?: number; /** soft panel on the half-court side, at eye height: fill and eye light for players who look there (portraits) */ eye?: number; k: number};
export type LightPreset = {env: EnvRig; hemi: [string, string, number]; lights: LightDef[]; pool: {r0: number; r1: number; min: number; c?: [number, number]; /** V2.1, 0..1: the pool stays with the ten players (their mean place, so it moves as slowly as the whole team), not with the half court: empty floor falls off, wherever the camera stands */ follow?: number}; crowd: number; /** light of the LED ribbon on hair and shoulders: keeps the people of a dark arena as silhouettes */ crowdRim?: [string, number]; /** ambient multiplier for the players only */ body?: number; /** share of the floor light that reaches the bodies from below (default 0.5) */ bounce?: number; haze?: {color: string; k: number}; beams?: number; beamColor?: string; /** sheen of the ball's leather 0..1: lifts the ball from a DARK floor; on light boards it costs contrast (LOOK.md) */ ball?: number;
  /** soft light from beside the lens, on players only (V2.1): the side of a face or shirt that looks at the camera is never black, whatever the rims do.
   *  Dark skin gets more of it, as a photographer would open for it. `front` of the house lights dims it; with the key off 70 % of it stays (World.ts FRONT_STAYS). Without a value: World.ts FRONT */
  front?: number;
  /** [skin, cloth] 0..1: share of the COLOUR of the light that is taken out again on the players (V2.1). A warm key stays warm on the boards and in the hall, but skin
   *  does not turn orange and navy does not turn grey */
  pure?: [number, number]};

const GOLD = '#FFC766', COOL = '#A9C8FF', WARM = '#FFF1DC', NEUT = '#FFFFFF';
export const LIGHTS = {
  /** E2A signature: neutral overhead key, gold rim left-back, cool rim right-back */
  signature: {body: 1.3, env: {top: '#0A1226', horizon: '#121C34', floor: '#3A2A1A', boxes: 4, boxK: 7, ribbon: GOLD, ribbonK: 3, front: 0.7, k: 0.62}, hemi: ['#C9D6F2', '#6B4A2C', 0.38],
    lights: [{color: WARM, k: 3.3, from: [4.5, 5, 16], shadow: 0.045}, {color: '#EAF0FF', k: 1.0, from: [-8, 6, 13], shadow: 0.06}, {color: GOLD, k: 2.1, from: [-9, -9, 5.5]}, {color: COOL, k: 2.0, from: [10, -8, 6]}],
    pool: {r0: 7, r1: 15, min: 0.18}, crowd: 0.62, haze: {color: '#1B2C55', k: 0.010}, beams: 0.5, beamColor: '#BFD0FF'},
  /** televised game: house lights on, even neutral light from both sides, the crowd is part of the picture */
  arenaBroadcast: {body: 1.1, env: {top: '#2A3346', horizon: '#3A455C', floor: '#6A4C2E', boxes: 6, boxK: 7, front: 1.2, k: 1.2}, hemi: ['#EEF3FC', '#8A6440', 0.95],
    lights: [{color: '#F6F9FF', k: 2.3, from: [7, 4, 16], shadow: 0.05}, {color: '#F6F9FF', k: 1.5, from: [-7, 5, 16], shadow: 0.05}, {color: NEUT, k: 0.9, from: [-9, -9, 8]}, {color: NEUT, k: 0.9, from: [9, -9, 8]}],
    pool: {r0: 13, r1: 24, min: 0.6}, crowd: 1.35, haze: {color: '#34415E', k: 0.005}},
  theatre: {body: 2.1, env: {top: '#04060C', horizon: '#0A1020', floor: '#2A1C10', boxes: 3, boxK: 7, ribbon: GOLD, ribbonK: 1.6, front: 0.7, k: 0.6}, hemi: ['#A6B8E0', '#4A2F18', 0.36],
    lights: [{color: '#FFF3E2', k: 3.7, from: [3, 5, 17], shadow: 0.05}, {color: GOLD, k: 2.4, from: [-9, -8, 5]}, {color: COOL, k: 2.6, from: [9, -9, 6]}],
    pool: {r0: 4.6, r1: 10.5, min: 0.05}, crowd: 0.2, crowdRim: ['#9DB4E6', 0.34], haze: {color: '#14203F', k: 0.014}, beams: 1, beamColor: '#CFDCFF'},
  eliteCool: {body: 2.0, front: 0.26, env: {top: '#050912', horizon: '#0C1833', floor: '#141C2E', boxes: 4, boxK: 8, boxColor: '#EEF3FF', ribbon: '#6FA5FF', ribbonK: 2.6, front: 0.9, k: 0.75}, hemi: ['#C4D3F2', '#1C2740', 0.5],
    lights: [{color: '#FBFCFF', k: 4.1, from: [-4, 5, 16], shadow: 0.055}, {color: '#7FB0FF', k: 2.8, from: [10, -9, 5]}, {color: GOLD, k: 2.3, from: [-10, -8, 5]}],
    pool: {r0: 5.5, r1: 13, min: 0.1}, crowd: 0.2, crowdRim: ['#86ACFF', 0.42], haze: {color: '#10214A', k: 0.013}, beams: 0.8, beamColor: '#9DBEFF'},
  goldenHour: {body: 1.35, front: 0.1, pure: [0.3, 0.75], env: {top: '#1C1626', horizon: '#5A3A20', floor: '#5B3A1C', boxes: 3, boxK: 6, boxColor: '#FFDFAE', ribbon: '#FFB65A', ribbonK: 5, front: 1.0, k: 1.1}, hemi: ['#E2D6D8', '#9A6A3C', 0.85],
    lights: [{color: '#FFD9A0', k: 3.2, from: [9, 5, 9], shadow: 0.06}, {color: '#FFB45E', k: 2.4, from: [-9, -9, 5]}, {color: '#9FB6F0', k: 1.4, from: [9, -9, 7]}],
    pool: {r0: 8, r1: 17, min: 0.28}, crowd: 0.4, haze: {color: '#4A3320', k: 0.012}, beams: 0.6, beamColor: '#FFD79A'},
  /** big softboxes: hardly any shadow, nothing hides, the background steps back */
  studioSoft: {body: 1.35, bounce: 0.65, env: {top: '#39404F', horizon: '#4A5264', floor: '#5A4A38', boxes: 6, boxK: 5.5, front: 1.9, k: 1.0}, hemi: ['#F4F7FD', '#9A7A58', 0.75],
    lights: [{color: '#FFFAF2', k: 1.9, from: [5, 6, 13], shadow: 0.17}, {color: '#FFFFFF', k: 1.0, from: [-8, 5, 12], shadow: 0.2}, {color: '#FFE6BD', k: 0.9, from: [-8, -9, 6]}, {color: '#D7E4FF', k: 0.9, from: [9, -8, 6]}],
    pool: {r0: 9, r1: 18, min: 0.35}, crowd: 0.3, haze: {color: '#39415A', k: 0.004}},
  whiteLab: {env: {top: '#C9D2DF', horizon: '#BBC5D3', floor: '#9AA2AE', boxes: 6, boxK: 2.6, front: 1.0, k: 0.62}, hemi: ['#FFFFFF', '#B9C0CB', 0.62],
    lights: [{color: '#FFFFFF', k: 1.95, from: [5, 6, 14], shadow: 0.07}, {color: '#F3F7FF', k: 0.6, from: [-8, 4, 12], shadow: 0.1}, {color: '#FFE9C6', k: 0.9, from: [-9, -9, 6]}, {color: '#D6E6FF', k: 0.9, from: [9, -9, 6]}],
    pool: {r0: 30, r1: 50, min: 1}, crowd: 1, haze: {color: '#E6ECF4', k: 0.006}},
  noirRim: {body: 1.8, front: 0, env: {top: '#020306', horizon: '#05070D', floor: '#120D08', boxes: 1, boxK: 5, front: 0.12, k: 0.35}, hemi: ['#5C6E9A', '#1E140B', 0.16],
    lights: [{color: '#FFEBD0', k: 1.7, from: [-2, 1, 18], shadow: 0.05}, {color: GOLD, k: 4.6, from: [-9, -9, 4.5]}, {color: COOL, k: 4.4, from: [9, -9, 4.5]}],
    pool: {r0: 3.6, r1: 9, min: 0.04}, crowd: 0.06, crowdRim: ['#FFCF8A', 0.22], haze: {color: '#0C1428', k: 0.018}, beams: 1.2, beamColor: '#FFE0AE'},
  /** sun through high side windows: one long crisp shadow, blue sky fill */
  daylight: {env: {top: '#7FA0D0', horizon: '#DCE6F2', floor: '#8A6B48', boxes: 2, boxK: 3, front: 1.2, k: 1.05}, hemi: ['#CFE0F8', '#A07A50', 0.8],
    lights: [{color: '#FFEFD0', k: 3.9, from: [14, 5, 9], shadow: 0.018}, {color: '#CFE0FF', k: 0.9, from: [-10, -6, 9]}],
    pool: {r0: 20, r1: 34, min: 0.7}, crowd: 0.9, haze: {color: '#B8C8DC', k: 0.006}},
  /** four floodlights: every player throws four crisp shadows, like a European night game */
  fourPoint: {body: 1.5, env: {top: '#0A0F1C', horizon: '#10182B', floor: '#3E2A18', boxes: 4, boxK: 7, front: 0.5, k: 0.5}, hemi: ['#C9D6F2', '#6B4A2C', 0.2],
    lights: [{color: '#F2F6FF', k: 1.75, from: [9, 9, 12], shadow: 0.022}, {color: '#F2F6FF', k: 1.75, from: [-9, 9, 12], shadow: 0.022}, {color: '#FFF4E2', k: 1.45, from: [9, -9, 12], shadow: 0.022}, {color: '#FFF4E2', k: 1.45, from: [-9, -9, 12], shadow: 0.022}],
    pool: {r0: 7, r1: 14, min: 0.14}, crowd: 0.3, haze: {color: '#1B2848', k: 0.009}, beams: 0.7},
  /** clean and cool, for presentations: neutral whites, blue air, a thin gold rim */
  corporate: {body: 1.25, env: {top: '#1C2A4A', horizon: '#2C3E66', floor: '#3E3A3C', boxes: 5, boxK: 6, boxColor: '#EAF1FF', ribbon: '#8FB4FF', ribbonK: 3, front: 1.2, k: 0.95}, hemi: ['#DCE8FF', '#5C5A66', 0.7],
    lights: [{color: '#EEF4FF', k: 2.6, from: [4, 6, 14], shadow: 0.1}, {color: '#DDE8FF', k: 1.0, from: [-8, 4, 12], shadow: 0.12}, {color: GOLD, k: 1.5, from: [-9, -8, 6]}, {color: '#8FB4FF', k: 1.8, from: [9, -8, 6]}],
    pool: {r0: 9, r1: 18, min: 0.35}, crowd: 0.5, haze: {color: '#2B4172', k: 0.010}, beams: 0.35, beamColor: '#A9C4FF'},
  /** FINAL A: the signature with more modelling: key a little lower, gold and cool rims 25 % stronger, a pool that hugs the half court */
  signatureV2: {body: 1.85, bounce: 0.6, env: {top: '#0C1428', horizon: '#15203A', floor: '#3E2C1A', boxes: 4, boxK: 7, ribbon: GOLD, ribbonK: 3, front: 0.9, k: 0.66}, hemi: ['#CBD7F2', '#6B4A2C', 0.4],
    lights: [{color: '#FFF0DA', k: 3.35, from: [5.5, 5, 14.5], shadow: 0.05}, {color: '#EAF0FF', k: 0.95, from: [-8, 7, 13], shadow: 0.07}, {color: GOLD, k: 2.9, from: [-9, -9, 5.5]}, {color: COOL, k: 2.7, from: [10, -8, 6]}],
    pool: {r0: 7.5, r1: 16, min: 0.17}, crowd: 0.66, crowdRim: ['#8FA8DC', 0.13], haze: {color: '#1B2C55', k: 0.010}, beams: 0.5, beamColor: '#BFD0FF'},
  /** FINAL B: dark house, one strong warm key from the side of the camera, hard rims, air */
  cinematic3d: {body: 1.9, bounce: 0.6, env: {top: '#04060C', horizon: '#0A1226', floor: '#2C1B0E', boxes: 2, boxK: 8, boxColor: '#FFE9C8', ribbon: GOLD, ribbonK: 1.8, front: 0.55, k: 0.6}, hemi: ['#93A9DA', '#4A2E16', 0.3],
    lights: [{color: '#FFE6C4', k: 4.6, from: [7.5, 4.5, 11], shadow: 0.045}, {color: GOLD, k: 3.6, from: [-9, -8, 5]}, {color: '#8FB6FF', k: 3.8, from: [9, -9, 6]}],
    pool: {r0: 5.0, r1: 11.5, min: 0.06}, crowd: 0.24, crowdRim: ['#9DB4E6', 0.4], haze: {color: '#1B2F5E', k: 0.017}, beams: 1.35, beamColor: '#FFE3B8', ball: 0.8},
  /** FINAL C: big soft sources, short soft shadows, the same light everywhere on the half court; rims only as thin outlines */
  tacticalPro: {body: 1.5, bounce: 0.6, env: {top: '#3A4456', horizon: '#465068', floor: '#5E5140', boxes: 6, boxK: 5, front: 1.7, k: 0.95}, hemi: ['#F2F6FF', '#94785A', 0.8],
    lights: [{color: '#FFFBF4', k: 2.0, from: [4, 6, 15], shadow: 0.12}, {color: '#FFFFFF', k: 0.8, from: [-7, 5, 13], shadow: 0.16}, {color: '#FFE2B0', k: 1.7, from: [-8, -9, 6]}, {color: '#D3E2FF', k: 1.7, from: [9, -8, 6]}],
    pool: {r0: 11, r1: 21, min: 0.42}, crowd: 0.3, haze: {color: '#323C58', k: 0.004}},
  /** MEDIA DAY: portraits in a dark set, players look to half court (tools/gev2/motion/lineup.py). Warm key from the left of the picture at 45 degrees, gold rim behind it, cool rim behind the
   *  shadow side, a soft panel beside the camera for the eyes; the light on the floor is a small pool that dies into the dark */
  mediaDay: {body: 1.9, bounce: 0.35, front: 0.24, env: {top: '#050A16', horizon: '#0C1730', floor: '#0A1830', boxes: 2, boxK: 6, boxColor: '#FFEBD0', eye: 7, k: 0.62}, hemi: ['#9DB2E0', '#16223C', 0.3],
    lights: [{color: '#FFE4C0', k: 5.2, from: [7, 8, 7], shadow: 0.07}, {color: GOLD, k: 7.5, from: [9, -4.5, 5]}, {color: '#8FB6FF', k: 8.5, from: [-9, -4, 5]}],
    pool: {r0: 1.6, r1: 5.2, min: 0.03, c: [0, 6.6]}, crowd: 0, haze: {color: '#122650', k: 0.022}, beams: 2.4, beamColor: '#FFE3B8'},
  /** V2.1 · Cinematic Social. Warm key from the side of the camera (about 4300 K) that models bodies and draws one soft shadow, cool second bank at a third of it, gold rim left, cool rim right, a
   *  card beside the lens for faces and chests. The boards fall off to a third, not to black; the stands stay a place */
  socialV21: {body: 1.85, bounce: 0.6, front: 0.24, pure: [0.42, 0.25], env: {top: '#0C1428', horizon: '#1C2B4C', floor: '#3E2C1A', boxes: 4, boxK: 7, ribbon: GOLD, ribbonK: 3, front: 0.9, k: 0.68}, hemi: ['#CBD7F2', '#6B4A2C', 0.46],
    lights: [{color: '#FFEFD9', k: 3.4, from: [6.2, 5, 13], shadow: 0.06}, {color: '#EAF0FF', k: 1.15, from: [-8, 7, 12.5], shadow: 0.09}, {color: GOLD, k: 2.8, from: [-9, -9, 5.5]}, {color: COOL, k: 2.7, from: [10, -8, 6]}],
    pool: {r0: 4.5, r1: 15, min: 0.34, follow: 0.7}, crowd: 0.72, crowdRim: ['#8FA8DC', 0.14], haze: {color: '#22366A', k: 0.010}, beams: 0.6, beamColor: '#E4E6FF'},
  /** Coaching Lab V004: a big game at night. The stands get their own light, the floor a harder key */
  matchNight: {body: 1.85, bounce: 0.6, front: 0.24, pure: [0.42, 0.25], env: {top: '#0C1428', horizon: '#1C2B4C', floor: '#3E2C1A', boxes: 4, boxK: 7, ribbon: GOLD, ribbonK: 3, front: 0.9, k: 0.68}, hemi: ['#CBD7F2', '#6B4A2C', 0.46],
    lights: [{color: '#FFEFD9', k: 3.7, from: [6.2, 5, 13], shadow: 0.06}, {color: '#EAF0FF', k: 1.15, from: [-8, 7, 12.5], shadow: 0.09}, {color: GOLD, k: 2.8, from: [-9, -9, 5.5]}, {color: COOL, k: 2.7, from: [10, -8, 6]}],
    pool: {r0: 4.5, r1: 15, min: 0.34, follow: 0.7}, crowd: 1.0, crowdRim: ['#A9BEEA', 0.22], haze: {color: '#22366A', k: 0.010}, beams: 0.85, beamColor: '#E4E6FF'},
  /** V2.1 · Tactical Professional. The same lamps as big soft banks (about 5000 K): one direction, so a body has a lit and a shaded side and its shadow says where the feet are, but no part of the half
   *  court is darker than the rest; the boards beside the court and the hall keep two thirds of the light */
  tacticalV21: {body: 1.5, bounce: 0.6, front: 0.28, pure: [0.35, 0.2], env: {top: '#3A4456', horizon: '#465068', floor: '#5E5140', boxes: 6, boxK: 5, front: 1.7, k: 0.95}, hemi: ['#EAF0FF', '#94785A', 0.64],
    lights: [{color: '#FFF8EC', k: 2.8, from: [5, 6, 14], shadow: 0.08}, {color: '#EEF3FF', k: 0.95, from: [-8, 5, 12], shadow: 0.12}, {color: '#FFE2B0', k: 2.0, from: [-8, -9, 6]}, {color: '#D3E2FF', k: 2.0, from: [9, -8, 6]}],
    pool: {r0: 2.4, r1: 8.6, min: 0.34, follow: 0.85}, crowd: 0.58, crowdRim: ['#8FA8DC', 0.10], haze: {color: '#3A4970', k: 0.005}},
  /** V3 · LIGHTING A: the televised light of arenaBroadcast with the crowd one step quieter (it must not compete with the play) */
  broadcastV3: {body: 1.1, env: {top: '#2A3346', horizon: '#3A455C', floor: '#6A4C2E', boxes: 6, boxK: 7, front: 1.2, k: 1.2}, hemi: ['#EEF3FC', '#8A6440', 0.95],
    lights: [{color: '#F6F9FF', k: 2.3, from: [7, 4, 16], shadow: 0.05}, {color: '#F6F9FF', k: 1.5, from: [-7, 5, 16], shadow: 0.05}, {color: NEUT, k: 0.9, from: [-9, -9, 8]}, {color: NEUT, k: 0.9, from: [9, -9, 8]}],
    pool: {r0: 13, r1: 24, min: 0.6}, crowd: 1.0, haze: {color: '#34415E', k: 0.005}},
  /** V3 · LIGHTING D, Hyperreal Arena: what a real hall has and nothing else. Two banks of house lamps high over the court (about 5000 K, the same colour), soft but
   *  directional shadows from both, no rim lights and no card beside the lens: the fill comes from the floor and the walls (environment). Everything a body shows is from these */
  hyperrealV3: {body: 1.45, bounce: 0.75, front: 0.06, pure: [0.12, 0.08], env: {top: '#1A2134', horizon: '#2A3248', floor: '#6A4C2E', boxes: 8, boxK: 6.5, front: 0.5, k: 1.0}, hemi: ['#E4EAF6', '#8A6440', 0.55],
    lights: [{color: '#FFF6EA', k: 2.6, from: [4, 4, 17], shadow: 0.04}, {color: '#FFF6EA', k: 1.6, from: [-6, -3, 16], shadow: 0.05}, {color: '#F3F6FF', k: 0.45, from: [0, -12, 9]}],
    pool: {r0: 10, r1: 22, min: 0.5}, crowd: 0.7, crowdRim: ['#8FA8DC', 0.06], haze: {color: '#2A3654', k: 0.006}},
  /** V3 · LIGHTING F, Hybrid: the warm key and the two-tone rims of Cinematic Social (identity), the even floor of Tactical Professional (the pool keeps half of the light
   *  everywhere, nobody walks into a dark zone), and the soft overhead second bank of Hyperreal for plausible shadows */
  hybridV3: {body: 1.7, bounce: 0.65, front: 0.24, pure: [0.4, 0.22], env: {top: '#101A30', horizon: '#22314F', floor: '#4A3520', boxes: 6, boxK: 6.5, ribbon: GOLD, ribbonK: 2.2, front: 1.0, k: 0.8}, hemi: ['#D6E0F4', '#7A5634', 0.52],
    lights: [{color: '#FFF1DE', k: 3.1, from: [5.6, 5, 14], shadow: 0.06}, {color: '#EEF3FF', k: 1.25, from: [-7, 5, 14], shadow: 0.08}, {color: GOLD, k: 2.1, from: [-9, -9, 5.5]}, {color: COOL, k: 2.0, from: [10, -8, 6]}],
    pool: {r0: 5, r1: 15, min: 0.5, follow: 0.75}, crowd: 0.66, crowdRim: ['#8FA8DC', 0.12], haze: {color: '#22366A', k: 0.008}, beams: 0.35, beamColor: '#E4E6FF'},
  /** V3 round 2 · Tactical Professional for a WHITE attack in wide views (players 8-11 % of the picture): the lamps of tacticalV21, a third more of the light that falls on players only
   *  (body, card beside the lens) and less of the light that falls on everything (hemisphere, environment): the floor steps down, the shirts do not */
  tacticalV3: {body: 1.9, bounce: 0.6, front: 0.4, pure: [0.35, 0.2], env: {top: '#3A4456', horizon: '#465068', floor: '#5E5140', boxes: 6, boxK: 5, front: 1.7, k: 0.75}, hemi: ['#EAF0FF', '#94785A', 0.45],
    lights: [{color: '#FFF8EC', k: 2.8, from: [5, 6, 14], shadow: 0.08}, {color: '#EEF3FF', k: 0.95, from: [-8, 5, 12], shadow: 0.12}, {color: '#FFE2B0', k: 2.0, from: [-8, -9, 6]}, {color: '#D3E2FF', k: 2.0, from: [9, -8, 6]}],
    pool: {r0: 2.4, r1: 8.6, min: 0.34, follow: 0.85}, crowd: 0.58, crowdRim: ['#8FA8DC', 0.10], haze: {color: '#3A4970', k: 0.005}},
  /** Coaching Lab, world B: rows of long lamps under a pale roof and daylight from the windows on the right. Even, neutral, soft shadows; nobody is staged */
  trainingHall: {body: 1.25, bounce: 0.6, front: 0.14, pure: [0.3, 0.15], env: {top: '#8E99A8', horizon: '#A3ACB8', floor: '#8A6D4C', boxes: 8, boxK: 3.6, front: 0.9, k: 0.78}, hemi: ['#F2F5FA', '#A88A66', 0.7],
    lights: [{color: '#FFFBF3', k: 2.0, from: [3, 4, 16], shadow: 0.09}, {color: '#EAF2FF', k: 1.25, from: [11, 2, 9], shadow: 0.12}, {color: '#FFFFFF', k: 0.35, from: [-8, -9, 9]}],
    pool: {r0: 30, r1: 60, min: 1}, crowd: 1, haze: {color: '#C4CCD6', k: 0.0025}},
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
  if (e.eye) add(new THREE.PlaneGeometry(7, 7), basic('#FFF4E4', e.eye), 0, 4, -18);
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
      d.shadow.normalBias = 0.03;
      d.shadow.radius = (l.shadow * (c.far - c.near)) / (2 * o.half);
    }
  }
  return g;
};
