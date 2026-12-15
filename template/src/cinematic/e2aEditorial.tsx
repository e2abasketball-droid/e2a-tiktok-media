// E2A ELITE SPORTS EDITING SYSTEM v2 (2026-12-14, E2A Originals EP03 Hammer Action V2 brief). Opt-in segment types for E2ACinematic.
// Nothing here changes an older edit: each block is selected by `seg.type`.
//   * 'compose'   E2A Editorial Composition: a designed 9:16 frame built from layers (designed black background with selective
//                 light / brushed-metal texture / court lines, photographs, player cut-outs, depth typography, rules, tactical
//                 paths, a frozen 3D plate). Covers: Collective Hero Reveal, Historical Photo Composition, coach presentation,
//                 Court-Line Transition (an editorial line that becomes the 3D court line), Premium Team Outro.
//                 Rule (owner 14 Dec): nothing moves by itself. Layers enter with masks / fades; no automatic zoom.
//   * 'broadcast' E2A Broadcast Vertical Integration: the WHOLE 16:9 broadcast picture (marks, scorebug and credits untouched) on
//                 top + a synced DETAIL window of the same frames below (crop keyed in SOURCE time, follows the action), a thin
//                 link box showing where the detail comes from, Professional Player Tracking rings keyed in source px + source time.
//   * 'split'     E2A Dual Action Sync: two windows of the SAME pre-rendered 3D play at the SAME play time (two cameras, one
//                 timeline), seam with the subtitle, a shared sync clock as proof that nothing is invented.
import React from 'react';
import {AbsoluteFill, Freeze, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import type {Typo} from './e2aElite';

const clamp = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
const eo = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
const eio = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
const SILVER = '#C9CED4', GOLD = '#C9A24D';
type Box = {x: number; y: number; w: number; h: number};
type Grade = {b?: number; c?: number; s?: number; mono?: number; warm?: number; invert?: number};
const filt = (g?: Grade) => `brightness(${g?.b ?? 1}) contrast(${g?.c ?? 1.03}) saturate(${g?.s ?? 1}) grayscale(${g?.mono ?? 0})${g?.warm ? ` sepia(${g.warm})` : ''}${g?.invert ? ` invert(${g.invert})` : ''}`;
type Mode = 'up' | 'down' | 'left' | 'right' | 'fade' | 'none';
const inset = (k: number, m: Mode) => {
  const r = (1 - k) * 100;
  return m === 'up' ? `inset(${r}% 0 0 0)` : m === 'down' ? `inset(0 0 ${r}% 0)` : m === 'left' ? `inset(0 0 0 ${r}%)` : m === 'right' ? `inset(0 ${r}% 0 0)` : undefined;
};
const fitBox = (box: Box, srcW: number, srcH: number, cx: number, cy: number, z: number, contain = false) => {
  const s = (contain ? Math.min(box.w / srcW, box.h / srcH) : Math.max(box.w / srcW, box.h / srcH)) * z;
  if (contain) return {s, left: (box.w - srcW * s) / 2, top: (box.h - srcH * s) / 2};
  const hw = box.w / 2 / s, hh = box.h / 2 / s;
  const x = Math.max(hw, Math.min(srcW - hw, cx)), y = Math.max(hh, Math.min(srcH - hh, cy));
  return {s, left: box.w / 2 - x * s, top: box.h / 2 - y * s};
};
/** piecewise-linear keys [x, v...] -> values at x (clamped) */
const keyAt = (keys: number[][], x: number): number[] => {
  if (x <= keys[0][0]) return keys[0].slice(1);
  for (let i = 1; i < keys.length; i++) {
    const a = keys[i - 1], b = keys[i];
    if (x <= b[0]) {
      const u = (x - a[0]) / Math.max(1e-9, b[0] - a[0]);
      const e = u * u * (3 - 2 * u); // smoothstep between keys (no snapping of tracked marks)
      return a.slice(1).map((v, j) => v + (b[j + 1] - v) * e);
    }
  }
  return keys[keys.length - 1].slice(1);
};
const vis = (t: number, at = -1e9, dur = 0.5, out?: [number, number]) =>
  eo(t, at, at + dur) * (out ? interpolate(t, out, [1, 0], clamp) : 1);

// ================================================================= 'compose'
type Common = {at?: number; dur?: number; out?: [number, number]; o?: number};
export type Layer =
  | ({k: 'bg'; tone?: 'charcoal' | 'black' | 'graphite'; light?: [number, number, number?]; texture?: number; lines?: number; vignette?: number} & Common)
  | ({k: 'img'; src: string; srcW: number; srcH: number; box: Box; cx?: number; cy?: number; zoom?: number; contain?: boolean; reveal?: Mode; grade?: Grade;
      shadow?: number; fade?: {edge: 'bottom' | 'top' | 'left' | 'right'; len: number}[]; line?: string; /** e.g. 'screen' for a mark on white printed as a light mark */ blend?: string} & Common)
  | ({k: 'video'; src: string; srcFrom: number; srcW: number; srcH: number; box: Box; cx?: number; cy?: number; zoom?: number; freeze?: boolean; reveal?: Mode; grade?: Grade; line?: string} & Common)
  | ({k: 'text'; text: string; x: number; y: number; size: number; font?: 'display' | 'sub' | 'label'; w?: number; align?: 'left' | 'center' | 'right';
      color?: string; stroke?: number; reveal?: 'mask' | 'fade' | 'track' | 'wipe'; track?: number; weight?: number; lineH?: number} & Common)
  | ({k: 'rule'; x: number; y: number; w: number; h?: number; color?: string; from?: 'left' | 'right' | 'center'; vertical?: boolean} & Common)
  | ({k: 'path'; pts: [number, number][]; color?: string; width?: number; dots?: [number, number][]; dotR?: number; glow?: boolean; dash?: string} & Common)
  | ({k: 'court'; x: number; y: number; s: number; rot?: number; color?: string; width?: number} & Common)
  | ({k: 'light'; x: number; y: number; rx: number; ry: number; color?: string} & Common);
export type Compose = {type: 'compose'; from: number; to: number; layers: Layer[]; credit?: string; enter?: {mode: 'up' | 'down' | 'left' | 'right'; dur?: number; line?: string}};

const BG: React.FC<{l: Extract<Layer, {k: 'bg'}>; W: number; H: number}> = ({l, W, H}) => {
  const base = l.tone === 'black' ? ['#0A0A0B', '#050505'] : l.tone === 'graphite' ? ['#2A2C30', '#111214'] : ['#1B1C1F', '#08090A'];
  const [lx, ly, lr] = l.light ?? [50, 38, 70];
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse ${lr ?? 70}% ${(lr ?? 70) * 0.62}% at ${lx}% ${ly}%, ${base[0]} 0%, ${base[1]} 100%)`}}>
      {l.texture ? <AbsoluteFill style={{opacity: l.texture, backgroundImage: 'repeating-linear-gradient(90deg, rgba(255,255,255,0.06) 0px, rgba(255,255,255,0.0) 1px, rgba(0,0,0,0.05) 2px, rgba(255,255,255,0.0) 3px)', mixBlendMode: 'screen'}} /> : null}
      {l.texture ? <AbsoluteFill style={{opacity: l.texture * 0.9, background: 'linear-gradient(115deg, transparent 30%, rgba(201,206,212,0.10) 48%, transparent 66%)'}} /> : null}
      {l.lines ? (
        <svg width={W} height={H} style={{position: 'absolute', inset: 0, opacity: l.lines}}>
          {[-400, 120, 640].map((x, i) => <line key={i} x1={x} y1={H} x2={x + H * 0.6} y2={0} stroke={SILVER} strokeWidth={1.2} />)}
        </svg>
      ) : null}
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 45%, transparent 48%, rgba(0,0,0,${l.vignette ?? 0.55}) 100%)`}} />
    </AbsoluteFill>
  );
};

/** flat half court (FIBA proportions, metres -> px via s): baseline at y, centred on x; rot in degrees */
const CourtL: React.FC<{l: Extract<Layer, {k: 'court'}>; k: number; W: number; H: number}> = ({l, k, W, H}) => {
  const s = l.s;
  const c = l.color ?? SILVER;
  const sw = l.width ?? 2;
  // rim 1.575 m from baseline; key 4.9 x 5.8; 3pt 6.75 arc, corners 0.9 from sideline (7.5 - 0.9 = 6.6)
  const R3 = 6.75 * s, rimY = 1.575 * s;
  const ang = Math.asin(6.6 / 6.75);
  const ax = 6.6 * s, ay = rimY + Math.cos(ang) * R3;
  const d3 = `M${-ax},0 L${-ax},${ay} A${R3},${R3} 0 0 0 ${ax},${ay} L${ax},0`;
  const len = 2 * ay + R3 * (Math.PI - 2 * ang) + 2 * ax;
  return (
    <svg width={W} height={H} style={{position: 'absolute', inset: 0, opacity: (l.o ?? 0.25)}}>
      <g transform={`translate(${l.x},${l.y}) rotate(${l.rot ?? 0}) scale(1,-1)`} fill="none" stroke={c} strokeWidth={sw}>
        <line x1={-7.5 * s * k} y1={0} x2={7.5 * s * k} y2={0} />
        <rect x={-2.45 * s} y={0} width={4.9 * s} height={5.8 * s * k} />
        <circle cx={0} cy={5.8 * s} r={1.8 * s * k} />
        <circle cx={0} cy={rimY} r={0.23 * s * k} />
        <path d={d3} strokeDasharray={len} strokeDashoffset={len * (1 - k)} />
      </g>
    </svg>
  );
};

const LayerL: React.FC<{l: Layer; t: number; W: number; H: number; ty: Typo; fps: number; segFrom: number}> = ({l, t, W, H, ty, fps, segFrom}) => {
  const v = vis(t, l.at, l.dur ?? 0.5, l.out);
  const k = l.at === undefined ? 1 : eo(t, l.at, l.at + (l.dur ?? 0.5));
  const o = (l.o ?? 1) * (l.out ? interpolate(t, l.out, [1, 0], clamp) : 1);
  if (l.k === 'bg') return <BG l={l} W={W} H={H} />;
  if (l.k === 'court') return <CourtL l={l} k={eio(t, l.at ?? -1, (l.at ?? -1) + (l.dur ?? 0.8))} W={W} H={H} />;
  if (l.k === 'light') return <div style={{position: 'absolute', left: l.x - l.rx, top: l.y - l.ry, width: 2 * l.rx, height: 2 * l.ry, opacity: v * (l.o ?? 1),
    background: `radial-gradient(ellipse at 50% 50%, ${l.color ?? 'rgba(201,206,212,0.22)'} 0%, transparent 70%)`}} />;
  if (l.k === 'img' || l.k === 'video') {
    const m = fitBox(l.box, l.srcW, l.srcH, l.cx ?? l.srcW / 2, l.cy ?? l.srcH / 2, l.zoom ?? 1, l.k === 'img' && l.contain);
    const mode: Mode = l.reveal ?? 'fade';
    const masks = l.k === 'img' && l.fade ? l.fade.map((f) => `linear-gradient(${f.edge === 'bottom' ? 'to top' : f.edge === 'top' ? 'to bottom' : f.edge === 'left' ? 'to right' : 'to left'}, transparent 0px, #000 ${f.len}px)`).join(', ') : undefined;
    const media = l.k === 'img'
      ? <Img src={staticFile(l.src)} style={{position: 'absolute', left: m.left, top: m.top, width: l.srcW * m.s, height: l.srcH * m.s, filter: filt(l.grade)}} />
      : (() => {
        const vid = <OffthreadVideo muted src={staticFile(l.src)} startFrom={Math.round(l.srcFrom * fps)} style={{position: 'absolute', left: m.left, top: m.top, width: l.srcW * m.s, height: l.srcH * m.s, filter: filt(l.grade)}} />;
        return l.freeze ? <Freeze frame={0}>{vid}</Freeze> : vid;
      })();
    const lead = l.line && k > 0.01 && k < 0.99 && mode !== 'fade' && mode !== 'none';
    return (
      <>
        <div style={{position: 'absolute', left: l.box.x, top: l.box.y, width: l.box.w, height: l.box.h, overflow: 'hidden', clipPath: mode === 'fade' || mode === 'none' ? undefined : inset(k, mode),
          opacity: mode === 'fade' ? v * (l.o ?? 1) : o, WebkitMaskImage: masks, WebkitMaskComposite: masks && masks.includes('),') ? 'source-in' : undefined,
          mixBlendMode: l.k === 'img' && l.blend ? (l.blend as React.CSSProperties['mixBlendMode']) : undefined,
          filter: l.k === 'img' && l.shadow ? `drop-shadow(0 26px 46px rgba(0,0,0,${l.shadow}))` : undefined}}>
          {media}
        </div>
        {lead ? (mode === 'up' || mode === 'down'
          ? <div style={{position: 'absolute', left: l.box.x - 40, width: l.box.w + 80, top: l.box.y + (mode === 'up' ? (1 - k) : k) * l.box.h - 1.5, height: 3, background: l.line}} />
          : <div style={{position: 'absolute', top: l.box.y - 40, height: l.box.h + 80, left: l.box.x + (mode === 'left' ? (1 - k) : k) * l.box.w - 1.5, width: 3, background: l.line}} />) : null}
      </>
    );
  }
  if (l.k === 'text') {
    const fam = l.font === 'sub' ? ty.sub : l.font === 'label' ? ty.label : ty.display;
    const wgt = l.weight ?? (l.font === 'sub' ? ty.subW : l.font === 'label' ? ty.labelW : ty.displayW);
    const lines = l.text.split('\n');
    const lh = l.lineH ?? (l.font === 'display' || !l.font ? 0.9 : 1.15);
    const rv = l.reveal ?? 'mask';
    const box: React.CSSProperties = {position: 'absolute', top: l.y, textAlign: l.align ?? 'left', opacity: rv === 'fade' ? v * (l.o ?? 1) : o,
      ...(l.align === 'center' ? {left: 0, width: W} : l.align === 'right' ? {right: W - l.x} : {left: l.x}), ...(l.w ? {width: l.w} : {})};
    return (
      <div style={box}>
        {lines.map((ln, i) => {
          const ki = l.at === undefined ? 1 : eo(t, l.at + i * 0.09, l.at + i * 0.09 + (l.dur ?? 0.45));
          return (
            <div key={i} style={{overflow: rv === 'mask' ? 'hidden' : undefined, height: l.size * lh + (rv === 'mask' ? 4 : 0), clipPath: rv === 'wipe' ? `inset(0 ${(1 - ki) * 100}% 0 0)` : undefined}}>
              <div style={{fontFamily: fam, fontWeight: wgt, fontSize: l.size, lineHeight: lh, whiteSpace: 'pre', letterSpacing: rv === 'track' ? (l.track ?? 0) + (1 - ki) * 18 : l.track ?? (l.font === 'label' ? ty.labelTrack : ty.displayTrack),
                color: l.stroke ? 'transparent' : l.color ?? '#FFFFFF', WebkitTextStroke: l.stroke ? `${l.stroke}px ${l.color ?? '#FFFFFF'}` : undefined,
                transform: rv === 'mask' ? `translateY(${(1 - ki) * 105}%)` : undefined, opacity: rv === 'track' ? ki : 1}}>{ln}</div>
            </div>
          );
        })}
      </div>
    );
  }
  if (l.k === 'rule') {
    const len = (l.vertical ? l.h ?? 0 : l.w) * k;
    const th = l.vertical ? l.w : l.h ?? 3;
    const st: React.CSSProperties = l.vertical
      ? {left: l.x, top: l.y, width: th, height: len}
      : {top: l.y, height: th, width: len, left: l.from === 'right' ? l.x + l.w - len : l.from === 'center' ? l.x + (l.w - len) / 2 : l.x};
    return <div style={{position: 'absolute', ...st, background: l.color ?? GOLD, opacity: o}} />;
  }
  if (l.k === 'path') {
    const kk = l.at === undefined ? 1 : eio(t, l.at, l.at + (l.dur ?? 0.8));
    let L = 0;
    for (let i = 1; i < l.pts.length; i++) L += Math.hypot(l.pts[i][0] - l.pts[i - 1][0], l.pts[i][1] - l.pts[i - 1][1]);
    const d = l.pts.map((p, i) => `${i ? 'L' : 'M'}${p[0]},${p[1]}`).join(' ');
    const col = l.color ?? GOLD;
    return (
      <svg width={W} height={H} style={{position: 'absolute', inset: 0, opacity: o}}>
        <path d={d} fill="none" stroke={col} strokeWidth={l.width ?? 4} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={l.dash ?? L} strokeDashoffset={l.dash ? 0 : L * (1 - kk)}
          style={l.glow ? {filter: `drop-shadow(0 0 8px ${col})`} : undefined} opacity={l.dash ? kk : 1} />
        {(l.dots ?? []).map((p, i) => {
          const dk = l.at === undefined ? 1 : eo(t, l.at + (l.dur ?? 0.8) * (i / Math.max(1, (l.dots ?? []).length)), l.at + (l.dur ?? 0.8) * (i / Math.max(1, (l.dots ?? []).length)) + 0.3);
          return <circle key={i} cx={p[0]} cy={p[1]} r={(l.dotR ?? 10) * (0.6 + 0.4 * dk)} fill="none" stroke={col} strokeWidth={3} opacity={dk} />;
        })}
      </svg>
    );
  }
  return null;
};

export const ComposeSeg: React.FC<{sg: Compose; fps: number; ty: Typo}> = ({sg, fps, ty}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const t = sg.from + f / fps;
  return (
    <AbsoluteFill style={{background: '#070708', overflow: 'hidden'}}>
      {sg.layers.map((l, i) => <LayerL key={i} l={l} t={t} W={W} H={H} ty={ty} fps={fps} segFrom={sg.from} />)}
      {sg.credit ? <div style={{position: 'absolute', bottom: 14, right: 22, fontFamily: ty.label, fontSize: 15, color: 'rgba(255,255,255,0.42)'}}>{sg.credit}</div> : null}
    </AbsoluteFill>
  );
};

// ================================================================= 'broadcast'
/** a tracked player: keys [sourceSeconds, x, y] = FEET point in source px; visible between edit seconds from/to */
export type BTrack = {keys: [number, number, number][]; from: number; to: number; label?: string; color?: string; r?: number; win?: 'full' | 'detail' | 'both'; labelSide?: 'up' | 'down'};
/** LEGACY (EP03 V2). OFF by default since the ONE SCREEN. ONE FOCUS rule (owner 2026-12-15): whole picture + detail window of the same
 *  possession = duplicated footage. Kept only to re-render old versions; new work uses the single-view `reel` seg. */
export type Broadcast = {type: 'broadcast'; from: number; to: number; src: string; srcW: number; srcH: number; srcT: number; rate?: number; freeze?: boolean;
  /** key time = file seconds + keyOffset (e.g. the file is a cut of a longer recording whose seconds the tracks use) */ keyOffset?: number;
  /** whole broadcast picture (full width) */ fullY: number;
  /** synced detail window: keys [sourceSeconds, cx, cy, cropW] in source px; the crop aspect = window aspect */
  detail?: {y: number; h: number; keys: [number, number, number, number][]; from?: number; label?: string; link?: boolean};
  tracks?: BTrack[]; spot?: {keys: [number, number, number][]; from: number; to: number; r: number; dark?: number};
  kicker?: string; source?: string; grade?: Grade; bg?: 'charcoal' | 'black'; enter?: {mode: 'up' | 'down' | 'left' | 'right'; dur?: number; line?: string}};

export const BroadcastSeg: React.FC<{sg: Broadcast; fps: number; ty: Typo}> = ({sg, fps, ty}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const t = sg.from + f / fps;
  const rate = sg.rate ?? 1;
  const st = (sg.freeze ? sg.srcT : sg.srcT + (t - sg.from) * rate) + (sg.keyOffset ?? 0); // key seconds shown now
  const s0 = W / sg.srcW;
  const fh = sg.srcH * s0;
  const start = Math.round(sg.srcT * fps); // srcT = the file's own seconds
  const v = (style: React.CSSProperties) => {
    const el = <OffthreadVideo muted src={staticFile(sg.src)} startFrom={start} playbackRate={rate} style={{position: 'absolute', ...style, filter: filt(sg.grade)}} />;
    return sg.freeze ? <Freeze frame={0}>{el}</Freeze> : el;
  };
  const D = sg.detail;
  const dk = D ? eo(t, D.from ?? sg.from, (D.from ?? sg.from) + 0.45) : 0;
  const [cx, cy, cw] = D ? keyAt(D.keys, st) : [0, 0, 1];
  const ds = D ? W / cw : 1;
  const ch = D ? D.h / ds : 0;
  const ccx = D ? Math.max(cw / 2, Math.min(sg.srcW - cw / 2, cx)) : 0;
  const ccy = D ? Math.max(ch / 2, Math.min(sg.srcH - ch / 2, cy)) : 0;
  const mapFull = (x: number, y: number) => [x * s0, sg.fullY + y * s0];
  const mapDet = (x: number, y: number) => [W / 2 + (x - ccx) * ds, (D?.y ?? 0) + D!.h / 2 + (y - ccy) * ds];
  const ring = (tr: BTrack, i: number, mp: (x: number, y: number) => number[], scale: number, clipTop: number, clipH: number) => {
    if (t < tr.from || t >= tr.to) return null;
    const o = Math.min(eo(t, tr.from, tr.from + 0.3), interpolate(t, [tr.to - 0.25, tr.to], [1, 0], clamp));
    const [x, y] = keyAt(tr.keys, st);
    const [px, py] = mp(x, y);
    if (py < clipTop - 40 || py > clipTop + clipH + 40) return null;
    const r = (tr.r ?? 30) * scale;
    const col = tr.color ?? GOLD;
    const up = (tr.labelSide ?? 'up') === 'up';
    const lh = 118 * Math.min(1, scale / 1.4);
    return (
      <g key={i} opacity={o}>
        <ellipse cx={px} cy={py} rx={r} ry={r * 0.36} fill="none" stroke={col} strokeWidth={3.5} />
        {tr.label ? (
          <>
            <line x1={px} y1={py - (up ? r * 0.36 + 4 : -r * 0.36 - 4)} x2={px} y2={py + (up ? -lh : lh * 0.55)} stroke={col} strokeWidth={2} opacity={0.85} />
            <text x={px + 10} y={py + (up ? -lh + 6 : lh * 0.55 + 22)} fontFamily={ty.label} fontWeight={700} fontSize={26} letterSpacing={3} fill="#FFFFFF"
              style={{paintOrder: 'stroke'}} stroke="rgba(0,0,0,0.55)" strokeWidth={4}>{tr.label}</text>
          </>
        ) : null}
      </g>
    );
  };
  const spot = sg.spot && t >= sg.spot.from && t < sg.spot.to ? sg.spot : null;
  return (
    <AbsoluteFill style={{background: sg.bg === 'black' ? '#050506' : 'radial-gradient(ellipse 90% 60% at 50% 40%, #17181B 0%, #070708 100%)', overflow: 'hidden'}}>
      {/* full broadcast picture */}
      <div style={{position: 'absolute', left: 0, top: sg.fullY, width: W, height: fh, overflow: 'hidden'}}>{v({left: 0, top: 0, width: W, height: fh})}</div>
      {sg.kicker ? <div style={{position: 'absolute', left: 72, top: sg.fullY - 50, fontFamily: ty.label, fontWeight: 700, fontSize: 24, letterSpacing: 6, color: 'rgba(255,255,255,0.82)'}}>{sg.kicker}</div> : null}
      {/* detail window: same frames, crop keyed in source time */}
      {D ? (
        <>
          <div style={{position: 'absolute', left: 0, top: D.y, width: W, height: D.h, overflow: 'hidden', clipPath: inset(dk, 'down')}}>
            {v({left: W / 2 - ccx * ds, top: D.h / 2 - ccy * ds, width: sg.srcW * ds, height: sg.srcH * ds})}
            {spot ? (() => {
              const [sx, sy] = keyAt(spot.keys, st);
              const [px, py] = mapDet(sx, sy);
              const r = spot.r * ds;
              const so = Math.min(eo(t, spot.from, spot.from + 0.4), interpolate(t, [spot.to - 0.3, spot.to], [1, 0], clamp));
              return <AbsoluteFill style={{opacity: so, background: `radial-gradient(circle ${r * 2.6}px at ${px}px ${py - D.y}px, transparent 32%, rgba(0,0,0,${spot.dark ?? 0.42}) 100%)`}} />;
            })() : null}
          </div>
          <div style={{position: 'absolute', left: 0, top: D.y - 1, width: W * dk, height: 2, background: SILVER, opacity: 0.7}} />
          {D.label ? <div style={{position: 'absolute', left: 40, top: D.y + 22, fontFamily: ty.label, fontWeight: 700, fontSize: 22, letterSpacing: 6, color: '#FFFFFF', opacity: dk * 0.9, textShadow: '0 2px 8px rgba(0,0,0,0.7)'}}>{D.label}</div> : null}
          {D.link !== false ? (() => {
            const [x0, y0] = mapFull(ccx - cw / 2, ccy - ch / 2);
            const [x1, y1] = mapFull(ccx + cw / 2, ccy + ch / 2);
            return (
              <svg width={W} height={H} style={{position: 'absolute', inset: 0, opacity: 0.75 * dk}}>
                <rect x={x0} y={y0} width={x1 - x0} height={y1 - y0} fill="none" stroke={SILVER} strokeWidth={2} />
                <line x1={x0} y1={y1} x2={0} y2={D.y} stroke={SILVER} strokeWidth={1} opacity={0.45} />
                <line x1={x1} y1={y1} x2={W} y2={D.y} stroke={SILVER} strokeWidth={1} opacity={0.45} />
              </svg>
            );
          })() : null}
        </>
      ) : null}
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs><clipPath id="bcFull"><rect x={0} y={sg.fullY} width={W} height={fh} /></clipPath>{D ? <clipPath id="bcDet"><rect x={0} y={D.y} width={W} height={D.h} /></clipPath> : null}</defs>
        <g clipPath="url(#bcFull)">{(sg.tracks ?? []).filter((tr) => tr.win === 'full' || tr.win === 'both').map((tr, i) => ring({...tr, label: tr.win === 'both' ? undefined : tr.label}, i, mapFull, s0 * 1.6, sg.fullY, fh))}</g>
        {D ? <g clipPath="url(#bcDet)" opacity={dk}>{(sg.tracks ?? []).filter((tr) => (tr.win ?? 'detail') !== 'full').map((tr, i) => ring(tr, i, mapDet, ds, D.y, D.h))}</g> : null}
      </svg>
      {sg.source ? <div style={{position: 'absolute', left: 72, top: sg.fullY + fh + 10, fontFamily: ty.label, fontWeight: 500, fontSize: 16, letterSpacing: 1, color: 'rgba(255,255,255,0.45)'}}>{sg.source}</div> : null}
    </AbsoluteFill>
  );
};

// ================================================================= 'reel' (EP03 V3, ONE SCREEN ONE FOCUS)
// ONE view of the real broadcast, never two: the picture is placed by a camera keyed in EDIT time [t, cx, cy, s]
// (source px at the screen centre, s = screen px per source px; s = W/srcW shows the whole frame, uniformly scaled,
// never deformed). Tracks / spotlight are keyed in KEY seconds (file seconds + keyOffset) and follow the same
// transform. `spot.desat` greys the picture outside the spotlight (selective desaturation, same frame drawn twice and
// masked: one image on screen). Whatever the picture does not cover is a quiet charcoal field (no second broadcast).
export type Reel = {type: 'reel'; from: number; to: number; src: string; srcW: number; srcH: number; srcT: number; rate?: number; freeze?: boolean; keyOffset?: number;
  cam: [number, number, number, number][]; screenCy?: number;
  tracks?: BTrack[]; spot?: {keys: [number, number, number][]; from: number; to: number; r: number; dark?: number; desat?: number};
  kicker?: string; source?: string; grade?: Grade; enter?: {mode: 'up' | 'down' | 'left' | 'right'; dur?: number; line?: string}};

const camAt = (keys: [number, number, number, number][], t: number) => {
  if (t <= keys[0][0]) return keys[0].slice(1);
  for (let i = 1; i < keys.length; i++) {
    if (t <= keys[i][0]) {
      const a = keys[i - 1], b = keys[i];
      const u = Easing.inOut(Easing.cubic)((t - a[0]) / Math.max(1e-6, b[0] - a[0]));
      return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, a[3] + (b[3] - a[3]) * u];
    }
  }
  return keys[keys.length - 1].slice(1);
};

export const ReelSeg: React.FC<{sg: Reel; fps: number; ty: Typo}> = ({sg, fps, ty}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const t = sg.from + f / fps;
  const rate = sg.rate ?? 1;
  const st = (sg.freeze ? sg.srcT : sg.srcT + (t - sg.from) * rate) + (sg.keyOffset ?? 0);
  const [cx, cy, sc] = camAt(sg.cam, t);
  const scy = sg.screenCy ?? H / 2;
  const left = W / 2 - cx * sc, top = scy - cy * sc, pw = sg.srcW * sc, ph = sg.srcH * sc;
  const map = (x: number, y: number) => [left + x * sc, top + y * sc];
  const start = Math.round(sg.srcT * fps);
  const vid = (g?: Grade) => {
    const el = <OffthreadVideo muted src={staticFile(sg.src)} startFrom={start} playbackRate={rate} style={{position: 'absolute', left, top, width: pw, height: ph, filter: filt(g)}} />;
    return sg.freeze ? <Freeze frame={0}>{el}</Freeze> : el;
  };
  const sp = sg.spot && t >= sg.spot.from && t < sg.spot.to ? sg.spot : null;
  const so = sp ? Math.min(eo(t, sp.from, sp.from + 0.45), interpolate(t, [sp.to - 0.35, sp.to], [1, 0], clamp)) : 0;
  const [spx, spy] = sp ? map(...(keyAt(sp.keys, st) as [number, number])) : [0, 0];
  const sr = sp ? sp.r * sc : 0;
  const ring = (tr: BTrack, i: number) => {
    if (t < tr.from || t >= tr.to) return null;
    const o = Math.min(eo(t, tr.from, tr.from + 0.3), interpolate(t, [tr.to - 0.25, tr.to], [1, 0], clamp));
    const [x, y] = keyAt(tr.keys, st);
    const [px, py] = map(x, y);
    const r = (tr.r ?? 30) * sc;
    const col = tr.color ?? GOLD;
    const up = (tr.labelSide ?? 'up') === 'up';
    const lh = Math.max(70, Math.min(150, 70 * sc));
    return (
      <g key={i} opacity={o}>
        <ellipse cx={px} cy={py} rx={r} ry={r * 0.36} fill="none" stroke={col} strokeWidth={3.5} />
        {tr.label ? (
          <>
            <line x1={px} y1={py + (up ? -r * 0.36 - 4 : r * 0.36 + 4)} x2={px} y2={py + (up ? -lh : lh * 0.55)} stroke={col} strokeWidth={2} opacity={0.85} />
            <text x={px + 10} y={py + (up ? -lh + 6 : lh * 0.55 + 22)} fontFamily={ty.label} fontWeight={700} fontSize={28} letterSpacing={3} fill="#FFFFFF"
              style={{paintOrder: 'stroke'}} stroke="rgba(0,0,0,0.6)" strokeWidth={4}>{tr.label}</text>
          </>
        ) : null}
      </g>
    );
  };
  const mask = sp && sp.desat ? `radial-gradient(circle ${sr * 1.25}px at ${spx}px ${spy}px, #000 55%, transparent 100%)` : undefined;
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 90% 60% at 50% 45%, #17181B 0%, #070708 100%)', overflow: 'hidden'}}>
      {vid(sp && sp.desat ? {...(sg.grade ?? {}), mono: Math.min(1, (sg.grade?.mono ?? 0) + sp.desat * so), b: (sg.grade?.b ?? 1) * (1 - 0.25 * so)} : sg.grade)}
      {mask ? <AbsoluteFill style={{WebkitMaskImage: mask, maskImage: mask, opacity: so}}>{vid(sg.grade)}</AbsoluteFill> : null}
      {sp && !sp.desat ? <AbsoluteFill style={{opacity: so, background: `radial-gradient(circle ${sr * 2.4}px at ${spx}px ${spy}px, transparent 30%, rgba(0,0,0,${sp.dark ?? 0.4}) 100%)`}} /> : null}
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>{(sg.tracks ?? []).map(ring)}</svg>
      {sg.kicker && top > 160 ? <div style={{position: 'absolute', left: 72, top: top - 52, fontFamily: ty.label, fontWeight: 700, fontSize: 24, letterSpacing: 6, color: 'rgba(255,255,255,0.82)'}}>{sg.kicker}</div> : null}
      {sg.kicker && top <= 160 ? <div style={{position: 'absolute', left: 72, top: 150, fontFamily: ty.label, fontWeight: 700, fontSize: 24, letterSpacing: 6, color: 'rgba(255,255,255,0.85)', textShadow: '0 2px 10px rgba(0,0,0,0.8)'}}>{sg.kicker}</div> : null}
      {sg.source ? <div style={{position: 'absolute', left: 72, top: Math.min(H - 150, top + ph + 12), fontFamily: ty.label, fontWeight: 500, fontSize: 16, letterSpacing: 1, color: 'rgba(255,255,255,0.5)', textShadow: '0 1px 6px rgba(0,0,0,0.8)'}}>{sg.source}</div> : null}
    </AbsoluteFill>
  );
};

// ================================================================= 'split'
/** LEGACY Dual Action Sync (EP03 V2). FORBIDDEN for gameplay by the ONE SCREEN. ONE FOCUS rule (owner 2026-12-15); old re-renders only. */
export type SplitWin = {srcFrom: number; cy?: number; label: string; sub?: string};
export type Split = {type: 'split'; from: number; to: number; src: string; a: SplitWin; b: SplitWin; seamY?: number; seamH?: number; chip?: string;
  /** play-time clock shown in both windows (same value = same instant): play seconds at `from` and play speed */ clock?: [number, number];
  enter?: {mode: 'up' | 'down' | 'left' | 'right'; dur?: number; line?: string}};

export const SplitSeg: React.FC<{sg: Split; fps: number; ty: Typo}> = ({sg, fps, ty}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const t = sg.from + f / fps;
  const sy = sg.seamY ?? 890, sh = sg.seamH ?? 140;
  const boxes: [SplitWin, Box, Mode][] = [[sg.a, {x: 0, y: 0, w: W, h: sy}, 'down'], [sg.b, {x: 0, y: sy + sh, w: W, h: H - sy - sh}, 'up']];
  const k = eo(t, sg.from, sg.from + 0.3);
  const clock = sg.clock ? sg.clock[0] + (t - sg.from) * sg.clock[1] : null;
  return (
    <AbsoluteFill style={{background: '#060607', overflow: 'hidden'}}>
      {boxes.map(([w, b, m], i) => (
        <div key={i} style={{position: 'absolute', left: b.x, top: b.y, width: b.w, height: b.h, overflow: 'hidden', clipPath: inset(i === 0 ? 1 : k, m)}}>
          <OffthreadVideo muted src={staticFile(sg.src)} startFrom={Math.round(w.srcFrom * fps)} style={{position: 'absolute', left: 0, top: b.h / 2 - (w.cy ?? 960), width: 1080, height: 1920, filter: filt({c: 1.03})}} />
          <div style={{position: 'absolute', left: 56, top: i === 0 ? 150 : 34, fontFamily: ty.label, fontWeight: 700, fontSize: 26, letterSpacing: 6, color: '#FFFFFF', textShadow: '0 2px 10px rgba(0,0,0,0.6)'}}>
            {w.label}{w.sub ? <span style={{color: 'rgba(255,255,255,0.6)', fontWeight: 600, marginLeft: 16}}>{w.sub}</span> : null}
          </div>
          {clock !== null ? <div style={{position: 'absolute', right: 56, top: i === 0 ? 152 : 36, fontFamily: ty.label, fontWeight: 600, fontSize: 24, letterSpacing: 2, color: GOLD, fontVariantNumeric: 'tabular-nums'}}>
            {`SYNC ${clock.toFixed(2)} s`}</div> : null}
        </div>
      ))}
      <div style={{position: 'absolute', top: sy, left: 0, width: W, height: sh, background: '#060607'}} />
      <div style={{position: 'absolute', top: sy + sh / 2 - 1, left: W / 2 - (W / 2) * k, width: W * k, height: 2, background: GOLD, opacity: 0.0}} />
      <div style={{position: 'absolute', top: sy, left: 0, width: W * k, height: 2, background: GOLD, opacity: 0.9}} />
      <div style={{position: 'absolute', top: sy + sh - 2, right: 0, width: W * k, height: 2, background: GOLD, opacity: 0.9}} />
      {sg.chip ? <div style={{position: 'absolute', top: sy + 8, left: 56, fontFamily: ty.label, fontWeight: 700, fontSize: 20, letterSpacing: 6, color: GOLD, opacity: k}}>{sg.chip}</div> : null}
    </AbsoluteFill>
  );
};
