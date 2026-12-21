// E2A Lab S2 (format2skin, 2026-12-21): OPT-IN palette swap of the mg / mg2 motion-graphics tokens (MG) for a white-label Format2.
// The mg2 overlay components (PlayerHighlight, PassLine, DistanceIndicator, MovementArrow, CourtZone, SlowMoTreatment) read MG at
// render time. Same pattern as the engine's applyBrandTheme (t3d/brandTheme.ts): a mutable token object set at the top of the
// composition render. applyMgPalette(null) with nothing swapped is a NO-OP (the E2A path never writes MG -> pixel-identical);
// after a skinned render it restores the E2A snapshot taken at module load. mg / mg2 source files are NOT edited.
import {MG} from '../mg/core';

export type MgPalette = {navy: string; navyDeep: string; gold: string; goldDeep: string; goldLight: string; red: string; display: string; body: string};
const TOKENS = MG as unknown as Record<string, string>;
const E2A_SNAPSHOT: Record<string, string> = {...TOKENS};
let swapped: string | null = null;

export const applyMgPalette = (p: MgPalette | null) => {
  if (!p) {
    if (swapped !== null) { Object.assign(TOKENS, E2A_SNAPSHOT); swapped = null; }
    return;
  }
  const key = JSON.stringify(p);
  if (swapped === key) return;
  Object.assign(TOKENS, E2A_SNAPSHOT, p);
  swapped = key;
};
export const mgSnapshot = () => ({...E2A_SNAPSHOT});
