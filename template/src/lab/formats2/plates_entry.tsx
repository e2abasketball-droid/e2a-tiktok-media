// Lab-only Remotion entry for the white-label Format2 plates (format2skin; does not touch src/Root.tsx):
//   npx remotion bundle src/lab/formats2/plates_entry.tsx --out-dir B --public-dir PUB   (PUB: template/public is fine)
//   flock /tmp/lab/render.lock npx remotion still B F2PlateGallery out.jpeg --frame=i --props=gallery.json --gl=swangle ...
// tools/lab/formats/gen_format2_plates.py writes the props and renders only the plates a still needs.
import React from 'react';
import {Composition, registerRoot} from 'remotion';
import type {VIS3LabProps} from '../vis3/VIS3Lab';
import {F2PlateGallery} from './plates3d';

export const F2PlateCompositions: React.FC = () => (
  <Composition id="F2PlateGallery" component={F2PlateGallery as unknown as React.FC<Record<string, unknown>>} durationInFrames={1} fps={30} width={1080} height={1920}
    defaultProps={{plays: {}, jobs: [] as VIS3LabProps[]} as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: Math.max(1, (props as unknown as {jobs: unknown[]}).jobs.length)})} />
);
registerRoot(F2PlateCompositions);
