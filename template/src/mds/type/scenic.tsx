// MDS v1 · type — dimensional & scenic type: DepthTitle, OccludedTitle, PathText, PhotoFillText, ClubColorText, ScenicType.
import React, {useId} from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Box, C, E2A_PALETTE, FONT, Palette} from '../core/tokens';
import {drawOn, insetReveal, mix, ramp} from '../core/motion';
import {Hardwood, HalfCourtSVG} from '../core/primitives';
import {TypeBaseProps, typeMotion} from './style';
import {TextBox, fontCss, hexMix, useTypeBlock} from './block';

// --------------------------------------------------------------------------------------------- 5 DepthTitle
export type DepthTitleProps = TypeBaseProps & {
  text?: string;
  /** number of stacked extrusion layers (8-16 reads as solid) */
  layers?: number;
  /** px between layers at full depth */
  layerGap?: number;
  /** resting rotation in degrees (keep small: tasteful, not a logo sting) */
  rotateY?: number;
  rotateX?: number;
  /** slow deterministic drift amplitude in degrees after landing (0 = still) */
  drift?: number;
  faceColor?: string;
  /** extrusion colour near the face -> far end */
  sideNear?: string;
  sideFar?: string;
};
/** 3D-feel title: CSS perspective + stacked-layer extrusion (deep gold -> navy), lands from a wider angle. */
export const DepthTitle: React.FC<DepthTitleProps> = ({text = 'Euro step', layers = 16, layerGap = 3.2, rotateY = -18, rotateX = 14, drift = 1.2, faceColor, sideNear, sideFar, ...p}) => {
  const b = useTypeBlock({...p, text}, {level: 1, intensity: 'punch', maxLines: 2});
  if (b.place.hidden) return null;
  const {fit, frame, inAt, lf, mo, palette, align} = b;
  const k = ramp(frame, inAt, Math.round(mo.inDur * 2.2), 'enter');
  const t = Math.max(0, frame - inAt);
  const ry = mix(rotateY * 2.6, rotateY, k) + drift * Math.sin(t / 40) * k;
  const rx = mix(rotateX * 1.8, rotateX, k) + drift * 0.5 * Math.sin(t / 55 + 1) * k;
  const near = sideNear ?? palette.accentDeep;
  const far = sideFar ?? C.navyDeep;
  const face = faceColor ?? palette.text;
  const block = (color: string, extra?: React.CSSProperties) => (
    <div style={{gridArea: '1 / 1', ...extra}}>
      {fit.lines.map((l, i) => <div key={i} style={{...fontCss(b.st, fit.fontSize), color, textShadow: 'none'}}>{l}</div>)}
    </div>
  );
  return (
    <TextBox box={b.place.box} align={align} style={{...p.style, perspective: 1500, opacity: Math.min(ramp(frame, inAt, 5, 'linear'), 1 - lf.outK)}}>
      <div style={{display: 'grid', transformStyle: 'preserve-3d', transform: `translateY(${(1 - k) * 60 - lf.outK * 40}px) rotateX(${rx}deg) rotateY(${ry}deg)`}}>
        {Array.from({length: layers}, (_, j) => {
          const i = layers - j; // far -> near
          return <React.Fragment key={i}>{block(hexMix(near, far, i / layers), {transform: `translateZ(${-i * layerGap * k}px)`})}</React.Fragment>;
        })}
        {block(face, {transform: 'translateZ(0.5px)'})}
      </div>
    </TextBox>
  );
};

// --------------------------------------------------------------------------------------------- 6 OccludedTitle
export type OccludedTitleProps = TypeBaseProps & {
  text?: string;
  /** background plate (full frame, staticFile path or URL) */
  bg?: string;
  /** foreground cut-out with alpha, SAME framing as bg (it is drawn on top of the text) */
  cutout?: string;
  /** navy wash over the plate (0..1) for text contrast; flat, not a gradient */
  wash?: number;
  /** procedural fallback subject when no cut-out exists: a box drawn in front of the text */
  fallbackSubject?: Box;
};
/** Text partially behind a subject: plate, then text, then the subject cut-out on top (faces stay visible). */
export const OccludedTitle: React.FC<OccludedTitleProps> = ({text = 'Coaching', bg = staticFile('mds/type/alfred_court.jpg'), cutout = staticFile('mds/type/alfred_cut.webp'), wash = 0.32, fallbackSubject, ...p}) => {
  const {width} = useVideoConfig();
  const b = useTypeBlock({...p, text, size: p.size ?? 300}, {level: 1, intensity: 'standard', maxLines: 1, fallbackBox: {x: 40, y: 480, w: width - 80, h: 300}});
  const {fit, frame, inAt, lf, mo, align} = b;
  const k = ramp(frame, inAt, Math.round(mo.inDur * 1.8), mo.ease);
  return (
    <AbsoluteFill>
      <Img src={bg} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover'}} />
      <AbsoluteFill style={{background: C.navyDeep, opacity: wash}} />
      {!b.place.hidden && (
        <TextBox box={b.place.box} align={align} valign="bottom" style={p.style}>
          <div style={{overflow: 'hidden'}}>
            <div style={{...fontCss(b.st, fit.fontSize), lineHeight: 0.86, transform: `translateY(${(1 - k) * 100 + lf.outK * 100}%)`}}>{fit.lines[0]}</div>
          </div>
        </TextBox>
      )}
      {cutout ? <Img src={cutout} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover'}} /> : null}
      {!cutout && fallbackSubject && (
        <div style={{position: 'absolute', left: fallbackSubject.x, top: fallbackSubject.y, width: fallbackSubject.w, height: fallbackSubject.h, background: C.navyLift, borderRadius: fallbackSubject.w / 2}} />
      )}
    </AbsoluteFill>
  );
};

// --------------------------------------------------------------------------------------------- 7 PathText
/** SVG arc path (screen coordinates, degrees: 0 = right, 90 = down). Text reads along the drawing direction. */
export const arcPath = (cx: number, cy: number, r: number, a0: number, a1: number) => {
  const p = (a: number) => [cx + r * Math.cos((a * Math.PI) / 180), cy + r * Math.sin((a * Math.PI) / 180)].map((v) => v.toFixed(1)).join(' ');
  const large = Math.abs(a1 - a0) > 180 ? 1 : 0;
  const sweep = a1 > a0 ? 1 : 0;
  return `M ${p(a0)} A ${r} ${r} 0 ${large} ${sweep} ${p(a1)}`;
};
/** Quadratic trajectory (pass / shot arc) from (x0,y0) to (x1,y1) peaking `apex` px above the chord. */
export const trajectoryPath = (x0: number, y0: number, x1: number, y1: number, apex: number) =>
  `M ${x0} ${y0} Q ${(x0 + x1) / 2} ${Math.min(y0, y1) - apex * 2} ${x1} ${y1}`;

export type PathTextProps = Omit<TypeBaseProps, 'box' | 'slots' | 'maxLines'> & {
  text?: string;
  /** path in composition pixels */
  d?: string;
  /** draw the path stroke itself */
  showPath?: boolean;
  strokeColor?: string;
  strokeWidth?: number;
  /** where the text sits along the path, 0..100 % (anchor middle) */
  offset?: number;
  /** text distance from the stroke, px (negative = above) */
  lift?: number;
  /** upper-case the text (default true; set false to keep units like 'm' lower case) */
  caps?: boolean;
};
/** Text along an SVG path (court arc, trajectory). Path draws on first; letters appear as the stroke passes them. */
export const PathText: React.FC<PathTextProps> = ({text = 'Three-point line', d, showPath = true, strokeColor, strokeWidth = 5, offset = 50, lift = -18, caps = true, ...p}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const id = 'mdsPath' + useId().replace(/[^a-zA-Z0-9]/g, '');
  const palette: Palette = p.palette ?? E2A_PALETTE;
  const mo = typeMotion(p.intensity ?? 'standard', p.ease);
  const inAt = p.inAt ?? 0;
  const path = d ?? arcPath(width / 2, height * 0.38, width * 0.38, 200, 340);
  const dur = Math.round(mo.inDur * 2.4);
  const kp = ramp(frame, inAt, dur, 'move');
  const out = ramp(frame, (p.outAt ?? 1e9) - mo.outDur, mo.outDur, 'exit');
  const chars = Array.from(caps ? text.toUpperCase() : text);
  const size = p.size ?? 56;
  const n = chars.length;
  // letters span roughly `span` of the path around `offset`; each appears when the stroke reaches it
  const span = 0.5;
  return (
    <AbsoluteFill style={{opacity: 1 - out, ...p.style}}>
      <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
        <defs><path id={id} d={path} /></defs>
        {showPath && <path d={path} pathLength={1} fill="none" stroke={strokeColor ?? palette.accent} strokeWidth={strokeWidth} strokeLinecap="round" {...drawOn(kp, 1)} />}
        <text fontFamily={FONT.display} fontWeight={700} fontSize={size} letterSpacing="0.06em" fill={p.color ?? palette.text} dy={lift}>
          <textPath href={`#${id}`} startOffset={`${offset}%`} textAnchor="middle">
            {chars.map((c, i) => {
              const at = offset / 100 - span / 2 + (span * i) / Math.max(1, n - 1);
              const o = Math.max(0, Math.min(1, (kp - at) / 0.06 + 0.5));
              return <tspan key={i} opacity={o}>{c}</tspan>;
            })}
          </textPath>
        </text>
      </svg>
    </AbsoluteFill>
  );
};

// --------------------------------------------------------------------------------------------- 8 PhotoFillText
export type PhotoFillTextProps = TypeBaseProps & {
  text?: string;
  src?: string;
  /** vertical focus of the photo inside the letters, 0..100 % */
  focusY?: number;
  /** slow pan of the photo inside the letters (percentage points over 4 s). Not a zoom. */
  pan?: number;
  /** thin outline drawn before the fill (defines the letters on any photo) */
  outline?: boolean;
};
/** Huge condensed caps filled with a photo (background-clip:text). Outline draws on, then the photo fills from the baseline. */
export const PhotoFillText: React.FC<PhotoFillTextProps> = ({text = 'Europe', src = staticFile('mds/type/adria_court.jpg'), focusY = 84, pan = 6, outline = true, ...p}) => {
  const b = useTypeBlock({...p, text, size: p.size ?? 330}, {level: 1, intensity: 'standard', maxLines: 1});
  if (b.place.hidden) return null;
  const {fit, frame, inAt, lf, mo, palette, align, fps} = b;
  const kO = ramp(frame, inAt, Math.round(mo.inDur * 1.4), 'move');
  const kF = ramp(frame, inAt + Math.round(mo.inDur * 0.9), Math.round(mo.inDur * 1.6), mo.ease);
  const t = Math.max(0, frame - inAt) / (4 * fps);
  const line = fit.lines[0];
  const base = {...fontCss(b.st, fit.fontSize), lineHeight: 0.9, gridArea: '1 / 1'} as React.CSSProperties;
  return (
    <TextBox box={b.place.box} align={align} style={{...p.style, opacity: 1 - lf.outK}}>
      <div style={{display: 'grid'}}>
        {outline && <div style={{...base, color: 'transparent', WebkitTextStroke: `2px ${palette.accent}`, clipPath: insetReveal(kO, 'right'), opacity: 1 - 0.5 * kF}}>{line}</div>}
        <div style={{
          ...base, color: 'transparent', backgroundImage: `url(${src})`, backgroundSize: 'cover',
          backgroundPosition: `50% ${focusY + pan * Math.min(1, t) - pan / 2}%`, WebkitBackgroundClip: 'text', backgroundClip: 'text',
          clipPath: insetReveal(kF, 'up'),
        }}>{line}</div>
      </div>
    </TextBox>
  );
};

// --------------------------------------------------------------------------------------------- 9 ClubColorText
export type ClubColors = {primary: string; secondary: string; name?: string};
export type ClubColorTextProps = TypeBaseProps & {
  text?: string;
  colors?: ClubColors;
  mode?: 'twoTone' | 'stripe' | 'outline';
};
/** Team palette type: two-tone fill, stripe or outline per club colours. Default = E2A (white / gold) on navy. */
export const ClubColorText: React.FC<ClubColorTextProps> = ({text = 'Home', colors = {primary: C.white, secondary: C.gold, name: 'E2A'}, mode = 'twoTone', ...p}) => {
  const b = useTypeBlock({...p, text}, {level: 1, intensity: 'standard', maxLines: 1});
  if (b.place.hidden) return null;
  const {fit, frame, inAt, lf, mo, align} = b;
  const k = ramp(frame, inAt, mo.inDur, mo.ease);
  const k2 = ramp(frame, inAt + Math.round(mo.inDur * 0.6), Math.round(mo.inDur * 1.5), 'move');
  const line = fit.lines[0];
  const base = {...fontCss(b.st, fit.fontSize), textShadow: 'none', gridArea: '1 / 1'} as React.CSSProperties;
  let layers: React.ReactNode;
  if (mode === 'twoTone') {
    const split = mix(100, 54, k2);
    layers = <div style={{...base, color: 'transparent', backgroundImage: `linear-gradient(180deg, ${colors.primary} 0 ${split}%, ${colors.secondary} ${split}% 100%)`, WebkitBackgroundClip: 'text', backgroundClip: 'text'}}>{line}</div>;
  } else if (mode === 'stripe') {
    const w = Math.max(10, fit.fontSize * 0.09);
    layers = <div style={{...base, color: 'transparent', backgroundImage: `repeating-linear-gradient(115deg, ${colors.primary} 0 ${w}px, ${colors.secondary} ${w}px ${w * 2}px)`, backgroundPosition: `${(1 - k2) * w * 6}px 0`, WebkitBackgroundClip: 'text', backgroundClip: 'text'}}>{line}</div>;
  } else {
    layers = (
      <>
        <div style={{...base, color: 'transparent', WebkitTextStroke: `${Math.max(2, fit.fontSize * 0.02)}px ${colors.primary}`}}>{line}</div>
        <div style={{...base, color: colors.secondary, clipPath: insetReveal(k2, 'right')}}>{line}</div>
      </>
    );
  }
  return (
    <TextBox box={b.place.box} align={align} style={p.style}>
      <div style={{overflow: 'hidden', padding: '0.05em 0.03em'}}>
        <div style={{display: 'grid', transform: `translateY(${(1 - k) * 105 - lf.outK * 105}%)`}}>{layers}</div>
      </div>
    </TextBox>
  );
};

// --------------------------------------------------------------------------------------------- 10 ScenicType
export type ScenicTypeProps = Omit<TypeBaseProps, 'box' | 'slots'> & {
  text?: string;
  /** floor surface: procedural hardwood (owned) or flat navy court */
  surface?: 'hardwood' | 'navy';
  /** plane tilt in degrees (60-70 = broadcast high camera) */
  tilt?: number;
  /** court lines on the plane */
  courtLines?: boolean;
  /** paint opacity: < 1 lets the floor grain through, like real floor paint */
  paint?: number;
  /** painted text position: 0 = centred on the half-court line, 1 = 4 m towards the basket */
  textAt?: number;
};
/** Type painted on a court floor: a CSS 3D plane (perspective) with the word rolled on like floor paint. */
export const ScenicType: React.FC<ScenicTypeProps> = ({text = 'More than a game', surface = 'hardwood', tilt = 54, courtLines = true, paint = 0.9, textAt = 0, ...p}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const palette: Palette = p.palette ?? E2A_PALETTE;
  const mo = typeMotion(p.intensity ?? 'calm', p.ease);
  const inAt = p.inAt ?? 0;
  // geometry (plane px): full court, far baseline at FAR, rotation origin 1000 px in front of the half-court line,
  // mapped to just below the frame bottom, so the painted text sits in the lower-middle of the frame.
  const courtW = width * 1.45;
  const pxm = courtW / 15.6;
  const planeW = width * 4, FAR = 600, halfY = FAR + 14 * pxm, originY = halfY + 1000, planeH = originY + 520;
  const b = useTypeBlock({...p, text, size: p.size ?? 300, box: {x: 0, y: 0, w: courtW * 0.96, h: 640}}, {level: 1, intensity: 'calm', maxLines: 2});
  const k = ramp(frame, inAt, Math.round(mo.inDur * 2.2), 'calm');
  const kCam = ramp(frame, inAt - 10, 100, 'calm');
  const out = ramp(frame, (p.outAt ?? 1e9) - mo.outDur, mo.outDur, 'exit');
  const color = p.color ?? palette.text;
  const lineStroke = surface === 'hardwood' ? C.navy : C.white;
  const lineOp = surface === 'hardwood' ? 0.8 : 0.3;
  const svgH = 14.6 * pxm;
  const textY = halfY - textAt * 4 * pxm;
  // Painted text is drawn FLAT at its projected position (scale from the same perspective maths as the plane).
  // Reason: in the headless renderer (swangle) anything inside the rotateX plane except large tiles comes out sheared
  // (HTML text, SVG text and canvas bitmaps all tested). An affine fit of a small area is visually exact enough.
  const th = tilt + 3 * (1 - kCam);
  const P = 1100, oy = height * 0.22, baseY = height + 200 + 50 * (1 - kCam);
  const project = (dist: number) => {
    const t = (th * Math.PI) / 180;
    const Y = baseY - dist * Math.cos(t), z = -dist * Math.sin(t);
    const sc = P / (P - z);
    return {y: oy + (Y - oy) * sc, s: sc};
  };
  const lh = b.fit.fontSize * b.st.lineHeight;
  const blockH = b.fit.lines.length * lh;
  const dC = originY - textY;
  const c = project(dC), top = project(dC + blockH / 2), bot = project(dC - blockH / 2);
  const sy = (bot.y - top.y) / blockH;
  return (
    <AbsoluteFill style={{background: C.navyDeep, perspective: 1100, perspectiveOrigin: '50% 22%', overflow: 'hidden', ...p.style}}>
      <div style={{
        position: 'absolute', left: (width - planeW) / 2, top: height + 200 - originY, width: planeW, height: planeH,
        transformOrigin: `50% ${originY}px`, transform: `translateY(${50 * (1 - kCam)}px) rotateX(${tilt + 3 * (1 - kCam)}deg)`,
      }}>
        {surface === 'hardwood' ? <Hardwood seed={7} /> : <AbsoluteFill style={{background: C.navyLift}} />}
        {courtLines && (
          <>
            <HalfCourtSVG stroke={lineStroke} width={0.06} opacity={lineOp} style={{position: 'absolute', left: (planeW - courtW) / 2, top: FAR - 0.3 * pxm, width: courtW}} />
            <HalfCourtSVG stroke={lineStroke} width={0.06} opacity={lineOp} style={{position: 'absolute', left: (planeW - courtW) / 2, top: FAR + 13.7 * pxm, width: courtW, height: svgH, transform: 'scaleY(-1)'}} />
          </>
        )}
      </div>
      {/* horizon falloff: the far floor dissolves into the arena dark (flat colour band, no glow) */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: height * 0.2, background: C.navyDeep}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: height * 0.2 - 2, height: 220, background: `linear-gradient(${C.navyDeep}, rgba(6,17,42,0))`}} />
      <div style={{position: 'absolute', left: 0, width, top: c.y, height: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: paint * (1 - out)}}>
        <div style={{transform: `scale(${c.s}, ${sy})`, clipPath: insetReveal(k, 'right')}}>
          {b.fit.lines.map((l, i) => <div key={i} style={{...fontCss(b.st, b.fit.fontSize), color, textAlign: 'center', textShadow: 'none'}}>{l}</div>)}
        </div>
      </div>
    </AbsoluteFill>
  );
};
