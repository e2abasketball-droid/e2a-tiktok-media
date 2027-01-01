// E2A Graphics Engine V2 · editing layer: one JSON = one finished piece (docs/graphics-engine-v2/EDIT.md).
//   {format, fps, tier, shots: [Gev2Spec + {duration, intel?}], cuts: [{after, type, frames, args}], layers: [{type, t0, t1, args}], audio}
// Times of cuts and layers are seconds of the piece. Two shots live at the same time only while a transition lasts.
import React from 'react';
import * as THREE from 'three';
import {AbsoluteFill, Audio, cancelRender, continueRender, delayRender, Freeze, Img, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Play} from '../../tactical/play.ts';
import {LOGO, LOGO_ASPECT} from '../../brand.ts';
import {ballAt, loadAnim, P3, poseOf} from '../anim';
import {Athlete, loadGlb, loadRelief, loadRig} from '../Athlete';
import {a4Of, loadCastTextures} from '../cast';
import {Gev2Scene} from '../Gev2Scene';
import type {Intel} from '../intel';
import {kitOf} from '../kits';
import {applyCam, camAt, timeAt} from '../World';
import {Compositor} from './compositor';
import type {EditShot, LayerCtx, ShotData} from './ctx';
import {makeShot, safeRect} from './ctx';
import type {FormatName} from './design';
import {DUR, FORMATS, go, INK} from './design';
import {fitShot} from './fit';
import {LAYERS} from './layers';
import type {Cut, Timeline, Trans} from './timeline';
import {layout, progress, ramp, shotAt, transAt} from './timeline';
import type {Side} from './transitions';
import {FRAMES, TRANSITIONS} from './transitions';
import './worldType';

export type EditLayer = {type: string; t0?: number; t1?: number; /** index of the shot it talks about; default: the shot that is seen */ shot?: number; args?: any};
export type EditAudio = {src: string; from?: number; gainDb?: number; fadeIn?: number; fadeOut?: number};
export type EditSpec = {format?: FormatName; fps?: number; /** tier of all shots that do not name one */ tier?: EditShot['tier']; shots: EditShot[]; cuts?: Cut[]; layers?: EditLayer[]; audio?: EditAudio | EditAudio[];
  /** size factor of the whole piece, layout unchanged: 0.5 = quick check at 540 x 960, about three times faster than full size */ px?: number;
  /** draw the safe area (check only) */ guides?: boolean};

const url = (s: string) => (/^(https?:|data:)/.test(s) ? s : staticFile(s));
const json = <T,>(v: T | string | undefined): Promise<T | undefined> => (typeof v === 'string' ? fetch(url(v)).then((r) => { if (!r.ok) throw new Error(`gev2 edit: ${v} -> HTTP ${r.status}`); return r.json() as Promise<T>; }) : Promise.resolve(v));

/** pixels of the piece */
export const sizeOf = (e: EditSpec) => { const f = FORMATS[e.format ?? 'reel'], k = e.px ?? 1; return {width: Math.round((f.w * k) / 2) * 2, height: Math.round((f.h * k) / 2) * 2}; };
export const timelineOf = (e: EditSpec): Timeline => layout(e.shots, e.cuts, e.fps ?? 30, FRAMES);
/** shots as they are rendered: common tier and fps, speed ramps of the cuts written into the time maps */
export const shotsOf = (e: EditSpec): EditShot[] => {
  const s = e.shots.map((x) => ({...x, tier: x.tier ?? e.tier ?? 'PRODUCTION', fps: e.fps ?? 30}) as EditShot);
  for (const c of e.cuts ?? []) if (c.type === 'speedRamp' && c.args?.ramp !== false) {
    const a = s[c.after], b = s[c.after + 1], sec = c.args?.sec ?? 0.45, gain = c.args?.gain ?? 2.6;
    a.time = ramp(a.time, a.duration ?? 5, 'end', sec, gain);
    b.time = ramp(b.time, b.duration ?? 5, 'start', sec, gain);
  }
  return s;
};

/** one athlete in white on black, with the camera of the shot: the silhouette of the playerMask transition */
class Silhouette {
  private made = new Map<string, {scene: THREE.Scene; at: Athlete}>();
  private cam = new THREE.PerspectiveCamera();
  private models = new Map<string, {scene: THREE.Group; rig: any; model: any}>();
  async load(d: ShotData, i: number, id: string) {
    const model = a4Of(id, false), [scene, rig] = await Promise.all([loadGlb(model.glb), loadRig(d.anim.players[id].rig, model.rig), loadRelief(), loadCastTextures()]);
    this.models.set(`${i}|${id}`, {scene, rig, model});
  }
  draw(d: ShotData, i: number, id: string, clip: number, aspect: number) {
    const m = this.models.get(`${i}|${id}`);
    if (!m) return null;
    const key = `${i}|${id}`;
    let v = this.made.get(key);
    if (!v) {
      const at = new Athlete(m.scene, m.rig, d.anim.bones, m.model, {kit: kitOf('white'), num: '0', skin: 0, hair: 0});
      const scene = new THREE.Scene();
      scene.overrideMaterial = new THREE.MeshBasicMaterial({color: '#FFFFFF', side: THREE.DoubleSide});
      scene.add(at.obj);
      at.obj.traverse((o) => { o.frustumCulled = false; });
      v = {scene, at};
      this.made.set(key, v);
    }
    const t = Math.max(0, Math.min(d.anim.duration, timeAt(d.spec.time, clip)));
    v.at.pose(poseOf(d.anim, id, t), d.anim.players[id].sc);
    applyCam(this.cam, camAt(d.spec, d.play, clip), aspect);
    v.scene.updateMatrixWorld(true);
    return {scene: v.scene, camera: this.cam};
  }
}
type Bus = {comp: Compositor; sil: Silhouette; put: (shot: number, frame: number, pic: HTMLCanvasElement | HTMLImageElement) => void};

const loadAll = async (e: EditSpec, shots: EditShot[], bus: Bus, W: number, H: number) => {
  const data = await Promise.all(shots.map(async (spec): Promise<ShotData> => {
    const [anim, play, intel] = await Promise.all([loadAnim(spec.anim), json<Play>(spec.play), json<Intel>(spec.intel)]);
    const d = {spec, anim, play, intel};
    return {...d, spec: fitShot(d, W, H, safeRect(W, H, FORMATS[e.format ?? 'reel'].safe))};
  }));
  const L = new THREE.TextureLoader(), jobs: Promise<unknown>[] = [document.fonts.load('400 100px Anton', 'E2A 0123456789'), document.fonts.load('600 40px Inter', 'E2A'), document.fonts.load('800 40px Inter', 'E2A')];
  const raw = (t: THREE.Texture) => { t.colorSpace = THREE.NoColorSpace; t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false; return t; };
  for (const c of e.cuts ?? []) {
    if (c.type === 'playerMask') jobs.push(bus.sil.load(data[c.after], c.after, c.args?.id ?? 'O1'));
    if (c.type === 'navyCurtain' && c.args?.logo) jobs.push(L.loadAsync(staticFile(LOGO)).then((t) => { bus.comp.logo = {tex: raw(t), asp: LOGO_ASPECT}; }));
    if (c.type === 'woodGrain') jobs.push(L.loadAsync(staticFile('gev2/floor/wood-detail.jpg')).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; bus.comp.wood = raw(t); }));
  }
  await Promise.all(jobs);
  return data;
};

const sideOf = (d: ShotData, i: number, clip: number, W: number, H: number): Side => {
  const s = makeShot(d, i, clip, W, H), uv = (p: [number, number, number]): [number, number] => { const q = s.px(p); return [q.x / W, 1 - q.y / H]; };
  const b = ballAt(d.anim, s.pt), cam = new THREE.PerspectiveCamera(), k = camAt(d.spec, d.play, clip);
  applyCam(cam, k, W / H);
  const dist = new THREE.Vector3(...P3(b)).distanceTo(cam.position), q = s.px(b);
  const el = Math.atan2(k.pos[2] - k.target[2], Math.hypot(k.pos[0] - k.target[0], k.pos[1] - k.target[1]));
  return {uv, ball: q.visible ? {uv: [q.x / W, 1 - q.y / H], r: 0.121 / (dist * 2 * Math.tan((k.fov * Math.PI) / 360) * (W / H))} : undefined, rim: uv([0, 1.575, 3.05]), tilt: Math.max(0.25, Math.sin(Math.max(0, el))),
    player: (id, z = 1.1) => (d.anim.players[id] ? uv(s.at(id, z)) : undefined)};
};

const Mixer: React.FC<{bus: Bus; tl: Timeline; data: ShotData[]; tr?: Trans}> = ({bus, tl, data, tr}) => {
  const frame = useCurrentFrame(), {width: W, height: H} = useVideoConfig(), host = React.useRef<HTMLDivElement>(null);
  React.useLayoutEffect(() => { host.current?.appendChild(bus.comp.canvas); }, [bus]);
  React.useLayoutEffect(() => {
    if (!tr) return;
    const h = delayRender(`gev2 transition ${tr.type}, frame ${frame}`, {timeoutInMilliseconds: 180000}), a = tl.slots[tr.i], b = tl.slots[tr.i + 1], p = progress(tr, frame);
    const ca = (frame - a.from) / tl.fps, cb = (frame - b.from) / tl.fps;
    bus.comp.maskScene = (id) => bus.sil.draw(data[tr.i], tr.i, id, TRANSITIONS[tr.type]?.freeze ? (tr.from - a.from) / tl.fps : ca, W / H);
    bus.comp.expect({frame, frameA: TRANSITIONS[tr.type]?.freeze ? tr.from : frame, type: tr.type, p, dp: 1 / (tr.n + 1), done: () => continueRender(h),
      set: (tex) => TRANSITIONS[tr.type].set?.({W, H, p, a: sideOf(data[tr.i], tr.i, ca, W, H), b: sideOf(data[tr.i + 1], tr.i + 1, cb, W, H), ...tex}, tr.args) ?? {}});
    return () => continueRender(h);
  }, [frame, tr, tl, data, bus, W, H]);
  return <div ref={host} style={{position: 'absolute', inset: 0, visibility: tr ? 'visible' : 'hidden'}} />;
};

/** still: 'navy' = the ground of the brand as a picture (under a closing card nothing is rendered in 3D) */
const Ground: React.FC<{onFrame: (pic: HTMLCanvasElement, frame: number) => void}> = ({onFrame}) => {
  const frame = useCurrentFrame(), {width: W, height: H} = useVideoConfig(), ref = React.useRef<HTMLCanvasElement>(null);
  React.useEffect(() => {
    const g = ref.current?.getContext('2d');
    if (!g) return;
    const r = g.createRadialGradient(W / 2, H * 0.42, 0, W / 2, H * 0.42, H * 0.7);
    r.addColorStop(0, '#15305F'); r.addColorStop(0.46, INK.navy); r.addColorStop(1, INK.night);
    g.fillStyle = r; g.fillRect(0, 0, W, H);
    onFrame(ref.current!, frame);
  }, [frame, W, H, onFrame]);
  return <canvas ref={ref} width={W} height={H} style={{position: 'absolute', inset: 0}} />;
};
/** a finished picture instead of the 3D render: design work, covers, tests */
const Still: React.FC<{src: string; onFrame: (pic: HTMLImageElement, frame: number) => void}> = ({src, onFrame}) => {
  const frame = useCurrentFrame(), ref = React.useRef<HTMLImageElement>(null), [ready, setReady] = React.useState(false);
  React.useEffect(() => { if (ready && ref.current) onFrame(ref.current, frame); }, [ready, frame, onFrame]);
  return <Img ref={ref} src={url(src)} onLoad={() => setReady(true)} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover'}} />;
};

/** a moving picture made elsewhere: old engine, path-traced hold, plates. One file per frame, so every tab shows the same frame */
const Frames: React.FC<{spec: EditShot; onFrame: (pic: HTMLCanvasElement, frame: number) => void}> = ({spec, onFrame}) => {
  const frame = useCurrentFrame(), {width: W, height: H} = useVideoConfig(), ref = React.useRef<HTMLCanvasElement>(null);
  React.useLayoutEffect(() => {
    const k = Math.max(0, Math.min((spec.stillN ?? 1e9) - 1, Math.floor(frame * (spec.stillStep ?? 1) + 1e-6))), u = url(spec.still!.replace(/#+/, (m) => String((spec.stillFrom ?? 0) + k).padStart(m.length, '0')));
    const h = delayRender(`gev2 edit: picture ${u}`, {timeoutInMilliseconds: 60000}), im = new Image();
    let on = true;
    im.onload = () => {
      const g = ref.current?.getContext('2d');
      if (on && g) { const z = Math.max(W / im.width, H / im.height), w = im.width * z, q = im.height * z; g.imageSmoothingQuality = 'high'; g.drawImage(im, (W - w) / 2, (H - q) / 2, w, q); onFrame(ref.current!, frame); }
      continueRender(h);
    };
    im.onerror = () => cancelRender(new Error(`gev2 edit: picture ${u} not found (stillN = number of files)`));
    im.src = u;
    return () => { on = false; continueRender(h); };
  }, [frame, spec.still, spec.stillFrom, spec.stillStep, spec.stillN, W, H, onFrame]);
  return <canvas ref={ref} width={W} height={H} style={{position: 'absolute', inset: 0}} />;
};

const Layer: React.FC<{l: EditLayer; tl: Timeline; data: ShotData[]; safe: LayerCtx['safe']; W: number; H: number}> = ({l, tl, data, safe, W, H}) => {
  const frame = useCurrentFrame(), {fps} = useVideoConfig(), t = frame / fps, t0 = l.t0 ?? 0, t1 = l.t1 ?? tl.total / fps;
  if (t < t0 - 1e-6 || t >= t1 - 1e-6) return null;
  const C = LAYERS[l.type];
  if (!C) throw new Error(`gev2 edit: unknown layer "${l.type}" (known: ${Object.keys(LAYERS).join(', ')})`);
  const i = l.shot ?? shotAt(tl, frame), clip = (frame - tl.slots[i].from) / fps;
  const c: LayerCtx = {t, since: t - t0, left: t1 - t, dur: t1 - t0, k: l.t1 === undefined ? 1 : 1 - go(t, t1 - DUR.out, DUR.out - 1 / fps, 'in'), W, H, u: Math.min(W, H) / 1080, safe, shot: makeShot(data[i], i, clip, W, H), fps};
  return <C a={l.args ?? {}} c={c} />;
};

export const Gev2Edit: React.FC<EditSpec> = (e) => {
  const frame = useCurrentFrame(), {width: W, height: H, fps, durationInFrames} = useVideoConfig();
  const tl = React.useMemo(() => timelineOf(e), [e.shots, e.cuts, e.fps]);
  const shots = React.useMemo(() => shotsOf(e), [e.shots, e.cuts, e.fps, e.tier]);
  const bus = React.useMemo<Bus>(() => {
    const comp = new Compositor(W, H);
    return {comp, sil: new Silhouette(), put: (shot, f, pic) => {
      const t = transAt(tl, f);
      if (!t || (t.i !== shot && t.i + 1 !== shot)) return;
      comp.put(t.i === shot ? 'A' : 'B', f, pic);
    }};
  }, [tl, W, H]);
  const [data, setData] = React.useState<ShotData[] | null>(null);
  const [h] = React.useState(() => delayRender('gev2 edit: data', {timeoutInMilliseconds: 180000}));
  React.useEffect(() => { let on = true; loadAll(e, shots, bus, W, H).then((d) => { if (on) setData(d); }, (x) => { throw x; }); return () => { on = false; }; }, [shots, bus]);
  React.useEffect(() => { if (data) continueRender(h); }, [data, h]);
  const hand = React.useMemo(() => tl.slots.map((s) => (pic: HTMLCanvasElement | HTMLImageElement, f: number) => bus.put(s.i, s.from + f, pic)), [tl, bus]);
  // opt-in (Zone Busters 17): `safeRight` = a wider strip kept free on the right of the WHOLE picture for the layers (subtitles, titles, logo), e.g. 0.15 = 15 %
  const F = FORMATS[e.format ?? 'reel'], sr = Number((e as any).safeRight ?? 0), safe = safeRect(F.w, F.h, sr > 0 ? {...F.safe, right: Math.max(F.safe.right, sr), rightLow: Math.max(F.safe.rightLow, sr)} : F.safe), tr = transAt(tl, frame);
  // V3 two passes (opt-in): pass 'overlay' = only the layers, on a transparent picture (PNG frames), to lay over a 'plate' render of the same edit without
  // layers: a new title then costs seconds instead of a new 3D render (tools/gev2/pieces/overlay.sh)
  const only = (e as any).pass === 'overlay';
  if (!data) return <AbsoluteFill style={{backgroundColor: only ? 'transparent' : '#04070F'}} />;
  return (
    <AbsoluteFill style={{backgroundColor: only ? 'transparent' : '#04070F', overflow: 'hidden'}}>
      {only ? null : tl.slots.map((s) => { const z = tl.trans.find((t) => t.i === s.i && TRANSITIONS[t.type]?.freeze), at = z ? z.from - s.from : 0; return (
        <Sequence key={s.i} from={s.from} durationInFrames={s.n} layout="none">
          <Freeze frame={at} active={(f) => !!z && f >= at}><AbsoluteFill>{data[s.i].spec.still === 'navy' ? <Ground onFrame={hand[s.i]} /> : data[s.i].spec.still?.includes('##') ? <Frames spec={data[s.i].spec} onFrame={hand[s.i]} /> : data[s.i].spec.still ? <Still src={data[s.i].spec.still!} onFrame={hand[s.i]} /> : <Gev2Scene spec={data[s.i].spec} onFrame={hand[s.i]} />}</AbsoluteFill></Freeze>
        </Sequence>
      ); })}
      {only ? null : <Mixer bus={bus} tl={tl} data={data} tr={tr} />}
      {/* titles are always laid out at the full size of the format; a smaller piece (px) is the same picture, scaled */}
      <div style={{position: 'absolute', left: 0, top: 0, width: F.w, height: F.h, transform: W === F.w ? undefined : `scale(${W / F.w})`, transformOrigin: '0 0'}}>
        {(e.layers ?? []).map((l, i) => <Layer key={i} l={l} tl={tl} data={data} safe={safe} W={F.w} H={F.h} />)}
        {e.guides ? <div style={{position: 'absolute', left: safe.x0, top: safe.y0, width: safe.x1 - safe.x0, height: safe.y1 - safe.y0, outline: '3px dashed rgba(255,255,255,.7)'}} /> : null}
      </div>
      {([] as EditAudio[]).concat(e.audio ?? []).map((a, i) => {
        const g = 10 ** ((a.gainDb ?? 0) / 20), fi = (a.fadeIn ?? 0.05) * fps, fo = (a.fadeOut ?? 0.4) * fps;
        return <Audio key={i} src={url(a.src)} trimBefore={Math.round((a.from ?? 0) * fps)} volume={(f) => g * Math.min(interpolate(f, [0, Math.max(1, fi)], [0, 1], {extrapolateRight: 'clamp'}), interpolate(f, [durationInFrames - Math.max(1, fo), durationInFrames], [1, 0], {extrapolateLeft: 'clamp'}))} />;
      })}
    </AbsoluteFill>
  );
};
