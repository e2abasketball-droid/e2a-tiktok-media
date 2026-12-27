// MDS lab (a) Remotion pure interpolate — S1 player presentation. Spec: motion-system/benchmarks/SCENES_SPEC.md
import React from 'react';
import {AbsoluteFill, Img, useCurrentFrame} from 'remotion';
import {C, FONT, TRACK} from '../../core/tokens';
import {ramp} from '../../core/motion';
import {Logo, Tag} from '../../core/primitives';
import {PORTRAIT, S1_STATS} from '../spec';

export const S1Remotion: React.FC = () => {
  const f = useCurrentFrame();
  const out = ramp(f, 160, 13, 'exit');
  const logo = ramp(f, 0, 14);
  const por = ramp(f, 0, 18);
  const num = ramp(f, 8, 18);
  const rule = ramp(f, 14, 18);
  const name = ramp(f, 20, 18);
  const role = ramp(f, 28, 14);
  return (
    <AbsoluteFill style={{background: C.navy}}>
      <Tag size={26} color={C.haze} style={{position: 'absolute', top: 262, right: 150}}>Sample data</Tag>
      <AbsoluteFill style={{opacity: 1 - out, transform: `translateY(${-40 * out}px)`}}>
        <Logo h={100} style={{position: 'absolute', left: 64, top: 240, opacity: logo}} />
        <div style={{position: 'absolute', left: 64, top: 360, fontFamily: FONT.display, fontWeight: 800, fontSize: 280, lineHeight: 1,
          color: C.gold, opacity: num, transform: `translateX(${-60 * (1 - num)}px)`}}>07</div>
        <Img src={PORTRAIT()} style={{position: 'absolute', left: 380, top: 360, width: 550, height: 611, objectFit: 'cover',
          clipPath: `inset(${(1 - por) * 100}% 0 0 0)`}} />
        <div style={{position: 'absolute', left: 64, top: 1010, height: 8, width: 420 * rule, background: C.gold}} />
        <div style={{position: 'absolute', left: 64, top: 1036, height: 140, overflow: 'hidden'}}>
          <div style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 140, lineHeight: 1, color: C.white,
            transform: `translateY(${(1 - name) * 100}%)`}}>ALFRED</div>
        </div>
        <Tag size={40} style={{position: 'absolute', left: 64, top: 1190, opacity: role, transform: `translateY(${20 * (1 - role)}px)`}}>
          Founder · E2A Basketball</Tag>
        {S1_STATS.map((s, i) => {
          const k = ramp(f, 36 + 3 * i, 14);
          return (
            <div key={s.l} style={{position: 'absolute', left: 64 + 280 * i, top: 1270, opacity: k, transform: `translateY(${30 * (1 - k)}px)`}}>
              <div style={{fontFamily: FONT.display, fontWeight: 700, fontSize: 86, lineHeight: 1, color: C.white, fontVariantNumeric: 'tabular-nums'}}>{s.v}</div>
              <div style={{fontFamily: FONT.sub, fontWeight: 600, fontSize: 30, color: C.mist, letterSpacing: TRACK.caps, marginTop: 8}}>{s.l}</div>
            </div>
          );
        })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
