"""E2A 'The court becomes the destination' renderer.

Draws court-plane polylines (metres) into a tracked plate as if painted on the parquet:
  * per output pixel, the court coordinate comes from the inverse of the frame's floor homography H_t;
  * the distance (metres, on the floor) to the visible part of each polyline is taken from a KD-tree of densely sampled points;
  * coverage = signed-distance anti-aliasing in screen space (exact physical width at every depth), optionally softened to match
    the edge profile of the real painted lines;
  * people and the ball occlude the paint (refined person matte);
  * the paint colour is sampled from the real court lines; the parquet's fine texture and grain are kept on top.
Nothing is generated: the plate pixels outside the paint are untouched."""
import numpy as np, cv2
from scipy.spatial import cKDTree

def densify(P, step=0.002):
    P = np.asarray(P, float); seg = np.linalg.norm(np.diff(P, axis=0), axis=1); s = np.r_[0, np.cumsum(seg)]
    n = max(2, int(np.ceil(s[-1] / step)) + 1); t = np.linspace(0, s[-1], n)
    return np.column_stack([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])]), t

def inv_grid(H, x0, y0, x1, y1):
    """court coordinates of every pixel centre in the ROI [x0,x1) x [y0,y1) for homography H (court -> image)."""
    Hi = np.linalg.inv(H); u, v = np.meshgrid(np.arange(x0, x1) + 0.0, np.arange(y0, y1) + 0.0)
    q = np.stack([u, v, np.ones_like(u)], -1) @ Hi.T
    return q[..., :2] / q[..., 2:3]

def coverage(d, half_w, soft=0.0):
    """SDF anti-aliasing: d = floor distance (m) to the stroke centre line; screen-space gradient gives metres per pixel."""
    gy, gx = np.gradient(d); g = np.maximum(np.hypot(gx, gy), 1e-5)
    a = np.clip(0.5 + (half_w - d) / g, 0, 1).astype(np.float32)
    if soft > 0: a = cv2.GaussianBlur(a, (0, 0), soft)
    return a

def bezier(p0, p1, p2, p3, n=400):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3

def ease_io(x): x = np.clip(x, 0, 1); return np.where(x < 0.5, 4 * x ** 3, 1 - (-2 * x + 2) ** 3 / 2)
def ease_sine(x): x = np.clip(x, 0, 1); return 0.5 - 0.5 * np.cos(np.pi * x)
def ease_out(x): x = np.clip(x, 0, 1); return 1 - (1 - x) ** 3
def ease_out_q(x): x = np.clip(x, 0, 1); return 1 - (1 - x) ** 2

class CourtMap:
    """outline: court-metre polyline from attachment P1 to attachment P2 (both on the restricted arc).
    split: index along the outline where the two growing strokes meet (e.g. Strait of Gibraltar)."""
    def __init__(self, outline, split, bcn, route_ctrl, line_w=0.05, route_w=0.055, dot_r=0.08):
        self.pts, self.s = densify(outline); full_len = self.s[-1]
        sp = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.asarray(outline), axis=0), axis=1))][split]
        self.s_split = sp; self.L1 = sp; self.L2 = full_len - sp; self.len = full_len
        self.bcn = np.asarray(bcn, float); self.line_w = line_w; self.route_w = route_w; self.dot_r = dot_r
        rc = np.asarray(route_ctrl, float)        # 4 Bezier control points, or an already sampled court-plane polyline
        self.route, self.rs = densify(bezier(*rc) if len(rc) == 4 else rc)
        self.tree_all = cKDTree(self.pts)

    def stroke_dist(self, XY, p_grow):
        """distance to the part of the outline grown so far: from P1 forward and from P2 backward, both reaching the split at p=1."""
        if p_grow >= 1: dd, _ = self.tree_all.query(XY.reshape(-1, 2), distance_upper_bound=0.5); return np.minimum(dd, 0.5).reshape(XY.shape[:2])
        a = p_grow * self.L1; b = self.len - p_grow * self.L2
        keep = (self.s <= a) | (self.s >= b)
        if keep.sum() < 2: return np.full(XY.shape[:2], 0.5)
        dd, _ = cKDTree(self.pts[keep]).query(XY.reshape(-1, 2), distance_upper_bound=0.5); return np.minimum(dd, 0.5).reshape(XY.shape[:2])

    def route_dist(self, XY, p_route, tail=0.0):
        a = p_route * self.rs[-1]; b = tail * self.rs[-1]; keep = (self.rs <= a) & (self.rs >= b)
        if keep.sum() < 2: return np.full(XY.shape[:2], 0.5)
        dd, _ = cKDTree(self.route[keep]).query(XY.reshape(-1, 2), distance_upper_bound=0.5); return np.minimum(dd, 0.5).reshape(XY.shape[:2])

def motion_kernel(v, k=0.2):
    L = k * float(np.hypot(*v))
    if L < 1.0: return None
    n = int(np.ceil(L)) * 2 + 1; ker = np.zeros((n, n), np.float32); c = n // 2; d = np.asarray(v, float) / np.hypot(*v)
    for s in np.linspace(-L / 2, L / 2, 4 * n):
        ker[int(round(c + s * d[1])), int(round(c + s * d[0]))] += 1
    return ker / ker.sum()

def paint(frame, H, cm, roi, state, matte, line_rgb, orange, soft=0.0, grain=0.35, wood_ref=None, motion=None):
    """state: dict(grow, route, tail, dot, pulse_r, pulse_a). Returns the composited frame (uint8) and the coverage maps."""
    x0, y0, x1, y1 = roi; XY = inv_grid(H, x0, y0, x1, y1)
    out = frame.copy(); sub = frame[y0:y1, x0:x1].astype(np.float32)
    occ = 1 - matte[y0:y1, x0:x1]
    a_line = np.zeros(XY.shape[:2], np.float32); a_or = np.zeros_like(a_line)
    if state.get('grow', 0) > 0:
        a_line = coverage(cm.stroke_dist(XY, state['grow']), cm.line_w / 2, soft)
    if state.get('route', 0) > 0:
        a_or = np.maximum(a_or, coverage(cm.route_dist(XY, state['route'], state.get('tail', 0)), cm.route_w / 2, soft))
    db = np.hypot(XY[..., 0] - cm.bcn[0], XY[..., 1] - cm.bcn[1])
    if state.get('dot', 0) > 0:
        a_or = np.maximum(a_or, state['dot'] * coverage(db, cm.dot_r * state.get('dot_s', 1.0), soft))
    if state.get('pulse_a', 0) > 0:
        ring = np.abs(db - state['pulse_r'])
        a_or = np.maximum(a_or, state['pulse_a'] * coverage(ring, 0.009, soft))
    ker = motion_kernel(motion) if motion is not None else None
    if ker is not None:                       # the real lines are slightly smeared during fast pans: match it
        a_line = cv2.filter2D(a_line, -1, ker); a_or = cv2.filter2D(a_or, -1, ker)
    a_line *= occ; a_or *= occ
    # parquet detail kept on the paint: high-pass of the plate luminance (grain + board texture), scaled down like on the real lines
    lum = sub.mean(-1); hp = lum - cv2.GaussianBlur(lum, (0, 0), 2.0)
    base = cv2.GaussianBlur(lum, (0, 0), 9.0)
    shade = np.clip(base / (wood_ref if wood_ref else np.median(base)), 0.55, 1.12)[..., None]
    line_col = np.asarray(line_rgb, np.float32)[None, None, :] * shade + grain * 0.06 * hp[..., None]
    or_col = np.asarray(orange, np.float32)[None, None, :] * shade + grain * hp[..., None]
    res = sub * (1 - a_line[..., None]) + line_col * a_line[..., None]
    res = res * (1 - a_or[..., None]) + or_col * a_or[..., None]
    out[y0:y1, x0:x1] = np.clip(res + 0.5, 0, 255).astype(np.uint8)
    return out, a_line, a_or

def _guided(I, p, r, eps):
    mean = lambda x: cv2.boxFilter(x, -1, (2 * r + 1, 2 * r + 1))
    mI, mp_ = mean(I), mean(p); a = (mean(I * p) - mI * mp_) / (mean(I * I) - mI * mI + eps); b = mp_ - a * mI
    return mean(a) * I + mean(b)

def tight_matte(frame, m8, roi=None, r=4, eps=4e-4, lo=0.22, hi=0.62):
    """person/ball matte for floor paint: segmentation confidence refined with a full-resolution guided filter (edges follow the
    image), then remapped so the soft halo the segmenter leaves on the parquet around feet does not hide the paint."""
    p = np.clip((m8.astype(np.float32) / 255 - 0.3) / 0.35, 0, 1)
    g = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    q = np.zeros_like(p)
    if roi is None: roi = (0, 0, frame.shape[1], frame.shape[0])
    x0, y0, x1, y1 = roi
    q[y0:y1, x0:x1] = _guided(g[y0:y1, x0:x1], p[y0:y1, x0:x1], r, eps)
    return np.clip((q - lo) / (hi - lo), 0, 1)
