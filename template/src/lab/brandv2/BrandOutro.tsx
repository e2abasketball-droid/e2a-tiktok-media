// E2A Lab P10 Brand Engine v2: outro / end card, 4 styles chosen by brand.v2.outro (falls back to the intro style).
// `points` = the 2-3 takeaways of the play (original copy); the CTA comes from brand.v2.cta. No URLs or handles.
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {BrandConfig} from '../brandkit';
import {brandLook, easeOut} from './look';
import type {BrandLook} from './look';
import {loadBrandFonts} from './fonts';
import {ConceptLabel} from './BrandIntro';

export type BrandOutroProps = {brand: BrandConfig; crest: string; points?: string[]};
type P = {L: BrandLook; s: number; points: string[]};

const Arena: React.FC<P> = ({L, s, points}) => {
  const k = easeOut(s / 0.6);
  return (
    <AbsoluteFill style={{background: `linear-gradient(180deg, ${L.bgDeep} 0%, ${L.identity} 55%, ${L.bgDeep} 100%)`}}>
      <div style={{position: 'absolute', top: 260, left: 0, right: 0, textAlign: 'center', opacity: k}}>
        <div style={{fontFamily: L.type.body, fontWeight: 700, fontSize: 30, letterSpacing: 12, color: L.accent}}>THE READ</div>
        {points.map((p, i) => (
          <div key={i} style={{fontFamily: L.type.display, fontWeight: L.type.displayW, fontSize: 84, lineHeight: 1.08, color: '#FFFFFF', textTransform: 'uppercase',
            opacity: easeOut((s - 0.2 - i * 0.18) / 0.4), marginTop: i ? 6 : 24}}>{p}</div>
        ))}
      </div>
      <div style={{position: 'absolute', top: 1060, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
        <Img src={staticFile(L.crest)} style={{width: 300, height: 300, opacity: easeOut((s - 0.6) / 0.5)}} />
      </div>
      <div style={{position: 'absolute', top: 1410, left: 80, right: 80, textAlign: 'center', opacity: easeOut((s - 0.8) / 0.4)}}>
        <div style={{height: 4, width: 160, background: L.accent, margin: '0 auto 28px'}} />
        <div style={{fontFamily: L.type.body, fontWeight: 700, fontSize: 40, letterSpacing: 4, color: '#FFFFFF', textTransform: 'uppercase'}}>{L.cta}</div>
      </div>
      <ConceptLabel L={L} color="#FFFFFF" />
    </AbsoluteFill>
  );
};

const Grid: React.FC<P> = ({L, s, points}) => (
  <AbsoluteFill style={{background: L.bg}}>
    <div style={{position: 'absolute', top: 0, left: 0, right: 0, height: 18, background: L.accent}} />
    <div style={{position: 'absolute', top: 190, left: 90, right: 90}}>
      <div style={{fontFamily: L.type.body, fontWeight: 700, fontSize: 34, letterSpacing: 6, color: L.accent}}>TRAINING NOTES</div>
      <div style={{fontFamily: L.type.display, fontWeight: L.type.displayW, fontSize: 150, lineHeight: 0.92, color: L.ink, textTransform: 'uppercase', marginTop: 10}}>Today you learned</div>
      {points.map((p, i) => {
        const e = easeOut((s - 0.25 - i * 0.2) / 0.4);
        return (
          <div key={i} style={{display: 'flex', alignItems: 'center', gap: 34, marginTop: i ? 34 : 70, opacity: e, transform: `translateX(${(1 - e) * 50}px)`}}>
            <div style={{width: 92, height: 92, borderRadius: 22, background: L.accent, color: L.onIdentity, display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontFamily: L.type.display, fontWeight: L.type.displayW, fontSize: 60}}>{i + 1}</div>
            <div style={{fontFamily: L.type.body, fontWeight: 700, fontSize: 50, color: L.ink, flex: 1}}>{p}</div>
          </div>
        );
      })}
    </div>
    <div style={{position: 'absolute', top: 1420, left: 90, right: 90, display: 'flex', alignItems: 'center', gap: 30, opacity: easeOut((s - 0.9) / 0.4)}}>
      <Img src={staticFile(L.crest)} style={{width: 150, height: 150}} />
      <div style={{fontFamily: L.type.body, fontWeight: 700, fontSize: 40, color: L.ink}}>{L.cta}</div>
    </div>
    <ConceptLabel L={L} color={L.ink} />
  </AbsoluteFill>
);

const Institutional: React.FC<P> = ({L, s, points}) => {
  const k = easeOut(s / 0.7);
  return (
    <AbsoluteFill style={{background: L.bg}}>
      <div style={{position: 'absolute', top: 0, left: 0, right: 0, height: 26, background: L.accent}} />
      <div style={{position: 'absolute', top: 210, left: 110, right: 110, opacity: k}}>
        <div style={{fontFamily: L.type.body, fontWeight: 600, fontSize: 30, letterSpacing: 8, color: L.accent}}>KEY LEARNING POINTS</div>
        <div style={{height: 2, background: L.ink, opacity: 0.25, margin: '28px 0 10px'}} />
        {points.map((p, i) => (
          <div key={i} style={{borderBottom: `2px solid ${L.ink}22`, padding: '34px 0', display: 'flex', gap: 30, opacity: easeOut((s - 0.25 - i * 0.18) / 0.4)}}>
            <div style={{fontFamily: L.type.display, fontWeight: L.type.displayW, fontSize: 48, color: L.accent, width: 70}}>{`${i + 1}.`}</div>
            <div style={{fontFamily: L.type.body, fontWeight: 500, fontSize: 46, lineHeight: 1.25, color: L.ink, flex: 1}}>{p}</div>
          </div>
        ))}
      </div>
      <div style={{position: 'absolute', top: 1250, left: 0, right: 0, textAlign: 'center', opacity: easeOut((s - 0.8) / 0.5)}}>
        <Img src={staticFile(L.crest)} style={{width: 190, height: 190}} />
        <div style={{fontFamily: L.type.display, fontWeight: L.type.displayW, fontSize: 46, color: L.ink, marginTop: 22}}>{L.b.name}</div>
        <div style={{fontFamily: L.type.body, fontWeight: 500, fontSize: 34, color: L.ink, opacity: 0.7, marginTop: 14}}>{L.cta}</div>
      </div>
      <ConceptLabel L={L} color={L.ink} />
    </AbsoluteFill>
  );
};

const Campaign: React.FC<P> = ({L, s}) => {
  const sl = easeOut(s / 0.45); const k = easeOut((s - 0.3) / 0.5);
  return (
    <AbsoluteFill style={{background: L.bg, overflow: 'hidden'}}>
      <div style={{position: 'absolute', top: 1130, left: -100, width: 1400 * sl, height: 26, background: L.accent, transform: 'rotate(-8deg)', transformOrigin: '0 50%'}} />
      <div style={{position: 'absolute', top: 380, left: 80, right: 80, opacity: k}}>
        {(L.tagline || L.b.name).toUpperCase().split(' ').map((w, i) => (
          <div key={i} style={{fontFamily: L.type.display, fontWeight: L.type.displayW, fontSize: 170, lineHeight: 0.95, color: i % 2 ? L.accent : '#FFFFFF', letterSpacing: -2}}>{w}</div>
        ))}
      </div>
      <div style={{position: 'absolute', top: 1300, left: 80, right: 80, display: 'flex', alignItems: 'center', gap: 34, opacity: easeOut((s - 0.6) / 0.4)}}>
        <Img src={staticFile(L.crest)} style={{width: 170, height: 170}} />
        <div>
          <div style={{fontFamily: L.type.display, fontWeight: L.type.displayW, fontSize: 80, color: '#FFFFFF', lineHeight: 1}}>{L.b.name.toUpperCase()}</div>
          <div style={{fontFamily: L.type.body, fontWeight: 600, fontSize: 34, letterSpacing: 4, color: L.accent, marginTop: 12}}>{L.cta.toUpperCase()}</div>
        </div>
      </div>
      <ConceptLabel L={L} color="#FFFFFF" />
    </AbsoluteFill>
  );
};

const STYLES = {arena: Arena, grid: Grid, institutional: Institutional, campaign: Campaign};

export const BrandOutro: React.FC<BrandOutroProps> = ({brand, crest, points}) => {
  loadBrandFonts();
  const frame = useCurrentFrame(); const {fps} = useVideoConfig();
  const L = brandLook(brand, crest);
  const S = STYLES[L.outro];
  return <S L={L} s={frame / fps} points={points ?? ['Five rolls, Four pops', 'Watch the helper', 'Kick it to the open man']} />;
};
