import React from 'react';
import {clamp01, easeOut, FONT, ORANGE} from '../theme';
import {Lockup} from '../Lockup';
import {SHADOW2, Word2} from './Word2';

export type End2Cue = {kind: 'end'; start: number; end: number; head: {text: string; t: number; c?: string}[][]; cta_t: number; word_t: number;
  lockup_t: number; glint_t: number; fade_t: number; y: number};

// Closing over the real slow-motion swish: headline, DM US "SPAIN", both official logos. Footage stays sharp.
export const End2: React.FC<{cue: End2Cue; now: number}> = ({cue, now}) => {
  if (now < cue.start) return null;
  const g = easeOut((now - cue.start) / 0.5);
  const c = easeOut((now - cue.cta_t) / 0.4);
  const w = easeOut((now - cue.word_t) / 0.35);
  const sk = clamp01((now - cue.glint_t) / 0.7); const s = -25 + sk * 150;
  return (
    <>
      <div style={{position: 'absolute', inset: 0, opacity: g,
        background: 'linear-gradient(180deg, rgba(0,0,0,0.62) 0%, rgba(0,0,0,0.5) 30%, rgba(0,0,0,0.18) 52%, rgba(0,0,0,0) 64%)'}} />
      <div style={{position: 'absolute', top: cue.y, left: 0, width: 1080, textAlign: 'center', fontFamily: FONT}}>
        {cue.head.map((line, i) => (
          <div key={i} style={{display: 'flex', justifyContent: 'center', columnGap: 22, lineHeight: 1.02}}>
            {line.map((x, k) => <Word2 key={k} text={x.text} t={x.t} now={now} size={86} weight={800} track={0.01} color={x.c ?? 'white'} exitP={0} />)}
          </div>
        ))}
        <div style={{height: 64}} />
        <div style={{fontSize: 38, fontWeight: 600, letterSpacing: '0.36em', paddingLeft: '0.36em', color: '#FFFFFF', textShadow: SHADOW2,
          opacity: now >= cue.cta_t - 0.03 ? c : 0, transform: `translateY(${((1 - c) * 10).toFixed(1)}px)`}}>DM US</div>
        <div style={{height: 4}} />
        <span style={{display: 'inline-block', position: 'relative', fontSize: 124, fontWeight: 800, letterSpacing: '0.03em', color: ORANGE, lineHeight: 1,
          textShadow: SHADOW2, opacity: now >= cue.word_t - 0.03 ? clamp01((now - cue.word_t + 0.03) / 0.09) : 0,
          transform: `translateY(${((1 - w) * 22).toFixed(1)}px) scale(${(1 + 0.06 * (1 - w)).toFixed(4)})`}}>
          “SPAIN”
          {sk > 0 && sk < 1 && <span aria-hidden style={{position: 'absolute', inset: 0, color: '#FFF4E4', textShadow: 'none', opacity: 0.75,
            WebkitMaskImage: `linear-gradient(105deg, rgba(0,0,0,0) ${s - 14}%, #000 ${s}%, rgba(0,0,0,0) ${s + 14}%)`}}>“SPAIN”</span>}
        </span>
      </div>
      <Lockup t={cue.lockup_t} now={now} y={cue.y + 640} e2a="white" scale={0.86} />
    </>
  );
};

export const FadeOut: React.FC<{t: number; end: number; now: number}> = ({t, end, now}) => {
  if (now < t) return null;
  return <div style={{position: 'absolute', inset: 0, background: '#000', opacity: clamp01((now - t) / (end - t))}} />;
};
