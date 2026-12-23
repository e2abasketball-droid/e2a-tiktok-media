// E2A Innovation Lab - Overlay Stability Engine: pure logic of StableMarker3D (no React / three), unit-tested by
// scripts/lab/test-stable-marker.mts.

export type V2 = [number, number];
/** where the marker sits: a player (follows the sampled track) or a fixed court point (metres, engine coordinates) */
export type MarkerAnchor = {player: string} | {point: V2};
/** visibility keys in GLOBAL (episode) seconds: [[t, on], ...], step function; on = 1 visible, 0 hidden */
export type VisKeys = [number, 0 | 1][];
export type DepthPolicy = 'floor' | 'onTop';

export type MarkerStyle = {
  color: string;
  /** border under the ring (navy by default, as the engine `edge` option); null = none */
  edgeColor?: string | null;
  /** outer radius of the ring in metres (engine ring 0.56 x size) */
  radius?: number;
  /** ring band width in metres */
  width?: number;
  ringAlpha?: number;
  fillAlpha?: number;
  edgeAlpha?: number;
};

export type StableMarkerSpec = {
  /** stable identity: the React key AND the identity across shots / camera changes */
  id: string;
  anchor: MarkerAnchor;
  vis: VisKeys;
  enter?: number;
  exit?: number;
  /** draw priority: higher draws later (on top of lower priorities) - explicit, never left to transparent depth sorting */
  priority?: number;
  depth?: DepthPolicy;
  style: MarkerStyle;
};

const clamp = (x: number) => Math.max(0, Math.min(1, x));
const easeOut = (x: number) => 1 - Math.pow(1 - clamp(x), 3);

/** 0..1 presence at global time t from step keys with an enter (fade + grow) and exit (fade) ramp.
 *  Continuity: a marker that stays on across a cut keeps presence 1 (no fade-out/fade-in dip, no regrow), because the
 *  keys live in global time, not in shot-local time. */
export const presence = (vis: VisKeys, t: number, enter = 0.25, exit = 0.2): number => {
  if (!vis.length) return 0;
  const ks = [...vis].sort((a, b) => a[0] - b[0]);
  // state at t and time of the last change
  let state: 0 | 1 = 0;
  let since = -Infinity;
  for (const [kt, on] of ks) {
    if (kt > t) break;
    if (on !== state) {
      state = on;
      since = kt;
    }
  }
  const age = t - since;
  if (state === 1) return enter > 0 ? easeOut(age / enter) : 1;
  if (since === -Infinity) return 0;
  return exit > 0 ? 1 - easeOut(age / exit) : 0;
};

/** scale factor for the enter animation (0.6 -> 1, the engine ring "grow"), 1 once settled */
export const enterScale = (vis: VisKeys, t: number, enter = 0.25): number => {
  const ks = [...vis].sort((a, b) => a[0] - b[0]);
  let state = 0;
  let since = -Infinity;
  for (const [kt, on] of ks) {
    if (kt > t) break;
    if (on !== state) {
      state = on;
      since = kt;
    }
  }
  if (state !== 1) return 1;
  return 0.6 + 0.4 * easeOut((t - since) / Math.max(1e-6, enter));
};

/** renderOrder of each layer: priority x 10 + layer (edge 0, fill 1, ring 2). Deterministic draw order. */
export const layerOrder = (priority = 0) => ({edge: priority * 10, fill: priority * 10 + 1, ring: priority * 10 + 2});

/** merge per-shot ring intervals ([from, to] in GLOBAL seconds) into visibility keys, bridging gaps <= `bridge` s so a
 *  ring that continues over a cut is ONE continuous marker. */
export const visFromIntervals = (iv: [number, number][], bridge = 0.05): VisKeys => {
  const s = [...iv].sort((a, b) => a[0] - b[0]);
  const merged: [number, number][] = [];
  for (const [a, b] of s) {
    const last = merged[merged.length - 1];
    if (last && a - last[1] <= bridge) last[1] = Math.max(last[1], b);
    else merged.push([a, b]);
  }
  const out: VisKeys = [];
  for (const [a, b] of merged) out.push([a, 1], [b, 0]);
  return out;
};
