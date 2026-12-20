// E2A INNOVATION LAB - pure brand derivation (moved out of whitelabel3d.tsx on 2026-12-20, Lab P10, so node scripts and
// QC can run it without JSX/three). Logic unchanged; the only addition is the opt-in v2 floor stain (absent = 'maple').
import type {Kit} from '../t3d/Athlete.tsx';
import type {BrandTheme} from '../t3d/brandTheme.ts';
import type {BrandConfig} from './brandkit.ts';
import {contrast} from './brandkit.ts';

export const hex = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
export const toHex = (c: number[]) => '#' + c.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('').toUpperCase();
export const mix = (a: string, b: string, k: number) => toHex(hex(a).map((v, i) => v + (hex(b)[i] - v) * k));
export const lum = (h: string) => contrast(h, '#000000');            // 1 (black) .. 21 (white)
export const isLight = (h: string) => lum(h) > 9;
const rgb = (h: string) => hex(h).join(',');

/** the identity colour that goes on the jersey: the primary, unless it is a near-white background colour */
export const identityColour = (b: BrandConfig) => (isLight(b.primary) ? b.secondary : b.primary);
/** the accent drawn on top of the identity colour (trim, rings, telestration) */
export const accentColour = (b: BrandConfig) => (isLight(b.primary) ? b.primary : b.secondary);

export type DerivedBrand3D = {id: string; kits: Record<'O' | 'X', Kit & {full?: string; numOutline?: string}>; theme: BrandTheme;
  courtLook: Record<string, unknown>; qc: {check: string; value: number; min: number; pass: boolean}[]};

export const deriveBrand3D = (b: BrandConfig, crest: string): DerivedBrand3D => {
  const id = 'lab_' + b.client_id.toLowerCase();
  const jersey = identityColour(b);
  const accent = accentColour(b);
  const darkJersey = !isLight(jersey);
  // number colour: the most readable of ink / accent / white / near-black over the jersey
  const num = [b.ink, accent, '#F4F1EA', '#15171A'].sort((p, q) => contrast(q, jersey) - contrast(p, jersey))[0];
  const home: Kit & {full?: string; numOutline?: string} = {jersey, trim: accent, number: num, numOutline: darkJersey ? accent : '#15171A',
    shorts: jersey, shoe: darkJersey ? '#F2F2F0' : '#15171A', sole: darkJersey ? '#1A1A1A' : '#F2F2F2', sock: darkJersey ? jersey : '#F4F4F4', full: '1'};
  // rival: neutral kit of the opposite lightness, never the client's colours, never red (reserved for defensive errors)
  const rival: Kit & {full?: string; numOutline?: string} = darkJersey
    ? {jersey: '#ECEAE4', trim: '#4A4F58', number: '#2B2F36', numOutline: '#B9BDC4', shorts: '#ECEAE4', shoe: '#2B2F36', sole: '#F2F2F2', sock: '#ECEAE4', full: '1'}
    : {jersey: '#2E323A', trim: '#9AA0A8', number: '#ECEAE4', numOutline: '#15171A', shorts: '#2E323A', shoe: '#F2F2F0', sole: '#1A1A1A', sock: '#2E323A', full: '1'};
  const deep = darkJersey ? mix(jersey, '#000000', 0.45) : mix(jersey, '#000000', 0.7);
  const gold = accent;
  const theme: BrandTheme = {
    name: id, navy: darkJersey ? jersey : deep, navyRgb: rgb(darkJersey ? jersey : deep), gold, goldRgb: rgb(gold), amber: mix(gold, '#FFFFFF', 0.25), amberRgb: rgb(mix(gold, '#FFFFFF', 0.25)),
    gold3: mix(gold, '#FFFFFF', 0.12), telGold: mix(gold, '#FFFFFF', 0.25), telGoldSoft: mix(gold, '#FFFFFF', 0.6),
    logo: crest, courtLogo: crest, courtLogoAlpha: 0.85,
    pro: {NAVY: darkJersey ? jersey : deep, NAVY_DEEP: deep, GOLD: gold, GOLD_LIGHT: mix(gold, '#FFFFFF', 0.3), GOLD_DEEP: mix(gold, '#000000', 0.25)},
    standA: mix(deep, '#000000', 0.3), standB: mix(deep, '#000000', 0.15), bg: mix(deep, '#000000', 0.55),
  };
  const [r, g, bl] = hex(jersey);
  const courtLook = {word: '', matte: 1, logoFlip: true, logoY: 10.6, logoW: 3.0, paint: `rgba(${r},${g},${bl},0.94)`,
    floor: b.v2?.floor ?? 'maple', ink: darkJersey ? 'rgba(243,238,228,0.95)' : 'rgba(21,23,26,0.92)'};
  const qc = [
    {check: 'number_on_jersey', value: contrast(home.number, home.jersey), min: 3},
    {check: 'home_vs_rival_jersey', value: contrast(home.jersey, rival.jersey), min: 3},
    {check: 'accent_on_theme_navy', value: contrast(theme.gold, theme.navy), min: 2},
    {check: 'ink_on_primary', value: contrast(b.ink, b.primary), min: 4.5},
  ].map((q) => ({...q, value: Math.round(q.value * 100) / 100, pass: q.value >= q.min}));
  return {id, kits: {O: home, X: rival}, theme, courtLook, qc};
};

