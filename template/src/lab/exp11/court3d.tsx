// E2A INNOVATION LAB S2 (2026-12-21) - WAVE 2 "exp11" EXPERIMENT 4: the same floor-graphics + terrain stack on another
// court (handball / futsal), drawn from a CourtSpec (courts.ts). Own minimal ThreeCanvas scene (floor, lines, goal,
// player tokens) because Scene3D is a basketball arena by design; the TERRAIN, ribbons and materials are the exact
// components used on the basketball court (EXP11.tsx). Lab only: no football / futsal pipeline imported or changed.
import React from 'react';
import * as THREE from 'three';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {AbsoluteFill, useVideoConfig} from 'remotion';
import '../../theme';
import {W3} from '../../t3d/Athlete';
import type {Cam3, Orbit} from '../../t3d/camera3d.ts';
import {toCam} from '../../t3d/camera3d.ts';
import type {V2} from '../vi/analytics.ts';
import type {Body, CourtSpec} from './courts.ts';
import {SCENES, distToGoalLine, fieldOn, primPoints} from './courts.ts';
import {CX, TerrainField, ribbon} from './EXP11';
import {terrainOf} from './terrain.ts';

const CamSync: React.FC<{cam: Cam3}> = ({cam}) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  camera.position.set(...W3(cam.pos));
  camera.up.set(...W3(cam.up));
  camera.lookAt(...W3(cam.target));
  camera.fov = cam.fov; camera.near = 0.1; camera.far = 150;
  camera.updateProjectionMatrix();
  return null;
};
const lineMat = new THREE.MeshBasicMaterial({color: '#FFFFFF', transparent: true, opacity: 0.92, depthWrite: false, toneMapped: false, side: THREE.DoubleSide});
const primSegs = (spec: CourtSpec): [V2, V2][] => {
  const out: [V2, V2][] = [];
  for (const p of spec.lines) {
    if (p.k === 'dot') continue;
    const pts = primPoints(p, 0.08);
    if (p.dash) {
      // dashed: walk the polyline and keep every other dash-length piece
      let acc = 0, on = true;
      for (let i = 1; i < pts.length; i++) {
        const a = pts[i - 1], b = pts[i], L = Math.hypot(b[0] - a[0], b[1] - a[1]);
        let s = 0;
        while (s < L - 1e-9) {
          const step = Math.min(L - s, p.dash - acc), u0 = s / L, u1 = (s + step) / L;
          if (on) out.push([[a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0], [a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1]]);
          s += step; acc += step;
          if (acc >= p.dash - 1e-9) { acc = 0; on = !on; }
        }
      }
    } else for (let i = 1; i < pts.length; i++) out.push([pts[i - 1], pts[i]]);
  }
  return out;
};
/** goal-area fill (handball: the 6 m D in a lighter tone), as a triangle fan on the floor */
const zoneGeo = (spec: CourtSpec) => {
  const pos: number[] = [], idx: number[] = [];
  const pts: V2[] = [];
  for (let k = 0; k <= 60; k++) { const a = Math.PI - (Math.PI * k) / 60; const side = a > Math.PI / 2 ? -spec.goalW / 2 : spec.goalW / 2; pts.push([side + Math.cos(a) * 6, Math.sin(a) * 6]); }
  pos.push(...W3([0, 0, 0.004]));
  for (const p of pts) pos.push(...W3([p[0], p[1], 0.004]));
  for (let k = 1; k < pts.length; k++) idx.push(0, k, k + 1);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); return g;
};
const Goal: React.FC<{w: number}> = ({w}) => {
  const m = new THREE.MeshStandardMaterial({color: '#F2F2F2', roughness: 0.5});
  return (
    <group>
      {[-w / 2, w / 2].map((x) => <mesh key={x} position={W3([x, -0.04, 1])} material={m}><cylinderGeometry args={[0.04, 0.04, 2, 12]} /></mesh>)}
      <mesh position={W3([0, -0.04, 2])} rotation={[0, 0, Math.PI / 2]} material={m}><cylinderGeometry args={[0.04, 0.04, w + 0.08, 12]} /></mesh>
      <mesh position={W3([0, -0.6, 1])} rotation={[0, 0, 0]}>
        <boxGeometry args={[w, 2, 0.02]} />
        <meshStandardMaterial color="#DDE3EA" transparent opacity={0.25} />
      </mesh>
    </group>
  );
};
const Token: React.FC<{b: Body}> = ({b}) => {
  const col = b.gk ? '#E8C25A' : b.team === 'O' ? '#1E5BD8' : '#F4F4F4';
  const sp = Math.hypot(b.v[0], b.v[1]);
  return (
    <group>
      <mesh position={W3([b.p[0], b.p[1], 0.85])}><capsuleGeometry args={[0.24, 1.2, 6, 16]} /><meshStandardMaterial color={col} roughness={0.6} /></mesh>
      <mesh position={W3([b.p[0], b.p[1], 1.72])}><sphereGeometry args={[0.13, 16, 12]} /><meshStandardMaterial color="#8D5A3B" roughness={0.7} /></mesh>
      {sp > 0.3 && <mesh geometry={ribbon([[b.p, [b.p[0] + b.v[0] * 0.6, b.p[1] + b.v[1] * 0.6]]], 0.09, 0.02)} material={new THREE.MeshBasicMaterial({color: b.team === 'O' ? CX.gold : '#FFFFFF', transparent: true, opacity: 0.9, depthWrite: false})} />}
    </group>
  );
};

export type CourtLabProps = {scene: keyof typeof SCENES | string; orbit: Orbit; terrain?: boolean; tag?: string};
export const CourtLab: React.FC<CourtLabProps> = ({scene, orbit, terrain = true, tag}) => {
  const {width, height} = useVideoConfig();
  const sc = SCENES[scene];
  const f = fieldOn(sc.spec, sc.bodies);
  const vol = terrainOf(f, 1, sc.spec.useful).volume;
  const s = sc.spec, cx = (s.x0 + s.x1) / 2, cy = (s.y0 + s.y1) / 2;
  return (
    <AbsoluteFill style={{background: '#050A15'}}>
      <ThreeCanvas width={width} height={height} linear flat>
        <CamSync cam={toCam(orbit)} />
        <ambientLight intensity={2.2} />
        <directionalLight position={[-6, 14, 8]} intensity={2.2} />
        <mesh position={W3([cx, cy - 1, -0.01])} rotation={[-Math.PI / 2, 0, 0]}>
          <planeGeometry args={[s.x1 - s.x0 + 6, s.y1 - s.y0 + 6]} />
          <meshStandardMaterial color="#141B2B" roughness={0.9} />
        </mesh>
        <mesh position={W3([cx, cy, 0])} rotation={[-Math.PI / 2, 0, 0]}>
          <planeGeometry args={[s.x1 - s.x0, s.y1 - s.y0]} />
          <meshStandardMaterial color={s.floor} roughness={0.8} />
        </mesh>
        {s.zone && <mesh geometry={zoneGeo(s)}><meshStandardMaterial color={s.zone} roughness={0.8} /></mesh>}
        <mesh geometry={ribbon(primSegs(s), 0.08, 0.008)} material={lineMat} />
        {s.lines.filter((p) => p.k === 'dot').map((p, i) => p.k === 'dot' && (
          <mesh key={i} position={W3([p.c[0], p.c[1], 0.009])} rotation={[-Math.PI / 2, 0, 0]} material={lineMat}><circleGeometry args={[p.r, 20]} /></mesh>))}
        <Goal w={s.goalW} />
        {terrain && <TerrainField f={f} w={s.useful} columns={false} stride={1} />}
        {sc.bodies.map((b) => <Token key={b.id} b={b} />)}
      </ThreeCanvas>
      {tag && <div style={{position: 'absolute', top: 70, left: 60, font: '800 44px Inter, sans-serif', letterSpacing: 4, color: CX.deepGold}}>{tag}</div>}
      <div style={{position: 'absolute', top: 130, left: 60, right: 60, font: '600 34px Inter, sans-serif', color: 'rgba(255,255,255,0.85)'}}>
        {s.name} · {sc.note}{terrain ? ` · offence volume ${vol} m³` : ''}
      </div>
      <div style={{position: 'absolute', bottom: 90, left: 60, right: 60, font: '500 30px Inter, sans-serif', color: 'rgba(255,255,255,0.7)'}}>
        same space model + terrain as the basketball court · only the CourtSpec changes{s.id === 'handball' ? ' (goal area excluded by rule)' : ''}
      </div>
    </AbsoluteFill>
  );
};
export {distToGoalLine};
