// E2A INNOVATION LAB S2 (2026-12-21) - WAVE 2 "exp11" Experimental Lab: world-space renderers + preview composition.
//
// <TerrainLayer/>  volumetric pressure terrain (terrain.ts) - stacked gold iso-rings at their own height + translucent
//                  relief surface + light columns on the open pockets.
// <ChronoLayer/>   chronophotography (chrono.ts) - translucent ghost athletes + ball beads + the ball's 3D trajectory.
// <TreeLayer/>     decision tree (dtree.ts) - trunk + one floor path per branch-engine variant, outcome labels, the chosen
//                  branch revealed with the play while the camera chases it.
// All of them go INSIDE a Scene3D (like VIS3D). Pure functions of (play, pt): seeking gives the same picture.
// Opt-in Lab file: no engine file imports it; no engine default changes.
import React, {useLayoutEffect, useMemo, useRef} from 'react';
import * as THREE from 'three';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import '../../theme';
import type {Play} from '../../tactical/play.ts';
import {sample} from '../../tactical/play.ts';
import {Scene3D} from '../../t3d/Scene';
import type {PlayWithActions} from '../../t3d/rig.ts';
import {poseAt} from '../../t3d/rig.ts';
import {Athlete, SKINS, W3, kitOf} from '../../t3d/Athlete';
import {camera3At, toCam} from '../../t3d/camera3d.ts';
import type {Cam3, CamKey3} from '../../t3d/camera3d.ts';
import {useAssetsCommitted as useAssets} from '../stable/useAssetsCommitted'; // v33guard S2w4: race-free (was t3d/Probe.useAssets)
import {applyBrandTheme} from '../../t3d/brandTheme';
import {floorQuad, textTex, yawAxes} from '../../t3d/telestration3d';
import type {V2} from '../vi/analytics.ts';
import {viState} from '../vi/analytics.ts';
import type {SpaceField} from '../vis3/space.ts';
import {spaceField} from '../vis3/space.ts';
import {VIS3D} from '../vis3/VIS3D';
import type {Terrain} from './terrain.ts';
import {TR, terrainColour, terrainColumns, terrainOf, terrainRings, terrainShade, usefulW} from './terrain.ts';
import type {ChronoPlan} from './chrono.ts';
import {chronoPlan} from './chrono.ts';
import type {Tree} from './dtree.ts';
import {along, buildTree, labelAnchors, revealAt} from './dtree.ts';
import {treeCamFit} from './frame33.ts';

export const CX = {gold: '#E8C25A', deepGold: '#C9A24D', white: '#FFFFFF', navy: '#0B1C3D', ball: '#E0772E', ghostO: '#FFF4D6', ghostX: '#8FA6D6'};
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const smooth = (x: number) => { const u = clamp(x); return u * u * (3 - 2 * u); };
const RIM3: [number, number, number] = [0, 1.575, 3.05];
const mat = (color: string, opacity: number, additive = false, map?: THREE.Texture) => new THREE.MeshBasicMaterial({color, transparent: true, opacity: clamp(opacity),
  depthWrite: false, toneMapped: false, side: THREE.DoubleSide, ...(map ? {map} : {}), ...(additive ? {blending: THREE.AdditiveBlending} : {})});
const geo = (pos: number[], idx: number[], col?: number[]) => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  if (col) g.setAttribute('color', new THREE.Float32BufferAttribute(col, 4));
  g.setIndex(idx);
  return g;
};
/** flat ribbon of segments at their own height z (court metres) */
export const ribbon = (list: [V2, V2][], w: number, z: number) => {
  const pos: number[] = [], idx: number[] = [];
  for (const [a, b] of list) {
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, n: V2 = [-(b[1] - a[1]) / L * w / 2, (b[0] - a[0]) / L * w / 2], e: V2 = [(b[0] - a[0]) / L * w / 2, (b[1] - a[1]) / L * w / 2];
    const k = pos.length / 3;
    pos.push(...W3([a[0] - e[0] - n[0], a[1] - e[1] - n[1], z]), ...W3([b[0] + e[0] - n[0], b[1] + e[1] - n[1], z]),
      ...W3([b[0] + e[0] + n[0], b[1] + e[1] + n[1], z]), ...W3([a[0] - e[0] + n[0], a[1] - e[1] + n[1], z]));
    idx.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  return geo(pos, idx);
};
/** polyline -> segment list, truncated at arc fraction u, optionally dashed */
const polySegs = (p: V2[], u = 1, dash = 0, gap = 0): [V2, V2][] => {
  const L = p.slice(1).reduce((s, q, i) => s + Math.hypot(q[0] - p[i][0], q[1] - p[i][1]), 0), stop = L * clamp(u);
  const out: [V2, V2][] = [];
  let s = 0;
  for (let i = 1; i < p.length && s < stop; i++) {
    const a = p[i - 1], b = p[i], d = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (d < 1e-6) continue;
    const at = (x: number): V2 => [a[0] + (b[0] - a[0]) * (x / d), a[1] + (b[1] - a[1]) * (x / d)];
    const end = Math.min(d, stop - s);
    if (dash > 0) {
      for (let x = (Math.ceil(s / (dash + gap)) * (dash + gap)) - s; x < end; x += dash + gap) out.push([at(Math.max(0, x)), at(Math.min(end, x + dash))]);
    } else out.push([a, at(end)]);
    s += d;
  }
  return out;
};

// ===================================================================== EXPERIMENT 1: pressure terrain
const terrainMesh = (t: Terrain) => {
  const W = t.nx + 1, pos: number[] = [], col: number[] = [], idx: number[] = [];
  for (let iy = 0; iy <= t.ny; iy++) for (let ix = 0; ix <= t.nx; ix++) {
    const h = t.h[iy * W + ix];
    pos.push(...W3([t.x0 + ix * t.cell, t.y0 + iy * t.cell, 0.012 + h]));
    const c = terrainColour(h), k = terrainShade(t, ix, iy);
    col.push(c[0] * k, c[1] * k, c[2] * k, c[3]);
  }
  for (let iy = 0; iy < t.ny; iy++) for (let ix = 0; ix < t.nx; ix++) {
    const a = iy * W + ix, b = a + 1, c = a + W + 1, d = a + W;
    if (t.h[a] + t.h[b] + t.h[c] + t.h[d] <= 1e-6) continue;
    idx.push(a, b, c, a, c, d);
  }
  return geo(pos, idx, col);
};
/** light curtain: vertical gradient wall from the floor up to a ring at height z (reads the volume from low cameras) */
const curtain = (list: [V2, V2][], z: number, a0 = 0.04, a1 = 0.4) => {
  const pos: number[] = [], col: number[] = [], idx: number[] = [];
  for (const [a, b] of list) {
    const k = pos.length / 3;
    pos.push(...W3([a[0], a[1], 0.01]), ...W3([b[0], b[1], 0.01]), ...W3([b[0], b[1], z]), ...W3([a[0], a[1], z]));
    col.push(0.79, 0.63, 0.3, a0, 0.79, 0.63, 0.3, a0, 0.91, 0.76, 0.35, a1, 0.91, 0.76, 0.35, a1);
    idx.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  return geo(pos, idx, col);
};
const columnTex = (() => {
  let t: THREE.Texture | null = null;
  return () => {
    if (t) return t;
    const c = document.createElement('canvas'); c.width = 4; c.height = 128;
    const g = c.getContext('2d')!, gr = g.createLinearGradient(0, 0, 0, 128);
    gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.55, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,1)');
    g.fillStyle = gr; g.fillRect(0, 0, 4, 128);
    return (t = new THREE.CanvasTexture(c));
  };
})();

/** the terrain of ANY space field (basketball or another court: `w` = that court's useful-space weight) */
export const TerrainField: React.FC<{f: SpaceField; w?: (c: V2) => number; grow?: number; surface?: boolean; columns?: boolean; stride?: number}> = ({f, w = usefulW, grow = 1, surface = true, columns = true, stride}) => {
  const t = terrainOf(f, grow, w, stride);
  const rings = terrainRings(f, grow, TR.levels, w);
  const cols = columns ? terrainColumns(f, grow) : [];
  return (
    <group>
      {surface && <mesh geometry={terrainMesh(t)} material={new THREE.MeshBasicMaterial({vertexColors: true, transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide})} renderOrder={2} />}
      {rings[0] && <mesh key="curtain" geometry={curtain(rings[0].segs, 0.014 + rings[0].z)} material={new THREE.MeshBasicMaterial({vertexColors: true, transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide})} renderOrder={2} />}
      {rings.map((r, i) => (
        <mesh key={`ring${r.level}`} geometry={ribbon(r.segs, 0.06 + 0.012 * i, 0.016 + r.z)} material={mat(i === 0 ? '#FFF1C9' : CX.gold, 0.85 + 0.05 * i)} renderOrder={3} />
      ))}
      {cols.map((c) => (
        <group key={c.key}>
          <mesh position={W3([c.at[0], c.at[1], c.h / 2])} renderOrder={4}>
            <cylinderGeometry args={[c.r * 0.55, c.r, Math.max(0.01, c.h), 32, 1, true]} />
            <primitive object={mat(CX.gold, 0.85, true, columnTex())} attach="material" />
          </mesh>
          <mesh position={W3([c.at[0], c.at[1], 0.02])} rotation={[-Math.PI / 2, 0, 0]} renderOrder={4}>
            <ringGeometry args={[c.r * 0.92, c.r * 1.08, 48]} />
            <primitive object={mat(CX.gold, 0.9 * clamp(grow))} attach="material" />
          </mesh>
        </group>
      ))}
    </group>
  );
};
export const TerrainLayer: React.FC<{play: Play; pt: number; grow?: number; surface?: boolean; columns?: boolean}> = ({play, pt, ...rest}) =>
  <TerrainField f={spaceField(viState(play, pt))} {...rest} />;

// ===================================================================== EXPERIMENT 2: chronophotography
/** a legacy E2A athlete (rig pose of the canonical play at time t) with every material swapped for one translucent tint */
const GhostAthlete: React.FC<{play: Play; id: string; t: number; alpha: number; team: 'O' | 'X'; idx: number}> = ({play, id, t, alpha, team, idx}) => {
  const ref = useRef<THREE.Group>(null);
  const f = sample(play, t), lag = sample(play, Math.max(0, t - 0.2)).ball.pos;
  const pose = poseAt(play as PlayWithActions, id, t, {holder: f.ball.holder, pos: f.ball.pos, lag}, RIM3);
  // ghost tint = the team's own jersey (white kits darkened to a cool grey so they still read on light wood)
  const tint = useMemo(() => { const c = new THREE.Color(kitOf(play as {kitSet?: string}, team).jersey); const hsl = {h: 0, s: 0, l: 0}; c.getHSL(hsl); if (hsl.l > 0.7) c.setHSL(0.6, 0.12, 0.62); return c; }, [play, team]);
  const gm = useMemo(() => new THREE.MeshBasicMaterial({color: tint, transparent: true, opacity: alpha, depthWrite: true, toneMapped: false}), [tint, alpha]);
  useLayoutEffect(() => {
    ref.current?.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { m.material = gm; m.castShadow = false; m.renderOrder = 1; } });
  });
  return <group ref={ref}><Athlete pose={pose} team={team} num={id.slice(1)} skin={SKINS[idx % SKINS.length]} /></group>;
};

export const ChronoLayer: React.FC<{play: Play; plan: ChronoPlan}> = ({play, plan}) => {
  const pts = plan.ballPath;
  const tube = pts.length > 1 ? new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...W3(p)))), Math.max(8, pts.length * 2), 0.022, 6, false) : null;
  return (
    <group>
      {plan.ghosts.map((g) => {
        const sp = play.players.find((p) => p.id === g.id)!;
        return <GhostAthlete key={`${g.id}@${g.t}`} play={play} id={g.id} t={g.t} alpha={g.alpha} team={sp.team} idx={play.players.indexOf(sp)} />;
      })}
      {plan.ghosts.map((g) => { const p = sample(play, g.t).players[g.id].pos; return (
        <mesh key={`d${g.id}@${g.t}`} position={W3([p[0], p[1], 0.012])} rotation={[-Math.PI / 2, 0, 0]} renderOrder={2}>
          <circleGeometry args={[0.32, 32]} />
          <primitive object={mat(CX.gold, g.alpha * 0.9)} attach="material" />
        </mesh>); })}
      {tube && <mesh geometry={tube} material={mat(CX.ball, 0.8)} renderOrder={3} />}
      {plan.beads.map((b) => (
        <mesh key={`b${b.t}`} position={W3(b.p)} renderOrder={3}>
          <sphereGeometry args={[0.13, 20, 14]} />
          <primitive object={new THREE.MeshBasicMaterial({color: CX.ball, transparent: true, opacity: 0.25 + b.alpha, toneMapped: false})} attach="material" />
        </mesh>
      ))}
    </group>
  );
};

// ===================================================================== EXPERIMENT 3: decision tree
const floorLabel = (text: string, color: string, at0: V2, yaw: number, h: number, key: string, op = 1, halfW = 5.4) => {
  const {tex, aspect} = textTex(text, color, true);
  const {right, up} = yawAxes(yaw);
  // keep the whole plate inside the 9:16 framing (|x| <= halfW): labels never get cut at the frame edge
  const w2 = (h * aspect) / 2, at: V2 = [Math.max(-halfW + w2, Math.min(halfW - w2, at0[0])), at0[1]];
  return <mesh key={key} geometry={floorQuad(at, right, up, h * aspect, h, 0.03)} material={mat('#FFFFFF', op, false, tex)} renderOrder={6} />;
};
export const TreeLayer: React.FC<{tree: Tree; chosen: string; pt: number; grow: number; yaw: number}> = ({tree, chosen, pt, grow, yaw}) => {
  const anchors = labelAnchors(tree);
  return (
    <group>
      <mesh geometry={ribbon(polySegs(tree.trunk), 0.13, 0.016)} material={mat(CX.white, 0.8)} renderOrder={4} />
      <mesh position={W3([tree.root[0], tree.root[1], 0.02])} rotation={[-Math.PI / 2, 0, 0]} renderOrder={5}>
        <ringGeometry args={[0.38, 0.5, 48]} />
        <primitive object={mat(CX.gold, 0.95)} attach="material" />
      </mesh>
      {floorLabel(`DECISION ${tree.T.toFixed(2)} s`, CX.gold, [tree.root[0], tree.root[1] + 1.05], yaw, 0.62, 'rootlab', clamp(grow * 2))}
      {tree.branches.map((b, i) => {
        const isC = b.id === chosen;
        const u = isC ? Math.max(grow, revealAt(b, tree.T, pt)) : grow;
        const end = b.path[b.path.length - 1];
        const dim = isC ? 1 : pt > tree.T + 0.05 ? 0.45 : 0.8;
        return (
          <group key={b.id}>
            <mesh geometry={ribbon(polySegs(b.path, isC ? 1 : u, isC ? 0 : 0.35, isC ? 0 : 0.22), isC ? 0.07 : 0.09, 0.017)} material={mat(isC ? CX.gold : CX.white, isC ? 0.35 : 0.7 * dim)} renderOrder={4} />
            {isC && <mesh geometry={ribbon(polySegs(b.path, u), 0.2, 0.018)} material={mat(CX.gold, 0.95)} renderOrder={5} />}
            {u > 0.98 && (
              <mesh position={W3([end[0], end[1], 0.02])} rotation={[-Math.PI / 2, 0, 0]} renderOrder={5}>
                <circleGeometry args={[0.24, 32]} />
                <primitive object={mat(isC ? CX.gold : CX.white, dim)} attach="material" />
              </mesh>
            )}
            {u > 0.6 && floorLabel(b.label, isC ? CX.gold : CX.white, anchors[i], yaw, isC ? 0.72 : 0.6, `lab${b.id}`, dim * smooth((u - 0.6) / 0.3))}
          </group>
        );
      })}
    </group>
  );
};

/** chase camera along the chosen branch: overview before T, blends into a high chase cam that looks ahead on the path */
export const treeCam = (tree: Tree, chosen: string, pt: number, overview: Cam3): Cam3 => {
  const b = tree.branches.find((x) => x.id === chosen)!;
  const u = revealAt(b, tree.T, pt);
  let dx = 0, dy = 0;
  for (let k = -3; k <= 3; k++) { const d = along(b.path, u + 0.04 * k).dir; dx += d[0]; dy += d[1]; }
  const L = Math.hypot(dx, dy) || 1;
  // keep the basket side readable: never look away from the basket by more than ~70 degrees (no reverse shots)
  let dir: V2 = [dx / L, dy / L];
  if (dir[1] > 0.35) dir = [Math.sign(dir[0] || 1) * 0.94, 0.34];
  const tg = along(b.path, Math.min(1, u + 0.12)).at;
  const target: [number, number, number] = [tg[0] * 0.8, tg[1] * 0.85 + 0.3, 0.3];
  const pos: [number, number, number] = [target[0] - dir[0] * 6.5, target[1] - dir[1] * 6.5 + 4.5, 10.5];
  const w = smooth((pt - tree.T) / 0.9);
  const lerp = (a: number[], c: number[]) => a.map((x, i) => x + (c[i] - x) * w) as [number, number, number];
  return {pos: lerp(overview.pos, pos), target: lerp(overview.target, target), up: [0, 0, 1], fov: overview.fov + (46 - overview.fov) * w};
};

// ===================================================================== preview composition
export type Exp11Mode = 'terrain' | 'flat' | 'chrono' | 'tree' | 'plain';
export type Exp11Props = {mode: Exp11Mode; play: Play;
  /** tree mode: every branch-engine variant (play = the chosen one) */ variants?: Play[];
  t0: number; t1: number; rate: number;
  /** seconds of build-up (grow 0 -> 1) at t0 before the play runs */ hold?: number;
  cams: CamKey3[];
  /** tree mode: true = FIXED chase (wave 3 treeCamFit: whole tree in the safe area every frame); 'legacy' = wave-2 chase */ fly?: boolean | 'legacy'; chronoT?: [number, number]; chronoPlayers?: string[]; build?: boolean;
  surface?: boolean; tag?: string; caption?: string; legend?: string};
export const exp11Frames = (p: {t0: number; t1: number; rate: number; hold?: number}, fps = 30) =>
  (p.rate > 0 ? Math.max(1, Math.ceil((((p.t1 - p.t0) / p.rate) + (p.hold ?? 0)) * fps) + 1) : 1);

export const Exp11Lab: React.FC<Exp11Props> = (p) => {
  applyBrandTheme(undefined);
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const logo = useAssets();
  const lt = frame / fps, hold = p.hold ?? 0;
  const grow = hold > 0 ? smooth(lt / hold) : 1;
  const pt = p.rate > 0 ? Math.min(p.t1, p.t0 + Math.max(0, lt - hold) * p.rate) : p.t1;
  const tree = useMemo(() => (p.mode === 'tree' && p.variants ? buildTree(p.variants) : null), [p.mode, p.variants]);
  const plan = useMemo(() => (p.mode === 'chrono' && !p.build ? chronoPlan(p.play, p.chronoT?.[0] ?? p.t0, p.chronoT?.[1] ?? p.t1, {players: p.chronoPlayers}) : null), [p.mode, p.play, p.chronoT, p.chronoPlayers, p.build, p.t0, p.t1]);
  if (!logo) return null;
  let cam = camera3At(p.play, p.cams, pt, pt);
  if (tree && p.fly) cam = p.fly === 'legacy' ? treeCam(tree, p.play.id, pt, cam) : treeCamFit(tree, p.play.id, pt, cam, undefined, width, height);
  const yaw = (Math.atan2(-(cam.pos[0] - cam.target[0]), cam.pos[1] - cam.target[1]) * 180) / Math.PI;
  const cplan = p.mode === 'chrono' ? plan ?? chronoPlan(p.play, p.chronoT?.[0] ?? p.t0, p.chronoT?.[1] ?? p.t1, {players: p.chronoPlayers, upTo: pt}) : null;
  return (
    <AbsoluteFill style={{background: '#050A15'}}>
      <Scene3D play={p.play as PlayWithActions} pt={pt} cam={cam} W={width} H={height} logo={logo} env="cinema" athleteRenderer="v33">
        {p.mode === 'terrain' && <TerrainLayer play={p.play} pt={pt} grow={grow} surface={p.surface ?? true} />}
        {p.mode === 'flat' && <VIS3D play={p.play} pt={pt} layers={['space']} variant={{space: 'D'}} yaw={yaw} cam={cam} viewW={width} viewH={height} />}
        {cplan && <ChronoLayer play={p.play} plan={cplan} />}
        {tree && <TreeLayer tree={tree} chosen={p.play.id} pt={pt} grow={grow} yaw={yaw} />}
      </Scene3D>
      {p.tag && <div style={{position: 'absolute', top: 70, left: 60, font: '800 44px Inter, sans-serif', letterSpacing: 4, color: CX.deepGold}}>{p.tag}</div>}
      {p.legend && <div style={{position: 'absolute', top: 130, left: 60, right: 60, font: '600 34px Inter, sans-serif', color: 'rgba(255,255,255,0.85)'}}>{p.legend}</div>}
      {p.caption && <div style={{position: 'absolute', bottom: 150, left: 60, right: 60, font: '400 76px Anton, Impact, sans-serif', color: '#FFFFFF', textTransform: 'uppercase', lineHeight: 1.05}}>{p.caption}</div>}
    </AbsoluteFill>
  );
};

export {toCam, TR};
