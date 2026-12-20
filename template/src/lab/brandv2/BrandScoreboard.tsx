// E2A Lab P10 Brand Engine v2: score / clock / period bug (FICTIONAL game state; the guest is a neutral 3-letter code,
// never a real team). 4 styles chosen by brand.v2.scoreboard. Clock counts down from `clock` seconds with the frame.
import React from 'react';
import {Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {BrandConfig} from '../brandkit';
import {brandLook, easeOut} from './look';
import {loadBrandFonts} from './fonts';

export type ScoreState = {home: number; away: number; period: string; clock: number};
export type BrandScoreboardProps = {brand: BrandConfig; crest: string; score?: ScoreState; top?: number; running?: boolean};

const fmt = (sec: number) => `${Math.floor(Math.max(0, sec) / 60)}:${String(Math.floor(Math.max(0, sec) % 60)).padStart(2, '0')}`;

export const BrandScoreboard: React.FC<BrandScoreboardProps> = ({brand, crest, score, top = 250, running = true}) => {
  loadBrandFonts();
  const frame = useCurrentFrame(); const {fps} = useVideoConfig();
  const L = brandLook(brand, crest);
  const sc = score ?? {home: 58, away: 55, period: 'Q3', clock: 252};
  const clock = fmt(sc.clock - (running ? frame / fps : 0));
  const e = easeOut(frame / fps / 0.4);
  const home = L.b.short.toUpperCase();
  const D = {fontFamily: L.type.display, fontWeight: L.type.displayW} as const;
  const B = {fontFamily: L.type.body, fontWeight: 700} as const;
  const wrap: React.CSSProperties = {position: 'absolute', top, left: 0, right: 0, display: 'flex', justifyContent: 'center', opacity: e, transform: `translateY(${(1 - e) * -20}px)`};
  if (L.scoreboard === 'pill') {
    return (
      <div style={wrap}>
        <div style={{display: 'flex', alignItems: 'center', height: 92, borderRadius: 46, background: '#FFFFFF', boxShadow: '0 8px 30px rgba(0,0,0,0.35)', overflow: 'hidden'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 14, height: '100%', padding: '0 26px 0 10px', background: L.identity}}>
            <Img src={staticFile(crest)} style={{width: 72, height: 72}} />
            <span style={{...B, fontSize: 36, color: L.onIdentity}}>{home}</span>
            <span style={{...D, fontSize: 58, color: L.onIdentity}}>{sc.home}</span>
          </div>
          <div style={{display: 'flex', alignItems: 'center', gap: 14, padding: '0 26px'}}>
            <span style={{...D, fontSize: 58, color: '#2E323A'}}>{sc.away}</span>
            <span style={{...B, fontSize: 36, color: '#2E323A'}}>{L.rival}</span>
          </div>
          <div style={{...B, fontSize: 32, color: '#15171A', padding: '0 30px', borderLeft: '2px solid #E4E4E4'}}>{`${sc.period} · ${clock}`}</div>
        </div>
      </div>
    );
  }
  if (L.scoreboard === 'minimal') {
    return (
      <div style={wrap}>
        <div style={{display: 'flex', alignItems: 'center', gap: 28, padding: '16px 34px', background: 'rgba(255,255,255,0.92)', borderTop: `6px solid ${L.accent}`}}>
          <Img src={staticFile(crest)} style={{width: 64, height: 64}} />
          <span style={{...B, fontSize: 34, color: L.ink}}>{home}</span>
          <span style={{...D, fontSize: 50, color: L.ink}}>{`${sc.home} – ${sc.away}`}</span>
          <span style={{...B, fontSize: 34, color: L.ink}}>{L.rival}</span>
          <span style={{width: 2, height: 44, background: L.ink, opacity: 0.25}} />
          <span style={{fontFamily: L.type.body, fontWeight: 500, fontSize: 30, color: L.ink, opacity: 0.8}}>{`${sc.period}  ${clock}`}</span>
        </div>
      </div>
    );
  }
  if (L.scoreboard === 'slash') {
    return (
      <div style={wrap}>
        <div style={{display: 'flex', alignItems: 'stretch', height: 96, transform: 'skewX(-12deg)', boxShadow: '0 10px 30px rgba(0,0,0,0.5)'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 18, padding: '0 30px', background: '#0A0A0A', border: `3px solid ${L.accent}`}}>
            <span style={{...D, fontSize: 40, color: '#FFFFFF', transform: 'skewX(12deg)'}}>{home}</span>
            <span style={{...D, fontSize: 62, color: L.accent, transform: 'skewX(12deg)'}}>{sc.home}</span>
          </div>
          <div style={{display: 'flex', alignItems: 'center', gap: 18, padding: '0 30px', background: '#1C1C1F'}}>
            <span style={{...D, fontSize: 62, color: '#FFFFFF', transform: 'skewX(12deg)'}}>{sc.away}</span>
            <span style={{...D, fontSize: 40, color: '#A7A9AE', transform: 'skewX(12deg)'}}>{L.rival}</span>
          </div>
          <div style={{display: 'flex', alignItems: 'center', padding: '0 28px', background: L.accent}}>
            <span style={{...D, fontSize: 36, color: '#0A0A0A', transform: 'skewX(12deg)'}}>{`${sc.period} ${clock}`}</span>
          </div>
        </div>
      </div>
    );
  }
  // block (default): broadcast bar in the identity colour
  return (
    <div style={wrap}>
      <div style={{display: 'flex', alignItems: 'stretch', height: 100, boxShadow: '0 10px 30px rgba(0,0,0,0.45)'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 16, padding: '0 26px 0 14px', background: L.identity, borderBottom: `6px solid ${L.accent}`}}>
          <Img src={staticFile(crest)} style={{width: 76, height: 76}} />
          <span style={{...D, fontSize: 44, color: L.onIdentity, letterSpacing: 2}}>{home}</span>
        </div>
        <div style={{display: 'flex', alignItems: 'center', gap: 22, padding: '0 28px', background: '#111215'}}>
          <span style={{...D, fontSize: 64, color: '#FFFFFF'}}>{sc.home}</span>
          <span style={{...D, fontSize: 64, color: '#8C9098'}}>{sc.away}</span>
        </div>
        <div style={{display: 'flex', alignItems: 'center', padding: '0 24px', background: '#2B2E34'}}>
          <span style={{...D, fontSize: 44, color: '#D9DCE1', letterSpacing: 2}}>{L.rival}</span>
        </div>
        <div style={{display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', padding: '0 24px', background: '#111215', borderLeft: `3px solid ${L.accent}`}}>
          <span style={{...B, fontSize: 24, color: L.accent, letterSpacing: 3}}>{sc.period}</span>
          <span style={{...D, fontSize: 40, color: '#FFFFFF'}}>{clock}</span>
        </div>
      </div>
    </div>
  );
};
