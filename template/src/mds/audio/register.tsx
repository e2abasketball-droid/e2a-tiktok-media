// MDS v1 — compositions of the 'audio' module. Each module registers only its own compositions here.
import React from 'react';
import {Composition} from 'remotion';
import {SyncMapDemo, SYNC_DEMO_FRAMES} from './SyncMapDemo';

export const AudioCompositions: React.FC = () => (
  <>
    <Composition id="MdsSyncMapDemo" component={SyncMapDemo} durationInFrames={SYNC_DEMO_FRAMES} fps={30} width={1080} height={1920} />
  </>
);
