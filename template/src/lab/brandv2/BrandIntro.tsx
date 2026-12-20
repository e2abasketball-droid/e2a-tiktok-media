// E2A Lab P10 Brand Engine v2: intro card, 4 styles chosen by brand.v2.intro. 1080x1920, designed for ~75 frames.
// Every style shows the generated crest (or an authorised logo path), the name in the brand's display font and, for
// demo identities, the concept label. Original copy only; no third-party marks.
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {BrandConfig} from '../brandkit';
import {brandLook, clamp01, easeOut} from './look';
import type {BrandLook} from './look';
import {loadBrandFonts} from './fonts';

export type BrandCardProps = {brand: BrandConfig; crest: string; eyebrow?: string};

export const ConceptLabel: React.FC<{L: BrandLook; color: string; bottom?: number}> = ({L, color, bottom = 64}) =>
  L.conceptLabel ? (
    <div style={{position: 'absolute', bottom, left: 0, right: 0, textAlign: 'center', fontFamily: L.type.body, fontWeight: 500, fontSize: 24,
      letterSpacing: 1, color, opacity: 0.8}}>{L.conceptLabel}{L.b.producer_credit ? ' · Produced by E2A Studio' : ''}</div>
  ) : null;

const words = (name: string) => name.split(' ');

const Arena: React.FC<{L: BrandLook; s: number; eyebrow: string}> = ({L, s, eyebrow}) => {
  const k = easeOut(s / 0.7); const t = easeOut((s - 0.35) / 0.6); const beam = clamp01(s / 1.2);
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 38%, ${L.identity} 0%, ${L.bgDeep} 62%, #050506 100%)`}}>
      {[-1, 1].map((d) => (
        <div key={d} style={{position: 'absolute', top: -200, left: 540 - 160 + d * 260, width: 320, height: 1500, opacity: 0.16 * beam,
          background: `linear-gradient(180deg, ${L.accent}, transparent 85%)`, transform: `rotate(${d * -14}deg)`, transformOrigin: '50% 0%', filter: 'blur(18px)'}} />
      ))}
      <div style={{position: 'absolute', top: 360, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
        <Img src={staticFile(L.crest)} style={{width: 460, height: 460, transform: `scale(${0.82 + 0.18 * k})`, opacity: k, filter: 'drop-shadow(0 18px 40px rgba(0,0,0,0.6))'}} />
      </div>
      <div style={{position: 'absolute', top: 900, left: 60, right: 60, textAlign: 'center', opacity: t, transform: `translateY(${(1 - t) * 40}px)`}}>
        <div style={{fontFamily: L.type.body, fontWeight: 700, fontSize: 30, letterSpacing: 10, color: L.accent}}>{eyebrow.toUpperCase()}</div>
        <div style={{fontFamily: L.type.display, fontWeight: L.type.displayW, fontSize: 150, lineHeight: 0.95, color: '#FFFFFF', textTransform: 'uppercase', marginTop: 18}}>
          {words(L.b.name).slice(0, -2).join(' ') || L.b.name}
        </div>
        <div style={{height: 6, width: 220 * t, background: L.accent, margin: '30px auto 24px'}} />
        <div style={{fontFamily: L.type.body, fontWeight: 600, fontSize: 40, letterSpacing: 6, color: 'rgba(255,255,255,0.86)', textTransform: 'uppercase'}}>
          {words(L.b.name).slice(-2).join(' ')}
        </div>
        {L.tagline && <div style={{fontFamily: L.type.body, fontWeight: 500, fontSize: 34, color: 'rgba(255,255,255,0.7)', marginTop: 60}}>{L.tagline}</div>}
      </div>
      <ConceptLabel L={L} color="#FFFFFF" />
    </AbsoluteFill>
  );
};

const Grid: React.FC<{L: BrandLook; s: number; eyebrow: string}> = ({L, s, eyebrow}) => {
  const k = easeOut(s / 0.6);
  const steps = ['Read', 'Decide', 'Repeat'];
  return (
    <AbsoluteFill style={{background: L.bg}}>
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.5}}>
        {Array.from({length: 13}, (_, i) => <line key={'v' + i} x1={i * 90} x2={i * 90} y1={0} y2={1920} stroke={L.ink} strokeOpacity={0.06} strokeWidth={2} />)}
        {Array.from({length: 22}, (_, i) => <line key={'h' + i} y1={i * 90} y2={i * 90} x1={0} x2={1080} stroke={L.ink} strokeOpacity={0.06} strokeWidth={2} />)}
      </svg>
      <div style={{position: 'absolute', top: 0, left: 0, width: 1080 * k, height: 18, background: L.accent}} />
      <Img src={staticFile(L.crest)} style={{position: 'absolute', top: 170, left: 90, width: 250, height: 250, opacity: k}} />
      <div style={{position: 'absolute', top: 500, left: 90, right: 90}}>
        <div style={{fontFamily: L.type.body, fontWeight: 700, fontSize: 34, letterSpacing: 6, color: L.accent, opacity: k}}>{eyebrow.toUpperCase()}</div>
        {words(L.b.name).map((w, i) => {
          const e = easeOut((s - 0.15 - i * 0.12) / 0.45);
          return <div key={i} style={{fontFamily: L.type.display, fontWeight: L.type.displayW, fontSize: 200, lineHeight: 0.9, color: i === words(L.b.name).length - 1 ? L.accent : L.ink,
            textTransform: 'uppercase', opacity: e, transform: `translateX(${(1 - e) * -60}px)`}}>{w}</div>;
        })}
        {L.tagline && <div style={{fontFamily: L.type.body, fontWeight: 600, fontSize: 42, color: L.ink, marginTop: 50, opacity: easeOut((s - 0.6) / 0.4)}}>{L.tagline}</div>}
      </div>
      <div style={{position: 'absolute', top: 1500, left: 90, right: 90, display: 'flex', gap: 18}}>
        {steps.map((st, i) => {
          const e = easeOut((s - 0.7 - i * 0.15) / 0.35);
          return (
            <div key={st} style={{flex: 1}}>
              <div style={{height: 14, borderRadius: 7, background: `${L.ink}1A`, overflow: 'hidden'}}>
                <div style={{height: 14, width: `${100 * e}%`, background: L.accent}} />
              </div>
              <div style={{fontFamily: L.type.body, fontWeight: 700, fontSize: 30, letterSpacing: 3, color: L.ink, marginTop: 14}}>{`0${i + 1} ${st.toUpperCase()}`}</div>
            </div>
          );
        })}
      </div>
      <ConceptLabel L={L} color={L.ink} />
    </AbsoluteFill>
  );
};

const Institutional: React.FC<{L: BrandLook; s: number; eyebrow: string}> = ({L, s, eyebrow}) => {
  const k = easeOut(s / 0.8); const r = easeOut((s - 0.3) / 0.6);
  return (
    <AbsoluteFill style={{background: L.bg}}>
      <div style={{position: 'absolute', top: 0, left: 0, right: 0, height: 26, background: L.accent}} />
      <div style={{position: 'absolute', top: 26, left: 0, right: 0, height: 8, background: L.identity, opacity: 0.35}} />
      <div style={{position: 'absolute', top: 380, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
        <Img src={staticFile(L.crest)} style={{width: 340, height: 340, opacity: k}} />
      </div>
      <div style={{position: 'absolute', top: 800, left: 110, right: 110, textAlign: 'center'}}>
        <div style={{height: 2, background: L.ink, opacity: 0.25, transform: `scaleX(${r})`}} />
        <div style={{fontFamily: L.type.body, fontWeight: 600, fontSize: 30, letterSpacing: 8, color: L.accent, margin: '36px 0 26px', opacity: r}}>{eyebrow.toUpperCase()}</div>
        <div style={{fontFamily: L.type.display, fontWeight: L.type.displayW, fontSize: 104, lineHeight: 1.04, color: L.ink, opacity: r}}>{L.b.name}</div>
        <div style={{height: 2, background: L.ink, opacity: 0.25, marginTop: 40, transform: `scaleX(${r})`}} />
        {L.tagline && <div style={{fontFamily: L.type.body, fontWeight: 500, fontSize: 38, color: L.ink, opacity: 0.75 * r, marginTop: 40}}>{L.tagline}</div>}
      </div>
      <ConceptLabel L={L} color={L.ink} />
    </AbsoluteFill>
  );
};

const Campaign: React.FC<{L: BrandLook; s: number; eyebrow: string}> = ({L, s, eyebrow}) => {
  const k = easeOut(s / 0.5); const sl = easeOut((s - 0.2) / 0.5);
  const big = (L.b.short || L.b.name).toUpperCase();
  return (
    <AbsoluteFill style={{background: L.bg, overflow: 'hidden'}}>
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <div key={i} style={{position: 'absolute', top: 120 + i * 300, left: -200 + (i % 2 ? -1 : 1) * 160 * (1 - k) - 40 * i, whiteSpace: 'nowrap',
          fontFamily: L.type.display, fontWeight: L.type.displayW, fontSize: 300, lineHeight: 1, color: 'transparent',
          WebkitTextStroke: `3px ${i === 2 ? L.accent : 'rgba(255,255,255,0.14)'}`, transform: 'rotate(-8deg)'}}>
          {`${big} ${big} ${big} ${big}`}
        </div>
      ))}
      <div style={{position: 'absolute', top: 760, left: -160, width: 1400, height: 300, transform: 'rotate(-8deg)', overflow: 'hidden'}}>
        <div style={{position: 'absolute', top: 0, left: 0, bottom: 0, width: 1400 * sl, background: L.accent}} />
        <div style={{position: 'absolute', top: 0, left: 0, width: 1400, height: 300, display: 'flex', alignItems: 'center', justifyContent: 'center',
          clipPath: `inset(0 ${100 - 100 * sl}% 0 0)`, fontFamily: L.type.display, fontWeight: L.type.displayW, fontSize: 160, color: L.bg, letterSpacing: -2}}>
          {L.b.name.toUpperCase()}
        </div>
      </div>
      <div style={{position: 'absolute', top: 1200, left: 90, right: 90, opacity: easeOut((s - 0.5) / 0.4)}}>
        <div style={{fontFamily: L.type.body, fontWeight: 700, fontSize: 30, letterSpacing: 8, color: L.accent}}>{eyebrow.toUpperCase()}</div>
        {L.tagline && <div style={{fontFamily: L.type.display, fontWeight: L.type.displayW, fontSize: 92, lineHeight: 1, color: '#FFFFFF', marginTop: 20}}>{L.tagline.toUpperCase()}</div>}
      </div>
      <Img src={staticFile(L.crest)} style={{position: 'absolute', top: 110, right: 80, width: 170, height: 170, opacity: k}} />
      <ConceptLabel L={L} color="#FFFFFF" />
    </AbsoluteFill>
  );
};

export const STYLES = {arena: Arena, grid: Grid, institutional: Institutional, campaign: Campaign};

export const BrandIntro: React.FC<BrandCardProps> = ({brand, crest, eyebrow}) => {
  loadBrandFonts();
  const frame = useCurrentFrame(); const {fps} = useVideoConfig();
  const L = brandLook(brand, crest);
  const S = STYLES[L.intro];
  return <S L={L} s={frame / fps} eyebrow={eyebrow ?? brand.v2?.eyebrow ?? 'Tactical series'} />;
};
