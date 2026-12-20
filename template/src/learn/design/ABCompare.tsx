// P04 A/B TACTICAL COMPARISON (tactical comparisons). Problem: "right way vs wrong way" is taught sequentially in Learn
// (MISTAKE clip, then THE RIGHT WAY clip, 6-10 s apart), so the learner must remember clip A while watching clip B; the 2D
// 'diagram' panels compare side by side but lose the 3D picture. Solution: two LIVE 3D views of the same moment side by side on
// one clock (the engine's existing `split` with dir 'h' + brand seam, built by transforms.splitShot) plus this chrome: a label
// plate per side (A gold = correct, B red = the error), a gold centre seam with "SAME MOMENT" tab, and an optional verdict line.
import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {C, F, easeOut, fade, toneColor} from './tokens';
import type {Tone} from './tokens';

export type ABSide = {label: string; sub?: string; tone?: Tone};
export type ABItem = {/** GLOBAL s */ from: number; to: number; left: ABSide; right: ABSide; ratio?: number; verdict?: string; verdictAt?: number};

const Plate: React.FC<{s: ABSide; x: number; w: number; age: number; k: number}> = ({s, x, w, age, k}) => {
  const c = toneColor(s.tone);
  const u = easeOut((age - 0.12 * k) / 0.4);
  return (
    <div style={{position: 'absolute', left: x, width: w, top: 40, display: 'flex', justifyContent: 'center', opacity: u, transform: `translateY(${(1 - u) * -16}px)`}}>
      <div data-qc="abPlate" style={{display: 'flex', alignItems: 'stretch', boxShadow: '0 8px 28px rgba(0,0,0,0.45)'}}>
        <div style={{background: c, width: 58, display: 'flex', alignItems: 'center', justifyContent: 'center', font: `400 44px/1 ${F.display}`, color: s.tone === 'red' ? C.white : C.navy}}>{k === 0 ? 'A' : 'B'}</div>
        <div style={{background: `rgba(${C.navyRgb},0.93)`, padding: '12px 24px 10px'}}>
          <div style={{font: `400 48px/1 ${F.display}`, color: C.white, letterSpacing: 2}}>{s.label}</div>
          {s.sub && <div style={{font: `800 22px/1.2 ${F.body}`, color: s.tone === 'red' ? '#FF8F84' : c, letterSpacing: 3, marginTop: 6, textTransform: 'uppercase'}}>{s.sub}</div>}
        </div>
      </div>
    </div>
  );
};

export const ABCompare: React.FC<{items: ABItem[]}> = ({items}) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const t = frame / fps;
  const it = items.find((x) => t >= x.from && t < x.to);
  if (!it) return null;
  const age = t - it.from, dur = it.to - it.from;
  const o = fade(age, dur, 0.25, 0.25);
  const xm = Math.round(width * (it.ratio ?? 0.5));
  const va = it.verdictAt !== undefined ? easeOut((t - it.verdictAt) / 0.4) : 0;
  return (
    <div style={{position: 'absolute', inset: 0, opacity: o}}>
      <div style={{position: 'absolute', left: xm - 3, top: 0, width: 6, height, background: C.gold}} />
      <div style={{position: 'absolute', left: xm, top: height / 2, transform: 'translate(-50%,-50%)', background: C.gold, color: C.navy, font: `800 18px/1 ${F.body}`,
        letterSpacing: 3, padding: '10px 10px', writingMode: 'vertical-rl'}}>SAME MOMENT</div>
      <Plate s={it.left} x={0} w={xm} age={age} k={0} />
      <Plate s={it.right} x={xm} w={width - xm} age={age} k={1} />
      {it.verdict && va > 0.001 && (
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 104, display: 'flex', justifyContent: 'center', opacity: va}}>
          <div style={{background: `rgba(${C.navyRgb},0.94)`, borderLeft: `10px solid ${C.gold}`, padding: '16px 30px 13px', font: `400 58px/1 ${F.display}`, color: C.white, letterSpacing: 2}}>{it.verdict}</div>
        </div>
      )}
    </div>
  );
};
