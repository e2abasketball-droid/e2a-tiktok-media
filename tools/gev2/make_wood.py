"""E2A Graphics Engine V2: hardwood detail map (original, procedural, deterministic).

One neutral, tileable texture for every wood species: the shader colours it with the palette of the floor preset.
  R  plank tone (each board has its own tone, 0..1)          G  grain (fine fibres + cathedral figure, 0.5 = neutral)
  B  board bevel / joint mask (0 = gap, 1 = board surface)
Tile = 3.84 m across (64 boards of 60 mm) x 7.68 m along the boards.
  python3 tools/gev2/make_wood.py template/public/gev2/floor/wood-detail.jpg
"""
import sys

import numpy as np
from PIL import Image

N = 2048
BOARDS = 64
SEED = 7


def smooth_noise(rng, h, w, gy, gx):
    """tileable value noise with gy x gx cells"""
    g = rng.random((gy, gx))
    y = np.arange(h) / h * gy
    x = np.arange(w) / w * gx
    y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int)
    fy, fx = y - y0, x - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[np.ix_(y0 % gy, x0 % gx)]
    b = g[np.ix_(y0 % gy, (x0 + 1) % gx)]
    c = g[np.ix_((y0 + 1) % gy, x0 % gx)]
    d = g[np.ix_((y0 + 1) % gy, (x0 + 1) % gx)]
    fx = fx[None, :]
    fy = fy[:, None]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def main(out):
    rng = np.random.default_rng(SEED)
    bw = N // BOARDS
    tone = np.zeros((N, N), np.float32)
    grain = np.zeros((N, N), np.float32)
    bevel = np.ones((N, N), np.float32)
    fine = smooth_noise(rng, N, N, 48, 1024) * 0.55 + smooth_noise(rng, N, N, 160, 2048) * 0.45
    pores = smooth_noise(rng, N, N, 220, 2048)
    for b in range(BOARDS):
        x0 = b * bw
        # staggered joints: 3-5 boards along the 7.68 m tile
        cuts = np.sort(rng.integers(0, N, rng.integers(3, 6)))
        cuts = cuts[np.diff(np.concatenate([cuts, [cuts[0] + N]])) > 170]
        if len(cuts) == 0:
            cuts = np.array([rng.integers(0, N)])
        for i, c0 in enumerate(cuts):
            c1 = cuts[(i + 1) % len(cuts)]
            rows = np.arange(c0, c1 if c1 > c0 else c1 + N) % N
            t = np.clip(rng.normal(0.5, 0.17), 0.05, 0.95)
            tone[np.ix_(rows, np.arange(x0, x0 + bw))] = t
            # cathedral figure: distorted ellipses along the board, some boards almost plain
            k = rng.random()
            L = len(rows)
            yy = (np.arange(L) / N * 7.68)[:, None]
            xx = ((np.arange(bw) + 0.5) / bw - 0.5)[None, :]
            wob = np.interp(np.arange(L), np.linspace(0, L, 9), rng.normal(0, 0.12, 9))[:, None]
            cen = rng.uniform(-0.5, 0.5)
            r = np.sqrt((xx - cen + wob) ** 2 * 9 + ((yy - yy.mean()) * rng.uniform(0.25, 0.7)) ** 2)
            fig = 0.5 + 0.5 * np.sin(r * rng.uniform(9, 22) + rng.uniform(0, 6.28))
            grain[np.ix_(rows, np.arange(x0, x0 + bw))] = (fig ** 2 - 0.35) * (0.10 + 0.55 * k * k)
            j = rows[0]
            for q, v in ((0, 0.25), (1, 0.7)):
                bevel[(j + q) % N, x0:x0 + bw] = np.minimum(bevel[(j + q) % N, x0:x0 + bw], v)
        for q, v in ((0, 0.18), (1, 0.72), (bw - 1, 0.72)):
            bevel[:, x0 + q] = np.minimum(bevel[:, x0 + q], v)
    g = 0.5 + 0.34 * (fine - 0.5) + 0.34 * grain - 0.22 * np.clip(pores - 0.78, 0, 1) * 4
    slow = smooth_noise(rng, N, N, 6, 24)
    t = np.clip(tone + 0.10 * (slow - 0.5), 0, 1)
    img = np.stack([t, np.clip(g, 0, 1), bevel], -1)
    Image.fromarray((img * 255 + 0.5).astype(np.uint8)).save(out, quality=94, subsampling=0)
    print(out, img.mean((0, 1)))


if __name__ == '__main__':
    main(sys.argv[1])
