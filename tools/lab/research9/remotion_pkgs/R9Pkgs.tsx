// research9: functional test of Remotion packages E2A does not use yet (noise, shapes, transitions, motion-blur,
// layout-utils). NOT part of the template bundle: rendered from a throwaway dir by run_remotion_pkgs.sh, which installs
// the packages under /tmp (never into template/package.json). Brand: navy #0B1C3D, gold #C9A24D, white; Anton/Inter.
import React from 'react';
import {AbsoluteFill, Composition, interpolate, registerRoot, useCurrentFrame, useVideoConfig} from 'remotion';
import {noise2D} from '@remotion/noise';
import {Pie, Star, Triangle} from '@remotion/shapes';
import {TransitionSeries, linearTiming, springTiming} from '@remotion/transitions';
import {wipe} from '@remotion/transitions/wipe';
import {clockWipe} from '@remotion/transitions/clock-wipe';
import {iris} from '@remotion/transitions/iris';
import {slide} from '@remotion/transitions/slide';
import {CameraMotionBlur, Trail} from '@remotion/motion-blur';
import {fitText} from '@remotion/layout-utils';
import {ThreeCanvas} from '@remotion/three';

const NAVY = '#0B1C3D', GOLD = '#C9A24D', DEEP = '#A9842F', WHITE = '#FFFFFF';
const W = 1080, H = 1920;

const Label: React.FC<{t: string; sub: string}> = ({t, sub}) => (
  <div style={{position: 'absolute', top: 120, width: '100%', textAlign: 'center', color: WHITE, fontFamily: 'Inter, sans-serif'}}>
    <div style={{fontSize: 34, letterSpacing: 4, color: GOLD}}>{sub}</div>
    <div style={{fontSize: 64, fontWeight: 800}}>{t}</div>
  </div>
);

// half court lines in SVG (1 m = 60 px), hoop at (540, 1500)
const Court: React.FC = () => (
  <svg width={W} height={H} style={{position: 'absolute'}}>
    <rect x={90} y={600} width={900} height={1000} fill="none" stroke={WHITE} strokeWidth={4} opacity={0.6} />
    <rect x={540 - 147} y={1600 - 348} width={294} height={348} fill="none" stroke={WHITE} strokeWidth={4} opacity={0.6} />
    <path d={`M ${540 - 396} 1600 L ${540 - 396} ${1505} A 405 405 0 0 1 ${540 + 396} 1505 L ${540 + 396} 1600`} fill="none" stroke={WHITE} strokeWidth={4} opacity={0.6} />
    <circle cx={540} cy={1505} r={14} fill="none" stroke={GOLD} strokeWidth={5} />
  </svg>
);

// A: @remotion/noise -> deterministic "handheld" drift of the board (seeded, frame-pure)
const CardNoise: React.FC = () => {
  const f = useCurrentFrame();
  const dx = noise2D('cam-x', f / 45, 0) * 14, dy = noise2D('cam-y', 0, f / 45) * 10, rot = noise2D('cam-r', f / 60, 3) * 0.6;
  return (
    <AbsoluteFill style={{background: NAVY}}>
      <AbsoluteFill style={{transform: `translate(${dx}px, ${dy}px) rotate(${rot}deg)`}}><Court /></AbsoluteFill>
      <Label t="NOISE: HANDHELD DRIFT" sub="@remotion/noise" />
    </AbsoluteFill>
  );
};

// B: @remotion/shapes -> 24 s shot clock pie + play-call star + direction triangle
const CardShapes: React.FC = () => {
  const f = useCurrentFrame(), {fps} = useVideoConfig();
  const prog = Math.min(1, f / (fps * 1.3));
  return (
    <AbsoluteFill style={{background: NAVY, alignItems: 'center', justifyContent: 'center'}}>
      <Court />
      <div style={{position: 'absolute', top: 640, left: 340}}>
        <Pie radius={200} progress={1 - prog} fill={GOLD} closePath rotation={-Math.PI / 2} />
        <div style={{position: 'absolute', top: 140, width: 400, textAlign: 'center', fontSize: 110, color: NAVY, fontWeight: 900, fontFamily: 'Inter'}}>{Math.ceil(24 * (1 - prog))}</div>
      </div>
      <div style={{position: 'absolute', top: 1200, left: 220}}><Star points={5} innerRadius={40} outerRadius={90} fill={WHITE} cornerRadius={8} /></div>
      <div style={{position: 'absolute', top: 1220, left: 700, transform: `rotate(${prog * 90}deg)`}}><Triangle length={150} direction="up" fill={DEEP} cornerRadius={10} /></div>
      <Label t="SHAPES: CLOCK, ICONS" sub="@remotion/shapes" />
    </AbsoluteFill>
  );
};

// C: @remotion/motion-blur Trail on a 2D pass (layers of the same child, lagged)
const Ball: React.FC = () => {
  const f = useCurrentFrame();
  const u = interpolate(f, [5, 30], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const x = 160 + u * 760, y = 1300 - Math.sin(Math.PI * u) * 420;
  return <div style={{position: 'absolute', left: x - 40, top: y - 40, width: 80, height: 80, borderRadius: 40, background: '#E07A2E', border: '4px solid #3a1e08'}} />;
};
const CardTrail: React.FC = () => (
  <AbsoluteFill style={{background: NAVY}}>
    <Court />
    <Trail layers={6} lagInFrames={0.6} trailOpacity={0.9}><AbsoluteFill><Ball /></AbsoluteFill></Trail>
    <Label t="TRAIL: PASS BLUR" sub="@remotion/motion-blur" />
  </AbsoluteFill>
);

// D: @remotion/layout-utils fitText -> the title always fills the safe width (1 line), any length
const CardFit: React.FC<{title: string}> = ({title}) => {
  const {fontSize} = fitText({text: title, withinWidth: 900, fontFamily: 'Impact, Anton, sans-serif', fontWeight: 400});
  const fs = Math.min(fontSize, 260);
  return (
    <AbsoluteFill style={{background: NAVY, alignItems: 'center', justifyContent: 'center'}}>
      <div style={{fontFamily: 'Impact, Anton, sans-serif', fontSize: fs, color: WHITE, whiteSpace: 'nowrap'}}>{title}</div>
      <div style={{fontFamily: 'Inter', fontSize: 40, color: GOLD, marginTop: 30}}>fitText -&gt; {Math.round(fs)} px</div>
      <Label t="FIT TEXT: SAFE TITLES" sub="@remotion/layout-utils" />
    </AbsoluteFill>
  );
};

export const R9Pkgs: React.FC<{title: string}> = ({title}) => (
  <TransitionSeries>
    <TransitionSeries.Sequence durationInFrames={40}><CardNoise /></TransitionSeries.Sequence>
    <TransitionSeries.Transition presentation={wipe({direction: 'from-left'})} timing={linearTiming({durationInFrames: 12})} />
    <TransitionSeries.Sequence durationInFrames={40}><CardShapes /></TransitionSeries.Sequence>
    <TransitionSeries.Transition presentation={clockWipe({width: W, height: H})} timing={linearTiming({durationInFrames: 12})} />
    <TransitionSeries.Sequence durationInFrames={40}><CardTrail /></TransitionSeries.Sequence>
    <TransitionSeries.Transition presentation={iris({width: W, height: H})} timing={springTiming({config: {damping: 200}, durationInFrames: 14})} />
    <TransitionSeries.Sequence durationInFrames={40}><CardFit title={title} /></TransitionSeries.Sequence>
    <TransitionSeries.Transition presentation={slide({direction: 'from-bottom'})} timing={linearTiming({durationInFrames: 10})} />
    <TransitionSeries.Sequence durationInFrames={20}><CardFit title="MORE THAN A GAME" /></TransitionSeries.Sequence>
  </TransitionSeries>
);

// 3D cost probe: a small three.js scene (ball crossing fast) with / without CameraMotionBlur (N full re-renders/frame)
const BallScene: React.FC = () => {
  const f = useCurrentFrame();
  const x = interpolate(f, [0, 20], [-3, 3], {extrapolateRight: 'clamp'});
  return (
    <>
      <ambientLight intensity={0.6} />
      <directionalLight position={[3, 5, 4]} intensity={1.2} />
      <mesh position={[x, 0.3, 0]}><sphereGeometry args={[0.4, 48, 32]} /><meshStandardMaterial color="#E07A2E" /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.2, 0]}><planeGeometry args={[12, 12]} /><meshStandardMaterial color="#c8a06a" /></mesh>
    </>
  );
};
export const R9Blur3D: React.FC<{samples: number}> = ({samples}) => {
  const scene = (
    <AbsoluteFill style={{background: NAVY}}>
      <ThreeCanvas width={540} height={960} camera={{position: [0, 2, 6], fov: 45}}><BallScene /></ThreeCanvas>
    </AbsoluteFill>
  );
  return samples > 1 ? <CameraMotionBlur samples={samples} shutterAngle={180}>{scene}</CameraMotionBlur> : scene;
};

const Root: React.FC = () => (
  <>
    <Composition id="R9Pkgs" component={R9Pkgs} durationInFrames={40 * 4 + 20 - 48} fps={30} width={W} height={H} defaultProps={{title: 'HORNS: THE SHORT ROLL'}} />
    <Composition id="R9Blur3D" component={R9Blur3D} durationInFrames={20} fps={30} width={540} height={960} defaultProps={{samples: 1}} />
  </>
);
registerRoot(Root);
