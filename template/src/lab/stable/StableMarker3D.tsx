// E2A Innovation Lab - Overlay Stability Engine (Project 04, 2026-12-20). OPT-IN, not used by any production comp.
//
// StableMarker3D: a floor highlight ring that cannot flicker for structural reasons:
//  - stable identity: rendered under key={spec.id}; geometry and materials are memoised per marker and only their uniforms
//    (opacity) change per frame, so no React/three object is ever reused by another overlay (the THE LAST MAN bug);
//  - global-time visibility (presence keys in episode seconds): a marker that stays on across a cut or a camera change keeps
//    full opacity and size (no shot-local fade-out / fade-in / regrow dip at every cut);
//  - explicit draw order: renderOrder per layer (edge < fill < ring, x priority), never three.js transparent depth sorting
//    (edge and ring are 1 mm apart: their NDC depth differs by a few float ulps at 30 m and can swap with camera motion);
//  - depth policy: 'floor' = depthTest on (players' feet occlude it), depthWrite off, polygonOffset towards the camera so the
//    floor cannot z-fight it; 'onTop' = depthTest off (always visible, e.g. a marker behind a screen of players);
//  - frustumCulled=false: tiny meshes at the frame edge are never culled by a stale bounding sphere.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {posAt} from '../../tactical/play.ts';
import type {Play} from '../../tactical/play.ts';
import {enterScale, layerOrder, presence} from './stableMarker.ts';
import type {StableMarkerSpec} from './stableMarker.ts';

const W3 = (p: [number, number, number]): [number, number, number] => [p[0], p[2], -p[1]];
const LIFT = 0.016;

const mkMat = (color: string, onTop: boolean) =>
  new THREE.MeshBasicMaterial({color, transparent: true, opacity: 0, depthWrite: false, depthTest: !onTop, toneMapped: false, side: THREE.DoubleSide,
    polygonOffset: !onTop, polygonOffsetFactor: -2, polygonOffsetUnits: -2});

export const StableMarker3D: React.FC<{spec: StableMarkerSpec; play: Play; pt: number; t: number}> = ({spec, play, pt, t}) => {
  const st = spec.style;
  const R = st.radius ?? 0.476;               // engine ring: 0.56 x size 0.85
  const w = st.width ?? R * 0.18;
  const onTop = spec.depth === 'onTop';
  const geo = useMemo(() => ({
    ring: new THREE.RingGeometry(R - w, R, 64),
    fill: new THREE.CircleGeometry(R - w, 64),
    edge: new THREE.RingGeometry(R - w * 1.3, R + w * 0.3, 64),
  }), [R, w]);
  const mat = useMemo(() => ({
    ring: mkMat(st.color, onTop), fill: mkMat(st.color, onTop), edge: mkMat(st.edgeColor ?? '#0B1C3D', onTop),
  }), [st.color, st.edgeColor, onTop]);
  const a = presence(spec.vis, t, spec.enter ?? 0.25, spec.exit ?? 0.2);
  if (a <= 0.001) return null;
  const s = enterScale(spec.vis, t, spec.enter ?? 0.25);
  mat.ring.opacity = (st.ringAlpha ?? 0.95) * a;
  mat.fill.opacity = (st.fillAlpha ?? 0.22) * a;
  mat.edge.opacity = (st.edgeAlpha ?? 0.55) * a;
  const p = 'player' in spec.anchor ? posAt(play.tracks[spec.anchor.player], Math.max(0, Math.min(play.duration, pt))) : spec.anchor.point;
  const o = layerOrder(spec.priority ?? 5);
  return (
    <group position={W3([p[0], p[1], LIFT])} rotation={[-Math.PI / 2, 0, 0]} scale={s}>
      {st.edgeColor !== null && <mesh geometry={geo.edge} material={mat.edge} renderOrder={o.edge} frustumCulled={false} />}
      <mesh geometry={geo.fill} material={mat.fill} renderOrder={o.fill} frustumCulled={false} />
      <mesh geometry={geo.ring} material={mat.ring} renderOrder={o.ring} frustumCulled={false} />
    </group>
  );
};

/** many markers, each under its own stable key */
export const StableMarkers3D: React.FC<{specs: StableMarkerSpec[]; play: Play; pt: number; t: number}> = ({specs, play, pt, t}) => (
  <group>
    {specs.map((sp) => <StableMarker3D key={sp.id} spec={sp} play={play} pt={pt} t={t} />)}
  </group>
);
