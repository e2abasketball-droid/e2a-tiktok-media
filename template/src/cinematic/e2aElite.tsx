// E2A ELITE SPORTS EDITING SYSTEM v1 (2026-12-14, E2A Originals EP02 Iverson Cut V3 brief).
// Opt-in building blocks for E2ACinematic. Nothing here changes an older edit: every block is selected by props.
//   * E2A Elite Sports Typography   (TYPO systems A/B/C: local OFL fonts, public/fonts/e2a)
//   * Subtitles V4                  (white only, 3 levels, auto size 56-72 px, line mask reveal, no box / colour / karaoke)
//   * E2A Editorial Photo           ('still': STATIC by default, box/grid, mask reveal, depth typography behind the player, grade)
//   * E2A Editorial Panels          ('panels': 2-3 photos in a designed grid, each revealed by a mask)
//   * E2A Poster Hero               ('poster': asymmetric athlete poster, static cut-out, number + title layers)
//   * E2A Legacy Outro              ('legacy': minimal close: number, cut-out, the play's line drawn, white type, discreet CTA)
//   * E2A Mask Transitions          (seg.enter: wipe with a thin leading line; used where a cut needs a direction)
// Rule (owner 14 Dec): NO automatic photo zoom. A still moves only when `push` is given, and the edit must say why.
import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {loadFont} from '@remotion/fonts';

const F = (f: string) => staticFile(`fonts/e2a/${f}`);
loadFont({family: 'Barlow Condensed', url: F('BarlowCondensed-600.woff2'), weight: '600'});
loadFont({family: 'Barlow Condensed', url: F('BarlowCondensed-700.woff2'), weight: '700'});
loadFont({family: 'Barlow Condensed', url: F('BarlowCondensed-800.woff2'), weight: '800'});
loadFont({family: 'Barlow Semi Condensed', url: F('BarlowSemiCondensed-500.woff2'), weight: '500'});
loadFont({family: 'Barlow Semi Condensed', url: F('BarlowSemiCondensed-600.woff2'), weight: '600'});
loadFont({family: 'Barlow Semi Condensed', url: F('BarlowSemiCondensed-700.woff2'), weight: '700'});
loadFont({family: 'Inter Tight', url: F('InterTight-var.woff2'), weight: '100 900'});
loadFont({family: 'Archivo', url: F('Archivo-var.woff2'), weight: '100 900'});
loadFont({family: 'Archivo Black', url: F('ArchivoBlack-400.woff2'), weight: '400'});

export type Typo = {display: string; displayW: number; displayTrack: number; sub: string; subW: number; subTrack: number; label: string; labelW: number; labelTrack: number};
export const TYPO: Record<'A' | 'B' | 'C', Typo> = {
  // A PREMIUM SPORTS BROADCAST: one condensed family, strong
  A: {display: '"Barlow Condensed", Impact, sans-serif', displayW: 800, displayTrack: 0.5, sub: '"Barlow Condensed", Arial, sans-serif', subW: 700, subTrack: 0.4,
      label: '"Barlow Condensed", Arial, sans-serif', labelW: 700, labelTrack: 3},
  // B MODERN SPORTS DOCUMENTARY: condensed display + semi-condensed text (one superfamily, two widths)
  B: {display: '"Barlow Condensed", Impact, sans-serif', displayW: 800, displayTrack: 0.5, sub: '"Barlow Semi Condensed", Arial, sans-serif', subW: 600, subTrack: 0.2,
      label: '"Barlow Semi Condensed", Arial, sans-serif', labelW: 700, labelTrack: 3},
  // C CONTEMPORARY EDITORIAL: grotesque text + heavy display
  C: {display: '"Archivo Black", Impact, sans-serif', displayW: 400, displayTrack: -0.5, sub: '"Inter Tight", Arial, sans-serif', subW: 600, subTrack: -0.2,
      label: '"Inter Tight", Arial, sans-serif', labelW: 700, labelTrack: 2},
};

const clamp = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
const eo = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
const eio = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});

// ---------------------------------------------------------------- subtitles V4
export type SubV4 = {from: number; to: number; text: string; level?: 1 | 2; anim?: 'mask' | 'cut'; /** 2026-12-20 Last Man V002 (opt-in): firmer soft shadow for light wood floors, still no box */ contrast?: boolean};
export const SubsV4: React.FC<{subs: SubV4[]; t: number; y: number; ty: Typo; size?: number}> = ({subs, t, y, ty, size}) => {
  const s = subs.find((x) => t >= x.from && t < x.to);
  if (!s) return null;
  const lines = s.text.split('\n');
  const longest = Math.max(...lines.map((l) => l.length));
  // size by phrase length (1080 wide, 80 px margins); never below 56
  const base = size ?? (longest <= 18 ? 70 : longest <= 26 ? 66 : longest <= 32 ? 62 : 58);
  const fs = s.level === 2 ? base + 8 : base;
  const out = interpolate(t, [s.to - 0.08, s.to], [1, 0], clamp);
  return (
    <div style={{position: 'absolute', top: y, left: 80, right: 80, textAlign: 'center', opacity: out}}>
      {lines.map((l, i) => {
        const k = s.anim === 'cut' ? 1 : eo(t, s.from + i * 0.05, s.from + i * 0.05 + 0.2);
        return (
          <div key={i} style={{overflow: 'hidden', paddingBottom: 6}}>
            <div style={{fontFamily: ty.sub, fontWeight: s.level === 2 ? Math.min(800, ty.subW + 100) : ty.subW, fontSize: fs, lineHeight: 1.08, letterSpacing: ty.subTrack,
              color: '#FFFFFF', transform: `translateY(${(1 - k) * 70}%)`, textShadow: s.contrast ? '0 2px 4px rgba(0,0,0,0.7), 0 0 18px rgba(0,0,0,0.55), 0 0 2px rgba(0,0,0,0.6)' : '0 2px 16px rgba(0,0,0,0.5), 0 1px 3px rgba(0,0,0,0.35)'}}>{l}</div>
          </div>
        );
      })}
    </div>
  );
};

// ---------------------------------------------------------------- shared helpers
type Box = {x: number; y: number; w: number; h: number};
type Grade = {b?: number; c?: number; s?: number; mono?: number; warm?: number};
const filt = (g?: Grade, extraB = 1) => `brightness(${(g?.b ?? 1) * extraB}) contrast(${g?.c ?? 1.04}) saturate(${g?.s ?? 1}) grayscale(${g?.mono ?? 0})${g?.warm ? ` sepia(${g.warm})` : ''}`;
type Reveal = {at: number; dur?: number; mode?: 'up' | 'down' | 'left' | 'right'};
/** clip-path inset for a mask reveal (k 0 -> 1) */
const insetOf = (k: number, mode: Reveal['mode'] = 'up') => {
  const r = (1 - k) * 100;
  return mode === 'up' ? `inset(${r}% 0 0 0)` : mode === 'down' ? `inset(0 0 ${r}% 0)` : mode === 'left' ? `inset(0 0 0 ${r}%)` : `inset(0 ${r}% 0 0)`;
};

/** source-fit inside a box: centre (cx, cy) in source px, zoom 1 = cover the box. Static unless `push` animates it. */
const fit = (box: Box, srcW: number, srcH: number, cx: number, cy: number, z: number) => {
  const s = Math.max(box.w / srcW, box.h / srcH) * z;
  const hw = box.w / 2 / s, hh = box.h / 2 / s;
  const x = Math.max(hw, Math.min(srcW - hw, cx)), y = Math.max(hh, Math.min(srcH - hh, cy));
  return {s, left: box.w / 2 - x * s, top: box.h / 2 - y * s};
};

// ---------------------------------------------------------------- E2A Editorial Photo ('still')
export type Still = {type: 'still'; from: number; to: number; src: string; srcW: number; srcH: number; box?: Box; cx?: number; cy?: number; zoom?: number;
  /** MOTIVATED move only (explicit, one per film ideally): zoom z0 -> z1 and centre between [a, b] edit seconds */
  push?: {a: number; b: number; z0: number; z1: number; cx1?: number; cy1?: number; why: string};
  reveal?: Reveal; bg?: string; grade?: Grade; vignette?: number; /** bottom shade for white-subtitle contrast (grade, not a box) */ shade?: number;
  isolate?: {cutout: string; x: number; y: number; w: number; h: number; at: number; dim?: number};
  /** depth typography: drawn between the photo and the isolated player (needs `isolate`), or over the photo */
  depth?: {text: string; at: number; x: number; y: number; size: number; color?: string; align?: 'left' | 'center'; stroke?: boolean};
  credit?: string; enter?: Enter};

export const StillSeg: React.FC<{sg: Still; fps: number; ty: Typo}> = ({sg, fps, ty}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const t = sg.from + f / fps;
  const box = sg.box ?? {x: 0, y: 0, w: W, h: H};
  let z = sg.zoom ?? 1, cx = sg.cx ?? sg.srcW / 2, cy = sg.cy ?? sg.srcH / 2;
  if (sg.push) {
    const k = eio(t, sg.push.a, sg.push.b);
    z = sg.push.z0 + (sg.push.z1 - sg.push.z0) * k;
    cx = cx + ((sg.push.cx1 ?? cx) - cx) * k;
    cy = cy + ((sg.push.cy1 ?? cy) - cy) * k;
  }
  const m = fit(box, sg.srcW, sg.srcH, cx, cy, z);
  const rk = sg.reveal ? eo(t, sg.reveal.at, sg.reveal.at + (sg.reveal.dur ?? 0.5)) : 1;
  const iso = sg.isolate;
  const ik = iso ? eo(t, iso.at, iso.at + 0.5) : 0;
  const d = sg.depth;
  const dk = d ? eo(t, d.at, d.at + 0.45) : 0;
  const depthEl = d ? (
    <div style={{position: 'absolute', left: d.align === 'center' ? 0 : d.x, width: d.align === 'center' ? W : undefined, top: d.y, textAlign: d.align ?? 'left', overflow: 'hidden', height: d.size * 1.02}}>
      <div style={{fontFamily: ty.display, fontWeight: ty.displayW, fontSize: d.size, lineHeight: 1, letterSpacing: ty.displayTrack, whiteSpace: 'nowrap',
        color: d.stroke ? 'transparent' : d.color ?? '#FFFFFF', WebkitTextStroke: d.stroke ? `3px ${d.color ?? '#FFFFFF'}` : undefined, transform: `translateY(${(1 - dk) * 100}%)`}}>{d.text}</div>
    </div>
  ) : null;
  return (
    <AbsoluteFill style={{background: sg.bg ?? '#060607', overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: box.x, top: box.y, width: box.w, height: box.h, overflow: 'hidden', clipPath: insetOf(rk, sg.reveal?.mode)}}>
        <Img src={staticFile(sg.src)} style={{position: 'absolute', left: m.left, top: m.top, width: sg.srcW * m.s, height: sg.srcH * m.s, filter: filt(sg.grade, 1 - ik * (iso?.dim ?? 0.55))}} />
        {sg.shade ? <AbsoluteFill style={{background: `linear-gradient(180deg, transparent 55%, rgba(0,0,0,${sg.shade}) 88%)`}} /> : null}
        {sg.vignette ? <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 45%, transparent 50%, rgba(0,0,0,${sg.vignette}) 100%)`}} /> : null}
        {iso ? (
          <>
            {/* depth typography sits BETWEEN the background and the player */}
            <div style={{position: 'absolute', left: -box.x, top: -box.y, width: W, height: H}}>{depthEl}</div>
            <Img src={staticFile(iso.cutout)} style={{position: 'absolute', left: m.left + iso.x * m.s, top: m.top + iso.y * m.s, width: iso.w * m.s, height: iso.h * m.s, filter: filt(sg.grade), opacity: d ? 1 : ik}} />
          </>
        ) : null}
      </div>
      {!iso ? depthEl : null}
      {sg.credit ? <div style={{position: 'absolute', bottom: 14, right: 22, fontFamily: ty.label, fontSize: 15, color: 'rgba(255,255,255,0.45)'}}>{sg.credit}</div> : null}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- E2A Editorial Panels ('panels')
export type Panel = {src: string; srcW: number; srcH: number; box: Box; cx?: number; cy?: number; zoom?: number; at: number; mode?: Reveal['mode']; grade?: Grade};
export type Panels = {type: 'panels'; from: number; to: number; panels: Panel[]; bg?: string; enter?: Enter};
export const PanelsSeg: React.FC<{sg: Panels; fps: number}> = ({sg, fps}) => {
  const f = useCurrentFrame();
  const t = sg.from + f / fps;
  return (
    <AbsoluteFill style={{background: sg.bg ?? '#060607'}}>
      {sg.panels.map((p, i) => {
        const m = fit(p.box, p.srcW, p.srcH, p.cx ?? p.srcW / 2, p.cy ?? p.srcH / 2, p.zoom ?? 1);
        const k = eo(t, p.at, p.at + 0.45);
        return (
          <div key={i} style={{position: 'absolute', left: p.box.x, top: p.box.y, width: p.box.w, height: p.box.h, overflow: 'hidden', clipPath: insetOf(k, p.mode)}}>
            <Img src={staticFile(p.src)} style={{position: 'absolute', left: m.left, top: m.top, width: p.srcW * m.s, height: p.srcH * m.s, filter: filt(p.grade)}} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- E2A Poster Hero ('poster')
export type Poster = {type: 'poster'; from: number; to: number; cutout: string; cutAspect: number; cutH: number; cutCX: number; cutY: number; num: string;
  at: {num: number; cut: number; title?: number; name?: number}; title?: string[]; name?: string; light?: string; enter?: Enter};
export const PosterSeg: React.FC<{sg: Poster; fps: number; ty: Typo; accent: string}> = ({sg, fps, ty, accent}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const t = sg.from + f / fps;
  const nk = eo(t, sg.at.num, sg.at.num + 0.6), ck = eo(t, sg.at.cut, sg.at.cut + 0.6);
  const tk = (i: number) => (sg.at.title !== undefined ? eo(t, sg.at.title + i * 0.1, sg.at.title + i * 0.1 + 0.4) : 0);
  const nmk = sg.at.name !== undefined ? eo(t, sg.at.name, sg.at.name + 0.4) : 0;
  const cutW = sg.cutH * sg.cutAspect;
  return (
    <AbsoluteFill style={{background: '#070608', overflow: 'hidden'}}>
      {/* selective light behind the athlete (no texture, no lines) */}
      <AbsoluteFill style={{background: `radial-gradient(ellipse 60% 42% at ${(sg.cutCX / W) * 100}% 46%, ${sg.light ?? 'rgba(227,24,55,0.30)'} 0%, transparent 70%)`, opacity: nk}} />
      {/* depth number: behind the player, revealed by a mask */}
      <div style={{position: 'absolute', left: 30, top: 170, fontFamily: ty.display, fontWeight: ty.displayW, fontSize: 1180, lineHeight: 0.86, color: 'transparent',
        WebkitTextStroke: `3px ${accent}`, opacity: 0.55, clipPath: insetOf(nk, 'up')}}>{sg.num}</div>
      <div style={{position: 'absolute', left: sg.cutCX - cutW / 2, top: sg.cutY, width: cutW, height: sg.cutH, clipPath: insetOf(ck, 'up')}}>
        <Img src={staticFile(sg.cutout)} style={{width: '100%', height: '100%', filter: 'drop-shadow(0 30px 50px rgba(0,0,0,0.6)) contrast(1.04)'}} />
      </div>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, transparent 58%, rgba(7,6,8,0.92) 86%)'}} />
      {sg.title ? (
        <div style={{position: 'absolute', left: 80, top: 990}}>
          {sg.title.map((l, i) => (
            <div key={i} style={{overflow: 'hidden', height: 150}}>
              <div style={{fontFamily: ty.display, fontWeight: ty.displayW, fontSize: 150, lineHeight: 1, letterSpacing: ty.displayTrack, color: i === sg.title!.length - 1 ? accent : '#FFFFFF',
                transform: `translateY(${(1 - tk(i)) * 100}%)`}}>{l}</div>
            </div>
          ))}
        </div>
      ) : null}
      {sg.name ? <div style={{position: 'absolute', left: 84, top: 942, fontFamily: ty.label, fontWeight: ty.labelW, fontSize: 30, letterSpacing: 8, color: 'rgba(255,255,255,0.86)', opacity: nmk}}>{sg.name}</div> : null}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- E2A Legacy Outro ('legacy')
export type Legacy = {type: 'legacy'; from: number; to: number; /** EP03 (opt-in): may be '' = no athlete cut-out (type-only close) */ cutout: string; cutAspect: number; cutH: number; cutCX: number; cutY: number; num: string;
  path: [number, number][]; dots?: [number, number][]; at: {cut: number; path: [number, number]; lines: number; cta?: number}; lines: string[]; cta?: string; brand?: string; credit?: string; enter?: Enter};
export const LegacySeg: React.FC<{sg: Legacy; fps: number; ty: Typo; accent: string}> = ({sg, fps, ty, accent}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const t = sg.from + f / fps;
  const ck = eo(t, sg.at.cut, sg.at.cut + 0.7);
  const pk = eio(t, sg.at.path[0], sg.at.path[1]);
  const lk = (i: number) => eo(t, sg.at.lines + i * 0.5, sg.at.lines + i * 0.5 + 0.4);
  const ctk = sg.at.cta !== undefined ? eo(t, sg.at.cta, sg.at.cta + 0.5) : 0;
  let L = 0;
  for (let i = 1; i < sg.path.length; i++) L += Math.hypot(sg.path[i][0] - sg.path[i - 1][0], sg.path[i][1] - sg.path[i - 1][1]);
  const d = sg.path.map((p, i) => `${i ? 'L' : 'M'}${p[0]},${p[1]}`).join(' ');
  const cutW = sg.cutH * sg.cutAspect;
  return (
    <AbsoluteFill style={{background: '#050506', overflow: 'hidden'}}>
      <div style={{position: 'absolute', right: -40, top: 120, fontFamily: ty.display, fontWeight: ty.displayW, fontSize: 900, lineHeight: 0.86, color: 'rgba(255,255,255,0.05)'}}>{sg.num}</div>
      {sg.cutout ? (
        <div style={{position: 'absolute', left: sg.cutCX - cutW / 2, top: sg.cutY, width: cutW, height: sg.cutH, opacity: ck, filter: 'grayscale(0.35) contrast(1.05) brightness(0.92)'}}>
          <Img src={staticFile(sg.cutout)} style={{width: '100%', height: '100%'}} />
        </div>
      ) : null}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, transparent 45%, rgba(5,5,6,0.95) 80%)'}} />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        {(sg.dots ?? []).map((p, i) => <circle key={i} cx={p[0]} cy={p[1]} r={16} fill="none" stroke="rgba(255,255,255,0.7)" strokeWidth={3} opacity={pk > 0.02 ? 1 : 0} />)}
        <path d={d} fill="none" stroke={accent} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={L} strokeDashoffset={L * (1 - pk)} />
      </svg>
      <div style={{position: 'absolute', left: 80, top: 1180}}>
        {sg.lines.map((l, i) => (
          <div key={i} style={{overflow: 'hidden', height: 140}}>
            <div style={{fontFamily: ty.display, fontWeight: ty.displayW, fontSize: 140, lineHeight: 1, letterSpacing: ty.displayTrack, color: '#FFFFFF', transform: `translateY(${(1 - lk(i)) * 100}%)`}}>{l}</div>
          </div>
        ))}
      </div>
      {sg.cta ? (
        <div style={{position: 'absolute', left: 84, top: 1500, opacity: ctk, display: 'flex', alignItems: 'center', gap: 22}}>
          {sg.brand ? <Img src={staticFile(sg.brand)} style={{height: 64}} /> : null}
          <div style={{fontFamily: ty.label, fontWeight: ty.labelW, fontSize: 28, letterSpacing: ty.labelTrack + 1, color: 'rgba(255,255,255,0.88)'}}>{sg.cta}</div>
        </div>
      ) : null}
      {sg.credit ? <div style={{position: 'absolute', bottom: 18, left: 84, fontFamily: ty.label, fontSize: 15, color: 'rgba(255,255,255,0.4)'}}>{sg.credit}</div> : null}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- E2A Mask Transition (seg.enter)
export type Enter = {mode: 'up' | 'down' | 'left' | 'right'; dur?: number; line?: string};
export const EnterWrap: React.FC<{enter?: Enter; t: number; from: number; children: React.ReactNode}> = ({enter, t, from, children}) => {
  const {width: W, height: H} = useVideoConfig();
  if (!enter) return <>{children}</>;
  const dur = enter.dur ?? 0.45;
  const k = eio(t, from, from + dur);
  if (k >= 1) return <>{children}</>;
  const e = enter.mode;
  // leading-edge line position
  const lx = e === 'left' ? W * (1 - k) : e === 'right' ? W * k : null;
  const ly = e === 'up' ? H * (1 - k) : e === 'down' ? H * k : null;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{clipPath: insetOf(k, e)}}>{children}</AbsoluteFill>
      {enter.line ? (lx !== null ? <div style={{position: 'absolute', left: lx - 2, top: 0, width: 4, height: H, background: enter.line}} /> : <div style={{position: 'absolute', top: (ly ?? 0) - 2, left: 0, height: 4, width: W, background: enter.line}} />) : null}
    </AbsoluteFill>
  );
};
