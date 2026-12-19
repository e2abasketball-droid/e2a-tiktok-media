// E2A INNOVATION LAB (2026-12-19) - project D02: white-label 3D from ONE brand config.
// A client = one BrandConfig (src/lab/brandkit.ts shape, passed as props). From it we DERIVE, with no per-client code:
//   - the 3D kits (home = client identity, rival = neutral kit with guaranteed contrast)
//   - the engine brand theme (overlay/telestration accent, stands, background, centre-court logo)
//   - the court look (key paint in the identity colour, parquet stain, apron ink)
// and register them in the engine's existing opt-in registries (KITS_BRAND / THEMES, both keyed by name), so every
// Tactical3D episode can be re-skinned with `brand` + `kitSet` = the config's id. Engine defaults stay untouched:
// without a registered brand nothing changes. Demo identities are invented and always labelled "concept".
import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '../theme';
import {KITS_BRAND} from '../t3d/Athlete';
import type {Kit} from '../t3d/Athlete';
import {THEMES} from '../t3d/brandTheme';
import type {BrandTheme} from '../t3d/brandTheme';
import {Tactical3D} from '../t3d/Tactical3D';
import type {Episode3} from '../t3d/Tactical3D';
import type {BrandConfig} from './brandkit';
import {contrast} from './brandkit';

const hex = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const toHex = (c: number[]) => '#' + c.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('').toUpperCase();
const mix = (a: string, b: string, k: number) => toHex(hex(a).map((v, i) => v + (hex(b)[i] - v) * k));
const lum = (h: string) => contrast(h, '#000000');            // 1 (black) .. 21 (white)
const isLight = (h: string) => lum(h) > 9;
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
    floor: 'maple', ink: darkJersey ? 'rgba(243,238,228,0.95)' : 'rgba(21,23,26,0.92)'};
  const qc = [
    {check: 'number_on_jersey', value: contrast(home.number, home.jersey), min: 3},
    {check: 'home_vs_rival_jersey', value: contrast(home.jersey, rival.jersey), min: 3},
    {check: 'accent_on_theme_navy', value: contrast(theme.gold, theme.navy), min: 2},
    {check: 'ink_on_primary', value: contrast(b.ink, b.primary), min: 4.5},
  ].map((q) => ({...q, value: Math.round(q.value * 100) / 100, pass: q.value >= q.min}));
  return {id, kits: {O: home, X: rival}, theme, courtLook, qc};
};

/** registers the derived kits + theme in the engine registries (idempotent) and returns the re-skinned episode */
export const brandEpisode = (ep: Episode3, b: BrandConfig, crest: string): {episode: Episode3; derived: DerivedBrand3D} => {
  const d = deriveBrand3D(b, crest);
  KITS_BRAND[d.id] = d.kits;
  THEMES[d.id] = d.theme;
  const plays = Object.fromEntries(Object.entries((ep as {plays: Record<string, Record<string, unknown>>}).plays).map(([k, p]) =>
    [k, {...p, kitSet: d.id, courtLook: {...(p.courtLook as object | undefined), ...d.courtLook}}]));
  return {episode: {...ep, brand: d.id, courtLogoSrc: crest, plays} as unknown as Episode3, derived: d};
};

export type LabBrand3DProps = {episode: Episode3; brand: BrandConfig; crest: string; title: string; kicker: string};

/** Branded 3D explainer: the Tactical3D render re-skinned from the brand config + a light identity layer. */
export const LabBrand3D: React.FC<LabBrand3DProps> = ({episode, brand, crest, title, kicker}) => {
  const frame = useCurrentFrame(); const {fps} = useVideoConfig(); const sec = frame / fps;
  const {episode: ep, derived} = React.useMemo(() => brandEpisode(episode, brand, crest), [episode, brand, crest]);
  const accent = accentColour(brand); const ink = '#FFFFFF';
  const inO = interpolate(sec, [0.2, 0.7], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const titleO = interpolate(sec, [0.3, 0.8, 3.4, 3.9], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: derived.theme.bg}}>
      <Tactical3D episode={ep} />
      {/* top identity bar: crest + club name (concept label for demos) */}
      <div style={{position: 'absolute', top: 120, left: 64, right: 64, display: 'flex', alignItems: 'center', gap: 22, opacity: inO}}>
        <Img src={staticFile(crest)} style={{width: 96, height: 96}} />
        <div style={{fontFamily: 'Inter, Arial, sans-serif', fontWeight: 700, fontSize: 34, color: ink, textShadow: '0 2px 12px rgba(0,0,0,0.55)'}}>
          {brand.name}{brand.is_demo ? ' (concept)' : ''}
        </div>
      </div>
      <div style={{position: 'absolute', top: 260, left: 64, right: 64, opacity: titleO}}>
        <div style={{fontFamily: 'Inter, Arial, sans-serif', fontWeight: 800, fontSize: 30, letterSpacing: 4, color: accent, textShadow: '0 2px 10px rgba(0,0,0,0.6)'}}>{kicker.toUpperCase()}</div>
        <div style={{fontFamily: 'Anton, Impact, sans-serif', fontSize: 96, lineHeight: 1.02, color: ink, textTransform: 'uppercase', textShadow: '0 4px 18px rgba(0,0,0,0.6)'}}>{title}</div>
      </div>
      {brand.producer_credit && (
        <div style={{position: 'absolute', bottom: 70, left: 0, right: 0, textAlign: 'center', fontFamily: 'Inter, Arial, sans-serif', fontWeight: 500, fontSize: 24, color: 'rgba(255,255,255,0.78)', textShadow: '0 2px 8px rgba(0,0,0,0.7)'}}>
          {brand.is_demo ? 'Concept demo, not a real club · ' : ''}Produced by E2A Studio
        </div>
      )}
    </AbsoluteFill>
  );
};
