// E2A rule-explainer basket effects (2026-12-04, "EuroLeague vs NBA: the basket interference rule"). Opt-in ov3
// types, pure functions of (play, play time, age): a seek replays them, freezes and rewinds carry them. Nothing here
// changes an existing overlay or the court; shots that do not list these types render exactly as before.
//   rimGlow   {color, style?: 'contact' | 'confirm' | 'alert', angle?: radians, peak?: s}
//             'contact' (gold): a bright arc sweeps ONCE round the ring from the contact angle (both ways, meeting
//             at the opposite side), the tube glows and decays (~0.45 s), a small pulse ring expands at the contact
//             point. 'confirm' (green): the whole ring lights, one soft pulse, then settles to a faint hold.
//             'alert' (red): a short hard pulse, then a faint hold.
//   rimCyl    {color?, alertAt?: s (age), h?: m, grow?: s, opacity?: number}
//             the NBA imaginary cylinder: real 3D geometry on the ring (radius = the ring), rises from the ring over
//             `grow` s, translucent wall (no depth write: the ball and the hand stay visible), thin illuminated
//             top / bottom rings and fine vertical edges; from `alertAt` it turns red with one restrained pulse.
//   contactFlash {color, at?: play time (default the play's v33tip time), player?}  a controlled glow + one ring at
//             the exact contact point (ball surface on the side of the touching hand), ~0.6 s.
import React from 'react';
import * as THREE from 'three';
import type {V3} from '../tactical/geometry.ts';
import {FIBA} from '../tactical/geometry.ts';
import type {Play} from '../tactical/play.ts';
import {W3} from './Athlete';
import {ballV33} from './realism-v3-3/motion33.ts';

export type RimFxOv =
  | {type: 'rimGlow'; color?: string; style?: 'contact' | 'confirm' | 'alert'; angle?: number}
  | {type: 'rimCyl'; color?: string; alertAt?: number; h?: number; grow?: number; opacity?: number}
  | {type: 'contactFlash'; color?: string; at?: number; player?: string};

const RIM: V3 = [FIBA.basket[0], FIBA.basket[1], FIBA.rimZ];
const R = FIBA.rimR;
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
    gr.addColorStop(0.35, 'rgba(255,255,255,0.42)');
    gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr;
    g.fillRect(0, 0, 128, 128);
    t = new THREE.CanvasTexture(c);
    return t;
  };
})();
// vertical fade for the cylinder wall (opaque at the ring, fading toward the top)
const wallTex = (() => {
  let t: THREE.Texture | null = null;
  return () => {
    if (t) return t;
    const c = document.createElement('canvas');
    c.width = 4;
    c.height = 256;
    const g = c.getContext('2d')!;
    const gr = g.createLinearGradient(0, 256, 0, 0);
    gr.addColorStop(0, 'rgba(255,255,255,1)');
    gr.addColorStop(0.55, 'rgba(255,255,255,0.55)');
    gr.addColorStop(1, 'rgba(255,255,255,0.08)');
    g.fillStyle = gr;
    g.fillRect(0, 0, 4, 256);
    t = new THREE.CanvasTexture(c);
    return t;
  };
})();
const add = (col: string, op: number, depthTest = true) =>
  new THREE.MeshBasicMaterial({color: col, transparent: true, opacity: op, depthWrite: false, depthTest, toneMapped: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide});
const spr = (col: string, op: number, depthTest = true) =>
  new THREE.SpriteMaterial({color: col, map: glowTex(), transparent: true, opacity: op, depthWrite: false, depthTest, toneMapped: false, blending: THREE.AdditiveBlending});
const addMap = (col: string, op: number) =>
  new THREE.MeshBasicMaterial({color: col, map: glowTex(), transparent: true, opacity: op, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide});
const plain = (col: string, op: number) =>
  new THREE.MeshBasicMaterial({color: col, transparent: true, opacity: op, depthWrite: false, toneMapped: false, side: THREE.DoubleSide});
const mixCol = (a: string, b: string, u: number) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), clamp(u)).getHexString();
const ringPt = (ang: number, z = RIM[2]): V3 => [RIM[0] + Math.cos(ang) * R, RIM[1] + Math.sin(ang) * R, z];

/** a glowing arc of the ring between two angles (radians, world xy) */
const Arc: React.FC<{a0: number; a1: number; col: string; op: number; tube?: number}> = ({a0, a1, col, op, tube = 0.016}) => {
  if (op <= 0.003 || Math.abs(a1 - a0) < 1e-3) return null;
  // torus in its own xy plane, arc from 0 to |a1-a0|; the group maps local xy -> world xy (W3 swaps y/z)
  const len = Math.abs(a1 - a0);
  const start = Math.min(a0, a1);
  return (
    <group position={W3(RIM)} rotation={[-Math.PI / 2, 0, 0]}>
      <mesh rotation={[0, 0, start]} material={add(col, op)}>
        <torusGeometry args={[R, tube, 8, Math.max(6, Math.round(64 * len / (2 * Math.PI))), len]} />
      </mesh>
    </group>
  );
};

export const RimFx3D: React.FC<{play: Play; pt: number; o: RimFxOv & {age: number; dur: number}; a: number}> = ({play, pt, o, a}) => {
  const age = o.age;
  switch (o.type) {
    case 'rimGlow': {
      const col = o.color ?? (o.style === 'confirm' ? '#2FBF71' : o.style === 'alert' ? '#E5483A' : '#E9C46A');
      const st = o.style ?? 'contact';
      if (st === 'contact') {
        const ang = o.angle ?? 0;
        // the sweep: two bright heads leave the contact angle and meet on the far side in 0.32 s
        const s = eo(age / 0.32) * Math.PI;
        const tail = 0.9; // radians of fading tail behind each head
        const decay = Math.exp(-Math.max(0, age - 0.12) / 0.28);
        const hold = 0.22 * Math.exp(-Math.max(0, age - 0.5) / 0.6);
        const tube = 0.5 + 0.5 * decay;
        const pr = eo(age / 0.42);
        const cp = ringPt(ang);
        return (
          <group>
            {/* whole-ring warm glow that decays (energy decay) */}
            <Arc a0={0} a1={2 * Math.PI} col={col} op={a * (0.55 * decay + hold)} tube={0.02} />
            {/* the two sweeping heads with tails */}
            <Arc a0={ang + Math.max(0, s - tail)} a1={ang + s} col="#FFF3C9" op={a * 0.95 * tube} tube={0.019} />
            <Arc a0={ang - s} a1={ang - Math.max(0, s - tail)} col="#FFF3C9" op={a * 0.95 * tube} tube={0.019} />
            {/* soft localized bloom at the contact point + one expanding pulse ring (horizontal) */}
            <sprite position={W3(cp)} scale={0.42 + 0.25 * pr} material={spr(col, a * 0.75 * decay, false)} />
            <mesh position={W3([cp[0], cp[1], cp[2] + 0.005])} rotation={[-Math.PI / 2, 0, 0]} scale={0.06 + 0.32 * pr} material={add('#FFF3C9', a * 0.8 * (1 - pr))}>
              <ringGeometry args={[0.8, 1.0, 48]} />
            </mesh>
          </group>
        );
      }
      // confirm (green) / alert (red): whole ring, one pulse, faint hold
      const k = st === 'alert' ? 0.22 : 0.4;
      const pulse = Math.exp(-age / k) * (1 - Math.exp(-age / 0.04));
      const hold = st === 'alert' ? 0.45 : 0.4;
      const pr = eo(age / (st === 'alert' ? 0.35 : 0.55));
      return (
        <group>
          <Arc a0={0} a1={2 * Math.PI} col={col} op={a * Math.min(1, hold + 0.8 * pulse)} tube={0.017 + 0.01 * pulse} />
          <mesh position={W3(RIM)} rotation={[-Math.PI / 2, 0, 0]} scale={1 + 0.9 * pr} material={add(col, a * 0.55 * (1 - pr))}>
            <ringGeometry args={[R * 0.96, R * 1.12, 64]} />
          </mesh>
          <mesh position={W3([RIM[0], RIM[1], RIM[2] + 0.002])} rotation={[-Math.PI / 2, 0, 0]} scale={R * 4.2} material={addMap(col, a * (0.16 + 0.3 * pulse))}>
            <planeGeometry args={[1, 1]} />
          </mesh>
        </group>
      );
    }
    case 'rimCyl': {
      const H = o.h ?? 1.45;
      const g = eo(age / (o.grow ?? 0.9));
      const h = Math.max(0.002, H * g);
      const base = o.color ?? '#E9C46A';
      const red = '#E5483A';
      const ra = o.alertAt ?? Infinity;
      const ru = clamp((age - ra) / 0.18);
      const col = mixCol(base, red, ru);
      const pulse = age >= ra ? Math.exp(-(age - ra) / 0.3) : 0;
      const op = (o.opacity ?? 0.16) * (1 + 0.6 * pulse);
      const ribs = 16;
      const top: V3 = [RIM[0], RIM[1], RIM[2] + h];
      return (
        <group>
          {/* wall: open cylinder, vertical fade, no depth write (ball and hand stay visible through it) */}
          <mesh position={W3([RIM[0], RIM[1], RIM[2] + h / 2])} material={new THREE.MeshBasicMaterial({color: col, map: wallTex(), transparent: true, opacity: a * op, depthWrite: false, toneMapped: false, side: THREE.DoubleSide})}>
            <cylinderGeometry args={[R, R, h, 72, 1, true]} />
          </mesh>
          {/* fine vertical edges */}
          {Array.from({length: ribs}, (_, i) => {
            const an = (i / ribs) * 2 * Math.PI;
            const p = ringPt(an, RIM[2] + h / 2);
            return (
              <mesh key={i} position={W3(p)} material={plain(col, a * (0.28 + 0.3 * pulse))}>
                <cylinderGeometry args={[0.0035, 0.0035, h, 4, 1]} />
              </mesh>
            );
          })}
          {/* illuminated rings: at the rim and at the rising top */}
          <Arc a0={0} a1={2 * Math.PI} col={col} op={a * (0.7 + 0.3 * pulse)} tube={0.008} />
          <group position={W3(top)} rotation={[-Math.PI / 2, 0, 0]}>
            <mesh material={add(col, a * (0.9 * (1 - 0.35 * g) + 0.3 * pulse))}>
              <torusGeometry args={[R, 0.008, 8, 72]} />
            </mesh>
            <mesh material={add(col, a * 0.12 * (1 - g))}>
              <circleGeometry args={[R, 72]} />
            </mesh>
          </group>
        </group>
      );
    }
    case 'contactFlash': {
      const tip = (play as {v33tip?: Record<string, {t: number; out: V3}>}).v33tip;
      const cfg = tip ? tip[o.player ?? Object.keys(tip)[0]] : undefined;
      const at = o.at ?? cfg?.t ?? pt;
      const B = ballV33(play, at);
      const out = cfg?.out ?? [1, 0, 0];
      const n = Math.hypot(out[0], out[1], out[2]) || 1;
      const p: V3 = [B[0] - (out[0] / n) * 0.125, B[1] - (out[1] / n) * 0.125, B[2] - (out[2] / n) * 0.125];
      const col = o.color ?? '#FFFFFF';
      const pr = eo(age / 0.45);
      const decay = Math.exp(-age / 0.35);
      return (
        <group position={W3(p)}>
          <sprite scale={0.3 + 0.12 * pr} material={spr(col, a * (0.3 + 0.6 * decay), false)} />
          <sprite scale={0.12 + 0.3 * pr} material={spr(col, a * 0.5 * (1 - pr), false)} />
        </group>
      );
    }
    default:
      return null;
  }
};
