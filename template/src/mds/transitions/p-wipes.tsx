// MDS transitions — wipes: an object, a word, a texture or a colour field travels and carries the cut.
import React from 'react';
import {AbsoluteFill, Img} from 'remotion';
import {C, EASE, FONT} from '../core/tokens';
import {mix, rng} from '../core/motion';
import {Hardwood} from '../core/primitives';
import {LOGO_ASPECT} from '../../brand';
import {BallSVG, MarkerSVG, PLAYER_BOX, PLAYER_PATH} from './art';
import {Defs, Dir, DirBlur, Layer, PC, present, seg, useDims, useSafeId} from './lib';

// Map "travel space" (u along travel, v across) to pixels for any direction.
const mapper = (dir: Dir, w: number, h: number) => {
  const horiz = dir === 'left' || dir === 'right';
  const L = horiz ? w : h, X = horiz ? h : w;
  const pt = (u: number, v: number): [number, number] =>
    dir === 'right' ? [u, v] : dir === 'left' ? [w - u, v] : dir === 'down' ? [v, u] : [v, h - u];
  return {L, X, pt};
};
const poly = (pts: [number, number][]) => `M ${pts.map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join(' L ')} Z`;
const circ = (x: number, y: number, r: number) => `M ${(x - r).toFixed(1)} ${y.toFixed(1)} a ${r.toFixed(1)} ${r.toFixed(1)} 0 1 1 ${(2 * r).toFixed(1)} 0 a ${r.toFixed(1)} ${r.toFixed(1)} 0 1 1 ${(-2 * r).toFixed(1)} 0 Z`;

// ------------------------------------------------------------------ 1 ball-wipe
export type BallWipeProps = {direction?: Dir; arc?: number; size?: number};
const BallWipeC: PC<BallWipeProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, short, diag} = useDims();
  const dir = passedProps.direction ?? 'right';
  if (presentationDirection === 'exiting') return <Layer>{children}</Layer>;
  const {L, X, pt} = mapper(dir, w, h);
  const R = (passedProps.size ?? 0.085) * short;
  const t = EASE.move(seg(p, 0, 0.78));
  const u = mix(-R, L + R, t);
  const v = X * 0.5 - Math.sin(Math.PI * t) * X * (passedProps.arc ?? 0.06);
  const half = R * 0.92;
  const band = poly([pt(0, v - half), pt(Math.max(0, u), v - half), pt(Math.max(0, u), v + half), pt(0, v + half)]);
  const grow = EASE.exit(seg(p, 0.32, 1));
  const [bx, by] = pt(u, v);
  const rc = R + grow * diag;
  const clip = `path('${band} ${circ(bx, by, rc)}')`;
  return (
    <AbsoluteFill>
      <Layer style={{clipPath: clip}}>{children}</Layer>
      {p < 0.97 && <BallSVG size={2 * R} rotate={t * 540} idSuffix="bw" style={{position: 'absolute', left: bx - R, top: by - R, filter: 'drop-shadow(0 10px 18px rgba(0,0,0,0.35))'}} />}
    </AbsoluteFill>
  );
};
export const ballWipe = (props: BallWipeProps = {}) => present(BallWipeC, props);

// ------------------------------------------------------------------ 3 through-player + 5 object-wipe (edge locked to object)
export type ObjectWipeProps = {
  direction?: Dir;
  /** image URL (staticFile) of a cut-out with alpha; otherwise `object` default art is used */
  src?: string;
  /** width / height of the src image */
  aspect?: number;
  object?: 'marker' | 'logo' | 'ball';
  /** object size as a fraction of the frame's cross dimension */
  size?: number;
  /** foreground occluder mode (through-player): huge, dark, defocused */
  foreground?: boolean;
  logoSrc?: string;
};
const ObjectWipeC: PC<ObjectWipeProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, portrait} = useDims();
  const dir = passedProps.direction ?? (passedProps.foreground ? 'left' : 'right');
  if (presentationDirection === 'exiting') return <Layer>{children}</Layer>;
  const fg = !!passedProps.foreground;
  const {L, X, pt} = mapper(dir, w, h);
  // object size in px (height of the object box)
  const aspect = passedProps.src ? passedProps.aspect ?? 0.5 : fg ? PLAYER_BOX.w / PLAYER_BOX.h : passedProps.object === 'logo' ? LOGO_ASPECT : 1;
  const oh = fg ? (portrait ? h * 1.25 : h * 1.9) : X * (passedProps.size ?? 0.34);
  const ow = oh * aspect;
  const along = dir === 'left' || dir === 'right' ? ow : oh;
  const t = (fg ? EASE.move : EASE.move)(p);
  const u = mix(-along * 0.6, L + along * 0.6, t);
  const edge = Math.max(0, u);
  const clip = `path('${poly([pt(0, -10), pt(edge, -10), pt(edge, X + 10), pt(0, X + 10)])}')`;
  const [cx, cy] = pt(u, X * (fg ? 0.62 : 0.5));
  const blurId = useSafeId('owb');
  const speed = Math.abs(EASE.move(Math.min(1, p + 0.02)) - EASE.move(Math.max(0, p - 0.02))) / 0.04;
  let obj: React.ReactNode;
  if (passedProps.src) obj = <Img src={passedProps.src} style={{width: ow, height: oh, objectFit: 'contain', filter: fg ? 'brightness(0.25) blur(6px)' : undefined}} />;
  else if (fg)
    obj = (
      <svg width={ow} height={oh} viewBox={`0 0 ${PLAYER_BOX.w} ${PLAYER_BOX.h}`}>
        <path d={PLAYER_PATH} fill={C.navyDeep} />
      </svg>
    );
  else if (passedProps.object === 'logo' && passedProps.logoSrc) obj = <Img src={passedProps.logoSrc} style={{width: ow, height: oh, objectFit: 'contain'}} />;
  else if (passedProps.object === 'ball') obj = <BallSVG size={oh} rotate={t * 400} idSuffix="ow" />;
  else obj = <MarkerSVG size={oh} label="1" />;
  return (
    <AbsoluteFill>
      <Defs>
        <DirBlur id={blurId} x={dir === 'left' || dir === 'right' ? (fg ? 10 : 2) + speed * (fg ? 14 : 6) : 0} y={dir === 'up' || dir === 'down' ? speed * 6 : fg ? 10 : 0} />
      </Defs>
      <Layer style={{clipPath: clip}}>{children}</Layer>
      <div style={{position: 'absolute', left: cx - ow / 2, top: cy - oh / 2, width: ow, height: oh, filter: `url(#${blurId})${fg ? '' : ' drop-shadow(0 12px 20px rgba(0,0,0,0.35))'}`}}>{obj}</div>
    </AbsoluteFill>
  );
};
export const objectWipe = (props: ObjectWipeProps = {}) => present(ObjectWipeC, props);
export const throughPlayer = (props: ObjectWipeProps = {}) => present(ObjectWipeC, {foreground: true, ...props});

// ------------------------------------------------------------------ 7 animated-mask (staggered bars)
export type BarsProps = {bars?: number; direction?: Dir; color?: string; edge?: string};
const BarsC: PC<BarsProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, portrait} = useDims();
  const n = Math.max(3, Math.min(5, passedProps.bars ?? 4));
  const dir: Dir = passedProps.direction ?? (portrait ? 'up' : 'right');
  const ent = presentationDirection === 'entering';
  if (!ent) return <Layer style={{opacity: p < 0.5 ? 1 : 0}}>{children}</Layer>;
  const horizTravel = dir === 'left' || dir === 'right';
  const st = 0.06;
  const bars = Array.from({length: n}, (_, i) => {
    const inK = EASE.enter(seg(p, i * st, i * st + 0.34));
    const outK = EASE.exit(seg(p, 0.52 + i * st, 0.52 + i * st + 0.3));
    // bar position along travel: covers when inK=1, leaves forward when outK=1
    const off = (1 - inK) - outK; // 1 -> 0 -> -1
    const sgn = dir === 'right' || dir === 'down' ? -1 : 1;
    const size = (horizTravel ? h : w) / n;
    const common: React.CSSProperties = {position: 'absolute', background: passedProps.color ?? C.navy};
    const tr = horizTravel ? `translateX(${sgn * off * -w}px)` : `translateY(${sgn * off * h}px)`;
    const edgeSide = (dir === 'up' ? (outK > 0 ? 'bottom' : 'top') : dir === 'down' ? (outK > 0 ? 'top' : 'bottom') : dir === 'right' ? (outK > 0 ? 'left' : 'right') : outK > 0 ? 'right' : 'left') as 'top' | 'bottom' | 'left' | 'right';
    const edgeStyle: React.CSSProperties = {[`border${edgeSide[0].toUpperCase()}${edgeSide.slice(1)}`]: `4px solid ${passedProps.edge ?? C.gold}`};
    const box: React.CSSProperties = horizTravel ? {left: 0, width: w, top: i * size - 1, height: size + 2} : {top: 0, height: h, left: i * size - 1, width: size + 2};
    return <div key={i} style={{...common, ...box, ...edgeStyle, boxSizing: 'border-box', transform: tr}} />;
  });
  return (
    <AbsoluteFill>
      <Layer style={{opacity: p >= 0.5 ? 1 : 0}}>{children}</Layer>
      {bars}
    </AbsoluteFill>
  );
};
export const animatedMask = (props: BarsProps = {}) => present(BarsC, props);

// ------------------------------------------------------------------ 15 layer-slide (navy / gold / white panels)
export type LayerSlideProps = {direction?: Dir; colors?: string[]};
const LayerSlideC: PC<LayerSlideProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, portrait} = useDims();
  const dir: Dir = passedProps.direction ?? (portrait ? 'up' : 'left');
  const cols = passedProps.colors ?? [C.white, C.gold, C.navy];
  if (presentationDirection === 'exiting') return <Layer style={{opacity: p < 0.5 ? 1 : 0}}>{children}</Layer>;
  const n = cols.length;
  const st = 0.07;
  const vec = dir === 'up' ? [0, -1] : dir === 'down' ? [0, 1] : dir === 'left' ? [-1, 0] : [1, 0];
  return (
    <AbsoluteFill>
      <Layer style={{opacity: p >= 0.5 ? 1 : 0}}>{children}</Layer>
      {cols.map((c, i) => {
        const inK = EASE.enter(seg(p, i * st, i * st + 0.36));
        const outK = EASE.exit(seg(p, 0.5 + (n - 1 - i) * st, 0.5 + (n - 1 - i) * st + 0.32));
        const pos = (1 - inK) - outK; // 1 (before) .. 0 (cover) .. -1 (gone)
        const tx = -vec[0] * pos * w, ty = -vec[1] * pos * h;
        return <AbsoluteFill key={i} style={{background: c, transform: `translate(${tx}px, ${ty}px)`}} />;
      })}
    </AbsoluteFill>
  );
};
export const layerSlide = (props: LayerSlideProps = {}) => present(LayerSlideC, props);

// ------------------------------------------------------------------ 21 team-color (diagonal field)
export type TeamColorProps = {colors?: string[]; angle?: number; direction?: 'left' | 'right'};
const TeamColorC: PC<TeamColorProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h} = useDims();
  if (presentationDirection === 'exiting') return <Layer style={{opacity: p < 0.5 ? 1 : 0}}>{children}</Layer>;
  const cols = passedProps.colors && passedProps.colors.length ? passedProps.colors : [C.gold, C.navyDeep, C.white];
  const main = cols[0], edge = cols[1] ?? cols[0], edge2 = cols[2] ?? edge;
  const ang = ((passedProps.angle ?? 22) * Math.PI) / 180;
  const ext = w * Math.cos(ang) + h * Math.sin(ang); // frame extent perpendicular to the stripes
  const thin = ext * 0.07;
  const body = ext * 1.08;
  const total = thin + body + thin;
  // stripe block center travels from -(ext/2 + total/2) to +(ext/2 + total/2) along the stripe normal
  const t = EASE.move(p);
  const travel = ext / 2 + total / 2;
  const sgn = passedProps.direction === 'left' ? -1 : 1;
  const c = sgn * mix(-travel, travel, t);
  const len = Math.hypot(w, h) * 1.6;
  const stripe = (off: number, width: number, color: string, key: string) => (
    <div key={key} style={{position: 'absolute', left: -width / 2 + off, top: -len / 2, width, height: len, background: color}} />
  );
  return (
    <AbsoluteFill>
      <Layer style={{opacity: p >= 0.5 ? 1 : 0}}>{children}</Layer>
      <div style={{position: 'absolute', left: w / 2, top: h / 2, width: 0, height: 0, transform: `rotate(${(-ang * 180) / Math.PI}deg) translateX(${c}px)`}}>
        {stripe(-sgn * (body / 2 + thin / 2), thin, sgn > 0 ? edge2 : edge, 'a')}
        {stripe(0, body + 2, main, 'b')}
        {stripe(sgn * (body / 2 + thin / 2), thin, sgn > 0 ? edge : edge2, 'c')}
      </div>
    </AbsoluteFill>
  );
};
export const teamColor = (props: TeamColorProps = {}) => present(TeamColorC, props);

// ------------------------------------------------------------------ 10 type-wipe (letterforms are the window)
export type TypeWipeProps = {text?: string; color?: string};
const TypeWipeC: PC<TypeWipeProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, portrait} = useDims();
  const id = useSafeId('tw');
  const text = (passedProps.text ?? 'NEXT').toUpperCase();
  if (presentationDirection === 'exiting') return <Layer style={{filter: `brightness(${mix(1, 0.55, seg(p, 0, 0.4))})`}}>{children}</Layer>;
  const fs = Math.min(((portrait ? 0.98 : 0.8) * w) / (text.length * 0.47), h * 0.62);
  const slide = EASE.enter(seg(p, 0, 0.5));
  const zoom = EASE.exit(seg(p, 0.5, 1));
  const x = mix(w * 1.55, w * 0.5, slide);
  const s = Math.pow(26, zoom);
  const cy = h * 0.5 + fs * 0.36;
  const tf = `translate(${w / 2} ${h / 2}) scale(${s}) translate(${-w / 2} ${-h / 2})`;
  const textEl = (extra: React.SVGProps<SVGTextElement>) => (
    <text x={x} y={cy} textAnchor="middle" fontFamily={FONT.impact} fontSize={fs} letterSpacing={fs * 0.02} {...extra}>
      {text}
    </text>
  );
  return (
    <AbsoluteFill>
      <Defs>
        <clipPath id={id} clipPathUnits="userSpaceOnUse">
          {textEl({transform: tf})}
        </clipPath>
      </Defs>
      <Layer style={{clipPath: `url(#${id})`}}>{children}</Layer>
      <Layer style={{opacity: seg(p, 0.86, 1)}}>{children}</Layer>
      <svg width={w} height={h} style={{position: 'absolute', opacity: 1 - seg(p, 0.6, 0.85)}}>
        <g transform={tf}>{textEl({fill: 'none', stroke: passedProps.color ?? C.gold, strokeWidth: 3 / s})}</g>
      </svg>
    </AbsoluteFill>
  );
};
export const typeWipe = (props: TypeWipeProps = {}) => present(TypeWipeC, props);

// ------------------------------------------------------------------ 28 light-sweep
export type LightSweepProps = {angle?: number; intensity?: number};
const LightSweepC: PC<LightSweepProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h} = useDims();
  const bump = Math.max(0, 1 - Math.abs(p - 0.5) / 0.5);
  const k = passedProps.intensity ?? 1;
  if (presentationDirection === 'exiting') return <Layer style={{filter: `brightness(${1 + 0.35 * k * bump * bump})`}}>{children}</Layer>;
  const t = EASE.move(p);
  const ang = passedProps.angle ?? 24;
  const bw = Math.hypot(w, h) * 0.55;
  const span = Math.hypot(w, h) + bw;
  const off = mix(-span / 2, span / 2, t);
  const op = seg(p, 0.44, 0.56);
  return (
    <AbsoluteFill>
      <Layer style={{opacity: op, filter: `brightness(${1 + 0.35 * k * bump * bump})`}}>{children}</Layer>
      <div
        style={{
          position: 'absolute', left: w / 2 - bw / 2, top: h / 2 - span, width: bw, height: span * 2,
          transform: `rotate(${ang}deg) translateX(${off}px)`, mixBlendMode: 'screen',
          background: `linear-gradient(90deg, rgba(255,246,226,0) 0%, rgba(255,246,226,${0.18 * k}) 30%, rgba(255,250,240,${0.9 * k}) 50%, rgba(255,246,226,${0.18 * k}) 70%, rgba(255,246,226,0) 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};
export const lightSweep = (props: LightSweepProps = {}) => present(LightSweepC, props);

// ------------------------------------------------------------------ 29 texture-wipe (hardwood brush with grained edge)
export type TextureWipeProps = {direction?: 'left' | 'right'; texture?: 'hardwood' | 'leather'; seed?: number};
const jagged = (n: number, seed: number, amp: number) => {
  const r = rng(seed);
  const ph = r() * 6.28;
  return Array.from({length: n + 1}, (_, i) => Math.sin(i * 0.45 + ph) * amp * 0.7 + Math.sin(i * 1.7 + ph * 2) * amp * 0.35 + (r() - 0.5) * amp * 0.9);
};
const TextureWipeC: PC<TextureWipeProps> = ({children, presentationDirection, presentationProgress: p, passedProps}) => {
  const {w, h, portrait} = useDims();
  if (presentationDirection === 'exiting') return <Layer>{children}</Layer>;
  const seed = passedProps.seed ?? 11;
  const N = 64;
  const amp = (portrait ? 0.03 : 0.022) * w;
  const j1 = jagged(N, seed, amp), j2 = jagged(N, seed + 7, amp);
  const bandW = w * (portrait ? 0.34 : 0.22);
  const t = EASE.move(p);
  const lead = mix(-amp * 2, w + bandW + amp * 2, t); // leading edge of the texture band
  const trail = lead - bandW; // behind the band the incoming is revealed
  const left = passedProps.direction === 'left';
  const X = (x: number) => (left ? w - x : x);
  const ys = Array.from({length: N + 1}, (_, i) => (i / N) * h);
  const revealPts: [number, number][] = [[X(-5), -5], ...ys.map((y, i) => [X(trail + j1[i]), y] as [number, number]), [X(-5), h + 5]];
  const bandPts: [number, number][] = [...ys.map((y, i) => [X(trail + j1[i] - 2), y] as [number, number]), ...ys.slice().reverse().map((y, i) => [X(lead + j2[N - i]), y] as [number, number])];
  const tone = passedProps.texture === 'leather' ? '#8E4A22' : '#B5824F';
  return (
    <AbsoluteFill>
      <Layer style={{clipPath: `path('${poly(revealPts)}')`}}>{children}</Layer>
      <Layer style={{clipPath: `path('${poly(bandPts)}')`}}>
        <Hardwood tone={tone} seed={seed + 30} />
        <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(0,0,0,0.28), rgba(0,0,0,0) 30%, rgba(255,255,255,0.08) 70%, rgba(0,0,0,0.2))'}} />
      </Layer>
    </AbsoluteFill>
  );
};
export const textureWipe = (props: TextureWipeProps = {}) => present(TextureWipeC, props);
