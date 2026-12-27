"""Measure the restricted arc as it is actually painted on this court (radius and centre along y), jointly with the floor
homographies of several frames, by chamfer fit to the dark line pixels (people masked). FIBA values are only the start."""
import sys, json, numpy as np, cv2
sys.path.insert(0, '/tmp/ose7/scripts'); sys.path.insert(0, '/tmp/ose6/scripts')
import court as C, track_court as T
from scipy.optimize import least_squares
FIXED = ('lane_l', 'lane_r', 'ft', 'ftc', 'base')
def prep(frame, m8, H):
    occ = cv2.dilate((m8 > 90).astype(np.uint8), np.ones((15, 15), np.uint8))
    msk = C.line_mask(frame, T.floor_poly(H)); msk[occ > 0] = 0
    return C.dist_map(msk)
def fit(frames, masks, Hs, cap=20.0):
    S = C.model(); fixed = np.concatenate([S[k] for k in FIXED]); ang = np.linspace(-90, 90, 120)
    dts = [prep(f, m, H) for f, m, H in zip(frames, masks, Hs)]
    p0 = np.r_[C.RA_R, C.RA_C, np.concatenate([(H / H[2, 2]).ravel()[:8] for H in Hs])]
    def res(p):
        r, cy = p[0], p[1]; arc = np.column_stack([r * np.sin(np.radians(ang)), cy + r * np.cos(np.radians(ang))])
        pts = np.vstack([fixed, arc]); out = []
        for k, dt in enumerate(dts):
            H = np.append(p[2 + 8 * k: 10 + 8 * k], 1).reshape(3, 3); q = C.proj(H, pts); h, w = dt.shape
            inside = (q[:, 0] > 2) & (q[:, 0] < w - 3) & (q[:, 1] > 2) & (q[:, 1] < h - 3)
            out.append(np.where(inside, np.minimum(C.bilinear(dt, q), cap), 0.0))
        return np.concatenate(out)
    sol = least_squares(res, p0, loss='soft_l1', f_scale=2.0, x_scale='jac', max_nfev=300)
    Hn = [np.append(sol.x[2 + 8 * k: 10 + 8 * k], 1).reshape(3, 3) for k in range(len(Hs))]
    r0 = res(p0); r1 = sol.fun
    return sol.x[0], sol.x[1], Hn, float(np.median(r0[r0 > 0])), float(np.median(r1[r1 > 0]))
