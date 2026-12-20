// P07 LIVE GAP STAT (stats visualisation, truthful numbers). Problem: Learn narration talks about distance ("the big stays
// below the screen", "the closeout is late", "space in front of the big") but the picture never quantifies it; abstract
// words, no number to anchor the idea. Solution: a broadcast stat chip whose number is MEASURED from the play itself: the
// floor distance between two players at the current play time (same tracks as the 3D, so it freezes/slows with the edit),
// a 0..maxM bar, and an optional threshold that turns the chip red only when the gap is a defensive error (red rule).
// No invented data: label it with what is measured. Not a floor overlay (no shape on the court) -> outside the 2-overlay budget.
import React from 'react';
import {playerAt, useLearnClock} from './clock';
import type {EpisodeLike} from './clock';
import {C, F, clamp, fade} from './tokens';

export type GapItem = {
  /** GLOBAL seconds */ from: number; to: number;
  a: string; b: string;
  /** e.g. "BIG TO BALL" (what is measured) */ label: string;
  /** bar full scale, m (default 6) */ maxM?: number;
  /** gap > redAbove = red chip (defensive error) */ redAbove?: number;
  /** chip position: top-right (default), top-centre, bottom-left */ corner?: 'tr' | 'tc' | 'bl';
};

export const gapAt = (play: Parameters<typeof playerAt>[0], a: string, b: string, pt: number) => {
  const pa = playerAt(play, a, pt), pb = playerAt(play, b, pt);
  return pa && pb ? Math.hypot(pa[0] - pb[0], pa[1] - pb[1]) : null;
};

export const LiveGap: React.FC<{episode: EpisodeLike; items: GapItem[]}> = ({episode, items}) => {
  const ck = useLearnClock(episode);
  const it = items.find((x) => ck.t >= x.from && ck.t < x.to);
  if (!it) return null;
  const d = gapAt(ck.play, it.a, it.b, ck.pt);
  if (d === null) return null;
  const o = fade(ck.t - it.from, it.to - it.from, 0.3, 0.3);
  const bad = it.redAbove !== undefined && d > it.redAbove;
  const c = bad ? C.red : C.gold;
  const v = ck.W < 1200;
  const pos: React.CSSProperties = it.corner === 'bl' ? {left: 64, bottom: 200} : it.corner === 'tc' ? {left: '50%', top: 46, transform: 'translateX(-50%)'} : {right: v ? 60 : 64, top: v ? 330 : 160};
  return (
    <div data-qc="liveGap" style={{position: 'absolute', ...pos, opacity: o, background: `rgba(${C.navyRgb},0.92)`, border: `3px solid ${c}`, padding: '14px 24px 16px',
      boxShadow: '0 10px 34px rgba(0,0,0,0.45)', minWidth: 300}}>
      <div style={{font: `800 22px/1 ${F.body}`, letterSpacing: 4, color: C.white}}>{it.label}</div>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 10, marginTop: 8}}>
        <div style={{font: `400 92px/1 ${F.display}`, color: c, fontVariantNumeric: 'tabular-nums', minWidth: 150}}>{d.toFixed(1)}</div>
        <div style={{font: `400 44px/1 ${F.display}`, color: C.white}}>M</div>
        {bad && <div style={{font: `800 22px/1 ${F.body}`, color: C.white, background: C.red, padding: '6px 10px', marginLeft: 10, letterSpacing: 3}}>TOO FAR</div>}
      </div>
      <div style={{height: 10, background: 'rgba(255,255,255,0.16)', marginTop: 12, position: 'relative'}}>
        <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${clamp(d / (it.maxM ?? 6)) * 100}%`, background: c}} />
        {it.redAbove !== undefined && <div style={{position: 'absolute', left: `${clamp(it.redAbove / (it.maxM ?? 6)) * 100}%`, top: -5, bottom: -5, width: 3, background: C.white}} />}
      </div>
      <div style={{font: `600 18px/1 ${F.body}`, color: 'rgba(255,255,255,0.7)', letterSpacing: 2, marginTop: 10}}>MEASURED FROM THE PLAY · FLOOR DISTANCE</div>
    </div>
  );
};
