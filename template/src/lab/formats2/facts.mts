// E2A INNOVATION LAB S2 - formatsB: FACTS for the three prototype formats (Lab only).
// Every number a prototype shows on screen comes from here: the canonical sampler + the Lab analytics (vi / vis3), never typed by
// hand. Output is JSON on stdout, consumed by tools/lab/formats/build_format2.py.
//   cd template && node --experimental-strip-types src/lab/formats2/facts.mts mind|detail|euro <play.json>
import fs from 'node:fs';
import type {Play} from '../../tactical/play.ts';
import {viState, passingLanes, passesOf, rotationRoles, shotWindow, dist, zoneOf} from '../vi/analytics.ts';
import type {V2} from '../vi/analytics.ts';
import {screensOf, spacingCheck, CORNER_SPOT} from '../vi/analytics2.ts';
import {screenWedge, advantageWindow, gaugeTrack, drivesOf} from '../vis3/layers.ts';
import {spaceField, pockets} from '../vis3/space.ts';

const r2 = (x: number) => Math.round(x * 100) / 100;
const deg = (r: number) => (r * 180) / Math.PI;
const angDiff = (a: number, b: number) => { let d = deg(a - b) % 360; if (d > 180) d -= 360; if (d < -180) d += 360; return Math.abs(d); };
const nearestDef = (s: ReturnType<typeof viState>, id: string) => s.def.map((d) => ({id: d, d: dist(s.pos[d], s.pos[id])})).sort((a, b) => a.d - b.d)[0];

/** mind: the ball handler's scan at two instants (looks) before the actual pass, from passingLanes + rotationRoles + space pockets */
export const mindFacts = (play: Play) => {
  const pass = passesOf(play)[0];
  if (!pass) throw new Error('mind format needs a play with a pass');
  const handler = pass.from;
  const look = (t: number) => {
    const s = viState(play, t);
    const lanes = passingLanes(play, s).filter((l) => l.passer === handler).map((l) => ({receiver: l.receiver, status: l.status, by: l.by ?? null, clearance: r2(l.clearance)}));
    const roles = rotationRoles(play, s).filter((r) => r.primary).map((r) => ({defender: r.defender, role: r.primary!}));
    const pk = pockets(spaceField(s)).slice(0, 2).map((p) => ({key: p.key, area: r2(p.area), owner: p.owner}));
    return {t: r2(t), holder: s.holder ?? null, lanes, roles, pockets: pk};
  };
  // look A: 0.8 s before the release (first read), look B: just before the release (the decision)
  const tA = r2(pass.t0 - 0.8), tB = r2(pass.t0 - 0.05);
  const shooter = pass.to;
  const sw = shotWindow(viState(play, pass.t1), shooter);
  return {format: 'mind', play: play.id, handler, receiver: pass.to, pass: {t0: pass.t0, t1: pass.t1}, lookA: look(tA), lookB: look(tB),
    catchWindow: {shooter, nearest: sw.nearest, d: sw.d, status: sw.status, basis: sw.basis}, duration: play.duration};
};

/** detail: the screen most viewers miss: the screener's spot vs the defender's line (vis3 screenWedge), the screener's body
 *  orientation at contact (rig heading vs the direction to the defender), the user-defender gap over time and the window it opens */
export const detailFacts = (play: Play) => {
  const sc = screensOf(play)[0];
  if (!sc) throw new Error('detail format needs a play with a screen');
  const w = screenWedge(play, sc);
  const s = viState(play, sc.tGo);
  const toDef = Math.atan2(s.pos[sc.userDef][1] - s.pos[sc.screener][1], s.pos[sc.userDef][0] - s.pos[sc.screener][0]);
  const bodyOff = Math.round(angDiff(s.heading[sc.screener], toDef));
  const win = advantageWindow(play, sc);
  const gauge = gaugeTrack(play, sc.user, sc.userDef, 30);
  const pass = passesOf(play).find((p) => p.to === sc.user) ?? passesOf(play)[0];
  const sw = pass ? shotWindow(viState(play, pass.t1), pass.to) : null;
  return {format: 'detail', play: play.id, screen: {kind: sc.kind, screener: sc.screener, user: sc.user, userDef: sc.userDef, tSet: r2(sc.tSet), tGo: r2(sc.tGo), spot: sc.spot.map(r2)},
    wedge: {angle: w.angle, inWay: w.inWay, blockGap: w.blockGap, basis: 'screener distance to the defender\'s straight line to the user at tGo (measured)'},
    body: {screener: sc.screener, offDeg: bodyOff, basis: 'rig body heading vs direction to the defender (body orientation, not gaze)'},
    gapAtGo: gauge[Math.round(sc.tGo * 30)] ?? null, gaugeHz: 30, gauge,
    window: win ? {t0: win.t0, t1: win.t1, dur: win.dur, peak: win.peak, tPeak: win.tPeak} : null,
    pass: pass ? {from: pass.from, to: pass.to, t0: pass.t0, t1: pass.t1} : null,
    catchWindow: sw ? {shooter: sw.shooter, nearest: sw.nearest, d: sw.d, status: sw.status} : null, duration: play.duration};
};

/** euro: spacing rules (owner brief: corners stay occupied, off-ball players adjust on drives) checked by spacingCheck over time */
export const euroFacts = (play: Play) => {
  const hz = 10;
  const ticks: {t: number; grade: string; corners: {L: string[]; R: string[]}; driving: boolean; static: string[]; required: string[]}[] = [];
  for (let i = 0; i <= Math.floor(play.duration * hz); i++) {
    const t = i / hz;
    const c = spacingCheck(play, viState(play, t));
    ticks.push({t: r2(t), grade: c.grade, corners: c.corners, driving: c.driving, static: c.static, required: c.required});
  }
  const drive = drivesOf(play)[0] ?? null;
  const pass = passesOf(play)[0] ?? null;
  // the off-ball attacker who ends in a corner after starting outside it = the adjuster (drift); measured from positions
  const s0 = viState(play, 0), sEnd = viState(play, pass ? pass.t0 : play.duration);
  const movers = s0.off.filter((o) => !/corner/.test(zoneOf(s0.pos[o])) && /corner/.test(zoneOf(sEnd.pos[o])))
    .map((o) => ({id: o, from: s0.pos[o].map(r2), to: sEnd.pos[o].map(r2), fromZone: zoneOf(s0.pos[o]), toZone: zoneOf(sEnd.pos[o]), metres: r2(dist(s0.pos[o], sEnd.pos[o]))}));
  // when did the adjuster start moving (speed > 1 m/s) after the drive started
  const adj = movers[0];
  let tMove: number | null = null;
  if (adj) for (let t = drive ? drive.t0 - 0.5 : 0; t <= play.duration; t += 0.05) { const s = viState(play, t); if (Math.hypot(...s.vel[adj.id]) > 1.0) { tMove = r2(t); break; } }
  const weak = ticks.filter((k) => k.required.length).map((k) => k.required[0]);
  const sw = pass ? shotWindow(viState(play, pass.t1), pass.to) : null;
  const sP = pass ? viState(play, pass.t0) : null;
  const passer = pass ? pass.from : null;
  const helpers = sP && passer ? sP.def.map((d) => ({id: d, d: r2(dist(sP.pos[d], sP.pos[passer]))})).sort((a, b) => a.d - b.d).slice(0, 2) : [];
  return {format: 'euro', play: play.id, ticks, hz, drive, pass: pass ? {from: pass.from, to: pass.to, t0: pass.t0, t1: pass.t1} : null,
    movers, tMove, weakCorners: [...new Set(weak)], cornerSpot: CORNER_SPOT,
    gradeCount: ticks.reduce((m, k) => ({...m, [k.grade]: (m[k.grade] ?? 0) + 1}), {} as Record<string, number>),
    nearPasserAtRelease: helpers, catchWindow: sw ? {shooter: sw.shooter, nearest: sw.nearest, d: sw.d, status: sw.status} : null,
    basis: 'rule checks (corners occupied, off-ball adjust on drives), not a score or probability', duration: play.duration};
};

const isMain = process.argv[1] && process.argv[1].endsWith('facts.mts');
if (isMain) {
  const [fmt, file] = process.argv.slice(2);
  const play = JSON.parse(fs.readFileSync(file, 'utf8')) as Play;
  const out = fmt === 'mind' ? mindFacts(play) : fmt === 'detail' ? detailFacts(play) : fmt === 'euro' ? euroFacts(play) : null;
  if (!out) { console.error('format must be mind|detail|euro'); process.exit(2); }
  process.stdout.write(JSON.stringify(out));
}
export type {V2};
