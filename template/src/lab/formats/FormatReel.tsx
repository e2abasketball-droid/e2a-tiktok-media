// E2A Innovation Lab S2 (formatsA, 2026-12-21): FormatReel = one generic, data-driven 9:16 renderer for the new content formats
// (BASKETBALL IQ "What would you do?", WRONG vs RIGHT, ONE PLAY THREE OUTCOMES). Props are produced by
// tools/lab/formats/build_format.py; this file only draws them. Silent: on-screen English text only.
//  - plate: the 2D overhead board (../Board.tsx) driven by the CANONICAL sampler (src/tactical/play.ts), one fixed framing for the
//    whole episode (view.ymax computed over every play shown) -> case A and case B are seen from exactly the same place.
//  - tactical overlays (ring / lane / tape / arrow) live in court metres and follow the players frame by frame; <= 2 at once
//    (checked by the builder); red only on the defender at fault.
//  - MG2 reuse: CorrectWrong (sequential wrong -> freeze -> rewind -> right, no split screen), SportsLowerThird (coverage label).
//  - titles: Anton (editorial, key moments only); captions: E2A minimal white subtitles (Inter 600, white, soft shadow, no box).
//  - formatskin (2026-12-21): optional `skin` prop = WHITE-LABEL (club palette + bundled fonts + club mark / name lower third /
//    disclaimer), written by tools/lab/studio/whitelabel_format.py. ABSENT skin = the E2A look, pixel-identical to the pre-skin
//    renderer (md5-proven on 19 stills, see tools/lab/formats/e2a_identity.json). Replaces the studio5 fork ClubFormatReel.tsx.
//    Every colour / font goes through one resolved `Look`: E2A_LOOK (the only place that reads MG / E2A, between the
//    <e2a-look> markers, checked by tools/tests/test_lab_studio5.py) or lookOf(skin) (only skin values).
import React, {createContext, useContext} from 'react';
import {AbsoluteFill, Freeze, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '../../theme';
import {Board} from '../Board';
import {E2A} from '../brandkit';
import type {BrandConfig} from '../brandkit';
import {loadBrandFonts} from '../brandv2/fonts';
import {sample} from '../../tactical/play.ts';
import type {Play} from '../../tactical/play.ts';
import {MG, SHADOW} from '../mg/core';
import {CorrectWrong, compareTimeline} from '../mg2/compare';
import {SportsLowerThird} from '../mg2/broadcast';

type Win = {start: number; end: number};
export type PlateSpec = Win & {play: string; t0: number; t1: number; dim?: number; focus?: string[]};
export type OverlaySpec = Win & {k: 'ring' | 'lane' | 'tape' | 'arrow'; who?: string; tone?: 'gold' | 'white' | 'red'; label?: string;
  from?: string; to?: string | [number, number]; status?: 'open' | 'closed'; by?: string | null; a?: string; b?: string;
  /** label offset in board px, chosen by tools/lab/formats/reel_layout.py place_labels (pill clears players, pills and text) */
  lp?: [number, number]};
/** written by reel_layout.layout_of (Python = single source of truth); layoutOf() below is the fallback for old props */
export type LayoutSpec = {scale: number; h: number; ymax: number; left: number; top: number; bottom: number; cardsTop: number; captionTop: number};
export type TitleSpec = Win & {text: string; kicker?: string; role?: string};
export type CaptionSpec = Win & {text: string};
export type CardsSpec = Win & {items: {key: string; label: string}[]; highlight: (Win & {index: number; tag: string; tone: 'bad' | 'best'})[]};
export type Clip = {plates: PlateSpec[]; overlays: OverlaySpec[]};
export type FormatReelProps = {
  format: string; id: string; fps: number; duration: number; view: {ymax: number}; plays: Record<string, Play>;
  plates: PlateSpec[]; overlays: OverlaySpec[]; titles: TitleSpec[]; captions: CaptionSpec[]; cards: CardsSpec[];
  countdown: {start: number; n: number}[]; fx: (Win & {k: 'rewind'})[]; lowerThirds: (Win & {kicker?: string; title: string})[];
  compare: null | (Win & {wrong: Clip; right: Clip; switchAt: number; hold: number; rewind: number; why: string; wrongLabel: string; rightLabel: string});
  meta?: Record<string, unknown>; layout?: LayoutSpec;
  /** text-free twin (cover / QC frames): no titles, captions, cards, countdown, lower thirds, labels, logo, compare chips */
  clean?: boolean;
  /** OPTIONAL white-label skin (tools/lab/studio/whitelabel_format.py). Absent = E2A look, pixel-identical. */
  skin?: FormatSkin | null;
  /** @deprecated pre-formatskin club props (studio5 ClubFormatReel) kept the club block at top level: read as skin.club */
  club?: ClubBlock;
};

/** club palette + bundled fonts (all values from the club identity; never E2A colours) */
export type FormatSkin = {
  bg: string; bgDeep: string; displayK: number; panel: string; panelHex?: string; accent: string; accentDeep: string; onAccent: string; ink: string;
  muted: string; onWhite: string; error: string; display: string; displayW: number; body: string; bodyW: number; upper: boolean;
  board: Pick<BrandConfig, 'primary' | 'secondary' | 'ink' | 'defence' | 'error' | 'body'>;
  /** club mark (crest = logo mark, generated FICTIONAL crest), name lower third and the disclaimer drawn on every frame */
  club?: ClubBlock;
};
export type ClubBlock = {
  client_id: string; name: string; short: string; crest: string | null; disclaimer: string;
  lowerThird: {kicker: string; title: string; start: number; end: number} | null;
};

export const W = 1080;
export const BOARD_TOP = 400;
const PXM = 72;                                   // px per metre at scale 1 (Board size 1080 / 15 m)
const inWin = (w: Win, t: number) => t >= w.start && t < w.end;
const fade = (w: Win, t: number, k = 0.2) => Math.max(0, Math.min(1, (t - w.start) / k, (w.end - t) / k));

/** layout per format: IQ shrinks the board so the 3 option cards and the caption fit above the reel UI (y < 1500) */
export const layoutOf = (p: Pick<FormatReelProps, 'format' | 'view' | 'cards'> & {layout?: LayoutSpec}) => {
  if (p.layout) return p.layout;
  const scale = p.cards.length ? 0.84 : 0.9;   // never edge-to-edge: players near the sidelines stay clear of the reel UI
  const h = p.view.ymax * PXM * scale;
  const left = (W - W * scale) / 2;
  const bottom = BOARD_TOP + h;
  const cardsTop = bottom + 22;
  const captionTop = p.cards.length ? cardsTop + 3 * 78 + 2 * 10 + 16 : bottom + 40;
  return {scale, h, ymax: p.view.ymax, left, top: BOARD_TOP, bottom, cardsTop, captionTop};
};

const activePlate = (plates: PlateSpec[], t: number) => plates.find((p) => inWin(p, t)) ?? (t >= (plates[plates.length - 1]?.end ?? 0) ? plates[plates.length - 1] : plates[0]);
export const plateTime = (p: PlateSpec, t: number) => {
  const k = Math.max(0, Math.min(1, (t - p.start) / Math.max(1e-6, p.end - p.start)));
  return p.t0 + (p.t1 - p.t0) * k;
};

// ------------------------------------------------------------------------------------------------ look (E2A default | club skin)
/** every colour / font a FormatReel surface uses. `skinned` switches the few structural differences (compare, lower third,
 *  title fit, top-left mark, disclaimer); everything else is the same JSX with different values. */
type Look = {
  skinned: boolean; bgDeep: string; accent: string; accentDeep: string; onAccent: string; onWhite: string; error: string;
  panel: string; dial: string; ink: string; muted: string; display: string; displayW?: number; displayK: number; body: string; bodyW?: number;
  pillFont: string; countFont: string; upper: boolean; brand: BrandConfig; club: ClubBlock | null;
};
// <e2a-look> the ONLY block that reads the E2A palette / brand (MG, E2A, the navy panel literals, the E2A logo)
const E2A_LOOK: Look = {
  skinned: false, bgDeep: MG.navyDeep, accent: MG.gold, accentDeep: MG.goldDeep, onAccent: MG.navy, onWhite: MG.navy, error: MG.red,
  panel: 'rgba(11,28,61,0.92)', dial: 'rgba(11,28,61,0.9)', ink: MG.white, muted: MG.muted, display: MG.display, displayK: 0.47, body: MG.body,
  pillFont: 'Inter, Arial, sans-serif', countFont: 'Anton, Impact, sans-serif', upper: false, brand: E2A, club: null,
};
const E2ALogo: React.FC = () => (
  <Img src={staticFile('brand/e2a-logo-2026.png')} style={{position: 'absolute', left: 60, top: 118, height: 84, opacity: 0.92}} />
);
// </e2a-look>

/** skin -> Look (only skin values; the board brand is built from skin.board) */
export const lookOf = (skin: FormatSkin, legacyClub?: ClubBlock): Look => ({
  skinned: true, bgDeep: skin.bgDeep, accent: skin.accent, accentDeep: skin.accentDeep, onAccent: skin.onAccent, onWhite: skin.onWhite, error: skin.error,
  panel: skin.panel, dial: skin.panel, ink: skin.ink, muted: skin.muted, display: skin.display, displayW: skin.displayW, displayK: skin.displayK,
  body: skin.body, bodyW: skin.bodyW, pillFont: skin.body, countFont: skin.display, upper: skin.upper,
  brand: {client_id: 'club', is_demo: true, name: '', short: '', display: skin.display, language: 'en', producer_credit: false, ...skin.board} as BrandConfig,
  club: skin.club ?? legacyClub ?? null,
});
const LookCtx = createContext<Look>(E2A_LOOK);
const useLook = () => useContext(LookCtx);
type Tone = 'gold' | 'white' | 'red';
const toneCol = (S: Look, tone: Tone) => (tone === 'gold' ? S.accent : tone === 'red' ? S.error : '#FFFFFF');
const toneInk = (S: Look, tone: Tone) => (tone === 'gold' ? S.onAccent : tone === 'red' ? '#FFFFFF' : S.onWhite);
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const ease = (x: number) => 1 - (1 - clamp01(x)) ** 3;
const prog = (t: number, a: number, b: number) => ease((t - a) / Math.max(1e-6, b - a));

// ------------------------------------------------------------------------------------------------ overlays (court space)
// geometry mirrored by tools/lab/formats/reel_layout.py pill_rect (keep in sync)
const Pill: React.FC<{x: number; y: number; text: string; tone: Tone; size?: number; lp?: [number, number]; hb?: number}> = ({x, y: y0, text, tone, size = 34, lp, hb = 1e9}) => {
  const S = useLook();
  const w = text.length * size * 0.66 + 28;
  const cx = Math.max(w / 2 + 6, Math.min(W - w / 2 - 6, x + (lp?.[0] ?? 0)));
  const y = Math.max(0.95 * size + 6, Math.min(hb - 0.4 * size - 6, y0 + (lp?.[1] ?? 0)));
  return (
    <g>
      <rect x={cx - w / 2} y={y - size * 0.95} width={w} height={size * 1.35} rx={8} fill={toneCol(S, tone)} stroke={S.bgDeep} strokeOpacity={0.5} strokeWidth={3} />
      <text x={cx} y={y} textAnchor="middle" fontFamily={S.pillFont} fontWeight={900} fontSize={size} letterSpacing={2} fill={toneInk(S, tone)}>{text}</text>
    </g>
  );
};

const Overlay: React.FC<{o: OverlaySpec; t: number; f: ReturnType<typeof sample>; px: (x: number, y: number) => [number, number]; s: number; hb: number; clean: boolean}> = ({o, t, f, px, s, hb, clean}) => {
  const S = useLook();
  const LP = {lp: o.lp, hb};
  const P = (id?: string | null) => (id && f.players[id] ? px(f.players[id].pos[0], f.players[id].pos[1]) : null);
  const op = fade(o, t);
  const tone = (o.tone ?? 'gold') as Tone;
  const col = toneCol(S, tone);
  if (o.k === 'ring') {
    const p = P(o.who);
    if (!p) return null;
    const pulse = 1 + 0.06 * Math.sin((t - o.start) * 7);
    return (
      <g opacity={op}>
        <circle cx={p[0]} cy={p[1]} r={0.78 * s * pulse} fill="none" stroke={S.bgDeep} strokeOpacity={0.55} strokeWidth={14} />
        <circle cx={p[0]} cy={p[1]} r={0.78 * s * pulse} fill={col} fillOpacity={0.16} stroke={col} strokeWidth={8} />
        {o.label && !clean ? <Pill x={p[0]} y={p[1] - 1.05 * s} text={o.label} tone={tone} {...LP} /> : null}
      </g>
    );
  }
  if (o.k === 'lane') {
    const a = P(o.from), b = typeof o.to === 'string' ? P(o.to) : null;
    if (!a || !b) return null;
    const open = o.status === 'open';
    const c = open ? S.accent : '#FFFFFF';
    const ang = Math.atan2(b[1] - a[1], b[0] - a[0]);
    const k = Math.min(1, (t - o.start) / 0.45);
    const e: [number, number] = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
    const hw = 0.55 * s, nx = -Math.sin(ang) * hw, ny = Math.cos(ang) * hw;
    const poly = `${a[0] + nx},${a[1] + ny} ${e[0] + nx},${e[1] + ny} ${e[0] - nx},${e[1] - ny} ${a[0] - nx},${a[1] - ny}`;
    const bl = P(o.by);
    const mid: [number, number] = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    return (
      <g opacity={op}>
        <polygon points={poly} fill={c} fillOpacity={0.22} stroke={c} strokeWidth={5} strokeDasharray="18 12" />
        <line x1={a[0]} y1={a[1]} x2={e[0]} y2={e[1]} stroke={c} strokeWidth={7} strokeLinecap="round" />
        {k >= 1 ? <polygon points={`${b[0]},${b[1]} ${b[0] - 30 * Math.cos(ang - 0.45)},${b[1] - 30 * Math.sin(ang - 0.45)} ${b[0] - 30 * Math.cos(ang + 0.45)},${b[1] - 30 * Math.sin(ang + 0.45)}`} fill={c} /> : null}
        {!open && bl && k >= 1 ? (
          <g transform={`translate(${bl[0]} ${bl[1]})`}>
            <circle r={0.62 * s} fill="none" stroke="#FFFFFF" strokeWidth={6} />
            <path d="M-16,-16 L16,16 M16,-16 L-16,16" stroke="#FFFFFF" strokeWidth={8} strokeLinecap="round" transform={`translate(0 ${-1.15 * s})`} />
          </g>
        ) : null}
        {k >= 1 && !clean ? <Pill x={mid[0]} y={mid[1] - 0.7 * s} text={open ? 'LANE OPEN' : 'LANE CLOSED'} tone={open ? 'gold' : 'white'} size={30} {...LP} /> : null}
      </g>
    );
  }
  if (o.k === 'tape') {
    const a = P(o.a), b = P(o.b);
    if (!a || !b) return null;
    const m = Math.hypot(b[0] - a[0], b[1] - a[1]) / s;
    const mid: [number, number] = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    return (
      <g opacity={op}>
        <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={S.bgDeep} strokeOpacity={0.5} strokeWidth={11} />
        <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={col} strokeWidth={5} strokeDasharray="10 8" />
        {clean ? null : <Pill x={mid[0]} y={mid[1] - 0.45 * s} text={`${o.label ? o.label + ' ' : ''}${m.toFixed(1)} M`} tone={tone} size={28} {...LP} />}
      </g>
    );
  }
  if (o.k === 'arrow') {
    const a = P(o.who);
    if (!a || !Array.isArray(o.to)) return null;
    const tgt = px(o.to[0], o.to[1]);
    const L = Math.hypot(tgt[0] - a[0], tgt[1] - a[1]);
    const ang = Math.atan2(tgt[1] - a[1], tgt[0] - a[0]);
    const k = Math.min(1, (t - o.start) / 0.45);
    const len = Math.max(0, L - 1.0 * s) * k;
    const e: [number, number] = [a[0] + Math.cos(ang) * len, a[1] + Math.sin(ang) * len];
    return (
      <g opacity={op}>
        <line x1={a[0]} y1={a[1]} x2={e[0]} y2={e[1]} stroke={col} strokeWidth={10} strokeLinecap="round" />
        <polygon points={`${e[0] + 26 * Math.cos(ang)},${e[1] + 26 * Math.sin(ang)} ${e[0] - 18 * Math.cos(ang - 1.1)},${e[1] - 18 * Math.sin(ang - 1.1)} ${e[0] - 18 * Math.cos(ang + 1.1)},${e[1] - 18 * Math.sin(ang + 1.1)}`} fill={col} />
        {o.label && !clean ? <Pill x={(a[0] + e[0]) / 2 + 0.9 * s} y={(a[1] + e[1]) / 2} text={o.label} tone={tone} size={30} {...LP} /> : null}
      </g>
    );
  }
  return null;
};

/** the court plate + its tactical overlays at local time t (seconds) */
export const CourtClip: React.FC<{clip: Clip; plays: Record<string, Play>; ymax: number; scale: number; t?: number; clean?: boolean}> = ({clip, plays, ymax, scale, t: tIn, clean = false}) => {
  const S = useLook();
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = tIn ?? f / fps;
  const pl = activePlate(clip.plates, t);
  if (!pl) return null;
  const play = plays[pl.play];
  const pt = Math.max(0, Math.min(play.duration, plateTime(pl, t)));
  const ovs = clip.overlays.filter((o) => inWin(o, t));
  const h = ymax * PXM;
  return (
    <AbsoluteFill style={{background: S.bgDeep}}>
      <div style={{position: 'absolute', top: BOARD_TOP, left: (W - W * scale) / 2, width: W, height: h, overflow: 'hidden', transform: `scale(${scale})`, transformOrigin: 'top left',
        borderTop: `4px solid ${S.accentDeep}`, borderBottom: `4px solid ${S.accentDeep}`}}>
        <Board play={play} t={pt} size={W} brand={S.brand} dim={pl.dim ?? 0} dimExcept={pl.focus}
          over={({px, s, f: fr}) => <g>{ovs.map((o, i) => <Overlay key={i} o={o} t={t} f={fr} px={px} s={s} hb={h} clean={clean} />)}</g>} />
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------------------------------------ text layers
/** one-line fit (k = glyph width / size of the display font: Anton 0.47; skins: whitelabel_format.py DISPLAY_K) */
const fitSize = (text: string, width: number, max: number, k = 0.47, min = 52) => Math.max(min, Math.min(max, Math.floor(width / (k * Math.max(4, text.length)))));
/** skins: one line up to 96 px; long titles go to 2 lines at <= 58 px so kicker + title stay above the board (top 400) */
const titleSize = (text: string, width: number, k: number) => {
  const one = fitSize(text, width, 96, k, 40);
  return one >= 56 ? one : Math.max(40, Math.min(58, Math.floor((2 * width) / (1.15 * k * Math.max(4, text.length)))));
};

const Title: React.FC<{s: TitleSpec; t: number; width?: number}> = ({s, t, width = 870}) => {
  const S = useLook();
  const k = fade(s, t, 0.18);
  const size = S.skinned ? titleSize(s.text, width, S.displayK) : fitSize(s.text, width, 96);
  return (
    <div style={{position: 'absolute', top: 222, left: 60, width, opacity: k, transform: `translateY(${(1 - Math.min(1, (t - s.start) / 0.2)) * 18}px)`}}>
      {s.kicker ? <div style={{fontFamily: S.body, fontWeight: 800, fontSize: 30, letterSpacing: 5, color: S.accent, textShadow: SHADOW, marginBottom: 6}}>{s.kicker}</div> : null}
      <div style={{fontFamily: S.display, fontWeight: S.displayW, fontSize: size, lineHeight: 1.02, color: S.ink, textShadow: SHADOW, letterSpacing: 1}}>{s.text}</div>
    </div>
  );
};

/** E2A minimal white subtitle: white only, no box, soft shadow, 1-2 lines (Inter 600; skins: the club body font) */
const Caption: React.FC<{s: CaptionSpec; t: number; top: number}> = ({s, t, top}) => {
  const S = useLook();
  return (
    <div style={{position: 'absolute', top, left: 80, right: 80, textAlign: 'center', opacity: fade(s, t, 0.12), fontFamily: S.body, fontWeight: 600, fontSize: 46,
      lineHeight: 1.22, color: '#FFFFFF', textShadow: SHADOW}}>{s.text}</div>
  );
};

const Cards: React.FC<{c: CardsSpec; t: number; top: number}> = ({c, t, top}) => {
  const S = useLook();
  const hl = c.highlight.find((h) => inWin(h, t));
  return (
    <>
      {c.items.map((it, i) => {
        const k = Math.max(0, Math.min(1, (t - c.start - i * 0.25) / 0.25)) * fade(c, t, 0.2);
        const on = hl && hl.index === i;
        const off = hl && hl.index !== i;
        const best = on && hl!.tone === 'best';
        const edge = on ? (best ? S.accent : '#FFFFFF') : 'transparent';
        return (
          <div key={it.key} style={{position: 'absolute', top: top + i * 88, left: 90, width: 840, height: 78, opacity: k * (off ? 0.4 : 1), display: 'flex', alignItems: 'center',
            background: S.panel, borderRadius: 12, boxShadow: `0 0 0 5px ${edge}, 0 6px 18px rgba(0,0,0,.35)`, transform: `translateX(${(1 - k) * -40}px)`}}>
            <div style={{width: 78, height: 78, lineHeight: '78px', textAlign: 'center', background: best ? S.accent : on ? '#FFFFFF' : S.accentDeep, color: on && !best ? S.onWhite : S.onAccent,
              fontFamily: S.display, fontWeight: S.displayW, fontSize: 50, borderRadius: '12px 0 0 12px'}}>{it.key}</div>
            <div style={{flex: 1, paddingLeft: 24, fontFamily: S.display, fontWeight: S.displayW, fontSize: S.skinned ? fitSize(it.label, 560, 46, S.displayK, 30) : 46, color: S.ink, letterSpacing: 1}}>{it.label}</div>
            {on ? <div style={{paddingRight: 22, fontFamily: S.body, fontWeight: 900, fontSize: 26, letterSpacing: 2, color: best ? S.accent : '#FFFFFF'}}>
              {best ? '✓ ' : '✕ '}{hl!.tag}</div> : null}
          </div>
        );
      })}
    </>
  );
};

const Countdown: React.FC<{start: number; n: number; t: number}> = ({start, n, t}) => {
  const S = useLook();
  if (t < start || t >= start + n) return null;
  const left = n - Math.floor(t - start);
  const frac = (t - start) % 1;
  const r = 52;
  const c = 2 * Math.PI * r;
  return (
    <svg style={{position: 'absolute', left: 800, top: 236}} width={130} height={130}>
      <circle cx={65} cy={65} r={r} fill={S.dial} stroke="rgba(255,255,255,0.25)" strokeWidth={8} />
      <circle cx={65} cy={65} r={r} fill="none" stroke={S.accent} strokeWidth={8} strokeDasharray={`${c * (1 - frac)} ${c}`} transform="rotate(-90 65 65)" strokeLinecap="round" />
      <text x={65} y={88} textAnchor="middle" fontFamily={S.countFont} fontWeight={S.displayW} fontSize={64} fill={S.ink} transform={`scale(1)`}>{left}</text>
    </svg>
  );
};

const RewindFx: React.FC<{k: number; y: number}> = ({k, y}) => {
  const S = useLook();
  return (
    <>
      <AbsoluteFill style={{background: 'repeating-linear-gradient(0deg, rgba(255,255,255,0.07) 0 3px, transparent 3px 9px)', opacity: k}} />
      <div style={{position: 'absolute', top: y, left: 0, right: 0, textAlign: 'center', fontFamily: S.display, fontWeight: S.displayW, fontSize: 110, color: S.ink, textShadow: SHADOW, opacity: k, letterSpacing: 4}}>◀◀ REWIND</div>
    </>
  );
};

// ------------------------------------------------------------------------------------------------ skin-only layers
/** coverage / topic lower third in the club's look (slab in club panel colour, accent edge, accent kicker chip) */
const SkinLowerThird: React.FC<{kicker?: string; title: string; sub?: string; y: number; t: number; dur: number}> = ({kicker, title, sub, y, t, dur}) => {
  const S = useLook();
  const a = Math.min(clamp01(t / 0.05), clamp01((dur - t) / 0.3));
  const s = prog(t, 0, 0.4), tx = prog(t, 0.2, 0.55), rule = prog(t, 0.45, 0.9);
  return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{position: 'absolute', left: 60, top: y, width: 870, clipPath: `polygon(0 0, ${s * 100}% 0, calc(${s * 100}% - 40px) 100%, 0 100%)`}}>
        <div style={{background: S.panel, padding: '22px 60px 26px 34px', borderLeft: `12px solid ${S.accent}`}}>
          {kicker ? <div style={{overflow: 'hidden', height: 44}}><div style={{transform: `translateY(${(1 - tx) * 44}px)`}}>
            <span style={{fontFamily: S.body, fontWeight: 900, fontSize: 28, letterSpacing: 5, color: S.onAccent, background: S.accent, padding: '3px 12px', borderRadius: 6}}>{kicker}</span>
          </div></div> : null}
          <div style={{overflow: 'hidden', marginTop: 8}}>
            <div style={{transform: `translateY(${(1 - tx) * 110}px)`, fontFamily: S.display, fontWeight: S.displayW, fontSize: fitSize(title, 760, 76, S.displayK, 40), lineHeight: 1.1, color: S.ink, whiteSpace: 'nowrap'}}>{title}</div>
          </div>
          <div style={{height: 6, width: `${rule * 60}%`, background: S.accent, marginTop: 10, borderRadius: 3}} />
          {sub ? <div style={{fontFamily: S.body, fontWeight: S.bodyW, fontSize: 32, color: S.muted, marginTop: 10, opacity: prog(t, 0.55, 0.85)}}>{sub}</div> : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Chip: React.FC<{text: string; col: string; ink: string; mark: '✓' | '✕'; k: number}> = ({text, col, ink, mark, k}) => {
  const S = useLook();
  return (
    <div style={{position: 'absolute', top: 260, left: 60, opacity: k, transform: `translateX(${(1 - k) * -40}px)`, display: 'flex', alignItems: 'center',
      borderRadius: 12, overflow: 'hidden', boxShadow: '0 6px 18px rgba(0,0,0,.35)'}}>
      <div style={{background: col, color: ink, fontFamily: S.body, fontWeight: 900, fontSize: 46, width: 74, height: 74, lineHeight: '74px', textAlign: 'center'}}>{mark}</div>
      <div style={{background: S.panel, color: S.ink, fontFamily: S.display, fontWeight: S.displayW, fontSize: 50, padding: '0 24px', height: 74, lineHeight: '74px', letterSpacing: 1}}>{text}</div>
    </div>
  );
};

/** skins: sequential WRONG -> freeze ✕ -> rewind -> RIGHT ✓ (same timeline maths as mg2 CorrectWrong; offensive mistake = white ✕) */
const SkinCompare: React.FC<{wrong: React.ReactNode; right: React.ReactNode; switchAt: number; hold: number; rewind: number; why: string; wrongLabel: string; rightLabel: string}> = ({wrong, right, switchAt, hold, rewind, why, wrongLabel, rightLabel}) => {
  const S = useLook();
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const ph = compareTimeline(f, fps, switchAt, rewind, hold);
  const tb = switchAt + hold + rewind;
  if (ph.phase !== 'b') {
    const hk = ph.phase === 'hold' ? prog(t, switchAt, switchAt + 0.15) : ph.phase === 'rewind' ? 1 : 0;
    const rk = ph.phase === 'rewind' ? Math.min(1, (t - switchAt - hold) / 0.1) : 0;
    return (
      <AbsoluteFill>
        <AbsoluteFill style={{filter: hk ? `brightness(${1 - 0.25 * hk})` : undefined}}><Freeze frame={ph.a}>{wrong}</Freeze></AbsoluteFill>
        <Chip text={wrongLabel} col="#FFFFFF" ink={S.onWhite} mark="✕" k={prog(t, 0, 0.3) * (1 - rk)} />
        {ph.phase === 'hold' ? (
          <div style={{position: 'absolute', top: 760, left: 0, right: 0, textAlign: 'center', transform: `scale(${1.4 - 0.4 * hk}) rotate(-6deg)`, opacity: hk}}>
            <span style={{display: 'inline-block', fontFamily: S.display, fontWeight: S.displayW, fontSize: 150, color: '#FFFFFF', border: '10px solid #FFFFFF', borderRadius: 24, padding: '0 40px', textShadow: SHADOW}}>✕</span>
          </div>
        ) : null}
        <RewindFx k={rk} y={860} />
      </AbsoluteFill>
    );
  }
  const k = prog(t, tb, tb + 0.3);
  return (
    <AbsoluteFill>
      <Freeze frame={ph.b}>{right}</Freeze>
      <AbsoluteFill style={{boxShadow: `inset 0 0 0 ${10 * k}px ${S.accent}`}} />
      <Chip text={rightLabel} col={S.accent} ink={S.onAccent} mark="✓" k={k} />
      {why ? <div style={{position: 'absolute', top: 350, left: 64, right: 150, fontFamily: S.body, fontWeight: 800, fontSize: 40, color: '#FFFFFF', textShadow: SHADOW,
        opacity: prog(t, tb + 0.3, tb + 0.6)}}>{why}</div> : null}
    </AbsoluteFill>
  );
};

/** club mark top-left (logo mark): crest (generated FICTIONAL crest, never a third-party logo) + club name in the club display font */
const ClubMark: React.FC<{club: ClubBlock}> = ({club}) => {
  const S = useLook();
  return (
    <div style={{position: 'absolute', left: 60, top: 112, height: 92, display: 'flex', alignItems: 'center', gap: 18}}>
      {club.crest ? <Img src={staticFile(club.crest)} style={{height: 92, width: 92, objectFit: 'contain'}} /> : null}
      <div style={{fontFamily: S.display, fontWeight: S.displayW, fontSize: 40, lineHeight: 1.0, color: S.ink, textShadow: SHADOW, letterSpacing: 1, maxWidth: 560,
        textTransform: S.upper ? 'uppercase' : 'none'}}>{club.name}</div>
    </div>
  );
};

/** skins: ALWAYS on (also in the clean twin): Spanish demo disclaimer, bottom band outside the subtitle area */
export const DisclaimerBadge: React.FC<{text: string}> = ({text}) => (
  <div data-disclaimer="1" style={{position: 'absolute', left: 60, right: 60, top: 1838, textAlign: 'center'}}>
    <span style={{display: 'inline-block', fontFamily: 'Inter, Arial, sans-serif', fontWeight: 800, fontSize: 21, letterSpacing: 1.5, color: '#FFFFFF', whiteSpace: 'nowrap',
      background: 'rgba(0,0,0,0.55)', padding: '6px 16px', borderRadius: 8}}>{text}</span>
  </div>
);

// ------------------------------------------------------------------------------------------------ the reel
export const FormatReel: React.FC<FormatReelProps> = (p) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  if (p.skin) loadBrandFonts();       // bundled club fonts (idempotent); never called for the E2A look
  const S = p.skin ? lookOf(p.skin, p.club) : E2A_LOOK;
  const club = S.club;
  const L = layoutOf(p);
  const cmp = p.compare;
  // decide in FRAMES with the same rounding as the <Sequence> (a seconds test left 1 black frame at the compare's end)
  const cmpFrom = cmp ? Math.round(cmp.start * fps) : 0;
  const cmpDur = cmp ? Math.max(1, Math.round((cmp.end - cmp.start) * fps)) : 0;
  const inCmp = !!cmp && f >= cmpFrom && f < cmpFrom + cmpDur;
  const titles = p.titles.filter((s) => inWin(s, t));
  const caps = p.captions.filter((s) => inWin(s, t));
  const ask = p.countdown.some((c) => t >= c.start && t < c.start + c.n);
  const lt = club?.lowerThird ?? null;
  const ltBusy = p.lowerThirds.some((l) => inWin(l, t));
  return (
    <LookCtx.Provider value={S}>
      <AbsoluteFill style={{background: S.bgDeep}}>
        {inCmp && p.clean ? (
          <Sequence from={cmpFrom} durationInFrames={cmpDur}>
            <CourtClip clip={cmp!.wrong} plays={p.plays} ymax={L.ymax} scale={L.scale} clean />
          </Sequence>
        ) : inCmp && S.skinned ? (
          <Sequence from={cmpFrom} durationInFrames={cmpDur}>
            <SkinCompare wrong={<CourtClip clip={cmp!.wrong} plays={p.plays} ymax={L.ymax} scale={L.scale} />}
              right={<CourtClip clip={cmp!.right} plays={p.plays} ymax={L.ymax} scale={L.scale} />}
              switchAt={cmp!.switchAt} hold={cmp!.hold} rewind={cmp!.rewind} why={cmp!.why} wrongLabel={cmp!.wrongLabel} rightLabel={cmp!.rightLabel} />
          </Sequence>
        ) : inCmp ? (
          <Sequence from={cmpFrom} durationInFrames={cmpDur}>
            <CorrectWrong wrong={<CourtClip clip={cmp!.wrong} plays={p.plays} ymax={L.ymax} scale={L.scale} />}
              right={<CourtClip clip={cmp!.right} plays={p.plays} ymax={L.ymax} scale={L.scale} />}
              switchAt={cmp!.switchAt} hold={cmp!.hold} rewind={cmp!.rewind} defensive={false} why={cmp!.why}
              wrongLabel={cmp!.wrongLabel} rightLabel={cmp!.rightLabel} />
          </Sequence>
        ) : (
          <CourtClip clip={{plates: p.plates, overlays: p.overlays}} plays={p.plays} ymax={L.ymax} scale={L.scale} t={t} clean={p.clean} />
        )}
        {p.clean ? null : <>
          {p.fx.filter((w) => inWin(w, t)).map((w, i) => <RewindFx key={i} k={fade(w, t, 0.08)} y={BOARD_TOP + L.h / 2 - 60} />)}
          {titles.map((s, i) => <Title key={i} s={s} t={t} width={ask ? 720 : 870} />)}
          {p.countdown.map((c, i) => <Countdown key={i} start={c.start} n={c.n} t={t} />)}
          {p.cards.filter((c) => inWin(c, t)).map((c, i) => <Cards key={i} c={c} t={t} top={L.cardsTop} />)}
          {p.lowerThirds.map((l, i) => (
            <Sequence key={i} from={Math.round(l.start * fps)} durationInFrames={Math.max(1, Math.round((l.end - l.start) * fps))}>
              {S.skinned ? <SkinLowerThird kicker={l.kicker} title={l.title} y={L.bottom + 24} t={t - l.start} dur={l.end - l.start} />
                : <SportsLowerThird variant="topic" kicker={l.kicker} title={l.title} y={L.bottom + 24} duration={l.end - l.start} />}
            </Sequence>
          ))}
          {lt && !ltBusy && inWin(lt, t) ? <SkinLowerThird kicker={lt.kicker} title={lt.title} y={L.bottom + 24} t={t - lt.start} dur={lt.end - lt.start} /> : null}
          {caps.map((s, i) => <Caption key={i} s={s} t={t} top={L.captionTop} />)}
          {club ? <ClubMark club={club} /> : S.skinned ? null : <E2ALogo />}
        </>}
        {club ? <DisclaimerBadge text={club.disclaimer} /> : null}
      </AbsoluteFill>
    </LookCtx.Provider>
  );
};

export const formatReelFrames = (p: Pick<FormatReelProps, 'duration' | 'fps'>) => Math.max(1, Math.round(p.duration * (p.fps || 30)));
