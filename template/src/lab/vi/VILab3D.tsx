// E2A INNOVATION LAB (2026-12-20) - Project 03 Visual Intelligence 2.0: preview composition (Lab only, not in Root.tsx).
// A real Scene3D (v33 athletes, cinema env) at play time pt + the <VI3D/> world-space layer + a minimal 2D caption that
// names what is computed. Rendered through src/lab/vi/entry.tsx; props from tools/lab/vi_gallery.py.
import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import '../../theme';
import type {Play} from '../../tactical/play.ts';
import {Scene3D} from '../../t3d/Scene';
import type {PlayWithActions} from '../../t3d/rig.ts';
import {camera3At} from '../../t3d/camera3d.ts';
import type {CamKey3} from '../../t3d/camera3d.ts';
// vis3polish: race-free asset hook (release after commit; fixes the random black frame of VIGallery, see useAssetsCommitted.ts)
import {useAssetsCommitted as useAssets} from '../stable/useAssetsCommitted';
import {applyBrandTheme} from '../../t3d/brandTheme';
import type {AthleteRenderer} from '../../t3d/realism-v3/index.ts';
import type {VILayer} from './VI3D';
import {VI, VI3D} from './VI3D';

export type VILab3DProps = {play: Play; t0: number; t1: number; rate: number; cams: CamKey3[]; layers: VILayer[]; yaw?: number;
  focus?: string[]; maxLanes?: number; scale?: number; title: string; sub?: string; note?: string; renderer?: AthleteRenderer; env?: 'cinema' | 'arena' | 'practice' | 'game' | 'academy'; hud?: boolean;
  /** Wave C vi2: label de-overlap + max-N overlay budget (see VI3D props) */ deoverlap?: boolean; budget?: number;
  /** Wave F: pass-through of the opt-in VI3D ringFade / avoidPlayers (absent = off) */ ringFade?: boolean; avoidPlayers?: boolean};
export const viLabFrames = (p: {t0: number; t1: number; rate: number}, fps = 30) => (p.rate > 0 ? Math.max(1, Math.ceil(((p.t1 - p.t0) / p.rate) * fps) + 1) : 1);

export const VILab3D: React.FC<VILab3DProps> = ({play, t0, t1, rate, cams, layers, yaw, focus, maxLanes, scale = 1.3, title, sub, note, renderer = 'v33', env = 'cinema', hud = true, deoverlap, budget, ringFade, avoidPlayers}) => {
  applyBrandTheme(undefined);
  const f = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const logo = useAssets();
  const pt = Math.min(t1, t0 + (f / fps) * rate);
  const cam = camera3At(play, cams, pt, pt);
  if (!logo) return null;
  // label reading direction: the camera yaw at this instant (labels lie on the floor, upright for this camera)
  const y = yaw ?? (Math.atan2(-(cam.pos[0] - cam.target[0]), cam.pos[1] - cam.target[1]) * 180) / Math.PI;
  return (
    <AbsoluteFill style={{background: '#050A15'}}>
      <Scene3D play={play as PlayWithActions} pt={pt} cam={cam} W={width} H={height} logo={logo} env={env} athleteRenderer={renderer}>
        <VI3D play={play} pt={pt} layers={layers} yaw={y} focus={focus} maxLanes={maxLanes} scale={scale} cam={cam} viewW={width} viewH={height} deoverlap={deoverlap} budget={budget} ringFade={ringFade} avoidPlayers={avoidPlayers} />
      </Scene3D>
      {hud && (
        <>
          <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(5,10,21,0.78) 0%, rgba(5,10,21,0) 20%, rgba(5,10,21,0) 78%, rgba(5,10,21,0.8) 100%)'}} />
          <div style={{position: 'absolute', top: 120, left: 60, right: 60}}>
            <div style={{font: '800 30px Inter, sans-serif', letterSpacing: 5, color: VI.deepGold}}>VISUAL INTELLIGENCE · LAB</div>
            <div style={{font: '400 84px Anton, Impact, sans-serif', lineHeight: 1.02, color: '#FFFFFF', textTransform: 'uppercase', marginTop: 8}}>{title}</div>
            {sub && <div style={{font: '600 34px Inter, sans-serif', color: 'rgba(255,255,255,0.9)', marginTop: 10}}>{sub}</div>}
          </div>
          {note && <div style={{position: 'absolute', bottom: 120, left: 60, right: 60, font: '500 28px Inter, sans-serif', color: 'rgba(255,255,255,0.85)', lineHeight: 1.35}}>{note}</div>}
          <div style={{position: 'absolute', bottom: 64, left: 60, font: '500 22px monospace', color: 'rgba(255,255,255,0.55)'}}>{play.id} · t = {pt.toFixed(2)} s · computed from play data</div>
        </>
      )}
    </AbsoluteFill>
  );
};
