// E2A INNOVATION LAB S2 (2026-12-21) - WAVE 3 "chrono33": chronophotography with the v33 athletes + cover mode.
//
// <GhostV33/>       one past instant of a player drawn with the E2A Visual Standard v1 athlete (athleteRenderer 'v33':
//                   PLAYER3D_V33 mesh, athleteV33 motion, team kit + number via kitOf), made translucent CHEAPLY:
//                   - the per-instance materials SkinnedAthlete already clones are switched in place to transparent with
//                     ONE opacity per ghost (no new textures: the jersey canvas is cached per kit+number);
//                   - one depth-only pre-pass mesh per skinned part (shared geometry + skeleton, one shared material for
//                     every ghost) so a translucent body never shows its own far arm / back through its chest;
//                   - fewer ghosts (CH.maxGhostsV33 = 5 per key player instead of 7).
// <ChronoLayer33/>  ghosts + gold floor discs + ball tube + beads (same plan as the wave-2 ChronoLayer).
// <Chrono33Lab/>    preview / COVER composition. cover mode: 1080x1920 still, camera auto-fitted (frame33.fitOrbit) so the
//                   whole time-slice sits in COVER.content and the title zone (top 720 px) has no player / ball; navy
//                   gradient plate + optional Anton title (one gold word) + small 2026 logo (brand.ts) at the bottom.
// Opt-in Lab file: no engine file imports it; Scene3D / SkinnedAthlete are used as-is (no engine edit).
import React, {useLayoutEffect, useMemo, useRef} from 'react';
import * as THREE from 'three';
import {AbsoluteFill, Img, staticFile, useVideoConfig} from 'remotion';
import '../../theme';
import type {Play} from '../../tactical/play.ts';
import {sample} from '../../tactical/play.ts';
import {Scene3D} from '../../t3d/Scene';
import type {PlayWithActions} from '../../t3d/rig.ts';
import {SKINS, W3, kitOf} from '../../t3d/Athlete';
import {SkinnedAthlete, useGlbs} from '../../t3d/SkinnedAthlete';
import {PLAYER3D_V33, athleteV33} from '../../t3d/realism-v3-3/index.ts';
import {camera3At, toCam} from '../../t3d/camera3d.ts';
import type {CamKey3} from '../../t3d/camera3d.ts';
import {useAssetsCommitted as useAssets} from '../stable/useAssetsCommitted'; // v33guard S2w4: race-free (was t3d/Probe.useAssets)
import {applyBrandTheme} from '../../t3d/brandTheme';
import {LOGO, LOGO_ASPECT} from '../../brand';
import type {ChronoPlan} from './chrono.ts';
import {CH, alpha33, chronoPlan} from './chrono.ts';
import {COVER, chronoPoints, fitOrbit} from './frame33.ts';
import {CX, ChronoLayer} from './EXP11';

const RIM3: [number, number, number] = [0, 1.575, 3.05];
const BRAND = {navy: '#0B1C3D', gold: '#C9A24D', deepGold: '#A9842F', white: '#FFFFFF'};
const flat = (color: string, opacity: number) => new THREE.MeshBasicMaterial({color, transparent: true, opacity, depthWrite: false, toneMapped: false, side: THREE.DoubleSide});
/** ONE depth-only material for every ghost pre-pass (writes depth, no colour) */
const DEPTH_ONLY = new THREE.MeshBasicMaterial({colorWrite: false, depthWrite: true, transparent: true, opacity: 0});

export const GhostV33: React.FC<{play: Play; id: string; t: number; alpha: number; team: 'O' | 'X'; idx: number; order: number; glb: THREE.Group}> = ({play, id, t, alpha, team, idx, order, glb}) => {
  const ref = useRef<THREE.Group>(null);
  const variant = team === 'X' ? 'def' : 'off';
  const rig = PLAYER3D_V33[variant].rig;
  const f = sample(play, t), lag = sample(play, Math.max(0, t - 0.2)).ball.pos;
  const a = athleteV33(play, id, t, rig, {holder: f.ball.holder, pos: f.ball.pos, lag});
  const num = (play.players.find((p) => p.id === id) as {num?: string} | undefined)?.num ?? id.slice(1);
  useLayoutEffect(() => {
    const g = ref.current;
    if (!g) return;
    const meshes: THREE.SkinnedMesh[] = [];
    g.traverse((o) => { const m = o as THREE.SkinnedMesh; if (m.isMesh && !m.userData.ghostDepth) meshes.push(m); });
    for (const m of meshes) {
      for (const mt of Array.isArray(m.material) ? m.material : [m.material]) {
        if (!mt.userData.ghost) mt.needsUpdate = true;   // transparent changes the program: compile once
        mt.transparent = true; mt.opacity = alpha; mt.depthWrite = false; mt.depthFunc = THREE.LessEqualDepth;
        mt.userData.ghost = true;
      }
      m.castShadow = false; m.renderOrder = order + 1;
      if (m.userData.ghostPre || !m.isSkinnedMesh) continue;
      // depth pre-pass: same geometry + skeleton, shared depth-only material, drawn just before the colour pass
      const pre = new THREE.SkinnedMesh(m.geometry, DEPTH_ONLY);
      pre.bind(m.skeleton, m.bindMatrix);
      pre.userData.ghostDepth = true; pre.frustumCulled = false; pre.renderOrder = order;
      pre.position.copy(m.position); pre.quaternion.copy(m.quaternion); pre.scale.copy(m.scale);
      m.parent?.add(pre);
      m.userData.ghostPre = true;
    }
  });
  return (
    <group ref={ref}>
      <SkinnedAthlete scene={glb} clipBones={rig.bones} bones={a.fr.bones} hips={a.fr.hips} inst={`ghost33:${play.id}:${id}@${t}`} scale={a.sc}
        skin={SKINS[idx % SKINS.length]} num={num} kit={kitOf(play as {kitSet?: string}, team)} look="academy" cloth32={a.cloth} v3 morph={a.fr.morph} />
    </group>
  );
};

/** `off` / `def`: the PLAYER3D_V33 meshes, loaded OUTSIDE the ThreeCanvas (useGlbs33) - the canvas only repaints on frame
 *  changes, so a mesh that arrives after mount inside it would never be drawn in a still */
export const useGlbs33 = () => {
  const glbs = useGlbs([PLAYER3D_V33.off.glb, PLAYER3D_V33.def.glb]);
  return {off: glbs[PLAYER3D_V33.off.glb]?.scene ?? undefined, def: glbs[PLAYER3D_V33.def.glb]?.scene ?? undefined, done: !!glbs[PLAYER3D_V33.off.glb] && !!glbs[PLAYER3D_V33.def.glb]};
};
export const ChronoLayer33: React.FC<{play: Play; plan: ChronoPlan; off?: THREE.Group; def?: THREE.Group}> = ({play, plan, off, def}) => {
  const pts = plan.ballPath;
  const tube = useMemo(() => (pts.length > 1 ? new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...W3(p)))), Math.max(8, pts.length * 2), 0.022, 6, false) : null), [pts]);
  if (!off || !def) return null;
  // oldest ghosts first (lower renderOrder): a newer ghost blends over an older one
  const gs = [...plan.ghosts].sort((x, y) => x.t - y.t || x.id.localeCompare(y.id));
  return (
    <group>
      {gs.map((g, i) => {
        const sp = play.players.find((p) => p.id === g.id)!;
        return <GhostV33 key={`${g.id}@${g.t}`} play={play} id={g.id} t={g.t} alpha={alpha33(g.alpha)} team={sp.team} idx={play.players.indexOf(sp)} order={20 + 2 * i} glb={sp.team === 'X' ? def : off} />;
      })}
      {plan.ghosts.map((g) => { const p = sample(play, g.t).players[g.id].pos; return (
        <mesh key={`d${g.id}@${g.t}`} position={W3([p[0], p[1], 0.012])} rotation={[-Math.PI / 2, 0, 0]} renderOrder={2}>
          <ringGeometry args={[0.22, 0.29, 40]} />
          <primitive object={flat(CX.gold, 0.2 + 0.45 * g.alpha)} attach="material" />
        </mesh>); })}
      {tube && <mesh geometry={tube} material={flat(CX.ball, 0.8)} renderOrder={3} />}
      {plan.beads.map((b) => (
        <mesh key={`b${b.t}`} position={W3(b.p)} renderOrder={3}>
          <sphereGeometry args={[0.12, 20, 14]} />
          <primitive object={new THREE.MeshBasicMaterial({color: CX.ball, transparent: true, opacity: 0.25 + b.alpha, toneMapped: false})} attach="material" />
        </mesh>
      ))}
    </group>
  );
};

/** title with one gold word: "BEAT THE *BLITZ*" */
const Title: React.FC<{text: string}> = ({text}) => (
  <>{text.split(/(\*[^*]+\*)/).filter(Boolean).map((s, i) => s.startsWith('*') ? <span key={i} style={{color: BRAND.gold}}>{s.slice(1, -1)}</span> : <span key={i}>{s}</span>)}</>
);

export type Chrono33Props = {play: Play; t0: number; t1: number; players?: string[]; ghosts?: 'v33' | 'legacy'; maxGhosts?: number;
  /** cover mode: camera auto-fit for this pitch / yaw / fov (cams ignored) */ cover?: {pitch: number; yaw: number; fov: number; allLive?: boolean | number};
  cams?: CamKey3[]; title?: string; kicker?: string; tag?: string; legend?: string; logo?: boolean};

export const Chrono33Lab: React.FC<Chrono33Props> = (p) => {
  applyBrandTheme(undefined);
  const {width, height} = useVideoConfig();
  const logo = useAssets();
  const g33 = useGlbs33();
  const v33 = (p.ghosts ?? 'v33') === 'v33';
  const plan = useMemo(() => chronoPlan(p.play, p.t0, p.t1, {players: p.players, maxGhosts: p.maxGhosts ?? (v33 ? CH.maxGhostsV33 : CH.maxGhosts)}), [p.play, p.t0, p.t1, p.players, p.maxGhosts, v33]);
  const cam = useMemo(() => {
    if (p.cover) return toCam(fitOrbit(chronoPoints(p.play, plan, p.cover.allLive ?? 2.0), p.cover, COVER.content, COVER.fill, width, height).orbit);
    return camera3At(p.play, p.cams ?? [], p.t1, p.t1);
  }, [p.cover, p.cams, p.play, plan, width, height]);
  if (!logo || !g33.done) return null;
  return (
    <AbsoluteFill style={{background: '#050A15'}}>
      <Scene3D play={p.play as PlayWithActions} pt={p.t1} cam={cam} W={width} H={height} logo={logo} env="cinema" athleteRenderer="v33">
        {v33 ? <ChronoLayer33 play={p.play} plan={plan} off={g33.off} def={g33.def} /> : <ChronoLayer play={p.play} plan={plan} />}
      </Scene3D>
      {p.cover && (
        <>
          <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 900,
            background: `linear-gradient(to bottom, rgba(11,28,61,0.94) 0px, rgba(11,28,61,0.82) 520px, rgba(11,28,61,0) 880px)`}} />
          <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 300, background: 'linear-gradient(to top, rgba(11,28,61,0.85), rgba(11,28,61,0))'}} />
          {p.kicker && <div style={{position: 'absolute', top: 190, left: 80, right: 80, font: '700 36px Inter, sans-serif', letterSpacing: 7, color: BRAND.gold, textTransform: 'uppercase'}}>{p.kicker}</div>}
          {p.title && <div style={{position: 'absolute', top: 250, left: 76, right: 76, font: '400 150px Anton, Impact, sans-serif', lineHeight: 1.0, color: BRAND.white, textTransform: 'uppercase'}}><Title text={p.title} /></div>}
          {p.title && <div style={{position: 'absolute', top: 640, left: 80, width: 160, height: 8, background: BRAND.gold}} />}
          {p.logo !== false && <Img src={staticFile(LOGO)} style={{position: 'absolute', bottom: 60, left: (width - 120 * LOGO_ASPECT) / 2, height: 120, width: 120 * LOGO_ASPECT}} />}
        </>
      )}
      {!p.cover && p.tag && <div style={{position: 'absolute', top: 70, left: 60, font: '800 44px Inter, sans-serif', letterSpacing: 4, color: CX.deepGold}}>{p.tag}</div>}
      {!p.cover && p.legend && <div style={{position: 'absolute', top: 130, left: 60, right: 60, font: '600 34px Inter, sans-serif', color: 'rgba(255,255,255,0.85)'}}>{p.legend}</div>}
    </AbsoluteFill>
  );
};
export {RIM3};
