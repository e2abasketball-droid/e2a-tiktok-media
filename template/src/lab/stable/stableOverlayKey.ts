// E2A Innovation Lab - Overlay Stability Engine: stable identity of an overlay item (pure, unit-tested).
const STATIC_FIELDS = ['type', 'player', 'src', 'dst', 'from', 'to', 'color', 't0', 't1', 'size', 'id', 'at', 'chain', 'targets', 'attackers', 'defenders'] as const;

/** stable key of an overlay item: identical on every frame for the same authored overlay, distinct between overlays.
 *  Uses only authored (static) fields; never age/dur or per-frame derived data (e.g. `pts` recomputed for fromPlay routes). */
export const stableOverlayKey = (o: Record<string, unknown>): string => {
  if (typeof o.stableId === 'string') return `id:${o.stableId}`;
  const parts: string[] = [];
  for (const f of STATIC_FIELDS) {
    const v = o[f];
    if (v !== undefined) parts.push(`${f}=${typeof v === 'object' ? JSON.stringify(v) : String(v)}`);
  }
  if (Array.isArray(o.pts) && !o.fromPlay) parts.push(`pts=${JSON.stringify(o.pts)}`);
  return parts.join('|');
};

/** keys for a list, with an occurrence counter so two identical authored overlays still get distinct, stable keys */
export const stableOverlayKeys = (items: Record<string, unknown>[]): string[] => {
  const seen = new Map<string, number>();
  return items.map((o) => {
    const k = stableOverlayKey(o);
    const n = seen.get(k) ?? 0;
    seen.set(k, n + 1);
    return n ? `${k}#${n}` : k;
  });
};
