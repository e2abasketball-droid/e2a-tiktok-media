// P01 PHONE CAPTION (legibility, mobile). Problem: the Learn caption is Anton 46 px on a 1920 frame = 9.3 CSS px when the
// 16:9 video plays inline in a portrait feed (390 px wide) and its sub-line (Inter 22 px) = 4.5 px: unreadable.
// Solution: same caption data (LearnItem 'caption'), drawn at a phone-first size with auto-fit and structural colour: the
// segments a script separates with " · " alternate white / gold so a two-idea caption reads as two ideas.
// Opt-in: render it and hide 'caption' from LearnLayer (E2ALearnDesign does this with design.caption).
import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import type {LearnItem} from '../E2ALearn';
import {C, F, clamp, easeOut, fade, toneColor} from './tokens';

type Cap = Extract<LearnItem, {type: 'caption'}>;
export type PhoneCaptionOpts = {
  /** max display size in composition px (default 68 on 16:9, 76 on 9:16) */ size?: number;
  /** min size the auto-fit may shrink to (default 54) */ minSize?: number;
  /** max width in composition px (default 1640 / 980) */ maxWidth?: number;
  /** distance from the bottom edge (default 104 on 16:9, 470 on 9:16 = above the IG/TikTok action rail) */ bottom?: number;
  /** alternate white/gold on " · " segments (default true) */ segments?: boolean;
  layout?: 'h' | 'v';
};

/** Anton average advance ~0.47 em for caps (measured on the bundled woff2: "ONE SCREEN · TWO DEFENDERS" 46 px = 610 px) */
export const antonWidth = (text: string, size: number) => text.length * size * 0.47;

/** deterministic auto-fit: the largest size in [minSize, size] whose single line fits maxWidth; else 2 lines at minSize */
export const fitCaption = (text: string, size: number, minSize: number, maxWidth: number) => {
  const s = clamp(maxWidth / Math.max(1, antonWidth(text, 1)), minSize, size);
  return {size: Math.floor(s), lines: antonWidth(text, s) > maxWidth ? 2 : 1};
};

export const PhoneCaption: React.FC<{items: LearnItem[]; opts?: PhoneCaptionOpts}> = ({items, opts = {}}) => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const t = frame / fps;
  const v = (opts.layout ?? (width < 1200 ? 'v' : 'h')) === 'v';
  const size = opts.size ?? (v ? 76 : 68);
  const maxW = opts.maxWidth ?? (v ? 980 : 1640);
  const live = items.filter((s): s is Cap => s.type === 'caption' && t >= s.from && t < s.to);
  return (
    <>
      {live.map((s, i) => {
        const age = t - s.from, dur = s.to - s.from;
        const o = fade(age, dur, 0.25, 0.25);
        const c = toneColor(s.tone);
        const fit = fitCaption(s.text, size, opts.minSize ?? 54, maxW - 60);
        const segs = (opts.segments ?? true) ? s.text.split(' · ') : [s.text];
        return (
          <div key={i} style={{position: 'absolute', left: 0, right: 0, bottom: opts.bottom ?? (v ? 470 : 104), display: 'flex', justifyContent: 'center', opacity: o,
            transform: `translateY(${(1 - easeOut(age / 0.3)) * 18}px)`}}>
            <div data-qc="caption" style={{maxWidth: maxW, display: 'flex', alignItems: 'stretch', boxShadow: '0 10px 34px rgba(0,0,0,0.45)'}}>
              <div style={{width: 10, background: c, flex: 'none'}} />
              <div style={{background: `rgba(${C.navyRgb},0.93)`, padding: `${Math.round(fit.size * 0.26)}px ${Math.round(fit.size * 0.5)}px ${Math.round(fit.size * 0.22)}px`, textAlign: v ? 'center' : 'left'}}>
                <div style={{font: `400 ${fit.size}px/1.08 ${F.display}`, letterSpacing: 1.5, color: C.white}}>
                  {segs.map((g, k) => (
                    <span key={k}>
                      {k > 0 && <span style={{color: 'rgba(255,255,255,0.45)'}}> · </span>}
                      <span style={{color: k % 2 === 1 ? C.gold : C.white}}>{g}</span>
                    </span>
                  ))}
                </div>
                {s.sub && <div style={{font: `800 ${v ? 34 : 32}px/1.2 ${F.body}`, color: s.tone === 'red' ? '#FF8F84' : c, letterSpacing: 2.5, marginTop: 10, textTransform: 'uppercase'}}>{s.sub}</div>}
              </div>
            </div>
          </div>
        );
      })}
    </>
  );
};
