// E2A FOOTBALL — FB-20261204 "Body orientation and first touch under pressure" (no voice, English text).
// One generic segment engine: each segment shows one or two scenario views (full / top-bottom / left-right
// split), maps video time -> scenario time (slow-downs are explicit keys, never hidden cuts), and draws pitch
// graphics computed from the REAL positions of the motion system at that instant.
import React from 'react';
import {AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {BODY, DISPLAY, GOLD, NAVY, RED, WHITE} from '../brand';
import {KineticTitle, LogoBug, SAFE, Signature, Stamp, Tag} from '../screen';
import type {V2, V3, World} from './motion';
import {coverShadow, makeWorld, pathAt} from './motion';
import type {Cam, GItem} from './render3d';
import {SceneView} from './render3d';
import {GEOM, SCENARIOS} from './scenarios/bodyOrientation';
import '../brand';

type ScKey = keyof typeof SCENARIOS;
type CamFn = (w: World, t: number) => Cam;
type View = {sc: ScKey; cam: CamFn; gfx?: (w: World, t: number) => GItem[]; label?: [string, string]; labelTone?: 'red' | 'green' | 'white'};
type Text =
  | {type: 'title'; from: number; to: number; lines: string[]; gold?: number[]; sub?: string; y?: number; size?: number; align?: 'left' | 'center'}
  | {type: 'stamp'; from: number; to: number; text: string; tone?: 'gold' | 'white' | 'red'; y?: number}
  | {type: 'tag'; from: number; to: number; text: string; icon?: 'pause' | 'replay' | 'slow'}
  | {type: 'note'; from: number; to: number; text: string; y?: number}
  | {type: 'sig'; from: number; to: number};
export type Segment = {name: string; from: number; to: number; remap: [number, number][]; layout: 'full' | 'tb' | 'lr'; views: View[]};
export type BOEpisode = {id: string; duration: number; segments: Segment[]; texts: Text[]; music?: {src: string; volume: number}};

const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const remapAt = (r: [number, number][], lt: number) => {
  if (lt <= r[0][0]) return r[0][1];
  for (let i = 0; i < r.length - 1; i++) {
    const [a, pa] = r[i];
    const [b, pb] = r[i + 1];
    if (lt <= b) return pa + ((pb - pa) * (lt - a)) / Math.max(1e-6, b - a);
  }
  return r[r.length - 1][1];
};
const at = (p: V2, deg: number, d: number): V2 => [p[0] + Math.cos((deg * Math.PI) / 180) * d, p[1] + Math.sin((deg * Math.PI) / 180) * d];

// ------------------------------------------------------------------ cameras (all derived from the scene, never from the edit)
/** smoothed position of an actor (box average over +-0.4 s of the authored path) */
const follow = (w: World, id: string, t: number): V2 => {
  const a = w.sc.actors.find((x) => x.id === id)!;
  let x = 0;
  let y = 0;
  for (let k = -4; k <= 4; k++) {
    const p = pathAt(a.path, t + k * 0.1);
    x += p[0] / 9;
    y += p[1] / 9;
  }
  return [x, y];
};
/** elevated tactical camera: behind our right side, high, looking up the pitch (forward = up the screen) */
export const camTactical =
  (dist = 17, height = 15, fov = 44, bearing = 205, lead: V2 = [3.2, 0.6]): CamFn =>
  (w, t) => {
    const f = follow(w, 'RB', t);
    const tgt: V2 = [f[0] + lead[0], f[1] + lead[1]];
    const p = at(tgt, bearing, dist);
    return {pos: [p[0], p[1], height], target: [tgt[0], tgt[1], 0], fov};
  };
/** auto-framed tactical camera: frames the REAL (time-smoothed) positions of `ids` + the ball.
 *  bearing = where the camera stands, seen from the action (deg); elev = look-down angle (deg). */
export const camAuto =
  (ids: string[], o: {bearing?: number; elev?: number; fov?: number; margin?: number; aspect?: number; minDist?: number; ball?: boolean; ballFrom?: number; lead?: number; extra?: V2[]} = {}): CamFn =>
  (w, t) => {
    const bearing = ((o.bearing ?? 200) * Math.PI) / 180;
    const elev = ((o.elev ?? 52) * Math.PI) / 180;
    const fov = o.fov ?? 40;
    const aspect = o.aspect ?? 1080 / 1920;
    const vd: V2 = [-Math.cos(bearing), -Math.sin(bearing)]; // horizontal viewing direction
    const side: V2 = [-vd[1], vd[0]];
    let P = [0, 0, 0];
    let Tg = [0, 0];
    const S = 9;
    for (let k = 0; k < S; k++) {
      const tt = t + (k - (S - 1) / 2) * 0.12;
      const pts: V2[] = ids.map((id) => w.pos(id, tt));
      if (o.ball !== false && tt >= (o.ballFrom ?? 2.3)) {
        const b = w.ball(Math.max(0, tt)).pos;
        pts.push([b[0], b[1]]);
      }
      pts.push(...(o.extra ?? []));
      let a0 = 1e9, a1 = -1e9, s0 = 1e9, s1 = -1e9;
      for (const p of pts) {
        const a = p[0] * vd[0] + p[1] * vd[1];
        const sd = p[0] * side[0] + p[1] * side[1];
        a0 = Math.min(a0, a);
        a1 = Math.max(a1, a);
        s0 = Math.min(s0, sd);
        s1 = Math.max(s1, sd);
      }
      const m = o.margin ?? 1.35;
      const vf = (fov * Math.PI) / 180;
      const hf = 2 * Math.atan(Math.tan(vf / 2) * aspect);
      const dLat = ((s1 - s0) * m + 4) / (2 * Math.tan(hf / 2));
      // the action must fit the free band between the titles (top) and the platform UI (bottom): ~50 % of the height
      const dDep = ((a1 - a0) * Math.sin(elev) * m + 3) / (0.5 * 2 * Math.tan(vf / 2));
      const d = Math.max(o.minDist ?? 12, dLat, dDep);
      const ca = (a0 + a1) / 2;
      const cs = (s0 + s1) / 2;
      // lead: aim a little beyond the action so it sits below the titles (forward = down the frame centre)
      const c: V2 = [vd[0] * (ca + (o.lead ?? 1.2)) + side[0] * cs, vd[1] * (ca + (o.lead ?? 1.2)) + side[1] * cs];
      P = [P[0] + (c[0] - vd[0] * d * Math.cos(elev)) / S, P[1] + (c[1] - vd[1] * d * Math.cos(elev)) / S, P[2] + (d * Math.sin(elev)) / S];
      Tg = [Tg[0] + c[0] / S, Tg[1] + c[1] / S];
    }
    return {pos: [P[0], P[1], P[2]], target: [Tg[0], Tg[1], 0], fov};
  };
/** fixed tactical camera (split screens: identical perspective, scale and direction on both sides) */
export const camFixed =
  (tgt: V2, bearing: number, dist: number, height: number, fov: number): CamFn =>
  () => {
    const p = at(tgt, bearing, dist);
    return {pos: [p[0], p[1], height], target: [tgt[0], tgt[1], 0], fov};
  };
/** close three-quarter camera on the reception point (identical for the closed and the open version) */
export const camThreeQ: CamFn = () => {
  const R = GEOM.R;
  // from the passer's side, perpendicular to the winger's pressing line: the closed shape is seen from the
  // front, the open shape in profile, and the winger never passes between the camera and the full-back
  const tgt: V2 = at(R, 25, 0.7);
  const p = at(R, 112, 6.8);
  return {pos: [p[0], p[1], 2.3], target: [tgt[0], tgt[1], 0.75], fov: 36};
};
/** detail camera at the first touch: low, close, on the feet */
export const camDetail =
  (bearing = 75, dist = 4.8, h = 1.35): CamFn =>
  (w, t) => {
    const b = w.ball(Math.min(t, GEOM.T_RECV + 0.25)).pos;
    const R = GEOM.R;
    const tgt: V2 = [R[0] * 0.55 + b[0] * 0.45, R[1] * 0.55 + b[1] * 0.45];
    const p = at(tgt, bearing, dist);
    return {pos: [p[0], p[1], h], target: [tgt[0], tgt[1], 0.55], fov: 40};
  };

// ------------------------------------------------------------------ graphics helpers (real positions only)
const pos = (w: World, id: string, t: number) => w.pos(id, t);
const fade = (t: number, t0: number, d = 0.25) => clamp((t - t0) / d);
/** ball path between two scenario times, as drawn so far (the arrow never runs ahead of the ball) */
const ballPath = (w: World, t0: number, t1: number, n = 24): V2[] => {
  const pts: V2[] = [];
  for (let i = 0; i <= n; i++) {
    const b = w.ball(t0 + ((t1 - t0) * i) / n).pos;
    pts.push([b[0], b[1]]);
  }
  return pts;
};
const trail = (w: World, id: string, t0: number, t1: number, n = 20): V2[] => {
  const pts: V2[] = [];
  for (let i = 0; i <= n; i++) pts.push(pos(w, id, t0 + ((t1 - t0) * i) / n));
  return pts;
};
/** cover shadow of the winger as seen from the ball, from his position at time t */
const shadowNow = (w: World, t: number, a: number): GItem => {
  const b = w.ball(Math.max(t, GEOM.T_RECV - 0.4)).pos;
  return {kind: 'poly', pts: coverShadow([b[0], b[1]], pos(w, 'LW', t), 0.55, 12), tone: 'red', a};
};
/** pressure path: the winger's real run so far */
const pressure = (w: World, t: number, from = 1.0): GItem[] => (t > from + 0.1 ? [{kind: 'arrow', pts: trail(w, 'LW', from, t), tone: 'red', w: 0.26, a: 0.85}] : []);
/** simplified field of view: +-55 deg around the real head direction */
const vision = (w: World, t: number): GItem => {
  const p = w.pose.RB(t);
  return {kind: 'wedge', at: [p.pelvis[0], p.pelvis[1]], dir: p.headYaw, half: (55 * Math.PI) / 180, r: 5.5, tone: 'white', a: 0.7};
};

// ------------------------------------------------------------------ the episode
const T = GEOM.T_RECV; // 2.5
const insideLane = (len = 8): V2[] => [GEOM.R, at(GEOM.R, 45, len)];

const gOutside = (w: World, t: number): GItem[] => {
  const g: GItem[] = [...pressure(w, Math.min(t, 2.6))];
  if (t > 2.0) g.push({...shadowNow(w, Math.min(t, 2.7), 1), a: fade(t, 2.0, 0.35)});
  if (t > 2.15) g.push({kind: 'arrow', pts: [GEOM.R, pos(w, 'RW', Math.min(t, 2.5))], tone: 'red', w: 0.22, a: 0.8 * fade(t, 2.15), dashed: true});
  // first touch + drive: drawn with the ball, only after the contact (the graphic never anticipates the decision)
  if (t > T + 0.02) g.push({kind: 'arrow', pts: ballPath(w, T, Math.min(t, 5.4)), tone: 'green', w: 0.34, a: 0.95});
  return g;
};
const gInside = (variant: 'pass' | 'drive') => (w: World, t: number): GItem[] => {
  const g: GItem[] = [...pressure(w, Math.min(t, 2.6))];
  if (t > 2.0) g.push({...shadowNow(w, Math.min(t, 2.7), 1), a: fade(t, 2.0, 0.35)});
  if (t > 2.15) g.push({kind: 'arrow', pts: insideLane(7), tone: 'red', w: 0.22, a: 0.8 * fade(t, 2.15), dashed: true});
  if (variant === 'pass') {
    if (t > T + 0.02) g.push({kind: 'arrow', pts: ballPath(w, T, Math.min(t, 3.3)), tone: 'green', w: 0.3, a: 0.9});
    if (t > 3.3) g.push({kind: 'arrow', pts: ballPath(w, 3.3, Math.min(t, 4.85)), tone: 'green', w: 0.36, a: 0.95});
    if (t > 4.0) g.push({kind: 'ring', at: pos(w, 'RW', t), r: 0.75, tone: 'green', a: fade(t, 4.0)});
  } else if (t > T + 0.02) g.push({kind: 'arrow', pts: ballPath(w, T, Math.min(t, 5.4)), tone: 'green', w: 0.34, a: 0.95});
  return g;
};
const gCompare = (w: World, t: number): GItem[] => [vision(w, t)];

const tac = camAuto(['RB', 'LW'], {minDist: 16});
const splitCam = camFixed(at(GEOM.R, 15, 1.2), 200, 20, 21, 50);

export const bodyOrientationV01: BOEpisode = {
  id: 'FB-20261204-BODY-ORIENTATION-V01',
  duration: 42.5,
  // E2A in-house library (music/synth, cleared), 'drive_b', FX bus removed, mastered to -14.1 LUFS / -1.4 dBTP; no voice
  music: {src: 'bo-v01/music_bed.wav', volume: 1},
  segments: [
    // S1 hook: the pass and the press, brief slow-down before the reception (no decision shown yet)
    {name: 'S1 hook', from: 0, to: 4.5, layout: 'full', remap: [[0, 0.5], [2.6, 1.95], [4.5, 2.42]], views: [{sc: 'OPEN', cam: camAuto(['RB', 'LW'], {margin: 1.3, ball: false, lead: 1.5}), gfx: (w, t) => pressure(w, t, 1.2)}]},
    // S2 closed vs open: same pass, same press path, same camera, synchronised
    {
      name: 'S2 closed vs open',
      from: 4.5,
      to: 12.5,
      layout: 'tb',
      remap: [[0, 1.2], [2.4, 2.25], [4.4, 2.75], [8.0, 3.45]],
      views: [
        {sc: 'CLOSED', cam: camThreeQ, gfx: gCompare, label: ['CLOSED BODY SHAPE', 'Limited options'], labelTone: 'red'},
        {sc: 'OPEN', cam: camThreeQ, gfx: gCompare, label: ['OPEN BODY SHAPE', 'More information. More options.'], labelTone: 'green'},
      ],
    },
    // S3 outside blocked -> first touch inside
    {name: 'S3a outside blocked', from: 12.5, to: 16.5, layout: 'full', remap: [[0, 0.9], [4.0, 2.32]], views: [{sc: 'OUTSIDE', cam: tac, gfx: gOutside}]},
    {name: 'S3b first touch (detail, slow)', from: 16.5, to: 19.0, layout: 'full', remap: [[0, 2.3], [2.5, 2.78]], views: [{sc: 'OUTSIDE', cam: camDetail(), gfx: gOutside}]},
    {name: 'S3c attack the space', from: 19.0, to: 23.0, layout: 'full', remap: [[0, 2.62], [4.0, 5.1]], views: [{sc: 'OUTSIDE', cam: tac, gfx: gOutside}]},
    // S4 inside blocked: option A (play forward outside), option B (drive into space) as independent replays
    {name: 'S4a inside blocked -> pass', from: 23.0, to: 29.0, layout: 'full', remap: [[0, 0.9], [2.2, 2.25], [3.0, 2.6], [6.0, 5.2]], views: [{sc: 'INSIDE_PASS', cam: tac, gfx: gInside('pass')}]},
    {name: 'S4b inside blocked -> drive', from: 29.0, to: 35.0, layout: 'full', remap: [[0, 1.5], [1.6, 2.3], [2.6, 2.62], [6.0, 5.3]], views: [{sc: 'INSIDE_DRIVE', cam: tac, gfx: gInside('drive')}]},
    // S5 synchronised split: same camera, scale, speed and direction
    {
      name: 'S5 split',
      from: 35.0,
      to: 42.5,
      layout: 'lr',
      remap: [[0, 1.3], [5.0, 5.2], [7.5, 5.5]],
      views: [
        {sc: 'OUTSIDE', cam: splitCam, gfx: gOutside, label: ['OUTSIDE CLOSED', 'Drive inside'], labelTone: 'green'},
        {sc: 'INSIDE_DRIVE', cam: splitCam, gfx: gInside('drive'), label: ['INSIDE CLOSED', 'Progress outside'], labelTone: 'green'},
      ],
    },
  ],
  texts: [
    {type: 'title', from: 0.25, to: 4.3, lines: ['ONE FIRST TOUCH.', 'TWO OPTIONS.'], gold: [1], sub: 'Body orientation under pressure', y: 310, size: 92},
    {type: 'tag', from: 2.7, to: 4.5, text: 'SLOW', icon: 'slow'},
    {type: 'note', from: 5.2, to: 12.4, text: 'Same pass · same press · same camera', y: 938},
    {type: 'stamp', from: 14.2, to: 16.5, text: 'OUTSIDE BLOCKED?', tone: 'red', y: 300},
    {type: 'stamp', from: 17.0, to: 19.0, text: 'FIRST TOUCH INSIDE.', tone: 'gold', y: 300},
    {type: 'tag', from: 16.6, to: 18.9, text: 'SLOW', icon: 'slow'},
    {type: 'stamp', from: 19.3, to: 22.9, text: 'Attack the available space.', tone: 'white', y: 300},
    {type: 'stamp', from: 24.4, to: 26.1, text: 'INSIDE BLOCKED?', tone: 'red', y: 300},
    {type: 'stamp', from: 26.2, to: 28.9, text: 'PLAY FORWARD OUTSIDE.', tone: 'gold', y: 300},
    {type: 'tag', from: 29.0, to: 30.6, text: 'OPTION B', icon: 'replay'},
    {type: 'stamp', from: 30.8, to: 34.9, text: 'OR DRIVE INTO SPACE.', tone: 'gold', y: 300},
    {type: 'title', from: 35.6, to: 39.9, lines: ['OPEN YOUR BODY.', 'READ THE PRESSURE.', 'ATTACK THE AVAILABLE SPACE.'], gold: [2], y: 1250, size: 64, align: 'center'},
    {type: 'sig', from: 40.0, to: 42.5},
  ],
};

// ------------------------------------------------------------------ rendering
const useAssets = () => {
  const [ok, setOk] = React.useState(false);
  const [h] = React.useState(() => delayRender('fonts'));
  React.useEffect(() => {
    Promise.all([document.fonts.load('150px Anton'), document.fonts.load('900 40px Inter')]).then(() => {
      setOk(true);
      continueRender(h);
    });
  }, [h]);
  return ok;
};

const PaneLabel: React.FC<{label: [string, string]; tone: 'red' | 'green' | 'white'; x: number; y: number; age: number; small?: boolean}> = ({label, tone, x, y, age, small}) => {
  const a = eo(age / 0.35);
  const col = tone === 'red' ? RED : tone === 'green' ? '#2ECC71' : WHITE;
  return (
    <div style={{position: 'absolute', left: x, top: y, opacity: a, transform: `translateY(${(1 - a) * 12}px)`, display: 'flex', flexDirection: 'column', alignItems: 'flex-start'}}>
      <div style={{display: 'inline-block', fontFamily: DISPLAY, fontSize: small ? 40 : 58, lineHeight: 1.05, color: WHITE, background: 'rgba(11,28,61,0.86)', borderLeft: `8px solid ${col}`, padding: small ? '6px 14px' : '8px 18px', borderRadius: 6}}>{label[0]}</div>
      <div style={{display: 'inline-block', fontFamily: BODY, fontWeight: 800, fontSize: small ? 24 : 32, color: col, marginTop: 8, letterSpacing: 1, background: 'rgba(11,28,61,0.86)', padding: '4px 14px', borderRadius: 6}}>{label[1]}</div>
    </div>
  );
};

// props must stay JSON-serialisable (Remotion serialises them): the episode is looked up by id
export const BO_EPISODES: Record<string, BOEpisode> = {};
export const BodyOrientationVideo: React.FC<{epId: string}> = ({epId}) => {
  const ep = BO_EPISODES[epId];
  const frame = useCurrentFrame();
  const {fps, width: W, height: H} = useVideoConfig();
  const ready = useAssets();
  if (!ready) return null;
  const t = frame / fps;
  const k = W / 1080; // preview renders at reduced size keep the 1080x1920 layout
  let si = 0;
  while (si < ep.segments.length - 1 && t >= ep.segments[si + 1].from) si++;
  const seg = ep.segments[si];
  const lt = t - seg.from;
  const st = remapAt(seg.remap, lt);
  const panes = seg.views.map((v, i) => {
    const w = makeWorld(SCENARIOS[v.sc]);
    const box =
      seg.layout === 'full'
        ? {x: 0, y: 0, w: W, h: H}
        : seg.layout === 'tb'
          ? {x: 0, y: i === 0 ? 0 : H / 2 + 3 * k, w: W, h: H / 2 - 3 * k}
          : {x: i === 0 ? 0 : W / 2 + 3 * k, y: 0, w: W / 2 - 3 * k, h: H};
    const cam = v.cam(w, st);
    return (
      <div key={i} style={{position: 'absolute', left: box.x, top: box.y, width: box.w, height: box.h, overflow: 'hidden'}}>
        <SceneView world={w} t={st} cam={cam} W={Math.round(box.w)} H={Math.round(box.h)} graphics={v.gfx ? v.gfx(w, st) : []} />
        {v.label && (
          <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, transform: `scale(${k})`, transformOrigin: '0 0'}}>
            <PaneLabel label={v.label} tone={v.labelTone ?? 'white'} x={seg.layout === 'lr' ? 26 : SAFE.left} y={seg.layout === 'tb' ? (i === 0 ? SAFE.top + 10 : 40) : SAFE.top + 130} age={lt - 0.3} small={seg.layout === 'lr'} />
          </div>
        )}
      </div>
    );
  });
  const texts = ep.texts.filter((x) => t >= x.from && t < x.to);
  const sigOn = texts.some((x) => x.type === 'sig');
  return (
    <AbsoluteFill style={{background: NAVY}}>
      {panes}
      {seg.layout !== 'full' && <div style={{position: 'absolute', background: GOLD, ...(seg.layout === 'tb' ? {left: 0, right: 0, top: H / 2 - 3 * k, height: 6 * k} : {top: 0, bottom: 0, left: W / 2 - 3 * k, width: 6 * k})}} />}
      {/* light navy band at the top keeps titles and the logo readable without a vignette */}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0.45) 0%, rgba(11,28,61,0.1) 14%, rgba(11,28,61,0) 22%)'}} />
      {sigOn && <AbsoluteFill style={{background: NAVY, opacity: 0.55 * eo((t - 40.0) / 0.5)}} />}
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, transform: `scale(${k})`, transformOrigin: '0 0'}}>
        {texts.map((x, i) => {
          const age = t - x.from;
          const dur = x.to - x.from;
          switch (x.type) {
            case 'title':
              return <KineticTitle key={i} lines={x.lines} age={age} dur={dur} y={x.y} size={x.size} gold={x.gold} sub={x.sub} align={x.align} />;
            case 'stamp':
              return <Stamp key={i} text={x.text} age={age} dur={dur} y={x.y} tone={x.tone} />;
            case 'tag':
              return <Tag key={i} text={x.text} age={age} dur={dur} icon={x.icon} />;
            case 'note':
              return (
                <div key={i} style={{position: 'absolute', left: 0, right: 0, top: x.y ?? 1480, textAlign: 'center', opacity: Math.min(eo(age / 0.3), eo((dur - age) / 0.2))}}>
                  <span style={{fontFamily: BODY, fontWeight: 800, fontSize: 26, letterSpacing: 3, color: WHITE, background: 'rgba(11,28,61,0.8)', padding: '6px 16px', borderRadius: 20, textTransform: 'uppercase'}}>{x.text}</span>
                </div>
              );
            case 'sig':
              return <Signature key={i} age={age} />;
            default:
              return null;
          }
        })}
        {!sigOn && <LogoBug opacity={0.9} />}
      </div>
      {ep.music && <Audio src={staticFile(ep.music.src)} volume={ep.music.volume} />}
    </AbsoluteFill>
  );
};

BO_EPISODES[bodyOrientationV01.id] = bodyOrientationV01;
export type {V3};
