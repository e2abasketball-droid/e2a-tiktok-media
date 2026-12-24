// E2A Lab P10: compositions of Brand Engine v2, as one fragment the integrator can mount in Root.tsx if wanted.
import React from 'react';
import {Composition} from 'remotion';
import type {BrandConfig} from '../brandkit';
import {DEMO_NORTHCOURT} from '../brandkit';
import {LabBrandShowcase, SHOWCASE_EMPTY, showcaseFrames} from './LabBrandShowcase';
import type {LabBrandShowcaseProps} from './LabBrandShowcase';
import {BrandIntro} from './BrandIntro';
import {BrandOutro} from './BrandOutro';

type AnyFC = React.FC<Record<string, unknown>>;
const card = {brand: DEMO_NORTHCOURT as BrandConfig, crest: 'lab/brands/DEMO_CLUB_01_crest.png'} as unknown as Record<string, unknown>;

export const LabBrandShowcaseCompositions: React.FC = () => (
  <>
    <Composition id="LabBrandShowcase" component={LabBrandShowcase as unknown as AnyFC} durationInFrames={75 + 30 + 90} fps={30} width={1080} height={1920}
      defaultProps={{...SHOWCASE_EMPTY, brand: DEMO_NORTHCOURT} as unknown as Record<string, unknown>}
      calculateMetadata={({props}) => ({durationInFrames: showcaseFrames(props as unknown as LabBrandShowcaseProps)})} />
    <Composition id="LabBrandIntro" component={BrandIntro as unknown as AnyFC} durationInFrames={75} fps={30} width={1080} height={1920} defaultProps={card} />
    <Composition id="LabBrandOutro" component={BrandOutro as unknown as AnyFC} durationInFrames={90} fps={30} width={1080} height={1920} defaultProps={card} />
  </>
);
