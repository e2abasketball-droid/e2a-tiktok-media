// Animation lab (2026-12-03, FBCV V2 brief sec. 29 "isolated animation tests"): one play, one camera, NO tactical
// graphics, any athlete renderer / env / brand, real speed or slow motion, optional HUD (play clock + marks).
// Reusable for any production: the clip shows only the 3D animation, so defects cannot hide behind overlays.
//   npx remotion render src/index.ts AnimLab out.mp4 --props=props.json
//   props: {play, renderer?: 'legacy'|'v33', env?, brand?, t0, t1, rate, cams: CamKey3[] (camera keys in play time
//           via `at` = play seconds), hud?: boolean, label?: string, neutral?: boolean}
import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import type {PlayWithActions} from './rig.ts';
import {Scene3D} from './Scene';
import {camera3At} from './camera3d.ts';
import type {CamKey3} from './camera3d.ts';
// vis3polish (Lab, 2026-12-21): race-free asset hook (release after commit), pixels unchanged; see lab/stable/useAssetsCommitted.ts
import {useAssetsCommitted as useAssets} from '../lab/stable/useAssetsCommitted';
import {applyBrandTheme} from './brandTheme';
import {setGold3} from './overlays3d';
import {T as BT} from './brandTheme';
import type {AthleteRenderer} from './realism-v3/index.ts';

export type AnimLabProps = {
  play: PlayWithActions; renderer?: AthleteRenderer; env?: 'practice' | 'game' | 'academy' | 'cinema' | 'arena'; brand?: string;
  t0: number; t1: number; rate: number; cams: CamKey3[]; hud?: boolean; label?: string; neutral?: boolean;
};

export const animLabFrames = (p: {t0: number; t1: number; rate: number}, fps = 30) => Math.ceil(((p.t1 - p.t0) / p.rate) * fps) + 1;

export const AnimLab: React.FC<AnimLabProps> = ({play, renderer, env, brand, t0, t1, rate, cams, hud = true, label, neutral}) => {
  applyBrandTheme(brand);
  setGold3(BT.gold3);
  const f = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const logo = useAssets();
  const pt = Math.min(t1, t0 + (f / fps) * rate);
  // camera keys are in PLAY time: lt = pt so `at` reads as play seconds
  const c = camera3At(play, cams, pt, pt);
  if (!logo) return null;
  const marks = Object.entries(play.marks ?? {}).filter(([, v]) => pt >= v && pt - v < 0.25).map(([k]) => k);
  return (
    <AbsoluteFill style={{background: '#101418'}}>
      <Scene3D play={play} pt={pt} cam={c} W={width} H={height} logo={logo} env={env} athleteRenderer={renderer} neutral={neutral} />
      {hud && (
        <div style={{position: 'absolute', left: 24, top: 18, color: '#fff', font: '600 26px monospace', textShadow: '0 2px 4px #000', lineHeight: 1.35}}>
          <div>{label ?? play.id} · {renderer ?? 'legacy'} · t={pt.toFixed(3)} s · ×{rate}</div>
          <div style={{color: '#FF8A4C'}}>{marks.join('  ')}</div>
        </div>
      )}
    </AbsoluteFill>
  );
};
