// E2A Padel Studio V2: React entry of a film. Loads athletes, clothes, play and brand once, draws the 3D frame, then titles and subtitles on top.
import React from 'react';
import * as THREE from 'three';
import {ThreeCanvas} from '@remotion/three';
import {useFrame, useThree} from '@react-three/fiber';
import {AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadAnim} from '../../gev2/anim';
import {loadGlb, loadRelief, loadRig} from '../../gev2/Athlete';
import type {AthleteModel} from '../../gev2/Athlete';
import {loadCastTextures} from '../../gev2/cast';
import {PLAYERS2} from './cast';
import type {Loaded} from './world';
import {PadelWorld2} from './world';
import {Overlay} from './Overlay';
import type {Film} from './spec';
import {loadWear} from './wear';

export const LOGO = 'padel/brand/client-logo.png';
const font = async (family: string, file: string, weight: string) => { const f = new FontFace(family, `url(${staticFile(file)})`, {weight}); await f.load(); document.fonts.add(f); };
const load = async (f: Film): Promise<Loaded> => {
  await Promise.all([font('Barlow Condensed', 'padel/fonts/barlow-condensed-600.woff2', '600'), font('Barlow Condensed', 'padel/fonts/barlow-condensed-700.woff2', '700'), font('Barlow Condensed', 'padel/fonts/barlow-condensed-800.woff2', '800'), font('Inter', 'inter.woff2', '100 900')]);
  const [anim, logo] = await Promise.all([loadAnim(f.anim), new THREE.TextureLoader().loadAsync(staticFile(LOGO)), loadRelief()]);
  logo.colorSpace = THREE.SRGBColorSpace;
  logo.anisotropy = 16;
  await loadCastTextures(Object.keys(anim.players).map((id) => PLAYERS2[id].character.skin));
  const models: Loaded['models'] = {}, drape = f.anim.replace('padel/', 'padel/cloth/').replace('.anim.json', '');
  await Promise.all(Object.keys(anim.players).map(async (id) => {
    const b = PLAYERS2[id].body, model: AthleteModel = {glb: `padel/athletes/a4_${b}.glb`, rig: `padel/athletes/a4-${b}.rig.json`, kind: 'a4', frontU: 0.25};
    const [scene, rig, wear] = await Promise.all([loadGlb(model.glb), loadRig(`padel-${b}`, model.rig), loadWear(id, f.cloth === false ? undefined : drape)]);
    models[id] = {scene, rig, model, wear};
  }));
  return {anim, logo, models};
};
const Stage: React.FC<{film: Film; data: Loaded; W: number; H: number}> = ({film, data, W, H}) => {
  const gl = useThree((s) => s.gl), frame = useCurrentFrame(), now = React.useRef(frame);
  const world = React.useMemo(() => new PadelWorld2(gl, film, data, W, H), [gl, film, data, W, H]);
  React.useEffect(() => () => world.dispose(), [world]);
  now.current = frame;
  useFrame(() => { const t0 = performance.now(); world.render(now.current / film.fps, now.current); if ((globalThis as unknown as {__log?: boolean}).__log) console.log(`frame ${now.current} ${(performance.now() - t0).toFixed(0)} ms`); }, 1);
  return null;
};
export const PadelFilm: React.FC<{film: Film}> = ({film}) => {
  const {width: W, height: H} = useVideoConfig();
  const [data, setData] = React.useState<Loaded | null>(null);
  const [h] = React.useState(() => delayRender('padel assets', {timeoutInMilliseconds: 180000}));
  React.useEffect(() => { let on = true; load(film).then((d) => { if (on) setData(d); }, (e) => { throw e; }); return () => { on = false; }; /* eslint-disable-next-line react-hooks/exhaustive-deps */ }, [film.anim]);
  React.useEffect(() => { if (data) continueRender(h); }, [data, h]);
  return (
    <AbsoluteFill style={{backgroundColor: '#0A1A24'}}>
      {data ? (
        <ThreeCanvas width={W} height={H} dpr={1} flat linear gl={{antialias: false, alpha: false, stencil: false, depth: false, powerPreference: 'high-performance'}}>
          <Stage film={film} data={data} W={W} H={H} />
        </ThreeCanvas>
      ) : null}
      {data && film.overlay !== false ? <Overlay film={film} /> : null}
    </AbsoluteFill>
  );
};
