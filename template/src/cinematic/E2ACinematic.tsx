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
import {TYPO, Typo, SubsV4, SubV4, StillSeg, Still, PanelsSeg, Panels, PosterSeg, Poster, LegacySeg, Legacy, EnterWrap, Enter} from './e2aElite';

const DISPLAY0 = 'Anton, Impact, sans-serif';
const BODY0 = 'Inter, Helvetica, Arial, sans-serif';
let DISPLAY = DISPLAY0;
let BODY = BODY0;
let TY: Typo | null = null;
export const PAL = {navy: '#0B1C3D', gold: '#C9A24D', gsw: '#1D428A', gswYellow: '#FFC72C', white: '#FFFFFF', cyan: '#3FE0FF'};
/** Episode theme (EP02 Iverson, 2026-12-14): every team colour of the layer comes from here; the default = EP01 (Warriors). */
export type Theme = {accent: string; bg0: string; bg1: string; bg2: string; stroke: string; rule: string};
const DEFAULT_THEME: Theme = {accent: PAL.gswYellow, bg0: PAL.gsw, bg1: '#12295A', bg2: PAL.navy, stroke: '255,199,44', rule: PAL.gswYellow};
let TH: Theme = DEFAULT_THEME;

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
  | Still | Panels | Poster | Legacy
  | {type: 'video'; from: number; to: number; src: string; srcW: number; srcH: number; srcT: number; rate?: number; freeze?: boolean;
     /** vertical reframe: source centre x / y and zoom (1 = full source height) keyed in edit seconds */ cx?: K[] | number; cy?: K[] | number; zoom?: K[] | number;
     /** editorial frame: the whole 16:9 picture inside a navy frame (keeps every broadcast mark visible) */ frame?: {y: number; kicker?: string; label?: string; zoom?: number; cx?: number; source?: string; minimal?: boolean;
       /** 2026-12-14 EP04 VERTICAL BROADCAST COMPOSITION (opt-in): keyed zoom / source centre x / top y (edit seconds) so the picture
        *  can be larger than the full-width band and follow the action; bg 'blur' = the same footage, blurred + darkened, fills
        *  the 9:16 frame behind the picture (no empty black bands) */
       zoomK?: K[]; cxK?: K[]; yK?: K[]; bg?: 'blur' | 'image';
       /** 2026-12-15 EP04 V2 (opt-in): bg 'image' = a designed still (1080x1920) behind the picture instead of the blurred footage */ bgSrc?: string}; enter?: Enter;
     grade?: number; tag?: string}
  | {type: 'plate'; from: number; to: number; src: string; srcFrom: number; grade?: number; tag?: string;
     /** V2 (opt-in): hold the first frame (editorial freeze); zoom / centre (px of the 1080x1920 plate) keyed in edit seconds */
     freeze?: boolean; zoom?: K[] | number; cx?: K[] | number; cy?: K[] | number; mono?: number; tone?: {b?: number; s?: number}; enter?: Enter}
  | {type: 'hero'; from: number; to: number; variant: 'intro' | 'outro'; cutout: string; logo?: string; num: string; at: Record<string, number>;
     title?: string[]; name?: string; lines?: string[]; cta?: string; brand?: string; credit?: string; enter?: Enter;
     /** cut-out width / height (default EP01 Curry 1889/4621); kicker = small line above the name */ cutAspect?: number; kicker?: string; cutH?: number}
  | {type: 'photo'; from: number; to: number; src: string; srcW: number; srcH: number;
     /** Ken Burns: source centre + zoom (1 = cover the 9:16 frame) keyed in edit seconds */ cx?: K[] | number; cy?: K[] | number; zoom?: K[] | number;
     /** 'press' = the photo printed on an editorial sports page (history books); 'frame' = full photo inside a dark frame */
     style?: 'cover' | 'press' | 'frame'; book?: {page: string; chapter?: string}; kicker?: string; headline?: string[]; date?: string; mono?: number; grain?: number;
     /** E2APlayerIsolation on a photo: the cut-out of the same photo laid exactly over it, background dimmed + desaturated after `at` */
     isolate?: {cutout: string; x: number; y: number; w: number; h: number; at: number; dim?: number}; credit?: string; tag?: string; enter?: Enter;
     /** 2026-12-20 Mindset EP08 (opt-in): extra legibility shade for titles over bright photos: top = dark band behind the title area, all = whole-frame dim */
     shade?: {top?: number; all?: number}}
export type Sub = {from: number; to: number; text: string};
export type Emph = {from: number; to: number; text: string; y?: number; size?: number; tone?: 'white' | 'yellow'; mode?: 'mask' | 'track' | 'split'};
export type Title = {from: number; to: number; lines: string[]; accent?: number[]; y?: number; size?: number; kicker?: string};
export type Chip = {from: number; to: number; index?: string; text: string; y?: number; size?: number; plate?: boolean};
export type Mark =
  | {type: 'ring'; from: number; to: number; seg: number; x: number; y: number; r?: number; color?: string; label?: string; labelDy?: number; labelDx?: number; thin?: boolean}
  | {type: 'bar'; from: number; to: number; seg: number; x1: number; y1: number; x2: number; y2: number; color?: string; label?: string}
  | {type: 'window'; from: number; to: number; seg: number; x: number; y: number; r?: number; label?: string; labelDy?: number}
  | {type: 'spot'; from: number; to: number; seg: number; x: K[]; y: K[]; r?: number; dark?: number}
  /** 2026-12-14 EP04 REAL FOOTAGE FORMATION TRACKING (opt-in): a polygon whose vertices are SOURCE px keyed in edit seconds
   *  (keys = [[t, [[x,y],...]], ...], linear), drawn edge by edge (draw s), nodes on the vertices, very light fill; labels per vertex */
  | {type: 'poly'; from: number; to: number; seg: number; keys: [number, [number, number][]][]; color?: string; draw?: number; fill?: number; labels?: string[]; width?: number}
  /** 2026-12-15 Veer V2 (opt-in) E2A ELITE GAME TELESTRATION on real footage. keys = [[edit t, source x, source y], ...] (feet point
   *  of a manually verified track; the camera pans, so keys are per-frame source px). 'track' = floor marker under the player
   *  (perspective-flattened ellipse, optional label and screen-angle bar of `bar` deg); 'ptrail' = PROGRESSIVE floor trail: only the
   *  path already run (keys <= t), fading tail, small head; 'ballArc' = the real ball positions up to t (vanishes at `to`). */
  | {type: 'track' | 'ptrail' | 'ballArc'; from: number; to: number; seg: number; keys: [number, number, number][]; color?: string; label?: string;
     r?: number; bar?: number; tail?: number; width?: number; labelDy?: number};
export type Iris = {from: number; peak: number; to: number; logo: string};
export type Cinematic = {fps: number; duration: number; segs: Seg[]; subs?: Sub[]; emph?: Emph[]; titles?: Title[]; chips?: Chip[]; marks?: Mark[]; iris?: Iris[];
  previewTag?: string; subY?: number; theme?: Partial<Theme>; trails?: Trail[]; previewAll?: boolean; subSize?: number;
  /** V2 (opt-in): subtitle weight + gentle rise entrance; white flashes (freeze punch); cinematic letterbox bars */
  subWeight?: number; subRise?: boolean; typo?: 'A' | 'B' | 'C'; subsV4?: SubV4[]; stamps?: {from: number; to: number; src: string; x: number; y: number; w: number}[]; flashes?: {t: number; dur?: number; o?: number}[]; bars?: {from: number; to: number; h?: number}[]};

// ---------------------------------------------------------------- source -> screen mapping for a reframed video segment
type Map = {s: number; left: number; top: number; framed: boolean};
const segMap = (sg: Extract<Seg, {type: 'video'}>, t: number, W: number, H: number): Map => {
  if (sg.frame) {
    const s = (W / sg.srcW) * kv(sg.frame.zoomK, t, sg.frame.zoom ?? 1);
    const half = W / 2 / s;
    const cx = sg.frame.cxK ? Math.max(half, Math.min(sg.srcW - half, kv(sg.frame.cxK, t, sg.srcW / 2))) : sg.frame.cx ?? sg.srcW / 2;
    return {s, left: W / 2 - cx * s, top: kv(sg.frame.yK, t, sg.frame.y), framed: true};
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
  <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 42%, ${TH.bg0} 0%, ${TH.bg1} 38%, ${TH.bg2} 78%)`}}>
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
    <AbsoluteFill style={{overflow: 'hidden', background: sg.frame && sg.frame.minimal ? '#070608' : PAL.navy}}>
      {sg.frame && !sg.frame.minimal ? <Backdrop t={t} /> : null}
      {sg.frame && sg.frame.bg === 'image' && sg.frame.bgSrc ? <Img src={staticFile(sg.frame.bgSrc)} style={{position: 'absolute', left: 0, top: 0, width: W, height: H}} /> : null}
      {sg.frame && sg.frame.bg === 'blur' ? (() => {
        const bs = H / sg.srcH;
        const bgv = <OffthreadVideo muted src={staticFile(sg.src)} startFrom={Math.round(sg.srcT * fps)} playbackRate={sg.rate ?? 1}
          style={{position: 'absolute', left: W / 2 - ((W / 2 - m.left) / m.s) * bs, top: 0, width: sg.srcW * bs, height: H,
            filter: 'blur(38px) brightness(0.34) saturate(0.7)', transform: 'scale(1.08)'}} />;
        return sg.freeze ? <Freeze frame={0}>{bgv}</Freeze> : bgv;
      })() : null}
      {sg.freeze ? <Freeze frame={0}>{vid}</Freeze> : vid}
      {sg.frame && sg.frame.minimal ? (
        <>
          {sg.frame.kicker ? <div style={{position: 'absolute', top: m.top - 58, left: 80, fontFamily: BODY, fontWeight: 700, letterSpacing: 4, fontSize: 26, color: 'rgba(255,255,255,0.82)'}}>{sg.frame.kicker}</div> : null}
          {sg.frame.source ? <div style={{position: 'absolute', top: m.top + sg.srcH * m.s + 14, left: 80, fontFamily: BODY, fontWeight: 500, fontSize: 17, color: 'rgba(255,255,255,0.45)'}}>{sg.frame.source}</div> : null}
        </>
      ) : sg.frame ? (
        <>
          <div style={{position: 'absolute', left: 0, top: m.top - 3, width: W, height: 3, background: TH.accent, opacity: 0.85}} />
          <div style={{position: 'absolute', left: 0, top: m.top + sg.srcH * m.s, width: W, height: 3, background: TH.accent, opacity: 0.85}} />
          {sg.frame.kicker ? <div style={{position: 'absolute', top: m.top - 120, width: W, textAlign: 'center', fontFamily: BODY, fontWeight: 700, letterSpacing: 10, fontSize: 30, color: TH.accent}}>{sg.frame.kicker}</div> : null}
          {sg.frame.source ? <div style={{position: 'absolute', top: m.top + sg.srcH * m.s + 14, width: W, textAlign: 'center', fontFamily: BODY, fontWeight: 500, fontSize: 18, letterSpacing: 1, color: 'rgba(255,255,255,0.55)'}}>{sg.frame.source}</div> : null}
          {sg.frame.label ? <div style={{position: 'absolute', top: m.top - 78, width: W, textAlign: 'center', fontFamily: DISPLAY, fontWeight: TY ? TY.displayW : undefined, fontSize: 56, color: PAL.white, letterSpacing: 2}}>{sg.frame.label}</div> : null}
        </>
      ) : (
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(5,12,30,0.55) 0%, transparent 18%, transparent 66%, rgba(5,12,30,0.62) 100%)'}} />
      )}
      {sg.tag ? <div style={{position: 'absolute', top: 54, width: W, textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 21, letterSpacing: 3, color: 'rgba(255,255,255,0.72)'}}>{sg.tag}</div> : null}
    </AbsoluteFill>
  );
};

const PlateSeg: React.FC<{sg: Extract<Seg, {type: 'plate'}>; fps: number}> = ({sg, fps}) => {
  const f = useCurrentFrame();
  const t = sg.from + f / fps;
  const z = kv(sg.zoom, t, 1), cx = kv(sg.cx, t, 540), cy = kv(sg.cy, t, 960);
  const vid = (
    <OffthreadVideo muted src={staticFile(sg.src)} startFrom={Math.round(sg.srcFrom * fps)} style={{width: '100%', height: '100%',
      filter: `contrast(${1 + (sg.grade ?? 0.04)})${sg.mono ? ` grayscale(${sg.mono})` : ''}${sg.tone ? ` brightness(${sg.tone.b ?? 1}) saturate(${sg.tone.s ?? 1})` : ''}`}} />
  );
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{transformOrigin: `${cx}px ${cy}px`, transform: z !== 1 ? `scale(${z})` : undefined}}>
        {sg.freeze ? <Freeze frame={0}>{vid}</Freeze> : vid}
      </AbsoluteFill>
      {sg.tag ? <div style={{position: 'absolute', top: 1270, width: '100%', textAlign: 'center'}}><span style={{fontFamily: BODY, fontWeight: 700, fontSize: 24, letterSpacing: 4, color: '#fff', background: 'rgba(0,0,0,0.55)', padding: '8px 18px', border: '2px dashed rgba(255,255,255,0.7)'}}>{sg.tag}</span></div> : null}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- hero player + team identity reveal (layered, parallax)
const HeroSeg: React.FC<{sg: Extract<Seg, {type: 'hero'}>; fps: number}> = ({sg, fps}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const t = sg.from + f / fps;
  const a = sg.at;
  const ease = (x: number, x0: number, x1: number) => interpolate(x, [x0, x1], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const outro = sg.variant === 'outro';
  const logoK = a.logo !== undefined ? ease(t, a.logo, a.logo + 0.45) : 0;
  const cutK = ease(t, a.cut, a.cut + 0.55);
  const numK = ease(t, a.num ?? a.logo ?? sg.from, (a.num ?? a.logo ?? sg.from) + 0.7);
  const drift = (t - sg.from) * 6;
  const cutH = sg.cutH ?? (outro ? 1560 : 1720);
  const cutW = cutH * (sg.cutAspect ?? 1889 / 4621);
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
      <div style={{position: 'absolute', width: W, top: outro ? 120 : 210, textAlign: outro ? 'left' : 'center', left: outro ? -40 : 0, fontFamily: DISPLAY, fontWeight: TY ? TY.displayW : undefined, fontSize: outro ? 1050 : 1180, lineHeight: 1,
        color: 'transparent', WebkitTextStroke: `4px rgba(${TH.stroke},${0.42 * numK})`, transform: `translateY(${(1 - numK) * 80 - drift}px) scale(${0.94 + 0.06 * numK})`}}>{sg.num}</div>
      {/* team identity (official mark, uniform scale only) */}
      {sg.logo ? <Img src={staticFile(sg.logo)} style={{position: 'absolute', width: outro ? 230 : 880, height: outro ? 230 : 880, left: outro ? 70 : W / 2 - 440, top: outro ? 150 : 470 + drift * 0.5,
        opacity: logoK * (outro ? 1 : interpolate(cutK, [0, 1], [1, 0.9])), transform: `scale(${0.82 + 0.18 * logoK})`, filter: `drop-shadow(0 12px 40px rgba(0,0,0,0.45))`}} /> : null}
      {/* foreground cut-out: mask reveal (bottom -> top) + parallax + light sweep clipped to the silhouette */}
      <div style={{position: 'absolute', left: cutX, top: cutY + (1 - cutK) * 90 - drift * 1.6, width: cutW, height: cutH, clipPath: `inset(${(1 - cutK) * 100}% 0 0 0)`}}>
        <Img src={staticFile(sg.cutout)} style={{width: '100%', height: '100%', filter: 'drop-shadow(0 30px 60px rgba(0,0,0,0.55)) contrast(1.05)'}} />
        {cutK > 0.02 && cutK < 0.98 ? <div style={{position: 'absolute', left: -60, right: -60, top: `${(1 - cutK) * 100}%`, height: 4, background: TH.accent, boxShadow: `0 0 24px 6px ${TH.accent}`, opacity: 0.9}} /> : null}
        <div style={{position: 'absolute', inset: 0, WebkitMaskImage: maskUrl, WebkitMaskSize: '100% 100%', maskImage: maskUrl, maskSize: '100% 100%',
          background: `linear-gradient(105deg, transparent ${sweep * 100 - 14}%, rgba(255,255,255,0.55) ${sweep * 100}%, transparent ${sweep * 100 + 14}%)`}} />
      </div>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, transparent 62%, rgba(6,14,34,0.88) 100%)'}} />
      {sg.title ? (
        <div style={{position: 'absolute', top: 96, width: W, textAlign: 'center'}}>
          {sg.title.map((l, i) => (
            <div key={i} style={{overflow: 'hidden', height: 168}}>
              <div style={{fontFamily: DISPLAY, fontWeight: TY ? TY.displayW : undefined, fontSize: 156, lineHeight: 1.08, letterSpacing: 2, color: i === sg.title!.length - 1 ? TH.accent : PAL.white,
                transform: `translateY(${(1 - ease(t, (a.title ?? 0) + i * 0.12, (a.title ?? 0) + i * 0.12 + 0.35)) * 170}px)`, textShadow: '0 8px 30px rgba(0,0,0,0.5)'}}>{l}</div>
            </div>
          ))}
        </div>
      ) : null}
      {sg.name ? (
        <div style={{position: 'absolute', top: outro ? 410 : 1600, width: W, textAlign: outro ? 'left' : 'center', left: outro ? 74 : 0, opacity: nameK, transform: `translateY(${(1 - nameK) * 24}px)`}}>
          {sg.kicker ? <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 26, letterSpacing: 10, color: TH.accent, marginBottom: 10}}>{sg.kicker}</div> : null}
          <div style={{fontFamily: BODY, fontWeight: 800, fontSize: outro ? 34 : 40, letterSpacing: 16 - 6 * nameK + 6, color: PAL.white}}>{sg.name}</div>
        </div>
      ) : null}
      {sg.lines ? (
        <div style={{position: 'absolute', top: 1150, left: 0, width: W, textAlign: 'center'}}>
          {sg.lines.map((l, i) => (
            <div key={i} style={{overflow: 'hidden', height: 146}}>
              <div style={{fontFamily: DISPLAY, fontWeight: TY ? TY.displayW : undefined, fontSize: 128, lineHeight: 1.12, color: i === sg.lines!.length - 1 ? TH.accent : PAL.white, transform: `translateY(${(1 - linesK(i)) * 150}px)`, textShadow: '0 8px 30px rgba(0,0,0,0.55)'}}>{l}</div>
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


// ---------------------------------------------------------------- photographs (EP02): Ken Burns cover, editorial press page, isolation
const Grain: React.FC<{o: number; seed: number}> = ({o, seed}) => (
  <svg width="100%" height="100%" style={{position: 'absolute', inset: 0, opacity: o, mixBlendMode: 'overlay', pointerEvents: 'none'}}>
    <filter id={`gr${seed}`}><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={seed} stitchTiles="stitch" /><feColorMatrix type="saturate" values="0" /></filter>
    <rect width="100%" height="100%" filter={`url(#gr${seed})`} />
  </svg>
);

const PhotoSeg: React.FC<{sg: Extract<Seg, {type: 'photo'}>; fps: number}> = ({sg, fps}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const t = sg.from + f / fps;
  const st = sg.style ?? 'cover';
  // picture box: cover = whole frame; press = printed block on the page; frame = whole photo, centred
  const box = st === 'cover' ? {x: 0, y: 0, w: W, h: H} : st === 'press' ? (sg.book ? {x: 64, y: 560, w: W - 128, h: 1000} : {x: 64, y: 520, w: W - 128, h: 860}) : {x: 0, y: (H - W * sg.srcH / sg.srcW) / 2, w: W, h: W * sg.srcH / sg.srcW};
  const z = kv(sg.zoom, t, 1);
  const base = Math.max(box.w / sg.srcW, box.h / sg.srcH);
  const s = base * z;
  const halfW = box.w / 2 / s, halfH = box.h / 2 / s;
  const cx = Math.max(halfW, Math.min(sg.srcW - halfW, kv(sg.cx, t, sg.srcW / 2)));
  const cy = Math.max(halfH, Math.min(sg.srcH - halfH, kv(sg.cy, t, sg.srcH / 2)));
  const left = box.w / 2 - cx * s, top = box.h / 2 - cy * s;
  const iso = sg.isolate;
  const isoK = iso ? interpolate(t, [iso.at, iso.at + 0.45], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)}) : 0;
  const mono = (sg.mono ?? 0) + isoK * 0.75;
  const img = (
    <div style={{position: 'absolute', left: box.x, top: box.y, width: box.w, height: box.h, overflow: 'hidden'}}>
      <Img src={staticFile(sg.src)} style={{position: 'absolute', left, top, width: sg.srcW * s, height: sg.srcH * s,
        filter: `grayscale(${Math.min(1, mono)}) contrast(1.06) brightness(${1 - isoK * (iso?.dim ?? 0.45)})`}} />
      {iso ? (
        <Img src={staticFile(iso.cutout)} style={{position: 'absolute', left: left + iso.x * s, top: top + iso.y * s, width: iso.w * s, height: iso.h * s, opacity: isoK,
          filter: `drop-shadow(0 0 ${18 * isoK}px rgba(255,255,255,${0.35 * isoK})) contrast(1.06)`}} />
      ) : null}
      {sg.grain ? <Grain o={sg.grain} seed={(f % 6) + 1} /> : null}
    </div>
  );
  if (st === 'press') {
    const hk = interpolate(t, [sg.from + 0.15, sg.from + 0.55], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
    return (
      <AbsoluteFill style={{background: '#ECE6D8', overflow: 'hidden'}}>
        <Grain o={sg.book ? 0.05 : 0.16} seed={3} />
        <div style={{position: 'absolute', top: 150, left: 64, right: 64, borderTop: '6px solid #111', borderBottom: '2px solid #111', padding: '14px 0', display: 'flex', justifyContent: 'space-between',
          fontFamily: BODY, fontWeight: 800, fontSize: 26, letterSpacing: 6, color: '#111'}}><span>{sg.kicker ?? ''}</span><span>{sg.date ?? ''}</span></div>
        <div style={{position: 'absolute', top: 236, left: 64, right: 64}}>
          {(sg.headline ?? []).map((l, i) => (
            <div key={i} style={{overflow: 'hidden', height: 128}}>
              <div style={{fontFamily: DISPLAY, fontWeight: TY ? TY.displayW : undefined, fontSize: 120, lineHeight: 1.06, color: i === 0 ? '#111' : TH.accent, transform: `translateY(${(1 - hk) * 130}px)`}}>{l}</div>
            </div>
          ))}
        </div>
        {img}
        <div style={{position: 'absolute', top: sg.book ? 1590 : 1400, left: 64, right: 64, height: 2, background: '#111'}} />
        {[0, 1, 2].map((c) => (
          <div key={c} style={{position: 'absolute', top: sg.book ? 1612 : 1426, left: 64 + c * ((W - 128) / 3), width: (W - 128) / 3 - 24}}>
            {(sg.book ? [0, 1, 2, 3] : [0, 1, 2, 3, 4, 5]).map((r) => <div key={r} style={{height: 10, margin: '12px 0', background: 'rgba(17,17,17,0.16)', width: r === 5 ? '60%' : '100%'}} />)}
          </div>
        ))}
        {sg.credit ? <div style={{position: 'absolute', top: box.y + box.h + 8, left: 64, fontFamily: BODY, fontSize: 17, color: 'rgba(17,17,17,0.6)'}}>{sg.credit}</div> : null}
        {sg.book ? (
          <>
            <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(0,0,0,0.38) 0%, rgba(0,0,0,0.10) 4%, transparent 9%, transparent 93%, rgba(0,0,0,0.12) 100%)'}} />
            <div style={{position: 'absolute', top: 1790, width: W, textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 24, letterSpacing: 6, color: 'rgba(17,17,17,0.55)'}}>
              {sg.book.chapter ? `${sg.book.chapter} · ` : ''}{sg.book.page}</div>
          </>
        ) : null}
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#050507'}}>
      {st === 'frame' ? <Backdrop t={t} /> : null}
      {img}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.5) 0%, transparent 20%, transparent 62%, rgba(0,0,0,0.7) 100%)'}} />
      {sg.shade?.all ? <AbsoluteFill style={{background: `rgba(6,14,32,${sg.shade.all})`}} /> : null}
      {sg.shade?.top ? <AbsoluteFill style={{background: `linear-gradient(180deg, rgba(6,14,32,${sg.shade.top}) 0%, rgba(6,14,32,${sg.shade.top * 0.8}) 16%, transparent 30%)`}} /> : null}
      {sg.credit ? <div style={{position: 'absolute', bottom: 16, right: 24, fontFamily: BODY, fontSize: 16, color: 'rgba(255,255,255,0.5)'}}>{sg.credit}</div> : null}
      {sg.tag ? <div style={{position: 'absolute', top: 54, width: W, textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 21, letterSpacing: 3, color: 'rgba(255,255,255,0.72)'}}>{sg.tag}</div> : null}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- E2AOffBallMovementTrail (screen space): a court-line path drawn
// progressively across the composition (hook: the trajectory that becomes the title); dots = screeners
export type Trail = {from: number; to: number; draw: [number, number]; pts: [number, number][]; color?: string; width?: number; dots?: [number, number][]};
const TrailL: React.FC<{tr: Trail; t: number; W: number; H: number}> = ({tr, t, W, H}) => {
  const k = interpolate(t, tr.draw, [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  const o = ramp(t, tr.from, tr.to, 0.12, 0.25);
  const d = tr.pts.map((p, i) => (i === 0 ? `M${p[0]},${p[1]}` : `L${p[0]},${p[1]}`)).join(' ');
  let L = 0;
  for (let i = 1; i < tr.pts.length; i++) L += Math.hypot(tr.pts[i][0] - tr.pts[i - 1][0], tr.pts[i][1] - tr.pts[i - 1][1]);
  const col = tr.color ?? TH.accent;
  return (
    <svg width={W} height={H} style={{position: 'absolute', inset: 0, opacity: o}}>
      {(tr.dots ?? []).map((p, i) => <circle key={i} cx={p[0]} cy={p[1]} r={26} fill="none" stroke="rgba(255,255,255,0.85)" strokeWidth={5} opacity={interpolate(t, [tr.draw[0] - 0.2 + i * 0.12, tr.draw[0] + i * 0.12], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />)}
      <path d={d} fill="none" stroke={col} strokeWidth={tr.width ?? 14} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={L} strokeDashoffset={L * (1 - k)} style={{filter: `drop-shadow(0 0 14px ${col})`}} />
    </svg>
  );
};

// ---------------------------------------------------------------- overlays
const Subs: React.FC<{subs: Sub[]; t: number; y: number; size?: number; weight?: number; rise?: boolean}> = ({subs, t, y, size, weight, rise}) => {
  const s = subs.find((x) => t >= x.from && t < x.to);
  if (!s) return null;
  const o = ramp(t, s.from, s.to, 0.1, 0.1);
  const dy = rise ? interpolate(t, [s.from, s.from + 0.18], [10, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)}) : 0;
  return (
    <div style={{position: 'absolute', top: y + dy, left: 80, right: 80, textAlign: 'center', fontFamily: BODY, fontWeight: weight ?? 600, fontSize: size ?? 50, lineHeight: 1.22, color: PAL.white, opacity: o,
      textShadow: '0 2px 10px rgba(0,0,0,0.55), 0 0 2px rgba(0,0,0,0.6)'}}>{s.text}</div>
  );
};

const EmphL: React.FC<{e: Emph; t: number}> = ({e, t}) => {
  const k = interpolate(t, [e.from, e.from + 0.28], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const o = ramp(t, e.from, e.to, 0.05, 0.18);
  const mode = e.mode ?? 'mask';
  return (
    <div style={{position: 'absolute', top: e.y ?? 1360, width: '100%', textAlign: 'center', opacity: o, overflow: mode === 'mask' ? 'hidden' : undefined, height: (e.size ?? 120) * 1.25}}>
      <div style={{fontFamily: DISPLAY, fontWeight: TY ? TY.displayW : undefined, fontSize: e.size ?? 120, lineHeight: 1.18, color: e.tone === 'yellow' ? TH.accent : PAL.white,
        letterSpacing: mode === 'track' ? 30 - 26 * k : 2, transform: mode === 'mask' ? `translateY(${(1 - k) * (e.size ?? 120) * 1.2}px)` : `scale(${1.08 - 0.08 * k})`,
        textShadow: '0 6px 26px rgba(0,0,0,0.55)'}}>{e.text}</div>
    </div>
  );
};

const TitleL: React.FC<{ti: Title; t: number}> = ({ti, t}) => {
  const o = ramp(t, ti.from, ti.to, 0.05, 0.2);
  return (
    <div style={{position: 'absolute', top: ti.y ?? 210, left: 70, right: 70, opacity: o}}>
      {ti.kicker ? <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 28, letterSpacing: 9, color: TH.accent, marginBottom: 10}}>{ti.kicker}</div> : null}
      {ti.lines.map((l, i) => {
        const k = interpolate(t, [ti.from + i * 0.1, ti.from + i * 0.1 + 0.32], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
        return (
          <div key={i} style={{overflow: 'hidden', height: (ti.size ?? 110) * 1.1}}>
            <div style={{fontFamily: DISPLAY, fontWeight: TY ? TY.displayW : undefined, fontSize: ti.size ?? 110, lineHeight: 1.1, color: ti.accent?.includes(i) ? TH.accent : PAL.white, transform: `translateY(${(1 - k) * 120}px)`, textShadow: '0 6px 26px rgba(0,0,0,0.5)'}}>{l}</div>
          </div>
        );
      })}
      <div style={{height: 4, width: 150 * interpolate(t, [ti.from + 0.2, ti.from + 0.6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}), background: TH.accent, marginTop: 12}} />
    </div>
  );
};

const ChipL: React.FC<{c: Chip; t: number}> = ({c, t}) => {
  const o = ramp(t, c.from, c.to, 0.15, 0.15);
  const k = interpolate(t, [c.from, c.from + 0.3], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  return (
    <div style={{position: 'absolute', top: c.y ?? 250, width: '100%', textAlign: 'center', opacity: o, transform: `translateY(${(1 - k) * 14}px)`}}>
      <span style={{fontFamily: BODY, fontWeight: 800, fontSize: c.size ?? 34, letterSpacing: 7, color: PAL.white, textShadow: '0 2px 12px rgba(0,0,0,0.6)',
        ...(c.plate ? {display: 'inline-block', background: 'rgba(11,28,61,0.82)', padding: '12px 30px 12px 24px', borderRadius: 8, borderLeft: `5px solid ${TH.accent}`} : {})}}>
        {c.index ? <span style={{color: TH.accent, marginRight: 18}}>{c.index}</span> : null}{c.text}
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
        if (m.type === 'poly') {
          const ks = m.keys;
          let V = ks[0][1];
          if (t >= ks[ks.length - 1][0]) V = ks[ks.length - 1][1];
          else for (let q = 0; q < ks.length - 1; q++) if (t >= ks[q][0] && t < ks[q + 1][0]) {
            const u = (t - ks[q][0]) / (ks[q + 1][0] - ks[q][0]);
            V = ks[q][1].map((p, j) => [p[0] + (ks[q + 1][1][j][0] - p[0]) * u, p[1] + (ks[q + 1][1][j][1] - p[1]) * u] as [number, number]);
          }
          const S = V.map(([x, y]) => P(x, y));
          const n = S.length, dr = m.draw ?? 0.9, col = m.color ?? PAL.white;
          const els: React.ReactNode[] = [];
          for (let e = 0; e < n; e++) {
            const u = interpolate(t, [m.from + (dr / n) * e, m.from + (dr / n) * (e + 1)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
            if (u <= 0) continue;
            const [x1, y1] = S[e], [x2, y2] = S[(e + 1) % n];
            els.push(<line key={`e${e}`} x1={x1} y1={y1} x2={x1 + (x2 - x1) * u} y2={y1 + (y2 - y1) * u} stroke={col} strokeWidth={m.width ?? 4} strokeLinecap="round" />);
          }
          const fu = interpolate(t, [m.from + dr, m.from + dr + 0.35], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
          return (
            <g key={i} opacity={o}>
              {fu > 0 ? <polygon points={S.map((p) => p.join(',')).join(' ')} fill={col} fillOpacity={(m.fill ?? 0.1) * fu} /> : null}
              {els}
              {S.map(([x, y], j) => {
                const u = interpolate(t, [m.from + (dr / n) * j, m.from + (dr / n) * j + 0.25], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
                return u > 0 ? (
                  <g key={`n${j}`} opacity={u}>
                    <ellipse cx={x} cy={y} rx={22} ry={9} fill="none" stroke={col} strokeWidth={3} />
                    {m.labels && m.labels[j] ? <text x={x} y={y + 44} textAnchor="middle" fontFamily={BODY} fontWeight={700} fontSize={24} letterSpacing={3} fill={PAL.white} style={{paintOrder: 'stroke'}} stroke="rgba(0,0,0,0.5)" strokeWidth={4}>{m.labels[j]}</text> : null}
                  </g>
                ) : null;
              })}
            </g>
          );
        }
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
          const col = m.type === 'window' ? '#43F06A' : m.color ?? TH.accent;
          return (
            <g key={i} opacity={o}>
              {m.type === 'window' ? <ellipse cx={x} cy={y} rx={r} ry={r * 0.42} fill="url(#win)" stroke="#7CFFB0" strokeOpacity={0.75} strokeWidth={3} strokeDasharray="14 10" /> : null}
              {m.type === 'ring' ? <ellipse cx={x} cy={y} rx={r} ry={r * 0.4} fill="none" stroke={col} strokeWidth={m.thin ? 3 : 6} style={m.thin ? undefined : {filter: `drop-shadow(0 0 8px ${col})`}} /> : null}
              {m.label ? <text x={x + ((m as {labelDx?: number}).labelDx ?? 0)} y={y + (m.labelDy ?? (m.type === 'window' ? r * 0.42 + 56 : 62))} textAnchor="middle" fontFamily={BODY} fontWeight={m.type === 'ring' && m.thin ? 700 : 800} fontSize={m.type === 'ring' && m.thin ? 28 : 30} letterSpacing={m.type === 'ring' && m.thin ? 3 : 4} fill={PAL.white} style={{paintOrder: 'stroke'}} stroke={m.type === 'ring' && m.thin ? 'rgba(0,0,0,0.35)' : 'rgba(0,0,0,0.55)'} strokeWidth={m.type === 'ring' && m.thin ? 3 : 5}>{m.label}</text> : null}
            </g>
          );
        }
        if (m.type === 'track' || m.type === 'ptrail' || m.type === 'ballArc') {
          const ks = m.keys;
          const at = (tt: number): [number, number] => {
            if (tt <= ks[0][0]) return [ks[0][1], ks[0][2]];
            for (let q = 0; q < ks.length - 1; q++) if (tt >= ks[q][0] && tt <= ks[q + 1][0]) {
              const u = (tt - ks[q][0]) / Math.max(1e-6, ks[q + 1][0] - ks[q][0]);
              return [ks[q][1] + (ks[q + 1][1] - ks[q][1]) * u, ks[q][2] + (ks[q + 1][2] - ks[q][2]) * u];
            }
            return [ks[ks.length - 1][1], ks[ks.length - 1][2]];
          };
          const col = m.color ?? PAL.white;
          if (m.type === 'track') {
            const [x, y] = P(...at(t));
            const r = (m.r ?? 46) * Math.min(1.25, mp.s) * (0.6 + 0.4 * k);
            const br = ((m.bar ?? 0) * Math.PI) / 180;
            return (
              <g key={i} opacity={o}>
                <ellipse cx={x} cy={y} rx={r} ry={r * 0.36} fill={col} fillOpacity={0.14} stroke={col} strokeWidth={4} style={{filter: `drop-shadow(0 0 6px ${col})`}} />
                {m.bar !== undefined ? <line x1={x - Math.cos(br) * r * 1.3} y1={y - Math.sin(br) * r * 0.5} x2={x + Math.cos(br) * r * 1.3} y2={y + Math.sin(br) * r * 0.5} stroke={col} strokeWidth={8} strokeLinecap="round" /> : null}
                {m.label ? <text x={x} y={y + (m.labelDy ?? 52)} textAnchor="middle" fontFamily={BODY} fontWeight={800} fontSize={28} letterSpacing={3} fill={PAL.white} style={{paintOrder: 'stroke'}} stroke="rgba(0,0,0,0.6)" strokeWidth={5}>{m.label}</text> : null}
              </g>
            );
          }
          // trail: samples from max(from, t - tail) to t (only what already happened)
          const t0 = Math.max(ks[0][0], m.tail ? t - m.tail : ks[0][0]);
          const t1 = Math.min(t, ks[ks.length - 1][0]);
          if (t1 <= t0) return null;
          const N = 24, pts: number[][] = [];
          for (let q = 0; q <= N; q++) pts.push(P(...at(t0 + ((t1 - t0) * q) / N)));
          const w = m.width ?? (m.type === 'ballArc' ? 5 : 9);
          return (
            <g key={i} opacity={o}>
              {pts.slice(1).map((p2, q) => (
                <line key={q} x1={pts[q][0]} y1={pts[q][1]} x2={p2[0]} y2={p2[1]} stroke={col} strokeWidth={w} strokeLinecap="round"
                  strokeOpacity={0.25 + 0.75 * (q / N)} strokeDasharray={m.type === 'ballArc' ? '2 12' : undefined} />
              ))}
              {m.type === 'ptrail' ? <circle cx={pts[N][0]} cy={pts[N][1]} r={w * 0.9} fill={col} /> : null}
            </g>
          );
        }
        if (m.type === 'bar') {
          const [x1, y1] = P(m.x1, m.y1);
          const [x2, y2] = P(m.x2, m.y2);
          const col = m.color ?? TH.accent;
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
  TH = {...DEFAULT_THEME, ...(p.theme ?? {})};
  TY = p.typo ? TYPO[p.typo] : null;
  DISPLAY = TY ? TY.display : DISPLAY0;
  BODY = TY ? TY.label : BODY0;
  const real = p.previewAll || p.segs.find((s) => s.type === 'video' && t >= s.from && t < s.to);
  return (
    <AbsoluteFill style={{background: PAL.navy}}>
      {p.segs.map((sg, i) => {
        const a = Math.round(sg.from * fps), n = Math.max(1, Math.round(sg.to * fps) - a);
        return (
          <Sequence key={i} from={a} durationInFrames={n} premountFor={fps}>
            <EnterWrap enter={(sg as {enter?: Enter}).enter} t={t} from={sg.from}>
            {sg.type === 'video' ? <VideoSeg sg={sg} fps={fps} /> : sg.type === 'plate' ? <PlateSeg sg={sg} fps={fps} /> : sg.type === 'photo' ? <PhotoSeg sg={sg} fps={fps} />
              : sg.type === 'still' ? <StillSeg sg={sg} fps={fps} ty={TY ?? TYPO.B} /> : sg.type === 'panels' ? <PanelsSeg sg={sg} fps={fps} />
              : sg.type === 'poster' ? <PosterSeg sg={sg} fps={fps} ty={TY ?? TYPO.B} accent={TH.accent} /> : sg.type === 'legacy' ? <LegacySeg sg={sg} fps={fps} ty={TY ?? TYPO.B} accent={TH.accent} /> : <HeroSeg sg={sg} fps={fps} />}
            </EnterWrap>
          </Sequence>
        );
      })}
      <MarksL marks={p.marks ?? []} segs={p.segs} t={t} W={W} H={H} />
      {(p.trails ?? []).map((tr, i) => (t >= tr.from && t < tr.to ? <TrailL key={i} tr={tr} t={t} W={W} H={H} /> : null))}
      {(p.chips ?? []).map((c, i) => (t >= c.from && t < c.to ? <ChipL key={i} c={c} t={t} /> : null))}
      {(p.titles ?? []).map((ti, i) => (t >= ti.from && t < ti.to ? <TitleL key={i} ti={ti} t={t} /> : null))}
      {(p.emph ?? []).map((e, i) => (t >= e.from && t < e.to ? <EmphL key={i} e={e} t={t} /> : null))}
      {(p.bars ?? []).map((b, i) => {
        if (t < b.from || t >= b.to) return null;
        const k = ramp(t, b.from, b.to, 0.2, 0.2) * (b.h ?? 150);
        return <React.Fragment key={i}><div style={{position: 'absolute', top: 0, left: 0, width: W, height: k, background: '#000'}} /><div style={{position: 'absolute', bottom: 0, left: 0, width: W, height: k, background: '#000'}} /></React.Fragment>;
      })}
      {p.subsV4 ? <SubsV4 subs={p.subsV4} t={t} y={p.subY ?? 1400} ty={TY ?? TYPO.B} size={p.subSize} /> : <Subs subs={p.subs ?? []} t={t} y={p.subY ?? 1420} size={p.subSize} weight={p.subWeight} rise={p.subRise} />}
      {(p.stamps ?? []).map((st, i) => (t >= st.from && t < st.to ? <Img key={i} src={staticFile(st.src)} style={{position: 'absolute', left: st.x, top: st.y, width: st.w, opacity: ramp(t, st.from, st.to, 0.3, 0.2)}} /> : null))}
      <IrisL iris={p.iris ?? []} t={t} W={W} />
      {(p.flashes ?? []).map((fl, i) => {
        const d = fl.dur ?? 0.22;
        if (t < fl.t || t >= fl.t + d) return null;
        return <AbsoluteFill key={i} style={{background: '#fff', opacity: (fl.o ?? 0.55) * (1 - (t - fl.t) / d), pointerEvents: 'none'}} />;
      })}
      {p.previewTag && real ? <div style={{position: 'absolute', top: 18, width: W, textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 19, letterSpacing: 2, color: 'rgba(255,255,255,0.6)'}}>{p.previewTag}</div> : null}
    </AbsoluteFill>
  );
};

export const cinematicDuration = (p: Cinematic) => Math.round(p.duration * (p.fps ?? 30));
