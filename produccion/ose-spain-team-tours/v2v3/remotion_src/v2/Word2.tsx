import React from 'react';
import {clamp01, easeOut, ORANGE, WHITE} from '../theme';

export const SHADOW2 = '0 0.035em 0.26em rgba(0,0,0,0.56), 0 0.012em 0.06em rgba(0,0,0,0.55), 0 0 0.03em rgba(0,0,0,0.3)';

// V002 word: the whole word is on screen the instant it is spoken (no mask sweep, no blur):
// 3-frame opacity rise, short upward settle, a slight pop for orange key words.
export const Word2: React.FC<{text: string; t: number; now: number; size: number; weight: number; color: string; track: number; exitP: number}> =
  ({text, t, now, size, weight, color, track, exitP}) => {
  const s = t - 0.03;
  const st: React.CSSProperties = {display: 'inline-block', fontSize: size, fontWeight: weight, letterSpacing: `${track}em`, whiteSpace: 'pre'};
  if (now < s) return <span style={{...st, opacity: 0}}>{text}</span>;
  const a = clamp01((now - s) / 0.09);
  const q = easeOut((now - s) / 0.22);
  const pop = color === 'orange' ? 1 + 0.08 * (1 - q) : 1 + 0.03 * (1 - q);
  const y = (1 - q) * 0.2 * size - exitP * 0.1 * size;
  return (
    <span style={{...st, color: color === 'orange' ? ORANGE : WHITE, textShadow: SHADOW2, opacity: a * (1 - exitP),
      transform: `translateY(${y.toFixed(2)}px) scale(${pop.toFixed(4)})`, transformOrigin: '50% 80%'}}>{text}</span>
  );
};
