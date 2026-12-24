// E2A Graphics Engine V2 · pieces: tactical effects of the catalogue for the shots of a film (called by beatfilm.py, JSON in, JSON out).
//   {plays: {id: {play, intel}}, ask: [{play, effect, event?, clip: [a, b], frozen, words, args?, calm?, drop?, place?}]} -> [{floor, fx, labels, calm}, ...]
// event = id of an event of the intelligence file, or {players, t0, t1, geometry} for effects that are set by hand (rings, routes).
import fs from 'node:fs';
import {calmFor, effect, own} from '../../../template/src/gev2/vfx/catalogue.ts';

const J = JSON.parse(fs.readFileSync(0, 'utf8'));
const out = J.ask.map((q: any) => {
  const P = J.plays[q.play], E = effect(q.effect);
  const e = typeof q.event === 'string' ? P.intel.events.find((v: any) => v.id === q.event) : own(q.event?.players ?? [], q.event?.t0 ?? 0, q.event?.t1 ?? 9, q.event?.geometry ?? {});
  if (!e) throw new Error(`${q.play}: no event ${q.event}`);
  const o = {clip: q.clip, play: P.play, intel: P.intel, words: q.words !== false, frozen: q.frozen || E.frozen}, I = E.build(e, o as any);
  for (const f of I.floor ?? []) Object.assign(f.args ??= {}, q.args ?? {});
  if (typeof q.words === 'string') for (const l of I.labels ?? []) l.text = q.words;
  for (const k of ['floor', 'fx', 'labels'] as const) (I as any)[k] = (I[k] ?? []).filter((x: any) => !(q.drop ?? []).includes(x.painter ?? x.fx ?? x.text)); // parts of an effect that a short shot has no time for
  for (const l of I.labels ?? []) Object.assign(l, q.place?.[l.text] ?? {}); // {text: {dx, dy, at}} (px of a 1080 wide frame): a word whose own place is crossed by a line of the effect
  for (const l of [I.floor, I.fx, I.labels]) for (const i of l ?? []) (i as any).beat = `${q.effect}@${q.clip[0]}`; // the parts of one effect are one idea (vfx/director.ts, qc)
  return {floor: I.floor ?? [], fx: I.fx ?? [], labels: I.labels ?? [], calm: [...(I.calm ?? []), ...(q.calm === 0 ? [] : calmFor(E, e, o as any, q.calm))]};
});
console.log(JSON.stringify(out));
