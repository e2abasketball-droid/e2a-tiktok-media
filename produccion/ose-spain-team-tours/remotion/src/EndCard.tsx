import React from 'react';
import {EndCue} from './types';
import {clamp01, easeOut, FONT, ORANGE, SHADOW} from './theme';
import {Lockup} from './Lockup';

export const EndBackground: React.FC<{cue: EndCue; now: number; variant: 'footage' | 'dark'}> = ({cue, now, variant}) => {
  if (now < cue.start) return null;
  const p = easeOut((now - cue.start) / 0.6);
  if (variant === 'dark') {
    return <div style={{position: 'absolute', inset: 0, opacity: p,
      background: 'radial-gradient(ellipse 90% 70% at 50% 45%, #10264F 0%, #0B1C3D 45%, #050C1C 100%)'}} />;
  }
  return <div style={{position: 'absolute', inset: 0, opacity: p,
    background: 'radial-gradient(ellipse 90% 65% at 50% 45%, rgba(0,0,0,0.50) 0%, rgba(0,0,0,0.62) 55%, rgba(0,0,0,0.80) 100%)'}} />;
};

export const EndCard: React.FC<{cue: EndCue; now: number; e2a: 'white' | 'color'}> = ({cue, now, e2a}) => {
  if (now < cue.start) return null;
  const c = easeOut((now - cue.cta_t) / 0.45);
  const w = easeOut((now - cue.word_t) / 0.45);
  const clip = `inset(${((1 - w) * 100).toFixed(1)}% -10% -10% -10%)`;
  const sk = clamp01((now - cue.word_t - 0.55) / 0.7); const s = -25 + sk * 150;
  return (
    <>
      <div style={{position: 'absolute', top: 820, left: 0, width: 1080, textAlign: 'center', fontFamily: FONT}}>
        <div style={{fontSize: 44, fontWeight: 600, letterSpacing: '0.34em', paddingLeft: '0.34em', color: '#FFFFFF', textShadow: SHADOW,
          opacity: now >= cue.cta_t - 0.05 ? c : 0, filter: `blur(${((1 - c) * 6).toFixed(2)}px)`, transform: `translateY(${((1 - c) * 10).toFixed(1)}px)`}}>DM US</div>
        <div style={{height: 8}} />
        <span style={{display: 'inline-block', position: 'relative', fontSize: 132, fontWeight: 800, letterSpacing: '0.03em', color: ORANGE, lineHeight: 1,
          textShadow: SHADOW, clipPath: clip, transform: `translateY(${((1 - w) * 30).toFixed(1)}px)`, opacity: now >= cue.word_t - 0.06 ? 1 : 0}}>
          “SPAIN”
          {sk > 0 && sk < 1 && <span aria-hidden style={{position: 'absolute', inset: 0, color: '#FFF4E4', textShadow: 'none', opacity: 0.7,
            WebkitMaskImage: `linear-gradient(105deg, rgba(0,0,0,0) ${s - 14}%, #000 ${s}%, rgba(0,0,0,0) ${s + 14}%)`}}>“SPAIN”</span>}
        </span>
      </div>
      <Lockup t={cue.lockup_t} now={now} y={1265} e2a={e2a} scale={0.92} />
    </>
  );
};
