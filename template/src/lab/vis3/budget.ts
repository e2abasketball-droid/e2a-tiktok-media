// E2A INNOVATION LAB S2 wave 2 "vis3int" - combined overlay budget for Tactical3D shots that carry BOTH shot.vi and shot.vis3.
// Owner rule (Visual Standard v1): max 2 tactical overlays on screen. shot.vi keeps its slots first (it was there before);
// shot.vis3 gets what is left, capped by its own budget, in the order its layers are listed. Pure (tested in vis3int.test.mts).
import type {Play} from '../../tactical/play.ts';
import type {BudgetLayer} from '../vi/analytics2.ts';
import {budgetAt, budgetTrack} from '../vi/analytics2.ts';

export const MAX_OVERLAYS = 2;
export type ViBudgetSpec = {layers: string[]; budget?: number; budgetPriority?: Partial<Record<BudgetLayer, number>>};
/** VI layers live at play time pt: with a VI budget, the budget's picks at pt (same track VI3D uses); else every listed layer */
export const viLiveCount = (play: Play, vi: ViBudgetSpec | undefined, pt: number): number => {
  if (!vi || !vi.layers.length) return 0;
  if (vi.budget === undefined) return vi.layers.length;
  const t = Math.max(0, Math.min(play.duration, pt));
  return budgetAt(budgetTrack(play, vi.layers as BudgetLayer[], vi.budget, vi.budgetPriority ?? {}), t).length;
};
/** vis3 layers allowed at this moment: first N listed, N = min(own budget, MAX_OVERLAYS - live VI layers), never negative */
export const vis3Allowed = <L extends string>(layers: L[], ownBudget: number | undefined, viLive: number, max = MAX_OVERLAYS): L[] => {
  const n = Math.max(0, Math.min(ownBudget ?? max, max - viLive));
  return layers.slice(0, n);
};

// ---------------------------------------------------------------- wave 3 "vis3polish": cross-fade of vis3 layers at a cut
// Defect (wave-2 demo, 3.8 s): shot.vis3 changed between two shots (space -> superiority) and the open-space layer vanished in
// ONE frame. With vis3.xfade (seconds, on the incoming or the outgoing shot), for the first xfade s of the new shot:
//   - layers only in the previous shot fade OUT (outA), layers only in the new shot fade IN (inA), layers in both with the same
//     look and scale stay at full opacity (no dip);
//   - if previous-only + shared + new-only + live VI layers would exceed MAX_OVERLAYS, the fade is SEQUENTIAL (out in the first
//     half, in the second half) so the 2-overlay owner rule holds at every frame.
// Different plays (a real scene cut) or no xfade -> null = the hard switch, exactly as before. Pure (tested).
export type XfVis3 = {layers: string[]; look?: Partial<Record<string, string>>; budget?: number; scale?: number; xfade?: number};
export type XfShot = {id: string; play: string; vis3?: XfVis3};
export type Vis3Xfade = {prevOnly: string[]; shared: string[]; curOnly: string[]; outA: number; inA: number; sequential: boolean};
const sstep = (x: number) => { const u = Math.max(0, Math.min(1, x)); return u * u * (3 - 2 * u); };
export const vis3XfadeAt = (prev: XfShot | undefined, cur: XfShot, lt: number, viLive: number, max = MAX_OVERLAYS): Vis3Xfade | null => {
  const xf = cur.vis3?.xfade ?? prev?.vis3?.xfade;
  if (!xf || xf <= 0 || !prev || !prev.vis3 || prev.play !== cur.play || lt < 0 || lt >= xf) return null;
  const pl = vis3Allowed(prev.vis3.layers, prev.vis3.budget, viLive, max);
  const cl = cur.vis3 ? vis3Allowed(cur.vis3.layers, cur.vis3.budget, viLive, max) : [];
  const same = (l: string) => (prev.vis3!.look?.[l] ?? 'A') === (cur.vis3?.look?.[l] ?? 'A') && (prev.vis3!.scale ?? 1) === (cur.vis3?.scale ?? 1);
  const shared = cl.filter((l) => pl.includes(l) && same(l));
  const prevOnly = pl.filter((l) => !shared.includes(l)), curOnly = cl.filter((l) => !shared.includes(l));
  if (!prevOnly.length && !curOnly.length) return null;
  const u = lt / xf;
  const sequential = viLive + prevOnly.length + shared.length + curOnly.length > max;
  if (!sequential) return {prevOnly, shared, curOnly, outA: 1 - sstep(u), inA: sstep(u), sequential};
  return {prevOnly, shared, curOnly, outA: u < 0.5 ? 1 - sstep(u * 2) : 0, inA: u < 0.5 ? 0 : sstep(u * 2 - 1), sequential};
};
