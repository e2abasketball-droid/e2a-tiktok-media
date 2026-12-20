#!/usr/bin/env python3
"""E2A INNOVATION LAB - playfix (2026-12-20): re-authored plays under NEW ids (the originals are never written).

  python3 -I tools/lab/ball/playfix_plays.py            # writes the 4 *-v2 plays into template/tactical/plays/

  lab-lm-right-v2 / lab-lm-wrong-v2   O2's dribble 0-0.62 s, a 0.04 s plain hold, then a new dribble 0.66-2.402 s = a
        double dribble (FIBA 24.1.3). Cause: Last Man generator (plays_lm.py / plays_lm2.py, branch b40wnr) calls
        p.dribble('O2', 0.0, 0.62, ...) then flow(p, 'O2', t_go=0.66, ...) with hold_ball=True; flow() calls
        p._hold_to(0.66), which fills 0.62-0.66 with a NON-dribble hold. Fix here = learn/lib/playkit.merge_dribbles (the
        engine's own rule for back-to-back dribbles of the same player): one live dribble 0-2.402 s. Track: the duplicated
        0.62/0.66 s key (the same 0.04 s stop) is dropped so the jab and the drive are one spline run.
  horns-rp-b-stay-v2   O5 caught STANDING at 8.0 s with one foot planted, then ran 0.75 m (peak 2.27 m/s) holding the ball and
        the planted (pivot) foot relanded 0.32 m away before the layup = travel (25.2.1). Fix: the roll keeps going to the
        finishing spot (-0.36, 2.85) and arrives (stopped) at 7.95 s, before the catch; O5 catches standing and finishes
        from there. Same pass release (7.55) and layup (8.85), same spot, same read; the flight is 0.55 s instead of
        0.45 s (catch 8.10) so the longer chest pass keeps the base PASS_FLIGHT release contract (<= 0.6 m).
  horns-rp-a-help-v2   X4 tag 2.7 m in 0.9 s (17.0 m/s2) and closeout 4.49 m in 1.15 s (18.3 m/s2), both smoothstep runs.
        The play's own claim 'help comes from the decision frame' forbids an earlier start, and 'Four is open (>= 1.8 m)
        at popRelease' forbids an earlier arrival. Fix: shallower tag spot (0.40, 4.35) (still 1.4 m from O5 at the
        kick-out, claim max 1.6), closeout stops 1.65 m short of O4 at (3.60, 5.95) and starts 0.15 s earlier (7.80), both
        with a jerk-limited trapezoid speed profile (0.12 s jerk ramps). Same ball events, same marks.
"""
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
sys.path.insert(0, os.path.join(REPO, 'template', 'learn', 'lib'))
import playkit  # noqa: E402

NOTE = 'PLAYFIX (2026-12-20, Innovation Lab, tools/lab/ball/playfix_plays.py): '


def load(pid):
    return json.load(open(os.path.join(PLAYS, f'{pid}.json')))


def save(play, src):
    out = os.path.join(PLAYS, f'{play["id"]}.json')
    assert play['id'] != src and play['id'].endswith('-v2'), 'playfix only writes NEW *-v2 ids'
    json.dump(play, open(out, 'w'), indent=1)
    return out


def derive(src, title_suffix, note):
    p = copy.deepcopy(load(src))
    p['id'] = f'{src}-v2'
    p['title'] = f'{p.get("title", src)} ({title_suffix})'
    p['notes'] = list(p.get('notes') or []) + [NOTE + note]
    p['playfixOf'] = src
    return p


def trapezoid(L, T, r=0.12, dt=0.002):
    """s(t) on [0, T], s(0)=0, s(T)=L, v=0 at both ends: acceleration +A / -A plateaus with linear jerk ramps of r s.
    Returns (f(t)->s, A)."""
    h = T / 2
    def shape(t):
        x = t if t <= h else T - t
        sg = 1.0 if t <= h else -1.0
        if x < r:
            return sg * x / r
        if x > h - r:
            return sg * max(0.0, (h - x) / r)
        return sg
    ts, s, v, S = [0.0], 0.0, 0.0, [0.0]
    n = int(round(T / dt))
    for i in range(n):
        a = shape((i + 0.5) * dt)
        v += a * dt
        s += v * dt
        ts.append((i + 1) * dt); S.append(s)
    A = L / S[-1]
    return (lambda t: A * S[min(n, max(0, int(round(t / dt))))]), A


def line_run(p0, p1, t0, T, step=0.05):
    L = math.dist(p0, p1)
    f, A = trapezoid(L, T)
    keys = []
    k = 0
    while True:
        t = min(T, k * step)
        u = f(t) / L
        keys.append([round(t0 + t, 4), round(p0[0] + (p1[0] - p0[0]) * u, 4), round(p0[1] + (p1[1] - p0[1]) * u, 4)])
        if t >= T:
            break
        k += 1
    return keys, A


def hermite_path(poly, t0, T, v0, step=0.05):
    """re-time a polyline: arclength s(tau) cubic Hermite with s'(0) = v0 (m/s), s'(1) = 0."""
    seg = [math.dist(a, b) for a, b in zip(poly, poly[1:])]
    L = sum(seg)
    def at(s):
        for (a, b), d in zip(zip(poly, poly[1:]), seg):
            if s <= d or d == seg[-1] and b == poly[-1]:
                u = 0 if d == 0 else min(1.0, s / d)
                return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            s -= d
        return poly[-1]
    keys, k = [], 0
    while True:
        tau = min(1.0, k * step / T)
        s = (tau ** 3 - 2 * tau ** 2 + tau) * v0 * T + (-2 * tau ** 3 + 3 * tau ** 2) * L
        x, y = at(s)
        keys.append([round(t0 + tau * T, 4), round(x, 4), round(y, 4)])
        if tau >= 1.0:
            break
        k += 1
    return keys, L


def lm(src):
    p = derive(src, 'playfix: one continuous dribble', 'the 0.62-0.66 s plain hold between two O2 dribbles (double dribble) '
               'removed with learn/lib/playkit.merge_dribbles: one live dribble 0-2.402 s; the duplicated O2 key at 0.62 s (same stop) dropped.')
    before = [e for e in p['ball'] if e['type'] == 'hold' and e['player'] == 'O2']
    playkit.merge_dribbles(p)
    after = [e for e in p['ball'] if e['type'] == 'hold' and e['player'] == 'O2']
    assert len(after) == len(before) - 2 and after[0]['dribble'] and after[0]['to'] == before[2]['to'], after
    # same junction, track side: keys 0.62 and 0.66 are identical (the 0.04 s stop), so the engine spline ends the jab
    # run at 0.62 and starts the drive at 0.66 from 0 to 0.6 m/s in one key (test-play.mts: 70.6 m/s2 at 0.67 s).
    # Dropping the 0.62 key joins jab and drive in one spline run (positions move by millimetres).
    tr = p['tracks']['O2']
    i = next(k for k, w in enumerate(tr) if abs(w[0] - 0.62) < 1e-6)
    assert tr[i][1:] == tr[i + 1][1:] and abs(tr[i + 1][0] - 0.66) < 1e-6
    del tr[i]
    return p


def b_stay():
    p = derive('horns-rp-b-stay', 'playfix: roll to the spot, legal standing catch',
               'O5 used to catch standing at 8.0 s, then run 0.75 m holding the ball (pivot foot relands 0.32 m, travel 25.2.1). '
               'The roll now continues to the finishing spot (-0.36, 2.85), stopped at 7.95 s; pass flight 0.55 s, catch 8.10 s standing, layup 8.85 s.')
    tr = p['tracks']['O5']
    pre = [k for k in tr if k[0] < 6.75 - 1e-9]
    a = next(k for k in tr if abs(k[0] - 6.75) < 1e-6)
    poly = [(k[1], k[2]) for k in tr if 6.75 - 1e-9 <= k[0] <= 7.75 + 1e-9] + [(-0.36, 2.85)]
    keys, L = hermite_path(poly, 6.75, 1.2, v0=4.3)
    p['tracks']['O5'] = pre + keys + [[round(p['duration'], 4), -0.36, 2.85]]
    assert a[1:] == keys[0][1:]
    # the catch spot is 0.7 m deeper: at the old 0.45 s flight the chest pass would fly 12.2 m/s and its first 60 Hz flight
    # frame sits 0.61 m from O1 (base PASS_FLIGHT contract 0.6 m). Flight 0.55 s (9.9 m/s): catch 8.10 s, layup unchanged.
    ps = next(e for e in p['ball'] if e['type'] == 'pass' and e['to'] == 'O5')
    hd = next(e for e in p['ball'] if e['type'] == 'hold' and e['player'] == 'O5')
    assert abs(ps['t1'] - 8.0) < 1e-6 and abs(hd['from'] - 8.0) < 1e-6
    ps['t1'] = hd['from'] = 8.1
    p['marks']['rollCatch'] = 8.1
    for a_ in p['actions'].get('O5', []):
        if a_['type'] == 'catchReady':
            a_['to'] = 8.1
    return p, {'O5_run_m': round(L, 2)}


def a_help():
    p = derive('horns-rp-a-help', 'playfix: feasible X4 tag + closeout',
               'X4 tag (6.8-7.75 s) to (0.40, 4.35) and closeout (7.80-9.20 s) to (3.60, 5.95) with jerk-limited trapezoid '
               'profiles (peak ~12.7 and ~8.8 m/s2 by construction) instead of 17.0 / 18.3 m/s2 smoothstep runs. Ball events unchanged.')
    tr = p['tracks']['X4']
    pre = [k for k in tr if k[0] <= 6.8 + 1e-9]
    assert pre[-1][1:] == [2.3, 5.35], pre[-1]
    tag, A1 = line_run((2.3, 5.35), (0.40, 4.35), 6.8, 0.95)
    co, A2 = line_run((0.40, 4.35), (3.60, 5.95), 7.80, 1.40)
    p['tracks']['X4'] = pre[:-1] + tag + co + [[round(p['duration'], 4), 3.60, 5.95]]
    p['actions']['X4'] = [{'type': 'stance', 'from': 0, 'to': 6.8, 'face': 'O4'}, {'type': 'stance', 'from': 6.8, 'to': 7.8, 'face': 'O5'},
                          {'type': 'closeout', 'from': 7.8, 'to': 9.2}, {'type': 'contest', 'from': 9.2, 'to': 9.7}]
    return p, {'X4_tag_peak_acc_design': round(A1, 2), 'X4_closeout_peak_acc_design': round(A2, 2)}


def main():
    info = {}
    for src in ('lab-lm-right', 'lab-lm-wrong'):
        print('wrote', save(lm(src), src))
    p, i = b_stay(); info.update(i); print('wrote', save(p, 'horns-rp-b-stay'))
    p, i = a_help(); info.update(i); print('wrote', save(p, 'horns-rp-a-help'))
    print(json.dumps(info))


if __name__ == '__main__':
    main()
