"""E2A Graphics Engine V2 / Cycles: the court shader of template/src/gev2/Court.tsx evaluated on a grid (numpy). Same signed distances,
same wood texture, same paint: albedo (linear), roughness and height maps of a rectangle of the floor in play metres.
"""
import os

import numpy as np
from PIL import Image

from cspace import srgb_to_linear

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
PUB = os.path.join(ROOT, 'template', 'public')
F = np.float32


def _band(d, h, a):
    return np.clip((h - np.abs(d)) / a + 0.5, 0, 1)


def _in(d, a):
    return np.clip(0.5 - d / a, 0, 1)


def _noise(x, y, seed=0):
    """smooth value noise on the grid x (1, w) by y (h, 1), computed small and enlarged"""
    r = np.random.RandomState(20261223 + seed)
    x0, x1, y0, y1 = np.floor(x.min()) - 1, np.ceil(x.max()) + 2, np.floor(y.min()) - 1, np.ceil(y.max()) + 2
    G = r.rand(int(y1 - y0) + 2, int(x1 - x0) + 2).astype(F)
    ix, fx = np.floor(x).astype(int).ravel(), (x - np.floor(x)).ravel()
    iy, fy = np.floor(y).astype(int).ravel(), (y - np.floor(y)).ravel()
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    ix, iy = ix - int(x0), iy - int(y0)
    a = G[iy][:, ix] * (1 - fx) + G[iy][:, ix + 1] * fx
    b = G[iy + 1][:, ix] * (1 - fx) + G[iy + 1][:, ix + 1] * fx
    return (a * (1 - fy)[:, None] + b * fy[:, None]).astype(F)


def _decal(shape, X, Y, img, u, v):
    """bilinear sample of an image (h, w, c) at u, v (v up); zero outside"""
    h, w = img.shape[:2]
    m = (u > 0) & (u < 1) & (v > 0) & (v < 1)
    out = np.zeros(shape + (img.shape[2],), F)
    if not m.any():
        return out
    x, y = np.clip(u[m] * w - 0.5, 0, w - 1.001), np.clip((1 - v[m]) * h - 0.5, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    fx, fy = (x - i)[:, None], (y - j)[:, None]
    out[m] = (img[j, i] * (1 - fx) + img[j, np.minimum(i + 1, w - 1)] * fx) * (1 - fy) + (img[np.minimum(j + 1, h - 1), i] * (1 - fx) + img[np.minimum(j + 1, h - 1), np.minimum(i + 1, w - 1)] * fx) * fy
    return out


def court_maps(cu, region, ppm, folder=None, proj=None, floor_rect=None):
    """cu = scene.json 'court'; region [x0, x1, y0, y1] in metres; ppm = pixels per metre (multiple of 25)
    -> albedo (h, w, 3), rough (h, w), height (h, w) in metres, light (h, w, 3) of the projection layer or None. Row 0 = y1 (image order)"""
    ppm = max(25, int(round(ppm / 25)) * 25)
    x0, x1, y0, y1 = region
    w, h = int(round((x1 - x0) * ppm)), int(round((y1 - y0) * ppm))
    X = (x0 + (np.arange(w, dtype=np.float64) + 0.5) / ppm)[None, :].astype(F)
    Y = (y1 - (np.arange(h, dtype=np.float64) + 0.5) / ppm)[:, None].astype(F)
    a = F(1.4 / ppm)
    # ---- wood: board tone, grain, gaps (3.84 x 7.68 m tile, resized to this density)
    im = Image.open(os.path.join(PUB, 'gev2/floor/wood-detail.jpg')).convert('RGB').resize((round(3.84 * ppm), round(7.68 * ppm)), Image.LANCZOS)
    T = np.asarray(im, F) / 255
    ix = np.floor(X.ravel() * ppm).astype(int) % T.shape[1]
    iy = (T.shape[0] - 1 - np.floor(Y.ravel() * ppm).astype(int)) % T.shape[0]
    wd = T[iy][:, ix]
    r, g, b = wd[..., 0], wd[..., 1], wd[..., 2]
    tone_k, grain_k, gap_k, rough_k = cu['uWoodK']
    slow = _noise(X * 0.55, Y * 0.22) - 0.5
    tone = np.clip(0.5 + (r - 0.5) * 1.6 * tone_k + slow * 0.22, 0, 1)[..., None]
    c3 = lambda k: np.array(cu[k], F)
    C = c3('uDark') * (1 - tone) + c3('uLight') * tone
    C = C * ((1 + (g - 0.5) * 1.5 * grain_k) * (1 + (b - 1) * gap_k))[..., None]
    rough = rough_k * (0.82 + 0.5 * _noise(X * 1.7, Y * 1.7, 1) * (0.6 + 0.8 * (1 - g)))
    # ---- signed distances (both halves share the markings)
    yN = np.minimum(Y, 28 - Y)
    ax = np.abs(X)
    dEdge = np.maximum(ax - 7.5, -yN)
    rB = np.sqrt(X * X + (yN - 1.575) ** 2)
    dKey = np.maximum(ax - 2.45, yN - 5.8)
    rC = np.sqrt(X * X + (Y - 14) ** 2)
    rF = np.sqrt(X * X + (yN - 5.8) ** 2)
    rx, r3 = cu['uRules']
    joinY = 1.575 + np.sqrt(r3 * r3 - rx * rx)
    corner = yN < joinY
    P = cu['uPaint']
    through = (0.90 + 0.10 * b + (g - 0.5) * 0.10)[..., None]
    mix = lambda C, col, k: C + (col * through - C) * k[..., None]
    if P[3]:
        C = mix(C, c3('uThreeC'), P[3] * _in(np.where(corner, ax - rx, rB - r3), a) * _in(dEdge, a))
    kKey, kCir, kApr = P[0] * _in(dKey, a) * _in(-yN, a), P[2] * _in(rC - 1.8, a), P[1] * _in(-dEdge, a)
    C = mix(C, c3('uKeyC'), kKey)
    C = mix(C, c3('uCircleC'), kCir)
    C = mix(C, c3('uApronC'), kApr)
    painted = np.maximum(np.maximum(kKey, kCir), kApr)
    rough = rough + (rough_k * 1.12 - rough) * painted * 0.6
    # ---- logo in the centre circle, lettering on the apron
    L0, _, Lo, asp = cu['uLogoK']
    XX, YY = np.broadcast_arrays(X, Y)
    if Lo > 0 and L0 > 0 and y1 > 14 - L0:
        lg = np.asarray(Image.open(os.path.join(PUB, 'brand/e2a-logo-2026.png')).convert('RGBA'), F) / 255
        lg[..., :3] = srgb_to_linear(lg[..., :3])
        d = _decal(C.shape[:2], X, Y, lg, 0.5 - XX / L0, 0.5 - (YY - 14) / (L0 / asp))
        C = C + (d[..., :3] * through - C) * (d[..., 3:] * Lo)
    if cu.get('uWordOn') and folder and cu.get('word'):
        wt = np.asarray(Image.open(os.path.join(folder, cu['word'])).convert('RGBA'), F)[..., 3:] / 255
        k = np.where(YY < 0, _decal(C.shape[:2], X, Y, wt, 0.5 - XX / 9.6, (-YY - 0.42) / 1.2)[..., 0], 0)
        s = np.sign(XX)
        k = np.maximum(k, np.where(ax > 7.6, _decal(C.shape[:2], X, Y, wt, 0.5 - s * (YY - 7) / 9.6, (np.abs(XX) - 7.95) / 1.2)[..., 0], 0))
        C = mix(C, c3('uWordC'), k * cu['uWordOn'])
    # ---- lines, 5 cm
    e = F(0.025)
    L = _band(np.maximum(ax - 7.525, np.abs(Y - 14) - 14.025), e, a)
    L = np.maximum(L, np.where(ax < 7.5, _band(Y - 14, e, a), 0))
    L = np.maximum(L, _band(rC - 1.775, e, a))
    inside = yN > 0
    q = _band(np.maximum(ax - 2.425, yN - 5.775), e, a)
    q = np.maximum(q, np.where(yN > 5.8, _band(rF - 1.775, e, a), 0))
    q = np.maximum(q, np.where(corner, _band(ax - rx + 0.025, e, a), _band(rB - r3 + 0.025, e, a)))
    q = np.maximum(q, np.where(yN > 1.575, _band(rB - 1.275, e, a), np.where(yN > 1.2, _band(ax - 1.275, e, a), 0)))
    mx = ax - 2.5
    m = np.maximum(np.maximum(_band(yN - 1.775, e, a), _band(yN - 2.875, F(0.2), a)), np.maximum(_band(yN - 3.95, e, a), _band(yN - 4.825, e, a)))
    q = np.maximum(q, np.where((mx > -0.05) & (mx < 0.12), m * _in(mx - 0.1, a), 0))
    q = np.maximum(q, np.where((ax > 7.5) & (ax < 7.72), _band(yN - 8.325, e, a), 0))
    L = np.maximum(L, np.where(inside, q, 0))
    line = np.broadcast_to(c3('uLineC'), C.shape)
    if cu.get('uLineAuto'):
        s = np.clip((C @ np.array([0.3, 0.6, 0.1], F) - 0.25) / 0.15, 0, 1)
        s = (s * s * (3 - 2 * s))[..., None]
        line = line * (1 - s) + np.array([0.0033, 0.0116, 0.0467], F) * s
    C = C + (line * (0.93 + 0.07 * b)[..., None] - C) * L[..., None]
    rough = rough + (rough_k * 1.15 - rough) * L
    # ---- beyond the apron
    out = _in(-np.maximum(ax - 7.5 - cu['uApronW'], np.abs(Y - 14) - 14 - cu['uApronW']), a)
    C = C + (c3('uSurround') - C) * out[..., None]
    rough = rough + (0.7 - rough) * out
    # ---- floor projection layer: darkens the wood, its light comes back as emission
    light = None
    if proj:
        fr = floor_rect
        g_ = np.asarray(Image.open(proj).convert('RGBA'), F) / 255
        g_ = np.concatenate([srgb_to_linear(g_[..., :3] * g_[..., 3:]), g_[..., 3:]], -1).astype(F)   # premultiplied before the decode, as WebGL uploads it
        d = _decal(C.shape[:2], X, Y, g_, (XX - fr['x0']) / (fr['x1'] - fr['x0']), (YY - fr['y0']) / (fr['y1'] - fr['y0']))
        gain, under, ink = cu['uProjK']
        C = C * (1 - under * d[..., 3:] * (1 - ink))
        if ink:
            k = np.minimum(1, d[..., 3:] * 1.5) * ink
            C = C + (d[..., :3] / np.maximum(1e-3, d[..., 3:] ** 2.2) - C) * k
        light = d[..., :3] * gain * (1 - ink)
    height = (b - 1) * 0.0006 * (1 - 0.55 * painted) * (1 - out) + (r - 0.5) * 0.00012   # gap 0.6 mm, boards a little uneven
    return np.clip(C, 0, 1).astype(F), np.clip(rough, 0.05, 1).astype(F), height.astype(F), light
