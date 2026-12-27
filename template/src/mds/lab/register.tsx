// MDS v1 — compositions of the 'lab' module (experiments, comparisons, smoke tests).
import React from 'react';
import {Composition, useCurrentFrame} from 'remotion';
import {Field, HalfCourtSVG, Logo, Tag} from '../core/primitives';
import {C, FONT} from '../core/tokens';
import {life} from '../core/motion';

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
  </>
);
