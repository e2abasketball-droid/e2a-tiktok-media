// E2A Sports Engine · quality: four tiers. A tier is the frame pipeline (gev2) plus what the engine itself draws. A film never changes with the tier: only the
// price of a frame does.
import type {Tier} from '../../gev2/post';
export type QualityName = 'PREVIEW' | 'STANDARD' | 'ULTRA' | 'CINEMATIC';
export type Quality = {name: QualityName; pipe: Tier; /** planar mirrors on glass per frame and their resolution */ mirrors: number; mirrorScale: number; /** standing fibres in a close-up */ fibres: number; /** shells of felt on a near ball */ felt: number; /** share of the crowd and of the leaves */ density: number; /** 3D wires near the lens */ wires: boolean; use: string};
const ao = (samples: number, denoise: number) => ({samples, denoise, half: true});
export const QUALITY: Record<QualityName, Quality> = {
  PREVIEW: {name: 'PREVIEW', mirrors: 0, mirrorScale: 0, fibres: 6000, felt: 0, density: 0.4, wires: false, use: 'cameras, timing, graphics',
    pipe: {id: 'PREVIEW', ss: 0.6, msaa: 4, shadowMap: 1024, blocker: 6, taps: 10, reflect: 0.05, ao: false, bloom: 4, dof: 'off', sub: 1, shutter: 0, crowd: 0.5, anisotropy: 4}},
  STANDARD: {name: 'STANDARD', mirrors: 1, mirrorScale: 0.5, fibres: 26000, felt: 5, density: 0.8, wires: true, use: 'reviews and fast deliveries, no motion blur',
    pipe: {id: 'STANDARD', ss: 1, msaa: 4, shadowMap: 2048, blocker: 8, taps: 16, reflect: 0.05, ao: ao(12, 6), bloom: 6, dof: 'gather', sub: 1, shutter: 0, crowd: 1, anisotropy: 8}},
  ULTRA: {name: 'ULTRA', mirrors: 1, mirrorScale: 0.6, fibres: 60000, felt: 9, density: 1, wires: true, use: 'masters: motion blur from sub-frames that share shadows and occlusion',
    pipe: {id: 'ULTRA', ss: 1, msaa: 4, shadowMap: 3072, blocker: 8, taps: 16, reflect: 0.05, ao: ao(16, 8), bloom: 6, dof: 'gather', sub: 3, shutter: 0.42, crowd: 1, anisotropy: 16, share: true, shareShadow: true}},
  CINEMATIC: {name: 'CINEMATIC', mirrors: 2, mirrorScale: 0.8, fibres: 90000, felt: 14, density: 1, wires: true, use: 'hero shots and stills',
    pipe: {id: 'CINEMATIC', ss: 1, msaa: 0, shadowMap: 4096, blocker: 12, taps: 28, reflect: 0.05, ao: ao(24, 12), bloom: 6, dof: 'gather', sub: 12, shutter: 0.5, crowd: 1, anisotropy: 16, share: true, shareShadow: true}},
};
