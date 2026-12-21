// E2A Innovation Lab S2 (formatsfix): LAYOUT PROBE for Format2 props (node, no render). For every sampled comp frame it prints
// the 2D camera transform, every player's plate position and the plate-space anchors of each visible overlay (same geometry
// as Format2.tsx via ./geom.ts). tools/lab/formats/build_format2.py check_layout turns this into label / text rectangles.
//   cd template && node --experimental-strip-types --no-warnings src/lab/formats2/probe.mts props.json [stepFrames=2]
import fs from 'node:fs';
import {sample} from '../../tactical/play.ts';
import {FPS, anchorFor, courtAnchor, frameTransform, segAt, segPt} from './geom.ts';
import type {GProps} from './geom.ts';

type Ov = {t0: number; t1: number; kind: string; a?: string; b?: string; label?: string; path?: [number, number]; spot?: [number, number]; rM?: number; ls?: [number, number]};
const p = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')) as GProps & {duration: number; overlays: Ov[]};
const step = Number(process.argv[3] ?? 2);
const r1 = (x: number) => Math.round(x * 10) / 10;
const P = (q: [number, number]) => [r1(q[0]), r1(q[1])];
const out = [];
for (let f = 0; f < Math.round(p.duration * FPS); f += step) {
  const t = f / FPS;
  const s = segAt(p, t);
  const pt = segPt(s, t);
  const A = anchorFor(p, s, pt);
  const C = courtAnchor(p, s, pt);
  const tr = frameTransform(s, t, A);
  const players: Record<string, number[]> = {};
  for (const id of Object.keys(sample(p.play, pt).players)) players[id] = P(A(id));
  const ovs = [];
  for (const [i, o] of p.overlays.entries()) {
    if (!(t >= o.t0 && t < o.t1)) continue;
    const e: Record<string, unknown> = {i, kind: o.kind, label: o.label ?? null};
    if (o.kind === 'ring' || o.kind === 'spot') e.at = P(A(o.a!));
    if (o.kind === 'pass') { e.a = P(A(o.a!, 1.3)); e.b = P(A(o.b!, 1.3)); }
    if (o.kind === 'dist') {
      e.a = P(A(o.a!)); e.b = P(A(o.b!));
      const g = sample(p.play, pt);
      e.m = Math.hypot(g.players[o.a!].pos[0] - g.players[o.b!].pos[0], g.players[o.a!].pos[1] - g.players[o.b!].pos[1]);
    }
    if (o.kind === 'arrow') { const [, p1] = o.path ?? [pt, pt + 1]; const q = sample(p.play, p1).players[o.a!].pos; e.tip = P(C(q[0], q[1])); }
    if (o.kind === 'zone') {
      const c = C(o.spot![0], o.spot![1]); const r = o.rM ?? 1.2; const ey = C(o.spot![0], o.spot![1] + r);
      e.c = P(c); e.ry = r1(Math.max(26, Math.hypot(ey[0] - c[0], ey[1] - c[1])));
    }
    ovs.push(e);
  }
  out.push({t: Math.round(t * 1000) / 1000, seg: p.segs.indexOf(s), plate: s.plate, tr: {s: tr.s, tx: r1(tr.tx), ty: r1(tr.ty)}, players, ovs});
}
process.stdout.write(JSON.stringify(out));
