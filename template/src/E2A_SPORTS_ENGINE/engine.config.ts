// E2A Sports Engine · the central configuration. A film carries this block as `engine`; everything it leaves out comes from its preset, then from DEFAULTS.
import type {EnvironmentName} from './assets/environments';
import type {CameraName} from './core/cameras/library';
import type {RigName} from './core/lighting/presets';
import type {Overrides} from './core/scene/environment';
import type {QualityName} from './quality';
import {PRESETS} from './presets';
import type {PresetName} from './presets';
export type SportName = 'padel' | 'basketball' | 'tennis' | 'football';
export type EngineConfig = {
  sport: SportName; /** folder in public/e2a-engine/branding */ client: string; preset: PresetName; environment: EnvironmentName; quality: QualityName; /** used where a shot names none */ camera: CameraName; /** overrides the light of the environment */ lighting?: RigName; materials: Overrides;
  tactical: {/** families of graphics that may be on screen together */ maxTogether: number; /** families this film may use; empty = all */ allow: string[]};
  output: {width: number; height: number; fps: number; format: 'mp4-h264' | 'png-sequence'; crf: number; loudness: number};
};
export type EngineInput = {[K in keyof EngineConfig]?: EngineConfig[K] extends object ? Partial<EngineConfig[K]> : EngineConfig[K]};
export const DEFAULTS: EngineConfig = {sport: 'padel', client: 'e2a', preset: 'broadcast', environment: 'ENV_01', quality: 'STANDARD', camera: 'CAM_01', materials: {}, tactical: {maxTogether: 2, allow: []}, output: {width: 1920, height: 1080, fps: 30, format: 'mp4-h264', crf: 16, loudness: -14}};
/** defaults <- preset <- film */
export const resolveConfig = (i: EngineInput = {}): EngineConfig => { const p = PRESETS[i.preset ?? DEFAULTS.preset]; const m = <K extends 'tactical' | 'output' | 'materials'>(k: K) => ({...DEFAULTS[k], ...(p as EngineInput)[k], ...i[k]}) as EngineConfig[K]; return {...DEFAULTS, ...p, ...i, tactical: m('tactical'), output: m('output'), materials: m('materials')} as EngineConfig; };
