// MDS lab (a) Remotion pure interpolate — S2 statistics composition. Spec: motion-system/benchmarks/SCENES_SPEC.md
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {C, FONT, TRACK} from '../../core/tokens';
import {ramp} from '../../core/motion';
import {Tag} from '../../core/primitives';
import {S2_BARS, S2_HILITE, S2_LEN, S2_PATH, S2_PTS} from '../spec';

export const S2Remotion: React.FC = () => {
  const f = useCurrentFrame();
  const out = ramp(f, 162, 13, 'exit');
  const title = ramp(f, 0, 18);
  const [ex, ey] = S2_PTS[S2_PTS.length - 1];
  return (
    <AbsoluteFill style={{background: C.navy}}>
      <Tag size={26} color={C.haze} style={{position: 'absolute', top: 262, right: 150}}>Sample data</Tag>
      <AbsoluteFill style={{opacity: 1 - out}}>
        <div style={{position: 'absolute', left: 64, top: 250, height: 110, overflow: 'hidden'}}>
          <div style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 110, lineHeight: 1, color: C.white,
            transform: `translateY(${(1 - title) * 100}%)`}}>SEASON PROFILE</div>
        </div>
        {S2_BARS.map((b, i) => {
          const top = 470 + 150 * i;
          const lab = ramp(f, 12 + 4 * i, 12);
          const k = ramp(f, 20 + 4 * i, 30);
          return (
            <React.Fragment key={b.l}>
              <div style={{position: 'absolute', left: 64, top, fontFamily: FONT.sub, fontWeight: 600, fontSize: 36, color: C.mist,
                letterSpacing: TRACK.caps, lineHeight: 1, opacity: lab}}>{b.l}</div>
              <div style={{position: 'absolute', left: 64, top: top + 50, width: 760, height: 28, background: C.hairline}} />
              <div style={{position: 'absolute', left: 64, top: top + 50, width: 760 * (b.v / 100) * k, height: 28,
                background: i === S2_HILITE ? C.gold : C.white}} />
              <div style={{position: 'absolute', left: 850, top: top + 30, fontFamily: FONT.display, fontWeight: 700, fontSize: 64, lineHeight: 1,
                color: C.white, fontVariantNumeric: 'tabular-nums'}}>{Math.round(b.v * k)}%</div>
            </React.Fragment>
          );
        })}
        <div style={{position: 'absolute', left: 64, top: 1080, fontFamily: FONT.sub, fontWeight: 600, fontSize: 30, color: C.mist,
          letterSpacing: TRACK.label, opacity: ramp(f, 56, 10)}}>LAST 8 GAMES · POINTS</div>
        <div style={{position: 'absolute', left: 64, top: 1400, width: 866 * ramp(f, 50, 12), height: 2, background: C.hairline}} />
        <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
          <path d={S2_PATH} fill="none" stroke={C.gold} strokeWidth={6} strokeLinejoin="round" strokeLinecap="round"
            strokeDasharray={`${S2_LEN} ${S2_LEN}`} strokeDashoffset={S2_LEN * (1 - ramp(f, 60, 40))} />
          <circle cx={ex} cy={ey} r={12 * ramp(f, 98, 10)} fill={C.gold} />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
