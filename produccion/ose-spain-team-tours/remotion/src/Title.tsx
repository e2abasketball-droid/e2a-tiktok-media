import React from 'react';
import {TitleCue} from './types';
import {clamp01, easeOut, FONT, ORANGE, SHADOW} from './theme';
import {Lockup} from './Lockup';

const Reveal: React.FC<{text: string; t: number; now: number; size: number; color: string; track0: number; track1: number; exitP: number; sheen?: boolean}> =
  ({text, t, now, size, color, track0, track1, exitP, sheen}) => {
  const s = t - 0.06;
  const p = easeOut((now - s) / 0.42);
  if (now < s) return <span style={{opacity: 0, fontSize: size, fontWeight: 800}}>{text}</span>;
  const clip = `inset(${((1 - p) * 100).toFixed(1)}% -10% -10% -10%)`;
  const sk = clamp01((now - s - 0.5) / 0.7);
  const c = -25 + sk * 150;
  return (
    <span style={{display: 'inline-block', position: 'relative', fontSize: size, fontWeight: 800, color, lineHeight: 0.95,
      letterSpacing: `${(track0 + (track1 - track0) * p).toFixed(4)}em`, textShadow: SHADOW, clipPath: clip,
      transform: `translateY(${((1 - p) * 0.25 * size - exitP * 0.05 * size).toFixed(1)}px)`, opacity: 1 - exitP,
      filter: exitP > 0 ? `blur(${(exitP * 6).toFixed(2)}px)` : undefined}}>
      {text}
      {sheen && sk > 0 && sk < 1 && (
        <span aria-hidden style={{position: 'absolute', inset: 0, color: '#FFF4E4', textShadow: 'none', opacity: 0.7,
          WebkitMaskImage: `linear-gradient(105deg, rgba(0,0,0,0) ${c - 14}%, #000 ${c}%, rgba(0,0,0,0) ${c + 14}%)`}}>{text}</span>
      )}
    </span>
  );
};

export const Title: React.FC<{cue: TitleCue; now: number; e2a: 'white' | 'color'}> = ({cue, now, e2a}) => {
  if (now < cue.start || now >= cue.end) return null;
  const exitP = clamp01((now - cue.exit_t) / (cue.end - cue.exit_t));
  const dark = easeOut((now - cue.start) / 0.4) * (1 - exitP * 0.0);
  const k = cue.kicker;
  const kp = easeOut((now - k.t + 0.05) / 0.4);
  const ruleP = easeOut((now - cue.lockup_t + 0.18) / 0.45);
  return (
    <>
      <div style={{position: 'absolute', inset: 0, opacity: dark,
        background: 'radial-gradient(ellipse 85% 60% at 50% 46%, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0.55) 60%, rgba(0,0,0,0.72) 100%)'}} />
      <div style={{position: 'absolute', top: 560, left: 0, width: 1080, textAlign: 'center', fontFamily: FONT}}>
        <div style={{fontSize: 42, fontWeight: 600, letterSpacing: '0.42em', paddingLeft: '0.42em', color: '#FFFFFF', textShadow: SHADOW,
          opacity: (now >= k.t - 0.05 ? kp : 0) * (1 - exitP), filter: `blur(${((1 - kp) * 6 + exitP * 6).toFixed(2)}px)`,
          transform: `translateY(${((1 - kp) * 10).toFixed(1)}px)`}}>E2A</div>
        <div style={{height: 22}} />
        <div><Reveal text={cue.words[0].text} t={cue.words[0].t} now={now} size={176} color={ORANGE} track0={0.16} track1={0.035} exitP={exitP} sheen /></div>
        <div style={{display: 'flex', justifyContent: 'center', columnGap: 26, marginTop: 6}}>
          <Reveal text={cue.words[1].text} t={cue.words[1].t} now={now} size={106} color="#FFFFFF" track0={0.12} track1={0.03} exitP={exitP} />
          <Reveal text={cue.words[2].text} t={cue.words[2].t} now={now} size={106} color="#FFFFFF" track0={0.12} track1={0.03} exitP={exitP} />
        </div>
        <div style={{margin: '46px auto 0', width: 150 * ruleP, height: 2, background: 'rgba(255,255,255,0.75)', opacity: 1 - exitP}} />
      </div>
      <Lockup t={cue.lockup_t} now={now} y={1105} e2a={e2a} exitP={exitP} />
    </>
  );
};
