// MDS lab (b) Remotion + GSAP (core/gsap.useGsapValues) — S2 statistics composition. Spec: SCENES_SPEC.md
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {C, EASE, FONT, TRACK} from '../../core/tokens';
import {useGsapValues} from '../../core/gsap';
import {Tag} from '../../core/primitives';
import {S2_BARS, S2_HILITE, S2_LEN, S2_PATH, S2_PTS} from '../spec';

const T = (fr: number) => fr / 30;
const IN = {ease: EASE.enter};

export const S2Gsap: React.FC = () => {
  const init: Record<string, Record<string, number>> = {grp: {opacity: 1}, title: {y: 100}, chart: {label: 0, base: 0, dash: S2_LEN, dot: 0}};
  S2_BARS.forEach((_, i) => (init[`b${i}`] = {label: 0, w: 0, n: 0}));
  const s = useGsapValues(init, (tl, o) => {
    tl.to(o.title, {y: 0, duration: T(18), ...IN}, 0);
    S2_BARS.forEach((b, i) => {
      tl.to(o[`b${i}`], {label: 1, duration: T(12), ...IN}, T(12 + 4 * i))
        .to(o[`b${i}`], {w: 760 * (b.v / 100), n: b.v, duration: T(30), ...IN}, T(20 + 4 * i));
    });
    tl.to(o.chart, {base: 866, duration: T(12), ...IN}, T(50))
      .to(o.chart, {label: 1, duration: T(10), ...IN}, T(56))
      .to(o.chart, {dash: 0, duration: T(40), ...IN}, T(60))
      .to(o.chart, {dot: 12, duration: T(10), ...IN}, T(98))
      .to(o.grp, {opacity: 0, duration: T(13), ease: EASE.exit}, T(162));
  });
  const [ex, ey] = S2_PTS[S2_PTS.length - 1];
  return (
    <AbsoluteFill style={{background: C.navy}}>
      <Tag size={26} color={C.haze} style={{position: 'absolute', top: 262, right: 150}}>Sample data</Tag>
      <AbsoluteFill style={{opacity: s.grp.opacity}}>
        <div style={{position: 'absolute', left: 64, top: 250, height: 110, overflow: 'hidden'}}>
          <div style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 110, lineHeight: 1, color: C.white,
            transform: `translateY(${s.title.y}%)`}}>SEASON PROFILE</div>
        </div>
        {S2_BARS.map((b, i) => {
          const top = 470 + 150 * i;
          const v = s[`b${i}`];
          return (
            <React.Fragment key={b.l}>
              <div style={{position: 'absolute', left: 64, top, fontFamily: FONT.sub, fontWeight: 600, fontSize: 36, color: C.mist,
                letterSpacing: TRACK.caps, lineHeight: 1, opacity: v.label}}>{b.l}</div>
              <div style={{position: 'absolute', left: 64, top: top + 50, width: 760, height: 28, background: C.hairline}} />
              <div style={{position: 'absolute', left: 64, top: top + 50, width: v.w, height: 28, background: i === S2_HILITE ? C.gold : C.white}} />
              <div style={{position: 'absolute', left: 850, top: top + 30, fontFamily: FONT.display, fontWeight: 700, fontSize: 64, lineHeight: 1,
                color: C.white, fontVariantNumeric: 'tabular-nums'}}>{Math.round(v.n)}%</div>
            </React.Fragment>
          );
        })}
        <div style={{position: 'absolute', left: 64, top: 1080, fontFamily: FONT.sub, fontWeight: 600, fontSize: 30, color: C.mist,
          letterSpacing: TRACK.label, opacity: s.chart.label}}>LAST 8 GAMES · POINTS</div>
        <div style={{position: 'absolute', left: 64, top: 1400, width: s.chart.base, height: 2, background: C.hairline}} />
        <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
          <path d={S2_PATH} fill="none" stroke={C.gold} strokeWidth={6} strokeLinejoin="round" strokeLinecap="round"
            strokeDasharray={`${S2_LEN} ${S2_LEN}`} strokeDashoffset={s.chart.dash} />
          <circle cx={ex} cy={ey} r={s.chart.dot} fill={C.gold} />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
