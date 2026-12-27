// MDS v1 — compositions of the 'photo' module. Each module registers only its own compositions here.
import React from 'react';
import {Composition} from 'remotion';
import {MdsPhotoGallery, PHOTO_GALLERY_FRAMES} from './gallery';

export const PhotoCompositions: React.FC = () => (
  <>
    <Composition id="MdsPhotoGallery" component={MdsPhotoGallery} durationInFrames={PHOTO_GALLERY_FRAMES} fps={30} width={1080} height={1920} />
  </>
);
