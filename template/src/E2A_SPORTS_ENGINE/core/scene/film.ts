// E2A Sports Engine · a film as data. It is the film of the padel studio (shots, times, titles, subtitles) with what the engine adds; old films stay valid.
import type {Film, Shot} from '../../../padel/v2/spec';
import type {EnvironmentName} from '../../assets/environments';
import type {CameraName, CamParams} from '../cameras/library';
import type {RigName} from '../lighting/presets';
import type {EngineInput} from '../../engine.config';
import type {Tactic} from '../../tactical/spec';
export type EngineShot = Omit<Shot, 'cam'> & {
  cam?: Shot['cam']; /** a camera of the library instead of keys */ camera?: {use: CameraName} & CamParams; /** points that must stay in the picture: the lens opens for them */ keep?: (string | [number, number, number])[]; /** no push out of walls and bodies */ free?: boolean;
  env?: EnvironmentName; light?: RigName; /** one place turns into another while the play goes on: a line of light runs down the court */ sweep?: {to: EnvironmentName; t0: number; t1: number};
  tac?: Tactic[]; /** standing turf fibres round a spot */ fibres?: {at: [number, number]; r: number}; /** glass walls with a planar mirror; default: the engine chooses */ mirror?: ('left' | 'right' | 'near' | 'far')[] | false; /** tighter shadow map for a close-up */ shadow?: {at: [number, number]; half: number}; dust?: boolean;
};
export type EngineFilm = Omit<Film, 'shots' | 'tier'> & {tier?: string; shots: EngineShot[]; engine: EngineInput; /** spin given by each stroke, rpm */ spin?: Record<string, {top: number; side: number}>; caption?: string};
