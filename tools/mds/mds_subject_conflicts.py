#!/usr/bin/env python3
"""E2A MDS v1 — subtitle vs protected-subject conflict detector (module `subs`).

Owner rule: text never covers the ball, players, faces, the rim or the advantage. For every subtitle group this tool
chooses ONE stable position (it never moves inside a group) among slots (bottom band = default, top band, mid), using a
Viterbi pass over the groups: cost = covered subject area x weight + slot preference + a switch penalty (hysteresis:
the subtitle does not jump for a marginal gain, and returns to the default only when the default is clean).
Groups that no slot can clear are REPORTED (the editor must reframe, shorten or drop the text).

Inputs
  subs.json      output of mds_subs.py (groups with start/end/lines)
  subjects.json  {"frame":{"w":1080,"h":1920}, "tracks":[{"id":"ball","kind":"ball",
                   "keys":[{"t":0.0,"x":..,"y":..,"w":..,"h":..}, ...]}]}   (boxes in px, linear between keys;
                   a track exists only between its first and last key)
Output
  positions.json {"groups":[{"id","slot","y","box","cost","cleared","costs":{slot:cost}}], "report":{...}}
  and, with --write-into, each subs group gets "slot" and "y" (SubtitleTrack reads them).

  python3 tools/mds/mds_subject_conflicts.py subs.json subjects.json --out positions.json [--write-into subs.json]
"""
import argparse, json

MARGIN = {'ball': 40, 'face': 32, 'player': 12, 'rim': 24, 'advantage': 24, 'logo': 16, 'text': 12, 'other': 8}
WEIGHT = {'ball': 4.0, 'face': 3.0, 'rim': 2.5, 'advantage': 2.5, 'player': 2.0, 'logo': 1.0, 'text': 1.0, 'other': 1.0}
# Slot anchors at 1080x1920 (top y of the text block). Bottom = owner default (y 1290 band, above the IG caption zone).
SLOTS_9x16 = {'bottom': 1290, 'top': 300, 'mid': 1010}
SLOTS_16x9 = {'bottom': 846, 'top': 90, 'mid': 600}
PREF = {'bottom': 0.0, 'top': 0.10, 'mid': 0.15}  # preference cost (bottom is the reading habit)
CFG = {'font_px': 64, 'font_min': 56, 'max_w': 860, 'line_h': 1.12, 'char_w': 0.47, 'pad': 18, 'switch_penalty': 0.08, 'sample_dt': 1 / 15,
       'clean_eps': 1e-4}


def text_box(lines, slot_y, fw, cfg):
    # same auto size as SubtitleTrack: the longest line fits max_w, clamped to [font_min, font_px]
    k = fw / 1080
    longest = max(1, max(len(l) for l in lines))
    fs = max(cfg['font_min'], min(cfg['font_px'], cfg['max_w'] / (longest * cfg['char_w']))) * k
    w = min(cfg['max_w'] * k, longest * fs * cfg['char_w']) + 2 * cfg['pad']
    h = len(lines) * fs * cfg['line_h'] + 2 * cfg['pad'] * 0.6
    return {'x': (fw - w) / 2, 'y': slot_y - cfg['pad'] * 0.6, 'w': w, 'h': h}


def box_at(track, t):
    ks = track['keys']
    if not ks or t < ks[0]['t'] - 1e-9 or t > ks[-1]['t'] + 1e-9:
        return None
    for a, b in zip(ks, ks[1:]):
        if a['t'] <= t <= b['t']:
            u = 0 if b['t'] == a['t'] else (t - a['t']) / (b['t'] - a['t'])
            return {k: a[k] + (b[k] - a[k]) * u for k in ('x', 'y', 'w', 'h')}
    return {k: ks[-1][k] for k in ('x', 'y', 'w', 'h')}


def inflate(b, m):
    return {'x': b['x'] - m, 'y': b['y'] - m, 'w': b['w'] + 2 * m, 'h': b['h'] + 2 * m}


def covered(a, b):
    """fraction of b covered by a"""
    x, y = max(a['x'], b['x']), max(a['y'], b['y'])
    x2, y2 = min(a['x'] + a['w'], b['x'] + b['w']), min(a['y'] + a['h'], b['y'] + b['h'])
    ar = max(0, b['w']) * max(0, b['h'])
    return (max(0, x2 - x) * max(0, y2 - y) / ar) if ar else 0.0


def slot_cost(group, slot_y, tracks, fw, cfg):
    tb = text_box(group['lines'], slot_y, fw, cfg)
    t, worst, hits = group['start'], 0.0, set()
    n = 0
    while t <= group['end'] + 1e-9:
        c = 0.0
        for tr in tracks:
            b = box_at(tr, t)
            if b is None:
                continue
            k = tr.get('kind', 'other')
            ov = covered(tb, inflate(b, MARGIN.get(k, 8)))
            if ov > 0:
                c += ov * tr.get('weight', WEIGHT.get(k, 1.0)); hits.add(tr.get('id', k))
        worst = max(worst, c)
        t += cfg['sample_dt']; n += 1
    return worst, tb, sorted(hits)


def solve(subs, subjects, cfg=None, slots=None):
    cfg = {**CFG, **(cfg or {})}
    fw, fh = subjects.get('frame', {}).get('w', 1080), subjects.get('frame', {}).get('h', 1920)
    slots = slots or (SLOTS_9x16 if fh > fw else SLOTS_16x9)
    names = list(slots)
    groups = subs['groups']
    tracks = subjects.get('tracks', [])
    C = []
    for g in groups:
        row = {}
        for s in names:
            c, tb, hits = slot_cost(g, slots[s], tracks, fw, cfg)
            row[s] = (c, tb, hits)
        C.append(row)
    # Viterbi: overlap cost dominates (x10), then preference, then switching
    INF = 1e18
    dp = [{s: (C[0][s][0] * 10 + PREF.get(s, 0.1), None) for s in names}] if groups else []
    for i in range(1, len(groups)):
        cur = {}
        for s in names:
            base = C[i][s][0] * 10 + PREF.get(s, 0.1)
            best = (INF, None)
            for p in names:
                v = dp[i - 1][p][0] + base + (0 if p == s else cfg['switch_penalty'])
                if v < best[0]:
                    best = (v, p)
            cur[s] = best
        dp.append(cur)
    path = []
    if groups:
        s = min(names, key=lambda k: dp[-1][k][0])
        for i in range(len(groups) - 1, -1, -1):
            path.append(s); s = dp[i][s][1]
        path.reverse()
    out, uncleared, moves = [], [], 0
    for i, (g, s) in enumerate(zip(groups, path)):
        c, tb, hits = C[i][s]
        cleared = c <= cfg['clean_eps']
        if not cleared:
            uncleared.append({'id': g['id'], 'text': g.get('text'), 'slot': s, 'cost': round(c, 4), 'subjects': hits})
        if i and path[i - 1] != s:
            moves += 1
        out.append({'id': g['id'], 'slot': s, 'y': slots[s], 'box': {k: round(v, 1) for k, v in tb.items()},
                    'cost': round(c, 4), 'cleared': cleared, 'covers': hits,
                    'costs': {k: round(C[i][k][0], 4) for k in names},
                    'default_conflict': C[i][names[0]][0] > cfg['clean_eps']})
    rep = {'n_groups': len(groups), 'moved_from_default': sum(1 for o in out if o['slot'] != names[0]),
           'position_changes': moves, 'uncleared': uncleared,
           'default_conflicts': sum(1 for o in out if o['default_conflict']), 'slots': slots}
    return {'meta': {'tool': 'mds_subject_conflicts.py v1', 'frame': {'w': fw, 'h': fh}, 'cfg': cfg}, 'groups': out, 'report': rep}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('subs'); ap.add_argument('subjects'); ap.add_argument('--out', required=True)
    ap.add_argument('--write-into', help='write slot/y into this subs json (may be the input)')
    ap.add_argument('--font-px', type=float, default=CFG['font_px'])
    ap.add_argument('--char-w', type=float, default=CFG['char_w'], help='average glyph width in em of the subtitle style')
    a = ap.parse_args(argv)
    subs, subj = json.load(open(a.subs)), json.load(open(a.subjects))
    res = solve(subs, subj, {'font_px': a.font_px, 'char_w': a.char_w})
    json.dump(res, open(a.out, 'w'), indent=1)
    if a.write_into:
        by = {o['id']: o for o in res['groups']}
        for g in subs['groups']:
            g['slot'], g['y'] = by[g['id']]['slot'], by[g['id']]['y']
        subs.setdefault('meta', {})['positions'] = a.out
        json.dump(subs, open(a.write_into, 'w'), indent=1, ensure_ascii=False)
    r = res['report']
    print(f"groups={r['n_groups']} default_conflicts={r['default_conflicts']} moved={r['moved_from_default']} "
          f"changes={r['position_changes']} uncleared={len(r['uncleared'])}")
    for o in res['groups']:
        print(f"  g{o['id']:02d} {o['slot']:6s} cost={o['cost']:.3f} costs={o['costs']} covers={o['covers']}")
    return res


if __name__ == '__main__':
    main()
