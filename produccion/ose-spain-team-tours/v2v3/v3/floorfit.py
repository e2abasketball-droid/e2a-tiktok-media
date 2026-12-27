import cv2, numpy as np, sys
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
sys.path.insert(0, '/tmp/ose2/v3'); import v3fx as V
seg, n = 'S4c', 24
fr = V.load(f'/tmp/ose2/pic3/{seg}.mp4'); f = fr[n]
masks = V.person_masks(fr, f'/tmp/ose2/v3/mask_{seg}.npz')
g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)
dark = (g < 80) & (masks[n] < 60)
def band(poly, w=22):
    m = np.zeros(g.shape, np.uint8); cv2.polylines(m, [np.int32(poly)], False, 1, 2 * w); return np.argwhere(dark & (m > 0))[:, ::-1].astype(np.float64)
arc_px = band([(740,990),(820,1040),(860,1110),(868,1170),(850,1240),(800,1310),(720,1365),(600,1400),(480,1410),(360,1400),(240,1380),(130,1350),(90,1310)])
ft_px = band([(120,1272),(830,947)], 16)
side_px = band([(250,773),(820,944)], 16)
print('pixels', len(arc_px), len(ft_px), len(side_px))
def proj(H, P):
    q = np.c_[P, np.ones(len(P))] @ H.T; return q[:, :2] / q[:, 2:3]
th = np.linspace(0, np.pi, 400); ARC = np.c_[1.8 * np.cos(th), 1.8 * np.sin(th)]
FT = np.c_[np.linspace(-2.6, 2.45, 300), np.zeros(300)]; SIDE = np.c_[np.full(300, 2.45), np.linspace(-4, 0, 300)]
sub = lambda a, k: a[::max(1, len(a) // k)]
A, F, S = sub(arc_px, 600), sub(ft_px, 300), sub(side_px, 300)
def res(p):
    H = np.append(p[:8], 1).reshape(3, 3); w = p[8]; r = []
    FTw = np.c_[np.linspace(-w - 0.2, w, 300), np.zeros(300)]; SIDEw = np.c_[np.full(300, w), np.linspace(-4, 0, 300)]
    for P, D, wgt in ((ARC, A, 1.0), (FTw, F, 1.0), (SIDEw, S, 1.0)):
        d, _ = cKDTree(proj(H, P)).query(D); r.append(np.minimum(d, 40) * wgt)
    R = proj(H, np.array([[w, 0.0]]))[0]; r.append((R - [830, 947]) * 3)
    return np.concatenate(r)
best = None
import itertools
for apex, k, sidept in itertools.product([(420,1405),(480,1408),(560,1400)], [2.5, 3.5], [(240,770)]):
    src = np.float32([[2.45, 0], [-1.8, 0], [0, 1.8], [2.45, -k]]); dst = np.float32([[830, 947], [85, 1290], apex, sidept])
    H0 = cv2.getPerspectiveTransform(src, dst); p0 = (H0 / H0[2, 2]).ravel()[:8]
    sol = least_squares(res, np.append(p0, 2.45), x_scale='jac', loss='soft_l1', f_scale=4, max_nfev=3000)
    c = np.median(np.abs(sol.fun)); print('apex', apex, k, 'median resid', round(c, 2), 'mean', round(np.abs(sol.fun).mean(),2))
    if best is None or c < best[0]: best = (c, sol.x)
H = np.append(best[1][:8], 1).reshape(3, 3); print('lane half-width', best[1][8]); np.save('/tmp/ose2/v3/floorH_S4c.npy', H)
vis = f.copy()
for P, c in ((ARC, (255, 0, 255)), (FT, (0, 255, 255)), (np.c_[np.full(300, best[1][8]), np.linspace(-4, 0, 300)], (0, 255, 0))):
    cv2.polylines(vis, [proj(H, P).astype(np.int32)], False, c, 2)
for y in np.arange(0, 1.81, 0.3):
    cv2.polylines(vis, [proj(H, np.c_[np.linspace(-1.8, 1.8, 20), np.full(20, y)]).astype(np.int32)], False, (255, 255, 255), 1)
cv2.imwrite('/tmp/ose2/sheets/floorfit_S4c.jpg', cv2.cvtColor(cv2.resize(vis[650:1650], (540, 500)), cv2.COLOR_RGB2BGR))
