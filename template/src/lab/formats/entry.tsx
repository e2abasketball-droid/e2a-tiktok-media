// Own Remotion entry for the Lab formats (Root.tsx untouched):
//   npx remotion render src/lab/formats/entry.tsx FormatReel out.mp4 --props=props.json ...   (props: tools/lab/formats/build_format.py)
import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {FormatReel, formatReelFrames} from './FormatReel';
import type {FormatReelProps} from './FormatReel';

const EMPTY = {format: 'iq', id: 'empty', fps: 30, duration: 1, view: {ymax: 10}, plays: {}, plates: [], overlays: [], titles: [], captions: [],
  cards: [], countdown: [], fx: [], lowerThirds: [], compare: null};

export const FormatsCompositions: React.FC = () => (
  <Composition id="FormatReel" component={FormatReel as unknown as React.FC<Record<string, unknown>>} durationInFrames={30} fps={30} width={1080} height={1920}
    defaultProps={EMPTY as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: formatReelFrames(props as unknown as FormatReelProps)})} />
);
registerRoot(FormatsCompositions);
