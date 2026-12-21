// E2A Innovation Lab S2 / studio5: own Remotion entry for the white-label FormatReel (Root.tsx untouched).
//   npx remotion render src/lab/studio5/entry.tsx ClubFormatReel out.mp4 --props=<whitelabel_format.py props.json> ...
import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {ClubFormatReel, clubFormatReelFrames} from './ClubFormatReel';
import type {ClubFormatReelProps} from './ClubFormatReel';

type AnyFC = React.FC<Record<string, unknown>>;
const EMPTY = {format: 'iq', id: 'empty', fps: 30, duration: 1, view: {ymax: 10}, plays: {}, plates: [], overlays: [], titles: [], captions: [],
  cards: [], countdown: [], fx: [], lowerThirds: [], compare: null};

export const Studio5Compositions: React.FC = () => (
  <Composition id="ClubFormatReel" component={ClubFormatReel as unknown as AnyFC} durationInFrames={30} fps={30} width={1080} height={1920}
    defaultProps={EMPTY as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: clubFormatReelFrames(props as unknown as ClubFormatReelProps)})} />
);
registerRoot(Studio5Compositions);
