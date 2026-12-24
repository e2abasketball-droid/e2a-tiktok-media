#!/usr/bin/env python3
"""Look at bodies with the real athlete mesh WITHOUT a browser: numpy skinning of the light A4 meshes and a painter's rasteriser (PIL), about 0.2 s per
cell, no render lock. For judging poses and contacts; light, cloth, faces and hands of the engine look different.

    python3 tools/gev2/motion/meshstrip.py before.anim.json after.anim.json --who O2,X2 --times 4.05,4.25,4.40 --out s.jpg
            [--labels BEFORE,AFTER] [--follow] [--yaw deg] [--dist 5] [--z 1.3] [--pitch 82] [--fov 40] [--cell 400x560]

One row per file, one cell per time, the same camera for all rows (it looks at the pair in the LAST file; no --yaw = from the side). Players between the
camera and the pair are left out. Camera angles as in the engine's orbit rig: yaw 0 = from the half-court line, pitch 90 = level.
"""
import argparse
import glob
import json
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..'))]
from anim import ROOT, Anim, Rig  # noqa: E402
from mx import qconj, qmul, qrot, unit  # noqa: E402

FPS, SS = 60, 2                                # SS = supersampling
DIR = os.path.join(ROOT, 'template', 'public', 'gev2', 'athletes')
PROFILES = ('base', 'escolta', 'alero', 'ala-pivot', 'pivot')
SKIN = ((0.93, 0.74, 0.60), (0.80, 0.58, 0.43), (0.62, 0.42, 0.30), (0.45, 0.29, 0.20), (0.33, 0.21, 0.15))
WHITE, NAVY, GOLD = (0.95, 0.94, 0.90), (0.09, 0.16, 0.33), (0.79, 0.64, 0.30)
TYPES = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
SIZE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


class Mesh:
    """one light athlete: vertices, normals, joints, weights, faces and a colour class per face"""
    cache = {}

    def __init__(self, profile):
        b = open(os.path.join(DIR, f'a4_{profile}_lod1.glb'), 'rb').read()
        n = struct.unpack('<I', b[12:16])[0]
        j, raw = json.loads(b[20:20 + n]), b[28 + n:]
        self.rig = Rig.get(os.path.join(DIR, f'a4-{profile}.rig.json'))

        def acc(i):
            a = j['accessors'][i]
            v = j['bufferViews'][a['bufferView']]
            t, k = np.dtype(TYPES[a['componentType']]), SIZE[a['type']]
            o, step = v.get('byteOffset', 0) + a.get('byteOffset', 0), v.get('byteStride') or t.itemsize * k
            x = np.ndarray((a['count'], k), t, raw, o, (step, t.itemsize))
            return x.astype(float) / (255 if a.get('normalized') and t.itemsize == 1 else 1)
        names = [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
        V, N, J, W, F, C, at = [], [], [], [], [], [], 0
        for m in j['meshes']:
            for p in m['primitives']:
                A = p['attributes']
                v, nn, w = acc(A['POSITION']), acc(A['NORMAL']), acc(A['WEIGHTS_0'])
                f = acc(p['indices']).astype(int).reshape(-1, 3)
                V.append(v[:, [0, 2, 1]] * [1, -1, 1]); N.append(nn[:, [0, 2, 1]] * [1, -1, 1])
                J.append(acc(A['JOINTS_0']).astype(int)); W.append(w / np.maximum(w.sum(1, keepdims=True), 1e-9)); F.append(f + at)
                C += [m['name'].replace('E2A_', '')] * len(f)
                at += len(v)
        self.v, self.nor, self.j, self.w, self.f, self.c = np.concatenate(V), np.concatenate(N), np.concatenate(J), np.concatenate(W), np.concatenate(F), np.array(C)
        self.j = np.array([self.rig.index[x] for x in names])[self.j]
        i = self.rig.index['head']
        top, mid = self.v[:, 2].max(), self.v[self.f].mean(1)
        self.hair = (self.c == 'Body') & ((mid[:, 2] > top - 0.055) | ((mid[:, 2] > self.rig.head[i, 2] + 0.10) & (mid[:, 1] > self.rig.head[i, 1] + 0.02)))

    @classmethod
    def of(cls, pid):
        k = PROFILES[max(0, min(4, int(''.join(c for c in pid if c.isdigit()) or 1) - 1))]
        if k not in cls.cache:
            cls.cache[k] = cls(k)
        return cls.cache[k]

    def pose(self, p, f):
        """skinned vertices and normals of player p at frame f: every bone sits where the animation has it, so feet and hands stay in place"""
        R = Rig.get(p.rig)
        P = R.fk(p.q[f:f + 1], p.hips[f:f + 1], p.sc)[0]
        d = qmul(p.q[f], qconj(R.R))                   # rotation against the rest pose
        o = [R.index[b] for b in self.rig.names]
        d, P = d[o], P[o]
        v, n = np.zeros_like(self.v), np.zeros_like(self.v)
        for k in range(4):
            j, w = self.j[:, k], self.w[:, k:k + 1]
            v += w * (P[j] + qrot(d[j], (self.v - self.rig.head[j]) * p.sc))
            n += w * qrot(d[j], self.nor)
        return v, unit(n)


class Cam:
    def __init__(self, target, dist, pitch, yaw, fov, W, H):
        a, b = np.radians(yaw), np.radians(pitch)
        back = np.array([-np.sin(a) * np.sin(b), np.cos(a) * np.sin(b), np.cos(b)])
        self.pos, self.fwd = np.asarray(target, float) + back * dist, -back
        self.right = unit(np.cross(self.fwd, [0, 0, 1.0]))
        self.up = np.cross(self.right, self.fwd)
        self.F, self.W, self.H = H / 2 / np.tan(np.radians(fov) / 2), W, H

    def to(self, v):
        """screen x, y and depth"""
        d = np.asarray(v, float) - self.pos
        z = np.maximum(d @ self.fwd, 0.05)
        return np.stack([self.W / 2 + d @ self.right / z * self.F, self.H / 2 - d @ self.up / z * self.F], -1), d @ self.fwd


def floor(cam):
    W, H = cam.W, cam.H
    x, y = (np.arange(W) - W / 2) / cam.F, (H / 2 - np.arange(H)) / cam.F
    r = cam.fwd + x[None, :, None] * cam.right + y[:, None, None] * cam.up
    t = np.where(r[..., 2] < -1e-3, -cam.pos[2] / np.minimum(r[..., 2], -1e-3), 99)
    fade = np.clip(1 - (t - 4) / 16, 0, 1)[..., None]
    img = np.array([14, 24, 48]) * (1 - fade) + np.array([196, 160, 116]) * fade
    im = Image.fromarray(img.astype('u1'))
    D = ImageDraw.Draw(im)
    arc = np.linspace(np.radians(12), np.radians(168), 60)
    lines = [np.stack([np.linspace(-7.5, 7.5, 60), np.zeros(60)], 1), np.stack([6.75 * np.cos(arc), 1.575 + 6.75 * np.sin(arc)], 1)]
    for x0, y0, x1, y1 in ((-2.45, 0, -2.45, 5.8), (2.45, 0, 2.45, 5.8), (-2.45, 5.8, 2.45, 5.8), (-6.6, 0, -6.6, 2.99), (6.6, 0, 6.6, 2.99)):
        lines.append(np.stack([np.linspace(x0, x1, 40), np.linspace(y0, y1, 40)], 1))
    a = np.linspace(0, 2 * np.pi, 40)
    line3 = [np.concatenate([l, np.zeros((len(l), 1))], 1) for l in lines]
    for l, c, w in [(l, (244, 238, 226), 3) for l in line3] + [(np.stack([0.225 * np.cos(a), 1.575 + 0.225 * np.sin(a), np.full(40, 3.05)], 1), (222, 120, 40), 4),
                                                               (np.array([[-.9, 1.2, 2.9], [.9, 1.2, 2.9], [.9, 1.2, 3.95], [-.9, 1.2, 3.95], [-.9, 1.2, 2.9]]), (230, 232, 236), 3)]:
        p, z = cam.to(l)
        for i in range(len(p) - 1):
            if min(z[i], z[i + 1]) > 0.3 and abs(p[i]).max() < 4 * H:
                D.line([tuple(p[i]), tuple(p[i + 1])], fill=c, width=w)
    return im


def cell(A, f, ids, cam):
    im = floor(cam)
    poly, dep, col = [], [], []
    shade = Image.new('L', im.size, 0)
    S = ImageDraw.Draw(shade)
    light = unit(-0.45 * cam.right + 0.75 * np.array([0, 0, 1.0]) - 0.55 * cam.fwd)
    for k in ids:
        p, M = A.players[k], Mesh.of(k)
        v, n = M.pose(p, f)
        xy, _ = cam.to(v)
        t, nf = v[M.f], unit(n[M.f].mean(1))
        view = unit(cam.pos - t.mean(1))
        g = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        front = (g * view).sum(-1) > 0
        cloth = np.isin(M.c, ('Jersey', 'JerseyTrim', 'Shorts', 'ShortsTrim', 'Waistband'))
        keep = front | cloth
        nf = np.where(((nf * view).sum(-1) < 0)[:, None], -nf, nf)
        base = np.full((len(M.f), 3), 0.06)                 # hair and accessories
        kit = WHITE if p.team != 'X' else NAVY
        for name, c in {'Body': SKIN[(int(''.join(x for x in k if x.isdigit()) or 1) * 2 + (p.team == 'X')) % 5], 'Jersey': kit, 'Shorts': kit, 'JerseyTrim': GOLD, 'ShortsTrim': GOLD, 'Waistband': GOLD, 'Socks': WHITE,
                        'Shoes': WHITE if p.team != 'X' else (0.12, 0.13, 0.17), 'ShoeLining': (0.1, 0.1, 0.12), 'Midsole': WHITE, 'Outsole': GOLD, 'Eyes': (0.95, 0.95, 0.95)}.items():
            base[M.c == name] = c
        base[M.hair] = (0.07, 0.05, 0.05)
        lit = 0.40 + 0.62 * np.clip(nf @ light, 0, 1) + 0.16 * (1 - np.clip((nf * view).sum(-1), 0, 1)) ** 2
        c = (255 * np.clip(base * lit[:, None], 0, 1)).astype(int)
        z = np.linalg.norm(t.mean(1) - cam.pos, axis=1) - 0.012 * cloth
        poly.append(xy[M.f][keep]); dep.append(z[keep]); col.append(c[keep])
        s, _ = cam.to(np.concatenate([v[:, :2] + 0.12 * v[:, 2:] * light[:2], np.zeros((len(v), 1))], 1))
        for q in s[M.f].reshape(-1, 6).tolist():
            S.polygon(q, fill=110)
    im.paste((40, 30, 24), (0, 0), shade)
    D = ImageDraw.Draw(im)
    P, Z, C = np.concatenate(poly), np.concatenate(dep), np.concatenate(col)
    B = A.ball.pos[f]
    b, bz = cam.to(B)
    r = 0.121 / bz * cam.F
    zb, done = np.linalg.norm(B - cam.pos), bz < 0.3
    s, _ = cam.to([B[0], B[1], 0.0])

    def ball():
        for i in range(6):
            k = 1 - i / 7
            o = np.array([-0.30, -0.36]) * r * (1 - k)
            D.ellipse([*(b + o - r * k), *(b + o + r * k)], fill=tuple(int(x * (0.62 + 0.09 * i)) for x in (226, 116, 42)), outline=(60, 28, 12) if i == 0 else None)
    for i in np.argsort(-Z):
        if not done and Z[i] < zb:
            ball()
            done = True
        D.polygon(P[i].ravel().tolist(), fill=tuple(C[i].tolist()))
    if not done:
        ball()
    return im


def side(A, a, b, f):
    """camera yaw that sees the pair from the side with nobody in between"""
    P = {k: p.hips[f, :2] for k, p in A.players.items()}
    d, best = unit(P[b] - P[a]), None
    for w in (90, 70, 110, -90, -70, -110):
        r = np.radians(w)
        c = np.array([d[0] * np.cos(r) - d[1] * np.sin(r), d[0] * np.sin(r) + d[1] * np.cos(r)])
        occ = max(0, -(P[a] + 4.8 * c)[1] - 0.3) * 0.4 + abs(abs(w) - 90) * 0.003
        for k, p in P.items():
            q = p - P[a]
            if k not in (a, b) and 0.3 < q @ c < 6:
                occ += max(0, 1.1 - abs(q[0] * c[1] - q[1] * c[0])) * (2 if q @ c < 4 else 1)
        if best is None or occ < best[0]:
            best = (occ, float(np.degrees(np.arctan2(-c[0], c[1]))))
    return best[1]


def sheet(files, who, times, out, labels=None, yaw=None, dist=5.0, z=1.2, pitch=82, fov=40, size=(400, 560), follow=False):
    An = [Anim.load(x) for x in files]
    W, H = size
    f = [min(An[-1].n - 1, int(round(t * FPS))) for t in times]
    m = f[len(f) // 2]
    last = An[-1].players
    if yaw is None:
        yaw = side(An[-1], who[0], who[1], m) if len(who) > 1 else 90.0
    tg = np.append(np.mean([last[k].hips[m, :2] for k in who], 0), z)
    cam = Cam(tg, dist, pitch, yaw, fov, W * SS, H * SS)
    im = Image.new('RGB', (W * len(f), H * len(An)))
    D = ImageDraw.Draw(im)
    fonts = glob.glob('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
    font = ImageFont.truetype(fonts[0], 18) if fonts else ImageFont.load_default()
    for r, A in enumerate(An):
        for c, x in enumerate(f):
            x = min(x, A.n - 1)
            if follow:                              # the camera goes with the men (same angle, centred on them in every cell)
                cam = Cam(np.append(np.mean([last[k].hips[min(x, An[-1].n - 1), :2] for k in who], 0), z), dist, pitch, yaw, fov, W * SS, H * SS)
            dep = {k: float((np.append(p.hips[x, :2], 1.0) - cam.pos) @ cam.fwd) for k, p in A.players.items()}
            near = min(dep[k] for k in who)
            ids = [k for k in A.players if k in who or near - 0.25 < dep[k] < near + 6]
            im.paste(cell(A, x, ids, cam).resize((W, H), Image.LANCZOS), (c * W, r * H))
            D.text((c * W + 8, r * H + 6), f'{(labels or [""] * len(An))[r]} {times[c]:.2f} s', font=font, fill=(255, 220, 120), stroke_width=2, stroke_fill=(0, 0, 0))
    im.save(out, quality=88)
    return yaw


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='+')
    ap.add_argument('--who', required=True, help='O2,X2')
    ap.add_argument('--times', required=True, help='seconds, comma separated')
    ap.add_argument('--out', required=True)
    ap.add_argument('--labels')
    ap.add_argument('--cell', default='400x560')
    for k, v in (('yaw', None), ('dist', 5.0), ('z', 1.2), ('pitch', 82.0), ('fov', 40.0)):
        ap.add_argument('--' + k, type=float, default=v)
    ap.add_argument('--follow', action='store_true', help='centre the camera on the men in every cell (same angle)')
    a = ap.parse_args()
    y = sheet(a.files, a.who.split(','), [float(x) for x in a.times.split(',')], a.out, a.labels.split(',') if a.labels else None, a.yaw, a.dist, a.z, a.pitch, a.fov, tuple(int(x) for x in a.cell.split('x')), a.follow)
    print(a.out, 'yaw %.0f' % y)


if __name__ == '__main__':
    main()
