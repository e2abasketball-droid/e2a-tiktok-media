"""E2A Graphics Engine V2: garment relief maps (original, procedural, deterministic).

Tangent-space slope of the cloth folds + cavity shading, painted on the garment UV cylinder (u around the body, v down).
  R, G = 0.5 + 0.5 * normal.xy     B = cavity (1 = open cloth, 0 = bottom of a crease)
  python3 tools/gev2/make_fabric.py template/public/gev2/athletes
"""
import sys

import numpy as np
from PIL import Image

W, H = 1536, 768


def vnoise(rng, w, h, gx, gy):
    g = rng.random((gy + 1, gx))
    x, y = np.arange(w) / w * gx, np.arange(h) / h * gy
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    fx, fy = fx * fx * (3 - 2 * fx), (fy * fy * (3 - 2 * fy))[:, None]
    a, b = g[np.ix_(y0, x0 % gx)], g[np.ix_(y0, (x0 + 1) % gx)]
    c, d = g[np.ix_(y0 + 1, x0 % gx)], g[np.ix_(y0 + 1, (x0 + 1) % gx)]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def ridge(phase, p):
    """soft fold profile: rounded ridge, narrow valley"""
    s = 0.5 + 0.5 * np.cos(2 * np.pi * phase)
    return s ** p


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def relief(kind, seed):
    rng = np.random.default_rng(seed)
    u = np.arange(W)[None, :] / W
    v = np.arange(H)[:, None] / H
    n1 = vnoise(rng, W, H, 7, 5) - 0.5
    n2 = vnoise(rng, W, H, 16, 10) - 0.5
    n3 = vnoise(rng, W, H, 40, 26) - 0.5
    h = np.zeros((H, W))
    if kind == 'jersey':
        # long drapes from the shoulders to the waist; diagonal pulls at the sides; blousing at the waist
        side = np.abs(((u * 2) % 1) - 0.5) * 2          # 1 at u = 0, .5 (sides), 0 at .25, .75 (front / back)
        drape = ridge(u * 11 + 0.9 * n1 + 0.35 * np.sin(3 * v + 6.28 * u), 1.6)
        h += drape * (0.25 + 0.75 * smooth(0.25, 0.95, v)) * 5.2e-3
        diag = ridge(u * 9 + v * 3.1 * np.sign(np.sin(2 * np.pi * 2 * u + 0.3)) + 1.1 * n1, 2.2)
        h += diag * smooth(0.35, 0.9, side) * smooth(0.12, 0.5, v) * 4.0e-3
        bunch = ridge(v * 8.5 + 1.6 * n1 + 0.6 * n2, 1.8)
        h += bunch * smooth(0.66, 1.0, v) * 4.4e-3
    else:
        legs = ridge(u * 13 + 1.0 * n1 + 0.2 * v, 1.5)
        h += legs * (0.35 + 0.65 * smooth(0.1, 0.9, v)) * 6.0e-3
        gather = ridge(u * 46 + 1.5 * n2, 1.2)
        h += gather * (1 - smooth(0.04, 0.22, v)) * 2.2e-3
        diag = ridge(u * 6 + v * 2.2 * np.sign(np.sin(2 * np.pi * u * 2)) + 1.3 * n1, 2.0)
        h += diag * smooth(0.2, 0.7, v) * 3.6e-3
    h += n2 * 2.4e-3 + n3 * 1.0e-3
    # metres per texel: circumference ~1.25 m, length ~0.75 (jersey) / 0.55 m (shorts)
    du = 1.25 / W
    dv = (0.75 if kind == 'jersey' else 0.55) / H
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * du)
    gy = np.zeros_like(h)
    gy[1:-1] = (h[2:] - h[:-2]) / (2 * dv)
    nx, ny = -gx, -gy
    ln = np.sqrt(nx * nx + ny * ny + 1)
    lap = (np.roll(h, 14, 1) + np.roll(h, -14, 1) + np.roll(h, 14, 0) + np.roll(h, -14, 0)) / 4 - h
    cav = np.clip(1 - np.clip(lap, 0, None) * 170, 0.45, 1)
    img = np.stack([0.5 + 0.5 * nx / ln, 0.5 + 0.5 * ny / ln, cav], -1)
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


if __name__ == '__main__':
    for k, s in (('jersey', 11), ('shorts', 23)):
        out = f'{sys.argv[1]}/{k}-relief.jpg'
        a = relief(k, s)
        Image.fromarray(a).save(out, quality=93, subsampling=0)
        print(out, a.std((0, 1)))
