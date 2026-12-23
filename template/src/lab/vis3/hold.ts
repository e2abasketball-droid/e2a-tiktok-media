// E2A INNOVATION LAB S2 wave 3 "vis3polish" - minimum hold / hysteresis for categorical vis3 states (superiority groups).
//
// Defect (wave-2 demo, frames ~165-177): the stable superiority track went 3v2 -> 3v1 (0.4 s) -> 3v2. vis3StateAt restarts the
// fade at EVERY state change, so the whole group blinked out and faded back in twice, and the rings were drawn from the raw
// tick group (X5's ring vanished with the 3v1). Fix (opt-in, VIS3D `supHold` / shot.vis3.supHold):
//   1. holdTrack: on top of the existing stableCat track, a shown state must stay at least `hold` s before ANY change (also to
//      null), and a different non-null state must persist `swap` s before it replaces a non-null state (short re-reads are
//      absorbed). Ends of the play are honoured (the last ticks follow the input when they are long enough).
//   2. heldStateAt: the GEOMETRY alpha is continuous across a non-null -> non-null change (it fades only from / to null); the
//      label text cross-fades (`swapAlpha` = age of the current state / fin), never through 0.
//   3. heldGroup: the att / def ids drawn are those of the most recent tick whose raw label equals the HELD label (so a held
//      3v2 keeps its two defender rings even while the raw tick reads 3v1).
// Pure (no React, no three.js). Tested in vis3polish.test.mts.

export type HoldOpts = {hold?: number; swap?: number};
export const HOLD_DEFAULT = {hold: 0.8, swap: 0.5};

/** minimum-hold filter over an already-stable categorical track (null = nothing shown) */
export const holdTrack = <X>(tr: (X | null)[], hz: number, o: HoldOpts = {}): (X | null)[] => {
  const hold = Math.max(1, Math.round((o.hold ?? HOLD_DEFAULT.hold) * hz));
  const swap = Math.max(1, Math.round((o.swap ?? HOLD_DEFAULT.swap) * hz));
  const out: (X | null)[] = new Array(tr.length);
  let cur: X | null = tr[0] ?? null, since = 0;
  const at = (k: number) => tr[k] ?? null;
  for (let i = 0; i < tr.length; i++) {
    const v = at(i);
    if (v !== cur) {
      // whole run of v containing i (look-back + look-ahead on the input: a pure function of the track, any frame order)
      let lo = i, hi = i;
      while (lo > 0 && at(lo - 1) === v) lo--;
      while (hi + 1 < tr.length && at(hi + 1) === v) hi++;
      const run = hi - lo + 1, toEnd = hi === tr.length - 1;
      const holdOk = cur === null || i - since >= hold;
      const swapOk = cur === null || v === null || run >= swap || toEnd;
      if (holdOk && swapOk) { cur = v; since = i; }
    }
    out[i] = cur;
  }
  return out;
};

/** state + fades at t on a held track: alpha = geometry (continuous across non-null changes), swapAlpha = label cross-fade */
export const heldStateAt = (tr: (string | null)[], hz: number, t: number, fin = 0.3, fout = 0.35):
  {state: string | null; last: string | null; alpha: number; swapAlpha: number; prev: string | null} => {
  const n = tr.length;
  if (!n) return {state: null, last: null, alpha: 0, swapAlpha: 0, prev: null};
  const i = Math.max(0, Math.min(n - 1, Math.round(t * hz)));
  const cur = tr[i];
  let j = i;
  while (j > 0 && tr[j - 1] === cur) j--;
  const age = (i - j) / hz;
  if (cur === null) {
    const last = j > 0 ? tr[j - 1] : null;
    return {state: null, last, alpha: last === null ? 0 : Math.max(0, 1 - age / fout), swapAlpha: 1, prev: null};
  }
  // start of the whole non-null run (any states) -> geometry fade-in
  let k = j;
  while (k > 0 && tr[k - 1] !== null) k--;
  const onAge = (i - k) / hz;
  const prev = j > 0 && tr[j - 1] !== null ? tr[j - 1] : null;
  return {state: cur, last: cur, alpha: k === 0 ? 1 : Math.min(1, onAge / fin), swapAlpha: prev === null ? 1 : Math.min(1, age / fin), prev};
};

export type Group = {label: string; att: string[]; def: string[]} | null;
/** group to draw for a held label at tick i: latest tick <= i whose raw label equals it (else the first one after i) */
export const heldGroup = <G extends Group>(raw: G[], label: string | null, i: number): G | null => {
  if (label === null) return null;
  for (let j = Math.min(i, raw.length - 1); j >= 0; j--) if (raw[j]?.label === label) return raw[j];
  for (let j = i + 1; j < raw.length; j++) if (raw[j]?.label === label) return raw[j];
  return null;
};

/** QC metric: state changes on the track, and DIPS = the geometry alpha falls >= `depth` below its level and comes back within
 *  `maxDur` s (a blink / fade-out-fade-in of the same overlay; a real end followed by a later new event is not a dip) */
export const flickerCount = (tr: (string | null)[], hz: number, alphaOf: (t: number) => number, depth = 0.3, maxDur = 1.0): {changes: number; dips: number} => {
  let changes = 0, dips = 0;
  for (let i = 1; i < tr.length; i++) if (tr[i] !== tr[i - 1]) changes++;
  const a = tr.map((_, i) => alphaOf(i / hz));
  for (let i = 1; i < a.length; i++) {
    if (!(a[i] < a[i - 1] - 1e-6)) continue;
    const level = a[i - 1];
    // walk down to the trough, then see whether it recovers to level - 0.05 within maxDur
    let j = i, lo = a[i];
    while (j + 1 < a.length && a[j + 1] <= a[j] + 1e-6) { j++; lo = Math.min(lo, a[j]); }
    if (level - lo < depth) { i = j; continue; }
    let k = j;
    while (k + 1 < a.length && (k + 1 - i) / hz <= maxDur && a[k + 1] < level - 0.05) k++;
    if (k + 1 < a.length && (k + 1 - i) / hz <= maxDur) dips++;
    i = k;
  }
  return {changes, dips};
};
