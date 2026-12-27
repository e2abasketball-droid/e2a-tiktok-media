import React from 'react';
import {Composition} from 'remotion';
import {Main, MainProps} from './Main';
import {MainV2, V2Props} from './v2/MainV2';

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
  </>
);
