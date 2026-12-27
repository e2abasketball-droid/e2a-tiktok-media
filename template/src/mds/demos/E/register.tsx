// MDS DEMO E — compositions: the same commercial piece in three skins (E2A + two FICTIONAL clubs).
import React from 'react';
import {Composition} from 'remotion';
import {DemoE, DEMO_E_FRAMES} from './DemoE';
import {SKIN_E2A, SKIN_HARBOUR, SKIN_REDGUM} from './skins';

export const DemoECompositions: React.FC = () => (
  <>
    <Composition id="MdsDemoEClub" component={DemoE} durationInFrames={DEMO_E_FRAMES} fps={30} width={1080} height={1920} defaultProps={{skin: SKIN_E2A, audio: true}} />
    <Composition id="MdsDemoEClubHarbour" component={DemoE} durationInFrames={DEMO_E_FRAMES} fps={30} width={1080} height={1920} defaultProps={{skin: SKIN_HARBOUR, audio: true}} />
    <Composition id="MdsDemoEClubRedgum" component={DemoE} durationInFrames={DEMO_E_FRAMES} fps={30} width={1080} height={1920} defaultProps={{skin: SKIN_REDGUM, audio: true}} />
  </>
);
