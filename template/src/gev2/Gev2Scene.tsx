// E2A Graphics Engine V2: React entry of one shot. Loads everything the spec needs, holds the frame, then mounts one canvas whose
// frame is rendered by World (own pipeline). React overlays can be drawn on top with projector() (World.ts).
import React from 'react';
import * as THREE from 'three';
import {ThreeCanvas} from '@remotion/three';
import {useFrame, useThree} from '@react-three/fiber';
import {AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Play} from '../tactical/play.ts';
import '../theme';
import {loadAnim} from './anim';
import {loadGlb, loadRelief, loadRig, MODELS} from './Athlete';
import {loadArenaTextures} from './Arena';
import {a4Of, CHARACTERS, extrasOf, loadCastTextures} from './cast';
import {loadCourtTextures} from './Court';
import {setBrand} from './brandTheme';
import type {Gev2Spec, Loaded} from './World';
import {World} from './World';

const urlOf = (s: string) => (s.startsWith('http') ? s : staticFile(s));
const load = async (s: Gev2Spec): Promise<Loaded> => {
  setBrand(s.brand);                                         // the house of this picture (brandTheme.ts); textures that carry the brand follow it
  const [anim, play] = await Promise.all([loadAnim(s.anim), typeof s.play === 'string' ? fetch(urlOf(s.play)).then((r) => r.json() as Promise<Play>) : Promise.resolve(s.play), loadRelief(), loadCourtTextures(), loadArenaTextures(),
    document.fonts.load('400 100px Anton', 'E2A 0123456789'), document.fonts.load('700 40px Inter', 'E2A')]);
  const models: Loaded['models'] = {}, a4 = (s.cast ?? 'a4') === 'a4';
  if (a4) await loadCastTextures(Object.keys(anim.players).map((id) => (s.players?.[id]?.character ?? CHARACTERS[id])?.skin));
  await Promise.all(Object.values(anim.players).map(async (p) => {
    const base = p.rig.replace(/\.rig\.json$/, '');
    const model = s.players?.[p.id]?.model ?? (a4 ? a4Of(p.id, s.tier === 'DEVELOPMENT') : MODELS[p.rig]) ?? {glb: `${base}.glb`, rig: `${base}.rig.json`};
    const ch = model.kind === 'a4' ? s.players?.[p.id]?.character ?? CHARACTERS[p.id] : undefined;
    const [scene, rig, extras] = await Promise.all([loadGlb(model.glb), loadRig(p.rig, model.rig), model.extras && extrasOf(ch, model.glb).length ? loadGlb(model.extras) : undefined]);
    models[p.id] = {scene, rig, model, extras};
  }));
  return {anim, play, models};
};

const Stage: React.FC<{spec: Gev2Spec; data: Loaded; W: number; H: number; onWorld?: (w: World) => void; onFrame?: OnFrame}> = ({spec, data, W, H, onFrame}) => {
  const gl = useThree((s) => s.gl);
  const frame = useCurrentFrame(), {fps} = useVideoConfig();
  const world = React.useMemo(() => new World(gl, {...spec, fps}, data, W, H), [gl, spec, data, W, H, fps]);
  React.useEffect(() => () => world.dispose(), [world]);
  const now = React.useRef({frame, fps});
  now.current = {frame, fps};
  useFrame(() => {
    const t0 = performance.now();
    world.render(now.current.frame / now.current.fps, now.current.frame);
    onFrame?.(gl.domElement, now.current.frame);
    if ((globalThis as any).__gev2log) console.log(`gev2 frame ${now.current.frame} cpu ${(performance.now() - t0).toFixed(0)} ms calls ${gl.info.render.calls} tris ${gl.info.render.triangles}`);
  }, 1);
  return null;
};

/** onFrame: the finished picture of a frame, valid only inside the call (the editing layer mixes two scenes in a transition) */
export type OnFrame = (canvas: HTMLCanvasElement, frame: number) => void;
export const Gev2Scene: React.FC<{spec: Gev2Spec; children?: React.ReactNode; onFrame?: OnFrame}> = ({spec, children, onFrame}) => {
  const {width: W, height: H} = useVideoConfig();
  const [data, setData] = React.useState<Loaded | null>(null);
  const [h] = React.useState(() => delayRender('gev2 assets', {timeoutInMilliseconds: 180000}));
  React.useEffect(() => {
    let on = true;
    load(spec).then((d) => { if (on) setData(d); }, (e) => { throw e; });
    return () => { on = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [spec.anim, typeof spec.play === 'string' ? spec.play : spec.play?.id]);
  React.useEffect(() => { if (data) continueRender(h); }, [data, h]);
  return (
    <AbsoluteFill style={{backgroundColor: '#04070F'}}>
      {data ? (
        <ThreeCanvas width={W} height={H} dpr={1} flat linear gl={{antialias: false, alpha: false, stencil: false, depth: false, powerPreference: 'high-performance'}}>
          <Stage spec={spec} data={data} W={W} H={H} onFrame={onFrame} />
        </ThreeCanvas>
      ) : null}
      {children}
    </AbsoluteFill>
  );
};
void THREE;
