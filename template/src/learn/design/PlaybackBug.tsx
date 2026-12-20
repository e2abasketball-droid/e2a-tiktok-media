// P08 PLAYBACK-STATE BUG (comprehension, broadcast grammar). Problem: Learn edits mix real time, slow motion, freezes and
// rewinds (remap), but the viewer only learns it when the narration says so, or from a hand-placed badge (004: 13 badges, some
// reading "FREEZE" / "REPLAY · SLOW MOTION"). Solution: a broadcast-style state pill computed from the remap slope
// (play seconds per real second): SLOW MOTION / FREEZE (< 0.1x, the crawl Learn uses as a freeze) / REWIND, hidden at real time. States are decided by majority over a
// +-0.25 s window so ease-in/out ramps do not flicker. Sits bottom-centre above the progress line, away from badges/tags.
import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {clockAt, layoutShots} from './clock';
import type {EpisodeLike} from './clock';
import {C, F, clamp} from './tokens';

export type PlayState = 'real' | 'slow' | 'freeze' | 'rewind' | 'fast';
export const stateOf = (speed: number): PlayState =>
  Math.abs(speed) < 0.1 ? 'freeze' : speed < -0.05 ? 'rewind' : speed < 0.8 ? 'slow' : speed > 1.35 ? 'fast' : 'real';

/** majority state over 5 samples in [t-0.25, t+0.25] within the same shot */
export const stableState = (ep: EpisodeLike, laid: ReturnType<typeof layoutShots>, t: number): PlayState => {
  const here = clockAt(ep, laid, t);
  const votes: Record<string, number> = {};
  for (let k = -2; k <= 2; k++) {
    const tt = clamp(t + k * 0.125, here.laid.start, here.laid.end - 1e-3);
    const s = stateOf(clockAt(ep, laid, tt).speed);
    votes[s] = (votes[s] ?? 0) + 1;
  }
  return Object.entries(votes).sort((a, b) => b[1] - a[1])[0][0] as PlayState;
};

const LABEL: Record<PlayState, string> = {real: '', slow: 'SLOW MOTION', freeze: 'FREEZE', rewind: 'REWIND', fast: 'FAST FORWARD'};

export const PlaybackBug: React.FC<{episode: EpisodeLike; bottom?: number; hideFreeze?: boolean}> = ({episode, bottom, hideFreeze}) => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const laid = React.useMemo(() => layoutShots(episode), [episode]);
  const t = frame / fps;
  const s = stableState(episode, laid, t);
  // 0.2 s fade: compare with the state 0.2 s ago / ahead
  const prev = stableState(episode, laid, Math.max(0, t - 0.2)), next = stableState(episode, laid, t + 0.2);
  if (s === 'real' || (hideFreeze && s === 'freeze')) return null;
  const o = prev !== s && next !== s ? 0.5 : 1;
  const v = width < 1200;
  const icon = s === 'freeze' ? (
    <svg width={22} height={22} viewBox="0 0 22 22"><rect x={3} y={2} width={6} height={18} fill={C.navy} /><rect x={13} y={2} width={6} height={18} fill={C.navy} /></svg>
  ) : s === 'rewind' ? (
    <svg width={26} height={22} viewBox="0 0 26 22"><path d="M12 2 L2 11 L12 20 Z M24 2 L14 11 L24 20 Z" fill={C.navy} /></svg>
  ) : (
    <svg width={26} height={22} viewBox="0 0 26 22"><path d="M4 2 L16 11 L4 20 Z" fill={C.navy} /><rect x={18} y={2} width={4} height={18} fill={C.navy} opacity={s === 'slow' ? 0.0 : 1} /></svg>
  );
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: bottom ?? (v ? 1560 : 28), display: 'flex', justifyContent: 'center', opacity: o}}>
      <div data-qc="playback" style={{display: 'flex', alignItems: 'stretch', boxShadow: '0 6px 22px rgba(0,0,0,0.4)'}}>
        <div style={{background: C.gold, width: 52, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{icon}</div>
        <div style={{background: `rgba(${C.navyRgb},0.92)`, color: C.white, font: `800 ${v ? 30 : 26}px/1 ${F.body}`, letterSpacing: 6, padding: '12px 20px 11px'}}>{LABEL[s]}</div>
      </div>
    </div>
  );
};
