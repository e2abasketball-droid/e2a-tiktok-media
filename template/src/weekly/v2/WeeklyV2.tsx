// E2A Weekly V2 (EP001 V002 redesign, 22 Dec 2026) — photography first, connected stories (no 01/08 numbering),
// stats timed to the spoken word, a transition library (0.15–0.40 s, never black, never the same twice in a row),
// minimal white subtitles with gold names/numbers, discreet progress line and series bug.
// Data in, video out: props from tools/weekly/build_episode.py (episode.src.json anchored to the STT words).
import React from 'react';
import {AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, DISPLAY, BODY, W, H, clamp01, prog, easeOut, easeInOut} from '../kit';
import {LOGO, LOGO_ASPECT} from '../../brand';
import {PhotoLayer, PhotoTag, Mosaic, Slot} from './photo';
import {FX, Fx} from './fx';

export type WeeklyV2Props = {episode: any; fps: number; durationSec: number; voiceEnd: number; stories: any[]; shots: any[];
  overlays: any[]; captions: any[]; assets: {photos: Record<string, Slot>}};

// ---------------------------------------------------------------- transitions (entry of the incoming shot)
export const TRANSITIONS = ['cut', 'whip', 'wipe', 'iris', 'push', 'slice', 'flash', 'zoom'] as const;
const trStyle = (tr: string, p: number, dir = 1): {style: React.CSSProperties; over?: React.ReactNode} => {
  const e = easeInOut(p);
  switch (tr) {
    case 'whip':   // fast horizontal slide with motion smear
      return {style: {transform: `translateX(${(1 - e) * W * dir}px)`, filter: `blur(${Math.sin(Math.PI * p) * 14}px)`}};
    case 'wipe':   // diagonal mask wipe
      return {style: {clipPath: `polygon(${-40 + e * 180}% 0, ${-40 + e * 180 + 40}% 0, ${-40 + e * 180}% 100%, ${-80 + e * 180}% 100%, -80% 100%, -80% 0)`}};
    case 'iris':   // circular reveal from the subject
      return {style: {clipPath: `circle(${e * 130}% at 50% 42%)`}};
    case 'push':   // vertical push (previous shot is pushed up by the overlay below)
      return {style: {transform: `translateY(${(1 - e) * H}px)`}};
    case 'slice':  // three horizontal bars
      return {style: {clipPath: `polygon(0 0, ${e * 100}% 0, ${e * 100}% 33.3%, 0 33.3%, 0 33.3%, ${Math.max(0, e * 120 - 20)}% 33.3%,
        ${Math.max(0, e * 120 - 20)}% 66.6%, 0 66.6%, 0 66.6%, ${Math.max(0, e * 140 - 40)}% 66.6%, ${Math.max(0, e * 140 - 40)}% 100%, 0 100%)`}};
    case 'flash':  // short white flash over a hard cut (3–4 frames)
      return {style: {}, over: <AbsoluteFill style={{background: '#fff', opacity: 0.85 * (1 - p)}} />};
    case 'zoom':   // scale-in cut with a brief blur
      return {style: {transform: `scale(${1.12 - 0.12 * e})`, filter: `blur(${(1 - e) * 10}px)`, opacity: Math.min(1, p * 2.2)}};
    default:
      return {style: {}};
  }
};

// ---------------------------------------------------------------- shot types
const PhotoShot: React.FC<{s: any; p: WeeklyV2Props; t: number}> = ({s, p, t}) => {
  const len = s.end - s.start; const tl = t - s.start;
  const slots = p.assets.photos;
  return (
    <>
      <PhotoLayer spec={s.photo} slots={slots} t={tl} len={len} accent={s.accent ?? C.gold} />
      <PhotoTag slot={slots[s.photo.slot]} t={tl} />
    </>
  );
};

const IdentShot: React.FC<{s: any; p: WeeklyV2Props; t: number}> = ({s, p, t}) => {
  const tl = t - s.start;
  const tp = prog(tl, 0.18, 0.42);
  return (
    <>
      <Mosaic ids={s.ids} slots={p.assets.photos} t={tl} accent={C.gold} stagger={0.05} cols={2} />
      <AbsoluteFill style={{background: `linear-gradient(180deg, rgba(6,18,42,0.2), rgba(6,18,42,0.78) 45%, rgba(6,18,42,0.78) 60%, rgba(6,18,42,0.2))`, opacity: tp}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 690, textAlign: 'center', opacity: tp, transform: `scale(${0.94 + 0.06 * tp})`}}>
        <div style={{fontFamily: DISPLAY, fontSize: 190, lineHeight: 0.92, color: C.white}}><span style={{color: C.gold}}>E2A</span> WEEKLY</div>
        <div style={{height: 6, width: 520 * prog(tl, 0.3, 0.6), background: C.gold, margin: '18px auto'}} />
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 34, letterSpacing: 8, color: C.white}}>{p.episode.period}</div>
      </div>
    </>
  );
};

const CloseShot: React.FC<{s: any; p: WeeklyV2Props; t: number}> = ({s, p, t}) => {
  const tl = t - s.start;
  const ctaAt = (s.ctaAt ?? s.start + 1) - s.start;
  const lp = prog(tl, ctaAt - 0.1, ctaAt + 0.35);
  const lw = 300, lh = lw / LOGO_ASPECT;
  return (
    <>
      <Mosaic ids={s.ids} slots={p.assets.photos} t={tl} accent={C.gold} stagger={0.035} cols={3} />
      <AbsoluteFill style={{background: C.navyDeep, opacity: 0.55 + 0.35 * lp}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 420, textAlign: 'center', opacity: prog(tl, 0.05, 0.3) * (1 - lp * 0.0)}}>
        <div style={{fontFamily: DISPLAY, fontSize: 132, lineHeight: 0.95, color: C.white}}>NOW YOU'RE<br /><span style={{color: C.gold}}>CAUGHT UP</span></div>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 820, display: 'flex', flexDirection: 'column', alignItems: 'center',
        opacity: lp, transform: `translateY(${(1 - lp) * 30}px)`}}>
        <Img src={staticFile(LOGO)} style={{width: lw, height: lh, borderRadius: 18}} />
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 38, letterSpacing: 6, color: C.white, marginTop: 26}}>FOLLOW E2A</div>
        <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 26, letterSpacing: 3, color: C.gold, marginTop: 8}}>NEW EPISODE EVERY WEEK</div>
      </div>
    </>
  );
};

const SHOTS: Record<string, React.FC<{s: any; p: WeeklyV2Props; t: number}>> = {photo: PhotoShot, ident: IdentShot, close: CloseShot};

// ---------------------------------------------------------------- chrome: bug + discreet progress line (no counters)
const Chrome: React.FC<{p: WeeklyV2Props; t: number}> = ({p, t}) => {
  const shot = [...p.shots].reverse().find((s) => t >= s.start);
  const hide = shot && (shot.type === 'ident' || shot.type === 'close');
  const o = 1 - (hide ? 1 : 0);
  const lw = 58, lh = lw / LOGO_ASPECT;
  return (
    <>
      <div style={{position: 'absolute', left: 70, top: 1546, width: W - 140, height: 4, background: 'rgba(255,255,255,0.16)', opacity: o * 0.9}}>
        <div style={{width: `${clamp01(t / p.voiceEnd) * 100}%`, height: '100%', background: C.gold}} />
      </div>
      <div style={{position: 'absolute', left: 70, top: 196, display: 'flex', alignItems: 'center', gap: 12, opacity: o}}>
        <Img src={staticFile(LOGO)} style={{width: lw, height: lh, borderRadius: 6}} />
        <div style={{fontFamily: DISPLAY, fontSize: 34, color: C.white, letterSpacing: 1, textShadow: '0 2px 10px rgba(0,0,0,0.6)'}}>
          <span style={{color: C.gold}}>E2A</span> WEEKLY</div>
      </div>
    </>
  );
};

// ---------------------------------------------------------------- subtitles v2: white, no box, gold names/numbers, 1–2 lines
const Captions: React.FC<{p: WeeklyV2Props; t: number}> = ({p, t}) => {
  const c = p.captions.find((x) => t >= x.start && t < x.end);
  if (!c) return null;
  const shot = [...p.shots].reverse().find((s) => t >= s.start);
  if (shot?.type === 'close' && t > (shot.ctaAt ?? 1e9) - 0.1) return null;
  const k = prog(t, c.start - 0.04, c.start + 0.08);
  return (
    <div style={{position: 'absolute', left: 90, right: 90, top: 1370, textAlign: 'center', opacity: k}}>
      <span style={{fontFamily: BODY, fontWeight: 800, fontSize: 60, lineHeight: 1.16, color: C.white,
        textShadow: '0 2px 5px rgba(0,0,0,0.9), 0 0 24px rgba(0,0,0,0.5)'}}>
        {c.words.map((w: any, i: number) => <span key={i} style={{color: w.hl ? C.gold : C.white}}>{w.t}{i < c.words.length - 1 ? ' ' : ''}</span>)}
      </span>
    </div>
  );
};

export const WeeklyV2: React.FC<WeeklyV2Props> = (p) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = f / fps;
  return (
    <AbsoluteFill style={{background: C.navyDeep, overflow: 'hidden'}}>
      {p.shots.map((s, i) => {
        const next = p.shots[i + 1];
        const td = next ? (next.td ?? 0.24) : 0;
        const from = Math.round(s.start * fps); const to = Math.round((s.end + (next && next.tr !== 'cut' ? td : 0)) * fps);
        const Comp = SHOTS[s.type];
        if (!Comp) throw new Error('unknown V2 shot type ' + s.type);
        const pin = clamp01((t - s.start) / Math.max(0.01, s.td ?? 0.24));
        const {style, over} = i > 0 && s.tr && s.tr !== 'cut' ? trStyle(s.tr, pin, s.dir ?? 1) : {style: {}, over: null};
        return (
          <Sequence key={i} from={from} durationInFrames={Math.max(1, to - from)} layout="none">
            <AbsoluteFill style={{...style, overflow: 'hidden'}}><Comp s={s} p={p} t={t} /></AbsoluteFill>
            {pin < 1 && over}
          </Sequence>
        );
      })}
      {p.overlays.map((o, i) => {
        const F = FX[o.kind];
        if (!F) throw new Error('unknown fx ' + o.kind);
        if (t < o.start - 0.01 || t > o.end + 0.01) return null;
        const story = [...p.stories].reverse().find((s) => o.start >= s.start - 0.01);
        return <F key={i} fx={{...o, at: o.start, until: o.end}} t={t} accent={o.accent ?? story?.accent ?? C.gold} />;
      })}
      <Chrome p={p} t={t} />
      <Captions p={p} t={t} />
    </AbsoluteFill>
  );
};
