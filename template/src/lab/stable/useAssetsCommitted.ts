// E2A INNOVATION LAB S2 wave 2 "vis3int" - race-free version of t3d/Probe.useAssets (logo + Anton font) for Lab comps.
//
// ROOT CAUSE of the random black frame in VIS3Gallery / VIGallery: Probe.useAssets calls setLogo(img) and continueRender(h) in
// the SAME tick. React commits the logo later (scheduled), so for a moment there is no pending delayRender handle while the
// component still renders `null` (no Scene3D yet, so Scene3D's own glb / ThreeCanvas handles are not taken). If Remotion polls
// window.remotion_renderReady inside that window it takes the screenshot of an empty page = a black frame. A gallery that
// remounts its child on every frame (key={frame}) re-opens the window on EVERY frame, so it shows up "randomly"; a single
// `remotion still` opens it once (and the cold image/font load makes React usually win). Same class as the useGlbs fix
// ("release the frame only once the loaded scenes are COMMITTED").
// Fix: release the handle in a passive effect AFTER the commit that renders with the logo: by then the children that need
// their own handles (Scene3D -> useGlbs during render, ThreeCanvas in a layout effect) have already taken them.
// Engine Probe.useAssets is NOT changed (production comps keep their code path); Lab comps import this one.
import React from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';
import {LOGO} from '../../brand';

export const useAssetsCommitted = () => {
  const [logo, setLogo] = React.useState<HTMLImageElement | undefined>();
  const [h] = React.useState(() => delayRender('assets (committed)'));
  React.useEffect(() => {
    let live = true;
    const img = new Image();
    img.src = staticFile(LOGO);
    Promise.all([new Promise((r) => (img.onload = r)), document.fonts.load('150px Anton')]).then(() => { if (live) setLogo(img); });
    return () => { live = false; };
  }, []);
  React.useEffect(() => { if (logo) continueRender(h); }, [logo, h]);
  return logo;
};
