import React from 'react';
import {clamp01, easeOut, FONT_T as FONT, ORANGE, WHITE} from './theme6';

// V006 title system (from V004/V005): words land on the spoken syllable (3-frame fade, short settle), one idea at a time,
// optional letter-spacing drift (distance), optional in-place word swap (PLAYERS -> TEAM on the cut).
export type TW = {text: string; t: number; c?: string; end?: number};
export type TL = {size: number; weight?: number; track?: number; spread?: [number, number, number, number]; words: TW[];
  gap?: number; swap?: {t: number; words: TW[]}};
export type TitleCue = {kind: 'title'; id: string; start: number; end: number; x: number; y: number; align: 'left' | 'center' | 'right';
  lines: TL[]; exit?: number; rise?: number; shadow?: number};

export const TSHADOW = (k = 1) => `0 0.03em ${0.22 * k}em rgba(0,0,0,${0.55 * k}), 0 0.01em 0.05em rgba(0,0,0,${0.5 * k})`;

const Word: React.FC<{w: TW; now: number; size: number; weight: number; track: number; exitP: number; rise: number; shadow: number}> =
  ({w, now, size, weight, track, exitP, rise, shadow}) => {
  const s = w.t - 0.033;
  const st: React.CSSProperties = {display: 'inline-block', fontSize: size, fontWeight: weight, letterSpacing: `${track}em`, whiteSpace: 'pre',
    lineHeight: 0.92};
  if (now < s || (w.end !== undefined && now >= w.end)) return <span style={{...st, opacity: 0}}>{w.text}</span>;
  const a = clamp01((now - s) / 0.1);
  const q = easeOut((now - s) / 0.3);
  const y = (1 - q) * rise * size - exitP * 0.08 * size;
  return <span style={{...st, color: w.c === 'orange' ? ORANGE : WHITE, textShadow: TSHADOW(shadow), opacity: a * (1 - exitP),
    transform: `translateY(${y.toFixed(2)}px)`}}>{w.text}</span>;
};

export const Title6: React.FC<{cue: TitleCue; now: number}> = ({cue, now}) => {
  if (now < cue.start || now >= cue.end) return null;
  const ex = cue.exit ?? 0.16;
  const exitP = clamp01((now - (cue.end - ex)) / ex);
  const jc = cue.align === 'left' ? 'flex-start' : cue.align === 'right' ? 'flex-end' : 'center';
  const left = cue.align === 'left' ? cue.x : cue.align === 'right' ? cue.x - 1040 : cue.x - 520;
  return (
    <div style={{position: 'absolute', left, top: cue.y, width: 1040, fontFamily: FONT}}>
      {cue.lines.map((l, i) => {
        let track = l.track ?? 0;
        if (l.spread) {const [t0, t1, a0, a1] = l.spread; track = a0 + (a1 - a0) * easeOut((now - t0) / (t1 - t0));}
        const words = l.swap && now >= l.swap.t - 0.001 ? l.swap.words : l.words;
        return (
          <div key={i} style={{display: 'flex', justifyContent: jc, alignItems: 'baseline', columnGap: `${0.24 * l.size}px`,
            marginTop: i ? (l.gap ?? 0.04 * l.size) : 0}}>
            {words.map((w, k) => <Word key={`${k}-${w.text}`} w={w} now={now} size={l.size} weight={l.weight ?? 800} track={track}
              exitP={exitP} rise={cue.rise ?? 0.14} shadow={cue.shadow ?? 1} />)}
          </div>
        );
      })}
    </div>
  );
};

export type ScrimCue = {kind: 'scrim'; start: number; end: number; fin?: number; fout?: number; css: string};
export const Scrim: React.FC<{cue: ScrimCue; now: number}> = ({cue, now}) => {
  if (now < cue.start || now >= cue.end) return null;
  const a = Math.min(clamp01((now - cue.start) / (cue.fin ?? 0.2)), clamp01((cue.end - now) / (cue.fout ?? 0.2)));
  return <div style={{position: 'absolute', inset: 0, opacity: a, background: cue.css}} />;
};

// V005: controlled micro-flare on the real swish (light bloom from the rim, no lens-flare template)
export type FlareCue = {kind: 'flare'; t: number; x: number; y: number; r: number; dur: number};
export const Flare: React.FC<{cue: FlareCue; now: number}> = ({cue, now}) => {
  const p = (now - cue.t) / cue.dur;
  if (p < 0 || p > 1) return null;
  const a = p < 0.18 ? p / 0.18 : Math.pow(1 - (p - 0.18) / 0.82, 1.6);
  const r = cue.r * (0.6 + 0.8 * easeOut(p));
  return (
    <>
      <div style={{position: 'absolute', left: cue.x - r, top: cue.y - r, width: 2 * r, height: 2 * r, borderRadius: '50%', opacity: a * 0.85,
        mixBlendMode: 'screen', background: 'radial-gradient(circle, rgba(255,214,160,0.95) 0%, rgba(243,130,15,0.45) 28%, rgba(243,130,15,0.12) 55%, rgba(0,0,0,0) 72%)'}} />
      <div style={{position: 'absolute', left: cue.x - r * 2.2, top: cue.y - 3, width: r * 4.4, height: 6, opacity: a * 0.5, mixBlendMode: 'screen',
        background: 'linear-gradient(90deg, rgba(0,0,0,0) 0%, rgba(255,200,140,0.9) 50%, rgba(0,0,0,0) 100%)', filter: 'blur(2px)'}} />
    </>
  );
};
