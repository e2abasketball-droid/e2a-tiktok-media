#!/usr/bin/env python3
"""Twirl V2 INTERNAL PREVIEWS (brief §6, §45): low-res, no graphics, ONE camera per comparison.
  TWIRL_SET=v2 python3 _gen-twirl-v2-previews.py variants --var-dir /tmp/tw/var --out /tmp/tw/pv_var.json   (help A / B / C, same camera)
  TWIRL_SET=v2 python3 _gen-twirl-v2-previews.py set --out /tmp/tw/pv_set.json   (A HELP, B STAY, C O4 turn, D O1, E overhead, F main cam)
Render: npx remotion render <bundle> Tactical3D out.mp4 --props=<json> --scale=0.5 ..."""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault('TWIRL_SET', 'v2')
from twirl_lib import PL, FORK, ALL, key, episode, fit_orbit, body_pts, ASPECT, r3  # noqa: E402

RIM = (0.0, 1.575, 3.05)


def pos_in(play, pid, t):
    w = play['tracks'][pid]
    t = min(play['duration'], max(0.0, t))
    if t <= w[0][0]:
        return w[0][1:3]
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
    return w[-1][1:3]


def cam(play, ids, ts, yaw, pitch, fov=40, safe=(0.06, 0.06, 0.1, 0.1), dmin=6.0, extra=(RIM,)):
    P = []
    for t in ts:
        for i in ids:
            P += body_pts(pos_in(play, i, t))
    return {'type': 'orbit', **fit_orbit(P + list(extra), yaw, pitch, 40 if fov is None else fov, ASPECT, safe=safe, dmin=dmin)}


def shot(sid, play_key, play, t0, t1, camera, at, speed=1.0):
    d = r3((t1 - t0) / speed)
    return {'id': sid, 'name': sid, 'at': r3(at), 'play': play_key, 'remap': [[0, r3(t0)], [d, r3(t1)]], 'camera': [key(0, camera), key(d, camera)],
            'ov3': [], 'screen': [], 'sfx': []}, d


def variants(var_dir):
    plays, shots, at = {}, [], 0.0
    ref = json.load(open(os.path.join(var_dir, 'B.json')))
    c = cam(ref, ['O2', 'O4', 'X4', 'O5', 'X2', 'X5'], [FORK - 0.6, FORK, FORK + 1.0, FORK + 2.2], yaw=326, pitch=50)
    for v in 'ABC':
        plays[v] = json.load(open(os.path.join(var_dir, f'{v}.json')))
        s, d = shot(v, v, plays[v], FORK - 1.2, min(plays[v]['duration'], FORK + 3.4), c, at)
        shots.append(s)
        at += d
    ep = episode(shots, r3(at), 'twirl-v2-help-variants', 'Twirl V2 help variants A/B/C')
    ep['plays'] = plays
    return {'episode': ep}


def set_previews():
    A, B = PL['A'], PL['B']
    shots, at = [], 0.0
    main = cam(A, ['O2', 'O4', 'X4', 'O5', 'X2', 'X5', 'O1'], [0.8, FORK, FORK + 1.2, FORK + 2.4], yaw=326, pitch=52)
    for sid, pk, t0, t1, c, sp in [
        ('A_help', 'A', 0.0, A['duration'], main, 1.0),
        ('B_stay', 'B', 0.0, B['duration'], main, 1.0),
        ('C_o4_turn', 'A', FORK - 0.4, FORK + 1.6, cam(A, ['O4', 'X4', 'O5'], [FORK, FORK + 0.8, FORK + 1.4], yaw=300, pitch=62, dmin=4.0, extra=()), 0.5),
        ('D_o1', 'A', 0.0, FORK + 1.8, cam(A, ['O1', 'X1'], [0.0, 1.0, FORK + 1.5], yaw=200, pitch=66, dmin=3.5, extra=()), 1.0),
        ('E_overhead', 'A', 0.0, A['duration'], cam(A, ALL, [0, 2, 4, 5.5], yaw=326, pitch=12, extra=(RIM,)), 1.0),
        ('F_main', 'A', 0.0, A['duration'], cam(A, ['O2', 'O4', 'X4', 'O5', 'X2'], [FORK - 0.5, FORK + 0.6, FORK + 1.8], yaw=314, pitch=60, fov=36), 1.0)]:
        s, d = shot(sid, pk, PL[pk], t0, t1, c, at, sp)
        shots.append(s)
        at += d
    return {'episode': episode(shots, r3(at), 'twirl-v2-previews', 'Twirl V2 previews A-F')}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('which', choices=['variants', 'set'])
    ap.add_argument('--var-dir', default='/tmp/tw/var')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    out = variants(a.var_dir) if a.which == 'variants' else set_previews()
    json.dump(out, open(a.out, 'w'))
    print(a.out, out['episode']['shots'][-1]['at'])
