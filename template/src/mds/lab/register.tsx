// MDS v1 — compositions of the 'lab' module (experiments, comparisons, smoke tests).
import React from 'react';
import {Composition, useCurrentFrame} from 'remotion';
import {Field, HalfCourtSVG, Logo, Tag} from '../core/primitives';
import {C, FONT} from '../core/tokens';
import {life} from '../core/motion';
import {LAB} from './spec';
import {S1Remotion} from './remotion/S1';
import {S2Remotion} from './remotion/S2';
import {S3Remotion} from './remotion/S3';
import {S1Gsap} from './gsap/S1';
import {S2Gsap} from './gsap/S2';
import {S3Gsap} from './gsap/S3';
import {HfInRemotion} from './HfLayer';

const Smoke: React.FC = () => {
  const f = useCurrentFrame();
  const {k} = life(f, 5, 55);
  return (
    <Field>
      <HalfCourtSVG style={{position: 'absolute', left: 90, top: 520, width: 900}} />
      <div style={{position: 'absolute', top: 360, width: '100%', textAlign: 'center', opacity: k, transform: `translateY(${(1 - k) * 40}px)`,
        fontFamily: FONT.display, fontWeight: 800, fontSize: 124, color: C.white}}>MOTION SYSTEM</div>
      <Tag style={{position: 'absolute', top: 320, width: '100%', textAlign: 'center'}}>E2A MDS v1 smoke test</Tag>
      <Logo h={160} style={{position: 'absolute', bottom: 300, left: 460}} />
    </Field>
  );
};

export const LabCompositions: React.FC = () => (
  <>
    <Composition id="MdsSmoke" component={Smoke} durationInFrames={60} fps={30} width={1080} height={1920} />
    {/* Technology comparison (motion-system/benchmarks/SCENES_SPEC.md): (a) pure interpolate vs (b) GSAP bridge */}
    {([['MdsLabS1Remotion', S1Remotion], ['MdsLabS2Remotion', S2Remotion], ['MdsLabS3Remotion', S3Remotion],
      ['MdsLabS1Gsap', S1Gsap], ['MdsLabS2Gsap', S2Gsap], ['MdsLabS3Gsap', S3Gsap]] as const).map(([id, Comp]) => (
      <Composition key={id} id={id} component={Comp} durationInFrames={LAB.frames} fps={LAB.fps} width={LAB.w} height={LAB.h} />
    ))}
    <Composition id="MdsLabHfInRemotion" component={HfInRemotion} durationInFrames={LAB.frames} fps={LAB.fps} width={LAB.w} height={LAB.h} />
  </>
);
