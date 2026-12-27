// MDS v1 — deterministic GSAP bridge for Remotion.
// GSAP is used as a TIMELINE + EASING CALCULATOR on plain objects, never on the DOM and never playing in real time.
// Each render builds a paused timeline, seeks it to frame / fps and reads the values: the same frame always gives
// the same pixels, in any render tab, in any order (verified by tools/mds/mds_determinism.py).
// Rules: no repeat:-1, no onUpdate side effects, no ScrollTrigger, no Date / Math.random (use core/motion rng).
import {useMemo} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import gsap from 'gsap';

export type GsapState = Record<string, number>;
export type GsapBuild = (tl: gsap.core.Timeline, s: Record<string, GsapState>) => void;

/** Build once per mount (memoised on `key`), seek every frame, return a snapshot of every animated object. */
export const useGsapValues = (init: Record<string, GsapState>, build: GsapBuild, key = ''): Record<string, GsapState> => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const rig = useMemo(() => {
    const state: Record<string, GsapState> = {};
    for (const k of Object.keys(init)) state[k] = {...init[k]};
    const tl = gsap.timeline({paused: true, defaults: {ease: 'expo.out', duration: 0.4}});
    build(tl, state);
    return {tl, state};
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);
  rig.tl.seek(frame / fps, false);
  const snap: Record<string, GsapState> = {};
  for (const k of Object.keys(rig.state)) snap[k] = {...rig.state[k]};
  return snap;
};

/** GSAP ease as a plain function (for use with Remotion interpolate). */
export const gsapEase = (name: string): ((t: number) => number) => gsap.parseEase(name) as (t: number) => number;
