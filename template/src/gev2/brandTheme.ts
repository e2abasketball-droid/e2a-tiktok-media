// E2A Graphics Engine V3: the brand of a picture (opt-in `brand` of a spec). Everything a house says or shows about whose house it is: the logo (court, backboard,
// banners, cube, hall sign), the words of the LED ribbon and the boards, the two house colours (accent = what was E2A gold, deep = what was E2A navy) and the
// colours the fans wear. Default `e2a` = exactly the values the engine always had, so a spec without `brand` draws the same picture as before.
// A client prototype (iSportCoach, 28 Dec 2026) is one entry here plus its own styles in styles.ts: the engine is not forked.
import {LOGO, LOGO_ASPECT} from '../brand.ts';

export type Brand = {
  /** public/ path of the logo (transparent PNG) and its width / height */
  logo: string; aspect: number;
  /** display face of the house lettering (LED, boards, banners) and its public/ file; none = Anton */
  font?: string; fontFile?: string;
  /** the logo cannot stand on dark paint (part of it is dark): banners, cube and LED panels put it on a light plate */
  logoPlate?: string;
  /** house colours: accent (lines, glows, banner frames) and deep (banner and LED ground) */
  accent: string; deep: string; light: string;
  /** running text of the LED ribbon and of the side boards ('|' separates phrases) */
  ribbon: string; boardsRun: string;
  /** the two still boards behind the basket, the scorer's table front */
  boards: [string, string]; table: string;
  /** banners under the roof, '' = the logo */
  banners: string[];
  /** the cube over the centre circle: line under the logo */
  cube: string;
  /** most frequent shirts of the house, and groups of neighbours who came together */
  fans: string[]; groups: string[][];
  /** the two benches in warm-up tops: [side metre, shirts, trousers]; none = E2A navy and white */
  bench?: [number, string[], string[]][];
  /** text in the paint (identity.motto) */
  motto: string;
};

const E2A: Brand = {
  logo: LOGO, aspect: LOGO_ASPECT, accent: '#C9A24D', deep: '#0B1C3D', light: '#F2E6C4',
  ribbon: 'E2A SPORTS|MORE THAN A GAME|E2A BASKETBALL|MORE THAN A GAME', boardsRun: 'E2A BASKETBALL|MORE THAN A GAME|E2A SPORTS|MORE THAN A GAME',
  boards: ['E2A SPORTS', 'MORE THAN A GAME'], table: 'E2A BASKETBALL', banners: ['E2A|SPORTS', 'MORE|THAN|A GAME', '', 'MORE|THAN|A GAME', 'E2A|SPORTS'], cube: 'MORE THAN A GAME',
  fans: ['#0F2450', '#16305F', '#C9A24D', '#0B1C3D', '#A9842F', '#1B3A78', '#D3D2CE', '#12264F'],
  groups: [['#0F2450', '#0B1C3D', '#16305F', '#12264F'], ['#0F2450', '#1B3A78', '#B9BDC6', '#0B1C3D'], ['#AEB3BD', '#BFC2C8', '#9CA3B0', '#5D6B86'], ['#A9842F', '#8F7130', '#0B1C3D', '#0F2450'], ['#0B1C3D', '#B8923F', '#B9BDC6', '#16305F']],
  motto: 'MORE THAN A GAME',
};

/** iSportCoach (private collaboration prototype, not a commission). Colours measured on the client's logo: orange #FE6A00, petrol #00688F (kit in
 *  /mnt/project-files/ISPORTCOACH_BRAND/BRAND.md). No E2A gold, no E2A words anywhere in the house: E2A only signs the film as the studio. */
const ISPORTCOACH: Brand = {
  logo: 'brand/isportcoach-logo.png', aspect: 643 / 737, logoPlate: '#FFFFFF', font: 'Barlow Condensed', fontFile: 'barlow-condensed-800.ttf', accent: '#FE6A00', deep: '#03465F', light: '#FFFFFF',
  ribbon: 'iSPORTCOACH|ENTIENDE EL JUEGO|iSPORTCOACH|MEJORA TU JUEGO', boardsRun: 'iSPORTCOACH|FORMACIÓN DE ENTRENADORES|iSPORTCOACH|ENTIENDE EL JUEGO',
  boards: ['iSPORTCOACH', 'MEJORA TU JUEGO'], table: 'iSPORTCOACH', banners: ['iSPORT|COACH', 'ENTIENDE|EL|JUEGO', '', 'MEJORA|TU|JUEGO', 'iSPORT|COACH'], cube: 'iSPORTCOACH',
  fans: ['#FE6A00', '#00688F', '#03465F', '#E9EEF1', '#FE6A00', '#0A1A24', '#D3D2CE', '#00688F'],
  groups: [['#FE6A00', '#E85F00', '#FE6A00', '#0A1A24'], ['#00688F', '#03465F', '#E9EEF1', '#00688F'], ['#AEB3BD', '#BFC2C8', '#9CA3B0', '#5D6B86'], ['#FE6A00', '#00688F', '#E9EEF1', '#0A1A24'], ['#03465F', '#FE6A00', '#B9BDC6', '#0A1A24']],
  motto: 'ENTIENDE EL JUEGO',
  bench: [[2.2, ['#E85F00', '#FE6A00'], ['#0A1A24']], [19.2, ['#03465F', '#00688F'], ['#03465F']]],
};


/** iSportCoach V002 (owner brief 29 Dec 2026): the same house with less of the brand on show, so it does not compete with the play. A real crowd in its own clothes
 *  (dark, denim, grey, white; the house colours in a few groups), quieter LED and boards text */
const ISPORTCOACH_V2: Brand = {
  ...ISPORTCOACH,
  ribbon: 'iSPORTCOACH|  ·  |BALONCESTO|  ·  ', boardsRun: 'iSPORTCOACH|  ·  |  ·  ',
  boards: ['iSPORTCOACH', 'ENTIENDE EL JUEGO'],
  fans: ['#1B1F27', '#2E3440', '#3B4A63', '#E9EEF1', '#5A6475', '#FE6A00', '#24384F', '#8C929C', '#0A1A24', '#00688F', '#4B3A2E', '#C9CDD3'],
  groups: [['#1B1F27', '#2E3440', '#3B4A63', '#5A6475'], ['#E9EEF1', '#C9CDD3', '#8C929C', '#2E3440'], ['#FE6A00', '#E85F00', '#1B1F27', '#E9EEF1'], ['#00688F', '#03465F', '#E9EEF1', '#24384F'], ['#4B3A2E', '#6B5848', '#1B1F27', '#3B4A63'], ['#24384F', '#3B4A63', '#8C929C', '#0A1A24']],
};

export const BRANDS = {e2a: E2A, isportcoach: ISPORTCOACH, isportcoachV2: ISPORTCOACH_V2} satisfies Record<string, Brand>;
export type BrandName = keyof typeof BRANDS;

let current: BrandName = 'e2a';
/** the brand of the pictures drawn from now on; true when it changed (textures that carry it must be loaded again) */
export const setBrand = (b?: string): boolean => {
  const n = (b && b in BRANDS ? b : 'e2a') as BrandName;
  if (n === current) return false;
  current = n;
  return true;
};
export const brand = (): Brand => BRANDS[current];
export const brandName = (): BrandName => current;
