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
import React from 'react';
import {AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '../../theme';
import type {Play} from '../../tactical/play.ts';
import {sample} from '../../tactical/play.ts';
import type {CamKey3} from '../../t3d/camera3d.ts';
import {camera3At} from '../../t3d/camera3d.ts';
import {makeProjector} from '../project3d';
import {toPx} from '../Board';
import {E2A} from '../brandkit';
import {MG, SHADOW} from '../mg/core';
import {PlayerHighlight, PlayerSpotlight} from '../mg2/focus';
import {CourtZone, DistanceIndicator, MovementArrow, PassLine} from '../mg2/court';
import {SlowMoTreatment, slowSource, zoomAmount} from '../mg2/time';
import {SportsLowerThird} from '../mg2/broadcast';
import {zoomTransform, zoomed} from '../mg2/core2';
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
  tone?: 'space' | 'neutral' | 'error'; path?: [number, number]; spot?: [number, number]; rM?: number; defenders?: string[]};
export type F2Text = {t0: number; t1: number; text: string};
export type F2Title = {t0: number; t1: number; title: string; kicker?: string};
export type F2Readout = {t0: number; t1: number; value: string; label: string; y?: number};
export type F2Card = {t0: number; t1: number; type: 'cinematic' | 'lower' | 'end'; title: string; kicker?: string; sub?: string};
export type Format2Props = {format: 'mind' | 'detail' | 'euro'; duration: number; play: Play; seq?: F2Seq; stills?: Record<string, F2Still>;
  segs: F2Seg[]; overlays: F2Overlay[]; subs: F2Text[]; titles: F2Title[]; readouts?: F2Readout[]; cards?: F2Card[]; clean?: boolean; tag?: string};

const W = 1080, H = 1920, FPS = 30;
const BOARD_TOP = Math.round((H - W * (14 / 15)) / 2);
/** board mapping in the SAME orientation as the 3D cameras (viewer behind the offence, basket up => court +x on screen LEFT).
 *  src/lab/Board.tsx draws +x on the right (a mirror of the 3D view), so mixing it with 3D plates would flip the players. */
export const boardPx = (size: number) => { const px = toPx(size); return (x: number, y: number): [number, number] => px(-x, y); };
const pad = (n: number, k = 3) => String(n).padStart(k, '0');

/** play time at comp time t inside a segment (slow segments: SlowMoTreatment's integer source-frame mapping) */
export const segPt = (s: F2Seg, t: number) => {
  if (s.slow) return s.pt0 + slowSource(Math.round((t - s.t0) * FPS), s.slow.rate) / FPS;
  if (s.t1 <= s.t0 || s.pt1 === s.pt0) return s.pt0;
  return s.pt0 + ((t - s.t0) / (s.t1 - s.t0)) * (s.pt1 - s.pt0);
};
export const seqFrame = (seq: F2Seq, pt: number) => Math.max(0, Math.min(seq.n - 1, Math.round((pt - seq.t0) * FPS)));
const seqSrc = (seq: F2Seq, i: number) => staticFile(`${seq.dir}/${(seq.pattern ?? 'f[frame].jpeg').replace('[frame]', pad(i))}`);

type Anchor = (id: string, z?: number) => Pt;
const anchorFor = (p: Format2Props, s: F2Seg, pt: number): Anchor => {
  const f = sample(p.play, pt);
  const posOf = (id: string): [number, number, number] => (id === 'ball' ? [f.ball.pos[0], f.ball.pos[1], f.ball.pos[2]] : [f.players[id].pos[0], f.players[id].pos[1], 0]);
  if (s.plate === 'board') {
    const px = boardPx(W);
    return (id, _z = 0) => { const q = posOf(id); const [x, y] = px(q[0], q[1]); return [x, y + BOARD_TOP]; };
  }
  const cams = s.plate === 'still' && s.still ? p.stills![s.still].cams : p.seq!.cams;
  const pr = makeProjector(camera3At(p.play, cams, pt, pt), W, H);
  return (id, z = 0) => { const q = posOf(id); const r = pr.project([q[0], q[1], id === 'ball' ? q[2] : z]); return [r.x, r.y]; };
};
const courtAnchor = (p: Format2Props, s: F2Seg, pt: number) => {
  if (s.plate === 'board') { const px = boardPx(W); return (x: number, y: number): Pt => { const [a, b] = px(x, y); return [a, b + BOARD_TOP]; }; }
  const cams = s.plate === 'still' && s.still ? p.stills![s.still].cams : p.seq!.cams;
  const pr = makeProjector(camera3At(p.play, cams, pt, pt), W, H);
  return (x: number, y: number): Pt => { const r = pr.project([x, y, 0]); return [r.x, r.y]; };
};

/** 2D board (same look as src/lab/Board.tsx: brand E2A, canonical sampler) in the 3D orientation (see boardPx) */
const BoardView: React.FC<{play: Play; t: number; size: number}> = ({play, t, size}) => {
  const b = E2A;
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
  if (s.plate === 'board') return (
    <AbsoluteFill style={{background: MG.navyDeep}}>
      <div style={{position: 'absolute', top: BOARD_TOP, left: 0}}><BoardView play={p.play} t={pt} size={W} /></div>
    </AbsoluteFill>
  );
  if (s.plate === 'still') return <Img src={staticFile(p.stills![s.still!].src)} style={{width: W, height: H}} />;
  return <Img src={seqSrc(p.seq!, seqFrame(p.seq!, pt))} style={{width: W, height: H}} />;
};
/** child of SlowMoTreatment: plays the sequence at normal speed from pt0 (SlowMoTreatment freezes it on its source frames) */
const SeqFromPt: React.FC<{p: Format2Props; s: F2Seg}> = ({p, s}) => {
  const f = useCurrentFrame();
  return <PlateAt p={p} s={s} pt={s.pt0 + f / FPS} />;
};

const Overlay: React.FC<{o: F2Overlay; A: Anchor; C: (x: number, y: number) => Pt; play: Play; pt: number; dur: number}> = ({o, A, C, play, pt, dur}) => {
  switch (o.kind) {
    case 'ring': return <PlayerHighlight at={A(o.a!)} team={o.team ?? 'O'} error={!!o.error} label={o.label} duration={dur} />;
    case 'spot': return <PlayerSpotlight at={A(o.a!)} label={o.label} team={o.team ?? 'O'} duration={dur} beam={false} />;
    case 'pass': return <PassLine from={A(o.a!, 1.3)} to={A(o.b!, 1.3)} defenders={(o.defenders ?? []).map((d) => A(d, 1.0))} label={o.label} at={0.15} flight={0.5} duration={dur} />;
    case 'dist': {
      const f = sample(play, pt);
      const m = Math.hypot(f.players[o.a!].pos[0] - f.players[o.b!].pos[0], f.players[o.a!].pos[1] - f.players[o.b!].pos[1]);
      return <DistanceIndicator a={A(o.a!)} b={A(o.b!)} metres={() => m} tone={o.tone ?? 'space'} label={o.label} duration={dur} />;
    }
    case 'arrow': {
      const [p0, p1] = o.path ?? [pt, pt + 1];
      const pts: Pt[] = [];
      for (let i = 0; i <= 12; i++) { const q = sample(play, p0 + ((p1 - p0) * i) / 12).players[o.a!].pos; pts.push(C(q[0], q[1])); }
      return <MovementArrow points={pts} kind="relocate" label={o.label} at={0.1} draw={0.8} duration={dur} />;
    }
    case 'zone': {
      const c = C(o.spot![0], o.spot![1]);
      const r = o.rM ?? 1.2;
      const ex = C(o.spot![0] + r, o.spot![1]), ey = C(o.spot![0], o.spot![1] + r);
      return <CourtZone shape={{kind: 'ellipse', c, rx: Math.max(40, Math.hypot(ex[0] - c[0], ex[1] - c[1])), ry: Math.max(26, Math.hypot(ey[0] - c[0], ey[1] - c[1]))}}
        style={o.error ? 'fill' : 'hatch'} color={o.error ? MG.red : MG.gold} label={o.label} duration={dur} />;
    }
    default: return null;
  }
};

const Sub: React.FC<{text: string; a: number}> = ({text, a}) => (
  <div style={{position: 'absolute', left: 80, right: 140, top: 1290, textAlign: 'center', fontFamily: MG.body, fontWeight: 600, fontSize: 56,
    lineHeight: 1.18, color: MG.soft, textShadow: SHADOW, opacity: a}}>{text}</div>
);
const Title: React.FC<{t: F2Title; a: number}> = ({t, a}) => (
  <div style={{position: 'absolute', left: 70, right: 160, top: 250, opacity: a}}>
    {t.kicker ? <div style={{fontFamily: MG.body, fontWeight: 900, fontSize: 30, letterSpacing: 6, color: MG.gold, textShadow: SHADOW}}>{t.kicker}</div> : null}
    <div style={{fontFamily: MG.display, fontSize: 92, lineHeight: 1.0, color: MG.white, textTransform: 'uppercase', textShadow: SHADOW, marginTop: 6}}>{t.title}</div>
  </div>
);
const Readout: React.FC<{r: F2Readout; a: number}> = ({r, a}) => (
  <div style={{position: 'absolute', left: 70, top: r.y ?? 470, opacity: a, display: 'flex', alignItems: 'baseline', gap: 18}}>
    <span style={{fontFamily: MG.display, fontSize: 110, color: MG.white, textShadow: SHADOW}}>{r.value}</span>
    <span style={{fontFamily: MG.body, fontWeight: 800, fontSize: 34, letterSpacing: 3, color: MG.white, textShadow: SHADOW, maxWidth: 520}}>{r.label}</span>
  </div>
);
/** opening card: Anton title that WRAPS (mg CinematicTitle is nowrap at 104 px and clips long format names in 9:16) */
const OpenCard: React.FC<{c: F2Card; t: number}> = ({c, t}) => {
  const k = (x: number) => Math.max(0, Math.min(1, (t - c.t0 - x) / 0.35));
  const out = Math.max(0, Math.min(1, (c.t1 - t) / 0.25));
  return (
    <div style={{position: 'absolute', left: 70, right: 150, top: 640, opacity: out}}>
      {c.kicker ? <div style={{fontFamily: MG.body, fontWeight: 700, fontSize: 30, letterSpacing: 8, color: MG.gold, opacity: k(0), textShadow: SHADOW}}>{c.kicker}</div> : null}
      <div style={{fontFamily: MG.display, fontSize: 112, lineHeight: 1.02, color: MG.white, textTransform: 'uppercase', marginTop: 14, opacity: k(0.1),
        transform: `translateY(${(1 - k(0.1)) * 30}px)`, textShadow: '0 4px 30px rgba(0,0,0,0.6)'}}>{c.title}</div>
      <div style={{width: 160 * k(0.3), height: 6, background: MG.gold, marginTop: 26}} />
      {c.sub ? <div style={{fontFamily: MG.body, fontWeight: 500, fontSize: 42, color: MG.soft, marginTop: 24, opacity: k(0.5), textShadow: SHADOW}}>{c.sub}</div> : null}
    </div>
  );
};
const fade = (t: number, a: number, b: number, k = 0.1) => Math.max(0, Math.min(1, (t - a) / k, (b - t) / k));

export const Format2: React.FC<Format2Props> = (p) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const s = p.segs.find((x) => t >= x.t0 && t < x.t1) ?? p.segs[p.segs.length - 1];
  const pt = segPt(s, t);
  const A = anchorFor(p, s, pt);
  const C = courtAnchor(p, s, pt);
  // 2D camera of the composite (plate + overlays together, so anchors stay glued): tactical zoom or a slow push (Ken Burns)
  let tr = {s: 1, tx: 0, ty: 0};
  if (s.zoom) {
    const z = zoomAmount(t - s.t0, s.zoom.at, s.zoom.zin ?? 0.5, s.zoom.hold, s.zoom.zout ?? 0.5);
    tr = zoomTransform(A(s.zoom.focus), 1 + (Math.min(1.35, s.zoom.scale) - 1) * z, W, H);
  } else if (s.push) {
    const k = (t - s.t0) / Math.max(0.1, s.t1 - s.t0);
    tr = zoomTransform(A(s.push.focus), 1 + (Math.min(1.08, s.push.scale) - 1) * k * k * (3 - 2 * k), W, H);
  }
  const ovs = p.overlays.filter((o) => t >= o.t0 && t < o.t1);
  const layerA = s.layerStill ? fade(t, s.layerIn ?? s.t0, s.layerOut ?? s.t1, 0.3) : 0;
  const plate = s.slow
    ? <Sequence from={Math.round(s.t0 * fps)} durationInFrames={Math.max(1, Math.round((s.t1 - s.t0) * fps))} layout="none">
        <SlowMoTreatment rate={s.slow.rate} tag={s.slow.tag} duration={s.t1 - s.t0} echo={1} bars={false}><SeqFromPt p={p} s={s} /></SlowMoTreatment>
      </Sequence>
    : <PlateAt p={p} s={s} pt={pt} />;
  return (
    <AbsoluteFill style={{background: MG.navyDeep, overflow: 'hidden'}}>
      <AbsoluteFill style={{transformOrigin: '0 0', transform: `translate(${tr.tx}px, ${tr.ty}px) scale(${tr.s})`}}>
        {plate}
        {layerA > 0 ? <Img src={staticFile(p.stills![s.layerStill!].src)} style={{position: 'absolute', inset: 0, width: W, height: H, opacity: layerA}} /> : null}
        {s.dim ? <AbsoluteFill style={{background: `rgba(6,15,34,${s.dim})`}} /> : null}
        {ovs.map((o) => (
          <Sequence key={`${o.kind}:${o.a ?? ''}:${o.b ?? ''}:${o.t0}`} from={Math.round(o.t0 * fps)} durationInFrames={Math.max(1, Math.round((o.t1 - o.t0) * fps))} layout="none">
            <AbsoluteFill><Overlay o={o} A={A} C={C} play={p.play} pt={pt} dur={o.t1 - o.t0} /></AbsoluteFill>
          </Sequence>
        ))}
      </AbsoluteFill>
      {s.zoom && tr.s > 1.02 ? (() => { const sp = zoomed(A(s.zoom.focus), tr); const R = 150; return (
        <svg width={W} height={H} style={{position: 'absolute', inset: 0, opacity: Math.min(1, (tr.s - 1) * 4)}}>
          {[[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([dx, dy], i) => <path key={i} d={`M${sp[0] + dx * R},${sp[1] + dy * R - dy * 36} L${sp[0] + dx * R},${sp[1] + dy * R} L${sp[0] + dx * R - dx * 36},${sp[1] + dy * R}`} fill="none" stroke={MG.gold} strokeWidth={6} strokeLinecap="round" />)}
        </svg>); })() : null}
      {s.freezeTag && !p.clean ? <div style={{position: 'absolute', right: 170, top: 200, fontFamily: MG.body, fontWeight: 900, fontSize: 28, letterSpacing: 5, color: MG.navy,
        background: MG.gold, padding: '4px 12px', borderRadius: 6, opacity: fade(t, s.t0, s.t1, 0.15)}}>{s.freezeTag}</div> : null}
      {s.flash && t - s.t0 < 4 / fps ? <AbsoluteFill style={{background: MG.white, opacity: 0.45 * (1 - (t - s.t0) * fps / 4)}} /> : null}
      {/* scene grade under the subtitle zone (plate grade, in master AND clean; not a subtitle box) */}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(6,15,34,0) 56%, rgba(6,15,34,0.55) 66%, rgba(6,15,34,0.6) 82%, rgba(6,15,34,0.2) 100%)'}} />
      {/* end card background + logo stay in the CLEAN twin too (only text is removed) */}
      {(p.cards ?? []).filter((c) => c.type === 'end' && t >= c.t0 && t < c.t1).map((c) => (
        <AbsoluteFill key={`endbg${c.t0}`} style={{background: `rgba(6,15,34,${0.86 * fade(t, c.t0, c.t1 + 1, 0.3)})`, alignItems: 'center', justifyContent: 'center'}}>
          <Img src={staticFile('brand/e2a-logo-2026.png')} style={{width: 420, marginTop: -160, opacity: fade(t, c.t0, c.t1 + 1, 0.3)}} />
        </AbsoluteFill>
      ))}
      {!p.clean && (p.cards ?? []).filter((c) => t >= c.t0 && t < c.t1).map((c) => (
        <Sequence key={`card${c.t0}`} from={Math.round(c.t0 * fps)} durationInFrames={Math.round((c.t1 - c.t0) * fps)} layout="none">
          <AbsoluteFill>
            {c.type === 'cinematic' ? <OpenCard c={c} t={t} /> : null}
            {c.type === 'lower' ? <SportsLowerThird variant="topic" kicker={c.kicker} title={c.title} sub={c.sub} duration={c.t1 - c.t0} y={800} /> : null}
            {c.type === 'end' ? (
              <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'column', paddingTop: 300}}>
                <div style={{fontFamily: MG.display, fontSize: 70, color: MG.white, marginTop: 40, opacity: fade(t, c.t0 + 0.2, c.t1 + 1, 0.3)}}>{c.title}</div>
                {c.sub ? <div style={{fontFamily: MG.body, fontWeight: 700, fontSize: 34, letterSpacing: 6, color: MG.gold, marginTop: 14, opacity: fade(t, c.t0 + 0.3, c.t1 + 1, 0.3)}}>{c.sub}</div> : null}
              </AbsoluteFill>
            ) : null}
          </AbsoluteFill>
        </Sequence>
      ))}
      {!p.clean && p.titles.filter((x) => t >= x.t0 && t < x.t1).map((x) => <Title key={`t${x.t0}`} t={x} a={fade(t, x.t0, x.t1, 0.12)} />)}
      {!p.clean && (p.readouts ?? []).filter((x) => t >= x.t0 && t < x.t1).map((x) => <Readout key={`r${x.t0}`} r={x} a={fade(t, x.t0, x.t1, 0.12)} />)}
      {!p.clean && p.subs.filter((x) => t >= x.t0 && t < x.t1).map((x) => <Sub key={`s${x.t0}`} text={x.text} a={fade(t, x.t0, x.t1, 0.1)} />)}
      {p.tag && !p.clean ? <div style={{position: 'absolute', left: 70, bottom: 300, fontFamily: MG.body, fontWeight: 700, fontSize: 24, letterSpacing: 4, color: 'rgba(255,255,255,0.7)'}}>{p.tag}</div> : null}
    </AbsoluteFill>
  );
};
