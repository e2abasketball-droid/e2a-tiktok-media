"""E2A court registration: FIBA half-court line model (metres, x along the baseline, y from the baseline toward midcourt;
basket/rim centre over (0,1.575)), dark-line masks, chamfer refinement of a floor homography H (court metres -> image px)."""
import numpy as np, cv2
from scipy.optimize import least_squares
RA_R, RA_C, FT_R, LANE_W, FT_Y = 1.25, 1.575, 1.8, 4.9, 5.8
def arc(cx, cy, r, a0, a1, n):           # angles from +y axis (toward midcourt), degrees, x = cx + r sin a, y = cy + r cos a
    a = np.radians(np.linspace(a0, a1, n)); return np.column_stack([cx + r * np.sin(a), cy + r * np.cos(a)])
def model(ra_r=RA_R, step=0.04):
    segs = {}
    hw = LANE_W / 2
    segs['lane_l'] = np.column_stack([np.full(int(FT_Y / step), -hw), np.linspace(0.3, FT_Y, int(FT_Y / step))])
    segs['lane_r'] = np.column_stack([np.full(int(FT_Y / step), hw), np.linspace(0.3, FT_Y, int(FT_Y / step))])
    segs['ft'] = np.column_stack([np.linspace(-hw, hw, int(LANE_W / step)), np.full(int(LANE_W / step), FT_Y)])
    segs['base'] = np.column_stack([np.linspace(-4.5, 4.5, int(9 / step)), np.zeros(int(9 / step))])
    segs['ftc'] = arc(0, FT_Y, FT_R, -90, 90, int(np.pi * FT_R / step))          # solid half toward midcourt
    segs['ra'] = arc(0, RA_C, ra_r, -90, 90, int(np.pi * ra_r / step))
    segs['ra_l'] = np.column_stack([np.full(10, -ra_r), np.linspace(1.2, RA_C, 10)])
    segs['ra_r'] = np.column_stack([np.full(10, ra_r), np.linspace(1.2, RA_C, 10)])
    return segs
def proj(H, P):
    q = np.column_stack([P, np.ones(len(P))]) @ H.T; return q[:, :2] / q[:, 2:3]
def line_mask(rgb, floor_poly=None, thr=72):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV); v = hsv[..., 2].astype(np.int16); s = hsv[..., 1].astype(np.int16)
    m = ((v < thr) & (s < 140)).astype(np.uint8)
    if floor_poly is not None:
        fm = np.zeros(m.shape, np.uint8); cv2.fillPoly(fm, [np.int32(floor_poly)], 1); m &= fm
    return m
def dist_map(mask, occ=None):
    m = mask.copy()
    dt = cv2.distanceTransform((1 - m).astype(np.uint8), cv2.DIST_L2, 5)
    return dt
def bilinear(img, xy):
    h, w = img.shape; x = np.clip(xy[:, 0], 0, w - 1.001); y = np.clip(xy[:, 1], 0, h - 1.001)
    x0 = x.astype(int); y0 = y.astype(int); fx = x - x0; fy = y - y0
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy) + img[y0 + 1, x0] * (1 - fx) * fy + img[y0 + 1, x0 + 1] * fx * fy)
def refine(H0, dt, pts, valid_fn=None, f_scale=3.0, cap=25.0):
    h, w = dt.shape
    def res(p):
        H = np.append(p, 1).reshape(3, 3); q = proj(H, pts)
        inside = (q[:, 0] > 2) & (q[:, 0] < w - 3) & (q[:, 1] > 2) & (q[:, 1] < h - 3)
        r = np.where(inside, np.minimum(bilinear(dt, q), cap), 0.0)
        return r
    p0 = (H0 / H0[2, 2]).ravel()[:8]
    sol = least_squares(res, p0, loss='soft_l1', f_scale=f_scale, x_scale='jac', max_nfev=400)
    H = np.append(sol.x, 1).reshape(3, 3); return H, sol
