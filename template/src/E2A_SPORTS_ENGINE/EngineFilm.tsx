// E2A Sports Engine: React entry of a film. Loads brand, athletes, clothes and play once, draws the 3D frame, then titles and subtitles.
import React from 'react';
import * as THREE from 'three';
import {ThreeCanvas} from '@remotion/three';
import {useFrame, useThree} from '@react-three/fiber';
import {AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadAnim} from '../gev2/anim';
import {loadGlb, loadRelief, loadRig} from '../gev2/Athlete';
import type {AthleteModel} from '../gev2/Athlete';
import {loadCastTextures} from '../gev2/cast';
import {PLAYERS2} from '../padel/v2/cast';
import {shotAt} from '../padel/v2/spec';
import {loadWear} from '../padel/v2/wear';
import {brandPath, loadBrand} from './branding';
import type {EngineFilm as Film, EngineShot} from './core/scene/film';
import type {Loaded} from './core/scene/World';
import {World} from './core/scene/World';
import type {V3} from './core/physics/ball';
import {resolveConfig} from './engine.config';
import type {Projector} from './Overlay';
import {Overlay, setBrand} from './Overlay';
import {sportOf} from './sports';

const font = async (family: string, file: string, weight: string) => { const f = new FontFace(family, `url(${staticFile(file)})`, {weight}); await f.load(); document.fonts.add(f); };
const load = async (f: Film): Promise<Loaded> => {
  const cfg = resolveConfig(f.engine); sportOf(cfg.sport); const brand = await loadBrand(cfg.client), file = brandPath(cfg.client, brand.logo);
  await Promise.all([...[600, 700, 800].map((w) => font('Barlow Condensed', `padel/fonts/barlow-condensed-${w}.woff2`, String(w))), font('Inter', 'inter.woff2', '100 900')]);
  const [anim, logo] = await Promise.all([loadAnim(f.anim), new THREE.TextureLoader().loadAsync(staticFile(file)), loadRelief()]); logo.colorSpace = THREE.SRGBColorSpace; logo.anisotropy = 16;
  const img = logo.image as {width: number; height: number}; setBrand(brand, file, img.width / img.height); await loadCastTextures(Object.keys(anim.players).map((id) => PLAYERS2[id].character.skin));
  const models: Loaded['models'] = {}, drape = f.anim.replace('padel/', 'padel/cloth/').replace('.anim.json', '');
  await Promise.all(Object.keys(anim.players).map(async (id) => { const b = PLAYERS2[id].body, model: AthleteModel = {glb: `padel/athletes/a4_${b}.glb`, rig: `padel/athletes/a4-${b}.rig.json`, kind: 'a4', frontU: 0.25}, [scene, rig, wear] = await Promise.all([loadGlb(model.glb), loadRig(`padel-${b}`, model.rig), loadWear(id, f.cloth === false ? undefined : drape)]); models[id] = {scene, rig, model, wear}; }));
  return {anim, logo, brand, models};
};
const Stage: React.FC<{film: Film; data: Loaded; W: number; H: number; onWorld: (w: World) => void}> = ({film, data, W, H, onWorld}) => {
  const gl = useThree((s) => s.gl), frame = useCurrentFrame(), now = React.useRef(frame), world = React.useMemo(() => new World(gl, film, resolveConfig(film.engine), data, W, H), [gl, film, data, W, H]);
  React.useEffect(() => { onWorld(world); return () => world.dispose(); }, [world, onWorld]);
  now.current = frame;
  useFrame(() => { const s = world.render(now.current / film.fps, now.current); console.log(`E2ASTATS ${JSON.stringify(s)}`); }, 1);
  return null;
};
export const EngineFilmView: React.FC<{film: Film}> = ({film}) => {
  const {width: W, height: H} = useVideoConfig(), [data, setData] = React.useState<Loaded | null>(null), [world, setWorld] = React.useState<World | null>(null), [h] = React.useState(() => delayRender('engine assets', {timeoutInMilliseconds: 240000}));
  React.useEffect(() => { let on = true; load(film).then((d) => { if (on) setData(d); }, (e) => { console.error(String(e)); throw e; }); return () => { on = false; }; /* eslint-disable-next-line react-hooks/exhaustive-deps */ }, [film.anim]);
  React.useEffect(() => { if (data && (world || film.overlay === false)) continueRender(h); }, [data, world, h, film.overlay]);
  // the tag on the picture asks the same camera as the scene
  const proj = React.useCallback<Projector>((v, p) => { if (!world) return [0, 0]; const s = shotAt(film as never, v) as unknown as EngineShot, k = world.camAt(s, v), c = new THREE.PerspectiveCamera(k.fov, W / H, 0.05, 200), P = (q: V3) => new THREE.Vector3(q[0], q[2], -q[1]); c.position.copy(P(k.pos)); const down = Math.hypot(k.tgt[0] - k.pos[0], k.tgt[1] - k.pos[1]) < 0.02 * Math.abs(k.tgt[2] - k.pos[2]); if (down) c.up.set(0, 0, -1); c.lookAt(P(k.tgt)); if (k.roll) c.rotateZ((k.roll * Math.PI) / 180); c.updateMatrixWorld(true); const q = P(p).project(c); return [((q.x + 1) / 2) * W, ((1 - q.y) / 2) * H]; }, [world, film, W, H]);
  return (
    <AbsoluteFill style={{backgroundColor: '#05080A'}}>
      {data ? <ThreeCanvas width={W} height={H} dpr={1} flat linear gl={{antialias: false, alpha: false, stencil: false, depth: false, powerPreference: 'high-performance'}}><Stage film={film} data={data} W={W} H={H} onWorld={setWorld} /></ThreeCanvas> : null}
      {data && world && film.overlay !== false ? <Overlay film={film} proj={proj} /> : null}
    </AbsoluteFill>
  );
};
