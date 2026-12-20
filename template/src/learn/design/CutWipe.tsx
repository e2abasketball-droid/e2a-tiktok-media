// P09 SMART CUTS: match cut vs brand wipe (transitions, spatial continuity). Problem: Learn edits cut between camera rigs
// with hard cuts; when the view direction swings > ~35 deg or the target jumps several metres the court "flips" and the
// viewer loses the basket orientation for a few hundred ms. Small changes are fine as hard (match) cuts.
// Solution: every shot boundary is classified from the engine cameras (end of shot i vs start of shot i+1):
//   MATCH  = view-direction change < angleDeg and target move < moveM -> keep the hard cut (continuity holds);
//   JUMP   = otherwise -> a 0.36 s diagonal navy/gold wipe centred on the cut hides the flip and reads as a deliberate chapter beat.
// Cuts under a full-screen Learn card (chapter, intro, table, diagram, summary, outro) are skipped: the card already covers them.
import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import type {LearnItem} from '../E2ALearn';
import {clockAt, layoutShots} from './clock';
import type {EpisodeLike} from './clock';
import {C, clamp, easeInOut} from './tokens';

export type CutOpts = {angleDeg?: number; moveM?: number; dur?: number};
export type CutInfo = {t: number; from: string; to: string; angle: number; move: number; kind: 'match' | 'jump' | 'covered'};

const dir = (c: {pos: number[]; target: number[]}) => {
  const d = [c.target[0] - c.pos[0], c.target[1] - c.pos[1], c.target[2] - c.pos[2]];
  const L = Math.hypot(d[0], d[1], d[2]) || 1;
  return d.map((x) => x / L);
};

export const classifyCuts = (ep: EpisodeLike, learn: LearnItem[], opts: CutOpts = {}): CutInfo[] => {
  const laid = layoutShots(ep);
  const full = new Set(['chapter', 'intro', 'table', 'diagram', 'summary', 'outro']);
  const out: CutInfo[] = [];
  for (let i = 1; i < laid.length; i++) {
    const tc = laid[i].start;
    const a = clockAt(ep, laid, tc - 1 / 60).cam, b = clockAt(ep, laid, tc + 1e-4).cam;
    const da = dir(a), db = dir(b);
    const angle = (Math.acos(clamp(da[0] * db[0] + da[1] * db[1] + da[2] * db[2], -1, 1)) * 180) / Math.PI;
    const move = Math.hypot(a.target[0] - b.target[0], a.target[1] - b.target[1]);
    const covered = learn.some((s) => full.has(s.type) && s.from <= tc - 0.2 && s.to >= tc + 0.2);
    const jump = angle >= (opts.angleDeg ?? 35) || move >= (opts.moveM ?? 10);
    out.push({t: tc, from: laid[i - 1].shot.id, to: laid[i].shot.id, angle: Math.round(angle * 10) / 10, move: Math.round(move * 100) / 100,
      kind: covered ? 'covered' : jump ? 'jump' : 'match'});
  }
  return out;
};

export const CutWipe: React.FC<{episode: EpisodeLike; learn: LearnItem[]; opts?: CutOpts}> = ({episode, learn, opts = {}}) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const cuts = React.useMemo(() => classifyCuts(episode, learn, opts), [episode, learn, opts]);
  const t = frame / fps;
  const D = opts.dur ?? 0.36;
  const c = cuts.find((x) => x.kind === 'jump' && t >= x.t - D / 2 && t < x.t + D / 2);
  if (!c) return null;
  // three phases: the leading edge sweeps in (0-40 %), full cover holds across the cut (40-60 %, >= 2 frames at 30 fps),
  // the trailing edge sweeps out (60-100 %). Edges slant 18 deg (brand diagonal), gold 14 px lips on both edges.
  const u = (t - (c.t - D / 2)) / D;
  const s = height * Math.tan((18 * Math.PI) / 180);
  const xL = u < 0.4 ? -s + easeInOut(u / 0.4) * (width + s + 20) : width + 20;
  const xT = u < 0.6 ? -s - 20 : -s - 20 + easeInOut((u - 0.6) / 0.4) * (width + s + 40);
  const poly = (a: number, b: number) => `${a},${height} ${a + s},0 ${b + s},0 ${b},${height}`;
  return (
    <svg width={width} height={height} style={{position: 'absolute', inset: 0}}>
      <polygon points={poly(xT, xL)} fill={C.navy} />
      <polygon points={poly(xL - 14, xL)} fill={C.gold} />
      <polygon points={poly(xT, xT + 14)} fill={C.gold} />
    </svg>
  );
};
