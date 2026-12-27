// MDS v1 — compositions of the 'subs' module. Each module registers only its own compositions here.
import React from 'react';
import {Composition} from 'remotion';
import {SubtitleStylesGallery, SubtitleConflictDemo, SubtitleLearn16x9, SUBS_STYLES_FRAMES, CONFLICT_FRAMES, EXCERPT_S} from './gallery';

export const SubsCompositions: React.FC = () => (
  <>
    <Composition id="MdsSubtitleStyles" component={SubtitleStylesGallery} durationInFrames={SUBS_STYLES_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="MdsSubtitleConflict" component={SubtitleConflictDemo} durationInFrames={CONFLICT_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="MdsSubtitleLearn16x9" component={SubtitleLearn16x9} durationInFrames={Math.round(EXCERPT_S * 30)} fps={30} width={1920} height={1080} />
  </>
);
