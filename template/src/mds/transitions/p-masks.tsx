// MDS transitions — masks and irises: a shape (circle, card, light, person, logo, court area, map pin) opens the next scene.
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C, EASE, FONT} from '../core/tokens';
import {drawOn, mix} from '../core/motion';
import {LOGO, LOGO_ASPECT} from '../../brand';
import {BUST_BOX, BUST_PATH, DotMap, PLACES, mapProjector} from './art';
import {Defs, Layer, PC, present, seg, useDims, useSafeId} from './lib';

const pct = (v: number) => `${v.toFixed(3)}px`;
const Navy: React.FC = () => <AbsoluteFill style={{background: C.navy}} />;
const Ring: React.FC<{x: number; y: number; r: number; color?: string; width?: number; opacity?: number}> = ({x, y, r, color = C.gold, width = 4, opacity = 1}) => (
  <div style={{position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: '50%', border: `${width}px solid ${color}`, boxSizing: 'border-box', opacity}} />
);

// ------------------------------------------------------------------ 2 ball-match-cut
export type Circ = {x: number; y: number; r: number};
export type BallMatchProps = {from?: Circ; to?: Circ; ring?: boolean};
const BallMatchC: PC<BallMatchProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, short, diag} = useDims();
  const from = passedProps.from ?? {x: 0.5, y: 0.45, r: 0.12};
  const to = passedProps.to ?? {x: 0.5, y: 0.55, r: 0.12};
  const a = EASE.calm(seg(p, 0, 0.4)), m = EASE.move(seg(p, 0.38, 0.62)), b = EASE.exit(seg(p, 0.6, 1));
  const cx = mix(from.x, to.x, m) * w, cy = mix(from.y, to.y, m) * h;
  const rSmall = mix(from.r, to.r, m) * short;
  const r = p < 0.4 ? mix(diag, from.r * short, a) : p < 0.6 ? rSmall : mix(to.r * short, diag, b);
  const clip = `circle(${pct(r)} at ${pct(cx)} ${pct(cy)})`;
  if (presentationDirection === 'exiting')
    return (
      <AbsoluteFill>
        {p > 0 && <Navy />}
        <Layer style={{clipPath: clip, opacity: 1 - seg(p, 0.42, 0.58)}}>{children}</Layer>
      </AbsoluteFill>
    );
  return (
    <AbsoluteFill>
      <Layer style={{clipPath: clip, opacity: seg(p, 0.42, 0.58)}}>{children}</Layer>
      {passedProps.ring !== false && <Ring x={cx} y={cy} r={r} opacity={Math.min(seg(p, 0.15, 0.35), 1 - seg(p, 0.7, 0.9))} />}
    </AbsoluteFill>
  );
};
export const ballMatchCut = (props: BallMatchProps = {}) => present(BallMatchC, props);

// ------------------------------------------------------------------ 30 loop-circle (iris out / in on a point)
export type LoopCircleProps = {x?: number; y?: number; ring?: boolean};
const LoopC: PC<LoopCircleProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, diag} = useDims();
  const x = (passedProps.x ?? 0.5) * w, y = (passedProps.y ?? 0.5) * h;
  const far = Math.max(Math.hypot(x, y), Math.hypot(w - x, y), Math.hypot(x, h - y), Math.hypot(w - x, h - y)) + 4;
  if (presentationDirection === 'exiting') {
    const r = mix(far, 0, EASE.exit(seg(p, 0, 0.5)));
    return (
      <AbsoluteFill>
        {p > 0 && <Navy />}
        <Layer style={{clipPath: `circle(${pct(r)} at ${pct(x)} ${pct(y)})`}}>{children}</Layer>
      </AbsoluteFill>
    );
  }
  const r = mix(0, far, EASE.enter(seg(p, 0.5, 1)));
  const rOut = mix(far, 0, EASE.exit(seg(p, 0, 0.5)));
  return (
    <AbsoluteFill>
      <Layer style={{clipPath: `circle(${pct(r)} at ${pct(x)} ${pct(y)})`}}>{children}</Layer>
      {passedProps.ring !== false && p > 0.02 && p < 0.98 && <Ring x={x} y={y} r={p < 0.5 ? rOut : r} width={Math.max(2, diag * 0.002)} opacity={0.9} />}
    </AbsoluteFill>
  );
};
export const loopCircle = (props: LoopCircleProps = {}) => present(LoopC, props);

// ------------------------------------------------------------------ 6 shape-morph (circle -> rounded card -> full frame)
export type ShapeMorphProps = {x?: number; y?: number; outline?: boolean};
const ShapeMorphC: PC<ShapeMorphProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, short, portrait} = useDims();
  const cx = (passedProps.x ?? 0.5) * w, cy = (passedProps.y ?? 0.5) * h;
  if (presentationDirection === 'exiting') return <Layer style={{filter: `brightness(${mix(1, 0.45, seg(p, 0, 0.6))})`}}>{children}</Layer>;
  // keyframes: [p, width, height, radius, centerX, centerY]
  const card = portrait ? {w: w * 0.78, h: h * 0.5} : {w: w * 0.5, h: h * 0.62};
  const k1 = {w: 0, h: 0, r: 0, x: cx, y: cy};
  const k2 = {w: short * 0.36, h: short * 0.36, r: short * 0.18, x: cx, y: cy};
  const k3 = {w: card.w, h: card.h, r: short * 0.045, x: w / 2, y: h / 2};
  const k4 = {w, h, r: 0, x: w / 2, y: h / 2};
  const lerp = (A: typeof k1, B: typeof k1, t: number) => ({w: mix(A.w, B.w, t), h: mix(A.h, B.h, t), r: mix(A.r, B.r, t), x: mix(A.x, B.x, t), y: mix(A.y, B.y, t)});
  const s = p < 0.3 ? lerp(k1, k2, EASE.enter(seg(p, 0, 0.3))) : p < 0.66 ? lerp(k2, k3, EASE.move(seg(p, 0.3, 0.66))) : lerp(k3, k4, EASE.calm(seg(p, 0.66, 1)));
  const top = s.y - s.h / 2, left = s.x - s.w / 2;
  const clip = `inset(${pct(top)} ${pct(w - left - s.w)} ${pct(h - top - s.h)} ${pct(left)} round ${pct(Math.min(s.r, s.w / 2, s.h / 2))})`;
  return (
    <AbsoluteFill>
      <Layer style={{clipPath: clip}}>{children}</Layer>
      {passedProps.outline !== false && (
        <div style={{position: 'absolute', left: left - 6, top: top - 6, width: s.w + 12, height: s.h + 12, borderRadius: Math.min(s.r, s.w / 2, s.h / 2) + 6, border: `3px solid ${C.gold}`, boxSizing: 'border-box', opacity: Math.min(seg(p, 0.05, 0.2), 1 - seg(p, 0.7, 0.92))}} />
      )}
    </AbsoluteFill>
  );
};
export const shapeMorph = (props: ShapeMorphProps = {}) => present(ShapeMorphC, props);

// ------------------------------------------------------------------ 19 light-reveal (soft spotlight)
export type LightRevealProps = {x?: number; y?: number; feather?: number};
const LightRevealC: PC<LightRevealProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, short, diag} = useDims();
  if (presentationDirection === 'exiting') return <Layer style={{filter: `brightness(${mix(1, 0.3, EASE.calm(seg(p, 0, 0.55)))})`}}>{children}</Layer>;
  const x = (passedProps.x ?? 0.5) * w, y = (passedProps.y ?? 0.42) * h;
  const f = (passedProps.feather ?? 0.3) * short;
  const r = mix(0, diag * 1.05, EASE.calm(seg(p, 0.08, 1)));
  const mask = `radial-gradient(circle at ${x}px ${y}px, #000 ${Math.max(0, r - f)}px, rgba(0,0,0,0.55) ${Math.max(1, r - f * 0.45)}px, transparent ${Math.max(2, r)}px)`;
  return (
    <AbsoluteFill>
      <Layer style={{WebkitMaskImage: mask, maskImage: mask, filter: `brightness(${mix(1.25, 1, seg(p, 0.3, 1))})`}}>{children}</Layer>
    </AbsoluteFill>
  );
};
export const lightReveal = (props: LightRevealProps = {}) => present(LightRevealC, props);

// ------------------------------------------------------------------ 18 split-reveal (doors from a seam)
export type SplitRevealProps = {seam?: 'vertical' | 'horizontal'; at?: number};
const SplitC: PC<SplitRevealProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, portrait} = useDims();
  const vert = (passedProps.seam ?? (portrait ? 'horizontal' : 'vertical')) === 'vertical';
  const at = passedProps.at ?? 0.5;
  const t = EASE.move(seg(p, 0, 1));
  if (presentationDirection === 'entering') return <Layer style={{transform: `scale(${mix(1.06, 1, EASE.enter(p))})`, opacity: p <= 0 ? 0 : 1}}>{children}</Layer>; // exiting is identity (no zIndex) at p=0
  const L = vert ? w : h;
  const a = at * L;
  const d1 = -t * a - 8 * t, d2 = t * (L - a) + 8 * t;
  const halfA: React.CSSProperties = vert ? {clipPath: `inset(0 ${pct(w - a)} 0 0)`, transform: `translateX(${d1}px)`} : {clipPath: `inset(0 0 ${pct(h - a)} 0)`, transform: `translateY(${d1}px)`};
  const halfB: React.CSSProperties = vert ? {clipPath: `inset(0 0 0 ${pct(a)})`, transform: `translateX(${d2}px)`} : {clipPath: `inset(${pct(a)} 0 0 0)`, transform: `translateY(${d2}px)`};
  const edge = (d: number, side: 'a' | 'b'): React.CSSProperties =>
    vert ? {position: 'absolute', top: 0, bottom: 0, width: 3, left: a + d - (side === 'a' ? 3 : 0), background: C.gold} : {position: 'absolute', left: 0, right: 0, height: 3, top: a + d - (side === 'a' ? 3 : 0), background: C.gold};
  return (
    <AbsoluteFill style={{zIndex: p > 0 && p < 1 ? 2 : undefined}}>
      <Layer style={halfA}>{children}</Layer>
      <Layer style={halfB}>{children}</Layer>
      {p > 0.01 && p < 0.99 && (
        <>
          <div style={edge(d1, 'a')} />
          <div style={edge(d2, 'b')} />
        </>
      )}
    </AbsoluteFill>
  );
};
export const splitReveal = (props: SplitRevealProps = {}) => present(SplitC, props);

// ------------------------------------------------------------------ 22 logo-reveal (brand moments only)
export type LogoRevealProps = {logo?: string; aspect?: number; size?: number};
const LogoRevealC: PC<LogoRevealProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, short, diag} = useDims();
  const lh = (passedProps.size ?? 0.3) * short;
  const aspect = passedProps.aspect ?? LOGO_ASPECT;
  if (presentationDirection === 'exiting')
    return (
      <AbsoluteFill>
        <Layer>{children}</Layer>
        <AbsoluteFill style={{background: C.navy, opacity: 0.9 * EASE.calm(seg(p, 0, 0.35))}} />
      </AbsoluteFill>
    );
  const appear = EASE.enter(seg(p, 0.05, 0.38));
  const open = EASE.exit(seg(p, 0.46, 1));
  const r = open <= 0 ? 0 : mix(lh * 0.42, diag * 0.6, open);
  const sc = mix(0.82, 1, appear) * Math.pow(5, open);
  const lop = appear * (1 - seg(p, 0.5, 0.8));
  return (
    <AbsoluteFill>
      <Layer style={{clipPath: `circle(${pct(r)} at ${pct(w / 2)} ${pct(h / 2)})`}}>{children}</Layer>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: lop}}>
        <Img src={passedProps.logo ?? staticFile(LOGO)} style={{height: lh, width: lh * aspect, objectFit: 'contain', transform: `scale(${sc})`}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
export const logoReveal = (props: LogoRevealProps = {}) => present(LogoRevealC, props);

// ------------------------------------------------------------------ 23 silhouette (person shape grows as the mask)
export type SilhouetteProps = {x?: number; y?: number; size?: number; outline?: boolean};
const SilhouetteC: PC<SilhouetteProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, short} = useDims();
  const id = useSafeId('sil');
  if (presentationDirection === 'exiting') return <Layer style={{filter: `brightness(${mix(1, 0.5, seg(p, 0, 0.5))})`}}>{children}</Layer>;
  const base = (passedProps.size ?? 0.42) * short; // bust box size at scale 1
  const ax = (passedProps.x ?? 0.5) * w, ay = (passedProps.y ?? 0.56) * h;
  const appear = EASE.enter(seg(p, 0, 0.35));
  const grow = EASE.exit(seg(p, 0.35, 1));
  const s = (base / BUST_BOX.w) * mix(0.6, 1, appear) * Math.pow(16, grow);
  // anchor: the chest point (50, 80) of the bust box sits on (ax, ay)
  const tf = `translate(${ax} ${ay}) scale(${s}) translate(-50 -80)`;
  return (
    <AbsoluteFill>
      <Defs>
        <clipPath id={id} clipPathUnits="userSpaceOnUse">
          <path d={BUST_PATH} transform={tf} />
        </clipPath>
      </Defs>
      <Layer style={{clipPath: `url(#${id})`, opacity: Math.min(1, appear * 1.6)}}>{children}</Layer>
      <Layer style={{opacity: seg(p, 0.82, 1)}}>{children}</Layer>
      {passedProps.outline !== false && (
        <svg width={w} height={h} style={{position: 'absolute', opacity: appear * (1 - seg(p, 0.45, 0.7))}}>
          <path d={BUST_PATH} transform={tf} fill="none" stroke={C.gold} strokeWidth={3 / s} />
        </svg>
      )}
    </AbsoluteFill>
  );
};
export const silhouette = (props: SilhouetteProps = {}) => present(SilhouetteC, props);

// ------------------------------------------------------------------ 24 map-to-place (dot map pin zoom)
export type MapToPlaceProps = {place?: string; label?: string};
const MapC: PC<MapToPlaceProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, short, diag, portrait} = useDims();
  const key = passedProps.place ?? 'sydney';
  const pl = PLACES[key] ?? PLACES.sydney;
  if (presentationDirection === 'exiting') return <Layer style={{opacity: 1 - seg(p, 0, 0.14)}}>{children}</Layer>;
  const mapH = portrait ? h * 0.42 : h * 0.8;
  const mapTop = (h - mapH) / 2;
  const {project} = mapProjector(w, mapH);
  const pin = project(pl.lon, pl.lat);
  const px = pin.x, py = pin.y + mapTop;
  const mapIn = seg(p, 0, 0.14);
  const drop = EASE.settle(seg(p, 0.18, 0.36));
  const zoom = EASE.move(seg(p, 0.34, 0.66));
  const sc = mix(1, 3.2, zoom);
  // keep the pin at its place while zooming toward the frame centre
  const tx = mix(0, w / 2 - px, zoom), ty = mix(0, h / 2 - py, zoom);
  const cx = mix(px, w / 2, zoom), cy = mix(py, h / 2, zoom);
  const pinR = short * 0.022;
  const open = EASE.exit(seg(p, 0.62, 1));
  const r = open <= 0 ? 0 : mix(pinR * sc * 0.9, diag * 0.62, open);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: C.navy, opacity: mapIn}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: w, height: h, transform: `translate(${tx}px, ${ty}px) scale(${sc})`, transformOrigin: `${px}px ${py}px`}}>
          <div style={{position: 'absolute', left: 0, top: mapTop, width: w, height: mapH}}>
            <DotMap w={w} h={mapH} />
          </div>
        </div>
        {drop > 0 && (
          <>
            <div style={{position: 'absolute', left: cx - pinR, top: cy - pinR - (1 - drop) * short * 0.08, width: pinR * 2, height: pinR * 2, borderRadius: '50%', background: C.gold, opacity: Math.min(1, drop * 2)}} />
            <Ring x={cx} y={cy} r={pinR * mix(1.6, 2.6, seg(p, 0.3, 0.6))} width={3} opacity={Math.min(drop, 1 - seg(p, 0.55, 0.65))} />
            <div style={{position: 'absolute', left: cx + pinR * 3, top: cy - short * 0.03, fontFamily: FONT.sub, fontWeight: 700, fontSize: short * 0.034, letterSpacing: '0.12em', color: C.white, opacity: Math.min(drop, 1 - seg(p, 0.5, 0.62))}}>
              {passedProps.label ?? pl.label}
            </div>
          </>
        )}
      </AbsoluteFill>
      <Layer style={{clipPath: `circle(${pct(r)} at ${pct(cx)} ${pct(cy)})`}}>{children}</Layer>
    </AbsoluteFill>
  );
};
export const mapToPlace = (props: MapToPlaceProps = {}) => present(MapC, props);

// ------------------------------------------------------------------ 4 court-lines (gold court lines draw, enclosed area opens)
export type CourtLinesProps = {color?: string; y?: number};
const courtGeom = () => {
  const r = 6.75, by = 1.575, cx = 6.6;
  const yC = by + Math.sqrt(r * r - cx * cx);
  return {arc: `M ${-cx} 0 L ${-cx} ${yC.toFixed(3)} A ${r} ${r} 0 0 0 ${cx} ${yC.toFixed(3)} L ${cx} 0`, area: `M ${-cx} 0 L ${-cx} ${yC.toFixed(3)} A ${r} ${r} 0 0 0 ${cx} ${yC.toFixed(3)} L ${cx} 0 Z`, len: 2 * yC + r * 2 * Math.asin(cx / r)};
};
const CourtLinesC: PC<CourtLinesProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, portrait} = useDims();
  const id = useSafeId('cl');
  if (presentationDirection === 'exiting') return <Layer style={{filter: `brightness(${mix(1, 0.5, seg(p, 0, 0.4))})`}}>{children}</Layer>;
  const g = courtGeom();
  const s = (portrait ? 0.86 * w : 0.55 * h) / 13.2; // px per metre (arc ~13.2 m wide)
  const baseY = (passedProps.y ?? 0.66) * h; // baseline position; arc opens upward
  const draw = EASE.move(seg(p, 0, 0.42));
  const fill = EASE.enter(seg(p, 0.36, 0.6));
  const push = EASE.exit(seg(p, 0.58, 1));
  const zoom = Math.pow(9, push);
  // court metres -> px: x' = w/2 + x*s ; y' = baseY - y*s (y up). Zoom around the arc centre (0, 4.5 m).
  const zx = w / 2, zy = baseY - 4.5 * s;
  const tf = `translate(${zx} ${zy}) scale(${zoom}) translate(${-zx} ${-zy}) translate(${w / 2} ${baseY}) scale(${s} ${-s})`;
  const laneLen = 2 * 5.8 + 4.9 + 2 * 1.8 * Math.PI;
  const col = passedProps.color ?? C.gold;
  return (
    <AbsoluteFill>
      <Defs>
        <clipPath id={id} clipPathUnits="userSpaceOnUse">
          <path d={g.area} transform={tf} />
        </clipPath>
      </Defs>
      <Layer style={{clipPath: `url(#${id})`, opacity: fill}}>{children}</Layer>
      <Layer style={{opacity: seg(p, 0.86, 1)}}>{children}</Layer>
      <svg width={w} height={h} style={{position: 'absolute', opacity: 1 - seg(p, 0.62, 0.85)}}>
        <g transform={tf} fill="none" stroke={col} strokeWidth={0.09 / zoom} strokeLinecap="round">
          <path d={g.arc} {...drawOn(draw, g.len)} />
          <path d="M -2.45 0 L -2.45 5.8 L 2.45 5.8 L 2.45 0" {...drawOn(EASE.move(seg(p, 0.08, 0.42)), 2 * 5.8 + 4.9)} />
          <path d="M -1.8 5.8 A 1.8 1.8 0 0 0 1.8 5.8" {...drawOn(EASE.move(seg(p, 0.16, 0.42)), laneLen)} />
          <line x1={-7.5} y1={0} x2={7.5} y2={0} {...drawOn(draw, 15)} />
        </g>
      </svg>
    </AbsoluteFill>
  );
};
export const courtLines = (props: CourtLinesProps = {}) => present(CourtLinesC, props);
