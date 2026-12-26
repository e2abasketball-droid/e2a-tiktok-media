import React from 'react';
import {clamp01, easeOut, ORANGE, SHADOW, WHITE} from './theme';

// One word: left-to-right soft mask reveal + blur-to-sharp + small rise (kerning kept: the word is never split).
export const AnimatedWord: React.FC<{
  text: string; t: number; now: number; size: number; weight: number; color: string; track: number; upper: boolean;
  exitP?: number; sheenT?: number; lead?: number;
}> = ({text, t, now, size, weight, color, track, upper, exitP = 0, sheenT, lead = 0.05}) => {
  const s = t - lead;
  const len = text.length;
  const sweep = Math.min(0.36, Math.max(0.15, 0.1 + 0.022 * len));
  const p = clamp01((now - s) / sweep);            // mask sweep
  const q = easeOut((now - s) / 0.34);             // blur / rise settle
  if (now < s) return <span style={{display: 'inline-block', opacity: 0, fontSize: size}}>{text}</span>;
  const edge = 22;
  const pos = p * (100 + edge);
  const mask = p >= 1 ? 'none' : `linear-gradient(90deg, #000 ${pos - edge}%, rgba(0,0,0,0) ${pos}%)`;
  const blur = (1 - q) * 7 + exitP * 6;
  const y = (1 - q) * 0.16 * size - exitP * 0.06 * size;
  const sc = 0.97 + 0.03 * q;
  const col = color === 'orange' ? ORANGE : WHITE;
  const base: React.CSSProperties = {
    display: 'inline-block', position: 'relative', fontSize: size, fontWeight: weight, color: col,
    letterSpacing: `${track}em`, textTransform: upper ? 'uppercase' : 'none', textShadow: SHADOW, whiteSpace: 'pre',
    WebkitMaskImage: mask, maskImage: mask, filter: blur > 0.05 ? `blur(${blur.toFixed(2)}px)` : undefined,
    transform: `translateY(${y.toFixed(2)}px) scale(${sc.toFixed(4)})`, transformOrigin: '0% 100%', opacity: (1 - exitP) * clamp01(p * 2.2),
  };
  let sheen: React.ReactNode = null;
  if (sheenT !== undefined && now >= sheenT && now < sheenT + 0.75) {
    const k = (now - sheenT) / 0.75; const c = -25 + k * 150;
    const m = `linear-gradient(105deg, rgba(0,0,0,0) ${c - 14}%, #000 ${c}%, rgba(0,0,0,0) ${c + 14}%)`;
    sheen = <span aria-hidden style={{position: 'absolute', inset: 0, color: '#FFF3E0', textShadow: 'none', WebkitMaskImage: m, maskImage: m, opacity: 0.75}}>{text}</span>;
  }
  return <span style={base}>{text}{sheen}</span>;
};
