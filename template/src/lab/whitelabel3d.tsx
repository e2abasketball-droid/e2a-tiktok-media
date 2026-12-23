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
import {THEMES} from '../t3d/brandTheme';
import {Tactical3D} from '../t3d/Tactical3D';
import type {Episode3} from '../t3d/Tactical3D';
import type {BrandConfig} from './brandkit';
import {accentColour, deriveBrand3D} from './brandDerive';
import {brandType, loadBrandFonts} from './brandv2/fonts';
import type {DerivedBrand3D} from './brandDerive';

export {identityColour, accentColour, deriveBrand3D} from './brandDerive';
export type {DerivedBrand3D} from './brandDerive';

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
  // 2026-12-20 Lab P10 (opt-in): a brand with v2 fonts uses them here; without `brand.v2` the v1 literals are kept
  const v2 = brand.v2 ? (loadBrandFonts(), brandType(brand)) : null;
  const fBody = v2 ? v2.body : 'Inter, Arial, sans-serif'; const fDisp = v2 ? v2.display : 'Anton, Impact, sans-serif';
  const inO = interpolate(sec, [0.2, 0.7], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const titleO = interpolate(sec, [0.3, 0.8, 3.4, 3.9], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: derived.theme.bg}}>
      <Tactical3D episode={ep} />
      {/* top identity bar: crest + club name (concept label for demos) */}
      <div style={{position: 'absolute', top: 120, left: 64, right: 64, display: 'flex', alignItems: 'center', gap: 22, opacity: inO}}>
        <Img src={staticFile(crest)} style={{width: 96, height: 96}} />
        <div style={{fontFamily: fBody, fontWeight: 700, fontSize: 34, color: ink, textShadow: '0 2px 12px rgba(0,0,0,0.55)'}}>
          {brand.name}{brand.is_demo ? ' (concept)' : ''}
        </div>
      </div>
      <div style={{position: 'absolute', top: 260, left: 64, right: 64, opacity: titleO}}>
        <div style={{fontFamily: fBody, fontWeight: 800, fontSize: 30, letterSpacing: 4, color: accent, textShadow: '0 2px 10px rgba(0,0,0,0.6)'}}>{kicker.toUpperCase()}</div>
        <div style={{fontFamily: fDisp, fontWeight: v2 ? v2.displayW : undefined, fontSize: 96, lineHeight: 1.02, color: ink, textTransform: 'uppercase', textShadow: '0 4px 18px rgba(0,0,0,0.6)'}}>{title}</div>
      </div>
      {brand.producer_credit && (
        <div style={{position: 'absolute', bottom: 70, left: 0, right: 0, textAlign: 'center', fontFamily: 'Inter, Arial, sans-serif', fontWeight: 500, fontSize: 24, color: 'rgba(255,255,255,0.78)', textShadow: '0 2px 8px rgba(0,0,0,0.7)'}}>
          {brand.is_demo ? `Concept demo, not a real ${brand.v2?.kind ?? 'club'} · ` : ''}Produced by E2A Studio
        </div>
      )}
    </AbsoluteFill>
  );
};
