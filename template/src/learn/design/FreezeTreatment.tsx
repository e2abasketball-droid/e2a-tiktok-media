// P03 AUTO FREEZE-FRAME TREATMENT (comprehension). Problem: Learn edits freeze the play constantly (remap keys with the same
// play time: 004 has freezes in 17 of its first 40 shots) but only 9 engine `freeze` screen items exist in all 60 masters, so a
// frozen court usually looks like a stalled render: the viewer is not told "we stopped time, read the picture".
// Solution, fully automatic from the shot remap: when play time stands still for >= minDur s, the 3D picture is slightly
// desaturated and darkened (filter ramps in 0.2 s), the engine's FreezeFrame corner brackets appear (reused, unchanged) and a
// short white "shutter" flash marks the stop. Shots that already carry a manual `freeze` screen item are left alone.
import React from 'react';
import {FreezeFrame} from '../../t3d/screen3d';
import {clamp} from './tokens';
import type {FreezeOpts} from './pure';
export {FREEZE_SPEED, activeFreeze, freezeFilter, freezeWindows} from './pure';
export type {FreezeOpts} from './pure';


export const FreezeChrome: React.FC<{f: {age: number; dur: number} | null; opts?: FreezeOpts}> = ({f, opts = {}}) => {
  if (!f) return null;
  const flash = (opts.flash ?? true) ? clamp(1 - f.age / 0.18) * 0.35 : 0;
  return (
    <>
      {flash > 0.001 && <div style={{position: 'absolute', inset: 0, background: '#FFFFFF', opacity: flash}} />}
      <FreezeFrame age={f.age} dur={f.dur} label={opts.label ?? 'FREEZE'} />
    </>
  );
};
