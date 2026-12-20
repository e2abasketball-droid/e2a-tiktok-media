// E2A MG2: TWO-ACTION COMPARISON without split screen (owner rule: "no split-screen gameplay"). Both components play the two
// actions SEQUENTIALLY in the full 9:16 frame, joined by a rewind; the second action can carry a ghost of the first.
// `a` / `b` are clips that start at their own frame 0 (2D boards, video). They are rendered with <Freeze> time-remapping; the
// ghost mode renders both clips at once, so do not use it with two Tactical3D plates (two WebGL canvases): pre-render them.
import React from 'react';
import {AbsoluteFill, Freeze, useCurrentFrame, useVideoConfig} from 'remotion';
import {MG, SHADOW, prog} from '../mg/core';

/** source frames of A and B at output frame f for the sequential compare timeline (pure, tested) */
export const compareTimeline = (f: number, fps: number, switchAt: number, rewind: number, hold = 0) => {
  const fz = Math.round(switchAt * fps), fh = Math.round(hold * fps), fr = Math.round(rewind * fps);
  if (f < fz) return {phase: 'a' as const, a: f, b: 0};
  if (f < fz + fh) return {phase: 'hold' as const, a: fz, b: 0};
  if (f < fz + fh + fr) { const k = (f - fz - fh) / Math.max(1, fr); return {phase: 'rewind' as const, a: Math.round(fz * (1 - k * k * (3 - 2 * k))), b: 0}; }
  const s = f - fz - fh - fr;
  return {phase: 'b' as const, a: s, b: s};
};

const Chip: React.FC<{text: string; col: string; mark?: '✓' | '✕'; y?: number; k: number}> = ({text, col, mark, y = 260, k}) => (
  <div style={{position: 'absolute', top: y, left: 60, opacity: k, transform: `translateX(${(1 - k) * -40}px)`, display: 'flex', alignItems: 'center', gap: 0,
    borderRadius: 12, overflow: 'hidden', boxShadow: '0 6px 18px rgba(0,0,0,.35)'}}>
    {mark ? <div style={{background: col, color: col === MG.white ? MG.navy : col === MG.gold ? MG.navy : MG.white, fontFamily: MG.body, fontWeight: 900, fontSize: 46, width: 74, height: 74, lineHeight: '74px', textAlign: 'center'}}>{mark}</div> : null}
    <div style={{background: 'rgba(11,28,61,0.92)', color: MG.white, fontFamily: MG.display, fontSize: 50, padding: '0 24px', height: 74, lineHeight: '74px', letterSpacing: 1}}>{text}</div>
  </div>
);
const Rewind: React.FC<{k: number}> = ({k}) => (
  <>
    <AbsoluteFill style={{background: 'repeating-linear-gradient(0deg, rgba(255,255,255,0.06) 0 3px, transparent 3px 9px)', opacity: k}} />
    <div style={{position: 'absolute', top: 860, left: 0, right: 0, textAlign: 'center', fontFamily: MG.display, fontSize: 120, color: MG.white, textShadow: SHADOW, opacity: k, letterSpacing: 4}}>◀◀ REWIND</div>
  </>
);

// ---------------------------------------------------------------------------------------------- 15 ghost compare
export type GhostCompareProps = {a: React.ReactNode; b: React.ReactNode; switchAt?: number; rewind?: number; ghost?: number; labels?: [string, string]; duration?: number;
  /** transparent layer with only A's action (route, players): the clean ghost. Without it the WHOLE A clip is ghosted, which greys the frame. */
  ghostLayer?: React.ReactNode};
/** <GhostCompare a={<OptionA/>} b={<OptionB/>} switchAt={1.2}/> : plays option A, rewinds it, then plays option B in full colour while
 *  A (or just its `ghostLayer`) replays as a pale grey "ghost" on top (onion skin) so the viewer sees exactly where the two actions diverge. */
export const GhostCompare: React.FC<GhostCompareProps> = ({a, b, switchAt = 1.2, rewind = 0.45, ghost, labels = ['OPTION A', 'OPTION B'], ghostLayer}) => {
  const g = ghost ?? (ghostLayer ? 0.5 : 0.22);
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const s = compareTimeline(f, fps, switchAt, rewind);
  const tb = switchAt + rewind;
  if (s.phase !== 'b') {
    const rk = s.phase === 'rewind' ? Math.min(1, (t - switchAt) / 0.12) : 0;
    return (
      <AbsoluteFill>
        <AbsoluteFill style={{filter: rk ? `saturate(${1 - 0.6 * rk})` : undefined}}><Freeze frame={s.a}>{a}</Freeze></AbsoluteFill>
        <Rewind k={rk} />
        <Chip text={labels[0]} col={MG.white} k={prog(t, 0, 0.3) * (1 - rk)} />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill>
      <Freeze frame={s.b}>{b}</Freeze>
      <AbsoluteFill style={{opacity: g * prog(t, tb, tb + 0.3), filter: 'grayscale(1) brightness(1.4)'}}><Freeze frame={s.a}>{ghostLayer ?? a}</Freeze></AbsoluteFill>
      <Chip text={labels[1]} col={MG.gold} k={prog(t, tb, tb + 0.3)} />
      <div style={{position: 'absolute', top: 350, left: 64, fontFamily: MG.body, fontWeight: 800, fontSize: 28, letterSpacing: 3, color: MG.white, textShadow: SHADOW,
        opacity: 0.85 * prog(t, tb + 0.2, tb + 0.5)}}>GHOST = {labels[0]}</div>
    </AbsoluteFill>
  );
};
export const ghostCompareDuration = (p: {aSeconds: number; bSeconds: number; switchAt?: number; rewind?: number}, fps = 30) =>
  Math.round(((p.switchAt ?? Math.min(1.2, p.aSeconds)) + (p.rewind ?? 0.45) + p.bSeconds) * fps);

// ---------------------------------------------------------------------------------------------- 16 correct vs wrong
export type CorrectWrongProps = {wrong: React.ReactNode; right: React.ReactNode; switchAt?: number; hold?: number; rewind?: number; defensive?: boolean;
  wrongLabel?: string; rightLabel?: string; why?: string; duration?: number};
/** <CorrectWrong wrong={<Bad/>} right={<Good/>} switchAt={1.0} why="Skip it to the corner"/> : the wrong action plays, FREEZES on the
 *  mistake with a ✕ stamp (white for an offensive mistake, red ONLY when `defensive`), rewinds, then the right action plays with a gold ✓
 *  and the one-line reason. Sequential, full frame (no split screen). */
export const CorrectWrong: React.FC<CorrectWrongProps> = ({wrong, right, switchAt = 1.0, hold = 0.5, rewind = 0.4, defensive = false, wrongLabel = 'WRONG READ', rightLabel = 'RIGHT READ', why}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const s = compareTimeline(f, fps, switchAt, rewind, hold);
  const bad = defensive ? MG.red : MG.white;
  const tb = switchAt + hold + rewind;
  if (s.phase !== 'b') {
    const hk = s.phase === 'hold' ? prog(t, switchAt, switchAt + 0.15) : s.phase === 'rewind' ? 1 : 0;
    const rk = s.phase === 'rewind' ? Math.min(1, (t - switchAt - hold) / 0.1) : 0;
    return (
      <AbsoluteFill>
        <AbsoluteFill style={{filter: hk ? `brightness(${1 - 0.25 * hk})` : undefined}}><Freeze frame={s.a}>{wrong}</Freeze></AbsoluteFill>
        <Chip text={wrongLabel} col={bad} mark="✕" k={prog(t, 0, 0.3) * (1 - rk)} />
        {s.phase === 'hold' ? (
          <div style={{position: 'absolute', top: 760, left: 0, right: 0, textAlign: 'center', transform: `scale(${1.4 - 0.4 * hk}) rotate(-6deg)`, opacity: hk}}>
            <span style={{display: 'inline-block', fontFamily: MG.display, fontSize: 150, color: bad, border: `10px solid ${bad}`, borderRadius: 24, padding: '0 40px', textShadow: SHADOW}}>✕</span>
          </div>
        ) : null}
        <Rewind k={rk} />
      </AbsoluteFill>
    );
  }
  const k = prog(t, tb, tb + 0.3);
  return (
    <AbsoluteFill>
      <Freeze frame={s.b}>{right}</Freeze>
      <AbsoluteFill style={{boxShadow: `inset 0 0 0 ${10 * k}px ${MG.gold}`}} />
      <Chip text={rightLabel} col={MG.gold} mark="✓" k={k} />
      {why ? <div style={{position: 'absolute', top: 350, left: 64, right: 150, fontFamily: MG.body, fontWeight: 800, fontSize: 40, color: MG.white, textShadow: SHADOW,
        opacity: prog(t, tb + 0.3, tb + 0.6)}}>{why}</div> : null}
    </AbsoluteFill>
  );
};
export const correctWrongDuration = (p: {wrongSeconds?: number; rightSeconds: number; switchAt?: number; hold?: number; rewind?: number}, fps = 30) =>
  Math.round(((p.switchAt ?? 1.0) + (p.hold ?? 0.5) + (p.rewind ?? 0.4) + p.rightSeconds) * fps);
