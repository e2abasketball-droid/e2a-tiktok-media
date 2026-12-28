// E2A Graphics Engine V3 · editing layer: TRAINING graphics of the Coaching Lab (V003, 27 Dec 2026). The game world speaks in big Anton titles; the practice court speaks like a coach's sheet:
// small plates that say what the coach does now. One plate at a time, always in the same corner, so the eye never has to look for it.
//   trainingPanel  {label, title, sub?, tone?: 'gold' | 'error' | 'good', x?, y?, size?}   label = what kind of note it is, title = the instruction, sub = one short line of facts
//   drillTitle     {kicker, title, sub?, y?, size?, align?, plate?}   plate = on a navy plate like the panels, for walls that are not plain; name of the drill over the clean court (after the transition) and last words of the film
import React from 'react';
import {go, INK, LINE} from './design';
import {real} from './reel';
import type {LayerProps} from './titles';
import {BODY, DISPLAY, leave} from './titles';

const TONE: Record<string, string> = {gold: INK.gold, error: INK.red, good: '#2FA66A'};

const TrainingPanel: React.FC<LayerProps> = ({a, c}) => {
  const u = c.u, tone = TONE[a.tone ?? 'gold'], out = leave(c), k = a.join ? 1 : go(c.since, 0, 0.34), t = go(c.since, 0.05, 0.36), S = Math.min((a.size ?? 88) * u, ((c.safe.x1 - c.safe.x0) * 0.9 - 70 * u) / real(a.title)), x = a.x !== undefined ? a.x * c.W : c.safe.x0, y = a.y !== undefined ? a.y * c.H : c.safe.y0 + 8 * u;
  return (
    <div style={{position: 'absolute', left: x, top: y, opacity: k * (1 - out), transform: `translateX(${(1 - k) * -28 * u - out * 14 * u}px)`, display: 'flex', background: INK.navy, borderRadius: 8 * u, overflow: 'hidden', boxShadow: `0 ${10 * u}px ${34 * u}px rgba(5,13,31,.28)`}}>
      <div style={{width: 12 * u, background: tone, transform: `scaleY(${t})`, transformOrigin: 'top'}} />
      <div style={{padding: `${18 * u}px ${30 * u}px ${18 * u}px ${24 * u}px`}}>
        <div style={{fontFamily: BODY, fontWeight: 700, fontSize: 34 * u, letterSpacing: '.13em', lineHeight: 1.1, color: a.tone === 'error' ? '#FF9A9D' : INK.goldLight, whiteSpace: 'nowrap'}}>{String(a.label ?? '').toUpperCase()}</div>
        <div style={{overflow: 'hidden', marginTop: 8 * u}}><div style={{fontFamily: DISPLAY, fontSize: S, lineHeight: 1.16, letterSpacing: '.01em', color: INK.white, whiteSpace: 'nowrap', transform: `translateY(${(1 - t) * 100}%)`}}>{String(a.title).toUpperCase()}</div></div>
        {a.sub ? <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 34 * u, letterSpacing: '.05em', lineHeight: 1.2, marginTop: 6 * u, color: 'rgba(250,250,247,.86)', whiteSpace: 'nowrap', opacity: go(c.since, 0.2, 0.4)}}>{String(a.sub).toUpperCase()}</div> : null}
      </div>
    </div>
  );
};

const DrillTitle: React.FC<LayerProps> = ({a, c}) => {
  const P = !!a.plate, u = c.u, out = leave(c), S = Math.min((a.size ?? 150) * u, (c.safe.x1 - c.safe.x0) / real(a.title)), y = a.y !== undefined ? a.y * c.H : c.safe.y0 + 20 * u, k = go(c.since, 0, 0.45), t = go(c.since, 0.1, 0.5);
  return (
    <div style={{position: 'absolute', left: c.safe.x0, top: y, opacity: (P ? k : 1) * (1 - out), color: P ? INK.white : INK.navy, ...(P ? {background: INK.navy, borderRadius: 8 * u, padding: `${22 * u}px ${34 * u}px ${20 * u}px ${30 * u}px`, boxShadow: `0 ${10 * u}px ${34 * u}px rgba(5,13,31,.28)`} : {})}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 16 * u, opacity: k, transform: `translateY(${(1 - k) * 14 * u}px)`}}>
        <div style={{width: 58 * u * k, height: LINE.bold * 1.4 * u, background: INK.gold}} />
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 40 * u, letterSpacing: '.14em', whiteSpace: 'nowrap', color: P ? INK.goldLight : INK.navy}}>{String(a.kicker ?? '').toUpperCase()}</div>
      </div>
      <div style={{overflow: 'hidden', marginTop: 10 * u}}><div style={{fontFamily: DISPLAY, fontSize: S, lineHeight: 1.16, whiteSpace: 'nowrap', transform: `translateY(${(1 - t) * 100}%)`}}>{String(a.title).toUpperCase()}</div></div>
      {a.sub ? <div style={{fontFamily: DISPLAY, fontSize: S * 0.5, lineHeight: 1.2, letterSpacing: '.03em', whiteSpace: 'nowrap', color: P ? INK.gold : '#7A5C17', opacity: go(c.since, 0.25, 0.4)}}>{String(a.sub).toUpperCase()}</div> : null}
    </div>
  );
};

export const TRAINING: Record<string, React.FC<LayerProps>> = {trainingPanel: TrainingPanel, drillTitle: DrillTitle};
