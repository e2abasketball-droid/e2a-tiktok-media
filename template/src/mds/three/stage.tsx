// MDS three — studio presentation stage for 3D assets (@remotion/three).
// Navy cyclorama, warm-gold key + cool-white rim, soft PCF shadows + blob contact shadow, PMREM RoomEnvironment
// reflections, optional subtle bloom (three's UnrealBloomPass through EffectComposer, verified with --gl=swangle).
// DETERMINISM: no useFrame clocks drive motion. Everything moves from useCurrentFrame(); the composer is only
// asked to render the frame Remotion is already showing.
import React, {useEffect, useMemo} from 'react';
import {ThreeCanvas} from '@remotion/three';
import {useThree, useFrame} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/examples/jsm/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/examples/jsm/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/examples/jsm/postprocessing/OutputPass.js';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {C, EASE, EaseName} from '../core/tokens';
import {useStagePreload} from './textures';
import {LOGO} from '../../brand';
import {ramp, mix} from '../core/motion';

export type V3 = [number, number, number];

// ------------------------------------------------------------------ camera presets
/**
 * Camera move presets, all eased with MDS EASE curves over [from, from + dur] frames (relative to the Sequence).
 * - static: fixed position
 * - dolly: straight push / pull between two distances along the same view direction
 * - orbit: arc around the target between two azimuths (degrees) at a fixed radius and height
 * - crane: rises (or drops) between two heights while keeping the target framed
 */
export type CameraPreset =
  | {type: 'static'; pos: V3; target?: V3; fov?: number}
  | {type: 'dolly'; dir?: V3; fromDist: number; toDist: number; target?: V3; from?: number; dur?: number; ease?: EaseName; fov?: number}
  | {type: 'orbit'; fromDeg: number; toDeg: number; radius: number; height: number; target?: V3; from?: number; dur?: number; ease?: EaseName; fov?: number}
  | {type: 'crane'; fromY: number; toY: number; radius: number; deg?: number; target?: V3; from?: number; dur?: number; ease?: EaseName; fov?: number};

export const cameraAt = (p: CameraPreset, frame: number): {pos: V3; target: V3; fov: number} => {
  const target = p.target ?? [0, 0.6, 0];
  const fov = p.fov ?? 32;
  if (p.type === 'static') return {pos: p.pos, target, fov};
  const k = ramp(frame, p.from ?? 0, p.dur ?? 90, p.ease ?? 'move');
  if (p.type === 'dolly') {
    const d0 = p.dir ?? [0, 0.18, 1];
    const n = Math.hypot(...d0);
    const dist = mix(p.fromDist, p.toDist, k);
    return {pos: [target[0] + (d0[0] / n) * dist, target[1] + (d0[1] / n) * dist, target[2] + (d0[2] / n) * dist], target, fov};
  }
  if (p.type === 'orbit') {
    const a = (mix(p.fromDeg, p.toDeg, k) * Math.PI) / 180;
    return {pos: [target[0] + Math.sin(a) * p.radius, p.height, target[2] + Math.cos(a) * p.radius], target, fov};
  }
  const a = ((p.deg ?? 0) * Math.PI) / 180;
  return {pos: [target[0] + Math.sin(a) * p.radius, mix(p.fromY, p.toY, k), target[2] + Math.cos(a) * p.radius], target, fov};
};

const CameraRig: React.FC<{preset: CameraPreset}> = ({preset}) => {
  const frame = useCurrentFrame();
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const c = cameraAt(preset, frame);
  camera.position.set(...c.pos);
  camera.lookAt(...c.target);
  if (camera.fov !== c.fov) {
    camera.fov = c.fov;
    camera.updateProjectionMatrix();
  }
  return null;
};

// ------------------------------------------------------------------ environment + cyclorama
const StudioEnv: React.FC<{intensity?: number}> = ({intensity = 0.55}) => {
  const {gl, scene} = useThree();
  const env = useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const tex = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    pm.dispose();
    return tex;
  }, [gl]);
  // set synchronously during render: the canvas is drawn once per Remotion frame, an effect would be too late
  scene.environment = env;
  scene.environmentIntensity = intensity;
  useEffect(() => () => env.dispose(), [env]);
  return null;
};

/** Seamless studio backdrop: floor that curves up into a back wall (no visible horizon line). */
const cycloramaGeometry = (w = 14, depth = 6, radius = 2.2, height = 8, seg = 24) => {
  // profile in (z, y): floor from z = depth to 0, quarter circle up, wall up to height
  const pts: THREE.Vector2[] = [];
  pts.push(new THREE.Vector2(depth, 0));
  pts.push(new THREE.Vector2(0, 0));
  for (let i = 1; i <= seg; i++) {
    const a = (i / seg) * (Math.PI / 2);
    pts.push(new THREE.Vector2(-Math.sin(a) * radius, radius - Math.cos(a) * radius));
  }
  pts.push(new THREE.Vector2(-radius, height));
  const g = new THREE.BufferGeometry();
  const pos: number[] = [];
  const uv: number[] = [];
  const idx: number[] = [];
  const cols = 2;
  pts.forEach((p, i) => {
    for (let c = 0; c < cols; c++) {
      const x = (c / (cols - 1) - 0.5) * w;
      pos.push(x, p.y, p.x);
      uv.push(c / (cols - 1), i / (pts.length - 1));
    }
  });
  for (let i = 0; i < pts.length - 1; i++) {
    const a = i * cols, b = a + 1, c = a + cols, d = c + 1;
    idx.push(a, c, b, b, c, d);
  }
  g.setIndex(idx);
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return g;
};

const Cyclorama: React.FC<{color?: string; z?: number}> = ({color = '#081530', z = -1.6}) => {
  const geo = useMemo(() => cycloramaGeometry(), []);
  return (
    <mesh geometry={geo} position={[0, 0, z]} receiveShadow>
      <meshStandardMaterial color={color} roughness={0.95} metalness={0} side={THREE.DoubleSide} envMapIntensity={0.06} />
    </mesh>
  );
};

/** Soft blob shadow under an object (always reliable, complements the PCF shadow). */
const blobTex = (() => {
  let t: THREE.CanvasTexture | null = null;
  return () => {
    if (t) return t;
    const c = document.createElement('canvas');
    c.width = c.height = 256;
    const g = c.getContext('2d')!;
    const grd = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    grd.addColorStop(0, 'rgba(0,0,0,0.75)');
    grd.addColorStop(0.45, 'rgba(0,0,0,0.35)');
    grd.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = grd;
    g.fillRect(0, 0, 256, 256);
    t = new THREE.CanvasTexture(c);
    return t;
  };
})();

export const ContactShadow: React.FC<{size?: number; opacity?: number; position?: V3}> = ({size = 1.2, opacity = 0.6, position = [0, 0.002, 0]}) => {
  const tex = useMemo(() => blobTex(), []);
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={position} renderOrder={1}>
      <planeGeometry args={[size, size]} />
      <meshBasicMaterial map={tex} transparent opacity={opacity} depthWrite={false} />
    </mesh>
  );
};

// ------------------------------------------------------------------ lights
const StudioLights: React.FC<{rim?: number}> = ({rim = 2.4}) => (
  <>
    <hemisphereLight args={['#C9D6F0', C.navyDeep, 0.22]} />
    {/* key: warm gold, high front-left, soft shadows */}
    <directionalLight
      position={[-3.2, 5.2, 4.2]}
      intensity={2.6}
      color="#FFE2B0"
      castShadow
      shadow-mapSize-width={1024}
      shadow-mapSize-height={1024}
      shadow-camera-left={-3}
      shadow-camera-right={3}
      shadow-camera-top={3}
      shadow-camera-bottom={-3}
      shadow-camera-near={0.5}
      shadow-camera-far={20}
      shadow-bias={-0.0008}
      shadow-normalBias={0.02}
      shadow-radius={6}
    />
    {/* rim: cool white from behind-right, separates the asset from the navy */}
    <directionalLight position={[3.5, 3.2, -4]} intensity={rim} color="#E8F0FF" />
    {/* low gold kicker on the floor side */}
    <pointLight position={[2.4, 0.6, 2.2]} intensity={1.4} distance={8} decay={2} color={C.gold} />
  </>
);

// ------------------------------------------------------------------ bloom (optional)
const Bloom: React.FC<{strength: number; threshold: number; radius: number}> = ({strength, threshold, radius}) => {
  const {gl, scene, camera, size} = useThree();
  const composer = useMemo(() => {
    const comp = new EffectComposer(gl);
    comp.addPass(new RenderPass(scene, camera));
    comp.addPass(new UnrealBloomPass(new THREE.Vector2(size.width, size.height), strength, radius, threshold));
    comp.addPass(new OutputPass());
    comp.setPixelRatio(gl.getPixelRatio());
    comp.setSize(size.width, size.height);
    return comp;
  }, [gl, scene, camera, size.width, size.height, strength, threshold, radius]);
  useEffect(() => () => composer.dispose(), [composer]);
  // priority 1 = take over rendering; called once per Remotion frame (frameloop is demand-driven by ThreeCanvas)
  useFrame(() => composer.render(), 1);
  return null;
};

// ------------------------------------------------------------------ Stage3D
export type Stage3DProps = {
  camera: CameraPreset;
  children?: React.ReactNode;
  backdrop?: string;
  /** bloom strength 0 = off (default subtle 0.15 on bright highlights only) */
  bloom?: number;
  envIntensity?: number;
  shadows?: boolean;
  /** contact shadow under the origin (size in world units), 0 = none */
  contact?: number;
  showCyclorama?: boolean;
  style?: React.CSSProperties;
  /** extra public textures used by assets inside (e.g. a Phone3D screen). The logo + TTF font are always preloaded. */
  preload?: string[];
};

export const Stage3D: React.FC<Stage3DProps> = ({camera, children, backdrop = C.navy, bloom = 0.15, envIntensity = 1.0, shadows = true, contact = 1.3, showCyclorama = true, style, preload = []}) => {
  const {width, height} = useVideoConfig();
  const ready = useStagePreload([LOGO, ...preload]);
  if (!ready) return null;
  return (
    <ThreeCanvas
      width={width}
      height={height}
      shadows={shadows}
      style={style}
      camera={{fov: 32, near: 0.05, far: 60, position: [0, 1.2, 6]}}
      gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.0, outputColorSpace: THREE.SRGBColorSpace, preserveDrawingBuffer: true}}
      onCreated={({gl, scene}) => {
        gl.shadowMap.type = THREE.PCFSoftShadowMap;
        scene.background = new THREE.Color(backdrop);
        scene.fog = new THREE.Fog(new THREE.Color(backdrop), 9, 22);
      }}
    >
      <CameraRig preset={camera} />
      <StudioEnv intensity={envIntensity} />
      <StudioLights />
      {showCyclorama && <Cyclorama />}
      {contact > 0 && <ContactShadow size={contact} />}
      {children}
      {bloom > 0 && <Bloom strength={bloom} threshold={0.95} radius={0.4} />}
    </ThreeCanvas>
  );
};

/** helper for assets: 0..1 eased progress inside the asset's own Sequence */
export const useK = (from: number, dur: number, ease: EaseName = 'enter') => ramp(useCurrentFrame(), from, dur, ease);
export {EASE};
