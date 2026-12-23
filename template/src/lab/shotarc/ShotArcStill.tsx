// E2A INNOVATION LAB (2026-12-21, shotarc) - side-view comparison still of a shot (or a baked rebound): the 3D scene
// (legacy athletes, so the ball drawn IS play.ts sample()) frozen at `t`, plus the FULL ball path of [from, to] projected
// with the engine camera maths (lab/project3d.ts). `ghost` = a second play whose path is drawn thin and dashed for
// comparison (e.g. the legacy arc behind the gravity arc). Lab preview only; never in a reel without owner review.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import '../../theme';
import type {Play} from '../../tactical/play.ts';
import {sample} from '../../tactical/play.ts';
import {Scene3D} from '../../t3d/Scene';
import type {PlayWithActions} from '../../t3d/rig.ts';
import type {Cam3} from '../../t3d/camera3d.ts';
import {useAssetsCommitted as useAssets} from '../stable/useAssetsCommitted'; // v33guard S2w4: race-free (was t3d/Probe.useAssets)
import {applyBrandTheme} from '../../t3d/brandTheme';
import {makeProjector} from '../project3d';

type V3 = [number, number, number];
export type ShotArcStillProps = {play: Play; ghost?: Play; t: number; from: number; to: number; cam: Cam3; title: string; lines: string[];
  ghostLabel?: string; label?: string; W?: number; H?: number};

const GOLD = '#C9A24D', NAVY = '#0B1C3D';
const pathOf = (p: Play, a: number, b: number): V3[] => {
  const out: V3[] = [];
  for (let t = a; t <= b + 1e-9; t += 1 / 120) out.push(sample(p, t).ball.pos as V3);
  return out;
};

export const ShotArcStill: React.FC<ShotArcStillProps> = ({play, ghost, t, from, to, cam, title, lines, ghostLabel, label, W = 1920, H = 1080}) => {
  applyBrandTheme(undefined);
  const logo = useAssets();
  if (!logo) return null;
  const pr = makeProjector(cam, W, H);
  const poly = (pts: V3[]) => pts.map((q) => pr.project(q)).filter((s) => s.visible).map((s) => `${s.x.toFixed(1)},${s.y.toFixed(1)}`).join(' ');
  const main = pathOf(play, from, to);
  const gh = ghost ? pathOf(ghost, from, to) : [];
  // apex markers
  const apexOf = (pts: V3[]) => pts.reduce((m, q) => (q[2] > m[2] ? q : m), pts[0]);
  const am = pr.project(apexOf(main));
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Scene3D play={play as PlayWithActions} pt={t} cam={cam} W={W} H={H} logo={logo} env="practice" />
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        {gh.length ? <polyline points={poly(gh)} fill="none" stroke="#ffffff" strokeOpacity={0.85} strokeWidth={4} strokeDasharray="14 10" /> : null}
        <polyline points={poly(main)} fill="none" stroke={GOLD} strokeWidth={7} strokeLinecap="round" />
        {am.visible ? <circle cx={am.x} cy={am.y} r={11} fill={GOLD} stroke={NAVY} strokeWidth={3} /> : null}
      </svg>
      <div style={{position: 'absolute', left: 36, top: 28, padding: '16px 24px', background: 'rgba(11,28,61,0.86)', borderLeft: `8px solid ${GOLD}`, color: '#fff', fontFamily: 'Inter, sans-serif', maxWidth: 900}}>
        <div style={{fontFamily: 'Anton, sans-serif', fontSize: 42, letterSpacing: 1, color: GOLD, lineHeight: 1.05}}>{title}</div>
        {lines.map((l) => <div key={l} style={{fontSize: 25, marginTop: 6}}>{l}</div>)}
        <div style={{fontSize: 21, marginTop: 10, opacity: 0.85}}>
          <span style={{color: GOLD}}>━━ {label ?? 'this play'}</span>{ghostLabel ? <span>{'   '}╌╌ {ghostLabel}</span> : null}
        </div>
      </div>
      <div style={{position: 'absolute', right: 40, bottom: 30, color: '#fff', opacity: 0.6, fontFamily: 'Inter, sans-serif', fontSize: 22}}>E2A Innovation Lab · shotarc · lab preview</div>
    </AbsoluteFill>
  );
};
