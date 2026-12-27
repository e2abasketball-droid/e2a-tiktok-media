// MDS DEMO C — compositions (Weekly Report motion test on the existing EP001 V004 voice).
import React from 'react';
import {Composition} from 'remotion';
import {DEMO_C_FRAMES, MdsDemoCWeekly} from './WeeklyC';

export const DemoCCompositions: React.FC = () => (
  <Composition id="MdsDemoCWeekly" component={MdsDemoCWeekly} durationInFrames={DEMO_C_FRAMES} fps={30} width={1080} height={1920} />
);
