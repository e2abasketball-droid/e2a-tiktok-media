// E2A Innovation Lab S2 w4 (v33guard) - readiness-race probe for Tactical3D's own `useLogo` (production comp, NOT changed).
// Same method as the wave-2 VIS3AssetsRace probe (src/lab/vis3/raceProbe.tsx): every frame remounts a child (key={frame}) that
// loads the assets with a hook and renders a marker <div> once it has the logo; a setter on window.remotion_renderReady logs,
// at the exact instant Remotion would consider the frame ready, whether the marker is in the DOM:
//   `USELOGORACE frame=<f> hook=<h> emptyAtReady=<bool>`  (visible with --log=verbose)
// Hooks: 'current'  = a VERBATIM copy of Tactical3D.tsx useLogo (setLogo + continueRender in the same tick)
//        'proposed' = the patch in docs/innovation-lab/qa/USELOGO_RACE_PROPOSAL.md (release in a passive effect after the commit)
// Render: see entry.tsx.
import React from 'react';
import {AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';
import {T as BT} from '../../t3d/brandTheme';

/** VERBATIM copy of template/src/t3d/Tactical3D.tsx `useLogo` (2026-12-21, f44ffc75) */
export const useLogoCurrent = (src?: string) => {
  const [logo, setLogo] = React.useState<HTMLImageElement | undefined>();
  const [h] = React.useState(() => delayRender('logo + fonts'));
  React.useEffect(() => {
    const img = new Image();
    img.src = staticFile(src ?? BT.courtLogo);
    Promise.all([new Promise((r) => (img.onload = r)), document.fonts.load('150px Anton'), document.fonts.load('900 40px Inter')]).then(() => {
      setLogo(img);
      continueRender(h);
    });
  }, [h]);
  return logo;
};

/** PROPOSED Tactical3D `useLogo` (same assets, same handle label; only WHEN the handle is released changes) */
export const useLogoProposed = (src?: string) => {
  const [logo, setLogo] = React.useState<HTMLImageElement | undefined>();
  const [h] = React.useState(() => delayRender('logo + fonts'));
  React.useEffect(() => {
    let live = true;
    const img = new Image();
    img.src = staticFile(src ?? BT.courtLogo);
    Promise.all([new Promise((r) => (img.onload = r)), document.fonts.load('150px Anton'), document.fonts.load('900 40px Inter')]).then(() => {
      if (live) setLogo(img);
    });
    return () => {
      live = false;
    };
  }, [h]);
  // release only AFTER the commit that renders with the logo: by then the children that take their own handles
  // (Scene3D -> useGlbs during render, ThreeCanvas in a layout effect) have taken them
  React.useEffect(() => {
    if (logo) continueRender(h);
  }, [logo, h]);
  return logo;
};

type W = Window & {remotion_renderReady?: boolean; __uselogorace?: boolean};
const REF = {f: -1, hook: ''};
const install = () => {
  const w = window as W;
  if (w.__uselogorace) return;
  w.__uselogorace = true;
  let v = w.remotion_renderReady ?? false;
  Object.defineProperty(w, 'remotion_renderReady', {configurable: true, get: () => v, set: (x: boolean) => {
    if (x && !v) {
      const empty = !document.querySelector(`[data-uselogorace="${REF.f}"]`);
      console.log(`USELOGORACE frame=${REF.f} hook=${REF.hook} emptyAtReady=${empty}`);
    }
    v = x;
  }});
};
const Child: React.FC<{f: number; hook: string}> = ({f, hook}) => {
  const logo = hook === 'proposed' ? useLogoProposed() : useLogoCurrent(); // eslint-disable-line react-hooks/rules-of-hooks
  if (!logo) return null;
  return <div data-uselogorace={f} style={{position: 'absolute', inset: 40, background: '#C9A24D'}} />;
};
export const UseLogoRace: React.FC<{hook: string}> = ({hook}) => {
  const f = useCurrentFrame();
  REF.f = f;
  REF.hook = hook;
  install();
  return <AbsoluteFill style={{background: '#0B1C3D'}}><Child key={f} f={f} hook={hook} /></AbsoluteFill>;
};
