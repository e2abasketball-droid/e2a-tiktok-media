// MDS DEMO A — composition registration (wired from demos/register.tsx).
import React from 'react';
import {Composition} from 'remotion';
import {DEMO_A_FRAMES, MdsDemoAShowreel} from './Showreel';

export const DemoACompositions: React.FC = () => (
  <Composition id="MdsDemoAShowreel" component={MdsDemoAShowreel} durationInFrames={DEMO_A_FRAMES} fps={30} width={1080} height={1920} defaultProps={{audio: true}} />
);
