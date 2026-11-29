import React from 'react';
import {Composition, Still} from 'remotion';
import {Cover} from './Cover';
import {InsideBasketball, Timeline} from './InsideBasketball';
import reel from './reel_v1.timeline.json';
import story from './story_v1.timeline.json';
export const Root: React.FC = () => (
  <>
    <Composition id="InsideBasketballReel" component={InsideBasketball} fps={30} width={1080} height={1920}
      durationInFrames={Math.round((reel as Timeline).durationSec * 30)} defaultProps={{tl: reel as Timeline}} />
    <Composition id="InsideBasketballStory" component={InsideBasketball} fps={30} width={1080} height={1920}
      durationInFrames={Math.round((story as Timeline).durationSec * 30)} defaultProps={{tl: story as Timeline}} />
    <Still id="CoverA" component={Cover} width={1080} height={1920} defaultProps={{frame: 'cover_frame_a.jpg'}} />
    <Still id="CoverB" component={Cover} width={1080} height={1920} defaultProps={{frame: 'cover_frame_b.jpg'}} />
  </>
);
