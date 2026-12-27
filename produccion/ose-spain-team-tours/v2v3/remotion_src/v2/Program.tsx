import React from 'react';
import {clamp01, easeOut, FONT, ORANGE} from '../theme';
import {Lockup} from '../Lockup';
import {SHADOW2} from './Word2';

export type ProgramCue = {kind: 'program'; start: number; end: number; t: number[]; lockup_t: number; exit_t: number; y: number;
  lockup_only?: boolean; lockup_y?: number};

const Big: React.FC<{text: string; t: number; now: number; size: number; color: string; exitP: number}> = ({text, t, now, size, color, exitP}) => {
  const s = t - 0.03;
  if (now < s) return <span style={{display: 'inline-block', opacity: 0, fontSize: size, fontWeight: 800}}>{text}</span>;
  const q = easeOut((now - s) / 0.28); const a = clamp01((now - s) / 0.1);
  return <span style={{display: 'inline-block', fontSize: size, fontWeight: 800, color, lineHeight: 0.98, textShadow: SHADOW2,
    letterSpacing: `${(0.06 - 0.03 * q).toFixed(4)}em`, opacity: a * (1 - exitP),
    transform: `translateY(${((1 - q) * 0.16 * size - exitP * 0.05 * size).toFixed(1)}px)`}}>{text}</span>;
};

// "E2A / SPAIN / TEAM TOURS" on the spoken words, then the E2A x OSE BARCELONA lockup (official files only).
export const Program: React.FC<{cue: ProgramCue; now: number}> = ({cue, now}) => {
  if (now < cue.start || now >= cue.end) return null;
  const exitP = clamp01((now - cue.exit_t) / (cue.end - cue.exit_t));
  const dim = easeOut((now - cue.start) / 0.35) * (1 - exitP);
  const k = easeOut((now - cue.t[0] + 0.03) / 0.3);
  if (cue.lockup_only) {
    // V003: the words are painted on the wall in the footage; only the official lockup is added, revealed by a lateral wipe
    const w = easeOut((now - cue.lockup_t + 0.02) / 0.42);
    const ly = cue.lockup_y ?? cue.y + 520;
    if (now < cue.lockup_t - 0.02) return null;
    return (
      <>
        <div style={{position: 'absolute', left: 0, top: ly - 120, width: 1080, height: 520, opacity: w * (1 - exitP),
          background: 'radial-gradient(ellipse 62% 42% at 50% 46%, rgba(0,0,0,0.36) 0%, rgba(0,0,0,0.14) 62%, rgba(0,0,0,0) 100%)'}} />
        <div style={{position: 'absolute', inset: 0, clipPath: `inset(0 ${((1 - w) * 100).toFixed(2)}% 0 0)`}}>
          <Lockup t={cue.lockup_t} now={now} y={ly} e2a="white" exitP={exitP} scale={0.96} />
        </div>
      </>
    );
  }
  return (
    <>
      <div style={{position: 'absolute', inset: 0, opacity: dim,
        background: 'radial-gradient(ellipse 95% 46% at 50% 44%, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0.22) 65%, rgba(0,0,0,0.06) 100%)'}} />
      <div style={{position: 'absolute', top: cue.y, left: 0, width: 1080, textAlign: 'center', fontFamily: FONT}}>
        <div style={{fontSize: 44, fontWeight: 600, letterSpacing: '0.42em', paddingLeft: '0.42em', color: '#FFFFFF', textShadow: SHADOW2,
          opacity: (now >= cue.t[0] - 0.03 ? k : 0) * (1 - exitP), transform: `translateY(${((1 - k) * 10).toFixed(1)}px)`}}>E2A</div>
        <div style={{height: 18}} />
        <Big text="SPAIN" t={cue.t[1]} now={now} size={178} color={ORANGE} exitP={exitP} />
        <div style={{display: 'flex', justifyContent: 'center', columnGap: 26, marginTop: 4}}>
          <Big text="TEAM" t={cue.t[2]} now={now} size={108} color="#FFFFFF" exitP={exitP} />
          <Big text="TOURS" t={cue.t[3]} now={now} size={108} color="#FFFFFF" exitP={exitP} />
        </div>
      </div>
      <Lockup t={cue.lockup_t} now={now} y={cue.y + 520} e2a="white" exitP={exitP} scale={0.96} />
    </>
  );
};
