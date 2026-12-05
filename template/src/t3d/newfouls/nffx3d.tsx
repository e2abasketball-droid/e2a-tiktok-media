// EuroLeague new fouls (2026-12-05): LOCAL 3D foul-analysis effects for this video only (used by the local composition
// Tactical3DNF). Pure functions of (play, pt, age): seek-safe. Colours: disruptive orange/gold, flagrant red.
//   nfContact {player, hand, at, color}  glow + one pulse ring + a short light sweep exactly at the attacker's contact
//             hand (the solved V3.3 hand tip at play time `at`: the same point the mesh hand touches)
//   nfHalo    {player, color}            the offending player picked out: soft additive halo behind the body + a thin
//             floor ring (a light "outline" that never covers the action)
//   nfArrow   {player, at, toward, len, color} animated floor arrow from the player's position (play time `at`) toward a court
//             point (transition direction), drawn in over 0.35 s
import React from 'react';
import * as THREE from 'three';
import type {V3} from '../../tactical/geometry.ts';
import type {Play} from '../../tactical/play.ts';
import {posAt} from '../../tactical/play.ts';
import {W3} from '../Athlete';
import {motionV33} from '../realism-v3-3/motion33.ts';
import {PLAYER3D_V32} from '../realism-v3-2/index.ts';

export type NFFxOv =
  | {type: 'nfContact'; player: string; hand: 0 | 1; at: number; color?: string; size?: number}
  | {type: 'nfHalo'; player: string; color?: string; at?: number}
  | {type: 'nfArrow'; player: string; at: number; toward: [number, number]; len?: number; color?: string};

const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const glowTex = (() => {
  let t: THREE.Texture | null = null;
  return () => {
    if (t) return t;
    const c = document.createElement('canvas');
    c.width = c.height = 128;
    const g = c.getContext('2d')!;
    const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, 'rgba(255,255,255,1)');
    gr.addColorStop(0.3, 'rgba(255,255,255,0.45)');
    gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr;
    g.fillRect(0, 0, 128, 128);
    t = new THREE.CanvasTexture(c);
    return t;
  };
})();
const spr = (col: string, op: number, depthTest = false) =>
  new THREE.SpriteMaterial({color: col, map: glowTex(), transparent: true, opacity: op, depthWrite: false, depthTest, toneMapped: false, blending: THREE.AdditiveBlending});
const add = (col: string, op: number, depthTest = true) =>
  new THREE.MeshBasicMaterial({color: col, transparent: true, opacity: op, depthWrite: false, depthTest, toneMapped: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide});
const plain = (col: string, op: number) =>
  new THREE.MeshBasicMaterial({color: col, transparent: true, opacity: op, depthWrite: false, toneMapped: false, side: THREE.DoubleSide});

const rigOf = (play: Play, id: string) => PLAYER3D_V32[play.players.find((p) => p.id === id)?.team === 'X' ? 'def' : 'off'].rig;

export const NFFx3D: React.FC<{play: Play; pt: number; o: NFFxOv & {age: number; dur: number}; a: number}> = ({play, pt, o, a}) => {
  const age = o.age;
  switch (o.type) {
    case 'nfContact': {
      const m = motionV33(play, o.player, o.at, rigOf(play, o.player));
      if (!m) return null;
      const p = m.arms.tip[o.hand];
      const col = o.color ?? '#F28C28';
      const k = o.size ?? 1;
      const pr = eo(age / 0.5);
      const decay = Math.exp(-age / 0.45);
      const hold = 0.32;
      const sweep = eo(age / 0.38);
      return (
        <group position={W3(p as V3)}>
          {/* core glow (stays, softly) */}
          <sprite scale={k * (0.34 + 0.1 * pr)} material={spr(col, a * (hold + 0.55 * decay))} />
          <sprite scale={k * 0.14} material={spr('#FFFFFF', a * (0.35 + 0.5 * decay))} />
          {/* one expanding pulse (camera-facing) */}
          <sprite scale={k * (0.18 + 0.55 * pr)} material={spr(col, a * 0.55 * (1 - pr))} />
          {/* controlled light sweep: a thin bright streak that crosses the contact once */}
          {sweep < 1 && <sprite position={[(sweep - 0.5) * 0.5 * k, 0, 0]} scale={[0.5 * k, 0.05 * k, 1]} material={spr('#FFF6E0', a * 0.7 * (1 - sweep))} />}
        </group>
      );
    }
    case 'nfHalo': {
      const t = o.at ?? pt;
      const m = motionV33(play, o.player, t, rigOf(play, o.player));
      if (!m) return null;
      const col = o.color ?? '#F28C28';
      const u = eo(age / 0.3);
      const b = m.body;
      const mid: V3 = [(b.pelvis[0] + b.chest[0]) / 2, (b.pelvis[1] + b.chest[1]) / 2, (b.pelvis[2] + b.chest[2]) / 2];
      const breathe = 0.85 + 0.15 * Math.sin(age * 5.2);
      return (
        <group>
          {/* soft halo behind the body (depth-tested so it reads as a rim light around the silhouette) */}
          <sprite position={W3(mid)} scale={[1.25 * u, 2.25 * u, 1]} material={spr(col, a * 0.28 * breathe, true)} />
          {/* thin floor ring */}
          <mesh position={W3([b.root[0], b.root[1], 0.012])} rotation={[-Math.PI / 2, 0, 0]} material={add(col, a * 0.9)}>
            <ringGeometry args={[0.5 * u, 0.5 * u + 0.035, 64]} />
          </mesh>
          <mesh position={W3([b.root[0], b.root[1], 0.011])} rotation={[-Math.PI / 2, 0, 0]} material={add(col, a * 0.18)}>
            <circleGeometry args={[0.5 * u, 48]} />
          </mesh>
        </group>
      );
    }
    case 'nfArrow': {
      const p0 = posAt(play.tracks[o.player], o.at);
      const dx = o.toward[0] - p0[0], dy = o.toward[1] - p0[1];
      const L0 = Math.hypot(dx, dy);
      const L = Math.min(o.len ?? 3.2, L0) * eo(age / 0.35);
      if (L < 0.05) return null;
      const ang = Math.atan2(dy, dx);
      const col = o.color ?? '#F28C28';
      const head = Math.min(0.55, L * 0.45);
      const shaft = L - head * 0.8;
      // a flat group on the floor: local x = along the arrow
      return (
        <group position={W3([p0[0], p0[1], 0.02])} rotation={[-Math.PI / 2, 0, ang]}>
          <mesh position={[0.35 + shaft / 2, 0, 0]} material={plain(col, a * 0.92)}>
            <planeGeometry args={[Math.max(0.01, shaft - 0.35), 0.13]} />
          </mesh>
          <mesh position={[0.35 + shaft / 2, 0, 0.001]} material={add(col, a * 0.35)}>
            <planeGeometry args={[Math.max(0.01, shaft - 0.35), 0.34]} />
          </mesh>
          <mesh position={[0.35 + shaft, 0, 0]} rotation={[0, 0, -Math.PI / 2]} material={plain(col, a * 0.95)}>
            <shapeGeometry args={[(() => {
              const s = new THREE.Shape();
              s.moveTo(-head * 0.55, 0);
              s.lineTo(head * 0.55, 0);
              s.lineTo(0, head);
              s.lineTo(-head * 0.55, 0);
              return s;
            })()]} />
          </mesh>
        </group>
      );
    }
    default:
      return null;
  }
};
