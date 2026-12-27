// MDS DEMO E — club skins. The ONLY thing that changes between versions is this object: palette, club name, crest,
// fictional flag. Fonts, spacing, timing, components and audio are identical (that is the point of the demo).
// Fictional clubs are invented for the demo (no real club identity); their crests are simple SVG monograms (Crest.tsx).
import {C, E2A_PALETTE, Palette} from '../../core/tokens';
import {LOGO} from '../../../brand';

export type CrestShape = 'shield' | 'roundel' | 'logo';
export type ClubSkin = {
  id: string;
  /** full club name (TeamIntro subtitle, CTA) */
  club: string;
  /** short display name (cards) */
  name: string;
  /** monogram letters for the crest / team marks */
  short: string;
  palette: Palette;
  /** wipe / team colour used by TeamIntro and team marks (textOn() picks the readable ink) */
  teamColor: string;
  crest: CrestShape;
  /** authorised crest image (E2A own logo only) */
  crestImage?: string;
  /** fictional club: shows the CONCEPT — FICTIONAL CLUB disclaimer */
  fictional: boolean;
  /** league line on the team intro (fictional) */
  league: string;
};

export const SKIN_E2A: ClubSkin = {
  id: 'e2a', club: 'E2A Sports Academy', name: 'E2A Academy', short: 'E2A', palette: E2A_PALETTE, teamColor: C.navyLift,
  crest: 'logo', crestImage: LOGO, fictional: false, league: 'Academy team · Sample season',
};

export const SKIN_HARBOUR: ClubSkin = {
  id: 'harbour', club: 'Harbour City Basketball', name: 'Harbour City', short: 'HC',
  // teal / white; accent = light mint so highlighted rows stay distinct from white text (white on #0E4F55 = 9.0:1)
  palette: {bg: '#0E4F55', surface: '#14666D', accent: '#9BE7DC', accentDeep: '#4FB8AA', text: '#FFFFFF', textSoft: 'rgba(255,255,255,0.76)', line: 'rgba(255,255,255,0.18)'},
  teamColor: '#FFFFFF', crest: 'shield', fictional: true, league: 'Fictional club · Example league',
};

export const SKIN_REDGUM: ClubSkin = {
  id: 'redgum', club: 'Redgum Valley Basketball Club', name: 'Redgum Valley', short: 'RV',
  // burgundy / sand (white on #4A1621 = 13.6:1, sand accent on burgundy = 7.9:1)
  palette: {bg: '#4A1621', surface: '#62222F', accent: '#E6C48E', accentDeep: '#B98F55', text: '#FFFFFF', textSoft: 'rgba(255,255,255,0.74)', line: 'rgba(255,255,255,0.17)'},
  teamColor: '#E6C48E', crest: 'roundel', fictional: true, league: 'Fictional club · Example league',
};

export const SKINS = {e2a: SKIN_E2A, harbour: SKIN_HARBOUR, redgum: SKIN_REDGUM} as const;
export type SkinId = keyof typeof SKINS;
