// MDS three — 3D asset gallery (9:16, ~28 s). Each asset gets its own Stage3D inside a Sequence, so only one WebGL
// context is alive at a time. Render with CONC=1..2 (3D is the slowest MDS module).
import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame} from 'remotion';
import {C, DUR, FONT, TRACK, TYPE} from '../core/tokens';
import {ramp} from '../core/motion';
import {Field, GalleryCaption, Logo, Tag} from '../core/primitives';
import {CameraPreset, Stage3D} from './stage';
import {Basketball3D, ExtrudedText3D, Globe3D, Jersey3D, Logo3D, Medal3D, MiniCourt3D, Phone3D, Scoreboard3D, Trophy3D} from './assets';

type Scene = {name: string; note: string; dur: number; camera: CameraPreset; el: React.ReactNode; contact?: number; cyclorama?: boolean; overlay?: React.ReactNode; bloom?: number};

const SCENES: Scene[] = [
  {name: 'Basketball 3D', note: 'procedural seams, pebbled bump, spin from frame', dur: 75, camera: {type: 'dolly', fromDist: 3.5, toDist: 3.0, target: [0, 0.62, 0], dur: 75, ease: 'calm'}, el: <Basketball3D position={[0, 0.62, 0]} />, contact: 1.0},
  {name: 'Trophy 3D', note: 'lathe geometry, gold PBR, room reflections', dur: 75, camera: {type: 'orbit', fromDeg: -32, toDeg: 22, radius: 4.4, height: 1.55, target: [0, 0.78, 0], dur: 75, ease: 'move'}, el: <Trophy3D spin={0} />, contact: 1.2},
  {name: 'Medal 3D', note: 'navy and gold ribbon, damped swing', dur: 70, camera: {type: 'dolly', fromDist: 3.6, toDist: 3.2, target: [0, 1.05, 0], dur: 70, ease: 'calm'}, el: <Medal3D position={[0, 0.95, 0]} />, contact: 0},
  {name: 'Jersey 3D', note: 'curved fabric surface, number and colours from props', dur: 75, camera: {type: 'crane', fromY: 0.45, toY: 1.25, radius: 3.9, target: [0, 0.75, 0], dur: 75, ease: 'move'}, el: <Jersey3D position={[0, 0.18, 0]} number="7" name="E2A" />, contact: 1.4},
  {name: 'Mini court 3D', note: 'FIBA half court, hardwood, hoop', dur: 80, camera: {type: 'orbit', fromDeg: 26, toDeg: -16, radius: 4.8, height: 2.6, target: [0, 0.06, -0.08], dur: 80, ease: 'move'}, el: <MiniCourt3D scale={0.72} />, contact: 0},
  {
    name: 'Scoreboard 3D',
    note: 'emissive seven-segment digits, score tick',
    dur: 75,
    camera: {type: 'dolly', fromDist: 3.9, toDist: 3.5, target: [0, 1.0, 0], dur: 75, ease: 'calm'},
    el: <Scoreboard3D position={[0, 1.0, 0]} scale={0.62} home={78} away={74} clock="01:24" tickAt={34} source="SAMPLE DATA" />,
    contact: 0,
    overlay: <Tag color={C.gold} size={26} style={{position: 'absolute', left: 64, top: 1330}}>Sample data</Tag>,
  },
  {name: 'Phone 3D', note: 'rounded body, screen texture slot', dur: 75, camera: {type: 'dolly', fromDist: 3.4, toDist: 3.0, target: [0, 0.8, 0], dur: 75, ease: 'calm'}, el: <Phone3D position={[0, 0.8, 0]} />, contact: 0.9},
  {name: 'Logo 3D', note: 'official PNG as depth layers + light sweep', dur: 80, camera: {type: 'static', pos: [0, 1.0, 3.9], target: [0, 0.95, 0]}, el: <Logo3D position={[0, 0.95, 0]} height={0.9} />, contact: 0.9, bloom: 0.08},
  {
    name: 'Extruded text 3D',
    note: 'local OFL Barlow Condensed via TTFLoader',
    dur: 80,
    camera: {type: 'crane', fromY: 0.35, toY: 0.95, radius: 3.8, target: [0, 0.62, 0], dur: 80, ease: 'move'},
    el: (
      <>
        <ExtrudedText3D text="MORE THAN" position={[0, 0.68, 0]} size={0.15} depth={0.07} />
        <ExtrudedText3D text="A GAME" position={[0, 0.45, 0]} size={0.15} depth={0.07} inAt={8} color={C.gold} sideColor={C.goldDeep} />
      </>
    ),
    contact: 1.1,
    bloom: 0.08,
  },
  {
    name: 'Globe + travel arc',
    note: 'Sydney to Barcelona, great-circle arc',
    dur: 100,
    camera: {type: 'dolly', fromDist: 4.6, toDist: 4.1, target: [0, 1.0, 0], dur: 100, ease: 'calm'},
    el: <Globe3D position={[0, 1.0, 0]} radius={0.62} arcAt={18} arcDur={66} />,
    contact: 0,
    cyclorama: false,
    overlay: <GlobeLabels />,
  },
];

function GlobeLabels() {
  const f = useCurrentFrame();
  const a = ramp(f, 6, DUR.std, 'enter');
  const b = ramp(f, 80, DUR.std, 'enter');
  const st: React.CSSProperties = {fontFamily: FONT.display, fontWeight: 700, fontSize: TYPE.h3, letterSpacing: TRACK.caps, color: C.white, textTransform: 'uppercase'};
  return (
    <div style={{position: 'absolute', left: 64, top: 300, display: 'flex', flexDirection: 'column', gap: 6}}>
      <div style={{...st, opacity: a}}>Sydney</div>
      <div style={{height: 3, width: 120, background: C.gold, opacity: a}} />
      <div style={{...st, opacity: b, color: C.gold}}>Barcelona</div>
    </div>
  );
}

const INTRO = 30;
const OUTRO = 30;
export const THREE_GALLERY_FRAMES = INTRO + SCENES.reduce((s, x) => s + x.dur, 0) + OUTRO;
export const threeSceneStart = (i: number) => INTRO + SCENES.slice(0, i).reduce((s, x) => s + x.dur, 0);

const Card: React.FC<{title: string; sub: string}> = ({title, sub}) => {
  const f = useCurrentFrame();
  const k = ramp(f, 0, DUR.slow, 'enter');
  return (
    <Field>
      <div style={{position: 'absolute', left: 64, top: 250, opacity: k}}>
        <Logo h={120} />
      </div>
      <div style={{position: 'absolute', left: 64, right: 150, top: 760, opacity: k, transform: `translateY(${(1 - k) * 24}px)`}}>
        <Tag>Motion Design System v1</Tag>
        <div style={{fontFamily: FONT.display, fontWeight: 800, fontSize: TYPE.h1, lineHeight: 0.92, color: C.white, marginTop: 18}}>{title}</div>
        <div style={{fontFamily: FONT.sub, fontWeight: 500, fontSize: 34, color: C.mist, marginTop: 22}}>{sub}</div>
      </div>
    </Field>
  );
};

export const Mds3DGallery: React.FC = () => (
  <AbsoluteFill style={{background: C.navy}}>
    <Sequence durationInFrames={INTRO}>
      <Card title="3D ASSETS" sub="Studio stage, procedural assets, eased cameras." />
    </Sequence>
    {SCENES.map((s, i) => (
      <Sequence key={s.name} from={threeSceneStart(i)} durationInFrames={s.dur} name={s.name}>
        <AbsoluteFill>
          <Stage3D camera={s.camera} contact={s.contact ?? 1.2} showCyclorama={s.cyclorama ?? true} bloom={s.bloom ?? 0.15}>
            {s.el}
          </Stage3D>
        </AbsoluteFill>
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(6,17,42,0) 76%, rgba(6,17,42,0.8) 100%)'}} />
        {s.overlay}
        <GalleryCaption name={s.name} note={s.note} />
      </Sequence>
    ))}
    <Sequence from={THREE_GALLERY_FRAMES - OUTRO} durationInFrames={OUTRO}>
      <Card title="MDS · 3D" sub="10 assets + stage + camera presets · template/src/mds/three" />
    </Sequence>
  </AbsoluteFill>
);
