// MDS v1 — compositions of the 'three' module. Each module registers only its own compositions here.
import React from 'react';
import {Composition} from 'remotion';
import {Mds3DGallery, THREE_GALLERY_FRAMES} from './gallery';

export const ThreeCompositions: React.FC = () => (
  <>
    <Composition id="Mds3DGallery" component={Mds3DGallery} durationInFrames={THREE_GALLERY_FRAMES} fps={30} width={1080} height={1920} />
  </>
);
