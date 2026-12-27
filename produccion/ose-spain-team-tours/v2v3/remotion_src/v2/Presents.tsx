import React from 'react';
import {Img, staticFile} from 'remotion';
import {clamp01, easeOut, FONT} from '../theme';
import {SHADOW2} from './Word2';

export type PresentsCue = {kind: 'presents'; start: number; end: number; word_t: number; exit_t: number; y: number};

// Intro: official 2026 E2A logo (prominent) + PRESENTS (smaller). White, no plate: the action stays visible.
export const Presents: React.FC<{cue: PresentsCue; now: number}> = ({cue, now}) => {
  if (now < cue.start || now >= cue.end) return null;
  const a = easeOut((now - cue.start) / 0.32);
  const sc = 1.07 - 0.07 * easeOut((now - cue.start) / 0.9);
  const w = easeOut((now - cue.word_t) / 0.45);
  const exitP = clamp01((now - cue.exit_t) / (cue.end - cue.exit_t));
  const op = 1 - exitP;
  const H = 330, Wd = H * 897 / 773;
  return (
    <>
      <div style={{position: 'absolute', inset: 0, opacity: a * op,
        background: `radial-gradient(ellipse 78% 34% at 50% ${((cue.y + 40) / 19.2).toFixed(1)}%, rgba(0,0,0,0.58) 0%, rgba(0,0,0,0.34) 60%, rgba(0,0,0,0.2) 100%)`}} />
      <div style={{position: 'absolute', top: cue.y - H / 2, left: 540 - Wd / 2, width: Wd, height: H, opacity: a * op,
        transform: `scale(${(sc + exitP * 0.03).toFixed(4)})`}}>
        <Img src={staticFile('logos/e2a_logo_2026_white.png')} style={{width: Wd, height: H, filter: 'drop-shadow(0 6px 22px rgba(0,0,0,0.5))'}} />
      </div>
      <div style={{position: 'absolute', top: cue.y + H / 2 + 26, left: 0, width: 1080, textAlign: 'center', fontFamily: FONT,
        fontSize: 46, fontWeight: 600, color: '#FFFFFF', textShadow: SHADOW2, opacity: (now >= cue.word_t - 0.02 ? w : 0) * op,
        letterSpacing: `${(0.78 - 0.3 * w).toFixed(3)}em`, paddingLeft: `${(0.78 - 0.3 * w).toFixed(3)}em`}}>PRESENTS</div>
    </>
  );
};
