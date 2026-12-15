// E2A 3D engine — BasketballCourt3D: maple parquet (procedural planks + grain, roughness variation),
// FIBA lines, navy paint, gold accents, E2A logo at the centre circle, a full basket unit (padded
// stanchion, glass board, rim, net) and a dark arena around it (apron, stands, light strips,
// overhead rigs) so the court reads as a physical space instead of a floating rectangle.
import React from 'react';
import * as THREE from 'three';
import {COURTS, FIBA, joinY} from '../tactical/geometry.ts';
import type {CourtRules} from '../tactical/geometry.ts';

/** 2026-11-24 (NBA vs EuroLeague): secondary tone per line set; E2A navy apron and gold stripe stay. Default (fiba) as before. */
// key paint follows the brand theme (src/t3d/brandTheme.ts; default E2A navy)
const KEY_PAINT: Record<CourtRules, () => string> = {fiba: () => `rgba(${T.navyRgb},0.9)`, nba: () => `rgba(${T.navyRgb},0.9)`};
const APRON_WORD: Record<CourtRules, string> = {fiba: '', nba: ''};
const APRON_INK: Record<CourtRules, string> = {fiba: 'rgba(255,255,255,0.9)', nba: 'rgba(255,255,255,0.9)'};

import {W3} from './Athlete';
import {useThree} from '@react-three/fiber';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {T} from './brandTheme';

// texture covers x in [-8.5, 8.5], y in [-1.5, 15.5] (17 m x 17 m); FULL court (2026-11-24, 1-3-1 arrow press, opt-in
// per play `court: 'full'`): y in [-1.5, 29.5] (17 m x 31 m), the far half mirrored about half court (y = 14)
const X0 = -8.5;
const Y0 = -1.5;
const SPAN = 17;
let PX = 2560;
let SPAN_Y = SPAN;
let PY = PX;
const toPx = (x: number, y: number): [number, number] => [((x - X0) / SPAN) * PX, PY - ((y - Y0) / SPAN) * PX];
const m2px = (m: number) => (m / SPAN) * PX;

const floorTexs: Record<string, {map: THREE.Texture; rough: THREE.Texture}> = {};

const makeCanvas = (w: number, h: number) => {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return c;
};

// deterministic noise
const rnd = (i: number) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

export type CourtLook = {paint?: string; word?: string; ink?: string; /** 2026-12-06 Box Elevator V3 (opt-in, cinema env): 0..1 softer parquet sheen (fewer hot reflections under arrows/markers) */ matte?: number; /** 2026-12-07 2-3 Zone reel (opt-in): rotate the centre logo 180 deg so it reads upright from basket-at-top cameras */ logoFlip?: boolean};
export const buildFloor = (logo?: HTMLImageElement, full = false, rules: CourtRules = 'fiba', look?: CourtLook) => {
  const fk = (full ? 'full' : 'half') + (rules === 'fiba' ? '' : rules) + (look ? JSON.stringify(look) : '') + (T.name === 'e2a' ? '' : T.name);
  const paintCol = look?.paint ?? KEY_PAINT[rules](), apronWord = look?.word ?? APRON_WORD[rules], apronInk = look?.ink ?? APRON_INK[rules];
  const C = COURTS[rules];
  const B0 = C.baseY;
  if (floorTexs[fk]) return floorTexs[fk];
  // full court: 2048 px wide (2048 x 3735) - a 2560 x 4668 canvas texture per tab made concurrent renders fail
  PX = full ? 2048 : 2560;
  SPAN_Y = full ? 31 : SPAN;
  PY = Math.round((SPAN_Y / SPAN) * PX);
  const c = makeCanvas(PX, PY);
  const g = c.getContext('2d')!;
  const r = makeCanvas(PX / 2, PY / 2);
  const gr = r.getContext('2d')!;
  // planks run along y (toward half court), 0.07 m wide, random lengths
  const plankW = m2px(0.075);
  let n = 0;
  gr.fillStyle = 'rgb(120,120,120)';
  gr.fillRect(0, 0, PX / 2, PY / 2);
  for (let x = 0; x < PX; x += plankW) {
    let y = -rnd(n++) * 400;
    while (y < PY) {
      const L = m2px(1.2 + rnd(n++) * 2.2);
      const tone = rnd(n++);
      const base = [168 + tone * 30, 112 + tone * 24, 64 + tone * 18];
      const grad = g.createLinearGradient(x, y, x + plankW, y + L);
      grad.addColorStop(0, `rgb(${base[0]},${base[1]},${base[2]})`);
      grad.addColorStop(1, `rgb(${base[0] - 10},${base[1] - 10},${base[2] - 8})`);
      g.fillStyle = grad;
      g.fillRect(x, y, plankW, L);
      // grain streaks
      for (let k = 0; k < 6; k++) {
        g.strokeStyle = `rgba(110,62,28,${0.05 + rnd(n++) * 0.08})`;
        g.lineWidth = 1 + rnd(n++) * 1.5;
        const gx = x + rnd(n++) * plankW;
        g.beginPath();
        g.moveTo(gx, y);
        g.bezierCurveTo(gx + 3, y + L * 0.3, gx - 3, y + L * 0.6, gx + 1, y + L);
        g.stroke();
      }
      // seams
      g.fillStyle = 'rgba(70,40,18,0.35)';
      g.fillRect(x, y, 1.5, L);
      g.fillRect(x, y, plankW, 1.5);
      // roughness: each plank slightly different sheen
      gr.fillStyle = `rgb(${95 + tone * 50},${95 + tone * 50},${95 + tone * 50})`;
      gr.fillRect(x / 2, y / 2, plankW / 2, L / 2);
      y += L;
    }
  }
  // paint (navy) — the key, slightly translucent so the wood shows
  const paint = (x0: number, y0: number, x1: number, y1: number, col: string) => {
    const [a, b] = toPx(x0, y1);
    const [c2, d] = toPx(x1, y0);
    g.fillStyle = col;
    g.fillRect(a, b, c2 - a, d - b);
  };
  // out of bounds apron (navy) around the court
  g.fillStyle = `rgba(${T.navyRgb},0.94)`;
  const [lx] = toPx(-C.halfW, B0);
  const [rx] = toPx(C.halfW, B0);
  const [, by] = toPx(0, B0);
  g.fillRect(0, 0, lx, PY);
  g.fillRect(rx, 0, PX - rx, PY);
  g.fillRect(0, by, PX, PY - by);
  const L2 = 2 * FIBA.halfL;
  if (full) g.fillRect(0, 0, PX, toPx(0, L2)[1]);
  paint(-C.keyHalfW, B0, C.keyHalfW, C.ftY, paintCol);
  // 2026-12-08 E2AL-005: the far key uses the play's courtLook paint when one is given (both keys alike); default as before
  if (full) paint(-C.keyHalfW, L2 - C.ftY, C.keyHalfW, L2, look?.paint ?? `rgba(${T.navyRgb},0.9)`);
  // lines
  g.strokeStyle = 'rgba(250,248,240,0.96)';
  g.lineWidth = m2px(0.05);
  const line = (pts: [number, number][]) => {
    g.beginPath();
    pts.forEach(([x, y], i) => {
      const [px, py] = toPx(x, y);
      if (i) g.lineTo(px, py);
      else g.moveTo(px, py);
    });
    g.stroke();
  };
  // boundary
  const yEnd = full ? L2 : C.halfY;
  line([[-C.halfW, B0], [C.halfW, B0], [C.halfW, yEnd], [-C.halfW, yEnd], [-C.halfW, B0]]);
  if (full) line([[-C.halfW, FIBA.halfL], [C.halfW, FIBA.halfL]]);
  // key
  line([[-C.keyHalfW, B0], [-C.keyHalfW, C.ftY], [C.keyHalfW, C.ftY], [C.keyHalfW, B0]]);
  // free-throw circle
  const arc = (cx: number, cy: number, R: number, a0: number, a1: number, dashed = false) => {
    const pts: [number, number][] = [];
    for (let i = 0; i <= 90; i++) {
      const a = a0 + ((a1 - a0) * i) / 90;
      pts.push([cx + R * Math.cos(a), cy + R * Math.sin(a)]);
    }
    if (dashed) g.setLineDash([m2px(0.35), m2px(0.3)]);
    line(pts);
    g.setLineDash([]);
  };
  arc(0, C.ftY, C.ftR, 0, Math.PI);
  arc(0, C.ftY, C.ftR, Math.PI, 2 * Math.PI, true);
  // three-point line
  const ja = Math.atan2(joinY(C) - FIBA.basket[1], C.cornerX);
  line([[-C.cornerX, B0], [-C.cornerX, joinY(C)]]);
  line([[C.cornerX, B0], [C.cornerX, joinY(C)]]);
  arc(FIBA.basket[0], FIBA.basket[1], C.threeR, ja, Math.PI - ja);
  // restricted area
  arc(FIBA.basket[0], FIBA.basket[1], C.restrictedR, 0, Math.PI);
  // lane marks
  for (const y of C.laneMarks) {
    line([[-C.keyHalfW - 0.1, y], [-C.keyHalfW, y]]);
    line([[C.keyHalfW, y], [C.keyHalfW + 0.1, y]]);
  }
  // centre circle (at half court) with the logo
  arc(0, C.halfY, C.centreR, Math.PI, 2 * Math.PI);
  if (full) {
    // far half: the same marks mirrored about half court (y -> 28 - y)
    const M = (pts: [number, number][]) => line(pts.map(([x, y]) => [x, L2 - y] as [number, number]));
    const arcM = (cx: number, cy: number, R: number, a0: number, a1: number, dashed = false) => arc(cx, L2 - cy, R, -a1, -a0, dashed);
    M([[-C.keyHalfW, 0], [-C.keyHalfW, C.ftY], [C.keyHalfW, C.ftY], [C.keyHalfW, 0]]);
    arcM(0, C.ftY, C.ftR, 0, Math.PI);
    arcM(0, C.ftY, C.ftR, Math.PI, 2 * Math.PI, true);
    M([[-C.cornerX, 0], [-C.cornerX, joinY(C)]]);
    M([[C.cornerX, 0], [C.cornerX, joinY(C)]]);
    arcM(FIBA.basket[0], FIBA.basket[1], C.threeR, ja, Math.PI - ja);
    arcM(FIBA.basket[0], FIBA.basket[1], C.restrictedR, 0, Math.PI);
    for (const y of [1.75, 2.6, 3.45, 4.3]) {
      M([[-C.keyHalfW - 0.1, y], [-C.keyHalfW, y]]);
      M([[C.keyHalfW, y], [C.keyHalfW + 0.1, y]]);
    }
    arc(0, FIBA.halfL, C.centreR, 0, Math.PI);
    // 2026-12-08 E2AL-005: FIBA throw-in lines (0.15 m outside each sideline, 8.325 m from the inside edge of each endline)
    for (const y of [8.325, L2 - 8.325]) {
      line([[-C.halfW - 0.15, y], [-C.halfW, y]]);
      line([[C.halfW, y], [C.halfW + 0.15, y]]);
    }
  }
  if (logo) {
    const [cx, cy] = toPx(0, full ? FIBA.halfL : C.halfY - 0.9);
    const w = m2px(1.6);
    const h = (w * logo.height) / logo.width;
    g.globalAlpha = T.courtLogoAlpha;
    if (look?.logoFlip) {
      g.save(); g.translate(cx, cy); g.rotate(Math.PI);
      g.drawImage(logo, -w / 2, -h / 2, w, h);
      g.restore();
    } else g.drawImage(logo, cx - w / 2, cy - h / 2, w, h);
    g.globalAlpha = 1;
  }
  // gold baseline accent stripe on the apron
  g.fillStyle = `rgba(${T.goldRgb},0.85)`;
  const [, by2] = toPx(0, B0 - 0.55);
  g.fillRect(lx, by2, rx - lx, m2px(0.06));
  if (full) g.fillRect(lx, toPx(0, L2 + 0.55)[1], rx - lx, m2px(0.06));
  if (apronWord) {
    const word = apronWord;
    // painted between the top of the arc and half court, readable from the half-court cameras (rotated 180 deg)
    const [wx, wy] = toPx(0, C.halfY - 3.1);
    g.save();
    g.translate(wx, wy);
    g.rotate(Math.PI);
    g.font = `400 ${Math.round(m2px(1.05))}px Anton, Impact, sans-serif`;
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.globalAlpha = 0.32;
    g.fillStyle = apronInk;
    g.fillText(word, 0, 0);
    g.restore();
  }
  const map = new THREE.CanvasTexture(c);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 8;
  const rough = new THREE.CanvasTexture(r);
  floorTexs[fk] = {map, rough};
  return floorTexs[fk];
};

const NetGeo = (() => {
  // a tapered net: lathe wireframe lines
  const pts: THREE.Vector3[] = [];
  const top = FIBA.rimR;
  const bot = 0.15;
  const h = 0.42;
  const N = 16;
  for (let i = 0; i < N; i++) {
    const a = (i / N) * Math.PI * 2;
    const a2 = ((i + 0.5) / N) * Math.PI * 2;
    // diagonal strands make the diamond pattern
    for (let k = 0; k < 4; k++) {
      const v0 = k / 4;
      const v1 = (k + 1) / 4;
      const r0 = top + (bot - top) * v0;
      const r1 = top + (bot - top) * v1;
      const aa = k % 2 === 0 ? a : a2;
      const bb = k % 2 === 0 ? a2 : a;
      pts.push(new THREE.Vector3(r0 * Math.cos(aa), -h * v0, r0 * Math.sin(aa)));
      pts.push(new THREE.Vector3(r1 * Math.cos(bb), -h * v1, r1 * Math.sin(bb)));
      pts.push(new THREE.Vector3(r0 * Math.cos(bb + 0.0), -h * v0, r0 * Math.sin(bb)));
      pts.push(new THREE.Vector3(r1 * Math.cos(aa), -h * v1, r1 * Math.sin(aa)));
    }
  }
  return new THREE.BufferGeometry().setFromPoints(pts);
})();

export const Basket: React.FC<{swish?: number; snap?: boolean; look?: 'spurs'}> = ({swish = 0, snap = false, look}) => {
  const sp = look === 'spurs'; // EP03 V3 opt-in: graphite steel + black padding, silver edge (no navy/gold unit)
  const [bx, by, bz] = W3([FIBA.basket[0], FIBA.basket[1], FIBA.rimZ]);
  const boardZ = W3([0, FIBA.boardY, 0])[2];
  const boardW = FIBA.boardHalfW * 2;
  const boardH = FIBA.boardZ1 - FIBA.boardZ0;
  const netScale = 1 + 0.12 * Math.sin(swish * Math.PI) * (1 - swish);
  // V3 net snap (2026-11-22, opt-in play.realism >= 3): the ball drags the net DOWN and narrow as it passes (0-0.25 of the
  // 0.6 s window), the net then springs back past its rest length and settles (damped 6 Hz); legacy keeps the flare above
  const sn = snap && swish > 0 ? swish * 0.6 : -1;
  const netY = sn >= 0 ? 1 + 0.3 * Math.sin(Math.min(1, sn / 0.16) * Math.PI / 2) * (sn < 0.16 ? 1 : Math.exp(-(sn - 0.16) * 5) * Math.cos((sn - 0.16) * 2 * Math.PI * 6) * 0.9) : 1;
  const netXZ = sn >= 0 ? 1 - 0.18 * Math.sin(Math.min(1, sn / 0.16) * Math.PI / 2) * (sn < 0.16 ? 1 : Math.exp(-(sn - 0.16) * 6)) : netScale;
  return (
    <group>
      {/* glass */}
      <mesh position={[0, (FIBA.boardZ0 + FIBA.boardZ1) / 2, boardZ]}>
        <boxGeometry args={[boardW, boardH, 0.03]} />
        <meshPhysicalMaterial color="#cfe3ff" transparent opacity={0.16} roughness={0.05} metalness={0.1} />
      </mesh>
      {/* board frame + shooter's square */}
      {[
        [0, FIBA.boardZ1, boardW, 0.05],
        [0, FIBA.boardZ0, boardW, 0.05],
        [-boardW / 2, (FIBA.boardZ0 + FIBA.boardZ1) / 2, 0.05, boardH],
        [boardW / 2, (FIBA.boardZ0 + FIBA.boardZ1) / 2, 0.05, boardH],
        [0, FIBA.rimZ + 0.15 + 0.45, 0.59, 0.05],
        [0, FIBA.rimZ + 0.15, 0.59, 0.05],
        [-0.295, FIBA.rimZ + 0.375, 0.05, 0.45],
        [0.295, FIBA.rimZ + 0.375, 0.05, 0.45],
      ].map(([x, y, w, h], i) => (
        <mesh key={i} position={[x, y, boardZ + 0.02]}>
          <boxGeometry args={[w, h, 0.02]} />
          <meshStandardMaterial color="#ffffff" emissive="#ffffff" emissiveIntensity={0.15} roughness={0.4} />
        </mesh>
      ))}
      {/* support arm + stanchion */}
      <mesh position={[0, FIBA.boardZ0 + 0.2, boardZ + 0.75]} castShadow>
        <boxGeometry args={[0.16, 0.16, 1.5]} />
        <meshStandardMaterial color={sp ? '#2A2C31' : '#1B2A4A'} roughness={0.5} metalness={0.3} />
      </mesh>
      <mesh position={[0, 1.6, boardZ + 1.5]} castShadow>
        <boxGeometry args={[0.28, 3.2, 0.28]} />
        <meshStandardMaterial color={sp ? '#2A2C31' : '#1B2A4A'} roughness={0.5} metalness={0.3} />
      </mesh>
      <mesh position={[0, 0.45, boardZ + 1.9]} castShadow receiveShadow>
        <boxGeometry args={[1.4, 0.9, 1.4]} />
        <meshStandardMaterial color={sp ? '#0E0F11' : T.navy} roughness={sp ? 0.85 : 0.6} />
      </mesh>
      <mesh position={[0, 0.91, boardZ + 1.9]}>
        <boxGeometry args={[1.42, 0.03, 1.42]} />
        <meshStandardMaterial color={sp ? '#9AA0A8' : T.gold} roughness={0.35} metalness={0.6} />
      </mesh>
      {/* rim */}
      <mesh position={[bx, by, bz]} rotation={[Math.PI / 2, 0, 0]} castShadow>
        <torusGeometry args={[FIBA.rimR, 0.012, 10, 48]} />
        <meshStandardMaterial color="#E2552A" roughness={0.35} metalness={0.4} emissive="#5a1a05" emissiveIntensity={0.4} />
      </mesh>
      <mesh position={[bx, by, (bz + boardZ) / 2]} castShadow>
        <boxGeometry args={[0.05, 0.02, Math.abs(bz - boardZ) - FIBA.rimR]} />
        <meshStandardMaterial color="#E2552A" roughness={0.4} />
      </mesh>
      <lineSegments geometry={NetGeo} position={[bx, by, bz]} scale={snap ? [netXZ, netY, netXZ] : [netScale, 1, netScale]}>
        <lineBasicMaterial color="#f4f4f4" transparent opacity={0.85} />
      </lineSegments>
    </group>
  );
};

/** scene look profiles. 'academy' (2026-11-20, master prompt 3D sec. 7.1, opt-in per episode `env`): softer and wider key,
 *  stronger fill so contact shadows stay soft grey instead of black masses, matte parquet (no speckled highlight under the
 *  feet or the captions), darker stands; the player materials go matte too (SkinnedAthlete `look`). */
/** 'cinema' (2026-11-21, BLOB V2 brief sec. 8): the academy materials plus a satin parquet (roughness 0.8 x the plank map: no specular hot spot under the key in the top-down; low envMap, keeps
 *  the floor marks legible, no mirror), a cool counter-rim opposite the warm back light so silhouettes separate from the
 *  dark stands from ANY orbit direction, a slightly lifted navy background and a warmer key on faces. */
export type SceneEnv = 'practice' | 'game' | 'academy' | 'cinema' | 'arena';

export const Court3D: React.FC<{logo?: HTMLImageElement; swish?: number; env?: SceneEnv; netSnap?: boolean; full?: boolean; farBasket?: boolean; rules?: CourtRules; look?: CourtLook; noCeiling?: boolean; arenaLook?: 'spurs'}> = ({logo, swish, env, netSnap, full = false, farBasket = false, rules = 'fiba', look, noCeiling = false, arenaLook}) => {
  const lk = look ? JSON.stringify(look) : '';
  const tex = React.useMemo(() => buildFloor(logo, full, rules, look), [logo, full, rules, lk]); // eslint-disable-line react-hooks/exhaustive-deps
  const spanY = full ? 31 : SPAN;
  const cx = 0;
  const cy = Y0 + spanY / 2;
  const [px, , pz] = W3([cx, cy, 0]);
  return (
    <group>
      {/* parquet */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[px, 0, pz]} receiveShadow>
        <planeGeometry args={[SPAN, spanY, 12, 12]} />
        {env === 'arena' ? (
          // V4 arena: satin maple, a soft broad sheen (no hot spot), contact shadows read on it
          <meshStandardMaterial map={tex.map} roughnessMap={tex.rough} roughness={0.68} metalness={0.0} envMapIntensity={0.3} color="#F2ECE4" />
        ) : env === 'cinema' ? (
          <meshStandardMaterial map={tex.map} roughnessMap={tex.rough} roughness={0.8 + 0.15 * (look?.matte ?? 0)} metalness={0.0} envMapIntensity={0.36 * (1 - 0.6 * (look?.matte ?? 0))} />
        ) : env === 'academy' ? (
          <meshStandardMaterial map={tex.map} roughness={0.74} metalness={0.0} envMapIntensity={0.28} />
        ) : (
          <meshStandardMaterial map={tex.map} roughnessMap={tex.rough} roughness={0.85} metalness={0.0} envMapIntensity={0.8} />
        )}
      </mesh>
      {/* dark arena floor beyond the texture */}
      {/* 2026-12-06 (off-ball seal 0:40): the 80 m plane 5 mm under the parquet won the depth test on whole triangles for
          single frames under swangle (near top-down cameras) -> both planes subdivided (small triangles) + polygon offset; no visual change otherwise */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.005, -7]} receiveShadow>
        <planeGeometry args={[80, 80, 16, 16]} />
        <meshStandardMaterial color={arenaLook === 'spurs' ? '#0B0C0E' : '#070D1A'} roughness={0.9} polygonOffset polygonOffsetFactor={4} polygonOffsetUnits={64} />
      </mesh>
      <Arena env={env === 'arena' ? 'cinema' : env} full={full} noCeiling={noCeiling} look={arenaLook} />
      <Basket swish={swish} snap={netSnap} look={arenaLook} />
      {/* full court: NO far basket unit by default - from the tactical camera behind the offence its stanchion stands
          between the lens and the press (it hid the ball handler); only the floor marks of the far half are drawn */}
      {full && farBasket && (
        <group rotation={[0, Math.PI, 0]} position={[0, 0, -2 * FIBA.halfL]}>
          <Basket />
        </group>
      )}
    </group>
  );
};

/** arena light rig: overhead key light with soft shadows, fill, rim/back light, ambient */
export const ArenaLights: React.FC<{focus?: [number, number, number]; env?: SceneEnv}> = ({focus = [0, 0, -5], env}) => {
  if (env === 'arena') return <ArenaLightsV4 focus={focus} />;
  // practice: warm and soft; game: colder key, bluer fill, more contrast; default: as before
  const L = env === 'cinema' ? {hemi: ['#CAD6EE', '#3B2A1A', 0.9], key: '#FFEEDC', keyI: 660, fill: '#DCE4FF', fillI: 400, back: '#FFD9A8', side: '#FFE9D2', amb: 0.17, backI: 1.6} : env === 'academy' ? {hemi: ['#C8D4EC', '#3B2A1A', 0.95], key: '#FFF1E0', keyI: 600, fill: '#DCE4FF', fillI: 430, back: '#FFE2B8', side: '#FFE9D2', amb: 0.2, backI: 1.25} : env === 'practice' ? {hemi: ['#FFD9A8', '#3A2410', 0.95], key: '#FFD3A0', keyI: 700, fill: '#FFE2C2', fillI: 300, back: '#FFD9A0', side: '#FFDDB8', amb: 0.22} : env === 'game' ? {hemi: ['#8FB0E8', '#0E1626', 0.42], key: '#E6EEFF', keyI: 860, fill: '#9DB6FF', fillI: 220, back: '#BFD4FF', side: '#D8E4FF', amb: 0.06, backI: 1.7} : {hemi: ['#9fb4dc', '#2a1a0e', 0.55], key: '#fff3e2', keyI: 760, fill: '#cdd9ff', fillI: 260, back: '#ffd9a0', side: '#ffe6c8', amb: 0.1};
  const target = React.useMemo(() => new THREE.Object3D(), []);
  target.position.set(...focus);
  return (
    <>
      <hemisphereLight args={L.hemi as [string, string, number]} />
      <primitive object={target} />
      <spotLight
        position={[focus[0] + 3, 14, focus[2] + 5]}
        target={target}
        angle={env === 'academy' || env === 'cinema' ? 0.78 : 0.62}
        penumbra={env === 'academy' || env === 'cinema' ? 1 : 0.85}
        intensity={L.keyI}
        decay={2}
        color={L.key}
        castShadow
        shadow-mapSize-width={2048}
        shadow-mapSize-height={2048}
        shadow-bias={-0.0002}
        shadow-normalBias={0.02}
        shadow-radius={4}
      />
      <spotLight position={[focus[0] - 7, 9, focus[2] - 6]} target={target} angle={0.7} penumbra={0.9} intensity={L.fillI} decay={2} color={L.fill} />
      {/* back/rim light for silhouette separation */}
      <directionalLight position={[2, 6, -18]} intensity={(L as {backI?: number}).backI ?? 1.1} color={L.back} />
      {env === 'game' && <directionalLight position={[-12, 5, 14]} intensity={0.9} color="#C9D8FF" />}
      {/* V3: soft warm side light at face height (faces read in medium shots, players separate from the stands) */}
      {env === 'game' && <directionalLight position={[focus[0] - 9, 2.2, focus[2] + 9]} intensity={0.32} color="#FFE2C8" />}
      {/* V2: low side light — models arms, knees and fabric folds from the side, reads weight on the feet */}
      <directionalLight position={[focus[0] + 14, 3.2, focus[2] + 2]} intensity={env === 'academy' || env === 'cinema' ? 0.6 : 0.85} color={L.side} />
      {/* academy: broad frontal fill at face height (models faces and fabric, lifts the shadow side) */}
      {(env === 'academy' || env === 'cinema') && <directionalLight position={[focus[0] - 4, 4.5, focus[2] + 14]} intensity={env === 'cinema' ? 0.5 : 0.55} color="#F4F0FF" />}
      {/* cinema: cool counter-rim, opposite the warm back light (separation from the stands in every orbit direction) */}
      {env === 'cinema' && <directionalLight position={[-10, 7, 16]} intensity={0.75} color="#A9C4FF" />}
      {env === 'cinema' && <directionalLight position={[16, 6, -4]} intensity={0.35} color="#FFD7B0" />}
      <ambientLight intensity={L.amb} />
    </>
  );
};

/** V4 'arena' rig (2026-11-28, Beat the Blitz V2): an indoor sports bowl lit from ABOVE by a broad, even roof grid,
 *  modelled as one high soft-shadowed overhead key (shadows fall straight under the players in every shot), a sky/floor
 *  hemisphere bounce, two weak broad fills at face height from opposite sides and a cool high rim for separation from
 *  the dark stands. The rig is FIXED to the court (not to the camera), so the light never changes between shots. */
const ArenaLightsV4: React.FC<{focus: [number, number, number]}> = ({focus}) => {
  const target = React.useMemo(() => new THREE.Object3D(), []);
  target.position.set(...focus);
  return (
    <>
      <hemisphereLight args={['#E4EAF6', '#5A4430', 1.05]} />
      <primitive object={target} />
      <directionalLight position={[focus[0] + 1.5, 24, focus[2] + 3]} target={target} intensity={2.3} color="#FFF4E6" castShadow
        shadow-mapSize-width={4096} shadow-mapSize-height={4096} shadow-bias={-0.0003} shadow-normalBias={0.025} shadow-radius={5}
        shadow-camera-left={-13} shadow-camera-right={13} shadow-camera-top={13} shadow-camera-bottom={-13} shadow-camera-near={5} shadow-camera-far={45} />
      <directionalLight position={[focus[0] - 12, 6, focus[2] + 10]} intensity={0.5} color="#F2F0FF" />
      <directionalLight position={[focus[0] + 12, 6, focus[2] + 6]} intensity={0.32} color="#FFE8D2" />
      <directionalLight position={[focus[0], 10, focus[2] - 18]} intensity={0.9} color="#B9CCF5" />
      <directionalLight position={[focus[0] - 6, 9, focus[2] + 18]} intensity={0.35} color="#A9C4FF" />
      <ambientLight intensity={0.12} />
    </>
  );
};

// ---------- arena: tiered stands with a dim crowd, LED ribbon, ceiling lights, env reflections ----------
const crowdGeo = new THREE.CapsuleGeometry(0.15, 0.3, 3, 6);
const rowGeo = new THREE.BoxGeometry(1, 1, 1);

const Stand: React.FC<{origin: [number, number, number]; along: [number, number, number]; out: [number, number, number]; length: number; rows: number; seed: number; fill?: number; warm?: boolean; tone?: 'spurs'}> = ({origin, along, out, length, rows, seed, fill: fill0 = 0.78, warm = false, tone}) => {
  const fill = tone === 'spurs' ? 0 : fill0;
  const crowd = React.useMemo(() => {
    const m = new THREE.InstancedMesh(crowdGeo, new THREE.MeshStandardMaterial({roughness: 0.9}), Math.ceil((length / 0.62) * rows));
    const o = new THREE.Object3D();
    let n = 0;
    const col = new THREE.Color();
    for (let r = 0; r < rows; r++) {
      for (let i = 0; i < length / 0.62; i++) {
        const k = seed * 1000 + r * 97 + i;
        if (rnd(k) >= fill) continue; // empty seats
        const a = -length / 2 + i * 0.62 + (rnd(k + 1) - 0.5) * 0.2;
        o.position.set(origin[0] + along[0] * a + out[0] * (r * 0.85 + 0.4), origin[1] + r * 0.42 + 0.55 + rnd(k + 2) * 0.08, origin[2] + along[2] * a + out[2] * (r * 0.85 + 0.4));
        o.scale.setScalar(0.9 + rnd(k + 3) * 0.25);
        o.updateMatrix();
        m.setMatrixAt(n, o.matrix);
        const tone = rnd(k + 4);
        if (warm) col.setHSL(0.05 + tone * 0.6, 0.35, 0.18 + tone * 0.18);
        else {
          col.setHSL(0.6 + tone * 0.08, 0.2, 0.025 + tone * 0.035);
          if (rnd(k + 5) < 0.1) col.set('#1c160c'); // a few gold-ish shirts
        }
        m.setColorAt(n, col);
        n++;
      }
    }
    m.count = n;
    return m;
  }, [origin, along, out, length, rows, seed, fill, warm]);
  const steps = Array.from({length: rows}, (_, r) => r);
  const rotY = Math.atan2(along[0], along[2]);
  return (
    <group>
      {steps.map((r) => (
        <mesh key={r} geometry={rowGeo} position={[origin[0] + out[0] * (r * 0.85 + 0.4), origin[1] + r * 0.42 + 0.2, origin[2] + out[2] * (r * 0.85 + 0.4)]} rotation={[0, rotY, 0]} scale={[0.85, 0.42 + r * 0.0 + 0.4, length]}>
          <meshStandardMaterial color={warm ? (r % 2 ? '#6B4A2E' : '#7A5535') : tone === 'spurs' ? (r % 2 ? '#101114' : '#131417') : r % 2 ? '#0B1424' : '#0D182B'} roughness={0.95} />
        </mesh>
      ))}
      <primitive object={crowd} />
      {/* LED ribbon on the front wall of the stand */}
      <mesh position={[origin[0] - out[0] * 0.05, origin[1] + 0.55, origin[2] - out[2] * 0.05]} rotation={[0, rotY, 0]}>
        <boxGeometry args={[0.02, 0.12, length]} />
        <meshBasicMaterial color={tone === 'spurs' ? '#8E949C' : T.gold} toneMapped={false} />
      </mesh>
      <mesh position={[origin[0] - out[0] * 0.03, origin[1] + 0.3, origin[2] - out[2] * 0.03]} rotation={[0, rotY, 0]}>
        <boxGeometry args={[0.03, 0.6, length]} />
        <meshStandardMaterial color={tone === 'spurs' ? '#16171A' : T.navy} roughness={0.6} />
      </mesh>
    </group>
  );
};

const EnvMap: React.FC = () => {
  const {gl, scene} = useThree();
  React.useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const env = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environment = env;
    scene.environmentIntensity = 0.35;
  }, [gl, scene]);
  return null;
};

/** practice gym (2026-11-17): warm wooden walls, short pulled-out bleachers, a handful of people */
const PracticeGym: React.FC = () => (
  <group>
    <EnvMap />
    {[[0, 7.5, 7, 0], [-12, 7.5, -8, Math.PI / 2], [12, 7.5, -8, -Math.PI / 2], [0, 7.5, -32, Math.PI]].map(([x, y, z, r], i) => (
      <mesh key={i} position={[x, y, z]} rotation={[0, r, 0]}>
        <planeGeometry args={[60, 15]} />
        <meshStandardMaterial color={i % 2 ? '#5C412A' : '#6A4C31'} roughness={0.9} side={THREE.DoubleSide} />
      </mesh>
    ))}
    <Stand origin={[0, 0, 4.6]} along={[1, 0, 0]} out={[0, 0, 1]} length={16} rows={3} seed={11} fill={0.07} warm />
    <Stand origin={[-10.6, 0, -8]} along={[0, 0, 1]} out={[-1, 0, 0]} length={14} rows={3} seed={12} fill={0.06} warm />
    <Stand origin={[10.6, 0, -8]} along={[0, 0, 1]} out={[1, 0, 0]} length={14} rows={3} seed={13} fill={0.05} warm />
    {Array.from({length: 12}, (_, i) => {
      const x = ((i % 4) - 1.5) * 5;
      const z = -Math.floor(i / 4) * 9 - 2;
      return (
        <mesh key={`l${i}`} position={[x, 9.5, z]} rotation={[Math.PI / 2, 0, 0]}>
          <planeGeometry args={[2.4, 0.5]} />
          <meshBasicMaterial color="#FFE7C2" toneMapped={false} side={THREE.DoubleSide} />
        </mesh>
      );
    })}
  </group>
);

// 2026-12-08 (Triple Screen Zone Overload V3 fix): a high tactical camera (orbit dist 24, pitch 42 -> ~16.7 m high) can
// pass right under a ceiling light disc (17 m). The disc then covers part of the frame as a big white half-circle
// (TSZ V2, 11.6-12.8 s). Each disc now fades out when the camera is near it: hidden under 3 m, full strength beyond 6 m.
// Distant discs (every normal shot) are unchanged. Deterministic: it only uses the camera of the draw call.
const _ceilP = new THREE.Vector3();
const _camP = new THREE.Vector3();
function ceilingNearFade(this: THREE.Object3D, _r: THREE.WebGLRenderer, _s: THREE.Scene, cam: THREE.Camera, _g: THREE.BufferGeometry, mat: THREE.Material) {
  this.getWorldPosition(_ceilP);
  cam.getWorldPosition(_camP);
  const d = _ceilP.distanceTo(_camP);
  // 2026-12-13 (Elevator Curry V1 audit, white half-disc at the left edge 35-36.6 s): a crane that starts ABOVE the
  // 17 m light plane (orbit dist 24, pitch 16 -> ~23 m) saw the discs from above, between the lens and the floor, far
  // enough (> 6 m) to skip the near fade. A real ceiling light can never be seen from the roof side: fade to 0 as the
  // camera rises from 2 m below the plane to 0.5 m below it. Cameras under ~15 m (every normal shot) are unchanged.
  const above = Math.max(0, Math.min(1, (_ceilP.y - 0.5 - _camP.y) / 1.5));
  const o = Math.max(0, Math.min(1, (d - 3) / 3)) * above;
  mat.opacity = o;
  mat.depthWrite = o >= 1;
}

// 2026-12-07 (2-3 zone reel, opt-in play.noCeiling): no ceiling light discs (near-overhead cameras above 17 m)
// EP03 Hammer V3 opt-in look 'spurs' (play.arenaLook): no generic capsule crowd (it read as rows of objects), graphite
// tiered stands that fall into darkness, a thin silver ribbon instead of the gold one, charcoal apron. Default unchanged.
export const Arena: React.FC<{env?: SceneEnv; full?: boolean; noCeiling?: boolean; look?: 'spurs'}> = ({env, full = false, noCeiling = false, look}) => env === 'practice' ? <PracticeGym /> : (
  <group>
    <EnvMap />
    {/* behind the baseline (world y < 0 -> three z > 0) */}
    <Stand origin={[0, 0, 4.2]} along={[1, 0, 0]} out={[0, 0, 1]} length={30} rows={14} seed={1} fill={env === 'game' ? 0.95 : 0.78} tone={look} />
    {/* both sidelines */}
    <Stand origin={[-10.2, 0, full ? -12 : -8]} along={[0, 0, 1]} out={[-1, 0, 0]} length={full ? 38 : 30} rows={14} seed={2} fill={env === 'game' ? 0.95 : 0.78} tone={look} />
    <Stand origin={[10.2, 0, full ? -12 : -8]} along={[0, 0, 1]} out={[1, 0, 0]} length={full ? 38 : 30} rows={14} seed={3} fill={env === 'game' ? 0.95 : 0.78} tone={look} />
    {/* far end */}
    <Stand origin={[0, 0, full ? -32.2 : -30]} along={[1, 0, 0]} out={[0, 0, -1]} length={30} rows={14} seed={4} tone={look} />
    {/* ceiling light banks */}
    {!noCeiling && Array.from({length: 18}, (_, i) => {
      const x = ((i % 6) - 2.5) * 4.2;
      const z = -Math.floor(i / 6) * 9 - 2;
      return (
        <mesh key={i} position={[x, 17, z]} rotation={[Math.PI / 2, 0, 0]} onBeforeRender={ceilingNearFade}>
          <circleGeometry args={[0.55, 20]} />
          <meshBasicMaterial color="#fff6e6" toneMapped={false} side={THREE.DoubleSide} transparent />
        </mesh>
      );
    })}
  </group>
);
