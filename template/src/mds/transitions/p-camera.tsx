// MDS transitions — camera moves: push, whip, depth, cube, zoom-through, card flip.
import React from 'react';
import {AbsoluteFill, Easing, Freeze, useCurrentFrame} from 'remotion';
import {C, EASE} from '../core/tokens';
import {mix} from '../core/motion';
import {Defs, Dir, DirBlur, Layer, PC, dirVec, present, seg, useDims, useSafeId} from './lib';

const Navy: React.FC = () => <AbsoluteFill style={{background: C.navy}} />;
/** numeric derivative of a 0..1 curve */
const vel = (f: (t: number) => number, t: number) => (f(Math.min(1, t + 0.01)) - f(Math.max(0, t - 0.01))) / 0.02;

// ------------------------------------------------------------------ 8 speed-ramp (accelerate out, decelerate in, time-remapped)
export type SpeedRampProps = {direction?: Dir; blur?: number; remap?: boolean};
const rampCurve = (p: number) => (p < 0.5 ? 0.5 * Easing.in(Easing.cubic)(p * 2) : 0.5 + 0.5 * Easing.out(Easing.exp)(p * 2 - 1));
const SpeedRampC: PC<SpeedRampProps> = ({children, presentationDirection, presentationProgress: p, passedProps, presentationDurationInFrames: D}) => {
  const {w, h} = useDims();
  const frame = useCurrentFrame();
  const id = useSafeId('sr');
  const dir = passedProps.direction ?? 'up';
  const [vx, vy] = dirVec(dir);
  const L = vx !== 0 ? w : h;
  const o = rampCurve(p) * L;
  const v = vel(rampCurve, p);
  const b = Math.min(48, v * (passedProps.blur ?? 14));
  const ent = presentationDirection === 'entering';
  const off = ent ? L - o : -o;
  // time remap (assumes linear timing): outgoing frames accelerate, incoming frames start fast and settle
  const e = p * D;
  let shown = frame;
  if (passedProps.remap !== false) shown = ent ? Math.max(0, Math.round(frame - (D - e) * 0.8 * (1 - p))) : Math.round(frame - e + e * (1 + 1.5 * p));
  return (
    <AbsoluteFill>
      {!ent && p > 0 && <Navy />}
      <Defs>
        <DirBlur id={id} x={vx !== 0 ? b : 0} y={vy !== 0 ? b : 0} />
      </Defs>
      <Layer style={{transform: `translate(${vx * off}px, ${vy * off}px) scale(${mix(1, 1.06, Math.min(1, v / 3))})`, filter: b > 0.5 ? `url(#${id})` : undefined}}>
        <Freeze frame={shown} active={passedProps.remap !== false}>
          {children}
        </Freeze>
      </Layer>
    </AbsoluteFill>
  );
};
export const speedRamp = (props: SpeedRampProps = {}) => present(SpeedRampC, props);

// ------------------------------------------------------------------ 9 whip-pan (one moving strip, strong motion blur)
export type WhipPanProps = {direction?: 'left' | 'right'; blur?: number};
const whip = Easing.bezier(0.8, 0, 0.2, 1);
const WhipPanC: PC<WhipPanProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w} = useDims();
  const id = useSafeId('wp');
  const sgn = passedProps.direction === 'right' ? 1 : -1; // camera pans right -> content moves left
  const o = whip(p) * w;
  const v = vel(whip, p);
  const b = Math.min(90, v * (passedProps.blur ?? 22));
  const ent = presentationDirection === 'entering';
  const x = ent ? sgn * (o - w) : sgn * o;
  return (
    <AbsoluteFill>
      <Defs>
        <DirBlur id={id} x={b} />
      </Defs>
      <Layer style={{transform: `translateX(${x}px)`, filter: b > 0.5 ? `url(#${id})` : undefined}}>{children}</Layer>
    </AbsoluteFill>
  );
};
export const whipPan = (props: WhipPanProps = {}) => present(WhipPanC, props);

// ------------------------------------------------------------------ 14 parallax (depth push with a midground frame)
export type ParallaxProps = {frames?: number};
const ParallaxC: PC<ParallaxProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, short} = useDims();
  const t = EASE.move(p);
  if (presentationDirection === 'exiting')
    return (
      <AbsoluteFill>
        {p > 0 && <Navy />}
        <Layer style={{transform: `translateY(${-t * h * 0.05}px) scale(${mix(1, 1.42, t)})`, opacity: 1 - seg(p, 0.3, 0.7), filter: `blur(${seg(p, 0.15, 0.7) * 10}px)`}}>{children}</Layer>
      </AbsoluteFill>
    );
  const n = passedProps.frames ?? 2;
  return (
    <AbsoluteFill>
      <Layer style={{transform: `translateY(${(1 - t) * h * 0.04}px) scale(${mix(0.78, 1, EASE.enter(seg(p, 0.25, 1)))})`, opacity: seg(p, 0.3, 0.72), filter: `blur(${(1 - seg(p, 0.35, 0.9)) * 12}px)`}}>{children}</Layer>
      {Array.from({length: n}, (_, i) => {
        // midground hairline frames fly past the lens at different speeds (the parallax cue)
        const k = seg(p, 0.05 + i * 0.12, 0.75 + i * 0.12);
        const sc = mix(0.55, 2.6 + i, Easing.in(Easing.quad)(k));
        const op = Math.min(seg(k, 0, 0.25), 1 - seg(k, 0.65, 1)) * (i === 0 ? 0.9 : 0.55);
        return <div key={i} style={{position: 'absolute', left: w * 0.12, top: h * 0.18, width: w * 0.76, height: h * 0.64, border: `${Math.max(2, short * 0.003)}px solid ${i === 0 ? C.gold : C.white}`, transform: `scale(${sc})`, opacity: op, boxSizing: 'border-box'}} />;
      })}
    </AbsoluteFill>
  );
};
export const parallax = (props: ParallaxProps = {}) => present(ParallaxC, props);

// ------------------------------------------------------------------ 16 camera-3d (cube rotation)
export type Camera3dProps = {direction?: 'left' | 'right'; perspective?: number};
const Camera3dC: PC<Camera3dProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w} = useDims();
  const t = EASE.move(p);
  const sgn = passedProps.direction === 'right' ? -1 : 1;
  const P = (passedProps.perspective ?? 2.6) * w;
  const ent = presentationDirection === 'entering';
  const ang = ent ? sgn * 90 * (1 - t) : -sgn * 90 * t;
  const pull = Math.sin(Math.PI * t) * w * 0.18; // slight dolly back at the middle so edges stay inside the frame
  const shade = ent ? mix(0.35, 1, t) : mix(1, 0.35, t);
  return (
    <AbsoluteFill>
      {!ent && p > 0 && <Navy />}
      <Layer style={{transform: `perspective(${P}px) translateZ(${-w / 2 - pull}px) rotateY(${ang}deg) translateZ(${w / 2}px)`, backfaceVisibility: 'hidden', filter: `brightness(${shade})`}}>{children}</Layer>
    </AbsoluteFill>
  );
};
export const camera3d = (props: Camera3dProps = {}) => present(Camera3dC, props);

// ------------------------------------------------------------------ 25 perspective-3d (card flip around Y)
export type Perspective3dProps = {axis?: 'y' | 'x'};
const FlipC: PC<Perspective3dProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h} = useDims();
  const ent = presentationDirection === 'entering';
  const t = EASE.move(p);
  const ang = t * 180;
  const shown = ent ? ang - 180 : ang;
  const visible = ent ? p >= 0.5 : p < 0.5;
  const sc = mix(1, 0.8, Math.sin(Math.PI * t));
  const rot = passedProps.axis === 'x' ? `rotateX(${-shown}deg)` : `rotateY(${shown}deg)`;
  return (
    <AbsoluteFill>
      {!ent && p > 0 && <Navy />}
      <Layer
        style={{
          transform: `perspective(${Math.max(w, h) * 1.6}px) scale(${sc}) ${rot}`,
          opacity: visible ? 1 : 0,
          borderRadius: Math.sin(Math.PI * t) * 36,
          overflow: 'hidden',
          filter: `brightness(${mix(1, 0.55, Math.sin(Math.PI * t))})`,
        }}
      >
        {children}
      </Layer>
    </AbsoluteFill>
  );
};
export const perspective3d = (props: Perspective3dProps = {}) => present(FlipC, props);

// ------------------------------------------------------------------ 17 seamless-zoom (zoom into a point, incoming starts at 1/6)
export type SeamlessZoomProps = {x?: number; y?: number; depth?: number};
const SeamlessZoomC: PC<SeamlessZoomProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, diag} = useDims();
  const fx = (passedProps.x ?? 0.5) * w, fy = (passedProps.y ?? 0.5) * h;
  const D = passedProps.depth ?? 6;
  const z = Math.pow(D, Easing.bezier(0.7, 0, 0.3, 1)(p)); // 1 -> D
  const ent = presentationDirection === 'entering';
  const blur = Math.sin(Math.PI * p) * 6;
  if (!ent)
    return (
      <AbsoluteFill>
        <Layer style={{transform: `scale(${z})`, transformOrigin: `${fx}px ${fy}px`, filter: `blur(${blur}px)`}}>{children}</Layer>
      </AbsoluteFill>
    );
  const r = mix(diag * 0.05, diag * 0.9, seg(p, 0.3, 0.9));
  const mask = p > 0.92 ? undefined : `radial-gradient(circle at ${fx}px ${fy}px, #000 ${r * 0.55}px, transparent ${r}px)`;
  return (
    <Layer style={{transform: `scale(${z / D})`, transformOrigin: `${fx}px ${fy}px`, opacity: seg(p, 0.3, 0.62), WebkitMaskImage: mask, maskImage: mask, filter: `blur(${blur}px)`}}>{children}</Layer>
  );
};
export const seamlessZoom = (props: SeamlessZoomProps = {}) => present(SeamlessZoomC, props);
