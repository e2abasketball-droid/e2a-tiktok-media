import React from 'react';
import {Composition} from 'remotion';
import {Shell, Word} from './Daily';
import {Main} from './Main';
import {PLANS, DUR} from './plans';
import {Pro, proDuration} from './pro/Pro';
import type {Episode} from './pro/types';
import pilot from '../episodes/pilot.json';
import {Probe} from './t3d/Probe';
import {E2ACinematic, cinematicDuration} from './cinematic/E2ACinematic';
import type {Cinematic} from './cinematic/E2ACinematic';
import {AnimLab, animLabFrames} from './t3d/AnimLab';
import {ChoreoLab} from './t3d/ChoreoLab';
import euroA from '../tactical/plays/euro-a.json';
import {Tactical3D, tactical3dDuration} from './t3d/Tactical3D';
import {E2ALearn} from './learn/E2ALearn';
import {Weekly} from './weekly/Weekly';
import type {WeeklyProps} from './weekly/Weekly';
import {WeeklyCover} from './weekly/Cover';
import {WeeklyV2} from './weekly/v2/WeeklyV2';
import type {WeeklyV2Props} from './weekly/v2/WeeklyV2';
import weeklyEp001V2 from '../weekly/episodes/ep001_v2/props.json';
import {WeeklyV3} from './weekly/v3/WeeklyV3';
import type {WeeklyV3Props} from './weekly/v3/WeeklyV3';
import weeklyEp001V3 from '../weekly/episodes/ep001_v3/props.json';
import {WeeklyV4} from './weekly/v4/WeeklyV4';
import type {WeeklyV4Props} from './weekly/v4/WeeklyV4';
import weeklyEp001V4 from '../weekly/episodes/ep001_v4/props.json';
import type {CoverProps} from './weekly/Cover';
import weeklyEp001 from '../weekly/episodes/ep001/props.json';
import {staggerEpisode, staggerEpisodeV2} from './t3d/episode';
import {Tactical, tacticalDuration} from './tactical/Tactical';
import type {TacticalEpisode} from './tactical/edit';
import elevatorEdit from '../tactical/episodes/elevator-screen.json';
import elevatorWords from '../tactical/episodes/elevator-screen.words.json';
import playA from '../tactical/plays/elevator-a-chase.json';
import playB from '../tactical/plays/elevator-b-switch.json';

const elevator = {...elevatorEdit, words: elevatorWords, plays: {A: playA, B: playB}} as unknown as TacticalEpisode;

export const FPS = 30;

type DailyProps = {n: number; words: Word[]};

const Daily: React.FC<DailyProps> = ({n, words}) => {
  const plan = PLANS[n](words);
  return <Shell plan={plan} words={words} n={n} total={DUR(words)} />;
};

export const Root: React.FC = () => (
  <>
    {/* E2A Weekly (news series, 21 Dec 2026): props from tools/weekly/build_episode.py; render with --props=weekly/episodes/<ep>/props.json */}
    <Composition
      id="E2AWeekly"
      component={Weekly}
      durationInFrames={300}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={weeklyEp001 as unknown as WeeklyProps}
      calculateMetadata={({props}) => ({fps: props.fps ?? 30, durationInFrames: Math.round(props.durationSec * (props.fps ?? 30))})}
    />
    {/* E2A Weekly V2 (EP001 V002 redesign, 22 Dec 2026): photo-first, no numbering; --props=weekly/episodes/<ep>_v2/props.json */}
    <Composition
      id="E2AWeeklyV2"
      component={WeeklyV2}
      durationInFrames={300}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={weeklyEp001V2 as unknown as WeeklyV2Props}
      calculateMetadata={({props}) => ({fps: props.fps ?? 30, durationInFrames: Math.round(props.durationSec * (props.fps ?? 30))})}
    />
    {/* E2A Weekly V3 (EP001 V003 premium editorial redesign, 22 Dec 2026): scenes + variants; --props=weekly/episodes/<ep>_v3/props.json */}
    <Composition
      id="E2AWeeklyV3"
      component={WeeklyV3}
      durationInFrames={300}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={weeklyEp001V3 as unknown as WeeklyV3Props}
      calculateMetadata={({props}) => ({fps: props.fps ?? 30, durationInFrames: Math.round(props.durationSec * (props.fps ?? 30))})}
    />
    <Composition
      id="E2AWeeklyV4"
      component={WeeklyV4}
      durationInFrames={300}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={weeklyEp001V4 as unknown as WeeklyV4Props}
      calculateMetadata={({props}) => ({fps: props.fps ?? 30, durationInFrames: Math.round(props.durationSec * (props.fps ?? 30))})}
    />
    <Composition id="E2AWeeklyCover" component={WeeklyCover} durationInFrames={1} fps={30} width={1080} height={1920}
      defaultProps={{base: 'weekly/ep001/', img: 'img/mil_fiserv1.jpg', big: '$15M', big2: 'FINE', kicker: 'THIS WEEK IN BASKETBALL', accent: '#C9A24D', ep: '001', period: 'DEC 14–20, 2026'} as CoverProps} />
    {/* E2A Premium Sports Motion Graphics Library v1 (2026-12-13, Elevator V2): render with --props=<cinematic>.json */}
    <Composition
      id="E2ACinematic"
      component={E2ACinematic}
      durationInFrames={300}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{fps: 30, duration: 10, segs: []} as Cinematic}
      calculateMetadata={({props}) => ({fps: props.fps ?? 30, durationInFrames: cinematicDuration(props)})}
    />
    {/* legacy v1 template (40-58 s videos): kept so older instructions still render */}
    <Composition id="Main" component={Main} durationInFrames={1660} fps={FPS} width={1080} height={1920} />
    <Composition
      id="Daily"
      component={Daily}
      durationInFrames={1500}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{n: 2, words: [] as Word[]}}
      calculateMetadata={({props}) => ({durationInFrames: props.words.length ? DUR(props.words) : 1500})}
    />
    {/* Pro editing system: render with --props=episodes/<id>.json wrapped as {"episode": ...} */}
    <Composition
      id="Pro"
      component={Pro}
      durationInFrames={750}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{episode: pilot as unknown as Episode}}
      calculateMetadata={({props}) => {
        const fps = props.episode.fps ?? FPS;
        return {fps, durationInFrames: proDuration(props.episode, fps)};
      }}
    />
    {/* Tactical engine (2.5D court, data-driven plays): render with --props={"episode": ...} from scripts/tactical-props.mjs */}
    <Composition
      id="Tactical"
      component={Tactical}
      durationInFrames={60 * 76}
      fps={60}
      width={1080}
      height={1920}
      defaultProps={{episode: elevator}}
      calculateMetadata={({props}) => {
        const fps = props.episode.fps ?? 60;
        return {fps, durationInFrames: Math.ceil(tacticalDuration(props.episode) * fps)};
      }}
    />
    {/* 3D tactical engine (real 3D: Three.js athletes, court, cameras) — Episode 02 Stagger Screen */}
    <Composition
      id="Tactical3D"
      component={Tactical3D}
      durationInFrames={30 * 34}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{episode: staggerEpisode}}
      calculateMetadata={({props}) => {
        const fps = props.episode.fps ?? 30;
        return {fps, durationInFrames: Math.ceil(tactical3dDuration(props.episode) * fps)};
      }}
    />
    <Composition
      id="Tactical3DV2"
      component={Tactical3D}
      durationInFrames={30 * 34}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{episode: staggerEpisodeV2}}
      calculateMetadata={({props}) => {
        const fps = props.episode.fps ?? 30;
        return {fps, durationInFrames: Math.ceil(tactical3dDuration(props.episode) * fps)};
      }}
    />
    {/* 2026-12-03 (FBCV pilot): the same engine in 16:9 for long-form educational videos (opt-in composition) */}
    <Composition
      id="Tactical3DLandscape"
      component={Tactical3D}
      durationInFrames={30 * 34}
      fps={30}
      width={1920}
      height={1080}
      defaultProps={{episode: staggerEpisodeV2}}
      calculateMetadata={({props}) => {
        const fps = props.episode.fps ?? 30;
        return {fps, durationInFrames: Math.ceil(tactical3dDuration(props.episode) * fps)};
      }}
    />
    {/* 2026-12-08 E2A LEARN (premium 16:9 library, pilot E2AL-001): Tactical3D + the reusable Learn graphic layer. Additive. */}
    <Composition
      id="E2ALearn"
      component={E2ALearn}
      durationInFrames={30 * 10}
      fps={30}
      width={1920}
      height={1080}
      defaultProps={{episode: staggerEpisodeV2 as unknown as Record<string, unknown>, learn: []}}
      calculateMetadata={({props}) => {
        // eslint-disable-next-line @typescript-eslint/no-explicit-any
        const ep = props.episode as any;
        return {fps: ep.fps ?? 30, durationInFrames: Math.ceil(tactical3dDuration(ep) * (ep.fps ?? 30))};
      }}
    />
    <Composition
      id="ChoreoLab"
      component={ChoreoLab}
      durationInFrames={300}
      fps={30}
      width={1080}
      height={1080}
      defaultProps={{play: euroA as never, view: 'side', t0: 1.0, t1: 3.4, rate: 0.5}}
      calculateMetadata={({props}) => ({durationInFrames: Math.ceil(((props.t1 - props.t0) / props.rate) * 30) + 1})}
    />
    <Composition id="ChoreoLabV" component={ChoreoLab} durationInFrames={30} fps={30} width={1080} height={1920} defaultProps={{play: euroA as never, view: 'side', t0: 1.0, t1: 3.4, rate: 0.5}} />
    <Composition id="AnimLab" component={AnimLab} durationInFrames={30} fps={30} width={1080} height={1920} defaultProps={{play: euroA as never, t0: 0, t1: 1, rate: 1, cams: []}}
      calculateMetadata={({props}) => ({durationInFrames: animLabFrames(props)})} />
    <Composition id="AnimLabSq" component={AnimLab} durationInFrames={30} fps={30} width={1080} height={1080} defaultProps={{play: euroA as never, t0: 0, t1: 1, rate: 1, cams: []}}
      calculateMetadata={({props}) => ({durationInFrames: animLabFrames(props)})} />
    <Composition id="Probe3D" component={Probe} durationInFrames={300} fps={60} width={1080} height={1920} defaultProps={{cam: 'broadcast'}} />
  </>
);
