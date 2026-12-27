// MDS lab (b) Remotion + GSAP (core/gsap.useGsapValues) — S3 multi-element transition with typography. Spec: SCENES_SPEC.md
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {C, EASE, FONT} from '../../core/tokens';
import {useGsapValues} from '../../core/gsap';

const T = (fr: number) => fr / 30;
const IN = {ease: EASE.enter};
const OUT = {ease: EASE.exit, duration: T(13)};
const H: React.CSSProperties = {position: 'absolute', left: 64, top: 600, fontFamily: FONT.display, fontWeight: 800, fontSize: 200, lineHeight: 1};
const SUB: React.CSSProperties = {position: 'absolute', left: 64, top: 870, fontFamily: FONT.sub, fontWeight: 600, fontSize: 52, lineHeight: 1.1};

export const S3Gsap: React.FC = () => {
  const s = useGsapValues(
    {h: {opacity: 0, y: 60}, sub: {opacity: 0, y: 40}, dot: {scale: 0}, panel: {x: 1080},
      bh: {opacity: 0, x: 80}, br: {w: 0}, bs: {opacity: 0, y: 40}},
    (tl, o) => {
      tl.to(o.h, {opacity: 1, y: 0, duration: T(18), ...IN}, 0)
        .to(o.sub, {opacity: 1, y: 0, duration: T(18), ...IN}, T(5))
        .to(o.dot, {scale: 1, duration: T(18), ...IN}, T(10))
        .to(o.h, {opacity: 0, y: -80, ...OUT}, T(60))
        .to(o.sub, {opacity: 0, y: -80, ...OUT}, T(64))
        .to(o.dot, {scale: 0, ...OUT}, T(68))
        .to(o.panel, {x: -1300, duration: T(30), ease: EASE.move}, T(72))
        .to(o.bh, {opacity: 1, x: 0, duration: T(18), ...IN}, T(96))
        .to(o.br, {w: 480, duration: T(18), ...IN}, T(101))
        .to(o.bs, {opacity: 1, y: 0, duration: T(18), ...IN}, T(106));
    },
  );
  const reveal = Math.max(0, Math.min(1080, s.panel.x + 1300));
  return (
    <AbsoluteFill style={{background: C.navy}}>
      <div style={{...H, color: C.white, opacity: s.h.opacity, transform: `translateY(${s.h.y}px)`}}>SPACING</div>
      <div style={{...SUB, top: 830, color: C.mist, opacity: s.sub.opacity, transform: `translateY(${s.sub.y}px)`}}>Five out. One drive.</div>
      <div style={{position: 'absolute', left: 620, top: 1020, width: 160, height: 160, borderRadius: 80, background: C.gold,
        transform: `scale(${s.dot.scale})`}} />
      <AbsoluteFill style={{background: C.white, clipPath: `inset(0 0 0 ${reveal}px)`}}>
        <div style={{...H, color: C.navy, opacity: s.bh.opacity, transform: `translateX(${s.bh.x}px)`}}>TIMING</div>
        <div style={{position: 'absolute', left: 64, top: 830, height: 10, width: s.br.w, background: C.gold}} />
        <div style={{...SUB, color: C.navy, opacity: s.bs.opacity, transform: `translateY(${s.bs.y}px)`}}>The pass arrives before the help.</div>
      </AbsoluteFill>
      <div style={{position: 'absolute', top: 0, left: 0, width: 1300, height: 1920, background: C.gold, transform: `translateX(${s.panel.x}px)`,
        display: 'flex', justifyContent: 'center'}}>
        <div style={{position: 'absolute', top: 700, fontFamily: FONT.display, fontWeight: 800, fontSize: 520, lineHeight: 1, color: C.navy}}>E2A</div>
      </div>
    </AbsoluteFill>
  );
};
