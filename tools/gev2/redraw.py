#!/usr/bin/env python3
"""Which pictures of a film have to be drawn again after a play was baked again.

    python3 tools/gev2/redraw.py edit.json --old old.anim.json --new new.anim.json
    python3 tools/gev2/redraw.py edit.json --old old.anim.json --new new.anim.json --frames film.mp4.frames --delete      # then export again: only these are drawn

The exporter notices a changed edit, not a changed motion file. Here both bodies and both balls are seen through the camera of every frame: a frame counts when a joint
inside the picture (or the tip of a shoe) moves more than --px pixels of a 1080 x 1920 picture."""
import argparse
import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / 'pieces')]
from anim import Anim, Rig  # noqa: E402
from edit_motion import picks, timeline  # noqa: E402


def points(A):
    """(frames, points, 3): joints, tips of the shoes and the ball"""
    out = []
    for i, p in A.players.items():
        rig = Rig.get(p.rig)
        H = rig.fk(p.q, p.hips, p.sc)
        out += list(A.joints(i).values()) + [rig.point(p.q, H, p.sc, f'toe.{s}', rig.restJoints[f'ball{s}'] + np.array([0, -0.09, 0.0])) for s in 'LR']
    return np.stack([*out, np.asarray(A.ball.pos)], 1)


def play_time(K, c):
    """the clock of a shot (the same monotone cubic as World.ts)"""
    from cinematic import time_at
    return time_at(K, c) if len(K) > 1 else K[0][1] + c


def aim(target, play, t):
    """the point a camera key looks at in play second t; a `follow` target moves with the routes of the play, averaged over its window (camera3d.ts)"""
    if not isinstance(target, dict):
        return target
    ids = [target['follow']] if isinstance(target['follow'], str) else target['follow']
    w = np.clip(t + target.get('lead', 0) + np.linspace(-0.5, 0.5, 9) * target.get('window', 0.35), 0, play['duration'])
    xy = np.mean([[np.interp(w, *zip(*[(k[0], k[j]) for k in play['tracks'][i]])).mean() for j in (1, 2)] for i in ids], 0) + target.get('offset', (0, 0))
    return [*xy, target.get('z', 1.0)]


def lens(keys, c, play=None, second=0.0):
    """position, axes and focal length (picture heights) of the camera at clip second c, play second `second`"""
    t = [k['at'] for k in keys]
    v = [np.interp(c, t, [q(k['rig']) for k in keys]) for q in [lambda r, j=j: aim(r['target'], play, second)[j] for j in range(3)] + [lambda r, n=n: r.get(n, 0) for n in ('dist', 'pitch', 'yaw', 'fov')]]
    p, y = math.radians(v[4]), math.radians(v[5])
    b = np.array([-math.sin(y), math.cos(y)])
    f = np.array([-math.sin(p) * b[0], -math.sin(p) * b[1], -math.cos(p)])
    u = np.array([-math.cos(p) * b[0], -math.cos(p) * b[1], math.sin(p)])
    return np.array(v[:3]) - f * v[3], f, u, np.cross(f, u), 0.5 / math.tan(math.radians(v[6]) / 2)


def moved(edit, old, new, px=3.0, height=1920, aspect=9 / 16):
    """{film frame: pixels} of every frame in which something visible moves more than px"""
    E, TL = json.load(open(edit)), timeline(edit)
    A, B = Anim.load(old), Anim.load(new)
    P, Q = points(A), points(B)
    n, fps, out = min(len(P), len(Q)), E.get('fps') or 30, {}
    name = pathlib.Path(new).name
    for f, (on, _) in enumerate(picks(TL, range(TL['total']), fps)):
        for i, c in on:
            s = E['shots'][i]
            if s.get('still') or pathlib.Path(s.get('anim', '')).name != name or not s.get('camera'):
                continue
            sec = play_time(s.get('time') or [[0, 0], [1, 1]], c)
            k = min(n - 1, max(0, round(sec * A.fps)))
            pos, fw, up, right, F = lens(s['camera'], c, s.get('play'), sec)
            xy = []
            for X in (P[k], Q[k]):
                d = X - pos
                z = np.maximum(d @ fw, 0.05)
                xy.append(np.stack([(d @ right) / z * F, (d @ up) / z * F, z], 1))
            a, b = xy
            seen = (a[:, 2] > 0.1) & (np.minimum(abs(a[:, 0]), abs(b[:, 0])) < 0.5 * aspect) & (np.minimum(abs(a[:, 1]), abs(b[:, 1])) < 0.5)
            most = float((np.linalg.norm(a[:, :2] - b[:, :2], axis=1) * height * seen).max()) if seen.any() else 0.0
            if most > px:
                out[f] = max(out.get(f, 0.0), round(most, 1))
    return out


def runs(frames):
    out = []
    for f in sorted(frames):
        if out and f == out[-1][1] + 1:
            out[-1][1] = f
        else:
            out.append([f, f])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('edit')
    ap.add_argument('--old', required=True), ap.add_argument('--new', required=True), ap.add_argument('--px', type=float, default=3.0)
    ap.add_argument('--frames', help='folder with the pictures of the film'), ap.add_argument('--delete', action='store_true', help='take the pictures that are no longer right out of --frames')
    a = ap.parse_args()
    M = moved(a.edit, a.old, a.new, a.px)
    print(f'{len(M)} frames move more than {a.px:g} px:', ' '.join(f'{x}-{y}' if y > x else str(x) for x, y in runs(M)))
    if a.frames and a.delete:
        gone = [p for f in M for p in pathlib.Path(a.frames).glob(f'f{f:05d}.*')]
        for p in gone:
            p.unlink()
        print(f'{len(gone)} pictures taken out of {a.frames}')


if __name__ == '__main__':
    main()
