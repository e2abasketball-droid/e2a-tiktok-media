// E2A Graphics Engine V2: who plays. The A4 athletes (tools/gev2/athletes) = five body profiles by position, six painted characters.
// Attack uses the character of each profile; defence uses the same bodies with other faces, skins and hair, so ten people are on court.
import * as THREE from 'three';
import {staticFile} from 'remotion';
import type {AthleteModel} from './Athlete';

export type CastName = 'a4' | 'v32';
export const PROFILES = ['base', 'escolta', 'alero', 'ala-pivot', 'pivot'] as const;
export type Profile = (typeof PROFILES)[number];
export type Wear = 'Headband' | 'Wristband_L' | 'Wristband_R' | 'ArmSleeve_R' | 'KneeSleeve_L';
/** character = painted skin (hairline, brows, beard), tone 1 light .. 6 dark, face morph over the one baked in the profile, hair volume
 *  (true / undefined = the one of the profile, false = none, name = another one), accessories in the trim colour of the kit */
export type Character = {skin: string; tone: number; face?: string; hair?: boolean | 'twists' | 'curls' | 'afro'; wear?: Wear[]};
export const CHARACTERS: Record<string, Character> = {
  O1: {skin: 'c1', tone: 5, wear: ['Headband', 'Wristband_L']}, O2: {skin: 'c2', tone: 1, wear: ['Wristband_R']}, O3: {skin: 'c3', tone: 3, wear: ['ArmSleeve_R']},
  O4: {skin: 'c4', tone: 6, wear: ['KneeSleeve_L']}, O5: {skin: 'c5', tone: 4, wear: ['Wristband_L', 'Wristband_R']},
  X1: {skin: 'c3', tone: 3, face: 'face.f3', hair: false, wear: ['Headband']}, X2: {skin: 'c4', tone: 6, face: 'face.f2', hair: false, wear: ['ArmSleeve_R']},
  X3: {skin: 'c6', tone: 2, face: 'face.f5', hair: 'curls'}, X4: {skin: 'c1', tone: 5, face: 'face.f1', hair: 'twists', wear: ['Wristband_R']},
  X5: {skin: 'c3', tone: 3, face: 'face.f3', hair: false, wear: ['KneeSleeve_L']},
};
/** names of the meshes a character takes from the extras file */
export const extrasOf = (c?: Character): string[] => (c ? [...(c.wear ?? []).map((w) => `E2A_${w}`), ...(typeof c.hair === 'string' ? [`E2A_HairAlt_${c.hair}`] : [])] : []);
const HAIR = ['#2A1C13', '#2A1C13', '#15100D', '#120D0B', '#0F0B09', '#0D0A09', '#0B0908'];
export const hairOf = (c: Character) => HAIR[c.tone];

const DIR = 'gev2/athletes/';
export const a4 = (profile: Profile, lod = false): AthleteModel => ({glb: `${DIR}a4_${profile}${lod ? '_lod1' : ''}.glb`, rig: `${DIR}a4-${profile}.rig.json`, extras: `${DIR}a4_${profile}_extras.glb`, kind: 'a4', frontU: 0.25});
/** O1/X1 = base ... O5/X5 = pivot */
export const a4Of = (id: string, lod = false) => a4(PROFILES[Math.max(0, Math.min(4, Number(id.replace(/\D/g, '') || 1) - 1))], lod);

const tex: Record<string, THREE.Texture> = {};
export const castTexture = (n: string) => tex[n];
/** painted skins and shoe colourways that are not referenced by the GLB itself */
export const loadCastTextures = async () => {
  const L = new THREE.TextureLoader();
  await Promise.all(['skin_c1', 'skin_c2', 'skin_c3', 'skin_c4', 'skin_c5', 'skin_c6', 'shoe_white', 'shoe_navy', 'shoe_black', 'shoe_lab'].filter((n) => !tex[n]).map(async (n) => {
    const t = await L.loadAsync(staticFile(`${DIR}tex/${n}.jpg`));
    t.colorSpace = THREE.SRGBColorSpace;
    t.flipY = false;
    t.anisotropy = 8;
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    tex[n] = t;
  }));
};
