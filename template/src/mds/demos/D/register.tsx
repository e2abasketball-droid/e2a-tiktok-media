// MDS DEMO D — compositions (E2A x OSE Barcelona documentary motion test on the V004 master).
import React from 'react';
import {Composition} from 'remotion';
import {DEMO_D_FRAMES, MdsDemoDOse} from './OseD';

export const DemoDCompositions: React.FC = () => (
  <Composition id="MdsDemoDOse" component={MdsDemoDOse} durationInFrames={DEMO_D_FRAMES} fps={30} width={1080} height={1920} />
);
