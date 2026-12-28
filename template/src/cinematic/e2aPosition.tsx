// E2A "MASTER YOUR POSITION" series kit (2026-12-18, EP01 The Point Guard). Reusable, opt-in overlays for E2ACinematic:
//   DecisionPhase  SCAN · READ · EXECUTE: the three phases of a good decision (owner brief §25). One phase is active (gold),
//                  the others dim; a gold rule runs under the active one. Meant to sit inside the game, small, above the action.
//   ShotClock      a broadcast-style shot clock (navy plate, gold digits) counting down in EDIT time (owner brief §7)
//   SeriesBadge    MASTER YOUR POSITION · EP0n + the position number in a gold ring (series identity, owner brief §30)
// Nothing here is episode-specific: every text, number and time comes from props. Without the props nothing is drawn.
import React from 'react';
import {interpolate, Easing} from 'remotion';

const GOLD = '#C9A24D', NAVY = '#0B1C3D', WHITE = '#FFFFFF';
const BODY = 'Inter, Helvetica, Arial, sans-serif';
const DISPLAY = 'Anton, Impact, sans-serif';
const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ramp = (t: number, a: number, b: number, fi = 0.2, fo = 0.2) =>
  Math.min(interpolate(t, [a, a + fi], [0, 1], cl), interpolate(t, [b - fo, b], [1, 0], cl));

export type Phase = {from: number; to: number; active: 0 | 1 | 2; y?: number; labels?: [string, string, string]};
export type Clock = {from: number; to: number; start: number; rate?: number; x?: number; y?: number; label?: string; warn?: number};
export type Badge = {from: number; to: number; series?: string; ep: string; num: string; pos: string; y?: number; scrim?: boolean};

export const DecisionPhase: React.FC<{p: Phase; t: number; W: number}> = ({p, t, W}) => {
  const L = p.labels ?? ['SCAN', 'READ', 'EXECUTE'];
  const o = ramp(t, p.from, p.to, 0.18, 0.18);
  const k = interpolate(t, [p.from, p.from + 0.35], [0, 1], {...cl, easing: Easing.out(Easing.cubic)});
  const w = 215, gap = 30, total = 3 * w + 2 * gap, x0 = (W - total) / 2;
  return (
    <div style={{position: 'absolute', top: p.y ?? 395, left: 0, width: W, height: 70, opacity: o}}>
      <div style={{position: 'absolute', left: x0 - 30, width: total + 60, top: -12, height: 72, borderRadius: 36, background: 'rgba(11,28,61,0.82)',
        border: '1px solid rgba(201,162,77,0.45)', boxShadow: '0 6px 20px rgba(0,0,0,0.35)'}} />
      {L.map((s, i) => {
        const on = i === p.active;
        const done = i < p.active;
        return (
          <div key={i} style={{position: 'absolute', left: x0 + i * (w + gap), width: w, top: (1 - k) * 10, textAlign: 'center'}}>
            <div style={{fontFamily: BODY, fontWeight: 800, fontSize: on ? 30 : 24, letterSpacing: on ? 7 : 5, color: on ? GOLD : done ? 'rgba(255,255,255,0.78)' : 'rgba(255,255,255,0.45)',
              textShadow: '0 2px 10px rgba(0,0,0,0.65)', lineHeight: '40px'}}>{s}</div>
            <div style={{height: on ? 4 : 2, margin: '6px auto 0', width: on ? w * interpolate(t, [p.from + 0.1, p.from + 0.5], [0.2, 1], cl) : w * 0.5,
              background: on ? GOLD : 'rgba(255,255,255,0.35)', borderRadius: 2}} />
          </div>
        );
      })}
      {[0, 1].map((i) => (
        <div key={i} style={{position: 'absolute', left: x0 + (i + 1) * (w + gap) - gap / 2 - 4, top: 16, width: 8, height: 8, borderRadius: 4, background: 'rgba(255,255,255,0.55)'}} />
      ))}
    </div>
  );
};

export const ShotClock: React.FC<{c: Clock; t: number}> = ({c, t}) => {
  const o = ramp(t, c.from, c.to, 0.2, 0.2);
  const v = Math.max(0, c.start - (t - c.from) * (c.rate ?? 1));
  const n = Math.ceil(v - 1e-6);
  const warn = n <= (c.warn ?? 5);
  const k = interpolate(t, [c.from, c.from + 0.3], [0, 1], {...cl, easing: Easing.out(Easing.back(1.4))});
  return (
    <div style={{position: 'absolute', left: c.x ?? 760, top: c.y ?? 430, opacity: o, transform: `scale(${0.85 + 0.15 * k})`, transformOrigin: 'left top'}}>
      <div style={{background: 'rgba(11,28,61,0.9)', border: `2px solid ${GOLD}`, borderRadius: 10, padding: '6px 18px 8px', textAlign: 'center', boxShadow: '0 6px 22px rgba(0,0,0,0.45)'}}>
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 17, letterSpacing: 4, color: 'rgba(255,255,255,0.8)'}}>{c.label ?? 'SHOT CLOCK'}</div>
        <div style={{fontFamily: DISPLAY, fontSize: 78, lineHeight: '84px', color: warn ? '#E5483A' : GOLD, fontVariantNumeric: 'tabular-nums'}}>{n}</div>
      </div>
    </div>
  );
};

export const SeriesBadge: React.FC<{b: Badge; t: number; W: number}> = ({b, t, W}) => {
  const o = ramp(t, b.from, b.to, 0.25, 0.25);
  const k = interpolate(t, [b.from, b.from + 0.45], [0, 1], {...cl, easing: Easing.out(Easing.cubic)});
  return (
    <>
    {b.scrim ? <div style={{position: 'absolute', left: 0, top: 0, width: W, height: 1920, opacity: o,
      background: 'linear-gradient(180deg, rgba(11,28,61,0) 30%, rgba(11,28,61,0.72) 48%, rgba(6,14,32,0.9) 100%)'}} /> : null}
    <div style={{position: 'absolute', top: b.y ?? 120, left: 0, width: W, textAlign: 'center', opacity: o}}>
      <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 24, letterSpacing: 9, color: 'rgba(255,255,255,0.85)', textShadow: '0 2px 10px rgba(0,0,0,0.6)'}}>
        {(b.series ?? 'MASTER YOUR POSITION') + ' · ' + b.ep}
      </div>
      <div style={{display: 'inline-flex', alignItems: 'center', gap: 22, marginTop: 14, transform: `translateY(${(1 - k) * 16}px)`}}>
        <div style={{width: 70, height: 70, borderRadius: 35, border: `4px solid ${GOLD}`, background: 'rgba(11,28,61,0.85)', fontFamily: DISPLAY, fontSize: 44, lineHeight: '64px', color: WHITE}}>{b.num}</div>
        <div style={{fontFamily: DISPLAY, fontSize: 64, letterSpacing: 2, color: WHITE, textShadow: '0 6px 22px rgba(0,0,0,0.55)'}}>{b.pos}</div>
      </div>
      <div style={{height: 4, width: 160 * k, background: GOLD, margin: '12px auto 0'}} />
    </div>
    </>
  );
};

export const PositionKit: React.FC<{phases?: Phase[]; clocks?: Clock[]; badges?: Badge[]; t: number; W: number}> = ({phases, clocks, badges, t, W}) => (
  <>
    {(phases ?? []).map((p, i) => (t >= p.from && t < p.to ? <DecisionPhase key={'p' + i} p={p} t={t} W={W} /> : null))}
    {(clocks ?? []).map((c, i) => (t >= c.from && t < c.to ? <ShotClock key={'c' + i} c={c} t={t} /> : null))}
    {(badges ?? []).map((b, i) => (t >= b.from && t < b.to ? <SeriesBadge key={'b' + i} b={b} t={t} W={W} /> : null))}
  </>
);
