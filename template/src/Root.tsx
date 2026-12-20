import React from 'react';
import {Composition} from 'remotion';
import {Tactical3DRR, tactical3dDuration as rrDuration} from './t3d/rimrule/Tactical3DRR';
import type {Episode3 as RREpisode} from './t3d/rimrule/Tactical3DRR';
import {Tactical3DNF, tactical3dDuration as nfDuration} from './t3d/newfouls/Tactical3DNF';
import type {Episode3 as NFEpisode} from './t3d/newfouls/Tactical3DNF';
import {ComedyLab} from './comedy/Lab';
import {ComedyShort, comedyDuration} from './comedy/ComedyShort';
import {ComedyEP002, ep002Duration} from './comedy/ComedyEP002';
import {EuropeanWay, ewDuration} from './documentary/EuropeanWay';
import {EuropeanWayV02, ewV02Duration} from './documentary/EuropeanWayV02';
import {EuropeanWayEP02, ewEP02Duration} from './documentary/EuropeanWayEP02';
import ep02Words from '../documentary/european-way/ep02/words.json';
import ewWords from '../documentary/european-way/ew.words.json';
import {ContentServicesCTAOverlay} from './cta/E2A_ContentServicesCTA';
import type {ContentServicesCTAProps} from './cta/E2A_ContentServicesCTA';
import {Shell, Word} from './Daily';
import {Main} from './Main';
import {PLANS, DUR} from './plans';
import {Pro, proDuration} from './pro/Pro';
import type {Episode} from './pro/types';
import pilot from '../episodes/pilot.json';
import {Probe} from './t3d/Probe';
import {AnimLab, animLabFrames} from './t3d/AnimLab';
import {ChoreoLab} from './t3d/ChoreoLab';
import euroA from '../tactical/plays/euro-a.json';
import {Tactical3D, tactical3dDuration} from './t3d/Tactical3D';
import {E2ALearn} from './learn/E2ALearn';
import {E2ALearnDesign, E2ALearnVertical} from './learn/design/E2ALearnDesign';
import {staggerEpisode, staggerEpisodeV2} from './t3d/episode';
import {Tactical, tacticalDuration} from './tactical/Tactical';
import type {TacticalEpisode} from './tactical/edit';
import elevatorEdit from '../tactical/episodes/elevator-screen.json';
import elevatorWords from '../tactical/episodes/elevator-screen.words.json';
import playA from '../tactical/plays/elevator-a-chase.json';
import playB from '../tactical/plays/elevator-b-switch.json';
// E2A Defensive Masterclass Part 1: one master composition (scenes Hook, Tip01-05, Closing; tactical/episodes/_gen-dm1.py)
import dm1Props from '../tactical/episodes/dm1/props.json';
import dm1V2Props from '../tactical/episodes/dm1/props-v2.json';

const elevator = {...elevatorEdit, words: elevatorWords, plays: {A: playA, B: playB}} as unknown as TacticalEpisode;

export const FPS = 30;

type DailyProps = {n: number; words: Word[]};

const Daily: React.FC<DailyProps> = ({n, words}) => {
  const plan = PLANS[n](words);
  return <Shell plan={plan} words={words} n={n} total={DUR(words)} />;
};

export const Root: React.FC = () => (
  <>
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
    {/* 2026-12-04 (EuroLeague vs NBA rim rule): LOCAL copy of Tactical3D with the basket effects (opt-in composition) */}
    <Composition
      id="Tactical3DRimRule"
      component={Tactical3DRR}
      durationInFrames={30 * 34}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{episode: staggerEpisodeV2 as unknown as RREpisode}}
      calculateMetadata={({props}) => {
        const fps = props.episode.fps ?? 30;
        return {fps, durationInFrames: Math.ceil(rrDuration(props.episode) * fps)};
      }}
    />
    {/* 2026-12-05 (EuroLeague new fouls): LOCAL copy with the foul-analysis effects (opt-in composition) */}
    <Composition
      id="Tactical3DNewFouls"
      component={Tactical3DNF}
      durationInFrames={30 * 38}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{episode: staggerEpisodeV2 as unknown as NFEpisode}}
      calculateMetadata={({props}) => {
        const fps = props.episode.fps ?? 30;
        return {fps, durationInFrames: Math.ceil(nfDuration(props.episode) * fps)};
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
    {/* 2026-12-20 E2A LEARN DESIGN LAB (V004 workstream 06, test-only, opt-in): E2ALearn + props.design proposals
        (docs/e2a-learn/design/PROPOSALS.md). Empty design = identical to E2ALearn. Vertical = native 9:16 adaptation. */}
    <Composition
      id="E2ALearnDesign"
      component={E2ALearnDesign}
      durationInFrames={30 * 10}
      fps={30}
      width={1920}
      height={1080}
      defaultProps={{episode: staggerEpisodeV2 as unknown as Record<string, unknown>, learn: [], design: {}}}
      calculateMetadata={({props}) => {
        // eslint-disable-next-line @typescript-eslint/no-explicit-any
        const ep = props.episode as any;
        return {fps: ep.fps ?? 30, durationInFrames: Math.ceil(tactical3dDuration(ep) * (ep.fps ?? 30))};
      }}
    />
    <Composition
      id="E2ALearnVertical"
      component={E2ALearnVertical}
      durationInFrames={30 * 10}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{episode: staggerEpisodeV2 as unknown as Record<string, unknown>, learn: [], design: {}}}
      calculateMetadata={({props}) => {
        // eslint-disable-next-line @typescript-eslint/no-explicit-any
        const ep = props.episode as any;
        return {fps: ep.fps ?? 30, durationInFrames: Math.ceil(tactical3dDuration(ep) * (ep.fps ?? 30))};
      }}
    />
    <Composition
      id="DefensiveMasterclassPart1"
      component={Tactical3D}
      durationInFrames={2364}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={dm1Props as never}
      calculateMetadata={({props}) => {
        const fps = props.episode.fps ?? 30;
        return {fps, durationInFrames: Math.ceil(tactical3dDuration(props.episode) * fps)};
      }}
    />
    {/* V2 (2026-12-02): realism pass (episode.athleteFix opt-ins, V2 plays) + new score; V1 above stays untouched */}
    <Composition
      id="DefensiveMasterclassPart1V2"
      component={Tactical3D}
      durationInFrames={2364}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={dm1V2Props as never}
      calculateMetadata={({props}) => {
        const fps = props.episode.fps ?? 30;
        return {fps, durationInFrames: Math.ceil(tactical3dDuration(props.episode) * fps)};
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
    {/* E2A YouTube Comedy (separate series): character lab + episodes */}
    <Composition id="ComedyEP001" component={ComedyShort} durationInFrames={comedyDuration()} fps={30} width={1080} height={1920} defaultProps={{}} />
    <Composition id="ComedyEP002" component={ComedyEP002} durationInFrames={ep002Duration()} fps={30} width={1080} height={1920} defaultProps={{hook: 'A' as const, clean: false}} />
    <Composition id="ComedyLab" component={ComedyLab} durationInFrames={32} fps={30} width={1080} height={1920} defaultProps={{mode: 'turn' as const, who: 'AND1' as 'AND1' | 'ACE' | 'BUCKETS' | 'DEF1' | 'DEF2'}} />
    {/* Reusable B2B CTA as a transparent overlay (config/content-services-cta.json, tools/apply_content_cta.py) */}
    <Composition
      id="ContentServicesCTAOverlay"
      component={ContentServicesCTAOverlay as unknown as React.FC<Record<string, unknown>>}
      durationInFrames={90}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{from: 0, duration: 3} as ContentServicesCTAProps as Record<string, unknown>}
      calculateMetadata={({props}) => {
        const p = props as ContentServicesCTAProps & {totalSeconds?: number};
        return {durationInFrames: Math.max(1, Math.round((p.totalSeconds ?? (p.from ?? 0) + (p.duration ?? 3)) * FPS))};
      }}
    />
    {/* 2026-12-07: E2A THE EUROPEAN WAY documentary format (typography + map + original 3D), opt-in composition */}
    <Composition
      id="EuropeanWay"
      component={EuropeanWay}
      durationInFrames={30 * 58}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{words: ewWords, audio: 'european-way/nathaniel-ew-take-raw.mp3', clip3d: 'european-way/ew3d.mp4', clip3dAt: 37.6, tail: 0.5}}
      calculateMetadata={({props}) => ({durationInFrames: Math.ceil(ewDuration(props) * 30)})}
    />
    <Composition
      id="EuropeanWayV02"
      component={EuropeanWayV02}
      durationInFrames={30 * 58}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{words: ewWords, audio: 'european-way/nathaniel-ew-take-raw.mp3', clip3d: 'european-way-v2/ew3d-v02.mp4', clip3dAt: 37.6, tail: 0.5, hook: 'B' as const}}
      calculateMetadata={({props}) => ({durationInFrames: Math.ceil((props.previewHookOnly ? 3.2 : ewV02Duration(props)) * 30)})}
    />
    <Composition
      id="EuropeanWayEP02"
      component={EuropeanWayEP02}
      durationInFrames={30 * 50}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{words: ep02Words, tail: 0.9, hook: 'A' as const}}
      calculateMetadata={({props}) => ({durationInFrames: Math.ceil(ewEP02Duration(props) * 30)})}
    />
  </>
);
