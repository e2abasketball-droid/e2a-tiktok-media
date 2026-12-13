#!/usr/bin/env python3
"""E2A Dynamic Tactical Framing + Player Visibility Validation (2026-12-06, Box Elevator V3).

Same camera maths as src/t3d/camera3d.ts (orbit -> pos/up, keys blended with inOut ease, distance in log space) and
three.js lookAt/perspective (vertical fov), so a player's projected screen position here is the one in the render.

1) Library (imported by edit generators):
     project(orbit, p3, aspect)            -> (ndc_x, ndc_y, depth)  ndc in [-1, 1], +y = up
     fit_orbit(points3, yaw, pitch, fov, aspect, safe=(l, r, top, bottom))
                                           -> orbit (target, dist) that keeps every point inside the safe box
     The Tactical Master Camera V3 = fit_orbit over the scene's PRIMARY + SECONDARY players (feet and head), yaw/pitch
     fixed per scene (moderate diagonal, elevated), then smoothed in time (see master_keys) so it never breathes.
2) CLI validator (warnings, not hard rules):
     python3 scripts/tactical_framing.py check props.json --req req.json [--fps 30] [--json out.json] [--aspect 1.7778]
     req.json = {"<shot id>": {"ids": ["O2", "X2"], "from": 0.0, "to": 2.5, "ball": true, "rim": false}, ...}
     (from/to in shot-local seconds; the split view of a shot is "<shot id>/split";
     a list of such dicts checks successive phases of one shot, reported as "<id>#1", "<id>#2"...).
     Reports per shot: frames with a required element OUT of frame, CUT (partly outside), at the EDGE (< 4 % margin),
     under the subtitle band, or too SMALL (body < 4 % of frame height).
"""
import json, math, sys

RAD = math.pi / 180
SUB_BAND = (1540 / 1920, 1700 / 1920)      # subtitle block (fraction of height from the top), E2A reel default


def _back(yaw):
    return (-math.sin(yaw * RAD), math.cos(yaw * RAD))


def cam_of(o):
    p = o['pitch'] * RAD
    bx, by = _back(o['yaw'])
    t = o['target']
    pos = (t[0] + o['dist'] * math.sin(p) * bx, t[1] + o['dist'] * math.sin(p) * by, t[2] + o['dist'] * math.cos(p))
    up = (-math.cos(p) * bx, -math.cos(p) * by, math.sin(p))
    return pos, tuple(t), up


def _sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def _dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def _cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def _norm(a):
    L = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / L, a[1] / L, a[2] / L)


def project(o, p3, aspect):
    pos, tgt, up = cam_of(o)
    z = _norm(_sub(pos, tgt))                       # three.js lookAt basis
    x = _norm(_cross(up, z))
    y = _cross(z, x)
    d = _sub(p3, pos)
    depth = -_dot(d, z)
    th = math.tan(o['fov'] * RAD / 2)
    if depth <= 1e-3:
        return (9.0, 9.0, depth)
    return (_dot(d, x) / depth / (th * aspect), _dot(d, y) / depth / th, depth)


def body_pts(xy, head=1.95):
    return [(xy[0], xy[1], 0.0), (xy[0], xy[1], head), (xy[0] + 0.3, xy[1], 1.0), (xy[0] - 0.3, xy[1], 1.0)]


def fit_orbit(points, yaw, pitch, fov, aspect, safe=(0.06, 0.06, 0.16, 0.20), z=0.6, dmin=6.0, dmax=24.0, target0=None):
    """smallest distance (and its target) that keeps all `points` (engine x, y, z) inside the safe box.
    safe = (left, right, top, bottom) margins as fractions of the frame (top keeps titles/chips clear, bottom subtitles)."""
    lo_x, hi_x = -1 + 2 * safe[0], 1 - 2 * safe[1]
    lo_y, hi_y = -1 + 2 * safe[3], 1 - 2 * safe[2]
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    tx, ty = target0 if target0 else (cx, cy)

    def box(tx, ty, d):
        o = {'target': [tx, ty, z], 'dist': d, 'pitch': pitch, 'yaw': yaw, 'fov': fov}
        pr = [project(o, p, aspect) for p in points]
        return min(q[0] for q in pr), max(q[0] for q in pr), min(q[1] for q in pr), max(q[1] for q in pr)

    def centre(d, tx, ty):
        # Newton steps on the target so the projected box sits in the middle of the safe box
        for _ in range(12):
            x0, x1, y0, y1 = box(tx, ty, d)
            ex = (x0 + x1) / 2 - (lo_x + hi_x) / 2
            ey = (y0 + y1) / 2 - (lo_y + hi_y) / 2
            if abs(ex) < 1e-3 and abs(ey) < 1e-3:
                break
            h = 0.05
            bx1 = box(tx + h, ty, d); by1 = box(tx, ty + h, d)
            j = [[((bx1[0] + bx1[1]) / 2 - (x0 + x1) / 2) / h, ((by1[0] + by1[1]) / 2 - (x0 + x1) / 2) / h],
                 [((bx1[2] + bx1[3]) / 2 - (y0 + y1) / 2) / h, ((by1[2] + by1[3]) / 2 - (y0 + y1) / 2) / h]]
            det = j[0][0] * j[1][1] - j[0][1] * j[1][0]
            if abs(det) < 1e-9:
                break
            tx -= (j[1][1] * ex - j[0][1] * ey) / det
            ty -= (-j[1][0] * ex + j[0][0] * ey) / det
        return tx, ty

    lo, hi = dmin, dmax
    best = None
    for _ in range(22):
        d = (lo + hi) / 2
        tx, ty = centre(d, tx, ty)
        x0, x1, y0, y1 = box(tx, ty, d)
        if x0 >= lo_x and x1 <= hi_x and y0 >= lo_y and y1 <= hi_y:
            best = (tx, ty, d); hi = d
        else:
            lo = d
    if best is None:
        best = (tx, ty, dmax)
    return {'target': [round(best[0], 3), round(best[1], 3), z], 'dist': round(best[2], 3), 'pitch': pitch, 'yaw': yaw, 'fov': fov}


def smooth_series(vals, k=2):
    out = []
    for i in range(len(vals)):
        a, b = max(0, i - k), min(len(vals), i + k + 1)
        out.append(sum(vals[a:b]) / (b - a))
    return out


def master_keys(samples, max_speed=1.6, max_zoom=0.12, widen_only=True):
    """samples = [(shot_t, orbit)] -> camera keys with temporal damping: target moves at most `max_speed` m/s,
    distance changes at most `max_zoom` (fraction) per second, and the distance never shrinks back inside one move
    (no breathing): a camera that has widened stays wide until the next scene."""
    if not samples:
        return []
    xs = smooth_series([o['target'][0] for _, o in samples]); ys = smooth_series([o['target'][1] for _, o in samples])
    ds = [o['dist'] for _, o in samples]
    run = []
    m = 0
    for d in ds:                         # monotone: keep the widest so far
        m = max(m, d) if widen_only else d; run.append(m)
    if not widen_only:
        run = smooth_series(run, 3)
    for i in range(len(run) - 2, -1, -1):   # anticipate: start widening early enough that the zoom cap never lags the action
        dt = max(1e-3, samples[i + 1][0] - samples[i][0])
        run[i] = max(run[i], run[i + 1] / (1 + max_zoom * dt))
    keys, prev = [], None
    for i, (t, o) in enumerate(samples):
        tx, ty, d = xs[i], ys[i], run[i]
        if prev is not None:
            dt = max(1e-3, t - prev[0])
            dx, dy = tx - prev[1], ty - prev[2]
            L = math.hypot(dx, dy)
            if L > max_speed * dt:
                tx, ty = prev[1] + dx * max_speed * dt / L, prev[2] + dy * max_speed * dt / L
            d = min(d, prev[3] * (1 + max_zoom * dt) + 1e-6)
            d = max(d, prev[3] * (1 - max_zoom * dt))
        rig = {'type': 'orbit', 'target': [round(tx, 3), round(ty, 3), o['target'][2]], 'dist': round(d, 3), 'pitch': o['pitch'], 'yaw': o['yaw'], 'fov': o['fov']}
        keys.append({'at': round(t, 3), 'rig': rig, **({'ease': 'linear'} if prev is not None else {})})
        prev = (t, tx, ty, d)
    return keys


# --------------------------------------------------------------------------------------------- validator (CLI)
EASE = {'linear': lambda u: u, 'inOut': lambda u: 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2,
        'out': lambda u: 1 - (1 - u) ** 3, 'in': lambda u: u ** 3, 'hold': lambda u: 0.0}


def pos_at(track, t):
    if t <= track[0][0]:
        return track[0][1:3]
    for a, b in zip(track, track[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
    return track[-1][1:3]


def remap_pt(rm, lt):
    if lt <= rm[0][0]:
        return rm[0][1]
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if a <= lt <= b:
            return pa + (pb - pa) * (lt - a) / max(1e-9, b - a)
    return rm[-1][1]


def rig_orbit(play, r, pt):
    tg = r['target']
    if isinstance(tg, dict):
        ids = tg['follow'] if isinstance(tg['follow'], list) else [tg['follow']]
        ps = [pos_at(play['tracks'][i], pt) for i in ids]
        tg = [sum(p[0] for p in ps) / len(ps) + tg.get('offset', [0, 0])[0], sum(p[1] for p in ps) / len(ps) + tg.get('offset', [0, 0])[1], tg.get('z', 1.0)]
    return {'target': tg, 'dist': r['dist'], 'pitch': r['pitch'], 'yaw': r['yaw'], 'fov': r['fov']}


def cam_at(play, keys, lt, pt):
    if len(keys) == 1 or lt <= keys[0]['at']:
        return rig_orbit(play, keys[0]['rig'], pt)
    for a, b in zip(keys, keys[1:]):
        if a['at'] <= lt <= b['at']:
            u = (lt - a['at']) / max(1e-6, b['at'] - a['at'])
            e = EASE[b.get('ease', 'inOut')](u)
            A, B = rig_orbit(play, a['rig'], pt), rig_orbit(play, b['rig'], pt)
            dy = B['yaw'] - A['yaw']
            while dy > 180: dy -= 360
            while dy < -180: dy += 360
            return {'target': [A['target'][i] + (B['target'][i] - A['target'][i]) * e for i in range(3)],
                    'dist': math.exp(math.log(A['dist']) + (math.log(B['dist']) - math.log(A['dist'])) * e),
                    'pitch': A['pitch'] + (B['pitch'] - A['pitch']) * e, 'yaw': A['yaw'] + dy * e, 'fov': A['fov'] + (B['fov'] - A['fov']) * e}
    return rig_orbit(play, keys[-1]['rig'], pt)


def ball_at(play, pt):
    b = play.get('ball')
    if isinstance(b, list) and b and isinstance(b[0], list):
        p = pos_at(b, pt)
        return [p[0], p[1], 1.2]
    return None


def check(props_path, req_path, fps=30, out=None, aspect=1080 / 1920):
    ep = json.load(open(props_path))['episode']
    req = json.load(open(req_path))
    plays = ep['plays']
    shots = ep['shots']
    total = ep['words'][-1]['end'] + ep['tail']
    report = {}
    for si, s in enumerate(shots):
        end = shots[si + 1]['at'] if si + 1 < len(shots) else total
        views = [(s['id'], s, 1.0)]
        if s.get('split'):
            r = s['split'].get('ratio', 0.5)
            views = [(s['id'], s, r), (s['id'] + '/split', s['split'], 1 - r)]
        for vid, v, frac in views:
            rqs = req.get(vid)
            if not rqs:
                continue
            for ph, rq in enumerate(rqs if isinstance(rqs, list) else [rqs]):
                _check_view(report, vid + (f'#{ph + 1}' if isinstance(rqs, list) else ''), s, v, rq, plays, frac, end, fps, aspect)
    if out:
        json.dump(report, open(out, 'w'), indent=1)
    return report


def _check_view(report, vid, s, v, rq, plays, frac, end, fps, aspect0=1080 / 1920):
    base = vid.split('#')[0]
    play = plays[v['play'] if base.endswith('/split') else s['play']]
    aspect = aspect0 / frac      # 9:16 reels by default; --aspect 1.7778 for 16:9 (E2A Learn)
    issues = {}
    n = 0
    f0, f1 = s['at'] + rq.get('from', 0), s['at'] + min(rq.get('to', 1e9), end - s['at'])
    t = f0
    while t < f1 - 1e-6:
        lt = t - s['at']
        pt = remap_pt(v['remap'], lt)
        o = cam_at(play, v['camera'], lt, pt)
        items = [(i, body_pts(pos_at(play['tracks'][i], pt))) for i in rq['ids']]
        if rq.get('rim'):
            items.append(('RIM', [(0, 1.575, 3.05), (0.25, 1.575, 3.05), (-0.25, 1.575, 3.05)]))
        n += 1
        for name, pts in items:
            pr = [project(o, p, aspect) for p in pts]
            ins = [abs(q[0]) <= 1 and abs(q[1]) <= 1 for q in pr]
            kind = None
            if not any(ins):
                kind = 'OUT'
            elif not all(ins):
                kind = 'CUT'
            elif any(abs(q[0]) > 0.92 or abs(q[1]) > 0.92 for q in pr):
                kind = 'EDGE'
            elif name != 'RIM':
                h = abs(pr[1][1] - pr[0][1]) / 2
                if h < 0.04:
                    kind = 'SMALL'
                elif not base.endswith('/split') and frac == 1.0:
                    fy = (1 - pr[0][1]) / 2
                    if SUB_BAND[0] <= fy <= SUB_BAND[1] and not s.get('noSubs'):
                        kind = 'SUBS'
            if kind:
                issues.setdefault(name, {}).setdefault(kind, []).append(round(t, 2))
        t += 1 / fps
    summ = {k: {kk: {'frames': len(vv), 'from': vv[0], 'to': vv[-1]} for kk, vv in d.items()} for k, d in issues.items()}
    report[vid] = {'frames': n, 'issues': summ}
    bad = sum(vv['frames'] for d in summ.values() for kk, vv in d.items() if kk in ('OUT', 'CUT'))
    print(f"{'WARN' if bad else 'OK  '} {vid:12s} {n:4d} fr  " + '; '.join(f"{k}: " + ', '.join(f"{kk} {vv['frames']}fr {vv['from']}-{vv['to']}s" for kk, vv in d.items()) for k, d in summ.items()))


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['check'])
    ap.add_argument('props'); ap.add_argument('--req', required=True); ap.add_argument('--fps', type=int, default=30); ap.add_argument('--json')
    ap.add_argument('--aspect', type=float, default=1080 / 1920, help='width / height (default 9:16; 1.7778 = 16:9)')
    a = ap.parse_args()
    check(a.props, a.req, a.fps, a.json, a.aspect)
