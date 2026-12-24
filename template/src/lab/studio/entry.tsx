// E2A Innovation Lab S2 / studio3: own Remotion entry (Root.tsx untouched).
//   npx remotion still|render src/lab/studio/entry.tsx LabClubIdentity out --props=<club_identity.py props.json> ...
import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {LabClubIdentity, clubFrames} from './ClubIdentity';
import type {LabClubIdentityProps} from './ClubIdentity';

type AnyFC = React.FC<Record<string, unknown>>;
const EMPTY = {episode: {id: 'empty', title: '', fps: 30, voice: 'bhbs/silence.wav', tail: 0, words: [{text: '', start: 0, end: 1}], shots: [], plays: {}}};

export const LabStudioCompositions: React.FC = () => (
  <>
    <Composition id="LabClubIdentity" component={LabClubIdentity as unknown as AnyFC} durationInFrames={195} fps={30} width={1080} height={1920}
      defaultProps={EMPTY as unknown as Record<string, unknown>}
      calculateMetadata={({props}) => ({durationInFrames: clubFrames(props as unknown as LabClubIdentityProps)})} />
  </>
);

registerRoot(() => <LabStudioCompositions />);
