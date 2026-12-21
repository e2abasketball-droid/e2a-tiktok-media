// E2A Weekly — cover / thumbnail (9:16, IG grid safe centre 1080x1350). Render with `remotion still E2AWeeklyCover --props=...`.
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C, DISPLAY, BODY, W, src} from './kit';
import {LOGO, LOGO_ASPECT} from '../brand';

export type CoverProps = {base: string; img: string; cut?: string; cutShift?: number; focus?: number[]; big: string; big2?: string; kicker: string;
  accent: string; ep: string; period: string; line?: string; dim?: number};

export const WeeklyCover: React.FC<CoverProps> = (p) => (
  <AbsoluteFill style={{background: C.navyDeep}}>
    {p.cutShift ? (
      // cut-out moved off its photo: no photo behind it (avoids a doubled player), plain E2A plate instead
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(circle at 70% 35%, ${p.accent}33 0%, ${C.navy} 45%, ${C.navyDeep} 100%)`}} />
    ) : (
    <Img src={src(p.base, p.img)} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover',
      objectPosition: `${(p.focus ?? [0.5, 0.5])[0] * 100}% ${(p.focus ?? [0.5, 0.5])[1] * 100}%`, filter: 'contrast(1.1) saturate(1.08)'}} />
    )}
    <div style={{position: 'absolute', inset: 0, background: `linear-gradient(180deg, rgba(6,18,42,${p.dim ?? 0.35}) 0%, rgba(6,18,42,0.15) 30%, rgba(6,18,42,0.85) 62%, ${C.navyDeep} 88%)`}} />
    {/* IG grid crop is the centre 1080x1350 (y 285..1635): keep the message inside it */}
    <div style={{position: 'absolute', left: 70, right: 70, top: 330, display: 'flex', alignItems: 'center', gap: 16}}>
      <Img src={staticFile(LOGO)} style={{width: 92, height: 92 / LOGO_ASPECT}} />
      <span style={{fontFamily: DISPLAY, fontSize: 64, color: C.gold}}>E2A</span>
      <span style={{fontFamily: DISPLAY, fontSize: 64, color: C.white}}>WEEKLY</span>
      <span style={{fontFamily: BODY, fontWeight: 800, fontSize: 30, letterSpacing: 4, color: C.white, marginLeft: 'auto'}}>EP {p.ep}</span>
    </div>
    {p.cut && <Img src={src(p.base, p.cut)} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover',
      objectPosition: `${(p.focus ?? [0.5, 0.5])[0] * 100}% ${(p.focus ?? [0.5, 0.5])[1] * 100}%`, filter: 'contrast(1.1) saturate(1.08) drop-shadow(0 20px 50px rgba(0,0,0,0.6))', transform: `translateX(${p.cutShift ?? 0}px)`}} />}
    <div style={{position: 'absolute', left: 70, right: 70, top: 1010}}>
      <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 40, letterSpacing: 6, color: p.accent, textShadow: '0 2px 14px rgba(0,0,0,0.95)'}}>{p.kicker}</div>
      <div style={{fontFamily: DISPLAY, fontSize: 250, lineHeight: 0.92, color: C.white, textShadow: '0 8px 40px rgba(0,0,0,0.6)'}}>{p.big}</div>
      {p.big2 && <div style={{fontFamily: DISPLAY, fontSize: 150, lineHeight: 0.95, color: p.accent}}>{p.big2}</div>}
      {p.line && <div style={{fontFamily: BODY, fontWeight: 700, fontSize: 38, color: C.white, marginTop: 18, textShadow: '0 2px 14px rgba(0,0,0,0.95)'}}>{p.line}</div>}
      <div style={{fontFamily: BODY, fontWeight: 700, fontSize: 28, letterSpacing: 5, color: 'rgba(255,255,255,0.7)', marginTop: 16}}>{p.period}</div>
    </div>
    <div style={{position: 'absolute', left: 0, top: 0, width: W, height: 10, background: C.gold}} />
  </AbsoluteFill>
);
