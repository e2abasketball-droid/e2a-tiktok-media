#!/usr/bin/env python3
"""E2A Innovation Lab - static audit of index-keyed overlay reuse in a Tactical3D props file (no render, < 1 s).

Overlays3D keys overlays by their index in the list of overlays live at a frame. When, between two frames, the slot at
index i passes from overlay A to a DIFFERENT overlay B of another type (an overlay starts or ends in front of others),
React reuses A's objects for B. That is the verified root cause of the ring flicker in THE LAST MAN (see
docs/innovation-lab/overlay-stability/README.md). This tool lists every such slot hand-over, per shot, with the time, so a
props file can be checked BEFORE rendering. With `episode.stableOverlays: true` the hazard is gone (report says so).

  python3 tools/lab/qc/overlay_key_audit.py PROPS.json [--fps 30] [--types ring,marker] [--json out.json]
Exit 1 when hazards on the watched types exist and stableOverlays is not set.
Note: plates-style episodes (numeric shot times). Narration-anchored times are skipped (reported as unresolved).
"""
import argparse, json, sys


def ease_out(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def fade(age, dur, fin=0.25, fout=0.25):
    return min(ease_out(age / fin) if fin > 0 else 1, ease_out((dur - age) / fout) if fout > 0 else 1)


def ident(o, n):
    return f"{n}:{o.get('type')}:{o.get('player', '')}:{o.get('color', '')}:{o.get('from')}"


def audit(ep, fps=30.0, watch=('ring',), tabs=4):
    shots = ep['shots']
    starts = [0.0 if i == 0 else float(s['at']) for i, s in enumerate(shots)]
    total = max(float(s['at']) + s['remap'][-1][0] for s in shots)
    out, unresolved, last = [], 0, {}
    for k, s in enumerate(shots):
        start, end = starts[k], (starts[k + 1] if k + 1 < len(shots) else total)
        ov = s.get('ov3') or []
        try:
            spans = [(float(o['from']), float(o['to']) if o.get('to') is not None else end - start) for o in ov]
        except (TypeError, ValueError):
            unresolved += 1
            continue
        hist = []
        f0, f1 = int(round(start * fps)), int(round(end * fps))
        for f in range(f0, f1):
            lt = f / fps - start
            live = []
            for n, (o, (a, b)) in enumerate(zip(ov, spans)):
                age, dur = lt - a, b - a
                if 0 <= age < dur:
                    # Overlays3D returns null (no element in the slot) when the fade alpha is ~0
                    drawn = fade(age, dur, o.get('fin', 0.25), o.get('fout', 0.25)) > 0.001
                    live.append((o, n, drawn))
            slots = [(ident(o, n), o['type'], o.get('player'), drawn, o) for o, n, drawn in live]
            # with --concurrency N every render tab jumps N frames: the previous frame a tab drew can be f-1 .. f-N
            seen = set()
            for d, prev in enumerate(reversed(hist), start=1):
                for i, (idn, typ, pl, drawn, o) in enumerate(slots):
                    if i < len(prev) and prev[i][3] and drawn and prev[i][0] != idn and prev[i][1] != typ and (i, idn) not in seen:
                        po = prev[i][4]
                        # verified pattern: the reused element is a plain route (unkeyed <mesh geometry=..> children)
                        sev = 'high' if po['type'] == 'route' and not po.get('decay') else 'unknown'
                        new = f'{typ} {pl or ""}'.strip()
                        lk = (s['id'], i, new)
                        if lk in last and f - last[lk] <= tabs:
                            last[lk] = f
                            continue
                        last[lk] = f
                        seen.add((i, idn))
                        out.append({'frame': f, 't': round(f / fps, 3), 'shot': s['id'], 'slot': i, 'new': new, 'lag': d, 'severity': sev,
                                    'reuses': f'{prev[i][1]} {prev[i][2] or ""}'.strip(), 'watched': typ in watch})
            hist = (hist + [slots])[-tabs:]
    return out, unresolved


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('props')
    ap.add_argument('--fps', type=float, default=30.0)
    ap.add_argument('--types', default='ring,marker,lockRing')
    ap.add_argument('--tabs', type=int, default=4, help='render concurrency to model (tabs keep their own history)')
    ap.add_argument('--json')
    a = ap.parse_args(argv)
    P = json.load(open(a.props))
    ep = P.get('episode', P)
    watch = tuple(a.types.split(','))
    hz, unres = audit(ep, a.fps, watch, a.tabs)
    stable = bool(ep.get('stableOverlays'))
    w = [h for h in hz if h['watched']]
    print(f"slot hand-overs: {len(hz)} (watched types {watch}: {len(w)}); unresolved shots: {unres}; stableOverlays={stable}")
    for h in w:
        print(f"  HAZARD[{h['severity']}] t={h['t']:7.3f} f={h['frame']:5d} shot {h['shot']:5s} slot {h['slot']}: {h['new']} reuses {h['reuses']} (lag {h['lag']})")
    if a.json:
        json.dump({'stableOverlays': stable, 'hazards': hz, 'unresolved': unres}, open(a.json, 'w'), indent=1)
    return 1 if (any(h['severity'] == 'high' for h in w) and not stable) else 0


if __name__ == '__main__':
    sys.exit(main())
