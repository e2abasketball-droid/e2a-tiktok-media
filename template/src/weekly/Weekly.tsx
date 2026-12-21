// E2A Weekly — series composition. Data in, video out: props come from tools/weekly/build_episode.py.
// Layers (bottom → top): shot track · presenter (optional, future) · chrome (bug, counter, progress, story header) · captions.
import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig, OffthreadVideo, staticFile} from 'remotion';
import {C, DISPLAY, BODY, W, SAFE, prog, clamp01} from './kit';
import {SHOTS} from './shots';

export type WeeklyProps = {episode: any; fps: number; durationSec: number; stories: any[]; shots: any[]; captions: any[];
  presenter?: {src: string; layout: 'pip' | 'full'; start?: number; end?: number} | null; assets: {base: string}; overlays?: any[]};

const Chrome: React.FC<{p: WeeklyProps; t: number}> = ({p, t}) => {
  const story = [...p.stories].reverse().find((s) => t >= s.start) ?? p.stories[0];
  const n = story.n as number, total = p.episode.total as number;
  const inNews = n >= 1 && n <= total;
  const a = story.accent ?? C.gold;
  // the per-story header appears after the index card (first shot of each story)
  const shotNow = [...p.shots].reverse().find((s) => t >= s.start);
  const showHeader = inNews && shotNow?.type !== 'index';
  const firstNonIndex = p.shots.find((s) => s.start >= story.start && s.type !== 'index');
  const hp = firstNonIndex ? prog(t, firstNonIndex.start, firstNonIndex.start + 0.3) : 0;
  const prog01 = clamp01(t / p.durationSec);
  return (
    <>
      {/* progress line: thin, gold, always moving */}
      <div style={{position: 'absolute', left: 0, top: 0, height: 8, width: W * prog01, background: C.gold}} />
      {/* series bug + counter: small and elegant */}
      <div style={{position: 'absolute', left: SAFE.left, top: 206, display: 'flex', alignItems: 'baseline', gap: 10,
        opacity: n === 0 || n > total ? 0 : 1}}>
        <span style={{fontFamily: DISPLAY, fontSize: 40, color: C.gold}}>E2A</span>
        <span style={{fontFamily: DISPLAY, fontSize: 40, color: C.white}}>WEEKLY</span>
        <span style={{fontFamily: BODY, fontWeight: 700, fontSize: 22, letterSpacing: 3, color: C.grey, marginLeft: 6}}>EP {p.episode.number}</span>
      </div>
      {inNews && (
        <div style={{position: 'absolute', right: W - SAFE.right - 20, top: 200, display: 'flex', alignItems: 'baseline', gap: 6}}>
          <span style={{fontFamily: DISPLAY, fontSize: 64, color: a, lineHeight: 1}}>{String(n).padStart(2, '0')}</span>
          <span style={{fontFamily: DISPLAY, fontSize: 36, color: C.grey}}>/{String(total).padStart(2, '0')}</span>
        </div>
      )}
      {inNews && (
        <div style={{position: 'absolute', right: W - SAFE.right - 20, top: 278, display: 'flex', gap: 6}}>
          {Array.from({length: total}).map((_, i) => (
            <div key={i} style={{width: 18, height: 5, background: i < n ? a : 'rgba(255,255,255,0.25)'}} />
          ))}
        </div>
      )}
      {showHeader && story.headline && (
        <div style={{position: 'absolute', left: SAFE.left, top: 268, opacity: hp, transform: `translateY(${(1 - hp) * -16}px)`}}>
          <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 22, letterSpacing: 5, color: a}}>{story.league}</div>
          <div style={{fontFamily: DISPLAY, fontSize: 58, color: C.white, lineHeight: 1.05, textShadow: '0 2px 14px rgba(0,0,0,0.6)'}}>{story.headline}</div>
        </div>
      )}
    </>
  );
};

/** E2A Minimal White Subtitles (rule 13) + the Weekly exception asked by the owner (21 Dec brief §14): numbers/key words in gold. */
const Captions: React.FC<{p: WeeklyProps; t: number}> = ({p, t}) => {
  const c = p.captions.find((x) => t >= x.start && t < x.end);
  if (!c) return null;
  const k = prog(t, c.start - 0.03, c.start + 0.1);
  return (
    <div style={{position: 'absolute', left: 120, right: 120, top: 1400, textAlign: 'center', opacity: k, transform: `translateY(${(1 - k) * 10}px)`}}>
      <span style={{fontFamily: BODY, fontWeight: 700, fontSize: 58, lineHeight: 1.18, color: C.white,
        textShadow: '0 2px 6px rgba(0,0,0,0.85), 0 0 22px rgba(0,0,0,0.45)'}}>
        {c.words.map((w: any, i: number) => <span key={i} style={{color: w.hl ? C.gold : C.white}}>{w.t}{i < c.words.length - 1 ? ' ' : ''}</span>)}
      </span>
    </div>
  );
};

/** Future presenter layer (owner's own recordings): drop a clip in public/ and set episode.presenter. Not used in EP001. */
const Presenter: React.FC<{p: WeeklyProps}> = ({p}) => {
  const pr = p.presenter;
  if (!pr) return null;
  const style: React.CSSProperties = pr.layout === 'full' ? {position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover'}
    : {position: 'absolute', right: 140, top: 1020, width: 330, height: 330, borderRadius: 165, objectFit: 'cover', border: `5px solid ${C.gold}`};
  return <OffthreadVideo src={staticFile(pr.src)} style={style} />;
};

export const Weekly: React.FC<WeeklyProps> = (p) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const base = p.assets.base;
  return (
    <AbsoluteFill style={{background: C.navyDeep}}>
      {p.shots.map((s, i) => {
        const Comp = SHOTS[s.type];
        const from = Math.round(s.start * fps), to = Math.round(s.end * fps);
        if (!Comp) throw new Error('unknown shot type ' + s.type);
        return (
          <Sequence key={i} from={from} durationInFrames={Math.max(1, to - from)} layout="none">
            <AbsoluteFill><Comp shot={s} base={base} ep={p.episode} stories={p.stories} /></AbsoluteFill>
          </Sequence>
        );
      })}
      <Presenter p={p} />
      <Chrome p={p} t={t} />
      <Captions p={p} t={t} />
    </AbsoluteFill>
  );
};
