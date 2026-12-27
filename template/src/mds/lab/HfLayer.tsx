// MDS lab — alternative route: a HyperFrames-rendered clip used as a layer inside a Remotion edit.
// 1) render the HyperFrames project to MP4 (tools/mds/mds_bench.py render c s2 ...), 2) copy it to public/mds-lab/,
// 3) place it with <OffthreadVideo> (frame-exact extraction, no real-time playback) and compose Remotion layers on top.
// The clip file is generated, not committed (public/mds-lab is git-ignored).
import React from 'react';
import {AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {C} from '../core/tokens';
import {ramp} from '../core/motion';
import {Tag} from '../core/primitives';

export const HfInRemotion: React.FC<{src?: string}> = ({src = 'mds-lab/hf_s2.mp4'}) => {
  const f = useCurrentFrame();
  const k = ramp(f, 110, 11);
  return (
    <AbsoluteFill style={{background: C.navy}}>
      <OffthreadVideo src={staticFile(src)} muted />
      {/* Remotion-owned layer over the HyperFrames clip: source line that lands after the chart has drawn */}
      <Sequence from={110}>
        <Tag size={26} color={C.mist} style={{position: 'absolute', left: 64, top: 1420, opacity: k, letterSpacing: '0.08em'}}>
          Layer: HyperFrames clip (OffthreadVideo) + Remotion overlay
        </Tag>
      </Sequence>
    </AbsoluteFill>
  );
};
