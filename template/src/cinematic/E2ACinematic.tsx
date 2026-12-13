// E2A Premium Sports Motion Graphics Library v1 (2026-12-13, E2A Originals EP01 Elevator V2).
// A data-driven 9:16 cinematic edit layer: real-footage segments (vertical reframe or editorial frame, slow motion, freezes),
// pre-rendered 3D plates, a layered hero/team reveal, a logo iris transition, kinetic white subtitles (E2A white standard),
// white emphasis typography, editorial motion titles and screen-space tactical marks over real footage.
// Everything is driven by props (frames in EDIT seconds, source coordinates in SOURCE pixels), nothing is episode-specific.
// Components (conceptual names in the V2 brief): E2AArchiveMontage = VideoSeg, E2AHeroPlayerReveal + E2ATeamIdentityReveal =
// HeroSeg, E2ARealityMatchCut / logo iris = IrisLayer, E2AKineticWhiteSubtitles = Subs, E2AEditorialTypography = Emph + Title,
// E2APlayerIsolation = Spot, E2APlayerTrackingV2 / E2AElevatorGapReveal / E2AShootingWindowV2 = Marks, E2ACinematicOutro =
// HeroSeg variant 'outro'.
import React from 'react';
import {AbsoluteFill, Freeze, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import '../theme';

const DISPLAY = 'Anton, Impact, sans-serif';
const BODY = 'Inter, Helvetica, Arial, sans-serif';
export const PAL = {navy: '#0B1C3D', gold: '#C9A24D', gsw: '#1D428A', gswYellow: '#FFC72C', white: '#FFFFFF', cyan: '#3FE0FF'};

type K = [number, number]; // [edit seconds, value]
const kv = (keys: K[] | number | undefined, t: number, dflt: number) => {
  if (keys === undefined) return dflt;
  if (typeof keys === 'number') return keys;
  if (keys.length === 1) return keys[0][1];
  return interpolate(t, keys.map((k) => k[0]), keys.map((k) => k[1]), {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
};
const ramp = (t: number, a: number, b: number, fi = 0.12, fo = 0.12) =>
  Math.min(interpolate(t, [a, a + fi], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}), interpolate(t, [b - fo, b], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));

export type Seg =
  | {type: 'video'; from: number; to: number; src: string; srcW: number; srcH: number; srcT: number; rate?: number; freeze?: boolean;
     /** vertical reframe: source centre x / y and zoom (1 = full source height) keyed in edit seconds */ cx?: K[] | number; cy?: K[] | number; zoom?: K[] | number;
     /** editorial frame: the whole 16:9 picture inside a navy frame (keeps every broadcast mark visible) */ frame?: {y: number; kicker?: string; label?: string};
     grade?: number; tag?: string}
  | {type: 'plate'; from: number; to: number; src: string; srcFrom: number; grade?: number}
  | {type: 'hero'; from: number; to: number; variant: 'intro' | 'outro'; cutout: string; logo: string; num: string; at: Record<string, number>;
     title?: string[]; name?: string; lines?: string[]; cta?: string; brand?: string; credit?: string};
export type Sub = {from: number; to: number; text: string};
export type Emph = {from: number; to: number; text: string; y?: number; size?: number; tone?: 'white' | 'yellow'; mode?: 'mask' | 'track' | 'split'};
export type Title = {from: number; to: number; lines: string[]; accent?: number[]; y?: number; size?: number; kicker?: string};
export type Chip = {from: number; to: number; index?: string; text: string; y?: number; size?: number};
export type Mark =
  | {type: 'ring'; from: number; to: number; seg: number; x: number; y: number; r?: number; color?: string; label?: string; labelDy?: number}
  | {type: 'bar'; from: number; to: number; seg: number; x1: number; y1: number; x2: number; y2: number; color?: string; label?: string}
  | {type: 'window'; from: number; to: number; seg: number; x: number; y: number; r?: number; label?: string; labelDy?: number}
  | {type: 'spot'; from: number; to: number; seg: number; x: K[]; y: K[]; r?: number; dark?: number};
export type Iris = {from: number; peak: number; to: number; logo: string};
export type Cinematic = {fps: number; duration: number; segs: Seg[]; subs?: Sub[]; emph?: Emph[]; titles?: Title[]; chips?: Chip[]; marks?: Mark[]; iris?: Iris[];
  previewTag?: string; subY?: number};

// ---------------------------------------------------------------- source -> screen mapping for a reframed video segment
type Map = {s: number; left: number; top: number; framed: boolean};
const segMap = (sg: Extract<Seg, {type: 'video'}>, t: number, W: number, H: number): Map => {
  if (sg.frame) {
    const s = W / sg.srcW;
    return {s, left: 0, top: sg.frame.y, framed: true};
  }
  const z = kv(sg.zoom, t, 1);
  const s = (H / sg.srcH) * z;
  const half = W / 2 / s;
  const cx = Math.max(half, Math.min(sg.srcW - half, kv(sg.cx, t, sg.srcW / 2)));
  const vh = H / 2 / s;
  const cy = Math.max(vh, Math.min(sg.srcH - vh, kv(sg.cy, t, sg.srcH / 2)));
  return {s, left: W / 2 - cx * s, top: H / 2 - cy * s, framed: false};
};

const Backdrop: React.FC<{t: number}> = ({t}) => (
  <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 42%, ${PAL.gsw} 0%, #12295A 38%, ${PAL.navy} 78%)`}}>
    <AbsoluteFill style={{opacity: 0.09, backgroundImage: 'repeating-linear-gradient(115deg, rgba(255,255,255,0.9) 0px, rgba(255,255,255,0.9) 1px, transparent 1px, transparent 46px)', backgroundPosition: `${t * 18}px 0px`}} />
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 50%, transparent 55%, rgba(0,0,0,0.55) 100%)'}} />
  </AbsoluteFill>
);

const VideoSeg: React.FC<{sg: Extract<Seg, {type: 'video'}>; fps: number}> = ({sg, fps}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const t = sg.from + f / fps;
  const m = segMap(sg, t, W, H);
  const vid = (
    <OffthreadVideo muted src={staticFile(sg.src)} startFrom={Math.round(sg.srcT * fps)} playbackRate={sg.rate ?? 1}
      style={{position: 'absolute', left: m.left, top: m.top, width: sg.srcW * m.s, height: sg.srcH * m.s, filter: `contrast(${1 + (sg.grade ?? 0.06)}) saturate(${1 + (sg.grade ?? 0.06)})`}} />
  );
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: PAL.navy}}>
      {sg.frame ? <Backdrop t={t} /> : null}
      {sg.freeze ? <Freeze frame={0}>{vid}</Freeze> : vid}
      {sg.frame ? (
        <>
          <div style={{position: 'absolute', left: 0, top: m.top - 3, width: W, height: 3, background: PAL.gswYellow, opacity: 0.85}} />
          <div style={{position: 'absolute', left: 0, top: m.top + sg.srcH * m.s, width: W, height: 3, background: PAL.gswYellow, opacity: 0.85}} />
          {sg.frame.kicker ? <div style={{position: 'absolute', top: m.top - 120, width: W, textAlign: 'center', fontFamily: BODY, fontWeight: 700, letterSpacing: 10, fontSize: 30, color: PAL.gswYellow}}>{sg.frame.kicker}</div> : null}
          {sg.frame.label ? <div style={{position: 'absolute', top: m.top - 78, width: W, textAlign: 'center', fontFamily: DISPLAY, fontSize: 56, color: PAL.white, letterSpacing: 2}}>{sg.frame.label}</div> : null}
        </>
      ) : (
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(5,12,30,0.55) 0%, transparent 18%, transparent 66%, rgba(5,12,30,0.62) 100%)'}} />
      )}
      {sg.tag ? <div style={{position: 'absolute', top: 54, width: W, textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 21, letterSpacing: 3, color: 'rgba(255,255,255,0.72)'}}>{sg.tag}</div> : null}
    </AbsoluteFill>
  );
};

const PlateSeg: React.FC<{sg: Extract<Seg, {type: 'plate'}>; fps: number}> = ({sg, fps}) => (
  <AbsoluteFill>
    <OffthreadVideo muted src={staticFile(sg.src)} startFrom={Math.round(sg.srcFrom * fps)} style={{width: '100%', height: '100%', filter: `contrast(${1 + (sg.grade ?? 0.04)})`}} />
  </AbsoluteFill>
);

// ---------------------------------------------------------------- hero player + team identity reveal (layered, parallax)
const HeroSeg: React.FC<{sg: Extract<Seg, {type: 'hero'}>; fps: number}> = ({sg, fps}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const t = sg.from + f / fps;
  const a = sg.at;
  const ease = (x: number, x0: number, x1: number) => interpolate(x, [x0, x1], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const outro = sg.variant === 'outro';
  const logoK = ease(t, a.logo, a.logo + 0.45);
  const cutK = ease(t, a.cut, a.cut + 0.55);
  const numK = ease(t, a.num ?? a.logo, (a.num ?? a.logo) + 0.7);
  const drift = (t - sg.from) * 6;
  const cutH = outro ? 1560 : 1720;
  const cutW = cutH * (1889 / 4621);
  const cutX = outro ? W * 0.62 - cutW / 2 : W / 2 - cutW / 2;
  const cutY = outro ? 330 : 520;
  const sweep = interpolate(t, [a.sweep ?? a.cut + 0.5, (a.sweep ?? a.cut + 0.5) + 0.9], [-0.6, 1.6], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const maskUrl = `url(${staticFile(sg.cutout)})`;
  const titleK = a.title !== undefined ? ease(t, a.title, a.title + 0.35) : 0;
  const nameK = a.name !== undefined ? ease(t, a.name, a.name + 0.4) : 0;
  const linesK = (i: number) => (a.lines !== undefined ? ease(t, a.lines + i * 0.55, a.lines + i * 0.55 + 0.35) : 0);
  const ctaK = a.cta !== undefined ? ease(t, a.cta, a.cta + 0.4) : 0;
  const fadeOut = interpolate(t, [sg.to - 0.25, sg.to], [1, 0.0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{overflow: 'hidden', opacity: outro ? 1 : fadeOut}}>
      <Backdrop t={t} />
      {/* depth typography: the number behind everything */}
      <div style={{position: 'absolute', width: W, top: outro ? 120 : 210, textAlign: outro ? 'left' : 'center', left: outro ? -40 : 0, fontFamily: DISPLAY, fontSize: outro ? 1050 : 1180, lineHeight: 1,
        color: 'transparent', WebkitTextStroke: `4px rgba(255,199,44,${0.42 * numK})`, transform: `translateY(${(1 - numK) * 80 - drift}px) scale(${0.94 + 0.06 * numK})`}}>{sg.num}</div>
      {/* team identity (official mark, uniform scale only) */}
      <Img src={staticFile(sg.logo)} style={{position: 'absolute', width: outro ? 230 : 880, height: outro ? 230 : 880, left: outro ? 70 : W / 2 - 440, top: outro ? 150 : 470 + drift * 0.5,
        opacity: logoK * (outro ? 1 : interpolate(cutK, [0, 1], [1, 0.9])), transform: `scale(${0.82 + 0.18 * logoK})`, filter: `drop-shadow(0 12px 40px rgba(0,0,0,0.45))`}} />
      {/* foreground cut-out: mask reveal (bottom -> top) + parallax + light sweep clipped to the silhouette */}
      <div style={{position: 'absolute', left: cutX, top: cutY + (1 - cutK) * 90 - drift * 1.6, width: cutW, height: cutH, clipPath: `inset(${(1 - cutK) * 100}% 0 0 0)`}}>
        <Img src={staticFile(sg.cutout)} style={{width: '100%', height: '100%', filter: 'drop-shadow(0 30px 60px rgba(0,0,0,0.55)) contrast(1.05)'}} />
        {cutK > 0.02 && cutK < 0.98 ? <div style={{position: 'absolute', left: -60, right: -60, top: `${(1 - cutK) * 100}%`, height: 4, background: PAL.gswYellow, boxShadow: `0 0 24px 6px ${PAL.gswYellow}`, opacity: 0.9}} /> : null}
        <div style={{position: 'absolute', inset: 0, WebkitMaskImage: maskUrl, WebkitMaskSize: '100% 100%', maskImage: maskUrl, maskSize: '100% 100%',
          background: `linear-gradient(105deg, transparent ${sweep * 100 - 14}%, rgba(255,255,255,0.55) ${sweep * 100}%, transparent ${sweep * 100 + 14}%)`}} />
      </div>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, transparent 62%, rgba(6,14,34,0.88) 100%)'}} />
      {sg.title ? (
        <div style={{position: 'absolute', top: 96, width: W, textAlign: 'center'}}>
          {sg.title.map((l, i) => (
            <div key={i} style={{overflow: 'hidden', height: 168}}>
              <div style={{fontFamily: DISPLAY, fontSize: 156, lineHeight: 1.08, letterSpacing: 2, color: i === sg.title!.length - 1 ? PAL.gswYellow : PAL.white,
                transform: `translateY(${(1 - ease(t, (a.title ?? 0) + i * 0.12, (a.title ?? 0) + i * 0.12 + 0.35)) * 170}px)`, textShadow: '0 8px 30px rgba(0,0,0,0.5)'}}>{l}</div>
            </div>
          ))}
        </div>
      ) : null}
      {sg.name ? (
        <div style={{position: 'absolute', top: outro ? 410 : 1600, width: W, textAlign: outro ? 'left' : 'center', left: outro ? 74 : 0, opacity: nameK, transform: `translateY(${(1 - nameK) * 24}px)`}}>
          <div style={{fontFamily: BODY, fontWeight: 800, fontSize: outro ? 34 : 40, letterSpacing: 16 - 6 * nameK + 6, color: PAL.white}}>{sg.name}</div>
        </div>
      ) : null}
      {sg.lines ? (
        <div style={{position: 'absolute', top: 1150, left: 0, width: W, textAlign: 'center'}}>
          {sg.lines.map((l, i) => (
            <div key={i} style={{overflow: 'hidden', height: 146}}>
              <div style={{fontFamily: DISPLAY, fontSize: 128, lineHeight: 1.12, color: i === sg.lines!.length - 1 ? PAL.gswYellow : PAL.white, transform: `translateY(${(1 - linesK(i)) * 150}px)`, textShadow: '0 8px 30px rgba(0,0,0,0.55)'}}>{l}</div>
            </div>
          ))}
        </div>
      ) : null}
      {sg.cta ? (
        <div style={{position: 'absolute', top: 1560, width: W, textAlign: 'center', opacity: ctaK, transform: `translateY(${(1 - ctaK) * 20}px)`}}>
          <div style={{height: 3, width: 120 + 380 * ctaK, margin: '0 auto 26px', background: PAL.gold}} />
          <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 38, letterSpacing: 6, color: PAL.white}}>{sg.cta}</div>
          {sg.brand ? <Img src={staticFile(sg.brand)} style={{height: 120, marginTop: 34}} /> : null}
        </div>
      ) : null}
      {sg.credit ? <div style={{position: 'absolute', bottom: 22, width: W, textAlign: 'center', fontFamily: BODY, fontSize: 17, color: 'rgba(255,255,255,0.55)'}}>{sg.credit}</div> : null}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- overlays
const Subs: React.FC<{subs: Sub[]; t: number; y: number}> = ({subs, t, y}) => {
  const s = subs.find((x) => t >= x.from && t < x.to);
  if (!s) return null;
  const o = ramp(t, s.from, s.to, 0.1, 0.1);
  return (
    <div style={{position: 'absolute', top: y, left: 90, right: 90, textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 50, lineHeight: 1.25, color: PAL.white, opacity: o,
      textShadow: '0 2px 10px rgba(0,0,0,0.55), 0 0 2px rgba(0,0,0,0.6)'}}>{s.text}</div>
  );
};

const EmphL: React.FC<{e: Emph; t: number}> = ({e, t}) => {
  const k = interpolate(t, [e.from, e.from + 0.28], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const o = ramp(t, e.from, e.to, 0.05, 0.18);
  const mode = e.mode ?? 'mask';
  return (
    <div style={{position: 'absolute', top: e.y ?? 1360, width: '100%', textAlign: 'center', opacity: o, overflow: mode === 'mask' ? 'hidden' : undefined, height: (e.size ?? 120) * 1.25}}>
      <div style={{fontFamily: DISPLAY, fontSize: e.size ?? 120, lineHeight: 1.18, color: e.tone === 'yellow' ? PAL.gswYellow : PAL.white,
        letterSpacing: mode === 'track' ? 30 - 26 * k : 2, transform: mode === 'mask' ? `translateY(${(1 - k) * (e.size ?? 120) * 1.2}px)` : `scale(${1.08 - 0.08 * k})`,
        textShadow: '0 6px 26px rgba(0,0,0,0.55)'}}>{e.text}</div>
    </div>
  );
};

const TitleL: React.FC<{ti: Title; t: number}> = ({ti, t}) => {
  const o = ramp(t, ti.from, ti.to, 0.05, 0.2);
  return (
    <div style={{position: 'absolute', top: ti.y ?? 210, left: 70, right: 70, opacity: o}}>
      {ti.kicker ? <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 28, letterSpacing: 9, color: PAL.gswYellow, marginBottom: 10}}>{ti.kicker}</div> : null}
      {ti.lines.map((l, i) => {
        const k = interpolate(t, [ti.from + i * 0.1, ti.from + i * 0.1 + 0.32], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
        return (
          <div key={i} style={{overflow: 'hidden', height: (ti.size ?? 110) * 1.1}}>
            <div style={{fontFamily: DISPLAY, fontSize: ti.size ?? 110, lineHeight: 1.1, color: ti.accent?.includes(i) ? PAL.gswYellow : PAL.white, transform: `translateY(${(1 - k) * 120}px)`, textShadow: '0 6px 26px rgba(0,0,0,0.5)'}}>{l}</div>
          </div>
        );
      })}
      <div style={{height: 4, width: 150 * interpolate(t, [ti.from + 0.2, ti.from + 0.6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}), background: PAL.gswYellow, marginTop: 12}} />
    </div>
  );
};

const ChipL: React.FC<{c: Chip; t: number}> = ({c, t}) => {
  const o = ramp(t, c.from, c.to, 0.15, 0.15);
  const k = interpolate(t, [c.from, c.from + 0.3], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  return (
    <div style={{position: 'absolute', top: c.y ?? 250, width: '100%', textAlign: 'center', opacity: o, transform: `translateY(${(1 - k) * 14}px)`}}>
      <span style={{fontFamily: BODY, fontWeight: 800, fontSize: c.size ?? 34, letterSpacing: 7, color: PAL.white, textShadow: '0 2px 12px rgba(0,0,0,0.6)'}}>
        {c.index ? <span style={{color: PAL.gswYellow, marginRight: 18}}>{c.index}</span> : null}{c.text}
      </span>
    </div>
  );
};

const MarksL: React.FC<{marks: Mark[]; segs: Seg[]; t: number; W: number; H: number}> = ({marks, segs, t, W, H}) => (
  <AbsoluteFill>
    <svg width={W} height={H} style={{position: 'absolute'}}>
      <defs>
        <radialGradient id="win"><stop offset="0%" stopColor="#7CFFB0" stopOpacity="0.38" /><stop offset="70%" stopColor="#43F06A" stopOpacity="0.16" /><stop offset="100%" stopColor="#43F06A" stopOpacity="0" /></radialGradient>
      </defs>
      {marks.map((m, i) => {
        if (t < m.from || t >= m.to) return null;
        const sg = segs[m.seg];
        if (!sg || sg.type !== 'video') return null;
        const mp = segMap(sg, t, W, H);
        const P = (x: number, y: number) => [mp.left + x * mp.s, mp.top + y * mp.s];
        const o = ramp(t, m.from, m.to, 0.18, 0.18);
        const k = interpolate(t, [m.from, m.from + 0.35], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.6))});
        if (m.type === 'spot') {
          const [x, y] = P(kv(m.x, t, 0), kv(m.y, t, 0));
          const r = (m.r ?? 170) * mp.s;
          return (
            <g key={i} opacity={o}>
              <defs><radialGradient id={`sp${i}`} cx={x} cy={y} r={r * 3.2} gradientUnits="userSpaceOnUse"><stop offset="0.28" stopColor="#000" stopOpacity="0" /><stop offset="1" stopColor="#000" stopOpacity={m.dark ?? 0.5} /></radialGradient></defs>
              <rect x={0} y={0} width={W} height={H} fill={`url(#sp${i})`} />
            </g>
          );
        }
        if (m.type === 'ring' || m.type === 'window') {
          const [x, y] = P(m.x, m.y);
          const r = (m.r ?? (m.type === 'window' ? 120 : 34)) * mp.s * k;
          const col = m.type === 'window' ? '#43F06A' : m.color ?? PAL.gswYellow;
          return (
            <g key={i} opacity={o}>
              {m.type === 'window' ? <ellipse cx={x} cy={y} rx={r} ry={r * 0.42} fill="url(#win)" stroke="#7CFFB0" strokeOpacity={0.75} strokeWidth={3} strokeDasharray="14 10" /> : null}
              {m.type === 'ring' ? <ellipse cx={x} cy={y} rx={r} ry={r * 0.4} fill="none" stroke={col} strokeWidth={6} style={{filter: `drop-shadow(0 0 8px ${col})`}} /> : null}
              {m.label ? <text x={x} y={y + (m.labelDy ?? (m.type === 'window' ? r * 0.42 + 56 : 62))} textAnchor="middle" fontFamily={BODY} fontWeight={800} fontSize={30} letterSpacing={4} fill={PAL.white} style={{paintOrder: 'stroke'}} stroke="rgba(0,0,0,0.55)" strokeWidth={5}>{m.label}</text> : null}
            </g>
          );
        }
        if (m.type === 'bar') {
          const [x1, y1] = P(m.x1, m.y1);
          const [x2, y2] = P(m.x2, m.y2);
          const col = m.color ?? PAL.gswYellow;
          const xm = x1 + (x2 - x1) * k, ym = y1 + (y2 - y1) * k;
          return (
            <g key={i} opacity={o}>
              <line x1={x1} y1={y1} x2={xm} y2={ym} stroke={col} strokeWidth={10} strokeLinecap="round" style={{filter: `drop-shadow(0 0 10px ${col})`}} />
              {m.label ? <text x={(x1 + x2) / 2} y={Math.min(y1, y2) - 34} textAnchor="middle" fontFamily={BODY} fontWeight={800} fontSize={30} letterSpacing={4} fill={PAL.white} style={{paintOrder: 'stroke'}} stroke="rgba(0,0,0,0.55)" strokeWidth={5}>{m.label}</text> : null}
            </g>
          );
        }
        return null;
      })}
    </svg>
  </AbsoluteFill>
);

const IrisL: React.FC<{iris: Iris[]; t: number; W: number}> = ({iris, t, W}) => (
  <>
    {iris.map((ir, i) => {
      if (t < ir.from || t >= ir.to) return null;
      const grow = interpolate(t, [ir.from, ir.peak], [0.18, 9], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic)});
      const o = interpolate(t, [ir.from, ir.from + 0.15, ir.peak, ir.to], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
      const size = W * 0.8;
      return (
        <AbsoluteFill key={i} style={{alignItems: 'center', justifyContent: 'center', opacity: o, pointerEvents: 'none'}}>
          <Img src={staticFile(ir.logo)} style={{width: size, height: size, transform: `scale(${grow})`}} />
        </AbsoluteFill>
      );
    })}
  </>
);

export const E2ACinematic: React.FC<Cinematic> = (p) => {
  const f = useCurrentFrame();
  const {width: W, height: H, fps} = useVideoConfig();
  const t = f / fps;
  const real = p.segs.find((s) => s.type === 'video' && t >= s.from && t < s.to) as Extract<Seg, {type: 'video'}> | undefined;
  return (
    <AbsoluteFill style={{background: PAL.navy}}>
      {p.segs.map((sg, i) => {
        const a = Math.round(sg.from * fps), n = Math.max(1, Math.round(sg.to * fps) - a);
        return (
          <Sequence key={i} from={a} durationInFrames={n} premountFor={fps}>
            {sg.type === 'video' ? <VideoSeg sg={sg} fps={fps} /> : sg.type === 'plate' ? <PlateSeg sg={sg} fps={fps} /> : <HeroSeg sg={sg} fps={fps} />}
          </Sequence>
        );
      })}
      <MarksL marks={p.marks ?? []} segs={p.segs} t={t} W={W} H={H} />
      {(p.chips ?? []).map((c, i) => (t >= c.from && t < c.to ? <ChipL key={i} c={c} t={t} /> : null))}
      {(p.titles ?? []).map((ti, i) => (t >= ti.from && t < ti.to ? <TitleL key={i} ti={ti} t={t} /> : null))}
      {(p.emph ?? []).map((e, i) => (t >= e.from && t < e.to ? <EmphL key={i} e={e} t={t} /> : null))}
      <Subs subs={p.subs ?? []} t={t} y={p.subY ?? 1420} />
      <IrisL iris={p.iris ?? []} t={t} W={W} />
      {p.previewTag && real ? <div style={{position: 'absolute', top: 18, width: W, textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 19, letterSpacing: 2, color: 'rgba(255,255,255,0.6)'}}>{p.previewTag}</div> : null}
    </AbsoluteFill>
  );
};

export const cinematicDuration = (p: Cinematic) => Math.round(p.duration * (p.fps ?? 30));
