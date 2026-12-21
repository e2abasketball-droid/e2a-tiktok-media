// E2A INNOVATION LAB S2 - "real3d" (Format C: REAL FOOTAGE TO 3D). Lab only, not in Root.tsx.
//
// Real3D: video plays -> freeze (flash + desaturate) -> calibrated court lines draw on (proof of the homography) -> player tags
// anchored by the SOLVED camera (tools/lab/real3d/calibrate.py) -> pass lane / open space -> cross-dissolve into the 3D engine
// (Scene3D) seen through the SAME solved camera at the reconstructed play's t = 0 -> camera flies to a tactical view and the
// coach's continuation plays -> rewind + fly back to the solved camera -> dissolve back to the frozen frame -> video resumes.
// Real3DPlate: renders a synthetic stand-in "footage" plate from a ground-truth play and camera (used while no authorised own
// footage with visible FIBA landmarks exists; the pipeline only ever sees its pixels + operator clicks).
//
// Props are built by tools/lab/real3d/build_demo.py. Media is never in the repo: plateSrc is an http(s) URL served from the private
// scratch folder (python3 -m http.server) or any URL Remotion can fetch.
import React from 'react';
import {AbsoluteFill, Freeze, OffthreadVideo, Sequence, useCurrentFrame, useVideoConfig} from 'remotion';
import '../../theme';
import type {Play} from '../../tactical/play.ts';
import {Scene3D} from '../../t3d/Scene';
import type {PlayWithActions} from '../../t3d/rig.ts';
import type {Cam3, Orbit} from '../../t3d/camera3d.ts';
import {toCam} from '../../t3d/camera3d.ts';
import {useAssetsCommitted as useAssets} from '../stable/useAssetsCommitted'; // v33guard S2w4: race-free (was t3d/Probe.useAssets)
import {applyBrandTheme} from '../../t3d/brandTheme';
import {makeProjector} from '../project3d';
import type {V3} from '../project3d';
import {PlayerHighlight, PlayerTag, PassLine, CourtZone} from '../mg2';

type V2 = [number, number];
type OrbitR = Orbit & {roll?: number};
export type Real3DTag = {id: string; court: V2; number?: string; name?: string; team?: 'O' | 'X'};
export type Real3DProps = {
  plateSrc: string;
  /** plate media time (s) shown at composition frame 0, and the freeze time inside the plate */
  plateIn: number; plateFreeze: number;
  /** solved camera (orbit + roll form of calibrate.py cam.orbit) and the tactical view the 3D flies to */
  calib: OrbitR; tactical: OrbitR;
  play: Play; playEnd: number;
  tags: Real3DTag[]; passLane?: {from: string; to: string}; openSpace?: {c: V2; r: number; label?: string};
  /** segment boundaries in composition seconds */
  seg: {freeze: number; lines: number; dissolveIn: number; fly: number; back: number; dissolveOut: number; resume: number; end: number};
  calibLabel?: string; footer?: string; env3d?: 'cinema' | 'practice' | 'game' | 'academy' | 'arena';
};
export type Real3DPlateProps = {play: Play; t0: number; t1: number; cam: Cam3; env?: 'cinema' | 'practice' | 'game' | 'academy' | 'arena'; hide?: string[]};

const W = 1080, H = 1920;
const GOLD = '#C9A24D', NAVY = '#0B1C3D';
const ss = (x: number) => { const t = Math.max(0, Math.min(1, x)); return t * t * (3 - 2 * t); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const lerpOrbit = (a: OrbitR, b: OrbitR, k: number): OrbitR => {
  let dy = b.yaw - a.yaw;
  while (dy > 180) dy -= 360;
  while (dy < -180) dy += 360;
  return {target: [0, 1, 2].map((i) => lerp(a.target[i], b.target[i], k)) as V3, dist: lerp(a.dist, b.dist, k), pitch: lerp(a.pitch, b.pitch, k),
    yaw: a.yaw + dy * k, fov: lerp(a.fov, b.fov, k), roll: lerp(a.roll ?? 0, b.roll ?? 0, k)};
};
export const real3dFrames = (p: Real3DProps, fps = 30) => Math.round(p.seg.end * fps);

// ------------------------------------------------------------------ calibrated court lines (FIBA, engine frame)
const courtPolylines = (): V2[][] => {
  const L: V2[][] = [];
  L.push([[-7.5, 0], [7.5, 0]]);
  L.push([[-2.45, 0], [-2.45, 5.8], [2.45, 5.8], [2.45, 0]]);
  const arc = (c: V2, r: number, a0: number, a1: number, n = 40): V2[] => Array.from({length: n + 1}, (_, i) => {
    const a = a0 + ((a1 - a0) * i) / n; return [c[0] + r * Math.cos(a), c[1] + r * Math.sin(a)] as V2; });
  L.push(arc([0, 5.8], 1.8, 0, Math.PI));
  const ay = Math.asin((2.99 - 1.575) / 6.75);
  L.push([[6.6, 0], [6.6, 2.99], ...arc([0, 1.575], 6.75, ay, Math.PI - ay, 60), [-6.6, 2.99], [-6.6, 0]]);
  return L;
};

const CourtLines: React.FC<{cam: Cam3; t: number}> = ({cam, t}) => {
  const pr = makeProjector(cam, W, H);
  const draw = ss(t / 0.8);
  const fade = 1 - ss((t - 1.6) / 0.6) * 0.65;
  return (
    <svg width={W} height={H} style={{position: 'absolute', inset: 0, opacity: fade}}>
      {courtPolylines().map((pl, i) => {
        const pts = pl.map(([x, y]) => pr.project([x, y, 0])).filter((p) => p.depth > 0.2);
        let len = 0;
        for (let k = 1; k < pts.length; k++) len += Math.hypot(pts[k].x - pts[k - 1].x, pts[k].y - pts[k - 1].y);
        return <polyline key={i} points={pts.map((p) => `${p.x},${p.y}`).join(' ')} fill="none" stroke={GOLD} strokeWidth={5}
          strokeDasharray={`${len}`} strokeDashoffset={len * (1 - draw)} strokeLinejoin="round" style={{filter: 'drop-shadow(0 0 6px rgba(201,162,77,.8))'}} />;
      })}
    </svg>
  );
};

const Label: React.FC<{text: string; top: number; o: number}> = ({text, top, o}) => (
  <div style={{position: 'absolute', top, left: 60, opacity: o, font: '800 34px Inter, sans-serif', letterSpacing: 4, color: GOLD,
    textShadow: '0 2px 10px rgba(0,0,0,.6)'}}>{text}</div>
);

// ------------------------------------------------------------------ main composition
export const Real3D: React.FC<Real3DProps> = (p) => {
  applyBrandTheme(undefined);
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const logo = useAssets();
  const t = f / fps;
  const s = p.seg;
  const calibCam = toCam(p.calib);
  const pr = makeProjector(calibCam, W, H);
  if (!logo) return null;

  // 3D play time + camera
  const in3d = t >= s.dissolveIn && t < s.resume;
  let pt = 0, orb: OrbitR = p.calib;
  if (t >= s.fly && t < s.back) {
    pt = Math.min(p.playEnd, (t - s.fly) * ((p.playEnd) / (s.back - s.fly - 0.4)));
    orb = lerpOrbit(p.calib, p.tactical, ss((t - s.fly) / 1.1));
  } else if (t >= s.back && t < s.dissolveOut) {
    const k = ss((t - s.back) / (s.dissolveOut - s.back));
    pt = p.playEnd * (1 - k);
    orb = lerpOrbit(p.tactical, p.calib, k);
  }
  const cam = toCam(orb);

  // video layer: live before the freeze, frozen frame, live again after the resume
  const freezeFrame = Math.round(p.plateFreeze * fps);
  const startFrame = Math.round(p.plateIn * fps);
  const frozen = t >= s.freeze && t < s.resume;
  const desat = frozen ? (t < s.dissolveOut ? ss((t - s.freeze) / 0.25) : 1 - ss((t - s.dissolveOut) / (s.resume - s.dissolveOut))) : 0;
  const flash = t >= s.freeze ? Math.max(0, 1 - (t - s.freeze) / 0.18) : 0;
  const op3d = t < s.fly ? ss((t - s.dissolveIn) / (s.fly - s.dissolveIn)) : t < s.dissolveOut ? 1 : 1 - ss((t - s.dissolveOut) / (s.resume - s.dissolveOut) * 1.6);
  const vid = <OffthreadVideo muted src={p.plateSrc} startFrom={startFrame} />;
  const freezeT = s.freeze;
  const tl = t - s.lines;

  return (
    <AbsoluteFill style={{background: '#050A15'}}>
      <AbsoluteFill style={{filter: `saturate(${1 - 0.75 * desat}) brightness(${1 - 0.18 * desat})`}}>
        {frozen ? <Freeze frame={freezeFrame - startFrame}>{vid}</Freeze> : vid}
      </AbsoluteFill>
      {/* freeze graphics (anchored through the solved camera) */}
      {t >= s.lines && t < s.dissolveIn + 0.4 && (
        <AbsoluteFill style={{opacity: 1 - ss((t - s.dissolveIn) / 0.4)}}>
          <CourtLines cam={calibCam} t={tl} />
          {p.openSpace && (
            <Sequence from={Math.round((s.lines + 1.5) * fps)} layout="none">
              <CourtZone shape={{kind: 'poly', pts: Array.from({length: 24}, (_, i) => {
                const a = (i / 24) * Math.PI * 2; const q = pr.project([p.openSpace!.c[0] + p.openSpace!.r * Math.cos(a), p.openSpace!.c[1] + p.openSpace!.r * Math.sin(a), 0]);
                return [q.x, q.y] as V2; })}} style="hatch" label={p.openSpace.label ?? 'OPEN SPACE'} duration={s.dissolveIn - s.lines - 1.1} />
            </Sequence>
          )}
          {p.tags.map((g, i) => {
            const head = pr.project([g.court[0], g.court[1], 2.05]);
            const feet = pr.project([g.court[0], g.court[1], 0]);
            const d = s.lines + 0.5 + i * 0.12;
            return (
              <Sequence key={g.id} from={Math.round(d * fps)} layout="none">
                {g.name || g.number ? <PlayerHighlight at={[feet.x, feet.y]} team={g.team ?? 'O'} radius={46} duration={s.dissolveIn + 0.4 - d} /> : null}
                {g.name || g.number ? <PlayerTag at={[head.x, head.y]} number={g.number} name={g.name} team={g.team ?? 'O'} lift={50} duration={s.dissolveIn + 0.4 - d} /> : null}
              </Sequence>
            );
          })}
          {p.passLane && (() => {
            const a = p.tags.find((g) => g.id === p.passLane!.from), b = p.tags.find((g) => g.id === p.passLane!.to);
            if (!a || !b) return null;
            const A = pr.project([a.court[0], a.court[1], 1.2]), B = pr.project([b.court[0], b.court[1], 1.2]);
            const defs = p.tags.filter((g) => g.team === 'X').map((g) => { const q = pr.project([g.court[0], g.court[1], 1.2]); return [q.x, q.y] as V2; });
            return (
              <Sequence from={Math.round((s.lines + 1.2) * fps)} layout="none">
                <PassLine from={[A.x, A.y]} to={[B.x, B.y]} defenders={defs} at={0.5} showLane label="PASS LANE" duration={s.dissolveIn + 0.4 - s.lines - 1.2} />
              </Sequence>
            );
          })()}
        </AbsoluteFill>
      )}
      {/* 3D reconstruction through the solved camera */}
      {in3d && op3d > 0 && (
        <AbsoluteFill style={{opacity: op3d}}>
          <Scene3D play={p.play as PlayWithActions} pt={pt} cam={cam} W={W} H={H} logo={logo} env={p.env3d ?? 'cinema'} athleteRenderer="v33" />
        </AbsoluteFill>
      )}
      <AbsoluteFill style={{background: '#FFFFFF', opacity: flash * 0.85}} />
      {/* labels */}
      <Label text="LIVE" top={150} o={t < freezeT || t >= s.resume ? 1 : 0} />
      <Label text={p.calibLabel ?? 'FREEZE · COURT CALIBRATED'} top={150} o={t >= s.lines && t < s.dissolveIn ? 1 : 0} />
      <Label text="3D RECONSTRUCTION" top={150} o={t >= s.fly && t < s.back ? 1 : 0} />
      <Label text="BACK TO LIVE" top={150} o={t >= s.back && t < s.resume ? 1 : 0} />
      <div style={{position: 'absolute', bottom: 70, left: 0, right: 0, textAlign: 'center', font: '700 26px Inter, sans-serif', letterSpacing: 2,
        color: '#FFFFFF', opacity: 0.85, textShadow: '0 1px 6px rgba(0,0,0,.8)'}}>{p.footer ?? 'PRIVATE — image authorisation pending · E2A Lab prototype'}</div>
      <div style={{position: 'absolute', top: 60, right: 60, width: 18, height: 18, borderRadius: 9, background: NAVY, border: `3px solid ${GOLD}`}} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ synthetic stand-in plate
export const real3dPlateFrames = (p: Real3DPlateProps, fps = 30) => Math.max(1, Math.round((p.t1 - p.t0) * fps));
export const Real3DPlate: React.FC<Real3DPlateProps> = ({play, t0, cam, env = 'practice', hide}) => {
  applyBrandTheme(undefined);
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const logo = useAssets();
  if (!logo) return null;
  const pt = t0 + f / fps;
  // a touch of "phone footage": slight vignette, no graphics at all
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Scene3D play={play as PlayWithActions} pt={pt} cam={cam} W={W} H={H} logo={logo} env={env} athleteRenderer="v33" hide={hide} />
      <AbsoluteFill style={{background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.35) 100%)`}} />
    </AbsoluteFill>
  );
};
