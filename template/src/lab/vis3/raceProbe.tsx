// vis3int regression probe (2D only, no WebGL): detects the "ready while empty" window that produced the random black frames
// of VIS3Gallery. Every frame remounts a child (key={frame}, like the gallery) that loads the assets with either the engine
// hook (Probe.useAssets) or the Lab fix (useAssetsCommitted) and renders a marker <div> once it has the logo. A setter on
// window.remotion_renderReady records, at the exact instant Remotion would consider the frame ready, whether the marker is in
// the DOM. Logged as `VIS3RACE frame=<f> hook=<h> emptyAtReady=<bool>` (visible with --log=verbose).
// Render: npx remotion render src/lab/vis3/entry.tsx VIS3AssetsRace out.mp4 --props='{"hook":"engine"}' --log=verbose
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {useAssets} from '../../t3d/Probe';
import {useAssetsCommitted} from '../stable/useAssetsCommitted';

type W = Window & {remotion_renderReady?: boolean; __vis3race?: boolean};
const install = (frameRef: {f: number; hook: string}) => {
  const w = window as W;
  if (w.__vis3race) return;
  w.__vis3race = true;
  let v = w.remotion_renderReady ?? false;
  Object.defineProperty(w, 'remotion_renderReady', {configurable: true, get: () => v, set: (x: boolean) => {
    if (x && !v) {
      const empty = !document.querySelector(`[data-vis3race="${frameRef.f}"]`);
      console.log(`VIS3RACE frame=${frameRef.f} hook=${frameRef.hook} emptyAtReady=${empty}`);
    }
    v = x;
  }});
};
const REF = {f: -1, hook: ''};
const Child: React.FC<{f: number; hook: string}> = ({f, hook}) => {
  const logo = hook === 'committed' ? useAssetsCommitted() : useAssets(); // eslint-disable-line react-hooks/rules-of-hooks
  if (!logo) return null;
  return <div data-vis3race={f} style={{position: 'absolute', inset: 40, background: '#C9A24D'}} />;
};
export const VIS3AssetsRace: React.FC<{hook: string}> = ({hook}) => {
  const f = useCurrentFrame();
  REF.f = f; REF.hook = hook;
  install(REF);
  return <AbsoluteFill style={{background: '#0B1C3D'}}><Child key={f} f={f} hook={hook} /></AbsoluteFill>;
};
