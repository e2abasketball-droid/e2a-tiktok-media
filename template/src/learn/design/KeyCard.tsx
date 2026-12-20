// P06 KEY-POINT CARD v2 (comprehension, legibility). Problem: the Learn 'point' panel lists up to 4 items in Inter 600 34 px
// with equal weight; when the 3rd point appears the eye cannot tell which one the narrator is on, and 34 px = 6.9 CSS px
// inline on a phone. Solution: same 'point' data; numbered rows, the CURRENT row (latest revealed) at full white with a gold
// number block, previous rows dimmed to 62 % with a check, Anton heading, 40 px body, "2/3" counter. Replaces 'point'.
import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import type {LearnItem} from '../E2ALearn';
import {C, F, easeOut, fade, toneColor} from './tokens';

type Pt = Extract<LearnItem, {type: 'point'}>;
export type KeyCardOpts = {width?: number; size?: number; layout?: 'h' | 'v'};

export const KeyCard: React.FC<{items: LearnItem[]; opts?: KeyCardOpts}> = ({items, opts = {}}) => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const t = frame / fps;
  const v = (opts.layout ?? (width < 1200 ? 'v' : 'h')) === 'v';
  const live = items.filter((s): s is Pt => s.type === 'point' && t >= s.from && t < s.to);
  const size = opts.size ?? (v ? 44 : 40);
  return (
    <>
      {live.map((s, i) => {
        const age = t - s.from, dur = s.to - s.from;
        const o = fade(age, dur, 0.4, 0.35);
        const right = (s.side ?? 'right') === 'right';
        const shown = s.items.filter((it) => t >= it.at);
        const curK = shown.length - 1;
        const pos: React.CSSProperties = v ? {left: 60, right: 60, bottom: 640} : {[right ? 'right' : 'left']: 64, top: 160, width: opts.width ?? 600};
        return (
          <div key={i} data-qc="keyCard" style={{position: 'absolute', ...pos, opacity: o, transform: `translateX(${(1 - easeOut(age / 0.45)) * (right ? 40 : -40)}px)`}}>
            <div style={{background: `rgba(${C.navyRgb},0.92)`, borderTop: `5px solid ${C.gold}`, padding: '26px 30px 12px', boxShadow: '0 12px 40px rgba(0,0,0,0.4)'}}>
              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 18, marginBottom: 18}}>
                <div style={{font: `400 ${Math.round(size * 1.05)}px/1.05 ${F.display}`, color: C.gold, letterSpacing: 1.5, textTransform: 'uppercase', flex: 1}}>{s.heading}</div>
                {s.items.length > 1 && <div style={{font: `800 24px/1 ${F.body}`, color: 'rgba(255,255,255,0.8)', letterSpacing: 2, fontVariantNumeric: 'tabular-nums', flex: 'none'}}>{Math.max(0, curK + 1)}/{s.items.length}</div>}
              </div>
              {s.items.map((it, k) => {
                const a = t - it.at;
                if (a < 0) return null;
                const u = easeOut(a / 0.35);
                const now = k === curK;
                const c = toneColor(it.tone);
                return (
                  <div key={k} style={{display: 'flex', gap: 18, alignItems: 'flex-start', marginBottom: 16, opacity: (now ? 1 : 0.62) * u, transform: `translateY(${(1 - u) * 12}px)`}}>
                    <div style={{width: size * 1.1, height: size * 1.1, flex: 'none', display: 'flex', alignItems: 'center', justifyContent: 'center',
                      background: now ? c : 'transparent', border: `3px solid ${c}`, boxSizing: 'border-box', font: `400 ${Math.round(size * 0.75)}px/1 ${F.display}`, color: now ? (it.tone === 'white' ? C.navy : it.tone === 'red' ? C.white : C.navy) : c}}>
                      {now ? k + 1 : (
                        <svg width={size * 0.6} height={size * 0.6} viewBox="0 0 20 20"><path d="M3 11 L8 16 L17 5" stroke={c} strokeWidth={3.2} fill="none" /></svg>
                      )}
                    </div>
                    <div style={{font: `${now ? 700 : 600} ${size}px/1.2 ${F.body}`, color: C.white}}>{it.text}</div>
                  </div>
                );
              })}
            </div>
          </div>
        );
      })}
    </>
  );
};
