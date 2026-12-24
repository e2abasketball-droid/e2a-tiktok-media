"""E2A Graphics Engine V2 / Cycles: a second of film from ONE path-traced frame. For moments where the play stands still anyway (freeze for a
tactical point, hero second, cover in motion): the camera moves a little through the frozen picture, with true parallax from the depth of every pixel.

  render.py /tmp/x still.jpg --plate                                        writes still.npz (linear picture, depth, player index)
  hold.py /tmp/x still.npz hold.mp4 [--seconds 1.5] [--fps 24] [--dolly 0.28] [--slide 0.03]      metres; numpy only, no render lock
      --start gl.jpg --mix 0.25        dissolve from the last three.js frame of the moving play before the camera leaves (the two pictures match to a pixel)
Writes hold.camera.json too: the same move as two camera keys of a Gev2Spec, so projector() of the engine places overlays on this film; and
hold.matte.mp4, white where a body or the ball is: a floor graphic goes between the floor and the players.

Every player and the ball is a layer of its own over a filled background, so silhouettes stay clean. Keep the move small: what a player hid is
not in the picture, the fill behind him is soft (up to 15 px of it become visible at these defaults).
"""
import argparse
import json
import math
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cspace import camera_matrix  # noqa: E402
from grading import CRISP, _blur, _down, _up, finish  # noqa: E402

F = np.float32
BOARD = np.array([[x, 1.2, z] for x in (-1, 1) for z in (2.8, 4.05)])                       # glass, frame and pads, play metres
HOOP = np.array([[x, y, z] for x in (-0.26, 0.26) for y in (1.3, 1.85) for z in (2.6, 3.1)])


def box(a, r, how):
    """minimum / maximum within r pixels"""
    for ax in (0, 1):
        for _ in range(r):
            a = how(a, how(np.roll(a, 1, ax), np.roll(a, -1, ax)))
    return a


def fill(C, m, levels=7):
    """pixels outside the mask get the smooth continuation of the pixels inside (pull-push pyramid)"""
    P = [np.concatenate([C * m[..., None], m[..., None]], -1).astype(F)]
    while len(P) < levels and min(P[-1].shape[:2]) > 8:
        P.append(_down(_blur(P[-1])))
    q = P[-1][..., :-1] / np.maximum(P[-1][..., -1:], 1e-4)
    for p in P[-2::-1]:
        a = np.clip(p[..., -1:] * (1 if p is P[0] else 4), 0, 1)
        q = p[..., :-1] / np.maximum(p[..., -1:], 1e-4) * a + _up(q, p.shape) * (1 - a)
    return q


def relief(Z, m, levels=5):
    """depth without its fine steps (an arm in front of the chest, the net in front of the crowd): one soft surface, nothing tears"""
    base = float(np.median(Z[m > 0]))
    P = np.stack([(Z - base) * m, m], -1).astype(F)
    while levels and min(P.shape[:2]) > 4:
        P, levels = _down(_blur(P)), levels - 1
    P = _blur(P)
    return base + _up(P[..., :1] / np.maximum(P[..., 1:], 0.05), Z.shape)[..., 0]


def basket(cam, w, h):
    """(mask, 1 / depth) of the basket as one rigid plane, so its straight lines stay straight; None when it is not in the picture"""
    from PIL import Image, ImageDraw
    M, f = camera_matrix(cam), h / 2 / math.tan(math.radians(cam['fov']) / 2)
    im = Image.new('L', (w, h))
    for P in (BOARD, HOOP):
        q = (P - M[:3, 3]) @ M[:3, :3]
        if q[:, 2].max() > -0.5:
            return None
        p = np.stack([w / 2 - f * q[:, 0] / q[:, 2], h / 2 + f * q[:, 1] / q[:, 2]], 1)
        o = p - p.mean(0)
        ImageDraw.Draw(im).polygon([tuple(e) for e in p[np.argsort(np.arctan2(o[:, 1], o[:, 0]))]], fill=1)
    m = np.asarray(im, F)
    if not m.any():
        return None
    y, x = np.mgrid[0:h, 0:w].astype(F)
    return m, (M[1, 0] * (x - (w - 1) / 2) - M[1, 1] * (y - (h - 1) / 2) - M[1, 2] * f) / f / (BOARD[0, 1] - M[1, 3])


def warp(Z, u, v, f, d, s, c, rounds=4):
    """pixel of the still that a camera moved by d forward and s to the right sees at (u, v); Z is smooth inside a layer, so the fixed point converges"""
    h, w = Z.shape
    x, y = u + c[0], v + c[1]
    for _ in range(rounds):
        z = np.maximum(Z[np.clip(np.rint(y), 0, h - 1).astype(int), np.clip(np.rint(x), 0, w - 1).astype(int)], d + 0.3)
        x, y = c[0] + (u * (z - d) + f * s) / z, c[1] + v * (z - d) / z
    return np.clip(x, 0, w - 1.001), np.clip(y, 0, h - 1.001), z


def sample(C, x, y):
    i, j = x.astype(int), y.astype(int)
    a, b = (x - i)[..., None], (y - j)[..., None]
    return (C[j, i] * (1 - a) + C[j, i + 1] * a) * (1 - b) + (C[j + 1, i] * (1 - a) + C[j + 1, i + 1] * a) * b


class Plate:
    def __init__(self, C, Z, K, fov, rigid=None):
        """C (h, w, 3) linear, Z (h, w) depth in metres, K index of the body at the same size or larger, rigid = basket()"""
        from PIL import Image
        h, w = self.shape = Z.shape
        self.f, self.c = h / 2 / math.tan(math.radians(fov) / 2), ((w - 1) / 2, (h - 1) / 2)
        fit = lambda m: np.clip(np.asarray(Image.fromarray(m.astype(F)).resize((w, h), Image.HAMMING if K.shape != Z.shape else Image.NEAREST), F), 0, 1)
        A = {k: fit(K == k) for k in np.unique(K) if k}
        A = {k: a for k, a in A.items() if (a > 0.5).sum() > 40}
        far = (box(sum(A.values(), np.zeros((h, w), F)), 4, np.maximum) < 0.01).astype(F)
        near = relief(fill(1 / Z[..., None], far)[..., 0], np.ones((h, w), F))                # 1 / depth is linear on every plane: floor and walls stay straight
        if rigid:
            m = box(rigid[0], h // 48, np.maximum)
            for _ in range(5):
                m = _up(_blur(_down(_blur(m[..., None]))), m.shape)[..., 0]
            m = np.clip(m * 1.1, 0, 1)
            near = near * (1 - m) + rigid[1] * m
        self.back, self.zb = fill(C, far), 1 / near
        self.layers = []
        for k, a in A.items():
            y, x = np.nonzero(a > 0.02)
            r = h // 14                                                                     # room for the move
            b = max(y.min() - r, 0), min(y.max() + r, h), max(x.min() - r, 0), min(x.max() + r, w)
            q = slice(b[0], b[1]), slice(b[2], b[3])
            solid = (box(a[q], 1, np.minimum) > 0.9).astype(F)
            if solid.sum() < 40:
                continue
            soft = a[q][..., None]
            for _ in range(3):
                soft = _blur(soft)
            soft = np.clip((soft - 0.5) * 1.8 + 0.5, 0, 1)                                  # one index per pixel is a staircase: round it off to a soft edge
            self.layers.append((float(np.median(Z[q][solid > 0])), q, fill(C[q], solid, 5), relief(Z[q], solid), soft))
        self.layers.sort(key=lambda e: -e[0])
        y, x = np.mgrid[0:h, 0:w].astype(F)
        self.u, self.v = x - self.c[0], y - self.c[1]
        self.rest = None
        cut, depth = self(0, 1e-9)
        self.rest, self.still = C - cut, (C, depth)                                         # what the cut changed along the contours fades out while the camera leaves: nothing jumps

    def __call__(self, d, s):
        """(picture, depth) after the camera went d metres forward and s metres to the right; self.matte = cover of bodies and ball"""
        A = self.matte = np.zeros(self.shape, F)
        if not (d or s):
            for _, q, _, _, a in self.layers:
                A[q] = np.maximum(A[q], a[..., 0])
            return self.still
        bx, by, z = warp(self.zb, self.u, self.v, self.f, d, s, self.c)
        C, Z, keep = sample(self.back, bx, by), z - d, np.ones(self.shape, F)
        for _, q, c, zk, a in self.layers:
            o = self.c[0] - q[1].start, self.c[1] - q[0].start
            x, y, z = warp(zk, self.u[q], self.v[q], self.f, d, s, o)
            m = sample(a, x, y)
            C[q] = C[q] * (1 - m) + sample(c, x, y) * m
            Z[q], A[q] = np.where(m[..., 0] > 0.5, z - d, Z[q]), np.maximum(A[q], m[..., 0])
            keep[q] = np.minimum(keep[q], 1 - np.hypot(x + q[1].start - bx[q], y + q[0].start - by[q]) / 4)     # gone when body and background are 4 px apart
        if self.rest is not None:
            C += sample(self.rest, bx, by) * np.maximum(keep, 0)[..., None]
        return C, Z


def move(t, dolly, slide):
    """0..1 -> (dolly, slide): starts and ends at rest, the `inOut` of camera3d.ts"""
    e = 4 * t ** 3 if t < 0.5 else 1 - (2 - 2 * t) ** 3 / 2
    return dolly * e, slide * e


def keys(cam, t0, t1, dolly, slide):
    """the move as `camera` of a Gev2Spec: two orbits with the same angles, the target travels with the camera"""
    M, tgt = camera_matrix(cam), np.asarray(cam['target'], float)
    v = np.asarray(cam['pos'], float) - tgt
    r = float(np.linalg.norm(v))
    o = {'type': 'orbit', 'dist': r, 'pitch': math.degrees(math.acos(v[2] / r)), 'yaw': math.degrees(math.atan2(-v[0], v[1])), 'fov': cam['fov'], 'roll': cam.get('roll') or 0}
    return [{'at': t, 'rig': {**o, 'target': (tgt - M[:3, 2] * d + M[:3, 0] * s).tolist()}} for t, d, s in ((t0, 0, 0), (t1, dolly, slide))]


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('folder'); p.add_argument('plate'); p.add_argument('out')
    for k, v in (('--seconds', 1.5), ('--fps', 24), ('--dolly', 0.28), ('--slide', 0.03), ('--frame', 0)):
        p.add_argument(k, type=float, default=v)
    p.add_argument('--start'); p.add_argument('--mix', type=float, default=0.25)
    a = p.parse_args()
    S = json.load(open(os.path.join(a.folder, 'scene.json')))
    cam = S['frames'][int(a.frame)]['cam']
    with np.load(a.plate) as z:
        P = Plate(z['c'].astype(F), np.clip(z['z'].astype(F), 0.5, 60), z['k'], cam['fov'], basket(cam, z['k'].shape[1], z['k'].shape[0]))
    (h, w), n, m, first = P.shape, round(a.seconds * a.fps), 0, None
    if a.start:
        from PIL import Image
        first, m = np.asarray(Image.open(a.start).convert('RGB').resize((w, h), Image.LANCZOS), F) / 255, round(a.mix * a.fps)
    name = os.path.splitext(a.out)[0]
    json.dump(keys(cam, m / a.fps, (n - 1) / a.fps, a.dolly, a.slide), open(name + '.camera.json', 'w'), indent=1)

    def film(path, fmt, crf):
        return subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', fmt, '-s', f'{w}x{h}', '-r', str(a.fps), '-i', '-', '-c:v', 'libx264', '-crf', str(crf), '-preset', 'medium', '-threads', '2',
                                 '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    enc, mat = film(a.out, 'rgb24', 16), film(name + '.matte.mp4', 'gray', 20)
    for i in range(n):
        C, Z = P(*move(max(0, i - m) / max(n - 1 - m, 1), a.dolly, a.slide))
        out = finish(C, S['grade'], S['light'].get('haze'), Z, i, CRISP)
        if i < m:
            k = i / m
            out = first * (1 - k * k * (3 - 2 * k)) + out * (k * k * (3 - 2 * k))
        for e, x in ((enc, out), (mat, P.matte)):
            e.stdin.write((x * 255 + 0.5).astype('uint8').tobytes())
    for e in (enc, mat):
        e.stdin.close()
        if e.wait():
            raise SystemExit('ffmpeg failed')
    print(a.out, n, 'frames', w, 'x', h, len(P.layers), 'layers')
