// E2A INNOVATION LAB S2 - formatsB: ONE composition for three silent 9:16 prototype formats (Lab only, not in Root.tsx):
//   mind   "INSIDE THE PLAYER'S MIND"   (camera behind/above the fictional ball handler, looks revealed one by one, decision)
//   detail "THE HIDDEN DETAIL"          (slow, zoomed detail + freeze + measured numbers + replay at normal speed)
//   euro   "EUROPEAN BASKETBALL EXPLAINED" (documentary cards + 3D stills + 2D board demonstration of one principle)
// Plates are PRE-RENDERED (cheap to composite, no live WebGL here):
//   seq    = a 3D image sequence rendered once with the vis3 VIS3Lab comp (frame i = play time t0 + i/30, camera `cams`)
//   still  = a 3D still (VIS3Gallery, rate 0), optionally with a vis3 world-space layer baked in (open space, screen wedge...)
//   board  = the Lab 2D board (src/lab/Board.tsx) on the canonical sampler
// Screen-space overlays (mg2 components) are anchored to players with the parity-tested projector (src/lab/project3d.ts) using the
// SAME camera keys as the plate, or with the board's own mapping. Every number comes from the play (facts.mts / live sampler).
// Text layers (white subtitles, Anton titles, readouts, cards) are hidden with `clean: true` (the CLEAN twin for visual_qa).
//  - format2skin (2026-12-21): optional `skin` prop = WHITE-LABEL (club palette + bundled fonts + club mark / name lower third /
//    crest on the end card / disclaimer on EVERY frame incl. the clean twin), written by tools/lab/studio/whitelabel_format.py
//    (whitelabel_format2). ABSENT skin = the E2A look, pixel-identical (md5 guard: tools/lab/formats/e2a_identity.py --target
//    format2). Every colour / font goes through one resolved `F2Look`: E2A_LOOK (the only place that reads MG / E2A / the E2A
//    logo, between the <e2a-look> markers, checked by tools/tests/test_lab_format2skin.py) or lookOf(skin). The mg2 overlays read
//    MG: a skin swaps those tokens with mgPalette.applyMgPalette (no-op on the E2A path).
import React, {createContext, useContext} from 'react';
import {AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '../../theme';
import type {Play} from '../../tactical/play.ts';
import {sample} from '../../tactical/play.ts';
import type {CamKey3} from '../../t3d/camera3d.ts';
import {anchorFor, boardBox, boardPx, courtAnchor, frameTransform, segPt} from './geom.ts';
import {E2A} from '../brandkit';
import type {BrandConfig} from '../brandkit';
import {loadBrandFonts} from '../brandv2/fonts';
import {applyMgPalette} from './mgPalette';
import type {MgPalette} from './mgPalette';
import {MG, SHADOW} from '../mg/core';
import {PlayerHighlight, PlayerSpotlight} from '../mg2/focus';
import {CourtZone, DistanceIndicator, MovementArrow, PassLine} from '../mg2/court';
import {SlowMoTreatment} from '../mg2/time';
import {SportsLowerThird} from '../mg2/broadcast';
import {zoomed} from '../mg2/core2';
import type {Pt} from '../mg2/core2';

export type F2Seq = {dir: string; t0: number; n: number; cams: CamKey3[]; pattern?: string};
export type F2Still = {src: string; pt: number; cams: CamKey3[]; layers?: string[]};
export type F2Zoom = {focus: string; scale: number; at: number; zin?: number; hold: number; zout?: number};
export type F2Seg = {t0: number; t1: number; plate: 'seq' | 'still' | 'board'; pt0: number; pt1: number; still?: string;
  /** a still of the SAME frame with a vis3 layer baked in, cross-faded in at comp time layerIn (freeze moments only) */
  layerStill?: string; layerIn?: number; layerOut?: number;
  zoom?: F2Zoom; push?: {scale: number; focus: string}; slow?: {rate: number; tag: string}; dim?: number; flash?: boolean; freezeTag?: string};
export type F2OvKind = 'ring' | 'spot' | 'pass' | 'dist' | 'arrow' | 'zone';
export type F2Overlay = {t0: number; t1: number; kind: F2OvKind; a?: string; b?: string; label?: string; team?: 'O' | 'X'; error?: boolean;
  tone?: 'space' | 'neutral' | 'error'; path?: [number, number]; spot?: [number, number]; rM?: number; defenders?: string[];
  /** label shift in plate px (build_format2.place_labels: keeps the label inside the frame and off other text / labels) */
  ls?: [number, number]};
export type F2Text = {t0: number; t1: number; text: string};
export type F2Title = {t0: number; t1: number; title: string; kicker?: string};
export type F2Readout = {t0: number; t1: number; value: string; label: string; y?: number};
export type F2Card = {t0: number; t1: number; type: 'cinematic' | 'lower' | 'end'; title: string; kicker?: string; sub?: string; y?: number};
export type Format2Props = {format: 'mind' | 'detail' | 'euro'; duration: number; play: Play; seq?: F2Seq; stills?: Record<string, F2Still>;
  segs: F2Seg[]; overlays: F2Overlay[]; subs: F2Text[]; titles: F2Title[]; readouts?: F2Readout[]; cards?: F2Card[]; clean?: boolean; tag?: string;
  /** euro 2D board size as a fraction of the frame width (default 1 = edge-to-edge, the v1 look) */
  boardScale?: number;
  /** OPTIONAL white-label skin (tools/lab/studio/whitelabel_format.py whitelabel_format2). Absent = E2A look, pixel-identical. */
  skin?: F2Skin | null};

/** club palette + bundled fonts (all values from the club identity; never E2A colours) */
export type F2Skin = {
  bgDeep: string; gradeRgb: string; accent: string; onAccent: string; ink: string; soft: string; panel: string; error: string;
  display: string; displayW: number; displayK: number; body: string; bodyW: number; upper: boolean;
  board: Pick<BrandConfig, 'primary' | 'secondary' | 'ink' | 'defence' | 'body'>;
  /** tokens of the mg2 overlays (rings, lanes, tapes, zones, slow-motion tag) */
  mg: MgPalette;
  club: F2Club;
};
export type F2Club = {client_id: string; name: string; short: string; crest: string | null; disclaimer: string;
  lowerThird: {kicker: string; title: string; t0: number; t1: number; y?: number} | null};

/** every colour / font a Format2 surface uses (E2A default or club skin) */
type F2Look = {skinned: boolean; bgDeep: string; gradeRgb: string; accent: string; onAccent: string; ink: string; soft: string; error: string;
  panel: string; display: string; displayW?: number; displayK: number; body: string; bodyW?: number; upper: boolean; brand: Pick<BrandConfig, 'primary' | 'secondary' | 'ink' | 'defence' | 'body'>;
  club: F2Club | null};
// <e2a-look> the ONLY block that reads the E2A palette / brand (MG, E2A, the E2A logo)
const E2A_LOOK: F2Look = {skinned: false, bgDeep: MG.navyDeep, gradeRgb: '6,15,34', accent: MG.gold, onAccent: MG.navy, ink: MG.white, soft: MG.soft,
  error: MG.red, panel: 'rgba(11,28,61,0.92)', display: MG.display, displayK: 0.47, body: MG.body, upper: false, brand: E2A, club: null};
const E2AEndLogo: React.FC<{o: number}> = ({o}) => <Img src={staticFile('brand/e2a-logo-2026.png')} style={{width: 420, marginTop: -160, opacity: o}} />;
// </e2a-look>
export const lookOf = (skin: F2Skin): F2Look => ({skinned: true, bgDeep: skin.bgDeep, gradeRgb: skin.gradeRgb, accent: skin.accent, onAccent: skin.onAccent,
  ink: skin.ink, soft: skin.soft, error: skin.error, panel: skin.panel, display: skin.display, displayW: skin.displayW, displayK: skin.displayK, body: skin.body, bodyW: skin.bodyW, upper: skin.upper,
  brand: skin.board, club: skin.club});
const LookCtx = createContext<F2Look>(E2A_LOOK);
const useLook = () => useContext(LookCtx);

const W = 1080, H = 1920, FPS = 30;
export {boardPx, segPt};
const pad = (n: number, k = 3) => String(n).padStart(k, '0');
export const seqFrame = (seq: F2Seq, pt: number) => Math.max(0, Math.min(seq.n - 1, Math.round((pt - seq.t0) * FPS)));
const seqSrc = (seq: F2Seq, i: number) => staticFile(`${seq.dir}/${(seq.pattern ?? 'f[frame].jpeg').replace('[frame]', pad(i))}`);
type Anchor = (id: string, z?: number) => Pt;

/** 2D board (same look as src/lab/Board.tsx: brand E2A, canonical sampler) in the 3D orientation (see boardPx) */
const BoardView: React.FC<{play: Play; t: number; size: number}> = ({play, t, size}) => {
  const b = useLook().brand;
  const f = sample(play, t);
  const px = boardPx(size);
  const s = size / 15;
  const Hh = size * (14 / 15);
  const team = Object.fromEntries(play.players.map((q) => [q.id, q.team]));
  const [hx, hy] = px(0, 1.575);
  const jy = 1.575 + Math.sqrt(6.75 ** 2 - 6.6 ** 2);
  const arc = `M ${px(-6.6, 0)[0]} 0 L ${px(-6.6, jy)[0]} ${px(-6.6, jy)[1]} A ${6.75 * s} ${6.75 * s} 0 0 1 ${px(6.6, jy)[0]} ${px(6.6, jy)[1]} L ${px(6.6, 0)[0]} 0`;
  const order = Object.keys(f.players).sort((a, c) => Number(team[a] === 'O') - Number(team[c] === 'O'));
  return (
    <svg width={size} height={Hh} viewBox={`0 0 ${size} ${Hh}`} style={{display: 'block'}}>
      <rect width={size} height={Hh} fill={b.primary} />
      <g stroke={b.ink} strokeOpacity={0.45} strokeWidth={3} fill="none">
        <rect x={1.5} y={1.5} width={size - 3} height={Hh - 3} />
        <rect x={px(2.45, 0)[0]} y={0} width={4.9 * s} height={5.8 * s} />
        <path d={`M ${px(1.8, 5.8)[0]} ${px(0, 5.8)[1]} A ${1.8 * s} ${1.8 * s} 0 0 0 ${px(-1.8, 5.8)[0]} ${px(0, 5.8)[1]}`} />
        <path d={arc} />
        <path d={`M ${px(1.8, 14)[0]} ${Hh} A ${1.8 * s} ${1.8 * s} 0 0 1 ${px(-1.8, 14)[0]} ${Hh}`} />
      </g>
      <line x1={px(0.9, 1.2)[0]} x2={px(-0.9, 1.2)[0]} y1={px(0, 1.2)[1]} y2={px(0, 1.2)[1]} stroke={b.ink} strokeWidth={6} />
      <circle cx={hx} cy={hy} r={0.23 * s} stroke={b.secondary} strokeWidth={4} fill="none" />
      {order.map((id) => {
        const q = f.players[id];
        const [x, y] = px(q.pos[0], q.pos[1]);
        const off = team[id] === 'O';
        const r = 0.42 * s;
        const col = off ? b.secondary : b.defence;
        const fx = -Math.cos(q.facing), fy = Math.sin(q.facing);   // facing mirrored with the x axis
        return (
          <g key={id}>
            <line x1={x} y1={y} x2={x + fx * 0.78 * s} y2={y + fy * 0.78 * s} stroke={col} strokeWidth={5} />
            <circle cx={x} cy={y} r={r} fill={off ? col : b.primary} stroke={col} strokeWidth={4} />
            <text x={x} y={y + r * 0.34} textAnchor="middle" fontFamily={b.body} fontWeight={800} fontSize={r * 0.95} fill={off ? b.primary : col}>{id}</text>
          </g>
        );
      })}
      {(() => { const [bx, by] = px(f.ball.pos[0], f.ball.pos[1]); return <circle cx={bx} cy={by} r={0.17 * s * (1 + Math.min(f.ball.pos[2], 4) * 0.12)} fill="#E07B39" stroke={b.primary} strokeWidth={2} />; })()}
    </svg>
  );
};

/** the plate image for a segment at play time pt (no overlays) */
const PlateAt: React.FC<{p: Format2Props; s: F2Seg; pt: number}> = ({p, s, pt}) => {
  const S = useLook();
  if (s.plate === 'board') { const B = boardBox(p); return (
    <AbsoluteFill style={{background: S.bgDeep}}>
      <div style={{position: 'absolute', top: B.top, left: B.left}}><BoardView play={p.play} t={pt} size={B.size} /></div>
    </AbsoluteFill>
  ); }
  if (s.plate === 'still') return <Img src={staticFile(p.stills![s.still!].src)} style={{width: W, height: H}} />;
  return <Img src={seqSrc(p.seq!, seqFrame(p.seq!, pt))} style={{width: W, height: H}} />;
};
/** child of SlowMoTreatment: plays the sequence at normal speed from pt0 (SlowMoTreatment freezes it on its source frames) */
const SeqFromPt: React.FC<{p: Format2Props; s: F2Seg}> = ({p, s}) => {
  const f = useCurrentFrame();
  return <PlateAt p={p} s={s} pt={s.pt0 + f / FPS} />;
};

const Overlay: React.FC<{o: F2Overlay; A: Anchor; C: (x: number, y: number) => Pt; play: Play; pt: number; dur: number}> = ({o, A, C, play, pt, dur}) => {
  const S = useLook();
  const ls = o.ls;
  switch (o.kind) {
    case 'ring': return <PlayerHighlight at={A(o.a!)} team={o.team ?? 'O'} error={!!o.error} label={o.label} duration={dur} labelShift={ls} />;
    case 'spot': return <PlayerSpotlight at={A(o.a!)} label={o.label} team={o.team ?? 'O'} duration={dur} beam={false} />;
    case 'pass': return <PassLine from={A(o.a!, 1.3)} to={A(o.b!, 1.3)} defenders={(o.defenders ?? []).map((d) => A(d, 1.0))} label={o.label} at={0.15} flight={0.5} duration={dur} labelShift={ls} />;
    case 'dist': {
      const f = sample(play, pt);
      const m = Math.hypot(f.players[o.a!].pos[0] - f.players[o.b!].pos[0], f.players[o.a!].pos[1] - f.players[o.b!].pos[1]);
      return <DistanceIndicator a={A(o.a!)} b={A(o.b!)} metres={() => m} tone={o.tone ?? 'space'} label={o.label} duration={dur} labelShift={ls} />;
    }
    case 'arrow': {
      const [p0, p1] = o.path ?? [pt, pt + 1];
      const pts: Pt[] = [];
      for (let i = 0; i <= 12; i++) { const q = sample(play, p0 + ((p1 - p0) * i) / 12).players[o.a!].pos; pts.push(C(q[0], q[1])); }
      return <MovementArrow points={pts} kind="relocate" label={o.label} at={0.1} draw={0.8} duration={dur} labelShift={ls} />;
    }
    case 'zone': {
      const c = C(o.spot![0], o.spot![1]);
      const r = o.rM ?? 1.2;
      const ex = C(o.spot![0] + r, o.spot![1]), ey = C(o.spot![0], o.spot![1] + r);
      return <CourtZone shape={{kind: 'ellipse', c, rx: Math.max(40, Math.hypot(ex[0] - c[0], ex[1] - c[1])), ry: Math.max(26, Math.hypot(ey[0] - c[0], ey[1] - c[1]))}}
        style={o.error ? 'fill' : 'hatch'} color={o.error ? S.error : S.accent} label={o.label} duration={dur} labelShift={ls} />;
    }
    default: return null;
  }
};

const Sub: React.FC<{text: string; a: number}> = ({text, a}) => { const S = useLook(); return (
  <div style={{position: 'absolute', left: 80, right: 140, top: 1290, textAlign: 'center', fontFamily: S.body, fontWeight: 600, fontSize: 56,
    lineHeight: 1.18, color: S.soft, textShadow: SHADOW, opacity: a}}>{text}</div>
); };
const Title: React.FC<{t: F2Title; a: number}> = ({t, a}) => { const S = useLook(); return (
  <div style={{position: 'absolute', left: 70, right: 160, top: 262, opacity: a}}>
    {t.kicker ? <div style={{fontFamily: S.body, fontWeight: 900, fontSize: 30, letterSpacing: 6, color: S.accent, textShadow: SHADOW}}>{t.kicker}</div> : null}
    <div style={{fontFamily: S.display, fontWeight: S.displayW, fontSize: S.skinned ? fitPx(t.title, 850, 92, S.displayK, 52) : 92, lineHeight: 1.0, color: S.ink, textTransform: 'uppercase', textShadow: SHADOW, marginTop: 6}}>{t.title}</div>
  </div>
); };
const Readout: React.FC<{r: F2Readout; a: number}> = ({r, a}) => { const S = useLook(); return (
  <div style={{position: 'absolute', left: 70, top: r.y ?? 470, opacity: a, display: 'flex', alignItems: 'baseline', gap: 18}}>
    <span style={{fontFamily: S.display, fontWeight: S.displayW, fontSize: 110, color: S.ink, textShadow: SHADOW}}>{r.value}</span>
    <span style={{fontFamily: S.body, fontWeight: 800, fontSize: 34, letterSpacing: 3, color: S.ink, textShadow: SHADOW, maxWidth: 520}}>{r.label}</span>
  </div>
); };
/** opening card: Anton title that WRAPS (mg CinematicTitle is nowrap at 104 px and clips long format names in 9:16) */
const OpenCard: React.FC<{c: F2Card; t: number}> = ({c, t}) => {
  const S = useLook();
  const k = (x: number) => Math.max(0, Math.min(1, (t - c.t0 - x) / 0.35));
  const out = Math.max(0, Math.min(1, (c.t1 - t) / 0.25));
  return (
    <div style={{position: 'absolute', left: 70, right: 150, top: 640, opacity: out}}>
      {c.kicker ? <div style={{fontFamily: S.body, fontWeight: 700, fontSize: 30, letterSpacing: 8, color: S.accent, opacity: k(0), textShadow: SHADOW}}>{c.kicker}</div> : null}
      <div style={{fontFamily: S.display, fontWeight: S.displayW, fontSize: S.skinned ? Math.min(112, Math.floor(840 / (longest(c.title) * S.displayK))) : 112, lineHeight: 1.02, color: S.ink, textTransform: 'uppercase', marginTop: 14, opacity: k(0.1),
        transform: `translateY(${(1 - k(0.1)) * 30}px)`, textShadow: '0 4px 30px rgba(0,0,0,0.6)'}}>{c.title}</div>
      <div style={{width: 160 * k(0.3), height: 6, background: S.accent, marginTop: 26}} />
      {c.sub ? <div style={{fontFamily: S.body, fontWeight: 500, fontSize: 42, color: S.soft, marginTop: 24, opacity: k(0.5), textShadow: SHADOW}}>{c.sub}</div> : null}
    </div>
  );
};
const fade = (t: number, a: number, b: number, k = 0.1) => Math.max(0, Math.min(1, (t - a) / k, (b - t) / k));
/** largest px size <= max at which `text` fits `width` on one line (k = average glyph width / size of the display font) */
const fitPx = (text: string, width: number, max: number, k: number, min = 30) => Math.max(min, Math.min(max, Math.floor(width / Math.max(1, text.length * k))));
const longest = (text: string) => text.split(/\s+/).reduce((m, w) => Math.max(m, w.length), 1);
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const prog = (t: number, a: number, b: number) => 1 - (1 - clamp01((t - a) / Math.max(1e-6, b - a))) ** 3;

// ------------------------------------------------------------------------------------------------ skin-only layers
/** topic / club lower third in the club's look (panel slab, accent edge, accent kicker chip); replaces mg2 SportsLowerThird */
const SkinLowerThird: React.FC<{kicker?: string; title: string; sub?: string; y: number; t: number; dur: number}> = ({kicker, title, sub, y, t, dur}) => {
  const S = useLook();
  const panel = S.panel;
  const a = Math.min(clamp01(t / 0.05), clamp01((dur - t) / 0.3));
  const s = prog(t, 0, 0.4), tx = prog(t, 0.2, 0.55), rule = prog(t, 0.45, 0.9);
  const size = fitPx(title, 760, 76, S.displayK, 40);
  const wrap = size <= 40 && title.length * S.displayK * 40 > 760;
  return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{position: 'absolute', left: 60, top: y, width: 870, clipPath: `polygon(0 0, ${s * 100}% 0, calc(${s * 100}% - 40px) 100%, 0 100%)`}}>
        <div style={{background: panel, padding: '22px 60px 26px 34px', borderLeft: `12px solid ${S.accent}`}}>
          {kicker ? <div style={{overflow: 'hidden', height: 44}}><div style={{transform: `translateY(${(1 - tx) * 44}px)`}}>
            <span style={{fontFamily: S.body, fontWeight: 900, fontSize: 28, letterSpacing: 5, color: S.onAccent, background: S.accent, padding: '3px 12px', borderRadius: 6}}>{kicker}</span>
          </div></div> : null}
          <div style={{overflow: 'hidden', marginTop: 8}}>
            <div style={{transform: `translateY(${(1 - tx) * 110}px)`, fontFamily: S.display, fontWeight: S.displayW, fontSize: size, lineHeight: 1.1, color: S.ink,
              whiteSpace: wrap ? 'normal' : 'nowrap', textTransform: S.upper ? 'uppercase' : 'none'}}>{title}</div>
          </div>
          <div style={{height: 6, width: `${rule * 60}%`, background: S.accent, marginTop: 10, borderRadius: 3}} />
          {sub ? <div style={{fontFamily: S.body, fontWeight: S.bodyW, fontSize: 32, color: 'rgba(255,255,255,0.74)', marginTop: 10, opacity: prog(t, 0.55, 0.85)}}>{sub}</div> : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};
/** club mark top-left: crest (generated FICTIONAL crest, never a third-party logo) + club name in the club display font */
const ClubMark: React.FC<{club: F2Club}> = ({club}) => {
  const S = useLook();
  return (
    <div style={{position: 'absolute', left: 60, top: 112, height: 84, display: 'flex', alignItems: 'center', gap: 16}}>
      {club.crest ? <Img src={staticFile(club.crest)} style={{height: 84, width: 84, objectFit: 'contain'}} /> : null}
      <div style={{fontFamily: S.display, fontWeight: S.displayW, fontSize: 36, lineHeight: 1.0, color: S.ink, textShadow: SHADOW, letterSpacing: 1, maxWidth: 560,
        textTransform: S.upper ? 'uppercase' : 'none'}}>{club.name}</div>
    </div>
  );
};
/** end card mark of a skin: the club crest (or the club name when there is no crest) in place of the E2A logo */
const ClubEndMark: React.FC<{club: F2Club; o: number}> = ({club, o}) => {
  const S = useLook();
  return club.crest ? <Img src={staticFile(club.crest)} style={{width: 300, height: 300, objectFit: 'contain', marginTop: -160, opacity: o}} />
    : <div style={{fontFamily: S.display, fontWeight: S.displayW, fontSize: 80, color: S.ink, marginTop: -160, opacity: o}}>{club.name}</div>;
};
/** skins: ALWAYS on (also in the clean twin): Spanish demo disclaimer, bottom band outside the subtitle area (same as FormatReel) */
export const DisclaimerBadge: React.FC<{text: string}> = ({text}) => (
  <div data-disclaimer="1" style={{position: 'absolute', left: 60, right: 60, top: 1838, textAlign: 'center'}}>
    <span style={{display: 'inline-block', fontFamily: 'Inter, Arial, sans-serif', fontWeight: 800, fontSize: 21, letterSpacing: 1.5, color: '#FFFFFF', whiteSpace: 'nowrap',
      background: 'rgba(0,0,0,0.55)', padding: '6px 16px', borderRadius: 8}}>{text}</span>
  </div>
);

export const Format2: React.FC<Format2Props> = (p) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  if (p.skin) loadBrandFonts();          // bundled club fonts (idempotent); never called for the E2A look
  applyMgPalette(p.skin ? p.skin.mg : null);   // no-op on the E2A path unless a skin swapped the mg tokens before
  const S = p.skin ? lookOf(p.skin) : E2A_LOOK;
  const club = S.club;
  const s = p.segs.find((x) => t >= x.t0 && t < x.t1) ?? p.segs[p.segs.length - 1];
  const pt = segPt(s, t);
  const A = anchorFor(p, s, pt);
  const C = courtAnchor(p, s, pt);
  // 2D camera of the composite (plate + overlays together, so anchors stay glued): tactical zoom or a slow push (Ken Burns)
  const tr = frameTransform(s, t, A);
  const ovs = p.overlays.filter((o) => t >= o.t0 && t < o.t1);
  const layerA = s.layerStill ? fade(t, s.layerIn ?? s.t0, s.layerOut ?? s.t1, 0.3) : 0;
  const plate = s.slow
    ? <Sequence from={Math.round(s.t0 * fps)} durationInFrames={Math.max(1, Math.round((s.t1 - s.t0) * fps))} layout="none">
        <SlowMoTreatment rate={s.slow.rate} tag={s.slow.tag} duration={s.t1 - s.t0} echo={1} bars={false}><SeqFromPt p={p} s={s} /></SlowMoTreatment>
      </Sequence>
    : <PlateAt p={p} s={s} pt={pt} />;
  return (
    <LookCtx.Provider value={S}>
    <AbsoluteFill style={{background: S.bgDeep, overflow: 'hidden'}}>
      <AbsoluteFill style={{transformOrigin: '0 0', transform: `translate(${tr.tx}px, ${tr.ty}px) scale(${tr.s})`}}>
        {plate}
        {layerA > 0 ? <Img src={staticFile(p.stills![s.layerStill!].src)} style={{position: 'absolute', inset: 0, width: W, height: H, opacity: layerA}} /> : null}
        {s.dim ? <AbsoluteFill style={{background: `rgba(${S.gradeRgb},${s.dim})`}} /> : null}
        {ovs.map((o) => (
          <Sequence key={`${o.kind}:${o.a ?? ''}:${o.b ?? ''}:${o.t0}`} from={Math.round(o.t0 * fps)} durationInFrames={Math.max(1, Math.round((o.t1 - o.t0) * fps))} layout="none">
            <AbsoluteFill><Overlay o={o} A={A} C={C} play={p.play} pt={pt} dur={o.t1 - o.t0} /></AbsoluteFill>
          </Sequence>
        ))}
      </AbsoluteFill>
      {s.zoom && tr.s > 1.02 ? (() => { const sp = zoomed(A(s.zoom.focus), tr); const R = 150; return (
        <svg width={W} height={H} style={{position: 'absolute', inset: 0, opacity: Math.min(1, (tr.s - 1) * 4)}}>
          {[[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([dx, dy], i) => <path key={i} d={`M${sp[0] + dx * R},${sp[1] + dy * R - dy * 36} L${sp[0] + dx * R},${sp[1] + dy * R} L${sp[0] + dx * R - dx * 36},${sp[1] + dy * R}`} fill="none" stroke={S.accent} strokeWidth={6} strokeLinecap="round" />)}
        </svg>); })() : null}
      {s.freezeTag && !p.clean ? <div style={{position: 'absolute', right: 170, top: 200, fontFamily: S.body, fontWeight: 900, fontSize: 28, letterSpacing: 5, color: S.onAccent,
        background: S.accent, padding: '4px 12px', borderRadius: 6, opacity: fade(t, s.t0, s.t1, 0.15)}}>{s.freezeTag}</div> : null}
      {s.flash && t - s.t0 < 4 / fps ? <AbsoluteFill style={{background: '#FFFFFF', opacity: 0.45 * (1 - (t - s.t0) * fps / 4)}} /> : null}
      {/* scene grade under the subtitle zone (plate grade, in master AND clean; not a subtitle box) */}
      <AbsoluteFill style={{background: `linear-gradient(180deg, rgba(${S.gradeRgb},0) 56%, rgba(${S.gradeRgb},0.55) 66%, rgba(${S.gradeRgb},0.6) 82%, rgba(${S.gradeRgb},0.2) 100%)`}} />
      {/* end card background + logo stay in the CLEAN twin too (only text is removed) */}
      {(p.cards ?? []).filter((c) => c.type === 'end' && t >= c.t0 && t < c.t1).map((c) => (
        <AbsoluteFill key={`endbg${c.t0}`} style={{background: `rgba(${S.gradeRgb},${0.86 * fade(t, c.t0, c.t1 + 1, 0.3)})`, alignItems: 'center', justifyContent: 'center'}}>
          {club ? <ClubEndMark club={club} o={fade(t, c.t0, c.t1 + 1, 0.3)} /> : <E2AEndLogo o={fade(t, c.t0, c.t1 + 1, 0.3)} />}
        </AbsoluteFill>
      ))}
      {!p.clean && (p.cards ?? []).filter((c) => t >= c.t0 && t < c.t1).map((c) => (
        <Sequence key={`card${c.t0}`} from={Math.round(c.t0 * fps)} durationInFrames={Math.round((c.t1 - c.t0) * fps)} layout="none">
          <AbsoluteFill>
            {c.type === 'cinematic' ? <OpenCard c={c} t={t} /> : null}
            {c.type === 'lower' ? (S.skinned ? <SkinLowerThird kicker={c.kicker} title={c.title} sub={c.sub} y={c.y ?? 800} t={t - c.t0} dur={c.t1 - c.t0} />
              : <SportsLowerThird variant="topic" kicker={c.kicker} title={c.title} sub={c.sub} duration={c.t1 - c.t0} y={c.y ?? 800} />) : null}
            {c.type === 'end' ? (
              <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'column', paddingTop: 300}}>
                <div style={{fontFamily: S.display, fontWeight: S.displayW, fontSize: 70, color: S.ink, marginTop: 40, opacity: fade(t, c.t0 + 0.2, c.t1 + 1, 0.3)}}>{c.title}</div>
                {c.sub ? <div style={{fontFamily: S.body, fontWeight: 700, fontSize: 34, letterSpacing: 6, color: S.accent, marginTop: 14, opacity: fade(t, c.t0 + 0.3, c.t1 + 1, 0.3)}}>{c.sub}</div> : null}
              </AbsoluteFill>
            ) : null}
          </AbsoluteFill>
        </Sequence>
      ))}
      {!p.clean && p.titles.filter((x) => t >= x.t0 && t < x.t1).map((x) => <Title key={`t${x.t0}`} t={x} a={fade(t, x.t0, x.t1, 0.12)} />)}
      {!p.clean && (p.readouts ?? []).filter((x) => t >= x.t0 && t < x.t1).map((x) => <Readout key={`r${x.t0}`} r={x} a={fade(t, x.t0, x.t1, 0.12)} />)}
      {!p.clean && p.subs.filter((x) => t >= x.t0 && t < x.t1).map((x) => <Sub key={`s${x.t0}`} text={x.text} a={fade(t, x.t0, x.t1, 0.1)} />)}
      {p.tag && !p.clean ? <div style={{position: 'absolute', left: 70, bottom: 300, fontFamily: S.body, fontWeight: 700, fontSize: 24, letterSpacing: 4, color: 'rgba(255,255,255,0.7)'}}>{p.tag}</div> : null}
      {club && !p.clean ? <ClubMark club={club} /> : null}
      {club && club.lowerThird && !p.clean && t >= club.lowerThird.t0 && t < club.lowerThird.t1 ? (
        <SkinLowerThird kicker={club.lowerThird.kicker} title={club.lowerThird.title} y={club.lowerThird.y ?? 230} t={t - club.lowerThird.t0} dur={club.lowerThird.t1 - club.lowerThird.t0} />
      ) : null}
      {club ? <DisclaimerBadge text={club.disclaimer} /> : null}
    </AbsoluteFill>
    </LookCtx.Provider>
  );
};
