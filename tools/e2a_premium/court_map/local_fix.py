"""Local glue: per frame, measure where the real painted restricted arc (and the nearby left lane line) is along the normals of
the projected model and solve a small image-space translation so that the map's attachment points sit on the centre of the real
arc. Smoothed in time (Savitzky-Golay) so it can only remove registration noise, never add jitter."""
import numpy as np, cv2, sys
sys.path.insert(0, '/tmp/ose7/scripts'); import court as C
def normal_offsets(gray, matte, H, pts, nrm, span=14):
    out = []
    for p, n in zip(pts, nrm):
        q0 = C.proj(H, p[None])[0]; q1 = C.proj(H, (p + 0.05 * n)[None])[0]; nd = (q1 - q0) / np.linalg.norm(q1 - q0)
        if not (20 < q0[0] < gray.shape[1] - 20 and 20 < q0[1] < gray.shape[0] - 20): out.append((np.nan, nd)); continue
        t = np.linspace(-span, span, 4 * span + 1); S = q0[None] + t[:, None] * nd[None]
        mv = C.bilinear(matte, S)
        if mv.max() > 0.15: out.append((np.nan, nd)); continue
        v = C.bilinear(gray, S); bg = np.median(np.r_[v[:8], v[-8:]]); w = np.clip(bg * 0.6 - v, 0, None)
        if w.sum() < 30 or bg < 90: out.append((np.nan, nd)); continue
        c = (t * w).sum() / w.sum()
        out.append((c, nd))
    return out
def samples(a1, a2, margin=25, step=2.0, lane=False):
    ang = np.arange(max(-88, a1 - margin), min(88, a2 + margin) + 0.1, step)
    P = C.arc(0, C.RA_C, C.RA_R, ang[0], ang[-1], len(ang)); N = (P - np.array([0, C.RA_C])) / C.RA_R
    if lane:
        y = np.arange(2.3, 5.3, 0.12); L = np.column_stack([np.full(len(y), -C.LANE_W / 2), y])
        P = np.vstack([P, L]); N = np.vstack([N, np.tile([1.0, 0.0], (len(y), 1))])
    return P, N
def solve(offs):
    A = []; b = []
    for c, nd in offs:
        if np.isfinite(c): A.append(nd); b.append(c)
    if len(A) < 6: return None, 0
    A = np.array(A); b = np.array(b); d = np.linalg.lstsq(A, b, rcond=None)[0]
    for _ in range(2):   # robust re-weight
        r = A @ d - b; k = np.abs(r) < max(1.5, 2.5 * np.median(np.abs(r)))
        if k.sum() >= 6: d = np.linalg.lstsq(A[k], b[k], rcond=None)[0]
    return d, len(b)
def solve3(offs, Q, c, lam=2000.0):
    """unknowns (dx, dy, e): q' = q + d + e (q - c). Ridge on e (lam ~ px^2) keeps the scale term tame when one side is hidden."""
    A = []; b = []
    for (o, nd), q in zip(offs, Q):
        if np.isfinite(o): A.append([nd[0], nd[1], nd @ (q - c)]); b.append(o)
    if len(A) < 6: return None, len(A)
    A = np.array(A); b = np.array(b); R = np.diag([0, 0, lam])
    def ls(A, b): return np.linalg.solve(A.T @ A + R, A.T @ b)
    x = ls(A, b)
    for _ in range(2):
        r = A @ x - b; k = np.abs(r) < max(1.2, 2.5 * np.median(np.abs(r)))
        if k.sum() >= 6: x = ls(A[k], b[k])
    return x, len(b)
def fix_track(frames, mattes, Hs, a1, a2, idx, lane=True):
    """returns corrected homographies for frame indices idx (list), plus the raw and smoothed parameters."""
    from scipy.signal import savgol_filter
    P, N = samples(a1, a2, margin=90, step=3, lane=lane)
    raw = []
    for i in idx:
        g = cv2.cvtColor(frames[i], cv2.COLOR_RGB2GRAY).astype(np.float32)
        offs = normal_offsets(g, mattes[i], Hs[i], P, N); Q = C.proj(Hs[i], P); c = C.proj(Hs[i], np.array([[0, C.RA_C]]))[0]
        x, n = solve3(offs, Q, c); raw.append([np.nan] * 3 if x is None else list(x))
    raw = np.array(raw); t = np.arange(len(idx))
    for k in range(3):
        ok = np.isfinite(raw[:, k]); raw[~ok, k] = np.interp(t[~ok], t[ok], raw[ok, k])
    sm = savgol_filter(raw, 9, 2, axis=0) if len(idx) >= 9 else raw
    out = []
    for i, (dx, dy, e) in zip(idx, sm):
        c = C.proj(Hs[i], np.array([[0, C.RA_C]]))[0]
        A = np.array([[1 + e, 0, dx - e * c[0]], [0, 1 + e, dy - e * c[1]], [0, 0, 1]]); Hn = A @ Hs[i]; out.append(Hn / Hn[2, 2])
    return out, raw, sm
