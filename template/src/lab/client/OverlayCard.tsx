// E2A Lab Client Studio (Wave D): presentation card for the 2D broadcast layers of a brand (scoreboard bug and/or lower
// third) over a neutral parquet-tone backdrop, for onboarding previews and the pitch pack. Pure 2D (no three.js).
import React from 'react';
import {AbsoluteFill, Composition, Img, registerRoot, staticFile} from 'remotion';
import type {BrandConfig} from '../brandkit';
import {DEMO_NORTHCOURT} from '../brandkit';
import {BrandScoreboard} from '../brandv2/BrandScoreboard';
import {BrandLowerThird} from '../brandv2/BrandLowerThird';
import {BrandIntro} from '../brandv2/BrandIntro';
import {BrandOutro} from '../brandv2/BrandOutro';
import {brandLook} from '../brandv2/look';

export type OverlayCardProps = {brand: BrandConfig; crest: string; show?: 'scoreboard' | 'lower' | 'both'; title?: string; sub?: string};

export const OverlayCard: React.FC<OverlayCardProps> = ({brand, crest, show = 'both', title = 'Read the help', sub = 'Horns · roll and pop'}) => {
  const L = brandLook(brand, crest);
  return (
    <AbsoluteFill style={{background: 'linear-gradient(180deg, #2A2E35 0%, #6E4A2C 55%, #A8784A 100%)'}}>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: 0.16}}>
        <Img src={staticFile(crest)} style={{width: 640, height: 640}} />
      </AbsoluteFill>
      {show !== 'lower' && <BrandScoreboard brand={brand} crest={crest} running={false} top={show === 'both' ? 250 : 860} />}
      {show !== 'scoreboard' && <BrandLowerThird brand={brand} crest={crest} title={title} sub={sub} bottom={show === 'both' ? 250 : 860} />}
      {L.conceptLabel && (
        <div style={{position: 'absolute', bottom: 60, left: 0, right: 0, textAlign: 'center', fontFamily: 'Inter, Arial, sans-serif', fontSize: 26,
          color: 'rgba(255,255,255,0.75)'}}>{L.conceptLabel} · Produced by E2A Studio</div>
      )}
    </AbsoluteFill>
  );
};

type AnyFC = React.FC<Record<string, unknown>>;
const card = {brand: DEMO_NORTHCOURT, crest: 'lab/brands/DEMO_CLUB_01_crest.png'} as unknown as Record<string, unknown>;

/** own entry (Root.tsx untouched): npx remotion still src/lab/client/OverlayCard.tsx LabBrandOverlayCard out.png --props=... */
export const LabClientCompositions: React.FC = () => (
  <>
    <Composition id="LabBrandOverlayCard" component={OverlayCard as unknown as AnyFC} durationInFrames={45} fps={30} width={1080} height={1920} defaultProps={card} />
    <Composition id="LabBrandIntro" component={BrandIntro as unknown as AnyFC} durationInFrames={75} fps={30} width={1080} height={1920} defaultProps={card} />
    <Composition id="LabBrandOutro" component={BrandOutro as unknown as AnyFC} durationInFrames={90} fps={30} width={1080} height={1920} defaultProps={card} />
  </>
);
registerRoot(LabClientCompositions);
