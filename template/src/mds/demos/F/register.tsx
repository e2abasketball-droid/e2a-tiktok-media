// MDS DEMO F — E2A Learn clarity demo (BEFORE then AFTER, sequential, 16:9).
import React from 'react';
import {Composition} from 'remotion';
import {DemoF, DEMO_F_FRAMES} from './DemoF';

export const DemoFCompositions: React.FC = () => (
  <Composition id="MdsDemoFLearn" component={DemoF} durationInFrames={DEMO_F_FRAMES} fps={30} width={1920} height={1080} />
);
