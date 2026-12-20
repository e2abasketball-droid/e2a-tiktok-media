// E2A MG2: TIME + CAMERA + DEPTH treatments that wrap a plate (`children`). Slow-motion look, controlled tactical zoom, depth of
// field / rack focus, parallax depth stack. Owner rule: CLARITY > FRAMEWORK: zoom is capped (ZOOM_MAX) and never shows an edge.
// SlowMoTreatment (echo) and DepthOfField render the children more than once: 2D / video plates only, not a live Tactical3D.
import React from 'react';
import {AbsoluteFill, Freeze, useCurrentFrame, useVideoConfig} from 'remotion';
import {MG, SHADOW, durationOf, inOut, prog, useT} from '../mg/core';
import {ptAt, zoomTransform, zoomed} from './core2';
import type {Pt, Track} from './core2';

// ---------------------------------------------------------------------------------------------- 17 slow-motion treatment
export type SlowMoTreatmentProps = {children?: React.ReactNode; rate?: number; echo?: number; echoGap?: number; bars?: boolean; tag?: string; grade?: boolean; duration?: number};
/** source frame (integer) for output frame f at a constant slow-motion rate */
export const slowSource = (f: number, rate: number) => Math.floor(f * Math.max(0.05, Math.min(1, rate)));
/** <SlowMoTreatment rate={0.4}><Plate/></SlowMoTreatment> : constant slow motion + the LOOK that sells it: cinema bars slide in, cooler
 *  softer grade, a faint motion echo (previous source frames, low opacity) and a "0.4× SLOW MOTION" tag. Pair with SlowMoRamp
 *  (../mg/transitions) when you need a speed ramp instead of a constant rate. Output length = source / rate. */
export const SlowMoTreatment: React.FC<SlowMoTreatmentProps> = ({children, rate = 0.4, echo = 2, echoGap = 3, bars = true, tag, grade = true, duration = 2.6}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const src = slowSource(f, rate);
  const k = inOut(t, duration, 0.35, 0.3);
  const bh = 130 * k;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{filter: grade ? `saturate(${1 - 0.2 * k}) contrast(${1 + 0.06 * k})` : undefined}}><Freeze frame={src}>{children}</Freeze></AbsoluteFill>
      {Array.from({length: echo}, (_, i) => (
        <AbsoluteFill key={i} style={{opacity: (0.22 / (i + 1)) * k, mixBlendMode: 'lighten'}}><Freeze frame={Math.max(0, src - echoGap * (i + 1))}>{children}</Freeze></AbsoluteFill>
      ))}
      {grade ? <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(40,70,120,0.18), rgba(6,15,34,0.12))', opacity: k}} /> : null}
      {bars ? (
        <>
          <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: bh, background: '#000'}} />
          <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: bh, background: '#000'}} />
        </>
      ) : null}
      <div style={{position: 'absolute', top: 240, left: 60, opacity: k, display: 'flex', alignItems: 'center', gap: 14}}>
        <span style={{fontFamily: MG.display, fontSize: 60, color: MG.gold, textShadow: SHADOW}}>{(Math.round(rate * 100) / 100).toString()}×</span>
        <span style={{fontFamily: MG.body, fontWeight: 900, fontSize: 30, letterSpacing: 6, color: MG.white, textShadow: SHADOW}}>{tag ?? 'SLOW MOTION'}</span>
      </div>
    </AbsoluteFill>
  );
};
export const slowMoTreatmentDuration = (p: {sourceSeconds: number; rate?: number}, fps = 30) => Math.round((p.sourceSeconds / (p.rate ?? 0.4)) * fps);

// ---------------------------------------------------------------------------------------------- 18 controlled tactical zoom
export type TacticalZoomProps = {children?: React.ReactNode; focus: Track; scale?: number; at?: number; zin?: number; hold?: number; zout?: number; reticle?: boolean; label?: string; duration?: number};
/** zoom amount 0..1 at time t (smoothstep in, hold, smoothstep out) */
export const zoomAmount = (t: number, at: number, zin: number, hold: number, zout: number) => {
  const ss = (x: number) => { const c = Math.max(0, Math.min(1, x)); return c * c * (3 - 2 * c); };
  if (t < at) return 0;
  if (t < at + zin) return ss((t - at) / zin);
  if (t < at + zin + hold) return 1;
  return 1 - ss((t - at - zin - hold) / zout);
};
/** <TacticalZoom focus={playerTrack} scale={1.35}><Plate/></TacticalZoom> : a motivated push-in on the read and back out. Scale is
 *  capped at ZOOM_MAX (1.6), the plate always covers the frame (no edges), the focus is pulled toward the centre of the safe area,
 *  and thin gold reticle corners mark the focus. Single render of the children: fine over 3D (it is a 2D transform of the canvas,
 *  so it softens pixels: keep scale <= 1.35 for 3D, or zoom the 3D camera instead). */
export const TacticalZoom: React.FC<TacticalZoomProps> = ({children, focus, scale = 1.35, at = 0.3, zin = 0.5, hold = 1.0, zout = 0.5, reticle = true, label}) => {
  const t = useT();
  const {width, height} = useVideoConfig();
  const z = zoomAmount(t, at, zin, hold, zout);
  const fp = ptAt(focus, t);
  const tr = zoomTransform(fp, 1 + (scale - 1) * z, width, height);
  const sp = zoomed(fp, tr);
  const R = 120 + 40 * (1 - z);
  const corner = (dx: number, dy: number, i: number) => (
    <path key={i} d={`M${sp[0] + dx * R},${sp[1] + dy * R - dy * 36} L${sp[0] + dx * R},${sp[1] + dy * R} L${sp[0] + dx * R - dx * 36},${sp[1] + dy * R}`}
      fill="none" stroke={MG.gold} strokeWidth={6} strokeLinecap="round" />
  );
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{transformOrigin: '0 0', transform: `translate(${tr.tx}px, ${tr.ty}px) scale(${tr.s})`}}>{children}</AbsoluteFill>
      {reticle && z > 0.02 ? (
        <svg width={width} height={height} style={{position: 'absolute', inset: 0, opacity: Math.min(1, z * 1.5)}}>
          {[[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([dx, dy], i) => corner(dx, dy, i))}
        </svg>
      ) : null}
      {label && z > 0.5 ? <div style={{position: 'absolute', left: sp[0] - 240, width: 480, top: sp[1] - R - 90, textAlign: 'center', fontFamily: MG.display, fontSize: 56,
        color: MG.white, textShadow: SHADOW, opacity: (z - 0.5) * 2}}>{label}</div> : null}
    </AbsoluteFill>
  );
};
export const tacticalZoomDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 19 depth of field / rack focus
export type DepthOfFieldProps = {children?: React.ReactNode; focusY?: number; rackTo?: number; rackAt?: number; rack?: number; band?: number; blur?: number; duration?: number};
/** focus line (px) at time t for a rack focus */
export const focusYAt = (t: number, focusY: number, rackTo: number | undefined, rackAt: number, rack: number) => {
  if (rackTo === undefined) return focusY;
  const k = Math.max(0, Math.min(1, (t - rackAt) / Math.max(1e-6, rack)));
  return focusY + (rackTo - focusY) * (k * k * (3 - 2 * k));
};
/** <DepthOfField focusY={1100} rackTo={700} rackAt={1}><Plate/></DepthOfField> : tilt-shift depth of field: a horizontal band around
 *  focusY stays sharp, the rest blurs progressively; `rackTo` pulls focus to another depth (near player -> far player). */
export const DepthOfField: React.FC<DepthOfFieldProps> = ({children, focusY = 1100, rackTo, rackAt = 1.0, rack = 0.6, band = 300, blur = 7, duration = 2.6}) => {
  const t = useT();
  const {height} = useVideoConfig();
  const k = inOut(t, duration, 0.4, 0.3);
  const y = focusYAt(t, focusY, rackTo, rackAt, rack);
  const p = (v: number) => `${Math.max(0, Math.min(100, (v / height) * 100)).toFixed(2)}%`;
  const mask = `linear-gradient(180deg, transparent ${p(y - band * 1.2)}, #000 ${p(y - band / 2)}, #000 ${p(y + band / 2)}, transparent ${p(y + band * 1.2)})`;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{filter: `blur(${blur * k}px)`, transform: 'scale(1.02)'}}>{children}</AbsoluteFill>
      <AbsoluteFill style={{WebkitMaskImage: mask, maskImage: mask}}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};
export const depthOfFieldDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 20 parallax depth stack
export type ParallaxLayer = {node: React.ReactNode; depth: number};
export type ParallaxStackProps = {layers: ParallaxLayer[]; drift?: Pt; zoom?: number; at?: number; move?: number; duration?: number};
/** <ParallaxStack layers={[{node:<Bg/>, depth:0.2},{node:<Cutout/>, depth:0.6},{node:<Title/>, depth:1}]}/> : 2.5D camera drift: each
 *  layer moves (and grows) in proportion to its depth, giving depth to flat material (photos, cut-outs, title cards). Max drift 80 px. */
export const ParallaxStack: React.FC<ParallaxStackProps> = ({layers, drift = [-70, -36], zoom = 0.05, at = 0, move = 2.6}) => {
  const t = useT();
  const k = prog(t, at, at + move, (x) => x * (2 - x));
  const dx = Math.max(-80, Math.min(80, drift[0])), dy = Math.max(-80, Math.min(80, drift[1]));
  return (
    <AbsoluteFill>
      {layers.map((l, i) => (
        <AbsoluteFill key={i} style={{transform: `translate(${dx * l.depth * k}px, ${dy * l.depth * k}px) scale(${1 + zoom * l.depth * k + (l.depth < 0.5 ? 0.04 : 0)})`}}>{l.node}</AbsoluteFill>
      ))}
    </AbsoluteFill>
  );
};
export const parallaxStackDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 2.6, fps);
