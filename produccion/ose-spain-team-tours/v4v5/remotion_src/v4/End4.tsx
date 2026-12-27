import React from 'react';
import {clamp01, easeOut, FONT, ORANGE} from '../theme';
import {Lockup} from '../Lockup';
import {TSHADOW} from './Title4';

// Final message, synced with the real swish: DM US "SPAIN" + official E2A x OSE BARCELONA lockup (logos never redrawn).
export type End4Cue = {kind: 'end4'; start: number; dm_t: number; word_t: number; lockup_t: number; glint_t: number; y: number; lockup_y: number};
export const End4: React.FC<{cue: End4Cue; now: number}> = ({cue, now}) => {
  if (now < cue.start) return null;
  const c = easeOut((now - cue.dm_t) / 0.28);
  const w = easeOut((now - cue.word_t) / 0.3);
  const sk = clamp01((now - cue.glint_t) / 0.7); const s = -25 + sk * 150;
  return (
    <>
      <div style={{position: 'absolute', top: cue.y, left: 0, width: 1080, textAlign: 'center', fontFamily: FONT}}>
        <div style={{fontSize: 38, fontWeight: 600, letterSpacing: '0.36em', paddingLeft: '0.36em', color: '#FFFFFF', textShadow: TSHADOW(1),
          opacity: now >= cue.dm_t - 0.03 ? c : 0, transform: `translateY(${((1 - c) * 10).toFixed(1)}px)`}}>DM US</div>
        <div style={{height: 2}} />
        <span style={{display: 'inline-block', position: 'relative', fontSize: 132, fontWeight: 800, letterSpacing: '0.02em', color: ORANGE, lineHeight: 1,
          textShadow: TSHADOW(1), opacity: now >= cue.word_t - 0.03 ? clamp01((now - cue.word_t + 0.03) / 0.09) : 0,
          transform: `translateY(${((1 - w) * 18).toFixed(1)}px) scale(${(1 + 0.05 * (1 - w)).toFixed(4)})`}}>
          “SPAIN”
          {sk > 0 && sk < 1 && <span aria-hidden style={{position: 'absolute', inset: 0, color: '#FFF4E4', textShadow: 'none', opacity: 0.7,
            WebkitMaskImage: `linear-gradient(105deg, rgba(0,0,0,0) ${s - 14}%, #000 ${s}%, rgba(0,0,0,0) ${s + 14}%)`}}>“SPAIN”</span>}
        </span>
      </div>
      <Lockup t={cue.lockup_t} now={now} y={cue.lockup_y} e2a="white" scale={0.8} />
    </>
  );
};
