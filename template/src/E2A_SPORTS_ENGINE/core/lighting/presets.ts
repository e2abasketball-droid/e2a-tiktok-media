// E2A Sports Engine · core/lighting: three finished looks, all with the same four directional lights and one hemisphere, so that a film can go from one to
// the other without a new shader: A DAYLIGHT ACADEMY, B PROFESSIONAL ARENA, C TACTICAL STUDIO. LIGHTING_PRESETS.md says what every light is for.
import type {Grade} from '../../../gev2/post';

export type SunSky = {zenith: string; horizon: string; ground: string; sun: string; sunK: number};
export type Rig = {
  id: string; label: string;
  /** picture based light: `rig` = panels of a hall or studio, `sky` = daylight dome */ ibl: {kind: 'rig'; top: string; horizon: string; floor: string; boxes: number; boxK: number; boxColor: string; front: number} | ({kind: 'sky'} & SunSky); iblK: number;
  hemi: [string, string, number];
  /** key, second key (both throw shadows), warm rim, cool rim. from = direction in play metres; soft = width of the penumbra */
  lights: [L4, L4, L4, L4];
  /** ambient on players only, share of the floor light that reaches them from below, light from the camera side, how neutral skin / cloth stay */ body: number; bounce: number; front: number; pure: [number, number];
  haze: {color: string; k: number}; grade: Grade;
};
export type L4 = {color: string; k: number; from: [number, number, number]; soft: number};
export const RIGS = {
  A_DAYLIGHT_ACADEMY: {id: 'A_DAYLIGHT_ACADEMY', label: 'A · Daylight academy',
    ibl: {kind: 'sky', zenith: '#3F7FBF', horizon: '#CFE0EA', ground: '#8E938A', sun: '#FFF1D6', sunK: 9}, iblK: 0.80, hemi: ['#CFE4F7', '#8F9A90', 0.95],
    lights: [{color: '#FFEBCB', k: 4.3, from: [7.5, -5, 10.5], soft: 0.007}, {color: '#BFD9F2', k: 0.55, from: [-6, 9, 12], soft: 0.10}, {color: '#FFD9A6', k: 0.7, from: [-9, -8, 5], soft: 0}, {color: '#BFE0FF', k: 0.6, from: [9, 9, 7], soft: 0}],
    body: 1.12, bounce: 0.42, front: 0.05, pure: [0.12, 0.05], haze: {color: '#BFD3E2', k: 0.0028},
    grade: {exposure: 1.12, tone: 'filmic', contrast: 1.03, sat: 1.05, lift: [0.002, 0.003, 0.004], gamma: [1.02, 1.02, 1.01], gain: [1.01, 1, 0.985], shadowTint: '#243A4E', highTint: '#FFF3DC', split: 0.10, vignette: 0.14, grain: 0.006, bloom: 0.26, bloomThr: 1.5, sharpen: 0.32}},
  B_PROFESSIONAL_ARENA: {id: 'B_PROFESSIONAL_ARENA', label: 'B · Professional arena',
    ibl: {kind: 'rig', top: '#23282D', horizon: '#3A4248', floor: '#24505F', boxes: 8, boxK: 8, boxColor: '#FBFAF6', front: 0.8}, iblK: 0.95, hemi: ['#F2F2EE', '#35606F', 0.68],
    lights: [{color: '#FFF6EA', k: 3.0, from: [6.5, -5, 13], soft: 0.026}, {color: '#F3F6FF', k: 1.8, from: [-7.5, 8, 13], soft: 0.034}, {color: '#FFA45E', k: 1.5, from: [-10, -7, 5], soft: 0}, {color: '#A9DDF5', k: 1.5, from: [10, 8, 6], soft: 0}],
    body: 1.4, bounce: 0.5, front: 0.13, pure: [0.2, 0.08], haze: {color: '#3A4A54', k: 0.0045},
    grade: {exposure: 1.02, tone: 'filmic', contrast: 1.05, sat: 1.06, lift: [0.002, 0.003, 0.005], gamma: [1.03, 1.03, 1.03], gain: [1.01, 1, 0.985], shadowTint: '#13303E', highTint: '#FFF1DC', split: 0.10, vignette: 0.22, grain: 0.008, bloom: 0.40, bloomThr: 1.15, sharpen: 0.34}},
  C_TACTICAL_STUDIO: {id: 'C_TACTICAL_STUDIO', label: 'C · Tactical studio',
    ibl: {kind: 'rig', top: '#0B1014', horizon: '#111A20', floor: '#0B1C24', boxes: 4, boxK: 9, boxColor: '#EAF4F8', front: 0.6}, iblK: 0.75, hemi: ['#C9D9E2', '#123444', 0.62],
    lights: [{color: '#F6FAFF', k: 2.9, from: [4.5, -7, 13], soft: 0.045}, {color: '#D7ECF6', k: 1.1, from: [-6, 7, 13], soft: 0.055}, {color: '#FF9A4E', k: 2.3, from: [-10, 6, 4.5], soft: 0}, {color: '#5CC4EA', k: 2.6, from: [10, 9, 5], soft: 0}],
    body: 1.55, bounce: 0.25, front: 0.16, pure: [0.2, 0.08], haze: {color: '#0A1A22', k: 0.006},
    grade: {exposure: 1.22, tone: 'filmic', contrast: 1.04, sat: 1.02, lift: [0.001, 0.002, 0.004], gamma: [1.02, 1.02, 1.03], gain: [1, 1, 1], shadowTint: '#0D2733', highTint: '#FFF3E2', split: 0.10, vignette: 0.30, grain: 0.007, bloom: 0.46, bloomThr: 1.05, sharpen: 0.34}},
} satisfies Record<string, Rig>;
export type RigName = keyof typeof RIGS;
