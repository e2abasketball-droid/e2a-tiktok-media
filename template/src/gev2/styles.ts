// E2A Graphics Engine V2: style presets = court + arena + light + grade + kits + overlay palette. Add one: copy an entry, change
// the data, render it with scripts/gev2-stills.mjs (docs/graphics-engine-v2/RENDER_CORE.md).
import type {ArenaCfg, ArenaName} from './Arena';
import type {CourtCfg} from './Court';
import type {Palette} from './floorLayer';
import {PALETTE} from './floorLayer';
import type {Kit, KitName} from './kits';
import type {LightName, LightPreset} from './lights';
import type {Grade, GradeName} from './post';

export type Style = {name: string; court: CourtCfg; arena: ArenaName | ArenaCfg; light: LightName | LightPreset; grade: GradeName | Grade; kits: {O: KitName | Kit; X: KitName | Kit}; palette: Palette; crowd?: number};
// paint is lit by a warm key: the pigment is bluer and lighter than the brand navy so that it READS as #0B1C3D on screen
const NAVY = '#0C3470', DEEP = '#08285A', GOLD = '#C9A24D';
export const STYLES = {
  /** A: the E2A look. Honey maple, navy paint, gold inlay, two-tone rim light, arena at night */
  signature: {name: 'E2A Signature 2.0', arena: 'proArena', light: 'signature', grade: 'signature', kits: {O: 'navy', X: 'white'}, palette: PALETTE,
    court: {wood: 'honeyMaple', line: '#F7F4EC', key: NAVY, apron: DEEP, circle: NAVY, surround: '#0A1226', logo: {center: 2.9}, word: 'E2A BASKETBALL', wordColor: GOLD, proj: {gain: 1.7, under: 0.7}}},
  /** B: broadcast-drama contrast, one hot pool of light, shallow focus */
  cinematic: {name: 'Cinematic', arena: 'darkArena', light: 'theatre', grade: 'cinematic', kits: {O: 'whiteGold', X: 'midnight'}, palette: {...PALETTE, space: '#FFE9BF'},
    court: {wood: 'naturalOak', line: '#EFE6D2', key: '#121C33', apron: '#0B1222', circle: '#121C33', surround: '#05080F', logo: {center: 2.9}, word: 'MORE THAN A GAME', wordColor: '#A9842F', reflect: 1.25, proj: {gain: 1.6, under: 0.75}}},
  /** C: teaching studio, soft light, nothing competes with the action */
  tacticalStudio: {name: 'Premium Tactical Studio', arena: 'tacticalStudio', light: 'studioSoft', grade: 'studio', kits: {O: 'navy', X: 'white'}, palette: {...PALETTE, attack: '#F5B93A'},
    court: {wood: 'ash', line: '#FFFFFF', key: '#1A335F', apron: '#13284F', circle: '#1A335F', surround: '#0C1424', logo: {center: 2.9}, reflect: 0.9, proj: {gain: 1.5, under: 0.8}}},
  /** D: charcoal floor, cold key, gold against ice */
  darkElite: {name: 'Dark Elite', arena: 'darkArena', light: 'eliteCool', grade: 'darkElite', kits: {O: 'gold', X: 'ice'}, palette: {...PALETTE, attack: '#FFC94D'},
    court: {wood: 'charcoal', line: '#E9EDF5', key: '#0B1836', apron: '#070D1C', circle: '#0B1836', surround: '#04070E', logo: {center: 2.9}, word: 'E2A BASKETBALL', wordColor: GOLD, reflect: 1.3, proj: {gain: 1.7, under: 0.6}}},
  /** E: performance laboratory, high key */
  whiteLab: {name: 'White Performance Lab', arena: 'whiteLab', light: 'whiteLab', grade: 'whiteLab', kits: {O: 'navy', X: 'gold'}, palette: {...PALETTE, attack: '#0F2E6B', defence: '#C58A12', space: '#2F6FD6', pass: '#0B1C3D', ink: '#0B1C3D'},
    court: {wood: 'whiteLab', line: '#0B1C3D', key: '#D4DBE6', apron: '#C9A24D', circle: '#D4DBE6', surround: '#EEF1F5', apronW: 0.5, logo: {center: 2.9}, reflect: 1.1, proj: {gain: 0.55, under: 0.82}}},
  /** F: live-production clarity: even light, saturated floor, bright boards */
  hybridBroadcast: {name: 'Hybrid Broadcast', arena: 'proArena', light: 'arenaBroadcast', grade: 'broadcast', kits: {O: 'navy', X: 'white'}, palette: {...PALETTE, attack: '#FFC53D', defence: '#7FD0FF'},
    court: {wood: 'honeyMaple', line: '#FFFFFF', key: '#0F3F8C', apron: '#0F3F8C', circle: '#0F3F8C', surround: '#111A2E', logo: {center: 2.9}, word: 'E2A BASKETBALL', wordColor: '#FFFFFF', proj: {gain: 1.6, under: 0.75}}},
  /** G, original: glass floor with light in the lines, the court as an instrument */
  nightGlass: {name: 'Night Glass', arena: {kind: 'minimal', bg: '#0A1838', bgTop: '#03060F'}, light: 'eliteCool', grade: 'darkElite', kits: {O: 'gold', X: 'ice'}, palette: {...PALETTE, attack: '#FFC94D', defence: '#9FD4FF'},
    court: {wood: 'navyGlass', line: '#BFD9FF', key: '#0E2350', apron: '#081530', circle: '#0E2350', surround: '#050A18', logo: {center: 2.9}, reflect: 1.2, lineGlow: 0.9, proj: {gain: 1.9, under: 0.5}}},
  /** H, original: late sun through a training hall, oak and warm shadows */
  goldenHour: {name: 'Golden Hour', arena: 'corporate', light: 'goldenHour', grade: 'heritage', kits: {O: 'whiteGold', X: 'navy'}, palette: {...PALETTE, attack: '#FFD27A', defence: '#CFE3FF'},
    court: {wood: 'naturalOak', line: '#FBF3E2', key: '#1B2B4C', apron: '#1B2B4C', circle: '#1B2B4C', surround: '#141B2C', logo: {center: 2.9}, word: 'E2A BASKETBALL', wordColor: GOLD, proj: {gain: 1.6, under: 0.75}}},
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
