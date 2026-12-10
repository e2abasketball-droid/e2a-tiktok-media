// E2A FOOTBALL MOTION SYSTEM v1 — renderer.
// Draws exactly the skeleton computed by motion.ts (no extra procedural animation is added here, so what the
// QC measured is what the viewer sees): capsule limbs between the real joints, oriented boots, torso frame,
// head with its own yaw/pitch, kits, numbers, ball with its integrated rolling, and flat pitch graphics built
// from the real positions (cover shadow, lanes, arrows).
import React from 'react';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {KITS, SKINS} from '../athlete';
import {Lights, Pitch3D} from '../pitch3d';
import type {Skeleton, V2, V3, World} from './motion';
import {BALL_R, FOOT, LEG} from './motion';

/** pitch (x, y, z-up) -> three.js (x, y-up, -z) */
export const W3 = (p: V3): [number, number, number] => [p[0], p[2], -p[1]];
const v3 = (p: V3) => new THREE.Vector3(...W3(p));

export type Cam = {pos: V3; target: V3; fov: number};

const CameraSync: React.FC<{cam: Cam}> = ({cam}) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  camera.position.set(...W3(cam.pos));
  camera.up.set(0, 1, 0);
  camera.lookAt(...W3(cam.target));
  camera.fov = cam.fov;
  camera.near = 0.3;
  camera.far = 400;
  camera.updateProjectionMatrix();
  return null;
};

// ------------------------------------------------------------------ materials / geometry caches
const mats = new Map<string, THREE.Material>();
const mat = (color: string, rough = 0.75) => {
  const k = `${color}-${rough}`;
  if (!mats.has(k)) mats.set(k, new THREE.MeshStandardMaterial({color: new THREE.Color(color), roughness: rough, metalness: 0}));
  return mats.get(k)!;
};
const geos = new Map<string, THREE.BufferGeometry>();
const capsule = (r: number, len: number) => {
  const k = `c${r}-${len}`;
  if (!geos.has(k)) geos.set(k, new THREE.CapsuleGeometry(r, Math.max(0.001, len), 5, 12));
  return geos.get(k)!;
};
const G = (() => {
  let g: Record<string, THREE.BufferGeometry> | null = null;
  return () => {
    if (g) return g;
    g = {
      head: new THREE.SphereGeometry(0.105, 20, 16),
      hair: new THREE.SphereGeometry(0.111, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.5),
      nose: new THREE.SphereGeometry(0.022, 8, 6),
      ear: new THREE.SphereGeometry(0.022, 8, 6),
      neck: new THREE.CylinderGeometry(0.05, 0.056, 0.12, 12),
      boot: new THREE.BoxGeometry(FOOT.width, 0.07, FOOT.heel + FOOT.toe),
      sole: new THREE.BoxGeometry(FOOT.width * 0.96, 0.012, FOOT.heel + FOOT.toe),
      hand: new THREE.SphereGeometry(0.045, 10, 8),
      plate: new THREE.PlaneGeometry(0.26, 0.26),
      shadow: new THREE.CircleGeometry(0.4, 24),
      ball: new THREE.SphereGeometry(BALL_R, 32, 20),
    };
    return g;
  };
})();

const numTex = new Map<string, THREE.Texture>();
const numberTexture = (n: number, color: string) => {
  const k = `${n}-${color}`;
  if (numTex.has(k)) return numTex.get(k)!;
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 256;
  const g = c.getContext('2d')!;
  g.fillStyle = color;
  g.font = '210px Anton, Impact, sans-serif';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillText(String(n), 128, 140);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  numTex.set(k, t);
  return t;
};

// ------------------------------------------------------------------ limbs
const UP = new THREE.Vector3(0, 1, 0);
/** capsule between two joints (pitch coords) — the capsule length is the real joint distance */
const Limb: React.FC<{a: V3; b: V3; r: number; m: THREE.Material; shrink?: number; scale?: [number, number, number]}> = ({a, b, r, m, shrink = 0, scale}) => {
  const A = v3(a);
  const B = v3(b);
  const d = B.clone().sub(A);
  const L = d.length();
  const q = new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize());
  const mid = A.clone().add(B).multiplyScalar(0.5);
  const len = Math.round(Math.max(0.01, L - 2 * r - shrink) * 100) / 100;
  return <mesh geometry={capsule(r, len)} material={m} position={mid} quaternion={q} scale={scale} castShadow />;
};
/** point a fraction of the way from a to b */
const lerp3 = (a: V3, b: V3, u: number): V3 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];

/** yaw (pitch frame, CCW from +x) -> three.js rotation about Y that points local +Z along it */
const rotYOf = (h: number) => Math.atan2(Math.cos(h), -Math.sin(h));

const HAIR = ['#1B1410', '#2B1D14', '#120D0A', '#3A2718', '#1A1A1A', '#4A3020'];

export const Character: React.FC<{p: Skeleton; team: 'navy' | 'white'; number: number; skin: number; dim?: number}> = ({p, team, number, skin}) => {
  const g = G();
  const kit = team === 'navy' ? KITS.navy : KITS.white;
  const shirt = mat(kit.shirt, 0.8);
  const shorts = mat(kit.shorts, 0.8);
  const socks = mat(kit.socks, 0.85);
  const skinM = mat(SKINS[skin % SKINS.length], 0.6);
  const hairM = mat(HAIR[(skin + number) % HAIR.length], 0.9);
  const bootM = mat('#15171B', 0.45);
  const soleM = mat(team === 'navy' ? '#C9A24D' : '#D8DCE3', 0.5);
  const trim = mat(kit.trim, 0.6);
  const tex = numberTexture(number, kit.number);
  // torso frame: Y = pelvis -> chest, Z = torso forward (orthogonalised)
  const Y = v3(p.chest).sub(v3(p.pelvis)).normalize();
  const fw = new THREE.Vector3(Math.cos(p.torsoYaw), 0, -Math.sin(p.torsoYaw));
  const Z = fw.clone().sub(Y.clone().multiplyScalar(fw.dot(Y))).normalize();
  const X = new THREE.Vector3().crossVectors(Y, Z).normalize();
  const torsoQ = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z));
  const torsoMid = lerp3(p.pelvis, p.chest, 0.55);
  // pelvis block oriented by the pelvis yaw
  const pelQ = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, rotYOf(p.pelvisYaw), 0));
  const boot = (f: 'L' | 'R') => {
    const a = p.ankles[f];
    const ft = p.feet[f];
    return (
      <group position={W3(a)} rotation={new THREE.Euler(-ft.pitch, rotYOf(ft.yaw), 0, 'YXZ')}>
        <mesh geometry={g.boot} material={bootM} position={[0, -LEG.ankle + 0.035 + 0.012, (FOOT.toe - FOOT.heel) / 2]} castShadow />
        <mesh geometry={g.sole} material={soleM} position={[0, -LEG.ankle + 0.006, (FOOT.toe - FOOT.heel) / 2]} />
      </group>
    );
  };
  const leg = (f: 'L' | 'R') => (
    <React.Fragment key={f}>
      {/* thigh: skin, with the shorts over its upper 45 % */}
      <Limb a={p.hips[f]} b={p.knees[f]} r={0.074} m={skinM} />
      <Limb a={p.hips[f]} b={lerp3(p.hips[f], p.knees[f], 0.5)} r={0.092} m={shorts} />
      {/* shin: sock up to just below the knee */}
      <Limb a={lerp3(p.knees[f], p.ankles[f], 0.12)} b={p.ankles[f]} r={0.058} m={socks} />
      <Limb a={p.knees[f]} b={lerp3(p.knees[f], p.ankles[f], 0.2)} r={0.062} m={skinM} />
      {boot(f)}
    </React.Fragment>
  );
  const arm = (f: 'L' | 'R') => (
    <React.Fragment key={`a${f}`}>
      <Limb a={p.shoulders[f]} b={p.elbows[f]} r={0.047} m={skinM} />
      <Limb a={p.shoulders[f]} b={lerp3(p.shoulders[f], p.elbows[f], 0.42)} r={0.06} m={shirt} />
      <Limb a={p.elbows[f]} b={p.hands[f]} r={0.04} m={skinM} />
      <mesh geometry={g.hand} material={skinM} position={W3(p.hands[f])} castShadow />
    </React.Fragment>
  );
  const neckBase = lerp3(p.chest, p.head, 0.15);
  return (
    <group>
      <mesh geometry={g.shadow} rotation={[-Math.PI / 2, 0, 0]} position={W3([p.pelvis[0], p.pelvis[1], 0.012])}>
        <meshBasicMaterial color="#000" transparent opacity={0.16} depthWrite={false} />
      </mesh>
      {/* pelvis + torso */}
      <mesh geometry={capsule(0.15, 0.1)} material={shorts} position={W3([p.pelvis[0], p.pelvis[1], p.pelvis[2] + 0.03])} quaternion={pelQ.clone().multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, Math.PI / 2)))} scale={[1, 1, 0.82]} castShadow />
      <group position={W3(torsoMid)} quaternion={torsoQ}>
        <mesh geometry={capsule(0.155, 0.26)} material={shirt} scale={[1.22, 1, 0.78]} castShadow />
        {/* back number (the back of the shirt faces local -Z) and a small chest number */}
        <mesh geometry={g.plate} position={[0, 0.05, -0.124]} rotation={[0, Math.PI, 0]}>
          <meshStandardMaterial map={tex} transparent roughness={0.8} depthWrite={false} />
        </mesh>
        <mesh geometry={g.plate} position={[0.075, 0.13, 0.123]} scale={[0.3, 0.3, 1]}>
          <meshStandardMaterial map={tex} transparent roughness={0.8} depthWrite={false} />
        </mesh>
        {/* collar trim: a V at the front reads which way the chest faces */}
        <mesh position={[0, 0.255, 0.02]} rotation={[Math.PI / 2, 0, 0]} material={trim}>
          <torusGeometry args={[0.075, 0.014, 6, 18]} />
        </mesh>
        <mesh position={[0, 0.2, 0.115]} rotation={[0.25, 0, Math.PI / 4]} material={trim} scale={[1, 1, 0.3]}>
          <boxGeometry args={[0.06, 0.06, 0.02]} />
        </mesh>
      </group>
      <mesh geometry={g.neck} material={skinM} position={W3(neckBase)} quaternion={torsoQ} />
      {/* head: own yaw and pitch (scanning), hair over the back and top, nose and ears give the facing */}
      <group position={W3(p.head)} rotation={new THREE.Euler(p.headPitch, rotYOf(p.headYaw), 0, 'YXZ')}>
        <mesh geometry={g.head} material={skinM} scale={[0.93, 1.1, 1]} castShadow />
        <mesh geometry={g.hair} material={hairM} position={[0, 0.018, -0.012]} rotation={[-0.35, 0, 0]} scale={[0.96, 1.08, 1.02]} />
        <mesh geometry={g.nose} material={skinM} position={[0, -0.005, 0.104]} scale={[0.8, 1.1, 1]} />
        <mesh geometry={g.ear} material={skinM} position={[0.098, 0, -0.005]} scale={[0.5, 1, 0.8]} />
        <mesh geometry={g.ear} material={skinM} position={[-0.098, 0, -0.005]} scale={[0.5, 1, 0.8]} />
      </group>
      {leg('L')}
      {leg('R')}
      {arm('L')}
      {arm('R')}
    </group>
  );
};

// ------------------------------------------------------------------ ball
let ballTex: THREE.Texture | null = null;
const ballTexture = () => {
  if (ballTex) return ballTex;
  const Wt = 512;
  const Ht = 256;
  const c = document.createElement('canvas');
  c.width = Wt;
  c.height = Ht;
  const g = c.getContext('2d')!;
  const img = g.createImageData(Wt, Ht);
  const phi = (1 + Math.sqrt(5)) / 2;
  const V = [[-1, phi, 0], [1, phi, 0], [-1, -phi, 0], [1, -phi, 0], [0, -1, phi], [0, 1, phi], [0, -1, -phi], [0, 1, -phi], [phi, 0, -1], [phi, 0, 1], [-phi, 0, -1], [-phi, 0, 1]].map((v) => {
    const l = Math.hypot(v[0], v[1], v[2]);
    return [v[0] / l, v[1] / l, v[2] / l];
  });
  for (let j = 0; j < Ht; j++)
    for (let i = 0; i < Wt; i++) {
      const lon = (i / Wt) * 2 * Math.PI;
      const lat = (j / Ht) * Math.PI;
      const d = [Math.sin(lat) * Math.cos(lon), Math.cos(lat), Math.sin(lat) * Math.sin(lon)];
      let best = -1;
      let second = -1;
      for (const v of V) {
        const dot = d[0] * v[0] + d[1] * v[1] + d[2] * v[2];
        if (dot > best) {
          second = best;
          best = dot;
        } else if (dot > second) second = dot;
      }
      const ang = Math.acos(Math.min(1, best));
      let col = 244;
      if (ang < 0.33) col = 26;
      else if (best - second < 0.012) col = 150;
      const k = (j * Wt + i) * 4;
      img.data[k] = col;
      img.data[k + 1] = col;
      img.data[k + 2] = col + (col > 200 ? 4 : 0);
      img.data[k + 3] = 255;
    }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  ballTex = t;
  return t;
};
export const Ball3D: React.FC<{pos: V3; q: [number, number, number, number]}> = ({pos, q}) => (
  <mesh geometry={G().ball} position={W3(pos)} quaternion={new THREE.Quaternion(q[0], q[1], q[2], q[3])} castShadow>
    <meshStandardMaterial map={ballTexture()} roughness={0.45} />
  </mesh>
);

// ------------------------------------------------------------------ pitch graphics (flat, on the grass)
export type Tone = 'green' | 'red' | 'white' | 'gold';
const TONE: Record<Tone, string> = {green: '#2ECC71', red: '#E0484F', white: '#FFFFFF', gold: '#C9A24D'};
export type GItem =
  | {kind: 'arrow'; pts: V2[]; tone: Tone; w?: number; draw?: number; a?: number; dashed?: boolean}
  | {kind: 'poly'; pts: V2[]; tone: Tone; a?: number}
  | {kind: 'ring'; at: V2; r: number; tone: Tone; a?: number; w?: number}
  | {kind: 'wedge'; at: V2; dir: number; half: number; r: number; tone: Tone; a?: number};

const flatMat = (tone: Tone, a: number) => new THREE.MeshBasicMaterial({color: TONE[tone], transparent: true, opacity: a, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});

/** tapered ribbon along a polyline with an arrow head, in pitch coordinates (z = 0) */
const arrowGeometry = (pts: V2[], w: number, draw: number, dashed: boolean) => {
  // resample + trim to `draw`
  const seg: number[] = [0];
  for (let i = 1; i < pts.length; i++) seg.push(seg[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const total = seg[seg.length - 1];
  const L = total * Math.max(0, Math.min(1, draw));
  if (L < 0.05) return null;
  const at = (s: number): V2 => {
    let i = 1;
    while (i < seg.length - 1 && seg[i] < s) i++;
    const u = (s - seg[i - 1]) / Math.max(1e-6, seg[i] - seg[i - 1]);
    return [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * u, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * u];
  };
  const head = Math.min(0.9, L * 0.4);
  const body = L - head * 0.85;
  const N = Math.max(2, Math.ceil(body / 0.12));
  const pos: number[] = [];
  const tri = (a: V2, b: V2, c: V2) => pos.push(a[0], a[1], 0, b[0], b[1], 0, c[0], c[1], 0);
  let prevL: V2 | null = null;
  let prevR: V2 | null = null;
  for (let k = 0; k <= N; k++) {
    const s = (body * k) / N;
    const p = at(s);
    const q = at(Math.min(L, s + 0.05));
    const r0 = at(Math.max(0, s - 0.05));
    const dx = q[0] - r0[0];
    const dy = q[1] - r0[1];
    const dl = Math.hypot(dx, dy) || 1;
    const hw = (w / 2) * (0.45 + 0.55 * (s / Math.max(1e-6, body)));
    const Lp: V2 = [p[0] - (dy / dl) * hw, p[1] + (dx / dl) * hw];
    const Rp: V2 = [p[0] + (dy / dl) * hw, p[1] - (dx / dl) * hw];
    const on = !dashed || Math.floor(s / 0.45) % 2 === 0;
    if (prevL && prevR && on) {
      tri(prevL, prevR, Rp);
      tri(prevL, Rp, Lp);
    }
    prevL = Lp;
    prevR = Rp;
  }
  // head
  const tip = at(L);
  const back = at(L - head);
  const dx = tip[0] - back[0];
  const dy = tip[1] - back[1];
  const dl = Math.hypot(dx, dy) || 1;
  const hw = w * 1.25;
  tri([back[0] - (dy / dl) * hw, back[1] + (dx / dl) * hw], [back[0] + (dy / dl) * hw, back[1] - (dx / dl) * hw], tip);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  return geo;
};

const Flat: React.FC<{geo: THREE.BufferGeometry | null; tone: Tone; a: number; z?: number}> = ({geo, tone, a, z = 0.02}) => {
  const m = React.useMemo(() => flatMat(tone, a), [tone, a]);
  React.useEffect(() => () => geo?.dispose(), [geo]);
  if (!geo) return null;
  // pitch (x, y) plane -> three (x, -z) ground plane
  return <mesh geometry={geo} material={m} rotation={[-Math.PI / 2, 0, 0]} position={[0, z, 0]} renderOrder={5} />;
};

export const GroundGraphic: React.FC<{g: GItem}> = ({g}) => {
  const a = g.a ?? 0.85;
  if (g.kind === 'arrow') return <Flat geo={arrowGeometry(g.pts, g.w ?? 0.32, g.draw ?? 1, !!g.dashed)} tone={g.tone} a={a} z={0.025} />;
  if (g.kind === 'poly') {
    const s = new THREE.Shape(g.pts.map(([x, y]) => new THREE.Vector2(x, y)));
    return <Flat geo={new THREE.ShapeGeometry(s)} tone={g.tone} a={a * 0.4} z={0.018} />;
  }
  if (g.kind === 'ring') {
    const geo = new THREE.RingGeometry(g.r - (g.w ?? 0.07), g.r, 40);
    geo.translate(g.at[0], g.at[1], 0);
    return <Flat geo={geo} tone={g.tone} a={a} z={0.022} />;
  }
  // wedge (simplified field of view)
  const s = new THREE.Shape();
  s.moveTo(g.at[0], g.at[1]);
  for (let i = 0; i <= 24; i++) {
    const ang = g.dir - g.half + (2 * g.half * i) / 24;
    s.lineTo(g.at[0] + Math.cos(ang) * g.r, g.at[1] + Math.sin(ang) * g.r);
  }
  s.closePath();
  return <Flat geo={new THREE.ShapeGeometry(s)} tone={g.tone} a={a * 0.22} z={0.016} />;
};

// ------------------------------------------------------------------ one view of a scenario
export const SceneView: React.FC<{world: World; t: number; cam: Cam; W: number; H: number; graphics?: GItem[]; shadows?: boolean}> = ({world, t, cam, W, H, graphics = [], shadows = true}) => {
  const b = world.ball(t);
  return (
    <ThreeCanvas
      width={W}
      height={H}
      shadows={shadows}
      gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.08, outputColorSpace: THREE.SRGBColorSpace}}
      onCreated={({gl}) => {
        gl.shadowMap.type = THREE.PCFSoftShadowMap;
      }}
      camera={{fov: cam.fov, near: 0.3, far: 400}}
    >
      <CameraSync cam={cam} />
      <color attach="background" args={['#A9C8E6']} />
      <fog attach="fog" args={['#BCD2E6', 150, 420]} />
      <Lights focus={[cam.target[0], cam.target[1]]} look="day" />
      <Pitch3D hit={null} look="day" />
      {graphics.map((g, i) => (
        <GroundGraphic key={i} g={g} />
      ))}
      {world.sc.actors.map((a) => (
        <Character key={a.id} p={world.pose[a.id](t)} team={a.team} number={a.number} skin={a.skin} />
      ))}
      <Ball3D pos={b.pos} q={b.q} />
    </ThreeCanvas>
  );
};

/** project a pitch point to screen pixels for a camera (for 2D labels) */
export const project = (cam: Cam, W: number, H: number, p: V3) => {
  const c = new THREE.PerspectiveCamera(cam.fov, W / H, 0.3, 400);
  c.position.set(...W3(cam.pos));
  c.up.set(0, 1, 0);
  c.lookAt(...W3(cam.target));
  c.updateMatrixWorld();
  const v = v3(p).project(c);
  return {x: ((v.x + 1) / 2) * W, y: ((1 - v.y) / 2) * H, visible: v.z < 1 && v.z > -1};
};
