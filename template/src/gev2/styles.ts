// E2A Graphics Engine V2: style presets = court + arena + light + grade + kits + overlay palette. Add one: copy an entry, change
// the data, render it with scripts/gev2-stills.mjs (docs/graphics-engine-v2/RENDER_CORE.md).
import type {ArenaCfg, ArenaName} from './Arena';
import type {CourtCfg} from './Court';
import type {Palette} from './floorLayer';
import {PALETTE} from './floorLayer';
import type {Kit, KitName} from './kits';
import type {LightName, LightPreset} from './lights';
import type {Grade, GradeName} from './post';

export type Style = {name: string; court: CourtCfg; arena: ArenaName | ArenaCfg; light: LightName | LightPreset; grade: GradeName | Grade; kits: {O: KitName | Kit; X: KitName | Kit}; palette: Palette; crowd?: number;
  /** default lens when the spec has no focus keys: background falls off, players within `range` metres stay sharp */
  dof?: {aperture: number; range: number};
  /** softness of everything outside the court (radius in screen widths); default 0.0045 in arenas with stands, 0 elsewhere */
  stands?: number};
// paint is lit by a warm key: the pigment is bluer and lighter than the brand navy so that it READS as #0B1C3D on screen
const NAVY = '#07355F', DEEP = '#052A4C', GOLD = '#C9A24D';
/** the E2A court, the same design in every final direction: gold inlay, motto in the paint, ball seams round the logo, darker boards behind the arc */
const E2A_COURT = {line: '#F7F4EC', logo: {center: 3.0, apron: 1.5}, word: 'E2A BASKETBALL', wordColor: GOLD, identity: {inlay: GOLD, motto: 0.2, seams: 0.12, stain: 0.07}} satisfies Partial<CourtCfg>;
export const STYLES = {
  /** FINAL A, daily identity: warm maple, navy paint, gold light, medium contrast, full house */
  signatureV2: {name: 'E2A Signature V2', dof: {aperture: 0.10, range: 6}, arena: 'homeCourt', light: 'signatureV2', grade: 'signatureV2', kits: {O: 'navy', X: 'white'}, palette: PALETTE,
    court: {...E2A_COURT, wood: 'honeyMaple', key: NAVY, apron: DEEP, circle: NAVY, surround: '#0A1226', halo: 0.6, varnish: {lobe: 0.075, sheen: 1, mirror: 1}, proj: {gain: 1.7, under: 0.7}}},
  /** FINAL B, film: dark house, one strong key, haze, deep gloss, warm lights against cool shadows */
  cinematic3d: {name: 'E2A Cinematic 3D', dof: {aperture: 0.15, range: 3.5}, arena: 'nightHouse', light: 'cinematic3d', grade: 'cinematic3d', kits: {O: 'whiteGold', X: 'midnight'}, palette: {...PALETTE, space: '#FFE9BF'},
    court: {...E2A_COURT, wood: 'smokedOak', line: '#F1E8D4', key: '#0B3358', apron: '#07243F', circle: '#0B3358', surround: '#05080F', halo: 0.5, varnish: {lobe: 0.055, sheen: 1.5, mirror: 1.15}, proj: {gain: 1.6, under: 0.75}}},
  /** FINAL C, teaching: calm room, matt floor, even light, everything serves lines, players and graphics */
  tacticalPro: {name: 'E2A Tactical Pro', arena: 'drawingRoom', light: 'tacticalPro', grade: 'tacticalPro', kits: {O: 'navy', X: 'white'}, palette: {...PALETTE, attack: '#F5B93A'},
    court: {...E2A_COURT, wood: 'mattMaple', line: '#FFFFFF', key: '#1C4670', apron: '#123253', circle: '#1C4670', surround: '#0C1424', halo: 0.5, identity: {inlay: GOLD, motto: 0.1, seams: 0.07, stain: 0.08}, varnish: {lobe: 0.2, sheen: 0.35, mirror: 0.6}, proj: {gain: 1.5, under: 0.8}}},
  /** A: the E2A look. Honey maple, navy paint, gold inlay, two-tone rim light, arena at night */
  signature: {name: 'E2A Signature 2.0', dof: {aperture: 0.11, range: 6}, arena: 'proArena', light: 'signature', grade: 'signature', kits: {O: 'navy', X: 'white'}, palette: PALETTE,
    court: {wood: 'honeyMaple', line: '#F7F4EC', key: NAVY, apron: DEEP, circle: NAVY, surround: '#0A1226', logo: {center: 2.9}, word: 'E2A BASKETBALL', wordColor: GOLD, proj: {gain: 1.7, under: 0.7}}},
  /** B: broadcast-drama contrast, one hot pool of light, shallow focus */
  cinematic: {name: 'Cinematic', dof: {aperture: 0.16, range: 3}, arena: 'darkArena', light: 'theatre', grade: 'cinematic', kits: {O: 'whiteGold', X: 'midnight'}, palette: {...PALETTE, space: '#FFE9BF'},
    court: {wood: 'naturalOak', line: '#EFE6D2', key: '#0C3358', apron: '#07243F', circle: '#0C3358', surround: '#05080F', logo: {center: 2.9}, word: 'MORE THAN A GAME', wordColor: '#A9842F', reflect: 1.25, proj: {gain: 1.6, under: 0.75}}},
  /** C: teaching studio, soft light, nothing competes with the action */
  tacticalStudio: {name: 'Premium Tactical Studio', arena: 'tacticalStudio', light: 'studioSoft', grade: 'studio', kits: {O: 'navy', X: 'white'}, palette: {...PALETTE, attack: '#F5B93A'},
    court: {wood: 'ash', line: '#FFFFFF', key: '#0E365E', apron: '#0A2947', circle: '#0E365E', surround: '#0C1424', logo: {center: 2.9}, reflect: 0.9, proj: {gain: 1.5, under: 0.8}}},
  /** D: charcoal floor, cold key, gold against ice */
  darkElite: {name: 'Dark Elite', dof: {aperture: 0.12, range: 5}, arena: 'darkArena', light: 'eliteCool', grade: 'darkElite', kits: {O: 'gold', X: 'ice'}, palette: {...PALETTE, attack: '#FFC94D'},
    court: {wood: 'charcoal', line: '#E9EDF5', key: '#0C2B4C', apron: '#081E38', circle: '#0C2B4C', surround: '#04070E', logo: {center: 2.9}, word: 'E2A BASKETBALL', wordColor: GOLD, reflect: 1.3, proj: {gain: 1.7, under: 0.6}}},
  /** E: performance laboratory, high key */
  whiteLab: {name: 'White Performance Lab', arena: 'whiteLab', light: 'whiteLab', grade: 'whiteLab', kits: {O: 'navy', X: 'gold'}, palette: {...PALETTE, attack: '#04205E', defence: '#B87A06', space: '#2F6FD6', pass: '#0B1C3D', ink: '#0B1C3D'},
    court: {wood: 'whiteLab', line: '#0B1C3D', key: '#9DB0CB', apron: '#C9A24D', circle: '#9DB0CB', surround: '#CDD3DC', apronW: 0.5, logo: {center: 2.9}, reflect: 1.1, proj: {gain: 0.55, under: 0.82, ink: 0.92}}},
  /** F: live-production clarity: even light, saturated floor, bright boards */
  hybridBroadcast: {name: 'Hybrid Broadcast', dof: {aperture: 0.05, range: 8}, arena: 'proArena', light: 'arenaBroadcast', grade: 'broadcast', kits: {O: 'navy', X: 'white'}, palette: {...PALETTE, attack: '#FFC53D', defence: '#7FD0FF'},
    court: {wood: 'honeyMaple', line: '#FFFFFF', key: '#0B3F6C', apron: '#0B3F6C', circle: '#0B3F6C', surround: '#111A2E', logo: {center: 2.9}, word: 'E2A BASKETBALL', wordColor: '#FFFFFF', proj: {gain: 1.6, under: 0.75}}},
  /** G, original: glass floor with light in the lines, the court as an instrument */
  nightGlass: {name: 'Night Glass', arena: {kind: 'minimal', bg: '#0A1838', bgTop: '#03060F'}, light: 'eliteCool', grade: 'darkElite', kits: {O: 'gold', X: 'ice'}, palette: {...PALETTE, attack: '#FFC94D', defence: '#9FD4FF'},
    court: {wood: 'navyGlass', line: '#BFD9FF', key: '#123A66', apron: '#0B2746', circle: '#123A66', surround: '#050A18', logo: {center: 2.9}, reflect: 1.2, lineGlow: 0.9, grid: 0.10, proj: {gain: 1.9, under: 0.5}}},
  /** H, original: late sun through a training hall, oak and warm shadows */
  goldenHour: {name: 'Golden Hour', dof: {aperture: 0.12, range: 5}, arena: 'corporate', light: 'goldenHour', grade: 'heritage', kits: {O: 'whiteGold', X: 'navy'}, palette: {...PALETTE, attack: '#FFD27A', defence: '#CFE3FF'},
    court: {wood: 'naturalOak', line: '#FBF3E2', key: '#1D4A82', apron: '#173C6C', circle: '#1D4A82', surround: '#141B2C', logo: {center: 2.9}, word: 'E2A BASKETBALL', wordColor: GOLD, proj: {gain: 1.6, under: 0.75}}},
} satisfies Record<string, Style>;
export type StyleName = keyof typeof STYLES;

const isObj = (x: unknown): x is Record<string, unknown> => !!x && typeof x === 'object' && !Array.isArray(x);
export const merge = <T,>(a: T, b: unknown): T => {
  if (!isObj(b) || !isObj(a)) return (b === undefined ? a : b) as T;
  const o: Record<string, unknown> = {...a};
  for (const [k, v] of Object.entries(b)) o[k] = merge((a as Record<string, unknown>)[k], v);
  return o as T;
};
export const styleOf = (s: StyleName | Style, over?: unknown): Style => merge((typeof s === 'string' ? STYLES[s] : s) as Style, over);
