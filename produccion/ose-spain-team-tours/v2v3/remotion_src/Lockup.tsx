import React from 'react';
import {Img, staticFile} from 'remotion';
import {clamp01, easeOut, FONT} from './theme';

// E2A x OSE BARCELONA horizontal lockup. Logos are never redrawn: official 2026 E2A PNG + OSE keyed from the supplied file.
export const Lockup: React.FC<{t: number; now: number; y: number; e2a: 'white' | 'color'; exitP?: number; scale?: number}> = ({t, now, y, e2a, exitP = 0, scale = 1}) => {
  if (now < t - 0.05) return null;
  const a = easeOut((now - t) / 0.55);
  const b = easeOut((now - t - 0.08) / 0.55);
  const x = easeOut((now - t + 0.05) / 0.35);
  const e2aH = 150 * scale, oseH = 66 * scale;             // optical balance: round badge vs wide wordmark
  const e2aW = e2aH * 897 / 773, oseW = oseH * 1452 / 309;
  const gap = 34 * scale;
  const total = e2aW + gap * 2 + 30 * scale + oseW;
  const blur = (1 - a) * 8 + exitP * 6;
  const sheenK = clamp01((now - t - 0.55) / 0.8);
  const op = 1 - exitP;
  return (
    <div style={{position: 'absolute', top: y - e2aH / 2, left: 540 - total / 2, width: total, height: e2aH, display: 'flex', alignItems: 'center',
      fontFamily: FONT, opacity: op}}>
      <div style={{position: 'relative', width: e2aW, height: e2aH, opacity: a, filter: `blur(${blur.toFixed(2)}px)`, transform: `translateX(${(-26 * (1 - a)).toFixed(1)}px)`}}>
        <Img src={staticFile(`logos/e2a_logo_2026_${e2a}.png`)} style={{width: e2aW, height: e2aH, filter: 'drop-shadow(0 4px 14px rgba(0,0,0,0.45))'}} />
      </div>
      <div style={{width: gap}} />
      <div style={{width: 30 * scale, textAlign: 'center', color: '#FFFFFF', fontWeight: 300, fontSize: 40 * scale, opacity: x * 0.9,
        textShadow: '0 2px 10px rgba(0,0,0,0.5)', lineHeight: 1}}>×</div>
      <div style={{width: gap}} />
      <div style={{position: 'relative', width: oseW, height: oseH, opacity: b, filter: `blur(${((1 - b) * 8 + exitP * 6).toFixed(2)}px)`,
        transform: `translateX(${(26 * (1 - b)).toFixed(1)}px)`}}>
        <Img src={staticFile('logos/ose_barcelona_white.png')} style={{width: oseW, height: oseH, filter: 'drop-shadow(0 4px 14px rgba(0,0,0,0.45))'}} />
        {sheenK > 0 && sheenK < 1 && (
          <div style={{position: 'absolute', inset: 0, WebkitMaskImage: `url(${staticFile('logos/ose_barcelona_white.png')})`, WebkitMaskSize: '100% 100%',
            background: `linear-gradient(105deg, rgba(255,255,255,0) ${-30 + sheenK * 160 - 12}%, rgba(255,236,210,0.85) ${-30 + sheenK * 160}%, rgba(255,255,255,0) ${-30 + sheenK * 160 + 12}%)`}} />
        )}
      </div>
    </div>
  );
};
