// E2A Lab P10 Brand Engine v2: everything a 2D brand layer needs, derived from ONE BrandConfig (no per-brand code).
import type {BrandConfig} from '../brandkit';
import {contrast} from '../brandkit';
import {identityColour, isLight, mix} from '../brandDerive';
import {brandType} from './fonts';
import type {BrandType} from './fonts';

export type BrandLook = {
  b: BrandConfig; crest: string; type: BrandType;
  bg: string; bgDeep: string; ink: string; accent: string; identity: string; onIdentity: string; light: boolean;
  intro: NonNullable<NonNullable<BrandConfig['v2']>['intro']>; outro: NonNullable<NonNullable<BrandConfig['v2']>['outro']>;
  scoreboard: NonNullable<NonNullable<BrandConfig['v2']>['scoreboard']>; conceptLabel: string | null; tagline: string; cta: string; rival: string;
};

const KIND_WORD = {club: 'club', academy: 'academy', federation: 'federation', brand: 'brand', league: 'league', school: 'school'} as const;

export const brandLook = (b: BrandConfig, crest: string): BrandLook => {
  const light = isLight(b.primary);
  const identity = identityColour(b);
  // text colour that sits ON the identity colour (scoreboard tiles, chips)
  const onIdentity = contrast('#FFFFFF', identity) >= contrast('#15171A', identity) ? '#FFFFFF' : '#15171A';
  return {
    b, crest, type: brandType(b), light,
    bg: b.primary, bgDeep: light ? mix(b.primary, '#000000', 0.06) : mix(b.primary, '#000000', 0.55),
    ink: b.ink, accent: b.secondary, identity, onIdentity,
    intro: b.v2?.intro ?? 'arena', outro: b.v2?.outro ?? b.v2?.intro ?? 'arena', scoreboard: b.v2?.scoreboard ?? 'block',
    conceptLabel: b.is_demo ? `Concept identity · not a real ${KIND_WORD[b.v2?.kind ?? 'club']}` : null,
    tagline: b.v2?.tagline ?? '', cta: b.v2?.cta ?? '', rival: (b.v2?.rival ?? 'GST').slice(0, 3).toUpperCase(),
  };
};

export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
export const easeOut = (v: number) => 1 - Math.pow(1 - clamp01(v), 3);
