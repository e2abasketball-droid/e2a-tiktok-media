// E2A Weekly MG Library v1 — EDITING components (8) + DemoPlate.
// Owner rule: NO automatic photo zoom. Only ControlledZoom scales, and only with explicit from/to values (defaults = 1 → no zoom).
// Photo25D moves layers laterally (parallax ≤ 80 px), never scales them.
import React from 'react';
import {AbsoluteFill, Freeze, Img, staticFile} from 'remotion';
import {useClock, C, W, H, clamp01} from './theme';
import {Display, Label} from './base';
import {DemoSilhouette} from './players';

/** procedural arena plate (no third-party image): dark stands, lit court in perspective */
export const DemoPlate: React.FC<{tint?: string}> = ({tint = '#C9A24D'}) => (
  <AbsoluteFill style={{background: `linear-gradient(180deg, #0A1428 0%, #14284D 44%, #2B2418 45%, #6B5132 70%, #3A2C1C 100%)`}}>
    <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
      {Array.from({length: 7}).map((_, i) => <rect key={i} x={0} y={120 + i * 100} width={W} height={50} fill="#fff" opacity={0.03 + (i % 2) * 0.02} />)}
      {Array.from({length: 10}).map((_, i) => <circle key={'l' + i} cx={60 + i * 106} cy={90} r={18} fill="#FFF6DD" opacity={0.5} />)}
      <g fill="none" stroke="#F4E6C6" strokeWidth={5} opacity={0.6}>
        <path d="M -200 1920 L 220 870 L 860 870 L 1280 1920" />
        <path d="M 300 1920 L 420 1080 L 660 1080 L 780 1920" />
        <ellipse cx={540} cy={1080} rx={130} ry={38} />
      </g>
      <rect x={0} y={860} width={W} height={1060} fill={tint} opacity={0.06} />
    </svg>
  </AbsoluteFill>
);

/** plate: photo from public/ (src) or the procedural DemoPlate */
export const Plate: React.FC<{src?: string; focus?: [number, number]; dx?: number; dy?: number; filter?: string}> = ({src, focus = [0.5, 0.5], dx = 0, dy = 0, filter}) => (
  <AbsoluteFill style={{overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: -90, top: -90, width: W + 180, height: H + 180, transform: `translate(${dx}px, ${dy}px)`, filter}}>
      {src ? <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: `${focus[0] * 100}% ${focus[1] * 100}%`}} />
        : <DemoPlate />}
    </div>
  </AbsoluteFill>
);

/**
 * FreezeFrame — plays children, then at `freezeAt` s freezes them with a white flash, desaturation, corner brackets and a label.
 * @param children content to freeze (anything that reads useCurrentFrame) · @param freezeAt seconds (0.8) · @param label ('FREEZE')
 * @param push explicit scale on freeze (1 = none; ≤ 1.06) · @example <FreezeFrame freezeAt={0.9} label="WATCH THE HELP"><MyClip/></FreezeFrame>
 */
export type FreezeFrameProps = {children: React.ReactNode; freezeAt?: number; label?: string; push?: number; at?: number};
export const FreezeFrame: React.FC<FreezeFrameProps> = ({children, freezeAt = 0.8, label = 'FREEZE', push = 1, at = 0}) => {
  const {look, t, fps} = useClock(at);
  const fz = t >= at + freezeAt;
  const k = clamp01((t - at - freezeAt) / 0.25);
  const flash = fz ? Math.max(0, 1 - (t - at - freezeAt) / 0.18) : 0;
  const sc = 1 + (Math.min(1.06, push) - 1) * k;
  const br = (s: React.CSSProperties) => <div style={{position: 'absolute', width: 90, height: 90, borderColor: look.accent, borderStyle: 'solid', borderWidth: 0, ...s}} />;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{transform: `scale(${sc})`, filter: fz ? `saturate(${1 - 0.75 * k}) contrast(${1 + 0.1 * k})` : undefined}}>
        {fz ? <Freeze frame={Math.round((at + freezeAt) * fps)}>{children}</Freeze> : children}
      </AbsoluteFill>
      <AbsoluteFill style={{background: '#fff', opacity: flash * 0.85}} />
      {fz && (
        <AbsoluteFill style={{opacity: k}}>
          {br({left: 90, top: 330, borderLeftWidth: 6, borderTopWidth: 6})}{br({right: 90, top: 330, borderRightWidth: 6, borderTopWidth: 6})}
          {br({left: 90, bottom: 440, borderLeftWidth: 6, borderBottomWidth: 6})}{br({right: 90, bottom: 440, borderRightWidth: 6, borderBottomWidth: 6})}
          <div style={{position: 'absolute', left: 0, right: 0, top: 360, display: 'flex', justifyContent: 'center'}}>
            <div style={{background: look.accent, padding: '6px 22px', transform: look.skew ? `skewX(${look.skew}deg)` : undefined}}>
              <Display size={54} color={C.navy} noSkew>{label}</Display>
            </div>
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

/**
 * Photo25D — 2.5D layered parallax from a plate + a cut-out (same canvas): plate drifts slowly, cut-out faster, optional text layer in between.
 * Lateral motion only (≤ 80 px), NO zoom. @param plate · @param cut (cut-out png; DemoSilhouette if omitted) · @param drift [dx, dy] px for the nearest layer
 * @param title text drawn BETWEEN plate and cut-out only if `textBehind` (else in front) · @example <Photo25D plate="weekly/ep2/img/a.jpg" cut="weekly/ep2/cut/a.png" drift={[-60,0]}/>
 */
export type Photo25DProps = {plate?: string; cut?: string; drift?: [number, number]; dur?: number; at?: number; title?: string; textBehind?: boolean; focus?: [number, number]};
export const Photo25D: React.FC<Photo25DProps> = ({plate, cut, drift = [-60, -10], dur = 2.5, at = 0, title, textBehind = false, focus}) => {
  const {look, t} = useClock(at);
  const k = clamp01((t - at) / dur);
  const e = k * (2 - k);
  const dx = Math.max(-80, Math.min(80, drift[0])), dy = Math.max(-80, Math.min(80, drift[1]));
  const text = title ? (
    <div style={{position: 'absolute', left: 70, right: 70, top: 400 + dy * 0.5 * e, transform: `translateX(${dx * 0.55 * e}px)`}}>
      <Display size={150} style={{textShadow: '0 6px 30px rgba(0,0,0,0.5)'}}>{title}</Display>
    </div>
  ) : null;
  return (
    <AbsoluteFill>
      <Plate src={plate} focus={focus} dx={dx * 0.25 * e} dy={dy * 0.25 * e} filter="brightness(0.72) saturate(1.05)" />
      <AbsoluteFill style={{background: `linear-gradient(180deg, ${look.bgDeep}AA 0%, transparent 35%, transparent 60%, ${look.bgDeep}EE 100%)`}} />
      {textBehind && text}
      <div style={{position: 'absolute', left: 120 + dx * e, top: 560 + dy * e, WebkitMaskImage: 'linear-gradient(180deg,#000 70%,transparent 100%)', maskImage: 'linear-gradient(180deg,#000 70%,transparent 100%)'}}>
        {cut ? <Img src={staticFile(cut)} style={{width: 840, height: 1000, objectFit: 'contain', filter: 'drop-shadow(0 20px 40px rgba(0,0,0,0.6))'}} /> : <DemoSilhouette w={840} h={1000} />}
      </div>
      {!textBehind && text}
    </AbsoluteFill>
  );
};

/**
 * MaskReveal — reveals children through an animated mask: 'circle' (iris from a point), 'diagonal', 'bars', 'up'.
 * @param shape · @param origin [x,y] px for 'circle' · @param dur (0.6) · @example <MaskReveal shape="circle" origin={[540,800]}><Plate/></MaskReveal>
 */
export type MaskRevealProps = {children: React.ReactNode; shape?: 'circle' | 'diagonal' | 'bars' | 'up'; origin?: [number, number]; dur?: number; at?: number; edge?: boolean};
export const MaskReveal: React.FC<MaskRevealProps> = ({children, shape = 'circle', origin = [540, 860], dur = 0.6, at = 0, edge = true}) => {
  const {look, P} = useClock(at);
  const p = P(0, dur);
  let clip = '';
  if (shape === 'circle') clip = `circle(${p * 2300}px at ${origin[0]}px ${origin[1]}px)`;
  else if (shape === 'diagonal') { const xx = -600 + p * (W + 1200); clip = `polygon(0 0, ${xx}px 0, ${xx - 500}px 100%, 0 100%)`; }
  else if (shape === 'up') clip = `inset(${(1 - p) * 100}% 0 0 0)`;
  return (
    <AbsoluteFill>
      {shape === 'bars' ? Array.from({length: 6}).map((_, i) => {
        const q = P(i * 0.05, dur);
        return <AbsoluteFill key={i} style={{clipPath: `inset(${(i * 100) / 6}% ${(1 - q) * 100}% ${100 - ((i + 1) * 100) / 6}% 0)`}}>{children}</AbsoluteFill>;
      }) : <AbsoluteFill style={{clipPath: clip}}>{children}</AbsoluteFill>}
      {edge && shape === 'circle' && p > 0 && p < 1 && (
        <div style={{position: 'absolute', left: origin[0] - p * 2300, top: origin[1] - p * 2300, width: p * 4600, height: p * 4600, borderRadius: '50%', border: `${Math.max(2, look.ruleW)}px solid ${look.accent}`}} />
      )}
    </AbsoluteFill>
  );
};

/**
 * TextBehindSubject — big word between the plate and the subject cut-out (magazine look). Use only when the word stays readable
 * (the subject should cover ≤ 25 % of it; EP001 lesson: headlines that matter go IN FRONT). @param text · @param plate · @param cut
 * @example <TextBehindSubject text="MVP" plate="…jpg" cut="…png"/>
 */
export type TextBehindSubjectProps = {text: string; plate?: string; cut?: string; at?: number; top?: number; size?: number};
export const TextBehindSubject: React.FC<TextBehindSubjectProps> = ({text, plate, cut, at = 0, top = 330, size = 400}) => {
  const {look, P} = useClock(at);
  const p = P(0.1, 0.5);
  return (
    <AbsoluteFill>
      <Plate src={plate} filter="brightness(0.6)" />
      <AbsoluteFill style={{background: `linear-gradient(180deg, ${look.bgDeep}99 0%, transparent 40%, ${look.bgDeep}EE 100%)`}} />
      <div style={{position: 'absolute', left: 0, right: 0, top, textAlign: 'center', overflow: 'hidden'}}>
        <div style={{transform: `translateY(${(1 - p) * 100}%)`}}><Display size={size} color={look.accent}>{text}</Display></div>
      </div>
      <div style={{position: 'absolute', left: 190, top: 640, opacity: P(0, 0.3), WebkitMaskImage: 'linear-gradient(180deg,#000 70%,transparent 100%)', maskImage: 'linear-gradient(180deg,#000 70%,transparent 100%)'}}>
        {cut ? <Img src={staticFile(cut)} style={{width: 700, height: 900, objectFit: 'contain'}} /> : <DemoSilhouette w={700} h={900} />}
      </div>
    </AbsoluteFill>
  );
};

/**
 * SportsWipe — transition A → B with 3 slanted bands (accent, deep gold, navy) crossing the frame at `cut` s.
 * @param a outgoing content · @param b incoming content · @param cut seconds of the switch (1.0) · @param dur band travel (0.55)
 * @example <SportsWipe a={<ShotA/>} b={<ShotB/>} cut={1.2}/>
 */
export type SportsWipeProps = {a: React.ReactNode; b: React.ReactNode; cut?: number; dur?: number; at?: number};
export const SportsWipe: React.FC<SportsWipeProps> = ({a, b, cut = 1.0, dur = 0.55, at = 0}) => {
  const {look, t, s} = useClock(at);
  const d = dur / s;
  const u = clamp01((t - at - cut + d / 2) / d);
  const ang = look.id === 'global' ? 0 : look.id === 'fastbreak' ? -22 : -12;
  const band = (i: number, col: string) => {
    const lag = i * 0.08;
    const v = clamp01((u - lag) / (1 - 0.16));
    const xx = -1.8 * W + v * 3.6 * W;
    return <div key={i} style={{position: 'absolute', top: -500, height: H + 1000, left: xx, width: W * 0.75, background: col, transform: `rotate(${ang}deg)`}} />;
  };
  return (
    <AbsoluteFill>
      {t - at < cut ? a : b}
      {u > 0 && u < 1 && <AbsoluteFill style={{overflow: 'hidden'}}>{band(0, look.accent)}{band(1, look.accent2)}{band(2, look.bgDeep)}</AbsoluteFill>}
    </AbsoluteFill>
  );
};

/**
 * ControlledZoom — EXPLICIT zoom only (owner rule: no auto photo zoom). Scales children from `from` to `to` around `focus` between start and end s.
 * Capped to 1.6; defaults from = to = 1 (no zoom) so nothing moves unless asked. @example <ControlledZoom from={1} to={1.25} focus={[0.5,0.35]} start={0.3} end={2}><Plate/></ControlledZoom>
 */
export type ControlledZoomProps = {children: React.ReactNode; from?: number; to?: number; focus?: [number, number]; start?: number; end?: number; at?: number; reticle?: boolean};
export const ControlledZoom: React.FC<ControlledZoomProps> = ({children, from = 1, to = 1, focus = [0.5, 0.5], start = 0, end = 1.5, at = 0, reticle = true}) => {
  const {look, t} = useClock(at);
  const k = clamp01((t - at - start) / Math.max(0.01, end - start));
  const e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
  const cap = (v: number) => Math.max(1, Math.min(1.6, v));
  const sc = cap(from) + (cap(to) - cap(from)) * e;
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${sc})`, transformOrigin: `${focus[0] * 100}% ${focus[1] * 100}%`}}>{children}</AbsoluteFill>
      {reticle && to !== from && k > 0 && (
        <div style={{position: 'absolute', left: focus[0] * W - 60, top: focus[1] * H - 60, width: 120, height: 120, border: `2px solid ${look.accent}`, opacity: Math.sin(Math.PI * k) * 0.9, borderRadius: look.id === 'premium' ? 60 : 0}} />
      )}
    </AbsoluteFill>
  );
};

/**
 * SelectiveFocus — keeps a circle around `focus` sharp and blurs + darkens the rest (rack-focus in over 0.5 s).
 * @param children content (rendered twice: use for photos/graphics, not heavy video) · @param focus [x,y] px · @param radius px (300) · @param blur px (10)
 * @example <SelectiveFocus focus={[540,900]} radius={280}><Plate/></SelectiveFocus>
 */
export type SelectiveFocusProps = {children: React.ReactNode; focus?: [number, number]; radius?: number; blur?: number; at?: number; label?: string};
export const SelectiveFocus: React.FC<SelectiveFocusProps> = ({children, focus = [540, 900], radius = 300, blur = 10, at = 0, label}) => {
  const {look, P} = useClock(at);
  const k = P(0, 0.5);
  const mask = `radial-gradient(circle ${radius}px at ${focus[0]}px ${focus[1]}px, #000 70%, transparent 100%)`;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{filter: `blur(${blur * k}px) brightness(${1 - 0.45 * k})`}}>{children}</AbsoluteFill>
      <AbsoluteFill style={{WebkitMaskImage: mask, maskImage: mask, opacity: k}}>{children}</AbsoluteFill>
      <div style={{position: 'absolute', left: focus[0] - radius, top: focus[1] - radius, width: radius * 2, height: radius * 2, borderRadius: '50%',
        border: `${look.id === 'global' ? 1 : 3}px ${look.id === 'global' ? 'dashed' : 'solid'} ${look.accent}`, opacity: k * 0.8}} />
      {label && <div style={{position: 'absolute', left: 0, right: 0, top: focus[1] + radius + 20, textAlign: 'center', opacity: P(0.3, 0.3)}}><Label size={28} color={look.accent}>{label}</Label></div>}
    </AbsoluteFill>
  );
};

/**
 * LightSweep — diagonal light band crossing children once (logo/title polish). @param delay s before the sweep (0.3) · @param dur (0.9) · @param width band px (260)
 * @example <LightSweep><Display size={200}>MVP</Display></LightSweep>
 */
export type LightSweepProps = {children: React.ReactNode; delay?: number; dur?: number; width?: number; at?: number; style?: React.CSSProperties};
export const LightSweep: React.FC<LightSweepProps> = ({children, delay = 0.3, dur = 0.9, width = 260, at = 0, style}) => {
  const {t, s} = useClock(at);
  const u = clamp01((t - at - delay / s) / (dur / s));
  return (
    <div style={{position: 'relative', display: 'inline-block', ...style}}>
      {children}
      {u > 0 && u < 1 && (
        <div style={{position: 'absolute', inset: 0, overflow: 'hidden', mixBlendMode: 'screen', pointerEvents: 'none'}}>
          <div style={{position: 'absolute', top: '-50%', height: '200%', left: `calc(${-20 + u * 140}% - ${width}px)`, width, transform: 'rotate(18deg)',
            background: 'linear-gradient(90deg, transparent 0%, rgba(255,246,220,0.85) 50%, transparent 100%)'}} />
        </div>
      )}
    </div>
  );
};
