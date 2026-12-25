"""E2AL-050 gev2 remake: V5 props (21 Dec, latest) + tactical fixes found in the 25 Dec review.

F1 corner spots: attackers in the corners stood at |x| 6.70 m = ON the corner three-point line (FIBA 6.60 m + body).
   Every attacker sample (and ov3 point) in the corner zone is pushed out to 6.95 m with a smooth weight
   (full at |x|>=6.6 and y<=2.9, none at |x|<=5.9 or y>=3.6; offset smoothed over 1 s in time), so corner threes are clearly behind the line.
F2 'drop' (3:48 "Against drop, the big stays back. Pull up"): O1's pull-up was taken at 6.92 m from the rim =
   a three marked as a two. O1 now keeps attacking the space the drop concedes and pulls up at ~5.3 m (mid-range).
F3 'rev' (4:22 / 5:36 weak-side reversal three): O3 caught and shot at 6.90 m (toes on the arc); spot moved 0.2 m out.
F4 parked on the arc: attackers who stand still (>= 1 s) 6.6-7.0 m from the rim (feet on / touching the line) are moved
   radially to 7.05 m; the offset is smoothed over 1 s so the move happens while they arrive (spain, spainpop, g3, m-bigs, flare...).
Usage: python3 fix.py props.V5.json props.json
"""
import json, math, sys

BASKET = (0.0, 1.575)


def ss(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def corner_push(x, y):
    w = ss((abs(x) - 5.9) / 0.7) * (1.0 - ss((y - 2.9) / 0.7))
    if w <= 0:
        return x
    target = math.copysign(max(abs(x), 6.95), x)
    return x + (target - x) * w


def shift_window(tr, d, t0, t1):
    """add d to the samples, 0 before t0, ramp (smoothstep) to full at t1, full after"""
    for r in tr:
        s = ss((r[0] - t0) / (t1 - t0))
        r[1] = round(r[1] + d[0] * s, 4)
        r[2] = round(r[2] + d[1] * s, 4)


def box(ts, vals, half=0.5):
    out, j0, j1, acc = [], 0, 0, 0.0
    for t in ts:
        while j1 < len(ts) and ts[j1] <= t + half:
            acc += vals[j1]; j1 += 1
        while ts[j0] < t - half:
            acc -= vals[j0]; j0 += 1
        out.append(acc / (j1 - j0))
    return out


def arc_park(tr):
    """F4: still runs (v < 0.3 m/s for >= 1 s) on the arc band -> radial push to 7.05 m"""
    n = len(tr)
    ts = [r[0] for r in tr]
    v = [0.0] + [math.hypot(tr[i][1] - tr[i - 1][1], tr[i][2] - tr[i - 1][2]) / max(1e-6, ts[i] - ts[i - 1]) for i in range(1, n)]
    ox, oy = [0.0] * n, [0.0] * n
    i, hit = 0, 0
    while i < n:
        if v[i] >= 0.3:
            i += 1; continue
        j = i
        while j < n and v[j] < 0.3:
            j += 1
        if ts[j - 1] - ts[i] >= 1.0:
            x, y = tr[(i + j) // 2][1], tr[(i + j) // 2][2]
            d = math.hypot(x, y - BASKET[1])
            if y > 2.99 and 6.6 <= d < 7.0:
                k = (7.05 - d) / d
                for m in range(i, j):
                    ox[m], oy[m] = x * k, (y - BASKET[1]) * k
                hit += 1
        i = j
    if not hit:
        return 0
    ox, oy = box(ts, ox), box(ts, oy)
    for r, a, b in zip(tr, ox, oy):
        r[1] = round(r[1] + a, 4); r[2] = round(r[2] + b, 4)
    return hit


def main(src, dst):
    props = json.load(open(src))
    ep = props['episode']
    plays = ep['plays']
    log = []
    # F1
    moved = 0
    for k, p in plays.items():
        for pid, tr in p['tracks'].items():
            if not pid.startswith('O'):
                continue
            off = [corner_push(r[1], r[2]) - r[1] for r in tr]
            if not any(off):
                continue
            # time-smoothed offset (centered 1.0 s box): a constant spot keeps the full push, a player leaving the
            # corner gets it spread over a second (no speed spike)
            ts = [r[0] for r in tr]
            sm_off, j0, j1, acc = [], 0, 0, 0.0
            for i, t in enumerate(ts):
                while j1 < len(ts) and ts[j1] <= t + 0.5:
                    acc += off[j1]; j1 += 1
                while ts[j0] < t - 0.5:
                    acc -= off[j0]; j0 += 1
                sm_off.append(acc / (j1 - j0))
            for r, o in zip(tr, sm_off):
                if abs(o) > 1e-5:
                    moved += 1
                    r[1] = round(r[1] + o, 4)
    for s in ep['shots']:
        for o in s.get('ov3') or []:
            if isinstance(o.get('at'), list) and len(o['at']) == 2:
                o['at'][0] = round(corner_push(*o['at']), 4)
            if isinstance(o.get('pts'), list):
                for pt in o['pts']:
                    pt[0] = round(corner_push(pt[0], pt[1]), 4)
    log.append(f'F1 corner push: {moved} attacker samples')
    # F2: O1 pull-up vs drop
    tr = plays['drop']['tracks']['O1']
    end = tr[-1]
    d = (-1.95 - end[1], 6.55 - end[2])
    shift_window(tr, d, 2.6, 3.75)
    log.append(f'F2 drop O1 pull-up spot -> ({tr[-1][1]}, {tr[-1][2]}) d={math.hypot(tr[-1][1], tr[-1][2] - BASKET[1]):.2f} m')
    # F3: rev O3 catch/shoot spot 0.2 m further out (radial)
    tr = plays['rev']['tracks']['O3']
    x, y = tr[-1][1], tr[-1][2]
    r = math.hypot(x, y - BASKET[1])
    d = (0.2 * x / r, 0.2 * (y - BASKET[1]) / r)
    shift_window(tr, d, 4.0, 5.4)
    log.append(f'F3 rev O3 spot -> ({tr[-1][1]}, {tr[-1][2]}) d={math.hypot(tr[-1][1], tr[-1][2] - BASKET[1]):.2f} m')
    parked = []
    for k, p in plays.items():
        for pid, tr in p['tracks'].items():
            if pid.startswith('O') and arc_park(tr):
                parked.append(f'{k}:{pid}')
    log.append('F4 parked on the arc -> 7.05 m: ' + ', '.join(parked))
    json.dump(props, open(dst, 'w'), separators=(',', ':'))
    print('\n'.join(log))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
