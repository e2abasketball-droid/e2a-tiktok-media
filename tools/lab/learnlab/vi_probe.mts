// E2A Innovation Lab S2 / learnlab: Visual Intelligence probe for the assessment generator.
// Reads a jobs JSON [{play, t, receiver?, tCatch?}] and prints, per job, the VI analytics (template/src/lab/vi/analytics.ts,
// the SAME module the VI3D layers draw from) that the item generator uses as an independent check:
//   holder lanes (status per receiver), separation of every attacker, rotation roles, committed help, shot window of the
//   holder, zone of every attacker; and at tCatch the receiver's shot window + separation.
//   node --experimental-strip-types tools/lab/learnlab/vi_probe.mts jobs.json out.json
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import type {Play} from '../../../template/src/tactical/play.ts';
import {analyse, shotWindow, viState, zoneOf} from '../../../template/src/lab/vi/analytics.ts';

const here = path.dirname(fileURLToPath(import.meta.url));
const PLAYS = path.resolve(here, '..', '..', '..', 'template', 'tactical', 'plays');
const [jobsPath, outPath] = process.argv.slice(2);
const jobs = JSON.parse(fs.readFileSync(jobsPath, 'utf8')) as {play: string; t: number; receiver?: string; tCatch?: number}[];
const cache: Record<string, Play> = {};
const load = (id: string) => (cache[id] ??= JSON.parse(fs.readFileSync(path.join(PLAYS, `${id}.json`), 'utf8')) as Play);
const out = jobs.map((j) => {
  const play = load(j.play);
  const a = analyse(play, j.t);
  const s = a.s;
  const res: Record<string, unknown> = {
    play: j.play, t: a.t, holder: s.holder ?? null, inFlight: s.inFlight ?? null,
    lanes: a.lanes.filter((l) => l.passer === s.holder).map((l) => ({receiver: l.receiver, status: l.status, by: l.by ?? null, clearance: l.clearance})),
    separation: a.adv.separation,
    roles: a.roles.map((r) => ({defender: r.defender, primary: r.primary ?? null, roles: r.roles})),
    committedHelp: a.adv.committedHelp,
    late: a.adv.late,
    matchups: s.matchups,
    zones: Object.fromEntries(s.off.map((o) => [o, zoneOf(s.pos[o])])),
    pos: Object.fromEntries([...s.off, ...s.def].map((o) => [o, [Math.round(s.pos[o][0] * 100) / 100, Math.round(s.pos[o][1] * 100) / 100]])),
    holderShot: s.holder ? shotWindow(s, s.holder) : null,
  };
  if (j.receiver && j.tCatch !== undefined) {
    const sc = viState(play, j.tCatch);
    res.atCatch = {t: sc.t, receiverShot: shotWindow(sc, j.receiver), zone: zoneOf(sc.pos[j.receiver])};
  }
  return res;
});
fs.writeFileSync(outPath, JSON.stringify(out));
console.log(`vi_probe: ${out.length} jobs -> ${outPath}`);
