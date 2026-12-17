// E2A Rebounding IQ V2 (2026-12-04): opt-in head-anchored face cutout ("Method A", 2.5D) for ONE player of a play.
//   play.faceDecal = {player: 'X7', src: 'rebound-iq-v2/private/face.png', from?, to?, w?, h?, up?, fwd?, wrap?, tint?}
// The owner-supplied transparent PNG (frontal portrait) is projected ORTHOGRAPHICALLY onto a curved shell (a section of
// an ellipsoid around the head's vertical axis) that is rigidly attached to the solved head bone (position + full
// orientation, head pitch fix included): it follows every head turn / nod of the real motion, takes the scene lights
// (MeshStandardMaterial, same tone mapping as the athletes). It is drawn over its own head (no depth test: the head mesh
// would otherwise poke through the photo's jaw / nose), so use it only where nothing passes in front of that head. Its limits are documented in the V2 report (best within ~±35 deg of frontal; the back of the head is
// the 3D model's). The image itself is NOT in git (public/rebound-iq-v2/private/ is gitignored): rights unconfirmed.
import React from 'react';
import * as THREE from 'three';
import {continueRender, delayRender, staticFile} from 'remotion';
import type {V3} from '../tactical/geometry.ts';
import type {Q} from './skelclip.ts';
import {qconj, qmul, qrot} from './skelclip.ts';
import type {RigV3} from './realism-v3/athleteV3.ts';
import {fkHeads} from './realism-v3/athleteV3.ts';
import {W3} from './Athlete';

export type FaceDecal = {player: string; src: string; from?: number; to?: number; w?: number; h?: number; up?: number; fwd?: number; wrap?: number; tint?: string; rough?: number};

const texCache = new Map<string, Promise<THREE.Texture | 'err'>>();
/** load the face texture OUTSIDE the three canvas (DOM React, like useGlbs): holds the frame until it is ready */
const texDone = new Map<string, THREE.Texture | 'err'>();
export const useFaceTex = (src: string | undefined): THREE.Texture | null | 'err' | 'none' => {
  // the delayRender handle is taken per src during render (not only at mount): the Scene stays mounted across shots, so
  // the src can appear mid-episode (Rebounding V2 fix: 2 black frames at the Rodman cut when the handle was mount-only)
  const [tex, setTex] = React.useState<{src?: string; t: THREE.Texture | 'err' | null}>({t: null});
  const h = React.useMemo(() => (src && !texDone.has(src) ? delayRender(`face ${src}`, {timeoutInMilliseconds: 60000}) : null), [src]);
  React.useEffect(() => {
    if (!src) return;
    let p = texCache.get(src);
    if (!p) {
      p = new THREE.TextureLoader().loadAsync(staticFile(src)).then(
        (t) => {
          t.colorSpace = THREE.SRGBColorSpace;
          t.anisotropy = 8;
          return t;
        },
        (e) => {
          console.error(`[E2A faceDecal] ${src} did not load (${e?.message ?? e}): no face`);
          return 'err' as const;
        },
      );
      texCache.set(src, p);
    }
    let live = true;
    p.then((t) => {
      texDone.set(src, t);
      if (live) setTex({src, t});
      if (h !== null) continueRender(h);
    });
    return () => {
      live = false;
    };
  }, [src, h]);
  if (!src) return 'none';
  const done = texDone.get(src);
  if (done) return done;
  return tex.src === src ? tex.t : null;
};

/** shell geometry in the head frame (x right, y up, z forward; metres at scale 1): orthographic UVs of a frontal photo */
const geoCache = new Map<string, THREE.BufferGeometry>();
const shell = (w: number, h: number, wrap: number): THREE.BufferGeometry => {
  const key = `${w}|${h}|${wrap}`;
  const hit = geoCache.get(key);
  if (hit) return hit;
  const NU = 40, NV = 40;
  const a = w / 2 / Math.sin(wrap); // horizontal radius such that the projected width is w at +-wrap
  const b = h * 0.62; // vertical depth curvature (forehead / chin recede)
  const pos: number[] = [], uv: number[] = [], idx: number[] = [];
  for (let j = 0; j <= NV; j++) {
    const v = j / NV;
    const y = (v - 0.5) * h;
    for (let i = 0; i <= NU; i++) {
      const u = -wrap + (2 * wrap * i) / NU;
      const x = a * Math.sin(u);
      const zv = b - Math.sqrt(Math.max(0, b * b - y * y)); // recession by height
      const z = a * Math.cos(u) - a - zv * 0.55;
      pos.push(x, y, z);
      uv.push(0.5 + x / w, v);
    }
  }
  for (let j = 0; j < NV; j++)
    for (let i = 0; i < NU; i++) {
      const p = j * (NU + 1) + i;
      idx.push(p, p + 1, p + NU + 1, p + 1, p + NU + 2, p + NU + 1);
    }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  geoCache.set(key, g);
  return g;
};

export const FaceDecal3D: React.FC<{cfg: FaceDecal; tex: THREE.Texture | null | 'err' | 'none'; rig: RigV3; bones: Record<string, Q>; hips: V3; sc: number}> = ({cfg, tex, rig, bones, hips, sc}) => {
  const mat = React.useMemo(() => {
    if (!tex || tex === 'err' || tex === 'none') return null;
    return new THREE.MeshStandardMaterial({map: tex, transparent: true, alphaTest: 0.35, roughness: cfg.rough ?? 0.62, metalness: 0, color: new THREE.Color(cfg.tint ?? '#ffffff'), side: THREE.FrontSide, depthTest: false, depthWrite: false});
  }, [tex, cfg.tint, cfg.rough]);
  if (!mat) return null;
  const at = fkHeads(rig, bones, hips, sc);
  const hb = rig.bones.find((b) => b.name === 'head')!;
  const D = qmul(bones.head, qconj(hb.R));
  const F = qrot(D, [0, -1, 0]); // rest body faces -y
  const U = qrot(D, [0, 0, 1]);
  // local frame x = right, y = up, z = forward: right-handed needs x = y cross z = U x F
  const Rr = [U[1] * F[2] - U[2] * F[1], U[2] * F[0] - U[0] * F[2], U[0] * F[1] - U[1] * F[0]] as V3;
  const H0 = at('head');
  const c: V3 = [0, 1, 2].map((k) => H0[k] + U[k] * (cfg.up ?? 0.1) * sc + F[k] * (cfg.fwd ?? 0.1) * sc) as V3;
  const m = new THREE.Matrix4().makeBasis(new THREE.Vector3(...W3(Rr)), new THREE.Vector3(...W3(U)), new THREE.Vector3(...W3(F)));
  const q = new THREE.Quaternion().setFromRotationMatrix(m);
  const g = shell(cfg.w ?? 0.27, cfg.h ?? 0.27, cfg.wrap ?? 1.05);
  return <mesh geometry={g} material={mat} position={W3(c)} quaternion={q} scale={[sc, sc, sc]} castShadow={false} renderOrder={10} />;
};
