#!/usr/bin/env python3
"""research9: gravity-true shot arc (proposal for an OPT-IN engine flag; nothing in the engine is changed here).

Engine today (template/src/tactical/play.ts, shot/layup branch): z = lerp(r0z, aimz, u) + (apex - (r0z + rimz)/2) * 4u(1-u)
with a FIXED apex (4.75 m shot, 3.45 m layup) whatever the flight time T = t1 - t0 -> the implied vertical acceleration is
8 (apex - mid) / T^2, not g (measured -13.5 .. -30.6 m/s^2 on real plays, see S2_TECH_RADAR.md).
Gravity-true alternative keeping the play's timing (T) and end points: vz0 = (aimz - r0z + g T^2 / 2) / T,
apex = r0z + vz0^2 / (2 g); entry angle = atan2(g T - vz0, d / T). Same keyframes, same duration -> no retiming.
Usage: python3 -I tools/lab/research9/shot_arc.py [--plays template/tactical/plays] [--json out.json]
"""
import argparse
import glob
import json
import math
import os

G = 9.81
RIM = (0.0, 1.575, 3.05)


def engine_az(r0z, aimz, apex, T):
    mid = (r0z + aimz) / 2  # engine uses (r0z + RIMz)/2; aim is RIMz + 0.05 for makes: same to 2.5 cm
    return -8 * (apex - mid) / (T * T)


def gravity_arc(r0z, aimz, d, T):
    vz0 = (aimz - r0z + 0.5 * G * T * T) / T
    apex = r0z + vz0 * vz0 / (2 * G) if vz0 > 0 else r0z
    entry = math.degrees(math.atan2(G * T - vz0, d / T))
    launch = math.degrees(math.atan2(vz0, d / T))
    return {'apex': round(apex, 2), 'entry_deg': round(entry, 1), 'launch_deg': round(launch, 1), 'vz0': round(vz0, 2)}


def pos_at(tr, t):
    ks = [k for k in tr if isinstance(k, (list, tuple)) and len(k) >= 3]
    if not ks:
        raise ValueError('no keys')
    if t <= ks[0][0]:
        return ks[0][1], ks[0][2]
    for a, b in zip(ks, ks[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u
    return ks[-1][1], ks[-1][2]


def scan(play_dir):
    rows = []
    for f in sorted(glob.glob(os.path.join(play_dir, '*.json'))):
        try:
            p = json.load(open(f))
        except Exception:
            continue
        evs = p.get('ball')
        if not isinstance(evs, list):
            continue
        for e in evs:
            if e.get('type') not in ('shot', 'layup') or e.get('dunk'):
                continue
            T = e['t1'] - e['t0']
            tr = p.get('tracks', {}).get(e['player'])
            if not tr or T <= 0:
                continue
            # player position at t0, linear interpolation of the track keys [t, x, y]
            try:
                x, y = pos_at(tr, e['t0'])
            except Exception:
                continue
            d = math.hypot(RIM[0] - x, RIM[1] - y)
            r0z = 2.6 if e['type'] == 'shot' else 2.5
            apex = 4.75 if e['type'] == 'shot' else 3.45
            aimz = RIM[2] + (0.13 if e.get('make') is False else 0.05)
            g = gravity_arc(r0z, aimz, d, T)
            rows.append({'play': os.path.basename(f)[:-5], 'type': e['type'], 'T': round(T, 3), 'dist_m': round(d, 2),
                         'engine_apex': apex, 'engine_az': round(engine_az(r0z, aimz, apex, T), 2), **{'grav_' + k: v for k, v in g.items()}})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--plays', default=os.path.join(os.path.dirname(__file__), '../../../template/tactical/plays'))
    ap.add_argument('--json')
    a = ap.parse_args()
    rows = scan(a.plays)
    def q(v, p):
        v = sorted(v)
        return v[min(len(v) - 1, int(p * (len(v) - 1) + 0.5))] if v else None
    summ = {}
    for t in ('shot', 'layup'):
        r = [x for x in rows if x['type'] == t]
        if not r:
            continue
        summ[t] = {'n': len(r), 'T_p50': q([x['T'] for x in r], .5),
                   'engine_az_p10_p50_p90': [q([x['engine_az'] for x in r], p) for p in (.1, .5, .9)],
                   'grav_apex_p10_p50_p90': [q([x['grav_apex'] for x in r], p) for p in (.1, .5, .9)],
                   'grav_entry_p10_p50_p90': [q([x['grav_entry_deg'] for x in r], p) for p in (.1, .5, .9)],
                   'grav_entry_below_30deg': sum(1 for x in r if x['grav_entry_deg'] < 30)}
    out = {'summary': summ, 'rows': rows}
    if a.json:
        json.dump(out, open(a.json, 'w'), indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == '__main__':
    main()
