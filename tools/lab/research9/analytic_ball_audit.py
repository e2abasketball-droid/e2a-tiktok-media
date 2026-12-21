#!/usr/bin/env python3
"""research9: audit of the engine's ANALYTIC ball against physics, from an engine frame dump (read-only).

For every in-flight segment (fl = pass/shot/layup) it fits the vertical acceleration (should be -9.81 m/s^2 for a free
ball) and, for the free ball after a shot (no holder, not in flight), detects floor bounces: apex heights, intervals and
the implied restitution, plus the physics check  interval ~ 2*sqrt(2*(apex-r)/g)  (a real bounce gets SHORTER as it gets
lower; a constant interval is the signature of the |sin| bounce model).
Usage: python3 -I tools/lab/research9/analytic_ball_audit.py dump1.json [dump2.json ...] [--json out.json]
Dump: cd template && node --experimental-strip-types scripts/dump-play-frames.mts <play.json> <out.json> 120
"""
import json
import math
import sys

G, R = 9.81, 0.121


def segments(frames, pred):
    seg = []
    for f in frames:
        if pred(f):
            seg.append(f)
        elif seg:
            yield seg
            seg = []
    if seg:
        yield seg


def fit_az(seg):
    # least-squares z = a t^2 + b t + c  -> az = 2a
    n = len(seg)
    if n < 6:
        return None
    t0 = seg[0]['t']
    ts = [f['t'] - t0 for f in seg]
    zs = [f['B'][2] for f in seg]
    # normal equations 3x3
    S = [[sum(t ** (i + j) for t in ts) for j in range(3)] for i in range(3)]
    Y = [sum(z * t ** i for t, z in zip(ts, zs)) for i in range(3)]
    # solve via Cramer (small, fine)
    def det(M):
        return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
                + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    D = det(S)
    if abs(D) < 1e-12:
        return None
    M2 = [[S[i][j] if j != 2 else Y[i] for j in range(3)] for i in range(3)]
    a = det(M2) / D
    resid = 0.0
    M1 = [[S[i][j] if j != 1 else Y[i] for j in range(3)] for i in range(3)]
    M0 = [[S[i][j] if j != 0 else Y[i] for j in range(3)] for i in range(3)]
    b, c = det(M1) / D, det(M0) / D
    resid = max(abs(a * t * t + b * t + c - z) for t, z in zip(ts, zs))
    return {'az': round(2 * a, 2), 'dur': round(ts[-1], 3), 'max_resid_m': round(resid, 4)}


def bounces(seg):
    zs = [f['B'][2] for f in seg]
    ts = [f['t'] for f in seg]
    contacts = [ts[i] for i in range(1, len(zs) - 1) if zs[i] <= zs[i - 1] and zs[i] < zs[i + 1] and zs[i] < 0.2]
    apex = [zs[i] for i in range(1, len(zs) - 1) if zs[i] >= zs[i - 1] and zs[i] > zs[i + 1] and zs[i] > 0.2]
    out = []
    for k in range(len(contacts) - 1):
        a = [z for t, z in zip(ts, zs) if contacts[k] < t < contacts[k + 1]]
        if not a:
            continue
        h = max(a) - R
        dt = contacts[k + 1] - contacts[k]
        out.append({'apex_m': round(max(a), 3), 'interval_s': round(dt, 3),
                    'physical_interval_s': round(2 * math.sqrt(2 * max(h, 0) / G), 3)})
    return {'contacts': len(contacts), 'first_apex': round(apex[0], 3) if apex else None, 'bounces': out}


def split_kinks(seg, jump=1.0):
    """split a flight where the vertical velocity jumps (ring contact: shot -> rebound share fl='shot')"""
    out, cur = [], seg[:2]
    for k in range(2, len(seg)):
        dt1 = seg[k - 1]['t'] - seg[k - 2]['t']
        dt2 = seg[k]['t'] - seg[k - 1]['t']
        v1 = (seg[k - 1]['B'][2] - seg[k - 2]['B'][2]) / max(dt1, 1e-9)
        v2 = (seg[k]['B'][2] - seg[k - 1]['B'][2]) / max(dt2, 1e-9)
        if abs(v2 - v1) > jump:
            out.append(cur)
            cur = [seg[k - 1]]
        cur.append(seg[k])
    out.append(cur)
    return out


def audit(path):
    d = json.load(open(path))
    fr = d['frames']
    res = {'dump': path, 'play': d.get('play'), 'flights': [], 'free': []}
    for seg0 in segments(fr, lambda f: bool(f.get('fl'))):
        for seg in split_kinks(seg0):
            r = fit_az(seg)
            if r:
                r['type'] = seg[0]['fl']
                r['t0'] = round(seg[0]['t'], 3)
                r['az_err_pct'] = round(100 * (r['az'] + G) / G, 1)
                res['flights'].append(r)
    for seg in segments(fr, lambda f: not f.get('fl') and not f.get('h')):
        if len(seg) > 20:
            b = bounces(seg)
            b['t0'] = round(seg[0]['t'], 3)
            b['dur'] = round(seg[-1]['t'] - seg[0]['t'], 3)
            res['free'].append(b)
    return res


def main(argv):
    out = None
    if '--json' in argv:
        i = argv.index('--json')
        out = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    rs = [audit(p) for p in argv]
    txt = json.dumps(rs, indent=1)
    if out:
        open(out, 'w').write(txt)
    print(txt)


if __name__ == '__main__':
    main(sys.argv[1:])
