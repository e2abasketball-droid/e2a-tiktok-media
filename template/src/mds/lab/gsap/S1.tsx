// MDS lab (b) Remotion + GSAP (core/gsap.useGsapValues) — S1 player presentation. Spec: SCENES_SPEC.md
import React from 'react';
import {AbsoluteFill, Img} from 'remotion';
import {C, EASE, FONT, TRACK} from '../../core/tokens';
import {useGsapValues} from '../../core/gsap';
import {Logo, Tag} from '../../core/primitives';
import {PORTRAIT, S1_STATS} from '../spec';

const T = (fr: number) => fr / 30;
const IN = {ease: EASE.enter};

export const S1Gsap: React.FC = () => {
  const s = useGsapValues(
    {grp: {opacity: 1, y: 0}, logo: {opacity: 0}, por: {clip: 100}, num: {opacity: 0, x: -60}, rule: {w: 0}, name: {y: 100},
      role: {opacity: 0, y: 20}, st0: {opacity: 0, y: 30}, st1: {opacity: 0, y: 30}, st2: {opacity: 0, y: 30}},
    (tl, o) => {
      tl.to(o.logo, {opacity: 1, duration: T(14), ...IN}, 0)
        .to(o.por, {clip: 0, duration: T(18), ...IN}, 0)
        .to(o.num, {opacity: 1, x: 0, duration: T(18), ...IN}, T(8))
        .to(o.rule, {w: 420, duration: T(18), ...IN}, T(14))
        .to(o.name, {y: 0, duration: T(18), ...IN}, T(20))
        .to(o.role, {opacity: 1, y: 0, duration: T(14), ...IN}, T(28));
      [o.st0, o.st1, o.st2].forEach((st, i) => tl.to(st, {opacity: 1, y: 0, duration: T(14), ...IN}, T(36 + 3 * i)));
      tl.to(o.grp, {opacity: 0, y: -40, duration: T(13), ease: EASE.exit}, T(160));
    },
  );
  const st = [s.st0, s.st1, s.st2];
  return (
    <AbsoluteFill style={{background: C.navy}}>
      <Tag size={26} color={C.haze} style={{position: 'absolute', top: 262, right: 150}}>Sample data</Tag>
      <AbsoluteFill style={{opacity: s.grp.opacity, transform: `translateY(${s.grp.y}px)`}}>
        <Logo h={100} style={{position: 'absolute', left: 64, top: 240, opacity: s.logo.opacity}} />
        <div style={{position: 'absolute', left: 64, top: 360, fontFamily: FONT.display, fontWeight: 800, fontSize: 280, lineHeight: 1,
          color: C.gold, opacity: s.num.opacity, transform: `translateX(${s.num.x}px)`}}>07</div>
        <Img src={PORTRAIT()} style={{position: 'absolute', left: 380, top: 360, width: 550, height: 611, objectFit: 'cover',
          clipPath: `inset(${s.por.clip}% 0 0 0)`}} />
        <div style={{position: 'absolute', left: 64, top: 1010, height: 8, width: s.rule.w, background: C.gold}} />
        <div style={{position: 'absolute', left: 64, top: 1036, height: 140, overflow: 'hidden'}}>
          <div style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 140, lineHeight: 1, color: C.white,
            transform: `translateY(${s.name.y}%)`}}>ALFRED</div>
        </div>
        <Tag size={40} style={{position: 'absolute', left: 64, top: 1190, opacity: s.role.opacity, transform: `translateY(${s.role.y}px)`}}>
          Founder · E2A Basketball</Tag>
        {S1_STATS.map((x, i) => (
          <div key={x.l} style={{position: 'absolute', left: 64 + 280 * i, top: 1270, opacity: st[i].opacity, transform: `translateY(${st[i].y}px)`}}>
            <div style={{fontFamily: FONT.display, fontWeight: 700, fontSize: 86, lineHeight: 1, color: C.white, fontVariantNumeric: 'tabular-nums'}}>{x.v}</div>
            <div style={{fontFamily: FONT.sub, fontWeight: 600, fontSize: 30, color: C.mist, letterSpacing: TRACK.caps, marginTop: 8}}>{x.l}</div>
          </div>
        ))}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
