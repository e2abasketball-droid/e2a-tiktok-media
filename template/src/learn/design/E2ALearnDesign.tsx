// E2A Learn DESIGN LAB wrapper compositions (V004 workstream 06). OPT-IN, test-only: E2ALearn.tsx and Tactical3D are
// imported unchanged; with `design` empty this renders exactly what E2ALearn renders. Each key of `design` switches on one
// proposal (see docs/e2a-learn/design/PROPOSALS.md). Props: {episode, learn, design}.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {LearnLayer} from '../E2ALearn';
import type {LearnItem} from '../E2ALearn';
import {Tactical3D} from '../../t3d/Tactical3D';
import {useLearnClock} from './clock';
import type {EpisodeLike} from './clock';
import {PhoneCaption} from './PhoneCaption';
import type {PhoneCaptionOpts} from './PhoneCaption';
import {FocusSpotlight} from './FocusSpotlight';
import type {SpotlightOpts} from './FocusSpotlight';
import {FreezeChrome, activeFreeze, freezeFilter} from './FreezeTreatment';
import type {FreezeOpts} from './FreezeTreatment';
import {ABCompare} from './ABCompare';
import type {ABItem} from './ABCompare';
import {ChapterRail} from './ChapterRail';
import type {RailOpts} from './ChapterRail';
import {KeyCard} from './KeyCard';
import type {KeyCardOpts} from './KeyCard';
import {LiveGap} from './LiveGap';
import type {GapItem} from './LiveGap';
import {PlaybackBug} from './PlaybackBug';
import {CutWipe} from './CutWipe';
import type {CutOpts} from './CutWipe';
import {adaptTo916, applyEnv, applyKits, splitShots} from './transforms';
import type {Adapt916, Env, SplitSpec} from './transforms';
import {VerticalChapterCard, VerticalTitle} from './Vertical';
import {C} from './tokens';

export type DesignConfig = {
  /** P01 */ caption?: boolean | PhoneCaptionOpts;
  /** P02 */ spotlight?: boolean | SpotlightOpts;
  /** P03 */ freeze?: boolean | FreezeOpts;
  /** P04 (chrome) + split transform */ ab?: ABItem[]; split?: SplitSpec[];
  /** P05 */ chapterRail?: boolean | RailOpts;
  /** P06 */ keyCard?: boolean | KeyCardOpts;
  /** P07 */ liveGap?: GapItem[];
  /** P08 */ playback?: boolean;
  /** P09 */ cutWipe?: boolean | CutOpts;
  /** P10 */ kit?: string;
  /** P11 */ env?: Env;
  /** P12 (vertical composition only) */ adapt916?: Adapt916;
  /** Learn item types to hide (e.g. ['badge'] while an A/B plate owns the top of the frame) */ hide?: string[];
  /** debug: only render the 3D + design layers, no Learn layer */ noLearn?: boolean;
};
export type DesignProps = {episode: Record<string, unknown>; learn: LearnItem[]; design?: DesignConfig};

/* eslint-disable @typescript-eslint/no-explicit-any */
const on = <X,>(v: boolean | X | undefined): X | undefined => (v === undefined || v === false ? undefined : v === true ? ({} as X) : v);

export const useDesignedEpisode = (episode: Record<string, unknown>, d: DesignConfig, vertical: boolean) =>
  React.useMemo(() => {
    let ep = episode as unknown as EpisodeLike;
    ep = splitShots(ep, vertical ? [] : d.split);
    ep = applyKits(ep, d.kit);
    ep = applyEnv(ep, d.env);
    if (vertical) ep = adaptTo916(ep, d.adapt916 ?? {});
    return ep;
  }, [episode, d, vertical]);

/** 3D layer with the optional freeze filter (needs the clock, so it is its own component) */
const Picture: React.FC<{ep: EpisodeLike; freeze?: FreezeOpts; learn: LearnItem[]}> = ({ep, freeze, learn}) => {
  const ck = useLearnClock(ep);
  const f = freeze ? activeFreeze(ck, freeze, learn as never, ck.t) : null;
  return (
    <>
      <AbsoluteFill style={{filter: freezeFilter(f, freeze) || undefined}}>
        <Tactical3D episode={ep as any} />
      </AbsoluteFill>
      {freeze && <FreezeChrome f={f} opts={freeze} />}
    </>
  );
};

export const E2ALearnDesign: React.FC<DesignProps> = ({episode, learn, design = {}}) => {
  const ep = useDesignedEpisode(episode, design, false);
  const hide = new Set<string>(design.hide ?? []);
  if (on(design.caption)) hide.add('caption');
  if (on(design.chapterRail)) { hide.add('tag'); hide.add('progress'); }
  if (on(design.keyCard)) hide.add('point');
  const items = learn.filter((s) => !hide.has(s.type));
  return (
    <AbsoluteFill style={{background: C.navy}}>
      <Picture ep={ep} freeze={on(design.freeze)} learn={learn} />
      {on(design.spotlight) && <FocusSpotlight episode={ep} opts={on(design.spotlight)} />}
      {!design.noLearn && <LearnLayer items={items} plays={(ep as any).plays ?? {}} />}
      {on(design.chapterRail) && <ChapterRail items={learn} opts={on(design.chapterRail)} />}
      {on(design.keyCard) && <KeyCard items={learn} opts={on(design.keyCard)} />}
      {on(design.caption) && <PhoneCaption items={learn} opts={on(design.caption)} />}
      {design.liveGap && <LiveGap episode={ep} items={design.liveGap} />}
      {design.ab && <ABCompare items={design.ab} />}
      {design.playback && <PlaybackBug episode={ep} />}
      {on(design.cutWipe) && <CutWipe episode={ep} learn={learn} opts={on(design.cutWipe)} />}
    </AbsoluteFill>
  );
};

/** P12: native 9:16 version of a Learn episode (1080x1920). The 3D is re-rendered with adapted cameras (adaptTo916), the Learn
 *  layer is replaced by phone-first vertical components: title band, chapter rail, caption above the action rail, key cards as
 *  a bottom sheet, chapter cards as full-height cards. Intro/outro/summary/table/diagram (16:9 layouts) are not shown. */
export const E2ALearnVertical: React.FC<DesignProps> = ({episode, learn, design = {}}) => {
  const ep = useDesignedEpisode(episode, design, true);
  return (
    <AbsoluteFill style={{background: C.navy}}>
      <Picture ep={ep} freeze={on(design.freeze) ?? {}} learn={learn} />
      {on(design.spotlight) && <FocusSpotlight episode={ep} opts={on(design.spotlight)} />}
      <VerticalTitle episode={ep} learn={learn} />
      <ChapterRail items={learn} opts={{layout: 'v', titleSize: 34}} />
      <KeyCard items={learn} opts={{layout: 'v'}} />
      <PhoneCaption items={learn} opts={{layout: 'v'}} />
      {design.liveGap && <LiveGap episode={ep} items={design.liveGap} />}
      {design.playback !== false && <PlaybackBug episode={ep} hideFreeze />}
      <VerticalChapterCard learn={learn} />
    </AbsoluteFill>
  );
};
