// E2A Graphics Engine V2: who plays. The A4 athletes (tools/gev2/athletes) = five body profiles by position, twelve painted characters
// (CAST). Ten of them are on court by default (CHARACTERS), so nobody shares a head; c6 and c12 are on the bench. All fictional.
import * as THREE from 'three';
import {staticFile} from 'remotion';
import type {AthleteModel} from './Athlete';
import type {IrisName, Nose} from './face';
import {CUTS, hairReady, loadHairMap} from './hair';
import type {BeardName, CutLook, CutName} from './hair';

export type CastName = 'a4' | 'v32';
export const PROFILES = ['base', 'escolta', 'alero', 'ala-pivot', 'pivot'] as const;
export type Profile = (typeof PROFILES)[number];
export type HairName = 'twists' | 'curls' | 'afro' | 'crop' | 'hightop' | 'bun';
type Side = 'L' | 'R';
export type Wear = 'Headband' | 'Glasses' | `Wristband_${Side}` | `ArmSleeve_${Side}` | `KneeSleeve_${Side}` | `KneePad_${Side}`;
/** how the materials are rendered (Athlete.tsx FINISH) */
export type Finish = 'stylised' | 'semi' | 'realistic';
/** character = painted skin (hairline, brows, beard), tone 1 light .. 6 dark; face = one recipe ('f3') or a mix whose weights add up to 1
 *  ({f1: 0.5, f4: 0.5}); hair volume: true / undefined = the one of the profile, false = none (painted only), name = another one; ink = hair
 *  colour when it is not the one of the tone; accessories in the trim colour of the kit. cut, beard, iris (V2.1, hair.ts and face.ts): real strands and living eyes;
 *  without them they follow `hair` and `skin`; cut: false = the old volumes */
export type Character = {/** V3: own nose (face.ts NOSE_VERT) */ nose?: Nose; skin: string; tone: number; face?: string | Record<string, number>; hair?: boolean | HairName; ink?: string; wear?: Wear[]; finish?: Finish; cut?: CutName | CutLook | false; beard?: BeardName; iris?: IrisName};
/** the squad: profile = the body each of them was designed on (any character fits any body) */
export const CAST = {
  c1: {nose: [0.14, -1.0, 0.5], profile: 'base', skin: 'c1', tone: 5, face: {f1: 1}, hair: 'twists', wear: ['Headband', 'Wristband_L'], cut: 'twists', beard: 'goatee', iris: 'dark'},
  c2: {nose: [-0.10, 2.0, 0], profile: 'escolta', skin: 'c2', tone: 1, face: {f4: 1}, hair: 'curls', wear: ['Wristband_R'], cut: 'curls', beard: 'stubble', iris: 'hazel'},
  c3: {nose: [0.04, 0.5, 1.5], profile: 'alero', skin: 'c3', tone: 3, face: {f3: 1}, hair: false, wear: ['ArmSleeve_R'], cut: 'buzz', beard: 'none', iris: 'brown'},
  c4: {nose: [0.20, -1.5, 0], profile: 'ala-pivot', skin: 'c4', tone: 6, face: {f2: 1}, hair: false, wear: ['KneePad_L', 'KneePad_R'], cut: 'fade', beard: 'short', iris: 'dark'},
  c5: {nose: [0.08, 1.0, -1.0], profile: 'pivot', skin: 'c5', tone: 4, face: {f6: 0.75, f3: 0.25}, hair: 'afro', wear: ['Wristband_L', 'Wristband_R'], cut: 'afro', beard: 'goatee', iris: 'brown'},
  c6: {nose: [-0.05, 1.5, 1.0], profile: 'escolta', skin: 'c6', tone: 2, face: {f5: 1}, hair: 'curls', ink: '#1B130E', cut: 'curls', beard: 'none', iris: 'brown'},
  c7: {nose: [-0.04, 3.0, 1.5], profile: 'pivot', skin: 'c7', tone: 2, face: {f7: 1}, hair: 'crop', ink: '#3A281B', wear: ['KneeSleeve_R'], cut: 'crop', beard: 'full', iris: 'green'},
  c8: {nose: [0.16, 0, 1.0], profile: 'ala-pivot', skin: 'c8', tone: 6, face: {f1: 0.5, f7: 0.5}, hair: false, wear: ['ArmSleeve_L'], cut: 'shaved', beard: 'full', iris: 'dark'},
  c9: {nose: [0.06, -0.5, -1.0], profile: 'escolta', skin: 'c9', tone: 4, face: {f3: 0.5, f6: 0.5}, hair: false, wear: ['Headband', 'KneeSleeve_L'], cut: 'cornrows', beard: 'chinstrap', iris: 'brown'},
  c10: {nose: [-0.12, 1.0, -1.0], profile: 'base', skin: 'c10', tone: 1, face: {f5: 0.6, f4: 0.4}, hair: 'crop', ink: '#8A6238', wear: ['Glasses'], cut: 'crop', beard: 'none', iris: 'blue'},
  c11: {nose: [0.10, -1.0, 1.0], profile: 'alero', skin: 'c11', tone: 3, face: {f5: 0.6, f1: 0.4}, hair: 'bun', ink: '#17100C', wear: ['Wristband_L'], cut: 'bun', beard: 'moustache', iris: 'dark'},
  c12: {nose: [0.12, 0.5, 0], profile: 'base', skin: 'c12', tone: 5, face: {f6: 1}, hair: 'hightop', wear: ['KneePad_R', 'Wristband_R'], cut: 'hightop', beard: 'stubble', iris: 'brown'},
} satisfies Record<string, Character & {profile: Profile}>;
/** the default ten: O1 .. O5 and X1 .. X5 = base .. pivot */
export const CHARACTERS: Record<string, Character> = {O1: CAST.c1, O2: CAST.c2, O3: CAST.c3, O4: CAST.c4, O5: CAST.c5, X1: CAST.c10, X2: CAST.c9, X3: CAST.c11, X4: CAST.c8, X5: CAST.c7} as Record<string, Character>;
/** hair and face every body brings by itself (tools/gev2/athletes/a4parts_np.py DEFAULT) */
const OWN: Record<Profile, {hair?: HairName; face: string}> = {base: {hair: 'twists', face: 'f1'}, escolta: {hair: 'curls', face: 'f4'}, alero: {face: 'f3'}, 'ala-pivot': {face: 'f2'}, pivot: {hair: 'afro', face: 'f2'}};
const profileOf = (glb: string) => PROFILES.find((p) => new RegExp(`a4_${p}(_|\\.)`).test(glb)) ?? 'base';
export const ownFace = (glb: string) => OWN[profileOf(glb)].face;
/** haircut, beard and eyes of a character: his own words, else those of his skin in the CAST */
const base = (c: Character) => (CAST as Record<string, Character>)[c.skin];
export const cutOf = (c?: Character): CutLook | null | undefined => {
  if (!c || c.cut === false || !hairReady()) return undefined;
  const n = c.cut ?? (typeof c.hair === 'string' ? c.hair : base(c)?.cut);
  return typeof n === 'object' ? n : n ? CUTS[n] : undefined;
};
export const beardOf = (c?: Character): BeardName => c?.beard ?? (c && base(c)?.beard) ?? 'none';
/** the nose of a character: his own, else the one of his skin in the CAST, else the head as built */
export const noseOf = (c?: Character): Nose => c?.nose ?? (c && base(c)?.nose) ?? [0, 0, 0];
export const irisOf = (c?: Character): IrisName => c?.iris ?? (c && base(c)?.iris) ?? 'brown';
/** the volume mesh of the GLB is drawn only for the cuts that still need it */
const volume = (c?: Character) => { const k = cutOf(c); return k === undefined || !!k?.mesh; };
const ownVolume = (c: Character | undefined, glb: string) => !c || c.hair === undefined || c.hair === true || c.hair === OWN[profileOf(glb)].hair;
/** does this body show its own hair mesh for this character? */
export const ownHair = (c: Character | undefined, glb: string) => ownVolume(c, glb) && volume(c);
/** names of the meshes a character takes from the extras file */
export const extrasOf = (c?: Character, glb = ''): string[] => (c ? [...(c.wear ?? []).flatMap((w) => (w === 'Glasses' ? ['E2A_Glasses', 'E2A_GlassesLens'] : [`E2A_${w}`])), ...(typeof c.hair === 'string' && volume(c) && !ownVolume(c, glb) ? [`E2A_HairAlt_${c.hair}`] : [])] : []);
/** morph weights that belong to the character: face recipe and hair pressed by the headband */
export const lookMorphs = (c?: Character): Record<string, number> => {
  const o: Record<string, number> = {};
  const f = c?.face;
  if (typeof f === 'string') o[f.startsWith('face.') ? f : `face.${f}`] = 1;
  else for (const [k, w] of Object.entries(f ?? {})) o[`face.${k}`] = w;
  if (c?.wear?.includes('Headband')) o.band = 1;
  return o;
};
const HAIR = ['#2A1C13', '#2A1C13', '#15100D', '#120D0B', '#0F0B09', '#0D0A09', '#0B0908'];
export const hairOf = (c: Character) => c.ink ?? HAIR[c.tone];
/** mean colour of the painted skins (tools/gev2/athletes/a4look.py TONES): beards, brows and short hair let it through */
const TONE = ['#A8765F', '#D8A58F', '#CB977E', '#A8765F', '#805C4B', '#6A4D3F', '#584136'];
export const toneOf = (c: Character) => TONE[c.tone];

const DIR = 'gev2/athletes/';
export const a4 = (profile: Profile, lod = false): AthleteModel => ({glb: `${DIR}a4_${profile}${lod ? '_lod1' : ''}.glb`, rig: `${DIR}a4-${profile}.rig.json`, extras: `${DIR}a4_${profile}_extras.glb`, kind: 'a4', frontU: 0.25});
/** O1/X1 = base ... O5/X5 = pivot */
export const a4Of = (id: string, lod = false) => a4(PROFILES[Math.max(0, Math.min(4, Number(id.replace(/\D/g, '') || 1) - 1))], lod);

const tex: Record<string, THREE.Texture> = {};
export const castTexture = (n: string) => tex[n];
/** painted skins (`skins` = the ones this shot needs; default: the ten on court) and shoe colourways that are not referenced by the GLB itself */
export const loadCastTextures = async (skins: (string | undefined)[] = Object.values(CHARACTERS).map((c) => c.skin)) => {
  const L = new THREE.TextureLoader();
  await loadHairMap();
  await Promise.all([...new Set(skins.filter((n) => !!n).map((n) => `skin_${n}`)), 'shoe_white', 'shoe_navy', 'shoe_black', 'shoe_lab'].filter((n) => !tex[n]).map(async (n) => {
    const t = await L.loadAsync(staticFile(`${DIR}tex/${n}.jpg`));
    t.colorSpace = THREE.SRGBColorSpace;
    t.flipY = false;
    t.anisotropy = 8;
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    tex[n] = t;
  }));
};
