// MDS transitions — editorial devices: scan to 3D, print to video, diagram to footage, split-flap, fixed word, freeze.
import React from 'react';
import {AbsoluteFill, Freeze, useCurrentFrame} from 'remotion';
import {C, EASE, FONT} from '../core/tokens';
import {drawOn, mix} from '../core/motion';
import {Layer, PC, present, seg, useDims, useSafeId} from './lib';

const Navy: React.FC = () => <AbsoluteFill style={{background: C.navy}} />;

// ------------------------------------------------------------------ baselines (not counted in the 30)
const CutC: PC<Record<string, never>> = ({children, presentationDirection, presentationProgress: p}) => (
  <Layer style={{opacity: presentationDirection === 'entering' ? (p >= 0.5 ? 1 : 0) : 1}}>{children}</Layer>
);
export const cut = () => present(CutC, {});
const FadeC: PC<Record<string, never>> = ({children, presentationDirection, presentationProgress: p}) => (
  <Layer style={{opacity: presentationDirection === 'entering' ? EASE.calm(p) : 1}}>{children}</Layer>
);
export const crossfade = () => present(FadeC, {});

// ------------------------------------------------------------------ 11 real-to-3d (scan line with wireframe treatment)
export type RealTo3dProps = {direction?: 'down' | 'up'; grid?: number};
const RealTo3dC: PC<RealTo3dProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h} = useDims();
  const id = useSafeId('grid');
  if (presentationDirection === 'exiting') return <Layer>{children}</Layer>;
  const down = passedProps.direction !== 'up';
  const t = EASE.move(p);
  const y = mix(-4, h + 4, t);
  const clip = down ? `inset(0 0 ${Math.max(0, h - y)}px 0)` : `inset(${Math.max(0, h - y)}px 0 0 0)`;
  const lineY = down ? y : h - y;
  const g = (passedProps.grid ?? 0.075) * w;
  const tail = h * 0.42;
  const mask = down
    ? `linear-gradient(to top, transparent ${h - lineY}px, #000 ${h - lineY}px, rgba(0,0,0,0) ${h - lineY + tail}px)`
    : `linear-gradient(to bottom, transparent ${lineY}px, #000 ${lineY}px, rgba(0,0,0,0) ${lineY + tail}px)`;
  return (
    <AbsoluteFill>
      <Layer style={{clipPath: clip, filter: `saturate(${mix(0.35, 1, seg(p, 0.3, 1))})`}}>{children}</Layer>
      <AbsoluteFill style={{WebkitMaskImage: mask, maskImage: mask, opacity: 1 - seg(p, 0.85, 1)}}>
        <svg width={w} height={h}>
          <defs>
            <pattern id={id} width={g} height={g} patternUnits="userSpaceOnUse">
              <path d={`M ${g} 0 L 0 0 0 ${g}`} fill="none" stroke={C.gold} strokeWidth={1.5} opacity={0.85} />
            </pattern>
          </defs>
          <rect width={w} height={h} fill={`url(#${id})`} />
          <rect width={w} height={h} fill="rgba(11,28,61,0.35)" />
        </svg>
      </AbsoluteFill>
      {p > 0.005 && p < 0.995 && (
        <>
          <div style={{position: 'absolute', left: 0, right: 0, top: lineY - 1.5, height: 3, background: C.white}} />
          <div style={{position: 'absolute', left: 0, right: 0, top: lineY - 18, height: 36, background: `linear-gradient(to bottom, rgba(201,162,77,0), rgba(201,162,77,0.28), rgba(201,162,77,0))`}} />
        </>
      )}
    </AbsoluteFill>
  );
};
export const realTo3d = (props: RealTo3dProps = {}) => present(RealTo3dC, props);

// ------------------------------------------------------------------ 12 photo-to-video (print -> full frame)
export type PhotoToVideoProps = {tilt?: number; border?: number};
const PhotoC: PC<PhotoToVideoProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {short} = useDims();
  const down = EASE.move(seg(p, 0, 0.42));
  const up = EASE.move(seg(p, 0.58, 1));
  const k = down * (1 - up); // 0 -> 1 (print) -> 0
  const s = mix(1, 0.6, k);
  const rot = (passedProps.tilt ?? -3.5) * k;
  const b = ((passedProps.border ?? 0.022) * short) / s;
  const ent = presentationDirection === 'entering';
  const frame: React.CSSProperties = {
    transform: `scale(${s}) rotate(${rot}deg)`,
    boxShadow: k > 0.001 ? `0 0 0 ${b * k}px #F7F5EF, 0 ${30 * k}px ${70 * k}px rgba(0,0,0,${0.45 * k})` : undefined,
  };
  if (!ent)
    return (
      <AbsoluteFill>
        {p > 0 && <Navy />}
        <Layer style={frame}>{children}</Layer>
      </AbsoluteFill>
    );
  return <Layer style={{...frame, opacity: seg(p, 0.4, 0.58)}}>{children}</Layer>;
};
export const photoToVideo = (props: PhotoToVideoProps = {}) => present(PhotoC, props);

// ------------------------------------------------------------------ 13 tactical-to-real (diagram lines stay over the incoming)
export type TacPath = {d: string; kind?: 'move' | 'pass' | 'screen'; len?: number};
export type TacticalToRealProps = {paths?: TacPath[]; markers?: [number, number][]; tilt?: number; center?: [number, number]; metres?: number; y?: number};
const DEFAULT_PATHS: TacPath[] = [
  {d: 'M -2.2 9.2 C -0.4 8.6 2 7.2 2.6 4.4', kind: 'move', len: 6.2},
  {d: 'M 0.2 8.4 C -0.4 6.8 -1.1 4.8 -0.9 3.0', kind: 'move', len: 5.6},
  {d: 'M 2.6 4.2 L -0.6 3.0', kind: 'pass', len: 3.4},
  {d: 'M -0.5 8.9 L 0.9 8.0', kind: 'screen', len: 1.7},
];
const DEFAULT_MARKERS: [number, number][] = [[-2.2, 9.2], [0.2, 8.4]];
const TacticalC: PC<TacticalToRealProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, portrait} = useDims();
  const id = useSafeId('arw');
  if (presentationDirection === 'exiting') return <Layer>{children}</Layer>;
  const paths = passedProps.paths ?? DEFAULT_PATHS;
  const markers = passedProps.markers ?? (passedProps.paths ? [] : DEFAULT_MARKERS);
  // court metres (basket-up, x right, y away from the baseline) -> px; `metres` = width of court shown across the frame
  const s = (portrait ? w : h * 0.9) / (passedProps.metres ?? 7.5);
  const [ccx, ccy] = passedProps.center ?? [0.2, 6.1];
  const tf = `translate(${w / 2} ${(passedProps.y ?? 0.46) * h}) scale(${s}) translate(${-ccx} ${-ccy})`;
  const fade = 1 - seg(p, 0.72, 1);
  const tilt = passedProps.tilt ?? 0;
  return (
    <AbsoluteFill>
      <Layer style={{opacity: EASE.calm(seg(p, 0.25, 0.55))}}>{children}</Layer>
      <AbsoluteFill style={{opacity: fade, transform: tilt ? `perspective(${h * 1.2}px) rotateX(${tilt}deg)` : undefined, transformOrigin: '50% 60%'}}>
        <svg width={w} height={h}>
          <defs>
            <marker id={id} viewBox="0 0 10 10" refX={6} refY={5} markerWidth={3} markerHeight={3} orient="auto-start-reverse">
              <path d="M 0 0 L 10 5 L 0 10 Z" fill={C.gold} />
            </marker>
          </defs>
          <g transform={tf} fill="none" strokeLinecap="round" style={{filter: 'drop-shadow(0 2px 6px rgba(6,17,42,0.55))'}}>
            {markers.map(([mx, my], i) => (
              <circle key={`m${i}`} cx={mx} cy={my} r={0.32} stroke={C.gold} strokeWidth={0.08} fill={C.navy} opacity={seg(p, 0, 0.12)} />
            ))}
            {paths.map((pt, i) => {
              const L = pt.len ?? 8;
              const k = EASE.move(seg(p, 0.05 + i * 0.05, 0.32 + i * 0.05));
              const common = {key: i, d: pt.d};
              if (pt.kind === 'pass') return <path {...common} stroke={C.white} strokeWidth={0.07} strokeDasharray="0.22 0.18" {...{opacity: k > 0 ? 1 : 0}} style={{clipPath: `inset(0 ${(1 - k) * 100}% 0 0)`}} />;
              if (pt.kind === 'screen') return <path {...common} stroke={C.white} strokeWidth={0.12} {...drawOn(k, L)} />;
              return <path {...common} stroke={C.gold} strokeWidth={0.085} {...drawOn(k, L)} markerEnd={k > 0.95 ? `url(#${id})` : undefined} />;
            })}
          </g>
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
export const tacticalToReal = (props: TacticalToRealProps = {}) => present(TacticalC, props);

// ------------------------------------------------------------------ 20 scoreboard-flip (split-flap rows)
export type ScoreboardFlipProps = {rows?: number};
const FlapC: PC<ScoreboardFlipProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {h, portrait} = useDims();
  const n = passedProps.rows ?? (portrait ? 6 : 4);
  const rowH = h / n;
  const ent = presentationDirection === 'entering';
  const st = 0.45 / Math.max(1, n - 1);
  return (
    <AbsoluteFill>
      {!ent && p > 0 && <Navy />}
      {Array.from({length: n}, (_, i) => {
        const k = EASE.move(seg(p, i * st, i * st + 0.55));
        const first = k < 0.5;
        if (ent === first) return null; // exiting shows first half of the flip, entering the second
        const ang = ent ? -90 * (1 - (k - 0.5) * 2) : 90 * (k * 2);
        const y0 = i * rowH;
        const shade = 1 - 0.55 * Math.abs(Math.sin((ang * Math.PI) / 180));
        return (
          <Layer key={i} style={{clipPath: `inset(${y0 + 2}px 0 ${h - y0 - rowH + 2}px 0)`, transform: `perspective(${rowH * 6}px) rotateX(${ang}deg)`, transformOrigin: `50% ${y0 + rowH / 2}px`, filter: `brightness(${shade})`}}>
            {children}
          </Layer>
        );
      })}
    </AbsoluteFill>
  );
};
export const scoreboardFlip = (props: ScoreboardFlipProps = {}) => present(FlapC, props);

// ------------------------------------------------------------------ 26 type-match-cut (word fixed, scene swaps beneath)
export type TypeMatchProps = {text?: string; x?: number; y?: number; size?: number; color?: string};
const TypeMatchC: PC<TypeMatchProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h} = useDims();
  if (presentationDirection === 'exiting') return <Layer>{children}</Layer>;
  const inK = EASE.enter(seg(p, 0, 0.22));
  const outK = EASE.exit(seg(p, 0.8, 1));
  const fs = (passedProps.size ?? 0.2) * w;
  return (
    <AbsoluteFill>
      <Layer style={{opacity: seg(p, 0.48, 0.53)}}>{children}</Layer>
      <div
        style={{
          position: 'absolute', left: 0, width: w, top: (passedProps.y ?? 0.42) * h - fs / 2, textAlign: 'center',
          transform: `translateX(${((passedProps.x ?? 0.5) - 0.5) * w}px) translateY(${(1 - inK) * fs * 0.25 - outK * fs * 0.15}px)`,
          fontFamily: FONT.display, fontWeight: 800, fontSize: fs, lineHeight: 1, letterSpacing: '0.01em', color: passedProps.color ?? C.white,
          opacity: inK * (1 - outK), textShadow: '0 6px 40px rgba(6,17,42,0.55)',
        }}
      >
        {(passedProps.text ?? 'READ').toUpperCase()}
      </div>
    </AbsoluteFill>
  );
};
export const typeMatchCut = (props: TypeMatchProps = {}) => present(TypeMatchC, props);

// ------------------------------------------------------------------ 27 freeze-frame (freeze, desaturate, editorial outline, cut)
export type FreezeFrameProps = {cutAt?: number; inset?: number};
const FreezeC: PC<FreezeFrameProps> = ({children, presentationDirection, presentationProgress: p, passedProps, presentationDurationInFrames: D}) => {
  const {w, h, short} = useDims();
  const frame = useCurrentFrame();
  const cutAt = passedProps.cutAt ?? 0.74;
  if (presentationDirection === 'entering') return <Layer style={{opacity: p >= cutAt ? 1 : 0, transform: `scale(${mix(1.035, 1, EASE.enter(seg(p, cutAt, 1)))})`}}>{children}</Layer>;
  const start = Math.max(0, Math.round(frame - p * D)); // frame where the transition began (linear timing)
  const punch = EASE.punch(seg(p, 0.04, 0.3));
  const ins = (passedProps.inset ?? 0.055) * short;
  const draw = EASE.enter(seg(p, 0.1, 0.36));
  const per = 2 * (w + h - 4 * ins);
  return (
    <AbsoluteFill>
      <Layer style={{transform: `scale(${mix(1, 1.05, punch)})`, filter: `grayscale(${EASE.calm(seg(p, 0, 0.22))}) contrast(${mix(1, 1.08, punch)})`}}>
        <Freeze frame={start}>{children}</Freeze>
      </Layer>
      <svg width={w} height={h} style={{position: 'absolute'}}>
        <rect x={ins} y={ins} width={w - 2 * ins} height={h - 2 * ins} fill="none" stroke={C.white} strokeWidth={Math.max(4, short * 0.006)} {...drawOn(draw, per)} />
      </svg>
    </AbsoluteFill>
  );
};
export const freezeFrame = (props: FreezeFrameProps = {}) => present(FreezeC, props);
