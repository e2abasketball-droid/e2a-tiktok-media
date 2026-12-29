// E2A Sports Engine · presets: starting points for a kind of film.
import type {EngineInput} from '../engine.config';
export type PresetName = 'educational' | 'cinematic' | 'broadcast' | 'social';
export const PRESETS: Record<PresetName, EngineInput> = {
  educational: {environment: 'ENV_01', quality: 'ULTRA', camera: 'CAM_01', tactical: {maxTogether: 3}, output: {width: 1920, height: 1080, fps: 30}},
  social: {environment: 'ENV_01', quality: 'ULTRA', camera: 'CAM_11', tactical: {maxTogether: 2}, output: {width: 1080, height: 1920, fps: 30}},
  cinematic: {environment: 'ENV_01', quality: 'CINEMATIC', camera: 'CAM_07', tactical: {maxTogether: 1}, output: {width: 1920, height: 1080, fps: 30, crf: 14}},
  broadcast: {environment: 'ENV_01', quality: 'STANDARD', camera: 'CAM_01', tactical: {maxTogether: 2}, output: {width: 1920, height: 1080, fps: 60}},
};
