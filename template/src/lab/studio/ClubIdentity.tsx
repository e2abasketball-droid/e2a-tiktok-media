// E2A Innovation Lab S2 / studio3 (task 6.1): LabClubIdentity = a full E2A tactical video re-skinned to a club's visual
// language. Props = tools/lab/studio/club_identity.py output (identity + resolved brand + episode). No per-club code.
//   intro card (brandv2 BrandIntro, identity layout) -> transition (shutter | slash | dip | iris | cut)
//   -> Tactical3D play with the identity's EXPLICIT kits (home + guest), court (stain, key paint, apron word, crest) and
//      theme (overlay accent, apron, stands, background) + identity scoreboard + lower third
//   -> transition -> end screen (brandv2 BrandOutro, CTA, takeaways) ; concept disclaimer on every segment for demos.
// Registers its own kitSet / theme ids ('lab_club_<id>') in the engine's opt-in registries; engine defaults untouched.
import React from 'react';
import {AbsoluteFill, Img, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import '../../theme';
import {KITS_BRAND} from '../../t3d/Athlete';
import {THEMES} from '../../t3d/brandTheme';
import {Tactical3D} from '../../t3d/Tactical3D';
import type {Episode3} from '../../t3d/Tactical3D';
import type {BrandConfig} from '../brandkit';
import {deriveBrand3D} from '../brandDerive';
import {BrandIntro} from '../brandv2/BrandIntro';
import {BrandOutro} from '../brandv2/BrandOutro';
import {BrandScoreboard} from '../brandv2/BrandScoreboard';
import type {ScoreState} from '../brandv2/BrandScoreboard';
import {BrandLowerThird} from '../brandv2/BrandLowerThird';
import {brandType, loadBrandFonts} from '../brandv2/fonts';

type KitX = {jersey: string; trim: string; number: string; shorts: string; shoe: string; sole: string; sock: string; full?: string; numOutline?: string; vCollar?: string};
export type ClubIdentity = {
  client_id: string; name: string; is_demo: boolean; layout: string;
  palette: {identity: string; accent: string; overlay_accent: string; ink: string; deep: string; apron: string; error: string};
  kits: {O: KitX; X: KitX};
  court: Record<string, unknown>;
  theme: {navy: string; gold: string; standA: string; standB: string; bg: string; courtLogoAlpha: number};
  transition: {style: 'cut' | 'shutter' | 'slash' | 'dip' | 'iris'; frames: number};
  disclaimer: string | null;
};
export type LabClubIdentityProps = {
  identity: ClubIdentity; episode: Episode3; brand: BrandConfig; crest: string; title: string; kicker: string;
  score?: ScoreState | null; points?: string[]; lower?: {title: string; sub?: string; from?: number; to?: number} | null;
  introFrames?: number; outroFrames?: number;
};

const hexRgb = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)).join(',');

/** registers the identity kits + theme and returns the re-skinned episode (pure apart from the registries) */
export const clubEpisode = (ep: Episode3, b: BrandConfig, crest: string, I: ClubIdentity): Episode3 => {
  const id = 'lab_club_' + I.client_id.toLowerCase();
  const base = deriveBrand3D(b, crest).theme;
  KITS_BRAND[id] = I.kits as unknown as (typeof KITS_BRAND)[string];
  const t = I.theme;
  THEMES[id] = {...base, name: id, navy: t.navy, navyRgb: hexRgb(t.navy), gold: t.gold, goldRgb: hexRgb(t.gold),
    gold3: t.gold, telGold: t.gold, standA: t.standA, standB: t.standB, bg: t.bg, courtLogoAlpha: t.courtLogoAlpha,
    logo: crest, courtLogo: crest, pro: {...base.pro, NAVY: t.navy, GOLD: t.gold}};
  const plays = Object.fromEntries(Object.entries((ep as unknown as {plays: Record<string, Record<string, unknown>>}).plays).map(([k, p]) =>
    [k, {...p, kitSet: id, courtLook: {...(p.courtLook as object | undefined), ...I.court}}]));
  return {...ep, brand: id, courtLogoSrc: crest, plays} as unknown as Episode3;
};

/** MG transition family of the identity, centred on a cut at `at` (frames, local) */
export const IdentityTransition: React.FC<{I: ClubIdentity; crest: string; at: number}> = ({I, crest, at}) => {
  const f = useCurrentFrame(); const n = Math.max(2, I.transition.frames); const h = n / 2;
  const k = interpolate(f, [at - h, at, at + h], [0, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  if (k <= 0 || I.transition.style === 'cut') return null;
  const {identity, accent, deep} = I.palette;
  const st = I.transition.style;
  if (st === 'shutter') {  // two identity panels close on the crest, then open (matchday)
    return (<AbsoluteFill style={{pointerEvents: 'none'}}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 960 * k, background: identity, borderBottom: `10px solid ${accent}`}} />
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 960 * k, background: identity, borderTop: `10px solid ${accent}`}} />
      <Img src={staticFile(crest)} style={{position: 'absolute', left: 390, top: 810, width: 300, height: 300, opacity: k > 0.85 ? (k - 0.85) / 0.15 : 0}} />
    </AbsoluteFill>);
  }
  if (st === 'slash') {  // diagonal accent + identity bands sweep across (campaign)
    const x = interpolate(f, [at - h, at + h], [-1700, 1700], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    return (<AbsoluteFill style={{pointerEvents: 'none', overflow: 'hidden'}}>
      <div style={{position: 'absolute', top: -600, left: x - 300, width: 2200, height: 3200, background: identity, transform: 'skewX(-24deg)'}} />
      <div style={{position: 'absolute', top: -600, left: x - 420, width: 160, height: 3200, background: accent, transform: 'skewX(-24deg)'}} />
    </AbsoluteFill>);
  }
  if (st === 'iris') {  // circular identity mask closing on the crest (academy)
    const r = 1300 * (1 - k);
    return (<AbsoluteFill style={{pointerEvents: 'none', background: `radial-gradient(circle at 540px 960px, transparent ${r}px, ${accent} ${r}px, ${accent} ${r + 14}px, ${identity} ${r + 14}px)`}}>
      {k > 0.9 && <Img src={staticFile(crest)} style={{position: 'absolute', left: 420, top: 840, width: 240, height: 240, opacity: (k - 0.9) / 0.1}} />}
    </AbsoluteFill>);
  }
  // dip: calm institutional dip to the deep colour with a thin accent rule
  return (<AbsoluteFill style={{pointerEvents: 'none', background: deep, opacity: k}}>
    <div style={{position: 'absolute', top: 958, left: 540 - 200 * k, width: 400 * k, height: 4, background: accent}} />
  </AbsoluteFill>);
};

const ClubPlay: React.FC<{p: LabClubIdentityProps}> = ({p}) => {
  const ep = React.useMemo(() => clubEpisode(p.episode, p.brand, p.crest, p.identity), [p.episode, p.brand, p.crest, p.identity]);
  loadBrandFonts();
  const ty = brandType(p.brand);
  return (
    <AbsoluteFill style={{background: p.identity.theme.bg}}>
      <Tactical3D episode={ep} />
      {p.identity.disclaimer && (
        <div style={{position: 'absolute', bottom: 70, left: 0, right: 0, textAlign: 'center', fontFamily: ty.body, fontWeight: 500, fontSize: 24,
          color: 'rgba(255,255,255,0.8)', textShadow: '0 2px 8px rgba(0,0,0,0.7)'}}>{p.identity.disclaimer} · Produced by E2A Studio</div>
      )}
    </AbsoluteFill>
  );
};

export const playFramesOf = (p: LabClubIdentityProps) => Math.ceil((p.episode.words[p.episode.words.length - 1].end + (p.episode.tail ?? 0)) * 30);
export const clubFrames = (p: LabClubIdentityProps) => (p.introFrames ?? 75) + playFramesOf(p) + (p.outroFrames ?? 90);

export const LabClubIdentity: React.FC<LabClubIdentityProps> = (p) => {
  const iF = p.introFrames ?? 75; const oF = p.outroFrames ?? 90; const pF = playFramesOf(p);
  const lower = p.lower === undefined ? {title: p.title, sub: p.kicker, from: 0.4, to: 4.6} : p.lower;
  const eyebrow = p.brand.v2?.eyebrow;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Sequence durationInFrames={iF} name="Intro">
        <BrandIntro brand={p.brand} crest={p.crest} eyebrow={eyebrow} />
      </Sequence>
      <Sequence from={iF} durationInFrames={pF} name="Play">
        <ClubPlay p={p} />
        {p.score !== null && (
          <Sequence from={10} layout="none" name="Scoreboard"><BrandScoreboard brand={p.brand} crest={p.crest} score={p.score ?? undefined} /></Sequence>
        )}
        {lower && (
          <Sequence from={Math.round((lower.from ?? 0.4) * 30)} durationInFrames={Math.max(1, Math.round(((lower.to ?? 4.6) - (lower.from ?? 0.4)) * 30))} layout="none" name="LowerThird">
            <BrandLowerThird brand={p.brand} crest={p.crest} title={lower.title} sub={lower.sub} />
          </Sequence>
        )}
      </Sequence>
      <Sequence from={iF + pF} durationInFrames={oF} name="EndScreen">
        <BrandOutro brand={p.brand} crest={p.crest} points={p.points} />
      </Sequence>
      <IdentityTransition I={p.identity} crest={p.crest} at={iF} />
      <IdentityTransition I={p.identity} crest={p.crest} at={iF + pF} />
    </AbsoluteFill>
  );
};
