// E2A GRAPHICS ENGINE 2.0 (2026-12-15, The Veer Action) — opt-in rendering stack, per play: play.look2 = {...}.
// Nothing changes for plays without look2 (every existing episode renders exactly as before).
//
//   lights   'sport2'  neutral overhead sports key (one high soft-shadowed key, 4096 map, shadows fall under the players as
//                      in a real arena), two cool/warm rim lights at player height for figure-ground separation, low fill.
//                      No coloured light on the players (team identification stays exact).
//   floor    'maple2'  the V4 satin maple (Court3D env 'arena') + a clearcoat sheen that picks up the room environment
//                      (physically plausible, soft floor reflection; no mirror).
//   athletes 'premium' the 'academy' material profile (matte jersey with fabric sheen, satin skin, shoes with their own
//                      response) on every athlete.
//   ao       true      N8AO screen-space ambient occlusion (n8ao, MIT) through three's EffectComposer: contact darkening
//                      where feet meet the floor, under arms, between bodies in a screen; radius in metres (world space).
//   ss       1 | 1.5 | 2  supersampling (renderer pixel ratio; the browser downsamples the canvas into the 1080 x 1920 frame).
//   tone     'aces' | 'neutral' | 'agx'  tone mapping (default 'neutral': Khronos PBR Neutral keeps the kit colours true).
//   exposure number (default 1.0)
import React, {useEffect, useMemo} from 'react';
import * as THREE from 'three';
import {useFrame, useThree} from '@react-three/fiber';
import {EffectComposer} from 'three/examples/jsm/postprocessing/EffectComposer.js';
import {OutputPass} from 'three/examples/jsm/postprocessing/OutputPass.js';
// @ts-expect-error n8ao ships no types
import {N8AOPass} from 'n8ao';

export type Look2 = {lights?: 'sport2'; floor?: 'maple2'; athletes?: 'premium'; ao?: boolean | {radius?: number; intensity?: number; falloff?: number}; ss?: number;
  tone?: 'aces' | 'neutral' | 'agx'; exposure?: number};

export const look2Of = (play: unknown): Look2 | undefined => (play as {look2?: Look2} | undefined)?.look2;

export const toneOf = (l?: Look2) => (!l ? THREE.ACESFilmicToneMapping : l.tone === 'aces' ? THREE.ACESFilmicToneMapping : l.tone === 'agx' ? THREE.AgXToneMapping : THREE.NeutralToneMapping);

/** neutral overhead sports key + rim separation (see header) */
export const SportLights2: React.FC<{focus: [number, number, number]}> = ({focus}) => {
  const target = useMemo(() => {
    const o = new THREE.Object3D();
    o.position.set(focus[0], 0, focus[2]);
    return o;
  }, [focus[0], focus[2]]);
  return (
    <>
      <primitive object={target} />
      <hemisphereLight args={['#E9EEF7', '#5B4632', 0.95]} />
      {/* the arena key: high, nearly vertical, soft; shadows sit under the players */}
      <directionalLight position={[focus[0] + 2.5, 26, focus[2] + 4]} target={target} intensity={2.45} color="#FFF6EA" castShadow
        shadow-mapSize-width={4096} shadow-mapSize-height={4096} shadow-bias={-0.00025} shadow-normalBias={0.02} shadow-radius={6}
        shadow-camera-left={-14} shadow-camera-right={14} shadow-camera-top={14} shadow-camera-bottom={-14} shadow-camera-near={5} shadow-camera-far={48} />
      {/* rim / separation lights at player height from behind the basket and the far sideline (neutral-cool / neutral-warm) */}
      <directionalLight position={[focus[0] - 10, 5.5, focus[2] - 16]} intensity={1.05} color="#DDE6FA" />
      <directionalLight position={[focus[0] + 15, 4.5, focus[2] - 6]} intensity={0.55} color="#FFE9D4" />
      {/* soft front fill so faces and numbers read at hook distance */}
      <directionalLight position={[focus[0] - 3, 6, focus[2] + 15]} intensity={0.42} color="#F3F1FF" />
      <ambientLight intensity={0.1} />
    </>
  );
};

/** N8AO ambient occlusion + output pass; takes over the frame render (useFrame priority 1) */
export const AOComposer: React.FC<{cfg: Look2['ao']}> = ({cfg}) => {
  const {gl, scene, camera, size} = useThree();
  const c = typeof cfg === 'object' ? cfg : {};
  const composer = useMemo(() => {
    const comp = new EffectComposer(gl);
    const pr = gl.getPixelRatio();
    const ao = new N8AOPass(scene, camera, size.width * pr, size.height * pr);
    ao.configuration.aoRadius = c.radius ?? 0.55;
    ao.configuration.distanceFalloff = c.falloff ?? 0.6;
    ao.configuration.intensity = c.intensity ?? 2.2;
    ao.configuration.aoSamples = 16;
    ao.configuration.denoiseSamples = 8;
    ao.configuration.denoiseRadius = 10;
    ao.configuration.halfRes = false;
    ao.configuration.gammaCorrection = false;
    comp.addPass(ao);
    comp.addPass(new OutputPass());
    comp.setPixelRatio(pr);
    comp.setSize(size.width, size.height);
    return comp;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [gl, scene, camera, size.width, size.height]);
  useEffect(() => () => composer.dispose(), [composer]);
  useFrame(() => {
    composer.render();
  }, 1);
  return null;
};
