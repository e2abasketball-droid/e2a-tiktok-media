// E2A Graphics Engine V2 / Cycles: writes the world of one Gev2Spec as plain data for Blender. Runs in the browser because the kits,
// the LED boards, the lettering and the floor projection layer are painted on 2D canvases. Everything comes from the modules of the
// render core (World, Arena, Court, kits, lights, cast, styles): no second copy of a number, so both pictures show the same world.
// No WebGL is used. Started by export.mjs.
import * as THREE from 'three';
import {Arena, ARENAS, loadArenaTextures} from '../../../template/src/gev2/Arena';
import {ballAt, loadAnim, poseOf} from '../../../template/src/gev2/anim';
import {netKnots, netCords, netResponse, NET} from '../../../template/src/gev2/ball/net';
import {a4Of, CHARACTERS, extrasOf, hairOf, ownHair} from '../../../template/src/gev2/cast';
import {Court, floorColor} from '../../../template/src/gev2/Court';
import {FLOOR, makeCtx, paintFloor} from '../../../template/src/gev2/floorLayer';
import {jerseyTexture, kitOf, shortsTexture} from '../../../template/src/gev2/kits';
import {lightOf} from '../../../template/src/gev2/lights';
import {GRADES, TIERS} from '../../../template/src/gev2/post';
import {styleOf} from '../../../template/src/gev2/styles';
import {applyCam, camAt, clockAt, defaultNum, housed, houseAt, timeAt, World} from '../../../template/src/gev2/World';
import type {Gev2Spec, V3} from '../../../template/src/gev2/World';

const post = (name: string, body: BodyInit) => fetch(`/out/${name}`, {method: 'POST', body});
const png = async (name: string, c: HTMLCanvasElement) => { await post(name, await new Promise<Blob>((r) => c.toBlob((b) => r(b!), 'image/png'))); return name; };
const rgb = (c: THREE.Color) => [c.r, c.g, c.b];

/** arena group -> one float buffer + an index (positions in PLAY space: x, -z, y) */
const dumpArena = async (g: THREE.Group) => {
  const parts: Float32Array[] = [], meshes: any[] = [], maps = new Map<unknown, string>();
  let n = 0;
  const put = (a: ArrayLike<number>) => { const f = Float32Array.from(a as any), at = n; parts.push(f); n += f.length; return [at, f.length]; };
  const textures: Promise<unknown>[] = [];
  g.updateMatrixWorld(true);
  g.traverse((o) => {
    const m = o as THREE.InstancedMesh;
    if (!m.isMesh) return;
    const mt = m.material as THREE.MeshStandardMaterial & {isShaderMaterial?: boolean};
    if (mt.isShaderMaterial) return; // sky and beams: the world shader and the haze of the finishing pass stand for them
    const G = m.geometry, P = G.attributes.position, key = (mt.customProgramCacheKey?.() ?? '').split('|')[1] ?? '';
    const e: any = {key, type: mt.type, color: mt.color ? rgb(mt.color) : [1, 1, 1], rough: mt.roughness ?? 1, metal: mt.metalness ?? 0, opacity: mt.transparent ? mt.opacity : 1, v: put(P.array), mirror: (m.layers.mask & 2) > 0};
    if (G.index) e.i = put(G.index.array);
    const map = mt.map as THREE.Texture | null;
    if (map && G.attributes.uv) {
      const im = map.image as HTMLCanvasElement;
      if (im?.toDataURL) {
        if (!maps.has(im)) { const f = `map${maps.size}.png`; maps.set(im, f); textures.push(png(f, im)); }
        e.map = maps.get(im);
        const U = G.attributes.uv, uv = new Float32Array(U.count * 2);
        for (let i = 0; i < U.count; i++) { uv[2 * i] = U.getX(i) * map.repeat.x + map.offset.x; uv[2 * i + 1] = U.getY(i) * map.repeat.y + map.offset.y; }
        e.uv = put(uv);
        e.scroll = map.wrapS === THREE.RepeatWrapping && map.repeat.x !== 1 ? 0.022 : 0;
      }
    }
    if (G.attributes.part) { e.part = put(G.attributes.part.array); e.colors = [0, 1, 2, 3].map((k) => put(G.attributes[`i${k}`].array)); }
    if (m.isInstancedMesh) {
      const M = new THREE.Matrix4(), all = new Float32Array(m.count * 16);
      for (let i = 0; i < m.count; i++) { m.getMatrixAt(i, M); M.premultiply(m.matrixWorld).toArray(all, i * 16); }
      e.inst = put(all);
      e.count = m.count;
    } else e.inst = put(m.matrixWorld.elements), e.count = 1;
    meshes.push(e);
  });
  const all = new Float32Array(n);
  let at = 0;
  for (const p of parts) { all.set(p, at); at += p.length; }
  await Promise.all(textures);
  await post('arena.bin', new Blob([all.buffer]));
  return meshes;
};

const main = async () => {
  const req = await (await fetch('/request.json')).json() as {spec: Gev2Spec; frames: number[]; shutter?: number};
  const {spec} = req, fps = spec.fps ?? 30, W = spec.width ?? 1080, H = spec.height ?? 1920;
  for (const [f, u] of [['Anton', 'anton.woff2'], ['Inter', 'inter.woff2']]) document.fonts.add(await new FontFace(f, `url(/pub/${u})`).load());
  await loadArenaTextures();
  const anim = await loadAnim(spec.anim), play: any = typeof spec.play === 'string' ? await (await fetch(`/pub/${spec.play}`)).json() : spec.play;
  const style = styleOf(spec.style ?? 'signatureV2', spec.overrides), clip0 = req.frames[0] / fps, light = housed(lightOf(style.light), spec.house, clip0), grade0 = typeof style.grade === 'string' ? GRADES[style.grade] : style.grade;
  const grade = spec.house?.length ? {...grade0, exposure: grade0.exposure * 2 ** houseAt(spec.house, clip0).ev} : grade0;      // house lights and iris of the first frame
  // World without a renderer: the ball orientation, the events and the focus come from its own methods
  const w: any = Object.create(World.prototype);
  Object.assign(w, {spec, anim, play, style, camera: new THREE.PerspectiveCamera(), ball: new THREE.Object3D()});
  const ev = (anim.extra as any)?.ball?.events ?? [], mk = ev.find((e: any) => e.k === 'make')?.t;
  const pool = {...light.pool, c: light.pool.c ?? ([0, 5.2] as [number, number])};
  const court = new Court(style.court, pool);
  const shutter = req.shutter ?? TIERS.CINEMATIC_GL.shutter, span = shutter / fps; // share of the frame time: 0.5 = film, 0.12 at 24 fps = 1/200 s, sports photograph
  const at = (clip: number) => {
    const t = Math.max(0, Math.min(anim.duration, timeAt(spec.time, clip))), k = camAt(spec, play, clip), b = ballAt(anim, t);
    applyCam(w.camera, k, W / H);
    w.ball.position.set(b[0], b[2], -b[1]);
    w.spin(t, b);
    const q = w.ball.quaternion;
    return {clip, t, cam: {pos: k.pos, target: k.target, up: k.up, fov: k.fov, roll: k.roll ?? 0}, focus: w.focusAt(clip, t, k), ball: b, ballQ: [q.x, -q.z, q.y, q.w], net: netKnots(t, netResponse(t, b, ev)), k};
  };
  const ac = typeof style.arena === 'string' ? ARENAS[style.arena] : style.arena;
  const first = at(req.frames[0] / fps);
  const arena = new Arena(ac, {crowdLight: light.crowd, crowdRim: light.crowdRim, beams: 0, beamColor: '#FFFFFF', density: style.crowd ?? 1, focus: pool.c});
  arena.setNet(first.t, first.ball, ev);
  arena.update({t: first.t, clip: first.clip + (spec.boards ?? 0), cam: new THREE.Vector3(first.cam.pos[0], first.cam.pos[2], -first.cam.pos[1]), make: mk});
  arena.setClock(clockAt(spec.shotClock ?? (spec.play as any)?.gev2?.shotClock ?? (spec.play as any)?.shotClock, first.t, mk));
  const net = (arena as any).net as THREE.Object3D; // the cords are built in Blender from the knots of every frame
  net.removeFromParent();
  const meshes = await dumpArena(arena.group);
  // control points for the camera check: the pixel three.js gives to feet, ball, ring, lines and board corners
  const probes = (f: ReturnType<typeof at>) => {
    applyCam(w.camera, f.k, W / H);
    const v = new THREE.Vector3(), px = (p: V3) => { v.set(p[0], p[2], -p[1]).project(w.camera); return [(v.x * 0.5 + 0.5) * W, (0.5 - v.y * 0.5) * H, v.z]; };
    const pts: [string, V3][] = [['ball', f.ball as V3], ['ringF', [0, 1.575 + 0.225, 3.05]], ['ringL', [-0.225, 1.575, 3.05]], ['boardTL', [-0.9, 1.2, 3.95]], ['boardBR', [0.9, 1.2, 2.9]], ['keyL', [-2.45, 5.8, 0]], ['keyR', [2.45, 5.8, 0]], ['cornerL', [-7.5, 0, 0]], ['cornerR', [7.5, 0, 0]]];
    for (const id of Object.keys(anim.players)) { const s = poseOf(anim, id, f.t).feet; pts.push([`${id}.L`, [s[0], s[1], s[2]]], [`${id}.R`, [s[4], s[5], s[6]]]); }
    return pts.map(([n, p]) => ({n, p, px: px(p)}));
  };
  const frames: any[] = [];
  for (const n of req.frames) {
    const c = n / fps, f = at(c);
    let floor: string | null = null;
    if (spec.floor?.length) {
      const k = f.k, yaw = (Math.atan2(k.target[0] - k.pos[0], k.pos[1] - k.target[1]) * 180) / Math.PI;
      if (paintFloor(court.g, spec.floor, makeCtx({t: f.t, clip: c, play, anim, pal: style.palette, yaw}))) floor = await png(`floor${String(n).padStart(4, '0')}.png`, court.canvas);
    }
    const strip = (x: any) => { const {k: _, ...r} = x; return r; };
    frames.push({frame: n, ...strip(f), sub: [strip(at(c - span / 2)), strip(at(c + span / 2))], floor, probes: probes(f)});
  }
  const players: any = {};
  for (const [id, p] of Object.entries(anim.players)) {
    const o = spec.players?.[id] ?? {}, m = o.model ?? a4Of(id), ch = o.character ?? CHARACTERS[id], kit = kitOf(o.kit ?? style.kits[p.team]), num = o.num ?? defaultNum(id);
    if (o.hide) continue;
    players[id] = {team: p.team, sc: p.sc, glb: m.glb, rig: m.rig, extrasGlb: m.extras, extras: extrasOf(ch, m.glb), character: ch, ownHair: ownHair(ch, m.glb), hair: hairOf(ch), kit, num,
      jersey: await png(`jersey_${id}.png`, jerseyTexture(kit, num, m.frontU ?? 0.25, 'a4').image as HTMLCanvasElement), shorts: await png(`shorts_${id}.png`, shortsTexture(kit).image as HTMLCanvasElement)};
  }
  const cu: any = {};
  for (const [k, u] of Object.entries(court.u)) { const v = u.value; if (typeof v === 'number') cu[k] = v; else if (v?.isColor) cu[k] = rgb(v); else if (v?.isVector2 || v?.isVector3 || v?.isVector4) cu[k] = v.toArray(); }
  if (style.court.word) cu.word = await png('word.png', court.u.uWord.value.image);
  await post('scene.json', JSON.stringify({schema: 'e2a.cycles/v1', width: W, height: H, fps, shutter, spec: {...spec, play: play?.id ?? null}, anim: spec.anim, style: {name: style.name, dof: style.dof ?? null, stands: style.stands ?? null}, court: cu, floorRect: FLOOR,
    floorMean: rgb(floorColor(style.court)), arena: {cfg: ac, bg: rgb(new THREE.Color(ac.bg)), bgTop: rgb(new THREE.Color((ac as any).bgTop ?? ac.bg)), meshes}, light, grade, net: {cords: netCords(), radius: NET.cord * 0.62}, players, frames}));
  await fetch('/done', {method: 'POST'});
};
main().catch((e) => fetch('/error', {method: 'POST', body: String(e?.stack ?? e)}));
