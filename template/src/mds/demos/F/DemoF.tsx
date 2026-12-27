// MDS DEMO F — E2A Learn clarity demo (Learn profile, 16:9 1920x1080). Sequential, never split-screen:
//   card "BEFORE" -> original span untouched (E2AL-004 V7 master 52.0-66.0 s) -> card "AFTER" -> the SAME span (same
//   picture, same audio) with the MDS Learn layer on top: chapter label, ONE key-concept title (ty.lockup), learn
//   subtitles (sb.educational, 16:9, one-line groups placed in the only clean band), ONE tactical overlay
//   (tc.distance-ruler) anchored to the play data through the master's own camera. A second one (tc.passing-lane,
//   'between the ball and the roller') was tried and dropped: its CLOSED label collided with the master's own
//   '2 v 2: BALL + ROLLER' label and the closed corridor is invisible on light hardwood (clarity > framework).
// The play is never altered: overlays read drop-good positions at the master's play time and project them with the
// master's orbit camera (data/demoF.json, built by prep_demoF.py).
import React from 'react';
import {AbsoluteFill, Audio, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {C, DUR, FONT, TRACK} from '../../core/tokens';
import {ramp} from '../../core/motion';
import {Logo} from '../../core/primitives';
import {Lockup} from '../../type';
import {SubtitleTrack, SubsData, SubPosition} from '../../subs/SubtitleTrack';
import {SUB_STYLES} from '../../subs/styles';
import {TacticalStage, makeSpace, BranchData, Pt} from '../../tactical/space';
import {DistanceRuler} from '../../tactical/overlays';
import data from './data/demoF.json';

export const DEMO_F_VIDEO = 'mds/demos/F/e2al004_v7_52-66.mp4';
export const DEMO_F_AUDIO = 'mds/demos/F/e2al004_v7_52-66.wav';
const SPAN = 420; // 14.0 s
const CARD = 36; // 1.2 s
export const DEMO_F_FRAMES = CARD + SPAN + CARD + SPAN;
const W = 1920, H = 1080;

type Orbit = {target: number[]; dist: number; pitch: number; yaw: number; fov: number};
/** t3d/camera3d.ts toCam + pinhole projection; court x is mirrored on screen (verified on master frames, <= 3 px). */
const projector = (o: Orbit) => {
  const p = (o.pitch * Math.PI) / 180, yw = (o.yaw * Math.PI) / 180;
  const bx = -Math.sin(yw), by = Math.cos(yw);
  const t = o.target;
  const pos = [t[0] + o.dist * Math.sin(p) * bx, t[1] + o.dist * Math.sin(p) * by, t[2] + o.dist * Math.cos(p)];
  const nrm = (v: number[]) => { const n = Math.hypot(v[0], v[1], v[2]); return v.map((x) => x / n); };
  const f = nrm([t[0] - pos[0], t[1] - pos[1], t[2] - pos[2]]);
  const r = nrm([f[1], -f[0], 0]); // f x up(0,0,1)
  const u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]];
  const fpx = H / 2 / Math.tan((o.fov * Math.PI) / 360);
  return (x: number, y: number, z = 0): Pt => {
    const v = [-x - pos[0], y - pos[1], z - pos[2]];
    const xc = v[0] * r[0] + v[1] * r[1] + v[2] * r[2], yc = v[0] * u[0] + v[1] * u[1] + v[2] * u[2], zc = v[0] * f[0] + v[1] * f[1] + v[2] * f[2];
    return [W / 2 + (fpx * xc) / zc, H / 2 - (fpx * yc) / zc];
  };
};

// learn subtitle look: sb.educational, owner minimal rule kept (white, no plate, no coloured / underlined words);
// deeper soft shadow because the band sits on light hardwood
const LEARN_SUB = {...SUB_STYLES.educational, emphasis: 'none' as const, shadow: '0 1px 3px rgba(0,0,0,0.8), 0 2px 12px rgba(0,0,0,0.6), 0 0 28px rgba(6,17,42,0.45)'};

const sec = (s: number) => Math.round(s * 30);
// narration anchors inside the span (seconds from 52.0, from data.words)
const CUE = {
  concept: [sec(1.3), sec(7.7)], // "The screener's defender stays below the screen. The ball handler's defender fights over the top, and chases from behind."
  ruler: [sec(11.36), sec(13.7)], // "until his teammate recovers."
};

const PhaseTag: React.FC<{text: 'BEFORE' | 'AFTER'}> = ({text}) => (
  <div style={{position: 'absolute', right: 60, top: 12, zIndex: 80}}>
    <span style={{fontFamily: FONT.sub, fontWeight: 700, fontSize: 22, letterSpacing: TRACK.label, color: text === 'AFTER' ? C.navy : C.white,
      background: text === 'AFTER' ? C.gold : 'rgba(6,17,42,0.72)', border: `1.5px solid ${text === 'AFTER' ? C.gold : C.mist}`, borderRadius: 4, padding: '3px 10px'}}>{text}</span>
  </div>
);

const Card: React.FC<{title: string; sub: string}> = ({title, sub}) => {
  const f = useCurrentFrame();
  const k = ramp(f, 0, DUR.std, 'calm') * (1 - ramp(f, CARD - 6, 6, 'exit'));
  return (
    <AbsoluteFill style={{background: C.navy, alignItems: 'center', justifyContent: 'center'}}>
      <div style={{position: 'absolute', left: 96, top: 54}}><Logo h={64} /></div>
      <div style={{opacity: k, transform: `translateY(${(1 - k) * 16}px)`, textAlign: 'center'}}>
        <div style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 120, color: C.white, letterSpacing: TRACK.display, lineHeight: 1}}>{title}</div>
        <div style={{marginTop: 18, fontFamily: FONT.sub, fontWeight: 600, fontSize: 34, color: C.mist, letterSpacing: TRACK.caps, textTransform: 'uppercase'}}>{sub}</div>
      </div>
    </AbsoluteFill>
  );
};

const Span: React.FC = () => (
  <>
    <OffthreadVideo src={staticFile(DEMO_F_VIDEO)} muted />
    <Audio src={staticFile(DEMO_F_AUDIO)} />
  </>
);

const ChapterLabel: React.FC = () => {
  const f = useCurrentFrame();
  const k = ramp(f, 8, DUR.slow, 'calm');
  return (
    <div style={{position: 'absolute', right: 96, top: 128, textAlign: 'right', opacity: k, zIndex: 40}}>
      <span style={{fontFamily: FONT.sub, fontWeight: 700, fontSize: 24, letterSpacing: TRACK.label, color: C.gold, textTransform: 'uppercase'}}>Chapter 2 / 10</span>
    </div>
  );
};

const Overlays: React.FC = () => {
  const f = useCurrentFrame();
  const fr = data.frames[Math.max(0, Math.min(data.frames.length - 1, f))];
  const P = projector(fr.cam as Orbit);
  const space = makeSpace(data.branch as unknown as BranchData, fr.pt, {
    project: ([x, y]) => P(x, y, 0),
    scale: ([x, y]) => Math.hypot(...((a, b) => [a[0] - b[0], a[1] - b[1]] as [number, number])(P(x + 0.5, y), P(x - 0.5, y))),
    frame: {w: W, h: H},
    bounds: {x0: -7.5, x1: 7.5, y0: 0, y1: 11},
  });
  return (
    <TacticalStage space={space}>
      <svg width={W} height={H} style={{position: 'absolute', inset: 0, zIndex: 30}}>
        <DistanceRuler a="X1" b="O1" inAt={CUE.ruler[0]} outAt={CUE.ruler[1]} />
      </svg>
    </TacticalStage>
  );
};

const AfterLayer: React.FC = () => (
  <AbsoluteFill>
    <ChapterLabel />
    <Lockup title="Two defenders, two jobs" secondary="Big below · guard over the top" tag="Key concept"
      box={{x: 1540, y: 166, w: 284, h: 250}} align="right" inAt={CUE.concept[0]} outAt={CUE.concept[1]} intensity="calm" size={60} />
    <Overlays />
    <SubtitleTrack data={data.subs as unknown as SubsData} style={LEARN_SUB} positions={data.subPositions as SubPosition[]} />
  </AbsoluteFill>
);

export const DemoF: React.FC = () => (
  <AbsoluteFill style={{background: C.navy}}>
    <Sequence durationInFrames={CARD} name="card-before"><Card title="BEFORE" sub="E2A Learn 004 · original master, 52–66 s" /></Sequence>
    <Sequence from={CARD} durationInFrames={SPAN} name="before"><Span /><PhaseTag text="BEFORE" /></Sequence>
    <Sequence from={CARD + SPAN} durationInFrames={CARD} name="card-after"><Card title="AFTER" sub="Same span · MDS Learn layer on top" /></Sequence>
    <Sequence from={CARD * 2 + SPAN} durationInFrames={SPAN} name="after"><Span /><AfterLayer /><PhaseTag text="AFTER" /></Sequence>
  </AbsoluteFill>
);
