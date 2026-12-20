// E2A Lab P10 Brand Engine v2: LabBrandShowcase = brand intro -> LabBrand3D play (+ scoreboard bug + lower third) -> outro.
// Props = the LabBrand3D props (tools/lab/gen_brand3d_props.py output, unchanged API) + optional v2 extras.
import React from 'react';
import {AbsoluteFill, Sequence} from 'remotion';
import {LabBrand3D} from '../whitelabel3d';
import type {LabBrand3DProps} from '../whitelabel3d';
import {BrandIntro} from './BrandIntro';
import {BrandOutro} from './BrandOutro';
import {BrandScoreboard} from './BrandScoreboard';
import type {ScoreState} from './BrandScoreboard';
import {BrandLowerThird} from './BrandLowerThird';

export type LabBrandShowcaseProps = LabBrand3DProps & {
  introFrames?: number; outroFrames?: number; eyebrow?: string; points?: string[];
  score?: ScoreState | null;                         // null = no scoreboard bug
  lower?: {title: string; sub?: string; from?: number; to?: number} | null;  // seconds within the play segment
};

export const INTRO_F = 75;
export const OUTRO_F = 90;
export const playFrames = (p: LabBrand3DProps) => Math.ceil((p.episode.words[p.episode.words.length - 1].end + (p.episode.tail ?? 0)) * 30);
export const showcaseFrames = (p: LabBrandShowcaseProps) => (p.introFrames ?? INTRO_F) + playFrames(p) + (p.outroFrames ?? OUTRO_F);

export const LabBrandShowcase: React.FC<LabBrandShowcaseProps> = (p) => {
  const iF = p.introFrames ?? INTRO_F; const oF = p.outroFrames ?? OUTRO_F; const pF = playFrames(p);
  const lower = p.lower === undefined ? {title: p.title, sub: p.kicker, from: 0.9, to: 5.2} : p.lower;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Sequence durationInFrames={iF} name="BrandIntro">
        <BrandIntro brand={p.brand} crest={p.crest} eyebrow={p.eyebrow} />
      </Sequence>
      <Sequence from={iF} durationInFrames={pF} name="LabBrand3D play">
        {/* title/kicker go to the lower third, so the v1 title block is left empty */}
        <LabBrand3D episode={p.episode} brand={p.brand} crest={p.crest} title="" kicker="" />
        {p.score !== null && (
          <Sequence from={18} layout="none" name="Scoreboard">
            <BrandScoreboard brand={p.brand} crest={p.crest} score={p.score ?? undefined} />
          </Sequence>
        )}
        {lower && (
          <Sequence from={Math.round((lower.from ?? 0.9) * 30)} durationInFrames={Math.round(((lower.to ?? 5.2) - (lower.from ?? 0.9)) * 30)} layout="none" name="LowerThird">
            <BrandLowerThird brand={p.brand} crest={p.crest} title={lower.title} sub={lower.sub} />
          </Sequence>
        )}
      </Sequence>
      <Sequence from={iF + pF} durationInFrames={oF} name="BrandOutro">
        <BrandOutro brand={p.brand} crest={p.crest} points={p.points} />
      </Sequence>
    </AbsoluteFill>
  );
};

export const SHOWCASE_EMPTY = {episode: {id: 'empty', title: '', fps: 30, voice: 'bhbs/silence.wav', tail: 0, words: [{text: '', start: 0, end: 1}], shots: [], plays: {}},
  crest: 'lab/brands/DEMO_CLUB_01_crest.png', title: '', kicker: ''};
