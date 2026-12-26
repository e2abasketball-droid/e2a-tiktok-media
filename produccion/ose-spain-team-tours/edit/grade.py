"""E2A x OSE V001 grade: per-source normalisation + one documentary look, written as 3D LUTs (.cube).
Usage: python3 grade.py [look]   (look = natural | contrast)"""
import numpy as np, subprocess, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as T
OUT = '/tmp/ose/grade'
LOOK = sys.argv[1] if len(sys.argv) > 1 else 'natural'

def frames(src, times, W=216, H=384):
    out = []
    for t in times:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', T.SRC[src], '-frames:v', '1', '-vf', f'scale={W}:{H}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        out.append(np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255)
    return np.stack(out)

def lum(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]

def analyse(src):
    used = [(si, (go - gi) * sp) for sid, gi, go, s, si, sp in T.SHOTS if s == src]
    times = [si + d * f for si, d in used for f in (0.15, 0.5, 0.85)]
    a = frames(src, times)
    L = lum(a)
    mx, mn = a.max(-1), a.min(-1)
    sat = (mx - mn) / (mx + 1e-4)
    m = (sat < 0.14) & (L > 0.25) & (L < 0.85)          # near-neutral walls / ceilings
    cast = a[m].mean(0) if m.sum() > 200 else a.reshape(-1, 3).mean(0)
    return dict(p1=float(np.percentile(L, 1)), p50=float(np.percentile(L, 50)), p99=float(np.percentile(L, 99.3)),
                cast=[float(c) for c in cast], neutral_px=int(m.sum()))

# target white balance for neutral greys: very slightly warm hall
WARM = np.array([1.025, 1.0, 0.955])
MID = {'A': 0.47, 'B': 0.46}           # target median luma, founders (A) / sports (B)

OVERRIDE = {'A03': dict(gamma=0.95, white=0.86)}   # Marcos on the dark set: keep the low-key look

def norm_params(src, st):
    kind = 'A' if src.startswith('A') else 'B'
    if src in OVERRIDE:
        c = np.array(st['cast']); g = 1 + (c.mean() / c * WARM - 1) * 0.75
        return dict(gain=g.tolist(), black=min(st['p1'], 0.06) * 0.85, **OVERRIDE[src])
    c = np.array(st['cast']); g = c.mean() / c * WARM
    g = 1 + (g - 1) * 0.75                                # 75 % correction, keep some of the room
    black = min(st['p1'], 0.06) * 0.85
    white = max(st['p99'], 0.80)
    p50n = (st['p50'] - black) / (white - black)
    gamma = np.log(MID[kind]) / np.log(max(p50n, 1e-3))
    gamma = float(np.clip(gamma, 0.75, 1.35))
    return dict(gain=g.tolist(), black=black, white=white, gamma=gamma)

def curve(x, look):
    if look == 'contrast':
        pts = [(0, 0), (0.05, 0.012), (0.2, 0.13), (0.45, 0.45), (0.72, 0.79), (0.9, 0.925), (1, 0.965)]
    else:
        pts = [(0, 0), (0.05, 0.02), (0.2, 0.16), (0.45, 0.455), (0.72, 0.765), (0.9, 0.915), (1, 0.965)]
    xs, ys = zip(*pts)
    # monotone cubic (Fritsch-Carlson)
    xs, ys = np.array(xs), np.array(ys); d = np.diff(ys) / np.diff(xs)
    m = np.zeros_like(ys); m[1:-1] = np.where(d[:-1] * d[1:] > 0, 2 / (1 / d[:-1] + 1 / d[1:]), 0); m[0], m[-1] = d[0], d[-1]
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2); h = xs[i + 1] - xs[i]; t = (x - xs[i]) / h
    return (2*t**3-3*t**2+1)*ys[i] + (t**3-2*t**2+t)*h*m[i] + (-2*t**3+3*t**2)*ys[i+1] + (t**3-t**2)*h*m[i+1]

def apply(rgb, p, look):
    x = np.clip(rgb * np.array(p['gain']), 0, None)
    x = np.clip((x - p['black']) / (p['white'] - p['black']), 0, 1.2)
    x = np.power(np.clip(x, 0, None), p['gamma'])
    # highlight roll-off before the curve keeps whites clean, never clipped hard
    x = np.where(x > 0.85, 0.85 + (1 - np.exp(-(x - 0.85) / 0.15)) * 0.15, x)
    L = lum(x)[..., None]
    Lc = curve(np.clip(L[..., 0], 0, 1), look)[..., None]
    x = x * (Lc / np.maximum(L, 1e-4))                    # luminance curve, hue preserving
    # saturation: controlled, skin / basketball orange protected
    L = lum(x)[..., None]
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    hue = (np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) + 360) % 360
    satv = (x.max(-1) - x.min(-1)) / (x.max(-1) + 1e-4)
    skin = np.exp(-((hue - 20) / 11) ** 2)
    wood = np.exp(-((hue - 40) / 12) ** 2) * np.clip((satv - 0.25) / 0.25, 0, 1)   # parquet: keep it natural, not neon
    s = (0.86 if look == 'contrast' else 0.92) + 0.08 * skin - 0.14 * wood
    x = L + (x - L) * s[..., None]
    # split tone: cool-teal shadows, warm highlights (subtle)
    sh = np.clip(1 - L / 0.35, 0, 1); hi = np.clip((L - 0.6) / 0.4, 0, 1)
    k = 1.4 if look == 'contrast' else 1.0
    x = x + k * (sh * np.array([-0.010, 0.002, 0.010]) + hi * np.array([0.010, 0.003, -0.012]))
    return np.clip(x, 0, 1)

def write_cube(path, p, look, n=33):
    g = np.linspace(0, 1, n)
    b, gg, r = np.meshgrid(g, g, g, indexing='ij')      # r fastest
    rgb = np.stack([r, gg, b], -1).reshape(-1, 3)
    o = apply(rgb, p, look)
    with open(path, 'w') as f:
        f.write(f'TITLE "E2A_OSE_{look}"\nLUT_3D_SIZE {n}\n')
        for v in o: f.write(f'{v[0]:.5f} {v[1]:.5f} {v[2]:.5f}\n')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    srcs = sorted({s for _, _, _, s, _, _ in T.SHOTS if s != 'END'})
    params = {}
    for s in srcs:
        st = analyse(s); p = norm_params(s, st); params[s] = dict(stats=st, **p)
        write_cube(f'{OUT}/{s}_{LOOK}.cube', p, LOOK)
        print(s, {k: (round(v, 3) if isinstance(v, float) else [round(q, 3) for q in v]) for k, v in p.items()}, 'p50', round(st['p50'], 3), 'nPx', st['neutral_px'])
    json.dump(params, open(f'{OUT}/params_{LOOK}.json', 'w'), indent=1)
