"""E2A Graphics Engine V2 / Cycles: the finishing pass of template/src/gev2/post.ts (haze, bloom, exposure, tone map, grade, split tone,
vignette, grain) in numpy, so a path-traced frame and a three.js frame of one style go through the same look. Input: linear light.
"""
import numpy as np

from cspace import lin, linear_to_srgb

F = np.float32
CRISP = 0.6          # the denoiser is softer than a rasteriser: path-traced pictures get this instead of the 0.25 of the grade


def _down(c):
    h, w = c.shape[0] // 2 * 2, c.shape[1] // 2 * 2
    c = c[:h, :w]
    return (c[0::2, 0::2] + c[1::2, 0::2] + c[0::2, 1::2] + c[1::2, 1::2]) * 0.25


def _blur(c):
    for ax in (0, 1):
        p = np.concatenate([np.take(c, [0], ax), c, np.take(c, [-1], ax)], ax)
        n = c.shape[ax]
        c = 0.25 * np.take(p, range(0, n), ax) + 0.5 * np.take(p, range(1, n + 1), ax) + 0.25 * np.take(p, range(2, n + 2), ax)
    return c


def _up(c, shape):
    iy, ix = [np.clip((np.arange(n) + 0.5) * m / n - 0.5, 0, m - 1) for n, m in ((shape[0], c.shape[0]), (shape[1], c.shape[1]))]
    y0, x0 = iy.astype(int), ix.astype(int)
    y1, x1 = np.minimum(y0 + 1, c.shape[0] - 1), np.minimum(x0 + 1, c.shape[1] - 1)
    fy, fx = (iy - y0)[:, None, None].astype(F), (ix - x0)[None, :, None].astype(F)
    a = c[y0][:, x0] * (1 - fx) + c[y0][:, x1] * fx
    return a * (1 - fy) + (c[y1][:, x0] * (1 - fx) + c[y1][:, x1] * fx) * fy


def bloom(c, thr, levels=6):
    c = np.minimum(c, 24)
    l = c.max(-1, keepdims=True)
    k = np.clip(l - thr + 0.25, 0, 0.5)
    c = c * np.maximum(k * k, l - thr) / np.maximum(l, 1e-4) / (1 + 0.08 * l)
    D = []
    for _ in range(levels):
        if min(c.shape[:2]) < 4:
            break
        c = _blur(_down(c))
        D.append(c)
    p = D[-1]
    for d in D[-2::-1]:
        p = d + _blur(_up(p, d.shape)) * 0.85
    return p


M1 = np.array([[0.59719, 0.35458, 0.04823], [0.07600, 0.90834, 0.01566], [0.02840, 0.13383, 0.83777]], F)
M2 = np.array([[1.60475, -0.53108, -0.07367], [-0.10208, 1.10813, -0.00605], [-0.00327, -0.07276, 1.07602]], F)


def filmic(x):
    v = np.maximum(x, 0) * 0.92 @ M1.T
    return np.clip((v * (v + 0.0245786) - 0.000090537) / (v * (0.983729 * v + 0.4329510) + 0.238081) @ M2.T, 0, 1)


def neutral(c):
    x = c.min(-1, keepdims=True)
    c = c - np.where(x < 0.08, x - 6.25 * x * x, 0.04)
    p = c.max(-1, keepdims=True)
    s, d = 0.76, 0.24
    n = 1 - d * d / (p + d - s)
    g = 1 - 1 / (0.15 * (p - n) + 1)
    y = c * n / np.maximum(p, 1e-6)
    return np.where(p < s, c, y * (1 - g) + n * g)


def finish(c, grade, haze=None, depth=None, seed=0, sharpen=None):
    """c (h, w, 3) linear -> display values 0..1 (h, w, 3)"""
    c = np.maximum(np.asarray(c, F), 0)
    H, W = c.shape[:2]
    s = grade.get('sharpen', 0.25) if sharpen is None else sharpen
    if s:
        p = np.pad(c, ((1, 1), (1, 1), (0, 0)), 'edge')
        m = (p[1:-1, 2:] + p[1:-1, :-2] + p[2:, 1:-1] + p[:-2, 1:-1]) * 0.25
        q, r = c / (1 + c), m / (1 + m)
        q = np.clip(q + (q - r) * s, 0, 0.985)
        c = q / (1 - q)
    if haze and depth is not None:
        z = np.minimum(depth, 60)[..., None]
        c = c + (lin(haze['color']).astype(F) * 0.35 - c) * (1 - np.exp(-haze['k'] * np.maximum(0, z - 6)))
    c = c + _up(bloom(c, grade['bloomThr'] / grade['exposure']), c.shape) * grade['bloom'] * 0.16
    y, x = np.mgrid[0:H, 0:W].astype(F)
    ex, ey = ((x + 0.5) / W - 0.5) * (1 + (W / H - 1) * 0.45), (y + 0.5) / H - 0.5
    t = np.clip((np.hypot(ex, ey) * 1.18 - 0.22) / 0.64, 0, 1)
    c = c * (grade['exposure'] * (1 - grade['vignette'] * t * t * (3 - 2 * t)))[..., None]
    c = neutral(c) if grade['tone'] == 'neutral' else filmic(c)
    c = linear_to_srgb(c).astype(F)
    Y = np.array([0.2126, 0.7152, 0.0722], F)
    l = (c @ Y)[..., None]
    c = l + (c - l) * grade['sat']
    c = (c - 0.45) * grade['contrast'] + 0.45
    c = np.maximum(c * np.array(grade['gain'], F) + np.array(grade['lift'], F) * (1 - c), 0) ** (1 / np.array(grade['gamma'], F))
    l = (c @ Y)[..., None]
    enc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], F) / 255
    sT, hT, k = enc(grade['shadowTint']), enc(grade['highTint']), grade['split']
    u = np.clip(l / 0.55, 0, 1)
    c = c + (sT - 0.5 * sT.sum() / 1.5) * (1 - u * u * (3 - 2 * u)) * k * 0.5
    u = np.clip((l - 0.4) / 0.6, 0, 1)
    c = c * (1 + (hT - 1) * (u * u * (3 - 2 * u) * k))
    r = np.random.RandomState(1000 + seed)
    g = (r.rand(H, W) + r.rand(H, W) - 1).astype(F)[..., None]
    return np.clip(c + g * grade['grain'] * (0.35 + 0.65 * (1 - np.abs(2 * l - 1))), 0, 1)
