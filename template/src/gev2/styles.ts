// E2A Graphics Engine V2: style presets = court + arena + light + grade + kits + overlay palette. Add one: copy an entry, change
// the data, render it with scripts/gev2-stills.mjs (docs/graphics-engine-v2/RENDER_CORE.md).
import type {ArenaCfg, ArenaName} from './Arena';
import {ARENAS} from './Arena';
import type {CourtCfg} from './Court';
import type {Palette} from './floorLayer';
import {PALETTE} from './floorLayer';
import type {Kit, KitName} from './kits';
import type {LightName, LightPreset} from './lights';
import {LIGHTS} from './lights';
import type {Grade, GradeName} from './post';
import {GRADES} from './post';

export type Style = {name: string; court: CourtCfg; arena: ArenaName | ArenaCfg; light: LightName | LightPreset; grade: GradeName | Grade; kits: {O: KitName | Kit; X: KitName | Kit}; palette: Palette; crowd?: number;
  /** default lens when the spec has no focus keys: background falls off, players within `range` metres stay sharp */
  dof?: {aperture: number; range: number};
  /** V3 (default none = V2.1): detail of the bodies for shots where a player is a third of the picture or more. wrinkle: folds that the pose pulls into the
   *  jersey and the shorts of both teams (wrinkles.ts, 1 = as photographed); muscle: relief of arms and legs that grows with the load (skin.ts RELIEF, 1);
   *  hair: black hair keeps the form of the head (hair.ts HAIR_FORM, 1); matte: 0..1, dry knitted cloth without the satin light on dark kits (Athlete.tsx) */
  body?: {wrinkle?: number; muscle?: number; hair?: number; matte?: number};
  /** softness of everything outside the court (radius in screen widths); default 0.0045 in arenas with stands, 0 elsewhere */
  stands?: number;
  /** V3, 0..1 (default 0): the softness of the stands grows when they are nearer than 10 m to the lens (post.ts STANDS; E07, near crowd that reads as dolls) */
  standsNear?: number};
// paint is lit by a warm key: the pigment is bluer and lighter than the brand navy so that it READS as #0B1C3D on screen
const NAVY = '#07355F', DEEP = '#052A4C', GOLD = '#C9A24D';
/** the E2A court, the same design in every final direction: gold inlay, motto tone on tone in the paint, darker boards behind the arc, logos */
const E2A_COURT = {line: '#F7F4EC', logo: {center: 3.0, apron: 1.5}, word: 'E2A BASKETBALL', wordColor: GOLD, identity: {inlay: GOLD, motto: 0.2, stain: 0.13}} satisfies Partial<CourtCfg>;
/** iSPORTCOACH (client prototype): orange attack, light petrol defence (petrol itself vanishes on dark paint), white ball, white free space */
const ISC_PAL = {...PALETTE, attack: '#FF7A1A', defence: '#4FC3E8', space: '#FFFFFF', pass: '#FFFFFF'};
const ISC_COURT = {line: '#FFFFFF', logo: {center: 3.0, apron: 1.5}, word: 'iSPORTCOACH', wordColor: '#FE6A00', identity: {inlay: '#FE6A00', motto: 0.16, stain: 0.1, text: 'ENTIENDE EL JUEGO'}} satisfies Partial<CourtCfg>;
export const STYLES = {
  /** V2.1 · Cinematic Social: hooks, close shots, finishes. The warmth and the depth of Signature V2 with faces that can be read, skin that is not orange, a hall that goes on behind the
   *  play and a varnish that never outshines the shoes */
  socialV21: {name: 'E2A Cinematic Social V2.1', dof: {aperture: 0.10, range: 6}, arena: 'gameHall', light: 'socialV21', grade: 'socialV21', kits: {O: 'navy', X: 'white'}, palette: PALETTE, stands: 0.0068,
    court: {...E2A_COURT, wood: 'courtMaple', key: '#0C3D6D', apron: DEEP, circle: '#0C3D6D', surround: '#16233F', halo: 0.6, boards: {width: 0.95, hue: 0.5}, varnish: {lobe: 0.095, sheen: 0.55, mirror: 1, cap: 0.3, fade: 0.8, paint: 0.5}, proj: {gain: 1.7, under: 0.7}}},
  /** Coaching Lab V004, world A: socialV21 with a full, living house and harder light on the floor */
  matchNight: {name: 'E2A Match Night', dof: {aperture: 0.035, range: 9}, arena: 'matchNight', light: 'matchNight', grade: 'socialV21', kits: {O: 'navy', X: 'white'}, palette: PALETTE, stands: 0.0068,
    court: {...E2A_COURT, wood: 'courtMaple', key: '#0C3D6D', apron: DEEP, circle: '#0C3D6D', surround: '#16233F', halo: 0.6, boards: {width: 0.95, hue: 0.5}, varnish: {lobe: 0.095, sheen: 0.55, mirror: 1, cap: 0.3, fade: 0.8, paint: 0.5}, proj: {gain: 1.7, under: 0.7}}},
  /** V2.1 · Tactical Professional: elevated camera, everybody visible, matt boards, the hall dim but there */
  tacticalV21: {name: 'E2A Tactical Professional V2.1', arena: 'teachingHall', light: 'tacticalV21', grade: 'tacticalV21', kits: {O: 'navy', X: 'white'}, palette: {...PALETTE, attack: '#F5B93A'}, stands: 0.0092,
    court: {...E2A_COURT, wood: 'courtMatt', line: '#FFFFFF', key: '#1B466F', apron: '#17406A', circle: '#1B466F', surround: '#24365A', halo: 0.5, boards: {width: 0.95, hue: 0.35}, identity: {inlay: GOLD, motto: 0.1, stain: 0.09}, varnish: {lobe: 0.2, sheen: 0.25, mirror: 0.6, cap: 0.25, fade: 0.6, paint: 0.4}, proj: {gain: 1.5, under: 0.8}}},
  /** FINAL A, daily identity: warm maple, navy paint, gold light, medium contrast, full house */
  signatureV2: {name: 'E2A Signature V2', dof: {aperture: 0.10, range: 6}, arena: 'homeCourt', light: 'signatureV2', grade: 'signatureV2', kits: {O: 'navy', X: 'white'}, palette: PALETTE,
    court: {...E2A_COURT, wood: 'clearMaple', key: '#0C3D6D', apron: DEEP, circle: '#0C3D6D', surround: '#0A1226', halo: 0.6, varnish: {lobe: 0.075, sheen: 1, mirror: 1}, proj: {gain: 1.7, under: 0.7}}},
  /** FINAL B, film: dark house, one strong key, haze, deep gloss, warm lights against cool shadows */
  cinematic3d: {name: 'E2A Cinematic 3D', dof: {aperture: 0.15, range: 3.5}, arena: 'nightHouse', light: 'cinematic3d', grade: 'cinematic3d', kits: {O: 'whiteGold', X: 'cobalt'}, palette: {...PALETTE, space: '#FFE9BF'},
    court: {...E2A_COURT, wood: 'smokedOak', line: '#F1E8D4', key: '#0B3358', apron: '#07243F', circle: '#0B3358', surround: '#05080F', halo: 0.5, varnish: {lobe: 0.055, sheen: 1.5, mirror: 1.15}, proj: {gain: 1.6, under: 0.75}}},
  /** FINAL C, teaching: calm room, matt floor, even light, everything serves lines, players and graphics */
  tacticalPro: {name: 'E2A Tactical Pro', arena: 'drawingRoom', light: 'tacticalPro', grade: 'tacticalPro', kits: {O: 'navy', X: 'white'}, palette: {...PALETTE, attack: '#F5B93A'},
    court: {...E2A_COURT, wood: 'mattMaple', line: '#FFFFFF', key: '#1B466F', apron: '#113150', circle: '#1B466F', surround: '#0C1424', halo: 0.5, identity: {inlay: GOLD, motto: 0.1, stain: 0.09}, varnish: {lobe: 0.2, sheen: 0.35, mirror: 0.6}, proj: {gain: 1.5, under: 0.8}}},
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
  hybridBroadcast: {name: 'Hybrid Broadcast', dof: {aperture: 0.05, range: 8}, stands: 0.009, arena: 'proArena', light: 'arenaBroadcast', grade: 'broadcast', kits: {O: 'navy', X: 'white'}, palette: {...PALETTE, attack: '#FFC53D', defence: '#7FD0FF'},
    court: {wood: 'honeyMaple', line: '#FFFFFF', key: '#0B3F6C', apron: '#0B3F6C', circle: '#0B3F6C', surround: '#111A2E', logo: {center: 2.9}, word: 'E2A BASKETBALL', wordColor: '#FFFFFF', proj: {gain: 1.6, under: 0.75}}},
  /** G, original: glass floor with light in the lines, the court as an instrument */
  nightGlass: {name: 'Night Glass', arena: {kind: 'minimal', bg: '#0A1838', bgTop: '#03060F'}, light: 'eliteCool', grade: 'darkElite', kits: {O: 'gold', X: 'ice'}, palette: {...PALETTE, attack: '#FFC94D', defence: '#9FD4FF'},
    court: {wood: 'navyGlass', line: '#BFD9FF', key: '#123A66', apron: '#0B2746', circle: '#123A66', surround: '#050A18', logo: {center: 2.9}, reflect: 1.2, lineGlow: 0.9, grid: 0.10, proj: {gain: 1.9, under: 0.5}}},
  /** H, original: late sun through a training hall, oak and warm shadows */
  goldenHour: {name: 'Golden Hour', dof: {aperture: 0.12, range: 5}, arena: 'corporate', light: 'goldenHour', grade: 'heritage', kits: {O: 'whiteGold', X: 'navy'}, palette: {...PALETTE, attack: '#FFD27A', defence: '#CFE3FF'},
    court: {wood: 'naturalOak', line: '#FBF3E2', key: '#1D4A82', apron: '#173C6C', circle: '#1D4A82', surround: '#141B2C', logo: {center: 2.9}, word: 'E2A BASKETBALL', wordColor: GOLD, proj: {gain: 1.6, under: 0.75}}},
  /** V3 · LIGHTING A, Professional Broadcast: the house of Cinematic Social with the televised light (house lamps on, even from both sides), natural colours, satin floor */
  broadcastV3: {name: 'E2A Professional Broadcast V3', dof: {aperture: 0.05, range: 8}, arena: 'gameHall', light: 'broadcastV3', grade: 'broadcastV3', kits: {O: 'navy', X: 'white'}, palette: PALETTE, stands: 0.0068,
    court: {...E2A_COURT, wood: 'courtMaple', key: '#0C3D6D', apron: DEEP, circle: '#0C3D6D', surround: '#16233F', halo: 0.4, boards: {width: 0.95, hue: 0.45}, varnish: {lobe: 0.12, sheen: 0.45, mirror: 0.8, cap: 0.28, fade: 0.7, paint: 0.45}, proj: {gain: 1.6, under: 0.75}}},
  /** V3 · LIGHTING D, Hyperreal Arena: two banks of house lamps, no rims, no lens card; natural maple, satin varnish, AgX tone curve */
  hyperrealV3: {name: 'E2A Hyperreal Arena V3', dof: {aperture: 0.08, range: 6}, arena: 'gameHall', light: 'hyperrealV3', grade: 'hyperrealV3', kits: {O: 'navy', X: 'white'}, palette: PALETTE, stands: 0.0068,
    court: {...E2A_COURT, wood: 'courtMaple', key: '#0C3D6D', apron: DEEP, circle: '#0C3D6D', surround: '#16233F', halo: 0, boards: {width: 0.95, hue: 0.5}, varnish: {lobe: 0.1, sheen: 0.6, mirror: 0.9, cap: 0.3, fade: 0.8, paint: 0.5}, proj: {gain: 1.7, under: 0.7}}},
  /** V3 · LIGHTING F, Hybrid (the choice): Cinematic Social's court, house and warm identity, an even floor and the overlay palette of Tactical Professional */
  hybridV3: {name: 'E2A Hybrid V3', dof: {aperture: 0.08, range: 7}, arena: 'gameHall', light: 'hybridV3', grade: 'hybridV3', kits: {O: 'navy', X: 'white'}, palette: {...PALETTE, attack: '#F5B93A'}, stands: 0.0075,
    court: {...E2A_COURT, wood: 'courtMaple', key: '#154571', apron: DEEP, circle: '#154571', surround: '#16233F', halo: 0.5, boards: {width: 0.95, hue: 0.45}, varnish: {lobe: 0.11, sheen: 0.5, mirror: 0.9, cap: 0.28, fade: 0.75, paint: 0.48}, proj: {gain: 1.65, under: 0.72}}},
  /** V3 round 2 · Tactical V3 (opt-in, for wide teaching views with a white attack): tacticalV21 with light `tacticalV3` (players lit a step more than the floor), the warm courtMaple boards and
   *  the paint one step lighter (#285A88) so that navy defenders in the zone keep a silhouette. Reel wide views: phone (45 %) contrast of the weaker team +2.5..+4.3 dE (EXPERIMENT_LOG_V3_LIGHT L3-20) */
  tacticalV3: {name: 'E2A Tactical V3', arena: 'teachingHall', light: 'tacticalV3', grade: 'tacticalV21', kits: {O: 'navy', X: 'white'}, palette: {...PALETTE, attack: '#F5B93A'}, stands: 0.0092,
    court: {...E2A_COURT, wood: 'courtMaple', line: '#FFFFFF', key: '#285A88', apron: '#17406A', circle: '#285A88', surround: '#24365A', halo: 0.5, boards: {width: 0.95, hue: 0.35}, identity: {inlay: GOLD, motto: 0.1, stain: 0.09}, varnish: {lobe: 0.2, sheen: 0.25, mirror: 0.6, cap: 0.25, fade: 0.6, paint: 0.4}, proj: {gain: 1.5, under: 0.8}}},
  /** Coaching Lab, world B (V003, 27 Dec 2026): the practice court of the training facility. Bare maple from wall to wall with navy lines, one small logo, even daylight; graphics are painted on the
   *  floor (ink), because light has no contrast on pale boards */
  trainingLab: {name: 'E2A Training Lab', dof: {aperture: 0.05, range: 8}, arena: 'trainingHall', light: 'trainingHall', grade: 'trainingHall', kits: {O: 'practice', X: 'practiceBib'},
    palette: {...PALETTE, attack: '#0F3F86', defence: '#D98A00', space: '#0F3F86', pass: '#0B1C3D'},
    court: {wood: {light: '#D8C2A0', dark: '#B99C74', tone: 0.62, grain: 0.42, gap: 0.42, rough: 0.5, reflect: 0.85}, line: '#14284F', key: '', apron: '', circle: '#14284F', surround: '#C9A97C', apronW: 5.4, logo: {center: 2.2}, halo: 0,
      boards: {width: 0.95, hue: 0.4}, varnish: {lobe: 0.13, sheen: 0.35, mirror: 0.8, cap: 0.24, fade: 1.2, paint: 0.6}, proj: {gain: 0.8, under: 0.8, ink: 0.85}}},
  /** iSPORTCOACH prototype (28 Dec 2026, private): the client's own house. Maple with deep-petrol paint, white lines, orange inlay and word, the client's logo in the centre circle;
   *  no E2A gold or words anywhere. Use with spec.brand = 'isportcoach' (brandTheme.ts): LED, boards, banners, cube, benches and fans follow it */
  iscMatch: {name: 'iSportCoach Match Night', dof: {aperture: 0.035, range: 9}, arena: 'iscNight', light: {...LIGHTS.matchNight, env: {...LIGHTS.matchNight.env, ribbon: '#FE6A00'}}, grade: 'socialV21', kits: {O: 'iscOrange', X: 'iscPetrol'}, palette: ISC_PAL, stands: 0.0068,
    court: {...ISC_COURT, wood: 'courtMaple', key: '#0A4D69', apron: '#03465F', circle: '#0A4D69', surround: '#0A1A24', halo: 0.6, boards: {width: 0.95, hue: 0.5}, varnish: {lobe: 0.095, sheen: 0.55, mirror: 1, cap: 0.3, fade: 0.8, paint: 0.5}, proj: {gain: 1.7, under: 0.7}}},
  iscSocial: {name: 'iSportCoach Cinematic', dof: {aperture: 0.10, range: 6}, arena: 'iscNight', light: 'socialV21', grade: 'socialV21', kits: {O: 'iscOrange', X: 'iscPetrol'}, palette: ISC_PAL, stands: 0.0068,
    court: {...ISC_COURT, wood: 'courtMaple', key: '#0A4D69', apron: '#03465F', circle: '#0A4D69', surround: '#0A1A24', halo: 0.6, boards: {width: 0.95, hue: 0.5}, varnish: {lobe: 0.095, sheen: 0.55, mirror: 1, cap: 0.3, fade: 0.8, paint: 0.5}, proj: {gain: 1.7, under: 0.7}}},
  iscTactical: {name: 'iSportCoach Tactical', arena: 'iscTeach', light: 'tacticalV3', grade: 'tacticalV21', kits: {O: 'iscOrange', X: 'iscPetrol'}, palette: ISC_PAL, stands: 0.0092,
    court: {...ISC_COURT, wood: 'courtMaple', line: '#FFFFFF', key: '#156582', apron: '#0A4D69', circle: '#156582', surround: '#12303C', halo: 0.5, boards: {width: 0.95, hue: 0.35}, identity: {inlay: '#FE6A00', motto: 0.1, stain: 0.09}, varnish: {lobe: 0.2, sheen: 0.25, mirror: 0.6, cap: 0.25, fade: 0.6, paint: 0.4}, proj: {gain: 1.5, under: 0.8}}},
  /** iSPORTCOACH training zone (world B): the client's performance centre. Pale maple, petrol lines, orange accents; graphics painted (ink) */
  iscTraining: {name: 'iSportCoach Training Zone', dof: {aperture: 0.05, range: 8}, arena: {kind: 'training', bg: '#BDBFC0', bgTop: '#C3C5C6', basket2: true, hoop: 'pro', training: {gold: '#FE6A00', pads: '#03465F', ink: '#03465F', ink2: '#E25E00', sign: ['iSPORTCOACH', 'ZONA DE TECNIFICACIÓN'], motto: 'RECIBE · ORIENTA · DECIDE', moto2: 'ENTIENDE EL JUEGO  ·  MEJORA TU JUEGO'}},
    light: 'trainingHall', grade: 'trainingHall', kits: {O: 'iscOrange', X: 'iscPetrol'}, palette: {...ISC_PAL, attack: '#E25E00', defence: '#00688F', space: '#00688F', pass: '#03465F', ink: '#03465F'},
    court: {wood: {light: '#D8C2A0', dark: '#B99C74', tone: 0.62, grain: 0.42, gap: 0.42, rough: 0.5, reflect: 0.85}, line: '#03465F', key: '', apron: '', circle: '#03465F', surround: '#C9A97C', apronW: 5.4, logo: {center: 2.2}, halo: 0,
      boards: {width: 0.95, hue: 0.4}, varnish: {lobe: 0.13, sheen: 0.35, mirror: 0.8, cap: 0.24, fade: 1.2, paint: 0.6}, proj: {gain: 0.8, under: 0.8, ink: 0.85}}},
} satisfies Record<string, Style>;
export type StyleName = keyof typeof STYLES;
/** the owner's six lighting proposals (V3, section 23) as style names. B, C and E are V2/V2.1 styles that already were that proposal; A, D and F are new in V3 */
export const LIGHTING: Record<'A' | 'B' | 'C' | 'D' | 'E' | 'F', StyleName> = {A: 'broadcastV3', B: 'cinematic3d', C: 'socialV21', D: 'hyperrealV3', E: 'tacticalV21', F: 'hybridV3'};

const isObj = (x: unknown): x is Record<string, unknown> => !!x && typeof x === 'object' && !Array.isArray(x);
export const merge = <T,>(a: T, b: unknown): T => {
  if (!isObj(b) || !isObj(a)) return (b === undefined ? a : b) as T;
  const o: Record<string, unknown> = {...a};
  for (const [k, v] of Object.entries(b)) o[k] = merge((a as Record<string, unknown>)[k], v);
  return o as T;
};
/** override that changes a few numbers of a NAMED preset ({"light": {"front": 0.3}}, {"arena": {"side": 25}}): the name is opened first. An override that is a preset of its own
 *  (an arena with `kind`, a light with `lights`, a grade with `tone`) replaces the named one, as before */
const OPEN = [['arena', ARENAS, 'kind'], ['light', LIGHTS, 'lights'], ['grade', GRADES, 'tone']] as const;
export const styleOf = (s: StyleName | Style, over?: unknown): Style => {
  const b = {...((typeof s === 'string' ? STYLES[s] : s) as Style)} as unknown as Record<string, unknown>;
  if (isObj(over)) for (const [k, table, whole] of OPEN) { const o = over[k], n = b[k]; if (isObj(o) && !(whole in o) && typeof n === 'string') b[k] = (table as Record<string, unknown>)[n]; }
  return merge(b, over) as unknown as Style;
};
