// E2A Innovation Lab - Overlay Stability Engine (Project 04, 2026-12-20). OPT-IN.
//
// ROOT CAUSE this fixes (verified on THE LAST MAN V001/V002, see docs/innovation-lab/overlay-stability/README.md):
// `Overlays3D` keys every overlay by its ARRAY INDEX in the list of overlays live at that frame (`key={i}`). When an overlay
// becomes live in front of others (e.g. a white ring at index 3 while two dashed pass routes already occupy 3..4), React
// keeps the old element at that index and reconciles the new overlay INTO it (a route <group> of <mesh geometry=..> becomes
// a ring <group> of <mesh><ringGeometry/></mesh>). The reused meshes end up drawing nothing, and they stay broken for as
// long as that browser tab keeps the element. Remotion renders with N tabs (--concurrency N), each tab with its own history,
// so the ring is drawn only in the tab(s) whose previous frame did not have the route at that index: the ring shows in 1 of
// every 4 frames (concurrency 4) = the involuntary flicker. Single stills are always correct (fresh page, no history), which
// is why still-based QC never caught it.
//
// FIX: give every overlay a STABLE identity (type + anchor + timing + style, plus an occurrence counter) and render each one
// through its own keyed subtree, so an overlay can never inherit another overlay's React/three objects. Pixels of a frame
// rendered from a fresh page are unchanged (same Overlays3D code draws each item).
import React from 'react';
import {Overlays3D} from '../../t3d/overlays3d';
import type {LiveOv3} from '../../t3d/overlays3d';
import type {Play} from '../../tactical/play.ts';
import {stableOverlayKeys} from './stableOverlayKey.ts';
export {stableOverlayKey, stableOverlayKeys} from './stableOverlayKey.ts';

/** drop-in replacement of <Overlays3D>: same props, same drawing code, stable per-overlay identity */
export const StableOverlays3D: React.FC<{play: Play; pt: number; items: LiveOv3[]}> = ({play, pt, items}) => {
  const keys = stableOverlayKeys(items as unknown as Record<string, unknown>[]);
  return (
    <group>
      {items.map((o, i) => (
        <group key={keys[i]}>
          <Overlays3D play={play} pt={pt} items={[o]} />
        </group>
      ))}
    </group>
  );
};
