// MDS photo — photo animation components (Weekly Report, E2A Stories, Team Tours).
// Owner rule: NO automatic Ken Burns zooms. Motion comes from separated layers (parallax), light, focus, masks and
// graphics passing in front of / behind the subject. Faces and anatomy are never warped: cutouts are original pixels.
// Every component is a pure function of useCurrentFrame(); timing props are frames relative to its own Sequence.
import React from 'react';
import {AbsoluteFill, Img, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, DUR, E2A_PALETTE, EASE, FONT, Palette, TRACK, TYPE} from '../core/tokens';
import {clamp01, insetReveal, mix, ramp, rng, springAt, stagger} from '../core/motion';
import {placeAvoiding, Subject} from '../core/layout';
import {Field} from '../core/primitives';
import {boxIn, coverRect, Framing, NBox, PhotoLayers, Rect, src} from './layers';

const rectStyle = (r: Rect, dx = 0, dy = 0): React.CSSProperties => ({
  position: 'absolute',
  left: r.left,
  top: r.top,
  width: r.width,
  height: r.height,
  transform: `translate3d(${dx.toFixed(2)}px, ${dy.toFixed(2)}px, 0)`,
});

/** One aligned layer image at a rect with a parallax offset. */
const LayerImg: React.FC<{file: string; r: Rect; dx?: number; dy?: number; style?: React.CSSProperties}> = ({file, r, dx = 0, dy = 0, style}) => (
  <Img src={src(file)} style={{...rectStyle(r, dx, dy), objectFit: 'fill', ...style}} />
);

/** Parallax travel for a layer at relative depth `depth` (0 = far, 1 = subject plane, >1 = foreground). */
const travel = (t: number, drift: {x: number; y: number}, depth: number) => ({dx: (t - 0.5) * drift.x * depth, dy: (t - 0.5) * drift.y * depth});

type Base = {photo: PhotoLayers; framing?: Framing; dur?: number; palette?: Palette};

const useDur = (dur?: number) => {
  const {durationInFrames} = useVideoConfig();
  return dur ?? durationInFrames;
};

// ------------------------------------------------------------------ ParallaxPhoto
export type ParallaxPhotoProps = Base & {
  /** total travel in px of the SUBJECT plane over the clip (bg travels 30 %, fg 160 %) */
  drift?: {x: number; y: number};
  /** background depth-of-field blur in px (0 = sharp) */
  dof?: number;
  /** one motivated push (max 4 % scale on all layers together). Off by default: use 1-2 per video at most. */
  push?: number;
  bgDepth?: number;
  fgDepth?: number;
};

export const ParallaxPhoto: React.FC<ParallaxPhotoProps> = ({photo, framing, dur, drift = {x: 36, y: -8}, dof = 3, push = 0, bgDepth = 0.3, fgDepth = 1.6}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const D = useDur(dur);
  const r = coverRect(photo.aspect, W, H, framing, 1.08);
  const t = ramp(f, 0, D, 'calm');
  const bg = travel(t, drift, bgDepth);
  const sj = travel(t, drift, 1);
  const fg = travel(t, drift, fgDepth);
  const p = 1 + Math.min(0.04, Math.max(0, push)) * ramp(f, 0, D, 'calm');
  const blur = dof * ramp(f, 0, Math.min(D, DUR.dramatic), 'calm');
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: C.navyDeep, transform: `scale(${p})`}}>
      <LayerImg file={photo.plate} r={r} dx={bg.dx} dy={bg.dy} style={{filter: blur > 0.05 ? `blur(${blur.toFixed(2)}px)` : undefined}} />
      <LayerImg file={photo.subject} r={r} dx={sj.dx} dy={sj.dy} />
      {photo.fg && <LayerImg file={photo.fg} r={r} dx={fg.dx} dy={fg.dy} />}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ LightSweepPhoto
export type LightSweepPhotoProps = Base & {
  /** frame where the sweep starts / its duration */
  at?: number;
  sweepDur?: number;
  /** warm gold or cool white light */
  tone?: 'gold' | 'white';
  intensity?: number;
};

export const LightSweepPhoto: React.FC<LightSweepPhotoProps> = ({photo, framing, dur, at = 12, sweepDur = 54, tone = 'gold', intensity = 0.55}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const D = useDur(dur);
  const r = coverRect(photo.aspect, W, H, framing, 1.06);
  const t = ramp(f, 0, D, 'calm');
  const bg = travel(t, {x: 24, y: 0}, 0.3);
  const sj = travel(t, {x: 24, y: 0}, 1);
  const k = ramp(f, at, sweepDur, 'move');
  const col = tone === 'gold' ? '255,234,196' : '255,255,255'; // warm white: pure gold on dark fabric reads olive
  const bandX = mix(-60, 160, k); // % across the frame
  const band = (a: number, wPct: number) =>
    `linear-gradient(105deg, rgba(${col},0) ${bandX - wPct}%, rgba(${col},${a}) ${bandX}%, rgba(${col},0) ${bandX + wPct}%)`;
  const env = Math.sin(clamp01(k) * Math.PI); // light only while passing
  const mask = `url(${src(photo.subject)})`;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: C.navyDeep}}>
      <LayerImg file={photo.plate} r={r} dx={bg.dx} dy={bg.dy} style={{filter: `brightness(${(0.86 + 0.08 * env).toFixed(3)})`}} />
      <AbsoluteFill style={{background: band(0.34 * intensity * env, 22), mixBlendMode: 'screen'}} />
      <LayerImg file={photo.subject} r={r} dx={sj.dx} dy={sj.dy} />
      {/* rim light confined to the subject's own alpha (mask = the cutout itself) */}
      <div
        style={{
          ...rectStyle(r, sj.dx, sj.dy),
          background: band(0.5 * intensity * env, 3.5),
          mixBlendMode: 'screen',
          WebkitMaskImage: mask,
          maskImage: mask,
          WebkitMaskSize: '100% 100%',
          maskSize: '100% 100%',
        }}
      />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ EditorialPhoto
export type EditorialPhotoProps = Base & {
  /** big display word placed BEHIND the subject (the subject occludes it; it never covers the face) */
  word?: string;
  /** small name / caption IN FRONT, auto-placed away from the subject and head */
  title?: string;
  kicker?: string;
  /** vertical position of the back word, as a fraction of the subject box from its top (0 = head line) */
  wordAt?: number;
  inAt?: number;
};

export const EditorialPhoto: React.FC<EditorialPhotoProps> = ({photo, framing, dur, palette = E2A_PALETTE, word = 'FOUNDERS', title = 'Built between two basketball cultures', kicker = 'E2A Stories', wordAt = 0.02, inAt = 6}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const D = useDur(dur);
  const r = coverRect(photo.aspect, W, H, framing, 1.06);
  const t = ramp(f, 0, D, 'calm');
  const bg = travel(t, {x: 30, y: 0}, 0.25);
  const wd = travel(t, {x: 30, y: 0}, 0.6); // the word lives between plate and subject: mid depth
  const sj = travel(t, {x: 30, y: 0}, 1);
  const sb = photo.subjectBox ? boxIn(r, photo.subjectBox) : {x: W * 0.35, y: H * 0.35, w: W * 0.3, h: H * 0.5};
  const hb = photo.headBox ? boxIn(r, photo.headBox) : {x: sb.x, y: sb.y, w: sb.w, h: sb.h * 0.14};
  const fontSize = Math.min(W * 0.36, (W * 1.05) / Math.max(4, word.length * 0.5));
  const wordY = sb.y + wordAt * sb.h - fontSize * 0.55;
  const kw = ramp(f, inAt, DUR.slow + 6, 'enter');
  // front caption: pick a slot that clears the subject and head
  const subjects: Subject[] = [
    {...sb, kind: 'player'},
    {...hb, kind: 'face'},
  ];
  const cw = W - 64 - 150;
  const slots = [
    {x: 64, y: H - 470 - 200, w: cw, h: 190},
    {x: 64, y: 260, w: cw, h: 190},
    {x: 64, y: sb.y + sb.h * 0.3, w: Math.max(200, sb.x - sb.w * 0.18 - 64 - 28), h: 260}, // left of the gold frame
    {x: sb.x + sb.w + 32, y: sb.y + sb.h * 0.3, w: Math.max(200, W - 150 - sb.x - sb.w - 32), h: 260},
  ];
  const slot = placeAvoiding(slots, subjects, W, H).box;
  const kc = ramp(f, inAt + 14, DUR.std, 'enter');
  const lineK = ramp(f, inAt + 8, DUR.slow, 'enter');
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: C.navyDeep}}>
      <LayerImg file={photo.plate} r={r} dx={bg.dx} dy={bg.dy} style={{filter: 'brightness(0.62) saturate(0.85)'}} />
      {/* navy grade on the plate so type reads; subject stays natural */}
      <AbsoluteFill style={{background: `linear-gradient(180deg, ${palette.bg}CC 0%, ${palette.bg}55 45%, ${palette.bg}AA 100%)`}} />
      {/* BEHIND: display word + gold frame shape */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: wordY,
          textAlign: 'center',
          transform: `translate3d(${wd.dx}px, ${(1 - kw) * 40}px, 0)`,
          clipPath: insetReveal(kw, 'up'),
          fontFamily: FONT.display,
          fontWeight: 800,
          fontSize,
          lineHeight: 0.9,
          letterSpacing: `${mix(0.08, -0.01, kw).toFixed(3)}em`,
          color: palette.text,
          opacity: 0.94,
          whiteSpace: 'nowrap',
        }}
      >
        {word}
      </div>
      <div
        style={{
          position: 'absolute',
          left: sb.x - sb.w * 0.18 + wd.dx,
          top: sb.y + sb.h * 0.18,
          width: sb.w * 1.36,
          height: sb.h * 0.62,
          border: `3px solid ${palette.accent}`,
          clipPath: insetReveal(lineK, 'down'),
          opacity: 0.9,
        }}
      />
      <LayerImg file={photo.subject} r={r} dx={sj.dx} dy={sj.dy} />
      {/* IN FRONT: gold rule crossing low (below the waist, never over the head) + caption */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: sb.y + sb.h * 0.74 + sj.dy,
          height: 4,
          width: W * lineK,
          background: palette.accent,
        }}
      />
      <div style={{position: 'absolute', left: slot.x, top: slot.y, width: slot.w, opacity: kc, transform: `translateY(${(1 - kc) * 18}px)`}}>
        <div style={{fontFamily: FONT.sub, fontWeight: 700, fontSize: TYPE.label, letterSpacing: TRACK.label, textTransform: 'uppercase', color: palette.accent}}>{kicker}</div>
        <div style={{fontFamily: FONT.display, fontWeight: 700, fontSize: TYPE.h3, lineHeight: 1.02, color: palette.text, marginTop: 10, maxWidth: 760}}>{title}</div>
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ PhotoStack
export type PhotoStackProps = {
  photos: {file: string; aspect: number; caption?: string}[];
  /** frame of the first print landing, frames between prints (total stagger capped at 15 f) */
  inAt?: number;
  step?: number;
  seed?: number;
  palette?: Palette;
  printWidth?: number;
};

/** resting offsets (px from the stack centre) and rotation (deg) of prints 1..4; the last print lands on top */
const FAN: [number, number, number][] = [
  [-170, -170, -7],
  [150, -120, 5],
  [0, 330, -2],
  [-40, 80, 3],
];

export const PhotoStack: React.FC<PhotoStackProps> = ({photos, inAt = 4, step = 7, seed = 7, palette = E2A_PALETTE, printWidth = 640}) => {
  const f = useCurrentFrame();
  const {width: W, height: H, fps} = useVideoConfig();
  const rand = rng(seed);
  const n = photos.length;
  const cx = (W - 150 + 64) / 2;
  const cy = H * 0.44;
  return (
    <Field color={palette.bg} vignette={0.4}>
      {photos.map((p, i) => {
        const fan = FAN[i % FAN.length];
        const rot = fan[2] + (rand() - 0.5) * 3;
        const ox = fan[0] + (rand() - 0.5) * 30;
        const oy = fan[1] + (rand() - 0.5) * 30;
        const at = inAt + stagger(i, n, step, 15);
        const s = springAt(f, fps, at, 'soft');
        const pw = p.aspect >= 1 ? printWidth : printWidth * 0.62;
        const ph = pw / p.aspect;
        const border = 16;
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: cx + ox - pw / 2 - border,
              top: cy + oy - ph / 2 - border,
              width: pw,
              height: ph,
              padding: border,
              paddingBottom: border * 3.2,
              background: '#F3EFE6',
              boxShadow: '0 24px 60px rgba(0,0,0,0.45), 0 2px 6px rgba(0,0,0,0.35)',
              opacity: clamp01(s * 1.6),
              transform: `translateY(${(1 - s) * -140}px) rotate(${(rot + (1 - s) * rot * 1.6).toFixed(2)}deg) scale(${mix(1.06, 1, s).toFixed(4)})`,
            }}
          >
            <Img src={src(p.file)} style={{width: pw, height: ph, objectFit: 'cover', display: 'block'}} />
            {p.caption && (
              <div style={{position: 'absolute', left: border, bottom: border * 0.8, fontFamily: FONT.sub, fontWeight: 600, fontSize: 24, color: C.navy, letterSpacing: TRACK.caps}}>{p.caption}</div>
            )}
          </div>
        );
      })}
    </Field>
  );
};

// ------------------------------------------------------------------ PortraitSwap
export type PortraitSwapProps = {a: PhotoLayers; b: PhotoLayers; framingA?: Framing; framingB?: Framing; at?: number; swapDur?: number; palette?: Palette; dur?: number};

export const PortraitSwap: React.FC<PortraitSwapProps> = ({a, b, framingA, framingB, at = 40, swapDur = DUR.slow + 4, palette = E2A_PALETTE, dur}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const D = useDur(dur);
  const k = ramp(f, at, swapDur, 'move');
  const slant = W * 0.32;
  const edge = mix(-20, W + slant + 20, k); // x of the mask edge at the top
  const poly = `polygon(0px 0px, ${edge}px 0px, ${edge - slant}px ${H}px, 0px ${H}px)`;
  const ra = coverRect(a.aspect, W, H, framingA, 1.06);
  const rb = coverRect(b.aspect, W, H, framingB, 1.06);
  const t = ramp(f, 0, D, 'calm');
  const pa = travel(t, {x: 30, y: 0}, 1);
  const pb = travel(t, {x: -30, y: 0}, 1);
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: C.navyDeep}}>
      <LayerImg file={a.plate} r={ra} dx={pa.dx * 0.3} />
      <LayerImg file={a.subject} r={ra} dx={pa.dx} />
      <AbsoluteFill style={{clipPath: poly}}>
        <LayerImg file={b.plate} r={rb} dx={pb.dx * 0.3 + (1 - k) * 60} />
        <LayerImg file={b.subject} r={rb} dx={pb.dx + (1 - k) * 110} />
      </AbsoluteFill>
      {k > 0 && k < 1 && (
        <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
          <line x1={edge} y1={0} x2={edge - slant} y2={H} stroke={palette.accent} strokeWidth={6} />
        </svg>
      )}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ Collage
export type CollageCell = {file: string; box: NBox; objectPosition?: string};
export type CollageProps = {
  cells?: CollageCell[];
  /** shortcut layouts for 3 photos when `cells` has no boxes */
  files?: string[];
  layout?: 'asym3' | 'grid4' | 'stack3';
  gap?: number;
  inAt?: number;
  palette?: Palette;
};

const LAYOUTS: Record<string, NBox[]> = {
  asym3: [
    [0, 0, 1, 0.58],
    [0, 0.58, 0.5, 0.42],
    [0.5, 0.58, 0.5, 0.42],
  ],
  grid4: [
    [0, 0, 0.5, 0.5],
    [0.5, 0, 0.5, 0.5],
    [0, 0.5, 0.5, 0.5],
    [0.5, 0.5, 0.5, 0.5],
  ],
  stack3: [
    [0, 0, 1, 0.34],
    [0, 0.34, 1, 0.33],
    [0, 0.67, 1, 0.33],
  ],
};

export const Collage: React.FC<CollageProps> = ({cells, files = [], layout = 'asym3', gap = 14, inAt = 4, palette = E2A_PALETTE}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const list: CollageCell[] = cells ?? files.map((file, i) => ({file, box: LAYOUTS[layout][i % LAYOUTS[layout].length]}));
  // collage lives inside the title-safe area (top 230 / sides), bottom stops above the caption zone
  const area = {x: 64, y: 230, w: W - 64 - 150 + 86, h: H - 230 - 470 + 140};
  const dirs = ['down', 'right', 'left', 'up'] as const;
  return (
    <Field color={palette.bg} vignette={0.3}>
      {list.map((c, i) => {
        const at = inAt + stagger(i, list.length, 6, 15);
        const k = ramp(f, at, DUR.slow, 'enter');
        const x = area.x + c.box[0] * area.w + (c.box[0] > 0 ? gap / 2 : 0);
        const y = area.y + c.box[1] * area.h + (c.box[1] > 0 ? gap / 2 : 0);
        const w = c.box[2] * area.w - (c.box[0] > 0 ? gap / 2 : 0) - (c.box[0] + c.box[2] < 1 ? gap / 2 : 0);
        const h = c.box[3] * area.h - (c.box[1] > 0 ? gap / 2 : 0) - (c.box[1] + c.box[3] < 1 ? gap / 2 : 0);
        const drift = interpolate(f, [at, at + 120], [14, -14], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
        return (
          <div key={i} style={{position: 'absolute', left: x, top: y, width: w, height: h, overflow: 'hidden', clipPath: insetReveal(k, dirs[i % 4])}}>
            {/* in-cell drift = image slides inside its window (no scale change) */}
            <Img src={src(c.file)} style={{position: 'absolute', left: -20 + (i % 2 ? -drift : drift), top: -20, width: w + 40, height: h + 40, objectFit: 'cover', objectPosition: c.objectPosition ?? '50% 50%'}} />
          </div>
        );
      })}
    </Field>
  );
};

// ------------------------------------------------------------------ ArchivePhoto
export type ArchivePhotoProps = {
  photo: PhotoLayers;
  caption: string;
  /** MANDATORY: who took / owns the photo and the rights status (shown on screen) */
  credit: string;
  year?: string;
  inAt?: number;
  dur?: number;
  palette?: Palette;
  /** 0..1 strength of the sepia / paper treatment */
  age?: number;
};

export const ArchivePhoto: React.FC<ArchivePhotoProps> = ({photo, caption, credit, year, inAt = 4, dur, palette = E2A_PALETTE, age = 0.8}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const D = useDur(dur);
  const portrait = H > W;
  const pw = portrait ? W - 64 - 64 : W * 0.62;
  const ph = pw / photo.aspect;
  const px = portrait ? 64 : (W - pw) / 2;
  const py = portrait ? H * 0.37 - ph / 2 : H * 0.42 - ph / 2;
  const kin = ramp(f, inAt, DUR.dramatic, 'calm');
  const t = ramp(f, 0, D, 'calm');
  const r: Rect = {left: -pw * 0.03, top: -ph * 0.03, width: pw * 1.06, height: ph * 1.06};
  const bg = travel(t, {x: 22, y: 0}, 0.35);
  const sj = travel(t, {x: 22, y: 0}, 1);
  const grainSeed = Math.floor(f / 2) % 97; // grain re-rolls every 2 frames, deterministic
  const tone = `grayscale(1) sepia(${(0.42 * age).toFixed(2)}) contrast(1.06) brightness(0.98)`;
  const kc = ramp(f, inAt + 18, DUR.slow, 'enter');
  return (
    <Field color={palette.bg} vignette={0.45}>
      <div
        style={{
          position: 'absolute',
          left: px - 18,
          top: py - 18,
          width: pw + 36,
          height: ph + 36,
          background: '#E9E1CF',
          boxShadow: '0 30px 70px rgba(0,0,0,0.5)',
          opacity: kin,
          transform: `translateY(${(1 - kin) * 30}px)`,
        }}
      >
        <div style={{position: 'absolute', left: 18, top: 18, width: pw, height: ph, overflow: 'hidden', filter: tone}}>
          <LayerImg file={photo.plate} r={r} dx={bg.dx} dy={bg.dy} />
          <LayerImg file={photo.subject} r={r} dx={sj.dx} dy={sj.dy} />
          <svg width={pw} height={ph} style={{position: 'absolute', inset: 0, mixBlendMode: 'overlay', opacity: 0.32 * age}}>
            <filter id={`grain${grainSeed}`}>
              <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={grainSeed} />
              <feColorMatrix type="saturate" values="0" />
            </filter>
            <rect width="100%" height="100%" filter={`url(#grain${grainSeed})`} />
          </svg>
          <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse 75% 70% at 50% 50%, rgba(0,0,0,0) 55%, rgba(40,28,10,0.45) 100%)'}} />
        </div>
      </div>
      <div style={{position: 'absolute', left: px, top: py + ph + 60, width: pw, opacity: kc, transform: `translateY(${(1 - kc) * 16}px)`}}>
        {year && <div style={{fontFamily: FONT.display, fontWeight: 800, fontSize: TYPE.h1, lineHeight: 0.9, color: palette.accent}}>{year}</div>}
        <div style={{fontFamily: FONT.display, fontWeight: 600, fontSize: TYPE.h3 * 0.82, lineHeight: 1.05, color: palette.text, marginTop: 12, maxWidth: pw}}>{caption}</div>
        <div style={{fontFamily: FONT.body, fontWeight: 500, fontSize: TYPE.micro, color: C.haze, marginTop: 18, letterSpacing: '0.02em'}}>{credit}</div>
      </div>
    </Field>
  );
};

// ------------------------------------------------------------------ PhotoTransition
/** Depth-split push: layers of A leave at different speeds (plate first, subject last), B arrives the same way. */
export type PhotoTransitionProps = {a: PhotoLayers; b: PhotoLayers; framingA?: Framing; framingB?: Framing; at?: number; transDur?: number; palette?: Palette};

export const PhotoTransition: React.FC<PhotoTransitionProps> = ({a, b, framingA, framingB, at = 45, transDur = 22, palette = E2A_PALETTE}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const ra = coverRect(a.aspect, W, H, framingA, 1.06);
  const rb = coverRect(b.aspect, W, H, framingB, 1.06);
  const kPlate = ramp(f, at, transDur, 'move');
  const kSubOut = ramp(f, at + 3, transDur, EASE.exit);
  const kSubIn = ramp(f, at + 6, transDur, 'enter');
  const seam = W * (1 - kPlate);
  const idleA = ramp(f, 0, at, 'calm');
  const idleB = ramp(f, at, 90, 'calm');
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: C.navyDeep}}>
      {/* A */}
      <AbsoluteFill style={{clipPath: `inset(0 ${W - seam}px 0 0)`}}>
        <LayerImg file={a.plate} r={ra} dx={-kPlate * W * 0.35 + idleA * -8} />
      </AbsoluteFill>
      {/* B plate enters from the right behind a gold seam */}
      <AbsoluteFill style={{clipPath: `inset(0 0 0 ${seam}px)`}}>
        <LayerImg file={b.plate} r={rb} dx={(1 - kPlate) * W * 0.35 - idleB * 8} />
      </AbsoluteFill>
      {kPlate > 0 && kPlate < 1 && <div style={{position: 'absolute', top: 0, bottom: 0, left: seam - 3, width: 6, background: palette.accent}} />}
      {/* subjects: A leaves last and fastest, B lands after its plate */}
      {kSubOut < 1 && <LayerImg file={a.subject} r={ra} dx={-kSubOut * W * 1.05 + idleA * -24} />}
      {kSubIn > 0 && <LayerImg file={b.subject} r={rb} dx={(1 - kSubIn) * W * 0.9 - idleB * 24} />}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ FocusPull
export type FocusRegion = {x: number; y: number; r: number}; // normalised to the frame
export type FocusPullProps = Base & {
  /** 'layers': rack focus between subject and background planes. 'regions': move a sharp window between two points. */
  mode?: 'layers' | 'regions';
  from?: 'subject' | 'background';
  regions?: [FocusRegion, FocusRegion];
  at?: number;
  pullDur?: number;
  maxBlur?: number;
};

export const FocusPull: React.FC<FocusPullProps> = ({photo, framing, dur, mode = 'layers', from = 'background', regions, at = 40, pullDur = 20, maxBlur = 9}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const D = useDur(dur);
  const r = coverRect(photo.aspect, W, H, framing, 1.06);
  const k = ramp(f, at, pullDur, 'move');
  const t = ramp(f, 0, D, 'calm');
  const bgT = travel(t, {x: 20, y: 0}, 0.3);
  const sjT = travel(t, {x: 20, y: 0}, 1);
  if (mode === 'regions' && regions) {
    const [A, B] = regions;
    const cx = mix(A.x, B.x, k) * 100;
    const cy = mix(A.y, B.y, k) * 100;
    const rr = mix(A.r, B.r, k) * 100;
    const m = `radial-gradient(circle at ${cx}% ${cy}%, #000 ${rr * 0.55}%, transparent ${rr}%)`;
    const full = photo.full ?? photo.plate;
    return (
      <AbsoluteFill style={{overflow: 'hidden', background: C.navyDeep}}>
        <LayerImg file={full} r={r} dx={bgT.dx} style={{filter: `blur(${maxBlur * 0.7}px) brightness(0.8)`}} />
        <AbsoluteFill style={{WebkitMaskImage: m, maskImage: m}}>
          <LayerImg file={full} r={r} dx={bgT.dx} />
        </AbsoluteFill>
      </AbsoluteFill>
    );
  }
  const toBg = from === 'subject' ? k : 1 - k; // 1 = background sharp
  const bgBlur = maxBlur * (1 - toBg);
  const sjBlur = maxBlur * 0.6 * toBg;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: C.navyDeep}}>
      <LayerImg file={photo.plate} r={r} dx={bgT.dx} style={{filter: `blur(${bgBlur.toFixed(2)}px) brightness(${(0.8 + 0.2 * toBg).toFixed(3)})`}} />
      <LayerImg file={photo.subject} r={r} dx={sjT.dx} style={{filter: sjBlur > 0.05 ? `blur(${sjBlur.toFixed(2)}px)` : undefined}} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ PhotoCompare
export type PhotoCompareProps = {
  a: {file: string; label?: string; objectPosition?: string};
  b: {file: string; label?: string; objectPosition?: string};
  /** PHOTOS ONLY: never two gameplay views (owner rule: no split-screen during gameplay) */
  mode?: 'stack' | 'slider';
  inAt?: number;
  palette?: Palette;
};

export const PhotoCompare: React.FC<PhotoCompareProps> = ({a, b, mode = 'slider', inAt = 4, palette = E2A_PALETTE}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const label = (txt: string | undefined, style: React.CSSProperties, k: number) =>
    txt ? (
      <div style={{position: 'absolute', fontFamily: FONT.sub, fontWeight: 700, fontSize: TYPE.label, letterSpacing: TRACK.label, textTransform: 'uppercase', color: palette.text, background: palette.bg, padding: '10px 18px', opacity: k, ...style}}>{txt}</div>
    ) : null;
  if (mode === 'stack') {
    const gap = 10;
    const top = 230, bottom = H - 470 + 60;
    const hh = (bottom - top - gap) / 2;
    const ka = ramp(f, inAt, DUR.slow, 'enter');
    const kb = ramp(f, inAt + 8, DUR.slow, 'enter');
    return (
      <Field color={palette.bg}>
        <div style={{position: 'absolute', left: 64, top, width: W - 128, height: hh, overflow: 'hidden', clipPath: insetReveal(ka, 'right')}}>
          <Img src={src(a.file)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: a.objectPosition ?? '50% 40%'}} />
          {label(a.label, {left: 18, top: 18}, ka)}
        </div>
        <div style={{position: 'absolute', left: 64, top: top + hh + gap, width: W - 128, height: hh, overflow: 'hidden', clipPath: insetReveal(kb, 'left')}}>
          <Img src={src(b.file)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: b.objectPosition ?? '50% 40%'}} />
          {label(b.label, {left: 18, top: 18}, kb)}
        </div>
      </Field>
    );
  }
  // slider: B is revealed right of a handle that travels 0.78 -> 0.22 -> 0.5 of the width
  const x1 = ramp(f, inAt + 10, 36, 'move');
  const x2 = ramp(f, inAt + 52, 30, 'move');
  const pos = mix(mix(0.78, 0.22, x1), 0.5, x2) * W;
  const kl = ramp(f, inAt, DUR.std, 'enter');
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: palette.bg}}>
      <Img src={src(a.file)} style={{position: 'absolute', inset: 0, width: W, height: H, objectFit: 'cover', objectPosition: a.objectPosition ?? '50% 50%'}} />
      <AbsoluteFill style={{clipPath: `inset(0 0 0 ${pos}px)`}}>
        <Img src={src(b.file)} style={{position: 'absolute', inset: 0, width: W, height: H, objectFit: 'cover', objectPosition: b.objectPosition ?? '50% 50%'}} />
      </AbsoluteFill>
      <div style={{position: 'absolute', top: 0, bottom: 0, left: pos - 2, width: 4, background: palette.accent}} />
      <div style={{position: 'absolute', left: pos - 30, top: H * 0.36 - 30, width: 60, height: 60, borderRadius: 30, background: palette.accent, boxShadow: '0 6px 20px rgba(0,0,0,0.35)'}}>
        <svg viewBox="0 0 60 60" width={60} height={60}>
          <path d="M24 22 L16 30 L24 38 M36 22 L44 30 L36 38" stroke={palette.bg} strokeWidth={4} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </div>
      {label(a.label, {left: 64, top: 250}, kl * clamp01((pos - 220) / 120))}
      {label(b.label, {right: 150, top: 250}, kl * clamp01((W - 150 - pos - 220) / 120))}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ GraphicsAroundSubject
export type GraphicsAroundSubjectProps = Base & {
  /** ring heights as fractions of the subject box from its top (keep them below the head and clear of a held ball: hips / legs, >= 0.5) */
  rings?: number[];
  inAt?: number;
  showLines?: boolean;
};

export const GraphicsAroundSubject: React.FC<GraphicsAroundSubjectProps> = ({photo, framing, dur, palette = E2A_PALETTE, rings = [0.56, 0.82], inAt = 6, showLines = true}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const D = useDur(dur);
  const r = coverRect(photo.aspect, W, H, framing, 1.06);
  const t = ramp(f, 0, D, 'calm');
  const bg = travel(t, {x: 26, y: 0}, 0.3);
  const sj = travel(t, {x: 26, y: 0}, 1);
  const sb0 = photo.subjectBox ? boxIn(r, photo.subjectBox) : {x: W * 0.35, y: H * 0.35, w: W * 0.3, h: H * 0.5};
  const sb = {...sb0, x: sb0.x + sj.dx};
  const cx = sb.x + sb.w / 2;
  const ring = (i: number, half: 'back' | 'front') => {
    const cy = sb.y + rings[i] * sb.h;
    const rx = Math.max(sb.w * 0.72, 160) * (1 + i * 0.12);
    const ry = rx * 0.2;
    const k = ramp(f, inAt + i * 6, DUR.dramatic, 'enter');
    const L = Math.PI * rx * 1.2; // ~half-ellipse length
    const d = half === 'back' ? `M ${cx - rx} ${cy} A ${rx} ${ry} 0 0 1 ${cx + rx} ${cy}` : `M ${cx + rx} ${cy} A ${rx} ${ry} 0 0 1 ${cx - rx} ${cy}`;
    const spin = (f * (i % 2 ? -1.4 : 1.8)) % 60;
    return (
      <g key={`${half}${i}`} opacity={half === 'back' ? 0.55 : 1}>
        <path d={d} fill="none" stroke={palette.accent} strokeWidth={half === 'back' ? 3 : 5} strokeDasharray={`${L * k} ${L}`} strokeLinecap="round" />
        {/* travelling tick marks give the ring a sense of rotation */}
        <path d={d} fill="none" stroke={palette.text} strokeWidth={half === 'back' ? 2 : 3} strokeDasharray="2 58" strokeDashoffset={-spin} opacity={k} />
      </g>
    );
  };
  const kl = ramp(f, inAt, DUR.dramatic, 'enter');
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: C.navyDeep}}>
      <LayerImg file={photo.plate} r={r} dx={bg.dx} style={{filter: 'brightness(0.55) saturate(0.8)'}} />
      <AbsoluteFill style={{background: `${palette.bg}66`}} />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        {showLines &&
          [-1, 1].map((s) => (
            <line key={s} x1={cx + s * sb.w * 0.9} y1={sb.y - 120} x2={cx + s * sb.w * 0.9} y2={sb.y - 120 + (sb.h + 240) * kl} stroke={palette.text} strokeWidth={2} opacity={0.35} />
          ))}
        {rings.map((_, i) => ring(i, 'back'))}
      </svg>
      <LayerImg file={photo.subject} r={r} dx={sj.dx} dy={sj.dy} />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        {rings.map((_, i) => ring(i, 'front'))}
      </svg>
    </AbsoluteFill>
  );
};
