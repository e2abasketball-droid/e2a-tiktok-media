// E2A Sports Engine · tactical: the language. SOLID = it happened, DASHED = it could happen. Primary colour = the team that acts, signal colour = the team that defends,
// white = neutral. At most `maxTogether` families at once (engine config); tests/film.test.ts counts them in every film.
import type {Gfx} from '../../padel/v2/spec';
import type {ShotName} from '../sports/padel/physics';
type P2 = [number, number]; type P3 = [number, number, number];
export type Timing = {t0: number; t1: number; fadeIn?: number; fadeOut?: number; alpha?: number; color?: string; grow?: [number, number]};
export type Tactic = Timing & (
  | {/** flight computed by the engine: dashed when it did not happen */ k: 'flight'; from: P3; to: P2; T: number; top?: number; side?: number; dash?: boolean; px?: number; /** seconds after the first bounce */ after?: number; /** ignores walls: what the flight would be without the glass */ noWalls?: boolean; mark?: boolean}
  | {/** alternatives of a decision, the chosen one last and solid */ k: 'options'; from: P3; list: {to: P2; T: number; top?: number; side?: number; color?: string; chosen?: boolean}[]; step: number}
  | {/** where a player was in this play, as heat on the turf */ k: 'heat'; on: string[]; from: number; to: number; radius?: number}
  | {/** hologram of a player at another play second, kept at the place or moved */ k: 'ghost'; on: string; at: number; to?: number; move?: P2; color?: string}
  | {/** axis and sense of the spin round the ball, from the spin track */ k: 'spin'; size?: number}
  | {/** ripples in a pane or on the turf with a cross at the exact point */ k: 'impact'; at: number; p: P3; n: 'x' | 'y' | 'z'; r?: number}
  | {/** what was expected (dashed) against what happened (solid) after a contact */ k: 'compare'; at: number; p: P3; v?: P3; len: number}
  | {/** words that stand in the scene and face the lens */ k: 'label'; p: P3 | string; text: string; h: number; up?: number; sub?: string}
);
export const FAMILY: Record<Tactic['k'] | Gfx['k'], string> = {flight: 'trajectory', options: 'decision', heat: 'heatmap', ghost: 'ghost', spin: 'spin', impact: 'impact', compare: 'expectation', label: 'label', trail: 'trajectory', arc: 'trajectory', bounce: 'impact', hit: 'impact', zone: 'indicator', ring: 'tracking', move: 'movement', gap: 'indicator', angle: 'decision', doubt: 'decision', line: 'indicator', text: 'label'};
export type {Gfx, ShotName};
