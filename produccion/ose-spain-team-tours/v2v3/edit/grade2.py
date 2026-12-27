"""V002/V003 grade: per-source normalisation + one natural documentary look (3D LUT per source),
plus a soft face-exposure mask for founder shots (black clothing must not drag faces down)."""
import numpy as np, subprocess, sys, json, os, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import srcs
OUT = '/tmp/ose2/grade'

def frames(src, times, W=216, H=384):
    out = []
    for t in times:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', srcs.path(src), '-frames:v', '1', '-vf', f'scale={W}:{H}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(raw) == W * H * 3: out.append(np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255)
    return np.stack(out)

lum = lambda a: 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]

def analyse(src, segs):
    times = [a + (b - a) * f for a, b in segs for f in (0.15, 0.5, 0.85)]
    a = frames(src, times); L = lum(a)
    mx, mn = a.max(-1), a.min(-1); sat = (mx - mn) / (mx + 1e-4)
    m = (sat < 0.14) & (L > 0.25) & (L < 0.85)
    cast = a[m].mean(0) if m.sum() > 200 else a.reshape(-1, 3).mean(0)
    return dict(p1=float(np.percentile(L, 1)), p50=float(np.percentile(L, 50)), p99=float(np.percentile(L, 99.3)),
                cast=[float(c) for c in cast], neutral_px=int(m.sum()))

WARM = np.array([1.022, 1.0, 0.96])
MID = {'A': 0.45, 'B': 0.46}
OVERRIDE = {'A03': dict(gamma=0.93, white=0.86)}       # Marcos on the dark set: keep low-key, faces lifted by mask

def norm_params(src, st):
    kind = 'A' if src.startswith('A') else 'B'
    c = np.array(st['cast']); g = 1 + (c.mean() / c * WARM - 1) * 0.75
    black = min(st['p1'], 0.06) * 0.85
    if src in OVERRIDE: return dict(gain=g.tolist(), black=black, **OVERRIDE[src])
    white = max(st['p99'], 0.80)
    if st.get('face_L'):                      # founders: expose for the face, let black clothing stay black
        fn = (st['face_L'] * float(np.mean(g)) - black) / (white - black)
        gface = float(np.clip(np.log(0.50) / np.log(max(fn, 1e-3)), 0.62, 1.10))
        gamma = float(np.clip(gface, 0.88, 1.10))              # global: keep the bright hall from washing out
        return dict(gain=g.tolist(), black=black, white=white, gamma=gamma, gamma_face=gface)
    else:
        p50n = (st['p50'] - black) / (white - black)
        raw = np.log(MID[kind]) / np.log(max(p50n, 1e-3))
        gamma = float(np.clip(1 + (raw - 1) * 0.6, 0.85, 1.25))   # normalise toward a common mid, but keep each scene's key
    return dict(gain=g.tolist(), black=black, white=white, gamma=gamma)

def curve(x):
    pts = [(0, 0), (0.05, 0.014), (0.2, 0.15), (0.45, 0.455), (0.72, 0.775), (0.9, 0.92), (1, 0.965)]   # deep blacks w/ detail, soft top
    xs, ys = map(np.array, zip(*pts)); d = np.diff(ys) / np.diff(xs)
    m = np.zeros_like(ys); m[1:-1] = np.where(d[:-1] * d[1:] > 0, 2 / (1 / d[:-1] + 1 / d[1:]), 0); m[0], m[-1] = d[0], d[-1]
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2); h = xs[i + 1] - xs[i]; t = (x - xs[i]) / h
    return (2*t**3-3*t**2+1)*ys[i] + (t**3-2*t**2+t)*h*m[i] + (-2*t**3+3*t**2)*ys[i+1] + (t**3-t**2)*h*m[i+1]

def apply(rgb, p):
    x = np.clip(rgb * np.array(p['gain']), 0, None)
    x = np.clip((x - p['black']) / (p['white'] - p['black']), 0, 1.2)
    x = np.power(np.clip(x, 0, None), p['gamma'])
    x = np.where(x > 0.85, 0.85 + (1 - np.exp(-(x - 0.85) / 0.15)) * 0.15, x)
    L = lum(x)[..., None]; Lc = curve(np.clip(L[..., 0], 0, 1))[..., None]
    x = x * (Lc / np.maximum(L, 1e-4))
    L = lum(x)[..., None]; r, g, b = x[..., 0], x[..., 1], x[..., 2]
    hue = (np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) + 360) % 360
    satv = (x.max(-1) - x.min(-1)) / (x.max(-1) + 1e-4)
    skin = np.exp(-((hue - 20) / 11) ** 2)
    wood = np.exp(-((hue - 40) / 12) ** 2) * np.clip((satv - 0.30) / 0.25, 0, 1)
    s = 0.93 + 0.06 * skin - 0.07 * wood                 # natural skin, warm (not neon) parquet
    x = L + (x - L) * s[..., None]
    sh = np.clip(1 - L / 0.35, 0, 1); hi = np.clip((L - 0.6) / 0.4, 0, 1)
    x = x + sh * np.array([-0.006, 0.001, 0.007]) + hi * np.array([0.008, 0.003, -0.010])
    return np.clip(x, 0, 1)

def write_cube(path, p, n=33):
    g = np.linspace(0, 1, n); b, gg, r = np.meshgrid(g, g, g, indexing='ij')
    o = apply(np.stack([r, gg, b], -1).reshape(-1, 3), p)
    with open(path, 'w') as f:
        f.write('TITLE "E2A_OSE_V2"\nLUT_3D_SIZE %d\n' % n)
        for v in o: f.write(f'{v[0]:.5f} {v[1]:.5f} {v[2]:.5f}\n')

def face_mask(src, dur, out_png, lift_ref=None):
    """Median face box over the take -> soft elliptical mask (1080x1920 PNG, 8-bit)."""
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    boxes = []
    for t in np.linspace(0.2, dur - 0.2, 9):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', srcs.path(src), '-frames:v', '1', '-vf', 'scale=540:960',
                              '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
        im = np.frombuffer(raw, np.uint8).reshape(960, 540)
        f = cas.detectMultiScale(im, 1.1, 5, minSize=(40, 40))
        if len(f): boxes.append(max(f, key=lambda b: b[2] * b[3]))
    if not boxes: return None
    x, y, w, h = np.median(np.array(boxes), 0) * 2
    cx, cy = x + w / 2, y + h * 0.55
    yy, xx = np.mgrid[0:1920, 0:1080]
    d = ((xx - cx) / (w * 0.95)) ** 2 + ((yy - cy) / (h * 1.15)) ** 2
    m = np.clip(1.0 - (np.sqrt(d) - 0.6) / 0.6, 0, 1); m = m * m * (3 - 2 * m)
    cv2.imwrite(out_png, (m * 255).astype(np.uint8))
    return dict(cx=float(cx), cy=float(cy), w=float(w), h=float(h), n=len(boxes))

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    plan = json.load(open(sys.argv[1]))           # {src: [[t0,t1],...]}
    params = json.load(open(f'{OUT}/params.json')) if os.path.exists(f'{OUT}/params.json') else {}
    for s, segs in plan.items():
        if s in params and os.path.exists(f'{OUT}/{s}.cube'): continue
        st = analyse(s, segs); face = None
        if s.startswith('A'):
            dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', srcs.path(s)], capture_output=True, text=True).stdout)
            face = face_mask(s, dur, f'{OUT}/{s}_face.png')
            if face:
                fr_ = frames(s, [dur * 0.3, dur * 0.6], 1080, 1920); x0, y0 = int(face['cx'] - face['w'] * 0.3), int(face['cy'] - face['h'] * 0.3)
                st['face_L'] = float(np.median(lum(fr_[:, y0:y0 + int(face['h'] * 0.6), x0:x0 + int(face['w'] * 0.6)])))
        p = norm_params(s, st); params[s] = dict(stats=st, **p); params[s]['face'] = face
        write_cube(f'{OUT}/{s}.cube', p)
        if 'gamma_face' in p and face and p['gamma_face'] < p['gamma'] - 0.02:
            write_cube(f'{OUT}/{s}_lift.cube', dict(p, gamma=p['gamma_face']))
        print(s, 'gamma', round(p['gamma'], 3), 'gface', round(p.get('gamma_face', 0), 3), 'p50', round(st['p50'], 3), 'faceL', round(st.get('face_L', 0), 3))
    json.dump(params, open(f'{OUT}/params.json', 'w'), indent=1)
