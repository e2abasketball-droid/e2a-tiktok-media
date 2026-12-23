// E2A INNOVATION LAB S2 - TEAM B "vis3": preview composition (Lab only, not in Root.tsx). Real Scene3D (v33, cinema env) at
// play time pt + <VIS3D/> world-space layers (+ the 2D spotlight variant B). Optional tiny tag for A/B/C sheets.
import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import '../../theme';
import type {Play} from '../../tactical/play.ts';
import {Scene3D} from '../../t3d/Scene';
import type {PlayWithActions} from '../../t3d/rig.ts';
import {camera3At} from '../../t3d/camera3d.ts';
import type {CamKey3} from '../../t3d/camera3d.ts';
// vis3int: race-free assets hook (the engine one let the gallery screenshot an empty page = random black frame)
import {useAssetsCommitted as useAssets} from '../stable/useAssetsCommitted';
import {applyBrandTheme} from '../../t3d/brandTheme';
import type {SpotTarget} from './layers.ts';
import type {Vis3Layer, Vis3Variant} from './VIS3D';
import {C3, Spot2D, VIS3D} from './VIS3D';

export type VIS3LabProps = {play: Play; t0: number; t1: number; rate: number; cams: CamKey3[]; layers: Vis3Layer[];
  variant?: Partial<Record<Vis3Layer, Vis3Variant>>; spot?: SpotTarget; pair?: [string, string]; focus?: string[]; scale?: number;
  yaw?: number; tag?: string; caption?: string;
  /** vis3int (opt-in): label de-overlap / bodies as obstacles (VIS3D) */ deoverlap?: boolean; avoidPlayers?: boolean};
export const vis3Frames = (p: {t0: number; t1: number; rate: number}, fps = 30) => (p.rate > 0 ? Math.max(1, Math.ceil(((p.t1 - p.t0) / p.rate) * fps) + 1) : 1);

export const VIS3Lab: React.FC<VIS3LabProps> = ({play, t0, t1, rate, cams, layers, variant, spot, pair, focus, scale = 1.3, yaw, tag, caption, deoverlap, avoidPlayers}) => {
  applyBrandTheme(undefined);
  const f = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const logo = useAssets();
  const pt = Math.min(t1, t0 + (f / fps) * rate);
  const cam = camera3At(play, cams, pt, pt);
  if (!logo) return null;
  const y = yaw ?? (Math.atan2(-(cam.pos[0] - cam.target[0]), cam.pos[1] - cam.target[1]) * 180) / Math.PI;
  return (
    <AbsoluteFill style={{background: '#050A15'}}>
      <Scene3D play={play as PlayWithActions} pt={pt} cam={cam} W={width} H={height} logo={logo} env="cinema" athleteRenderer="v33">
        <VIS3D play={play} pt={pt} layers={layers} variant={variant} yaw={y} scale={scale} cam={cam} viewW={width} viewH={height} spot={spot} pair={pair} focus={focus} deoverlap={deoverlap} avoidPlayers={avoidPlayers} />
      </Scene3D>
      {layers.includes('spotlight') && variant?.spotlight === 'B' && spot && <Spot2D play={play} pt={pt} spot={spot} cam={cam} W={width} H={height} />}
      {tag && <div style={{position: 'absolute', top: 70, left: 60, font: '800 44px Inter, sans-serif', letterSpacing: 4, color: C3.deepGold}}>{tag}</div>}
      {caption && <div style={{position: 'absolute', bottom: 150, left: 60, right: 60, font: '400 76px Anton, Impact, sans-serif', color: '#FFFFFF', textTransform: 'uppercase', lineHeight: 1.05}}>{caption}</div>}
    </AbsoluteFill>
  );
};
