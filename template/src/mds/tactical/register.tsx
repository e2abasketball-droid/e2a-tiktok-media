// MDS v1 — compositions of the 'tactical' module. Each module registers only its own compositions here.
import React from 'react';
import {Composition} from 'remotion';
import {DEMO_B_FRAMES, GALLERY_FRAMES, MdsDemoBTactical, MdsTacticalGallery, MdsTacticalTwirl2D} from './replay';
import {TWIRL} from './space';

export const TacticalCompositions: React.FC = () => (
  <>
    <Composition id="MdsTacticalGallery" component={MdsTacticalGallery} durationInFrames={GALLERY_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="MdsTacticalTwirl2D" component={MdsTacticalTwirl2D} durationInFrames={Math.ceil(TWIRL.branches.A.duration * 30)} fps={30} width={1080} height={1920} defaultProps={{branch: 'A' as const, speed: 1}} />
    <Composition id="MdsDemoBTactical" component={MdsDemoBTactical} durationInFrames={DEMO_B_FRAMES} fps={30} width={1080} height={1920} defaultProps={{beforeSrc: 'twirl/mds/twirl_v2_before_9.9-20.9.mp4', showBefore: true}} />
  </>
);
