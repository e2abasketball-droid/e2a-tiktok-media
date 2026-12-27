import React from 'react';
import {Composition} from 'remotion';
import {Main, MainProps} from './Main';
import {MainV2, V2Props} from './v2/MainV2';
import {MainV4, V4Props} from './v4/MainV4';
import {MainV6, V6Props} from './v6/MainV6';

export const Root: React.FC = () => (
  <>
    <Composition
      id="OSE"
      component={Main}
      width={1080}
      height={1920}
      fps={30}
      durationInFrames={1035}
      defaultProps={{cuesFile: 'cues.json', pic: 'pic.mp4', endVariant: 'footage', e2aLogo: 'white', safe: false} as MainProps}
    />
    <Composition id="V2" component={MainV2} width={1080} height={1920} fps={30} durationInFrames={1140}
      defaultProps={{cuesFile: 'v2/cues_A.json', pic: 'v2/pic_A.mp4', safe: false} as V2Props} />
    <Composition id="V4" component={MainV4} width={1080} height={1920} fps={30} durationInFrames={1050}
      defaultProps={{cuesFile: 'v4/cues_V4.json', pic: 'v4/pic_V4.mp4', safe: false} as V4Props} />
    <Composition id="V5" component={MainV4} width={1080} height={1920} fps={30} durationInFrames={1050}
      defaultProps={{cuesFile: 'v4/cues_V5.json', pic: 'v4/pic_V5.mp4', safe: false} as V4Props} />
    <Composition id="V6" component={MainV6} width={1080} height={1920} fps={30} durationInFrames={1050}
      defaultProps={{cuesFile: 'v6/cues_V6.json', pic: 'v6/pic_V6.mp4', safe: false} as V6Props} />
    {/* V007: same components as V006 (typography, captions, end card); new picture + re-timed cues */}
    <Composition id="V7" component={MainV6} width={1080} height={1920} fps={30} durationInFrames={1050}
      defaultProps={{cuesFile: 'v7/cues_V7.json', pic: 'v7/pic_V7.mp4', safe: false} as V6Props} />
    <Composition id="V8" component={MainV6} width={1080} height={1920} fps={30} durationInFrames={1050}
      defaultProps={{cuesFile: 'v8/cues_V8.json', pic: 'v8/pic_V8.mp4', safe: false} as V6Props} />
  </>
);
