// MDS three — reusable 3D assets for Stage3D. Every motion is a pure function of useCurrentFrame() (relative to the
// asset's Sequence). Units: ~1 unit = a hand-sized object on the studio stage (camera presets in stage.tsx).
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {useCurrentFrame} from 'remotion';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {TextGeometry} from 'three/examples/jsm/geometries/TextGeometry.js';
import {C} from '../core/tokens';
import {clamp01, mix, ramp, stagger} from '../core/motion';
import {LOGO, LOGO_ASPECT} from '../../brand';
import {V3} from './stage';
import {basketballMaps, courtTopTexture, jerseyTexture, phoneScreenTexture, ribbonTexture, scoreboardTexture, useFontReady, usePublicTexture, useTTF} from './textures';

const deg = (d: number) => (d * Math.PI) / 180;
const GOLD_METAL = {color: '#E2B85C', metalness: 1, roughness: 0.22, envMapIntensity: 1.9} as const;

type Placed = {position?: V3; scale?: number};

// ------------------------------------------------------------------ Basketball3D
export type Basketball3DProps = Placed & {
  /** degrees of spin per frame around the tilted axis */
  spin?: number;
  /** axis tilt in degrees */
  tilt?: number;
  radius?: number;
  /** optional vertical float amplitude (world units). Never a bounce: it hovers. */
  hover?: number;
};

export const Basketball3D: React.FC<Basketball3DProps> = ({position = [0, 0.55, 0], scale = 1, spin = 2.2, tilt = 18, radius = 0.42, hover = 0.03}) => {
  const f = useCurrentFrame();
  const maps = useMemo(() => basketballMaps(2048), []);
  const y = position[1] + Math.sin(f * 0.06) * hover;
  return (
    <group position={[position[0], y, position[2]]} scale={scale} rotation={[0, 0, deg(tilt)]}>
      <mesh rotation={[deg(-12), deg(f * spin), 0]} castShadow>
        <sphereGeometry args={[radius, 128, 96]} />
        <meshStandardMaterial map={maps.map} bumpMap={maps.bump} bumpScale={1.4} roughnessMap={maps.rough} roughness={0.95} metalness={0} envMapIntensity={0.7} />
      </mesh>
    </group>
  );
};

// ------------------------------------------------------------------ Trophy3D
const trophyProfile = () => {
  const p: [number, number][] = [
    [0, 0], [0.3, 0], [0.3, 0.05], [0.22, 0.09], [0.08, 0.15], [0.055, 0.2], [0.05, 0.4], [0.075, 0.46], [0.14, 0.49], [0.09, 0.52],
    [0.12, 0.56], [0.22, 0.64], [0.3, 0.78], [0.34, 0.95], [0.355, 1.08], [0.37, 1.1], [0.34, 1.1], [0.32, 0.98], [0.28, 0.82], [0.18, 0.7], [0, 0.66],
  ];
  return p.map(([x, y]) => new THREE.Vector2(x, y));
};

export type Trophy3DProps = Placed & {spin?: number; plinth?: boolean};

export const Trophy3D: React.FC<Trophy3DProps> = ({position = [0, 0, 0], scale = 1, spin = 0.6, plinth = true}) => {
  const f = useCurrentFrame();
  const lathe = useMemo(() => new THREE.LatheGeometry(trophyProfile(), 96), []);
  const handle = useMemo(() => new THREE.TorusGeometry(0.17, 0.022, 16, 48, Math.PI * 1.15), []);
  return (
    <group position={position} scale={scale} rotation={[0, deg(-20 + f * spin), 0]}>
      {plinth && (
        <>
          <mesh position={[0, 0.11, 0]} castShadow receiveShadow>
            <boxGeometry args={[0.66, 0.22, 0.66]} />
            <meshStandardMaterial color={C.navyDeep} roughness={0.35} metalness={0.2} />
          </mesh>
          <mesh position={[0, 0.11, 0.333]}>
            <boxGeometry args={[0.36, 0.08, 0.006]} />
            <meshStandardMaterial {...GOLD_METAL} roughness={0.32} />
          </mesh>
        </>
      )}
      <group position={[0, plinth ? 0.22 : 0, 0]}>
        <mesh geometry={lathe} castShadow>
          <meshPhysicalMaterial {...GOLD_METAL} clearcoat={0.6} clearcoatRoughness={0.15} side={THREE.DoubleSide} />
        </mesh>
        {[-1, 1].map((s) => (
          <mesh key={s} geometry={handle} position={[s * 0.33, 0.86, 0]} rotation={[0, s > 0 ? 0 : Math.PI, deg(-100)]} castShadow>
            <meshPhysicalMaterial {...GOLD_METAL} clearcoat={0.6} />
          </mesh>
        ))}
      </group>
    </group>
  );
};

// ------------------------------------------------------------------ Medal3D
const starShape = (r1: number, r2: number, n = 5) => {
  const s = new THREE.Shape();
  for (let i = 0; i <= n * 2; i++) {
    const a = Math.PI / 2 + (i * Math.PI) / n;
    const r = i % 2 ? r2 : r1;
    if (i === 0) s.moveTo(Math.cos(a) * r, Math.sin(a) * r);
    else s.lineTo(Math.cos(a) * r, Math.sin(a) * r);
  }
  return s;
};

export type Medal3DProps = Placed & {ribbonColor?: string; stripe?: string; inAt?: number};

export const Medal3D: React.FC<Medal3DProps> = ({position = [0, 0.95, 0], scale = 1, ribbonColor = C.navy, stripe = C.gold, inAt = 0}) => {
  const f = useCurrentFrame() - inAt;
  const ribbon = useMemo(() => ribbonTexture(ribbonColor, stripe), [ribbonColor, stripe]);
  const star = useMemo(() => new THREE.ExtrudeGeometry(starShape(0.15, 0.065), {depth: 0.02, bevelEnabled: true, bevelThickness: 0.008, bevelSize: 0.006, bevelSegments: 3}), []);
  // damped swing (pendulum) + a slow turn to show thickness
  const swing = deg(9) * Math.sin(f * 0.11) * Math.exp(-Math.max(0, f) / 70);
  const turn = deg(mix(-38, 18, ramp(f, 0, 80, 'calm')));
  return (
    <group position={position} scale={scale} rotation={[0, 0, swing]}>
      {/* ribbon: two strips meeting at the ring, going up out of frame */}
      {[-1, 1].map((s) => (
        <mesh key={s} position={[s * 0.12, 0.62, -0.02]} rotation={[0, 0, s * deg(-12)]}>
          <planeGeometry args={[0.2, 1.1]} />
          <meshStandardMaterial map={ribbon} roughness={0.6} side={THREE.DoubleSide} />
        </mesh>
      ))}
      <group position={[0, 0, 0]} rotation={[0, turn, 0]}>
        <mesh position={[0, 0.39, 0]} rotation={[0, Math.PI / 2, 0]} castShadow>
          <torusGeometry args={[0.05, 0.012, 12, 32]} />
          <meshStandardMaterial {...GOLD_METAL} />
        </mesh>
        <mesh rotation={[Math.PI / 2, 0, 0]} castShadow>
          <cylinderGeometry args={[0.36, 0.36, 0.05, 96]} />
          <meshPhysicalMaterial {...GOLD_METAL} roughness={0.28} clearcoat={0.4} />
        </mesh>
        <mesh position={[0, 0, 0.027]}>
          <torusGeometry args={[0.33, 0.012, 12, 96]} />
          <meshStandardMaterial {...GOLD_METAL} roughness={0.15} />
        </mesh>
        <mesh position={[0, 0, 0.026]}>
          <circleGeometry args={[0.3, 96]} />
          <meshStandardMaterial color="#B98F3A" metalness={1} roughness={0.42} />
        </mesh>
        <mesh geometry={star} position={[0, 0, 0.02]} castShadow>
          <meshStandardMaterial {...GOLD_METAL} roughness={0.14} />
        </mesh>
      </group>
    </group>
  );
};

// ------------------------------------------------------------------ Jersey3D
const jerseyShape = () => {
  const s = new THREE.Shape();
  s.moveTo(-0.5, 0);
  s.lineTo(0.5, 0);
  s.lineTo(0.5, 0.72);
  s.quadraticCurveTo(0.33, 0.8, 0.31, 1.12);
  s.lineTo(0.17, 1.14);
  s.quadraticCurveTo(0.13, 0.9, 0, 0.88);
  s.quadraticCurveTo(-0.13, 0.9, -0.17, 1.14);
  s.lineTo(-0.31, 1.12);
  s.quadraticCurveTo(-0.33, 0.8, -0.5, 0.72);
  s.lineTo(-0.5, 0);
  return s;
};

export type Jersey3DProps = Placed & {number?: string; name?: string; primary?: string; trim?: string; numberColor?: string; inAt?: number};

/** Jersey = finely subdivided plane bent like fabric over a torso, cut out by the jersey outline (alpha), plus a
 *  darker back layer for thickness. (A bent ExtrudeGeometry faceted badly: its caps have few, large triangles.) */
export const Jersey3D: React.FC<Jersey3DProps> = ({position = [0, 0.18, 0], scale = 1, number = '7', name = 'E2A', primary = C.navy, trim = C.gold, numberColor, inAt = 0}) => {
  const f = useCurrentFrame() - inAt;
  const fontReady = useFontReady('800 100px "Barlow Condensed"');
  const W = 1, Hj = 1.14;
  const geo = useMemo(() => {
    const g = new THREE.PlaneGeometry(W, Hj, 80, 90);
    g.translate(0, Hj / 2, 0);
    const p = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i);
      // torso curvature (front bulges, sides wrap back) + soft vertical folds
      p.setZ(i, -0.42 * x * x + 0.012 * Math.sin(x * 9 + y * 2) + 0.03 * Math.sin(y * 3.2));
    }
    g.computeVertexNormals();
    return g;
  }, []);
  const face = useMemo(() => {
    if (!fontReady) return null;
    const outline = jerseyShape().getPoints(40);
    return jerseyTexture({w: W, h: Hj, primary, trim, number, name, numberColor, outline});
  }, [fontReady, primary, trim, number, name, numberColor]);
  if (!face) return null;
  const rotY = deg(mix(-30, 14, ramp(f, 0, 90, 'calm')));
  const sway = Math.sin(f * 0.07) * deg(1.5);
  return (
    <group position={position} scale={scale} rotation={[0, rotY, sway]}>
      <mesh geometry={geo} castShadow>
        <meshStandardMaterial map={face} alphaTest={0.5} roughness={0.8} side={THREE.FrontSide} />
      </mesh>
      <mesh geometry={geo} position={[0, 0, -0.025]} castShadow>
        <meshStandardMaterial map={face} alphaTest={0.5} color="#3A4150" roughness={0.9} side={THREE.DoubleSide} />
      </mesh>
    </group>
  );
};

// ------------------------------------------------------------------ MiniCourt3D
export type MiniCourt3DProps = Placed & {paint?: string; tiltIn?: boolean};

/** Half court in FIBA metres (x 0.1 world units per metre), hoop at the far baseline. */
export const MiniCourt3D: React.FC<MiniCourt3DProps> = ({position = [0, 0, 0], scale = 1, paint = C.navy}) => {
  // the base box sits ON the floor (top at y = 0.08 * scale): a top face at y = 0 z-fights with the cyclorama floor
  const top = useMemo(() => {
    return courtTopTexture(1024, 5, '#FFFFFF', paint);
  }, [paint]);
  const net = useMemo(() => {
    const pts = [new THREE.Vector2(0.0225, 0), new THREE.Vector2(0.019, -0.02), new THREE.Vector2(0.014, -0.04)];
    return new THREE.LatheGeometry(pts, 14);
  }, []);
  const m = 0.1;
  const zBase = -0.7; // far baseline
  return (
    <group position={[position[0], position[1] + 0.081 * scale, position[2]]} scale={scale}>
      <mesh position={[0, -0.04, 0]} receiveShadow castShadow>
        <boxGeometry args={[1.5, 0.08, 1.4]} />
        <meshStandardMaterial attach="material-0" color={C.navyDeep} roughness={0.6} />
        <meshStandardMaterial attach="material-1" color={C.navyDeep} roughness={0.6} />
        <meshStandardMaterial attach="material-2" map={top} color="#CFC4B4" roughness={0.55} metalness={0} envMapIntensity={0.5} />
        <meshStandardMaterial attach="material-3" color={C.navyDeep} roughness={0.6} />
        <meshStandardMaterial attach="material-4" color={C.navyDeep} roughness={0.6} />
        <meshStandardMaterial attach="material-5" color={C.navyDeep} roughness={0.6} />
      </mesh>
      {/* gold edge trim */}
      <mesh position={[0, -0.079, 0]}>
        <boxGeometry args={[1.52, 0.004, 1.42]} />
        <meshStandardMaterial {...GOLD_METAL} roughness={0.35} />
      </mesh>
      {/* hoop: pole behind baseline, arm, backboard 1.8 x 1.05 m at 1.2 m, rim r 0.225 m at 3.05 m */}
      <mesh position={[0, 0.17, zBase - 0.1]} castShadow>
        <boxGeometry args={[0.025, 0.34, 0.025]} />
        <meshStandardMaterial color={C.navyLift} roughness={0.4} metalness={0.6} />
      </mesh>
      <mesh position={[0, 0.33, zBase - 0.04]} castShadow>
        <boxGeometry args={[0.02, 0.02, 0.12]} />
        <meshStandardMaterial color={C.navyLift} roughness={0.4} metalness={0.6} />
      </mesh>
      <mesh position={[0, 0.29 + 0.0525, zBase + 1.2 * m]} castShadow>
        <boxGeometry args={[1.8 * m, 1.05 * m, 0.004]} />
        <meshPhysicalMaterial color="#DDE6F2" roughness={0.08} transmission={0} transparent opacity={0.55} />
      </mesh>
      <mesh position={[0, 0.29 + 0.03, zBase + 1.2 * m + 0.003]}>
        <planeGeometry args={[0.59 * m, 0.45 * m]} />
        <meshBasicMaterial color="#FFFFFF" wireframe />
      </mesh>
      <mesh position={[0, 0.305, zBase + 1.575 * m]} rotation={[Math.PI / 2, 0, 0]} castShadow>
        <torusGeometry args={[0.0225, 0.0018, 8, 40]} />
        <meshStandardMaterial color="#E0611C" roughness={0.4} metalness={0.3} />
      </mesh>
      <mesh geometry={net} position={[0, 0.305, zBase + 1.575 * m]}>
        <meshBasicMaterial color="#FFFFFF" wireframe transparent opacity={0.8} />
      </mesh>
    </group>
  );
};

// ------------------------------------------------------------------ Scoreboard3D
export type Scoreboard3DProps = Placed & {
  home: number;
  away: number;
  clock?: string;
  labels?: [string, string];
  /** frame at which the home score ticks up by `tickBy` (count-in), null = static */
  tickAt?: number | null;
  tickBy?: number;
  /** REQUIRED provenance of the numbers ('SAMPLE DATA' for demos) */
  source: string;
};

export const Scoreboard3D: React.FC<Scoreboard3DProps> = ({position = [0, 0.95, 0], scale = 1, home, away, clock = '04:12', labels = ['HOME', 'AWAY'], tickAt = 30, tickBy = 2}) => {
  const f = useCurrentFrame();
  const fontReady = useFontReady('700 40px "Barlow Condensed"');
  const shown = tickAt !== null && f < (tickAt ?? 0) ? home - tickBy : home;
  const flash = tickAt !== null ? Math.exp(-Math.max(0, f - (tickAt ?? 0)) / 6) * (f >= (tickAt ?? 0) ? 1 : 0) : 0;
  const tex = useMemo(() => (fontReady ? scoreboardTexture(String(shown), String(away), clock, labels) : null), [fontReady, shown, away, clock, labels]);
  const body = useMemo(() => new RoundedBoxGeometry(1.7, 0.92, 0.2, 4, 0.04), []);
  if (!tex) return null;
  return (
    <group position={position} scale={scale} rotation={[deg(4), deg(-14 + Math.sin(f * 0.02) * 2), 0]}>
      {[-0.55, 0.55].map((x) => (
        <mesh key={x} position={[x, 1.0, 0]}>
          <cylinderGeometry args={[0.008, 0.008, 1.1, 8]} />
          <meshStandardMaterial color="#8A93A6" metalness={0.8} roughness={0.3} />
        </mesh>
      ))}
      <mesh geometry={body} castShadow>
        <meshStandardMaterial color="#141A26" metalness={0.55} roughness={0.38} />
      </mesh>
      <mesh position={[0, 0, 0.101]}>
        <planeGeometry args={[1.56, 0.78]} />
        <meshStandardMaterial map={tex.map} emissiveMap={tex.emissive} emissive="#FFFFFF" emissiveIntensity={1.5 + flash * 1.2} roughness={0.3} />
      </mesh>
      <mesh position={[0, -0.47, 0.06]}>
        <boxGeometry args={[1.5, 0.012, 0.012]} />
        <meshStandardMaterial {...GOLD_METAL} />
      </mesh>
    </group>
  );
};

// ------------------------------------------------------------------ Phone3D
export type Phone3DProps = Placed & {
  /** screen texture slot: public path of a 9:19.5 image (e.g. a still of the reel). Default = minimal E2A card */
  screen?: string;
  screenTitle?: string;
  inAt?: number;
};

export const Phone3D: React.FC<Phone3DProps> = ({position = [0, 0.75, 0], scale = 1, screen, screenTitle = 'MORE THAN A GAME', inAt = 0}) => {
  const f = useCurrentFrame() - inAt;
  const fontReady = useFontReady('800 92px "Barlow Condensed"');
  const img = usePublicTexture(screen);
  const fallback = useMemo(() => (fontReady && !screen ? phoneScreenTexture(screenTitle) : null), [fontReady, screen, screenTitle]);
  const body = useMemo(() => new RoundedBoxGeometry(0.5, 1.04, 0.06, 6, 0.065), []);
  const screenTex = img ?? fallback;
  if (!screenTex) return null;
  const k = ramp(f, 0, 70, 'calm');
  return (
    <group position={position} scale={scale} rotation={[deg(mix(-14, -6, k)), deg(mix(36, -16, k)), deg(mix(6, 2, k))]}>
      <mesh geometry={body} castShadow>
        <meshPhysicalMaterial color="#1A2233" metalness={0.75} roughness={0.25} clearcoat={0.8} clearcoatRoughness={0.1} />
      </mesh>
      <mesh position={[0, 0, 0.0305]}>
        <planeGeometry args={[0.47, 1.01]} />
        <meshStandardMaterial color="#05080F" roughness={0.12} metalness={0.3} />
      </mesh>
      <mesh position={[0, 0, 0.031]}>
        <planeGeometry args={[0.44, 0.96]} />
        <meshStandardMaterial map={screenTex} emissiveMap={screenTex} emissive="#FFFFFF" emissiveIntensity={0.7} roughness={0.2} toneMapped={false} />
      </mesh>
      <mesh position={[0, 0.455, 0.032]}>
        <capsuleGeometry args={[0.012, 0.06, 4, 12]} />
        <meshBasicMaterial color="#000000" />
      </mesh>
    </group>
  );
};

// ------------------------------------------------------------------ Logo3D
const sweepShader = {
  uniforms: {map: {value: null as THREE.Texture | null}, u: {value: -1}, strength: {value: 0.9}},
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
  fragmentShader: `uniform sampler2D map; uniform float u; uniform float strength; varying vec2 vUv;
    void main(){ float a = texture2D(map, vUv).a; float d = abs((vUv.x + vUv.y * 0.45) - u);
      float band = smoothstep(0.12, 0.0, d); gl_FragColor = vec4(vec3(1.0, 0.93, 0.78) * band * a * strength, 1.0); }`,
};

export type Logo3DProps = Placed & {
  /** logo height in world units (width follows LOGO_ASPECT: never distorted) */
  height?: number;
  layers?: number;
  thickness?: number;
  sweepAt?: number;
  sweepDur?: number;
  inAt?: number;
};

/** The official 2026 logo PNG (brand.ts) as stacked depth planes: real artwork, never redrawn. */
export const Logo3D: React.FC<Logo3DProps> = ({position = [0, 0.95, 0], scale = 1, height = 1.1, layers = 14, thickness = 0.05, sweepAt = 34, sweepDur = 36, inAt = 0}) => {
  const f = useCurrentFrame() - inAt;
  const map = usePublicTexture(LOGO);
  const sweepMat = useMemo(() => new THREE.ShaderMaterial({...sweepShader, uniforms: THREE.UniformsUtils.clone(sweepShader.uniforms), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false}), []);
  if (!map) return null;
  sweepMat.uniforms.map.value = map;
  sweepMat.uniforms.u.value = mix(-0.4, 1.9, ramp(f, sweepAt, sweepDur, 'move'));
  const w = height * LOGO_ASPECT;
  const k = ramp(f, 0, 60, 'enter');
  return (
    <group position={position} scale={scale} rotation={[0, deg(mix(-48, -8, k) + Math.sin(f * 0.03) * 3), 0]}>
      {Array.from({length: layers}, (_, i) => {
        const z = -thickness * (i / (layers - 1));
        const front = i === 0;
        return (
          <mesh key={i} position={[0, 0, z]} castShadow={i === layers - 1}>
            <planeGeometry args={[w, height]} />
            <meshStandardMaterial map={map} alphaTest={0.5} color={front ? '#E4E4E4' : '#6E5A2E'} roughness={front ? 0.45 : 0.35} metalness={front ? 0.05 : 0.7} side={THREE.DoubleSide} />
          </mesh>
        );
      })}
      <mesh position={[0, 0, 0.002]} material={sweepMat}>
        <planeGeometry args={[w, height]} />
      </mesh>
    </group>
  );
};

// ------------------------------------------------------------------ ExtrudedText3D
export type ExtrudedText3DProps = Placed & {
  text: string;
  size?: number;
  depth?: number;
  font?: string;
  inAt?: number;
  /** per-letter rise duration (frames); total stagger capped at 15 frames */
  letterDur?: number;
  color?: string;
  sideColor?: string;
};

/** Extruded type from the local OFL Barlow Condensed 800 (TTF converted from the repo woff2 via fonttools). */
export const ExtrudedText3D: React.FC<ExtrudedText3DProps> = ({text, position = [0, 0.4, 0], scale = 1, size = 0.42, depth = 0.12, font: fontPath, inAt = 0, letterDur = 20, color = '#F2F2F2', sideColor = C.goldDeep}) => {
  const f = useCurrentFrame() - inAt;
  const font = useTTF(fontPath);
  const letters = useMemo(() => {
    if (!font) return [];
    const data = font.data as unknown as {resolution: number; glyphs: Record<string, {ha: number}>};
    let x = 0;
    const out: {geo: THREE.BufferGeometry; x: number; w: number}[] = [];
    for (const ch of text) {
      const adv = ((data.glyphs[ch]?.ha ?? data.resolution * 0.3) * size) / data.resolution;
      if (ch !== ' ') {
        const g = new TextGeometry(ch, {font, size, depth, curveSegments: 10, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.008, bevelSegments: 3});
        g.computeBoundingBox();
        out.push({geo: g, x, w: adv});
      }
      x += adv + size * 0.02;
    }
    const total = x - size * 0.02;
    out.forEach((l) => (l.x -= total / 2));
    return out;
  }, [font, text, size, depth]);
  if (!font) return null;
  return (
    <group position={position} scale={scale}>
      {letters.map((l, i) => {
        const k = ramp(f, stagger(i, letters.length, 3, 15), letterDur, 'enter');
        return (
          <group key={i} position={[l.x + l.w / 2, mix(-0.35, 0, k), 0]} rotation={[deg(mix(-85, 0, k)), 0, 0]}>
            <mesh geometry={l.geo} position={[-l.w / 2, 0, -depth / 2]} castShadow visible={k > 0.001}>
              <meshStandardMaterial attach="material-0" color={color} roughness={0.35} metalness={0.1} />
              <meshStandardMaterial attach="material-1" color={sideColor} roughness={0.3} metalness={0.9} />
            </mesh>
          </group>
        );
      })}
    </group>
  );
};

// ------------------------------------------------------------------ Globe3D / TravelArc3D
export type LatLon = {lat: number; lon: number; label?: string};
export const SYDNEY: LatLon = {lat: -33.87, lon: 151.21, label: 'Sydney'};
export const BARCELONA: LatLon = {lat: 41.39, lon: 2.17, label: 'Barcelona'};

const vec = (p: LatLon, r = 1) => {
  const la = deg(p.lat), lo = deg(p.lon);
  return new THREE.Vector3(Math.cos(la) * Math.sin(lo) * r, Math.sin(la) * r, Math.cos(la) * Math.cos(lo) * r);
};

/** great-circle point at t with a lift so the arc leaves the surface (altitude in radii) */
export const arcPoint = (a: LatLon, b: LatLon, t: number, lift = 0.2) => {
  const va = vec(a), vb = vec(b);
  const om = va.angleTo(vb);
  const s = Math.sin(om);
  const p = va.clone().multiplyScalar(Math.sin((1 - t) * om) / s).add(vb.clone().multiplyScalar(Math.sin(t * om) / s));
  return p.normalize().multiplyScalar(1 + lift * Math.sin(Math.PI * t));
};

export type Globe3DProps = Placed & {
  from?: LatLon;
  to?: LatLon;
  /** arc draw start / duration (frames) */
  arcAt?: number;
  arcDur?: number;
  radius?: number;
  dotStep?: number;
};

/** Globe with a lat/long dot lattice and an animated great-circle TravelArc (default Sydney -> Barcelona).
 *  The globe turns to keep the travelling head in view. No country shapes: no map data is bundled. */
export const Globe3D: React.FC<Globe3DProps> = ({position = [0, 1.0, 0], scale = 1, from = SYDNEY, to = BARCELONA, arcAt = 20, arcDur = 70, radius = 0.8, dotStep = 4}) => {
  const f = useCurrentFrame();
  const dots = useMemo(() => {
    const pts: number[] = [];
    for (let lat = -84; lat <= 84; lat += dotStep) {
      const n = Math.max(1, Math.round((360 / dotStep) * Math.cos(deg(lat))));
      for (let i = 0; i < n; i++) {
        const v = vec({lat, lon: (i / n) * 360}, 1.002);
        pts.push(v.x, v.y, v.z);
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
    return g;
  }, [dotStep]);
  const t = ramp(f, arcAt, arcDur, 'move');
  const tube = useMemo(() => {
    const n = 96;
    const pts = Array.from({length: n + 1}, (_, i) => arcPoint(from, to, (i / n) * Math.max(0.002, t)));
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 160, 0.0075, 8, false);
  }, [from, to, t]);
  const head = arcPoint(from, to, Math.max(0.002, t));
  // camera-facing centre follows the head (eased), from the origin city to the destination
  const cLat = mix(from.lat, to.lat, t) * 0.55;
  const lonA = from.lon, lonB = to.lon;
  const dLon = ((lonB - lonA + 540) % 360) - 180; // shortest way round
  const cLon = lonA + dLon * clamp01(ramp(f, arcAt - 10, arcDur + 10, 'move'));
  const marker = (p: LatLon, k: number) => {
    const v = vec(p, 1.004);
    return (
      <group key={p.label} position={v} scale={k}>
        <mesh>
          <sphereGeometry args={[0.022, 16, 12]} />
          <meshStandardMaterial color={C.gold} emissive={C.gold} emissiveIntensity={1.2} />
        </mesh>
      </group>
    );
  };
  return (
    <group position={position} scale={scale * radius}>
      <group rotation={new THREE.Euler(deg(cLat), deg(-cLon), 0, 'XYZ')}>
        <mesh castShadow>
          <sphereGeometry args={[1, 96, 64]} />
          <meshStandardMaterial color={C.navyLift} roughness={0.55} metalness={0.1} envMapIntensity={0.6} />
        </mesh>
        <points geometry={dots}>
          <pointsMaterial color="#DCE4F2" size={0.012} sizeAttenuation transparent opacity={0.5} depthWrite={false} />
        </points>
        {marker(from, 1)}
        {marker(to, ramp(f, arcAt + arcDur - 6, 12, 'settle'))}
        <mesh geometry={tube}>
          <meshStandardMaterial color={C.gold} emissive={C.gold} emissiveIntensity={0.9} roughness={0.3} />
        </mesh>
        {t > 0 && t < 1 && (
          <mesh position={head}>
            <sphereGeometry args={[0.02, 16, 12]} />
            <meshBasicMaterial color="#FFF3D6" toneMapped={false} />
          </mesh>
        )}
      </group>
      {/* thin atmosphere rim */}
      <mesh scale={1.04}>
        <sphereGeometry args={[1, 64, 48]} />
        <meshBasicMaterial color="#8FA8D8" transparent opacity={0.06} side={THREE.BackSide} depthWrite={false} />
      </mesh>
    </group>
  );
};

/** Arc alone (for re-use on another globe or map): returns the tube between two cities at progress t. */
export const TravelArc3D: React.FC<{from?: LatLon; to?: LatLon; t: number; radius?: number; color?: string}> = ({from = SYDNEY, to = BARCELONA, t, radius = 0.0075, color = C.gold}) => {
  const tube = useMemo(() => {
    const n = 96;
    const pts = Array.from({length: n + 1}, (_, i) => arcPoint(from, to, (i / n) * Math.max(0.002, t)));
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 160, radius, 8, false);
  }, [from, to, t, radius]);
  return (
    <mesh geometry={tube}>
      <meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.9} roughness={0.3} />
    </mesh>
  );
};
