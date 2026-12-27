// MDS lab (a) Remotion pure interpolate — S3 multi-element transition with typography. Spec: SCENES_SPEC.md
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {C, FONT} from '../../core/tokens';
import {ramp} from '../../core/motion';

const H: React.CSSProperties = {position: 'absolute', left: 64, top: 600, fontFamily: FONT.display, fontWeight: 800, fontSize: 200, lineHeight: 1};
const SUB: React.CSSProperties = {position: 'absolute', left: 64, top: 870, fontFamily: FONT.sub, fontWeight: 600, fontSize: 52, lineHeight: 1.1};

export const S3Remotion: React.FC = () => {
  const f = useCurrentFrame();
  const hIn = ramp(f, 0, 18), hOut = ramp(f, 60, 13, 'exit');
  const sIn = ramp(f, 5, 18), sOut = ramp(f, 64, 13, 'exit');
  const cIn = ramp(f, 10, 18), cOut = ramp(f, 68, 13, 'exit');
  const panelX = 1080 - 2380 * ramp(f, 72, 30, 'move');
  const reveal = Math.max(0, Math.min(1080, panelX + 1300));
  const bH = ramp(f, 96, 18), bR = ramp(f, 101, 18), bS = ramp(f, 106, 18);
  return (
    <AbsoluteFill style={{background: C.navy}}>
      <div style={{...H, color: C.white, opacity: hIn * (1 - hOut), transform: `translateY(${60 * (1 - hIn) - 80 * hOut}px)`}}>SPACING</div>
      <div style={{...SUB, top: 830, color: C.mist, opacity: sIn * (1 - sOut), transform: `translateY(${40 * (1 - sIn) - 80 * sOut}px)`}}>Five out. One drive.</div>
      <div style={{position: 'absolute', left: 620, top: 1020, width: 160, height: 160, borderRadius: 80, background: C.gold,
        transform: `scale(${cIn * (1 - cOut)})`}} />
      <AbsoluteFill style={{background: C.white, clipPath: `inset(0 0 0 ${reveal}px)`}}>
        <div style={{...H, color: C.navy, opacity: bH, transform: `translateX(${80 * (1 - bH)}px)`}}>TIMING</div>
        <div style={{position: 'absolute', left: 64, top: 830, height: 10, width: 480 * bR, background: C.gold}} />
        <div style={{...SUB, color: C.navy, opacity: bS, transform: `translateY(${40 * (1 - bS)}px)`}}>The pass arrives before the help.</div>
      </AbsoluteFill>
      <div style={{position: 'absolute', top: 0, left: 0, width: 1300, height: 1920, background: C.gold, transform: `translateX(${panelX}px)`,
        display: 'flex', justifyContent: 'center'}}>
        <div style={{position: 'absolute', top: 700, fontFamily: FONT.display, fontWeight: 800, fontSize: 520, lineHeight: 1, color: C.navy}}>E2A</div>
      </div>
    </AbsoluteFill>
  );
};
