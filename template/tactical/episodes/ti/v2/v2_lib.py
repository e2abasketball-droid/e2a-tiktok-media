#!/usr/bin/env python3
"""PROJECT TRIPLE IMPACT V2 - E2A VISUAL SYSTEM V2 helpers (owner brief 2026-12-10 10:51Z), on top of ti_lib (V1, untouched).

What is new here (all reusable, all computed from the validated play coordinates):
  * MOBILE-FIRST TACTICAL CAMERA  mcam(): for one situation it fits THREE candidate framings
      C1 = the V1 perspective (diagonal), C2 = elevated, closer, basket at the top (yaw 0, pitch ~32), C3 = near overhead (yaw 0, pitch ~16)
    on the bodies that matter (+ rim, + label spots) with mobile safe margins, measures the mean projected player height in px
    (1080x1920) and returns the chosen one + a report row (CAMERA_REPORT). Choice rule: the largest players among the candidates
    that keep the court orientation of the comparison (basket at the top) - C1 is only used for isolated cinematic moments.
  * DYNAMIC LABEL PLACEMENT  place_label(): the floor number of a defensive line is put on the free spot (8 directions around
    the line centre, sampled over the shot) farthest from every player and from the rim, so a number never sits on an attacker.
  * FORMATION COUNTING V2  count_ov(): gold outline on exactly the counted defenders, line band + BIG floor number (2 / 3)
    per line in the counting order (2-3: the two up top, then the three; 3-2: the three, then the two), old numbers removed.
  * RESPONSIBILITY MAP V2 / COVERAGE MERGE V2  cells(): respCells overlay (zonev2.tsx).
  * DYNAMIC SPACE COMPRESSION V2  drive_win() (driveWindow) + shot_space() (spaceReveal: shrinks with the real closeout).
  * PASSING WINDOW REVEAL  pass_win() (corridor), CORNER VULNERABILITY corner_zone() (respMap rect, red), DEFENSIVE ROTATION
    TRACKING = droute() trails with decay + prev() ghost marks (ti_lib)."""
import json, math, os, sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(D))
from ti_lib import (ALL, CYAN, DEF, GOLD, GREEN, OFF, PL, RED, RIM, RIM3, WHITE, YEL, CHAINS, body_pts, fit_orbit, pos, r3)  # noqa: E402,F401
from tactical_framing import project  # noqa: E402

ASPECT = 1080 / 1920
SAFE2 = (0.04, 0.10, 0.17, 0.19)        # left, right (IG action rail), top (one title line), bottom (subtitles at y~1600)
CAMERA_REPORT = []


def words2(v):
    return json.load(open(os.path.join(D, f'tiv2{v}.words.json')))


def px_height(cam, plays_times, ids):
    hs = []
    for play, ts in plays_times:
        for t in ts:
            for i in ids:
                x, y = pos(play, i, t)
                a = project(cam, (x, y, 0.0), ASPECT); b = project(cam, (x, y, 1.95), ASPECT)
                hs.append(abs(b[1] - a[1]) / 2 * 1920)
    return round(sum(hs) / len(hs), 1)


def fit(plays_times, ids, yaw, pitch, fov, extra=(), safe=SAFE2, dmax=40, aspect=ASPECT):
    P = []
    for play, ts in plays_times:
        for t in ts:
            for i in ids:
                P += body_pts(pos(play, i, t))
    return {'type': 'orbit', **fit_orbit(P + list(extra), yaw, pitch, fov, aspect, safe=safe, dmin=6.0, dmax=dmax, z=0.6)}


def px_per_m(cam, at=(0.0, 4.0)):
    a = project(cam, (at[0], at[1], 0.0), ASPECT); b = project(cam, (at[0] + 1.0, at[1], 0.0), ASPECT)
    return round(abs(b[0] - a[0]) / 2 * 1080, 1)


def mcam(name, plays_times, ids, extra=RIM3, c1=(-40, 40, 44), c2=(0, 38, 38), c3=(0, 18, 40), pick='C2', safe=SAFE2, c1_ids=None, aspect=ASPECT):
    """fit the three candidates, measure, return the chosen camera (pick = 'C1'|'C2'|'C3'|'auto')"""
    cands = {'C1': c1, 'C2': c2, 'C3': c3}
    res = {}
    for k, (yw, pi, fv) in cands.items():
        # C1 = the V1 framing: the V1 master camera framed all ten players (+ corners) at the diagonal
        c = fit(plays_times, (c1_ids or ALL) if k == 'C1' else ids, yw, pi, fv, extra, safe if k != 'C1' else (0.05, 0.12, 0.2, 0.22), aspect=aspect)
        res[k] = (c, px_height(c, plays_times, DEF), px_per_m(c))
    if pick == 'auto':
        pick = max(('C2', 'C3'), key=lambda k: res[k][2])
    CAMERA_REPORT.append({'shot': name, **{k: {'yaw_pitch_fov': cands[k], 'player_px': res[k][1], 'floor_px_per_m': res[k][2]} for k in res},
                          'chosen': pick, 'player_px_gain_vs_C1_pct': round(100 * (res[pick][1] / res['C1'][1] - 1), 1),
                          'floor_scale_gain_vs_C1_pct': round(100 * (res[pick][2] / res['C1'][2] - 1), 1)})
    return res[pick][0]


def place_label(play, ids, ts, size=2.0, avoid_rim=1.6, extra_avoid=()):
    pts = [pos(play, i, t) for t in ts for i in ids]
    c = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    others = [pos(play, j, t) for t in ts for j in ALL]
    best = None
    for k in range(8):
        a = k * math.pi / 4
        for R in (1.3, 1.7, 2.1):
            q = (c[0] + math.cos(a) * R, c[1] + math.sin(a) * R)
            if abs(q[0]) > 6.6 or q[1] < 0.6 or q[1] > 9.6:
                continue
            dmin = min(math.hypot(q[0] - o[0], q[1] - o[1]) for o in others)
            dr = math.hypot(q[0] - RIM[0], q[1] - RIM[1])
            dex = min([math.hypot(q[0] - e[0], q[1] - e[1]) for e in extra_avoid] or [9])
            score = min(dmin, 1.9) * 2 + min(dr, avoid_rim) + min(dex, 2.2) - 0.35 * R
            if best is None or score > best[0]:
                best = (score, q)
    return [r3(best[1][0] - c[0]), r3(best[1][1] - c[1])], (r3(best[1][0]), r3(best[1][1]))


def ring(p, fr, to, color=GOLD, lite=False, size=1.12):
    return {'type': 'ring', 'player': p, 'lite': lite, 'size': size, 'color': color, 'from': r3(fr), 'to': r3(to)}


def count_ov(z, play, ts, t_a, t_b, to, size=2.1, band=1.2, yaw=0, rings=True, ring_to=None):
    """FORMATION COUNTING V2. t_a = first line appears (overlay seconds), t_b = second line; returns (ov list, label spots)"""
    groups, spots, ov = [], [], []
    taken = []
    for gi, (ids, lab) in enumerate(CHAINS[z]['groups']):
        off, spot = place_label(play, ids, ts, extra_avoid=taken)
        taken.append(spot); spots.append(spot)
        groups.append({'ids': ids, 'label': lab, 'labelOffset': off})
        ov.append({'type': 'zoneLinks', 'chains': [ids], 'links2': [], 'color': GOLD, 'width': 0.11, 'gap': 0.55, 'opacity': 0.95, 'nodes': False,
                   'from': r3(t_a if gi == 0 else t_b), 'to': r3(to)})
        if rings:
            for p in ids:
                ov.append(ring(p, (t_a if gi == 0 else t_b) - 0.05, ring_to if ring_to is not None else to, GOLD, False, 1.08))
    ov.insert(0, {'type': 'formation', 'groups': groups, 'stagger': r3(max(0.0, t_b - t_a)), 'yaw': yaw, 'color': GOLD, 'band': band,
                  'labelSize': size, 'from': r3(t_a), 'to': r3(to)})
    return ov, spots


def cells(fr, to, focus=None, merge=None, ids=None, op=0.24, stagger=0.12, rx=2.3, ry=2.0, color=CYAN):
    o = {'type': 'respCells', 'ids': ids or DEF, 'rx': rx, 'ry': ry, 'gap': 0.45, 'color': color, 'opacity': op, 'stagger': stagger,
         'from': r3(fr), 'to': r3(to)}
    if focus:
        o['focus'] = [[r3(a), list(b)] + ([c] if c is not None else []) for a, b, c in focus]
    if merge:
        o['merge'] = merge
    return o


def drive_win(player, defenders, on, off, fr, to, target=(0.0, 1.575)):
    return {'type': 'driveWindow', 'player': player, 'target': list(target), 'defenders': defenders, 'on': r3(on), 'off': r3(off),
            'maxLen': 5.0, 'halfAngle': 24, 'from': r3(fr), 'to': r3(to)}


def shot_space(player, defenders, fr, to, min_free=0.9, max_r=1.5):
    return {'type': 'spaceReveal', 'player': player, 'defenders': defenders, 'minFree': min_free, 'maxR': max_r, 'from': r3(fr), 'to': r3(to)}


def pass_win(src, dst, defenders, t1, fr, to, dst_t=None):
    o = {'type': 'corridor', 'src': src, 'dst': dst, 'defenders': defenders, 't1': r3(t1), 'from': r3(fr), 'to': r3(to)}
    if dst_t is not None:
        o['dstT'] = r3(dst_t)
    return o


def corner_zone(side, fr, to, label='CORNER', yaw=0):
    """side +1 = engine +x corner; red dashed-look stadium over the corner three spot"""
    x = 6.55 * side
    return {'type': 'respMap', 'yaw': yaw, 'from': r3(fr), 'to': r3(to),
            'zones': [{'id': 'corner', 'rect': [x, 1.35, 1.7, 2.6], 'color': RED, 'opacity': 0.2, 'radius': 0.7, 'label': label,
                       'labelAt': [x - 0.3 * side, 3.25], 'labelSize': 0.62, 'at': 0.0}]}


def droute(p, t0, t1, fr, to, color=CYAN, decay=0.8, width=0.1):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': True, 'trail': True, 'width': width,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def threat(p, fr, to, text=None, color=RED, dy=-34):
    o = [ring(p, fr, to, color, False, 1.15)]
    if text:
        o.append({'type': 'pin', 'player': p, 'text': text, 'tone': 'red' if color == RED else ('green' if color == GREEN else 'gold'),
                  'from': r3(fr), 'to': r3(to), 'size': 30, 'z': 2.0, 'dy': dy})
    return o


def sub_groups(W, maxw=4):
    """subtitle blocks: break after punctuation, never more than maxw words"""
    g, n = [], 0
    for i, w in enumerate(W):
        n += 1
        if w['text'][-1] in '.,?:!' or n == maxw or i == len(W) - 1:
            g.append(n); n = 0
    return g


def widx(W, text, occ=0):
    cs = text != text.lower()      # a capitalised query matches case-sensitively (sentence starts)
    ks = [i for i, w in enumerate(W) if (w['text'].strip('.,?:!') == text if cs else w['text'].lower().strip('.,?:!') == text)]
    return ks[occ]
