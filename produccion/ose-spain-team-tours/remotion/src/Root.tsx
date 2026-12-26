import React from 'react';
import {Composition} from 'remotion';
import {Main, MainProps} from './Main';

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
  </>
);
