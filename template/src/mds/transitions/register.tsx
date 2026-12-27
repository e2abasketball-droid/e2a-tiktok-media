// MDS v1 — compositions of the 'transitions' module.
//   MdsTransitionGallery (1080x1920, 30 fps): the 30 transitions in sequence between different demo scenes.
//   MdsTransition / MdsTransition16x9 ({id}): one transition in isolation (3 s).
import React from 'react';
import {AbsoluteFill, Composition, Sequence} from 'remotion';
import {TransitionSeries} from '@remotion/transitions';
import {C} from '../core/tokens';
import {GalleryCaption} from '../core/primitives';
import {DEMO_SCENES, DemoSceneId} from './demoScenes';
import {T, TRANSITION_IDS} from './index';

type Step = {id: string; from: DemoSceneId; to: DemoSceneId; props?: Record<string, unknown>};
/** Gallery script: scene pairs chosen so each transition is shown doing its narrative job. */
export const GALLERY: Step[] = [
  {id: 'tr.ball-wipe', from: 'court', to: 'real2', props: {direction: 'right'}},
  {id: 'tr.ball-match-cut', from: 'real2', to: 'logo', props: {from: {x: 0.5, y: 0.62, r: 0.1}, to: {x: 0.5, y: 0.47, r: 0.13}}},
  {id: 'tr.through-player', from: 'logo', to: 'real'},
  {id: 'tr.court-lines', from: 'real', to: 'court'},
  {id: 'tr.object-wipe', from: 'court', to: 'editorial', props: {object: 'marker'}},
  {id: 'tr.shape-morph', from: 'editorial', to: 'real2'},
  {id: 'tr.animated-mask', from: 'real2', to: 'statement'},
  {id: 'tr.speed-ramp', from: 'statement', to: 'hardwood'},
  {id: 'tr.whip-pan', from: 'hardwood', to: 'editorial'},
  {id: 'tr.type-wipe', from: 'editorial', to: 'real2', props: {text: 'COURT'}},
  {id: 'tr.real-to-3d', from: 'real2', to: 'court'},
  {id: 'tr.photo-to-video', from: 'court', to: 'real'},
  {id: 'tr.tactical-to-real', from: 'real', to: 'real2', props: {tilt: 18}},
  {id: 'tr.parallax', from: 'real2', to: 'statement'},
  {id: 'tr.layer-slide', from: 'statement', to: 'scoreboard'},
  {id: 'tr.camera-3d', from: 'scoreboard', to: 'editorial'},
  {id: 'tr.seamless-zoom', from: 'editorial', to: 'court', props: {x: 0.5, y: 0.56}},
  {id: 'tr.split-reveal', from: 'court', to: 'hardwood'},
  {id: 'tr.light-reveal', from: 'hardwood', to: 'logo', props: {x: 0.5, y: 0.45}},
  {id: 'tr.scoreboard-flip', from: 'logo', to: 'scoreboard'},
  {id: 'tr.team-color', from: 'scoreboard', to: 'court'},
  {id: 'tr.logo-reveal', from: 'court', to: 'statement'},
  {id: 'tr.silhouette', from: 'statement', to: 'hardwood'},
  {id: 'tr.map-to-place', from: 'hardwood', to: 'real2', props: {place: 'barcelona'}},
  {id: 'tr.perspective-3d', from: 'real2', to: 'map'},
  {id: 'tr.type-match-cut', from: 'map', to: 'real', props: {text: 'SPACE', y: 0.7}},
  {id: 'tr.freeze-frame', from: 'real', to: 'scoreboard'},
  {id: 'tr.light-sweep', from: 'scoreboard', to: 'logo'},
  {id: 'tr.texture-wipe', from: 'logo', to: 'hardwood'},
  {id: 'tr.loop-circle', from: 'hardwood', to: 'court', props: {x: 0.5, y: 0.56}},
];

export const SLOT = 72; // 2.4 s per transition
export const LEAD = 30; // first transition starts here
export const galleryStart = (k: number) => LEAD + SLOT * k; // k = 0-based transition index
export const GALLERY_FRAMES = galleryStart(GALLERY.length - 1) + SLOT;

const Scene: React.FC<{id: DemoSceneId}> = ({id}) => {
  const S = DEMO_SCENES[id];
  return <S />;
};

const Scrim: React.FC = () => (
  <AbsoluteFill style={{pointerEvents: 'none', zIndex: 40}}>
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 360, background: 'linear-gradient(to top, rgba(6,17,42,0.88), rgba(6,17,42,0.55) 55%, rgba(6,17,42,0))'}} />
  </AbsoluteFill>
);

export const MdsTransitionGallery: React.FC = () => {
  const durs = GALLERY.map((s) => T(s.id).defaultDur);
  const children: React.ReactNode[] = [];
  GALLERY.forEach((s, k) => {
    const sceneDur = k === 0 ? galleryStart(0) + durs[0] : 0;
    if (k === 0) children.push(<TransitionSeries.Sequence key="s0" durationInFrames={sceneDur}><Scene id={s.from} /></TransitionSeries.Sequence>);
    const def = T(s.id);
    children.push(<TransitionSeries.Transition key={`t${k}`} presentation={def.make(s.props)} timing={def.timing()} />);
    const next = k + 1 < GALLERY.length ? SLOT + durs[k + 1] : SLOT;
    children.push(<TransitionSeries.Sequence key={`s${k + 1}`} durationInFrames={next}><Scene id={s.to} /></TransitionSeries.Sequence>);
  });
  return (
    <AbsoluteFill style={{background: C.navy}}>
      <TransitionSeries>{children}</TransitionSeries>
      <Scrim />
      {GALLERY.map((s, k) => {
        const from = Math.max(0, galleryStart(k) - 18);
        const to = k + 1 < GALLERY.length ? galleryStart(k + 1) - 18 : GALLERY_FRAMES;
        const def = T(s.id);
        return (
          <Sequence key={s.id} from={from} durationInFrames={to - from} layout="none">
            <GalleryCaption index={k + 1} name={def.name} note={def.purpose} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

export const MdsTransition: React.FC<{id: string}> = ({id}) => {
  const def = T(id);
  const step = GALLERY.find((s) => s.id === id) ?? {id, from: 'court' as DemoSceneId, to: 'real' as DemoSceneId};
  const td = def.defaultDur;
  const idx = TRANSITION_IDS.indexOf(id);
  return (
    <AbsoluteFill style={{background: C.navy}}>
      <TransitionSeries>
        <TransitionSeries.Sequence durationInFrames={30 + td}>
          <Scene id={step.from} />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={def.make(step.props)} timing={def.timing()} />
        <TransitionSeries.Sequence durationInFrames={60}>
          <Scene id={step.to} />
        </TransitionSeries.Sequence>
      </TransitionSeries>
      <Scrim />
      <GalleryCaption index={idx >= 0 ? idx + 1 : undefined} name={def.name} note={def.purpose} />
    </AbsoluteFill>
  );
};

export const TransitionsCompositions: React.FC = () => (
  <>
    <Composition id="MdsTransitionGallery" component={MdsTransitionGallery} durationInFrames={GALLERY_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="MdsTransition" component={MdsTransition} durationInFrames={90} fps={30} width={1080} height={1920} defaultProps={{id: 'tr.ball-wipe'}} />
    <Composition id="MdsTransition16x9" component={MdsTransition} durationInFrames={90} fps={30} width={1920} height={1080} defaultProps={{id: 'tr.ball-wipe'}} />
  </>
);
