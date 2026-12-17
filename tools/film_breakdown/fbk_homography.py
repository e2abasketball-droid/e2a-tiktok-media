#!/usr/bin/env python3
"""E2A Hybrid Film Breakdown - CourtPerspectiveMapper: court <-> broadcast-image homography.
1) calibrate(img_pts, court_pts)   initial H from >= 4 hand-read court landmarks (lane corners, FT line ends, ...)
2) refine(H, frame)                chamfer fit of the projected court lines to the frame's line edges (black-hat + top-hat,
                                   distance transform), parametrised by 4 image points (well conditioned; Powell on the 8 raw
                                   entries diverged in tests)
3) track(frames, anchor, H)        per-frame H: ORB floor features between consecutive frames (RANSAC homography) composed with
                                   the previous H, then refine() (both directions from the anchor frame)
4) to_court(H, uv) / to_image(H, XY)
Limits (honest): a planar floor homography only (bodies are not on the plane: use foot points); broadcast scorebug / bottom rows
are masked (mask_bottom); a camera cut breaks the chain (track each camera shot separately).
  python3 tools/film_breakdown/fbk_homography.py track CLIP.mp4 ANCHOR_H.json ANCHOR_FRAME F0 F1 OUT.json [--rules nba] [--mask-bottom 840]
"""
import argparse, json, sys, os
import numpy as np, cv2
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fbk_court as C  # noqa: E402


def samples(rules='nba', step=0.25):
    P = []
    for L in C.lines(rules):
        L = np.float32(L)
        for a, b in zip(L, L[1:]):
            n = max(2, int(np.hypot(*(b - a)) / step))
            for s in np.linspace(0, 1, n, endpoint=False):
                P.append(a + (b - a) * s)
    return np.float32(P)


def edge_dt(frame, mask_bottom=840):
    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    bh = cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, k)
    th = cv2.morphologyEx(g, cv2.MORPH_TOPHAT, k)
    e = ((bh > 28) | (th > 40)).astype(np.uint8)
    e[mask_bottom:, :] = 0
    return cv2.distanceTransform(1 - e, cv2.DIST_L2, 3)


def calibrate(img_pts, court_pts):
    H, _ = cv2.findHomography(np.float32(court_pts), np.float32(img_pts))
    return H / H[2, 2]


def refine(H0, frame, rules='nba', trunc=10.0, step=12.0, mask_bottom=840, anchors=None):
    """returns (H, cost_after, cost_before)"""
    dt = edge_dt(frame, mask_bottom)
    h, w = dt.shape
    P = samples(rules)
    G = C.g(rules)
    crt = np.float32(anchors or [(G['LANE_W'] / 2, G['FT_Y']), (-G['LANE_W'] / 2, G['FT_Y']), (-G['LANE_W'] / 2, 0), (G['LANE_W'] / 2, 0)])
    img0 = cv2.perspectiveTransform(crt.reshape(-1, 1, 2), H0).reshape(-1, 2)

    def H_of(v):
        return cv2.getPerspectiveTransform(crt, np.float32(v).reshape(4, 2))

    def cost(v):
        try:
            H = H_of(v)
        except Exception:
            return 1e6
        q = cv2.perspectiveTransform(P.reshape(-1, 1, 2), H).reshape(-1, 2)
        ok = (q[:, 0] >= 0) & (q[:, 0] < w - 1) & (q[:, 1] >= 0) & (q[:, 1] < h - 1)
        if ok.sum() < 80:
            return 1e6
        d = dt[q[ok, 1].astype(int), q[ok, 0].astype(int)]
        return float(np.mean(np.minimum(d, trunc) ** 2))

    v0 = img0.flatten()
    sim = np.array([v0] + [v0 + np.eye(8)[i] * step for i in range(8)])
    r = minimize(cost, v0, method='Nelder-Mead', options={'initial_simplex': sim, 'maxiter': 8000, 'xatol': 0.05, 'fatol': 1e-4})
    H = H_of(r.x)
    return H / H[2, 2], r.fun, cost(v0)


def floor_mask(H, shape, rules='nba', mask_bottom=840):
    G = C.g(rules)
    h, w = shape[:2]
    poly = np.float32([(-G['SIDE_X'], 0), (G['SIDE_X'], 0), (G['SIDE_X'], G['HALF_Y'] * 2), (-G['SIDE_X'], G['HALF_Y'] * 2)])
    q = cv2.perspectiveTransform(poly.reshape(-1, 1, 2), H).reshape(-1, 2)
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [q.astype(np.int32)], 255)
    m[mask_bottom:, :] = 0
    return m


_orb = None


def motion(fa, fb, mask):
    global _orb
    _orb = _orb or cv2.ORB_create(3000)
    ga, gb = cv2.cvtColor(fa, cv2.COLOR_BGR2GRAY), cv2.cvtColor(fb, cv2.COLOR_BGR2GRAY)
    ka, da = _orb.detectAndCompute(ga, mask)
    kb, db = _orb.detectAndCompute(gb, mask)
    if da is None or db is None:
        return None
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(da, db)
    if len(m) < 20:
        return None
    A = np.float32([ka[x.queryIdx].pt for x in m])
    B = np.float32([kb[x.trainIdx].pt for x in m])
    M, _ = cv2.findHomography(A, B, cv2.RANSAC, 3.0)
    return M


def read_frames(path, f1=None):
    cap = cv2.VideoCapture(path)
    F = []
    while True:
        ok, f = cap.read()
        if not ok or (f1 is not None and len(F) > f1):
            break
        F.append(f)
    return F


def track(frames, anchor, H_anchor, f0, f1, rules='nba', mask_bottom=840, refine_each=True, log=None):
    out = {anchor: np.array(H_anchor, float)}
    for direction in (-1, 1):
        f = anchor
        while f0 <= f + direction <= f1:
            g_ = f + direction
            H = out[f]
            M = motion(frames[f], frames[g_], floor_mask(H, frames[f].shape, rules, mask_bottom))
            Hg = M @ H if M is not None else H.copy()
            if refine_each:
                Hr, c, c0 = refine(Hg, frames[g_], rules, step=4.0, mask_bottom=mask_bottom)
                if c <= c0:
                    Hg = Hr
            out[g_] = Hg / Hg[2, 2]
            f = g_
            if log:
                log(g_)
    return {int(k): v.tolist() for k, v in sorted(out.items())}


def to_image(H, XY):
    q = cv2.perspectiveTransform(np.float32(XY).reshape(-1, 1, 2), np.asarray(H, float)).reshape(-1, 2)
    return q


def to_court(H, uv):
    return to_image(np.linalg.inv(np.asarray(H, float)), uv)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    t = sp.add_parser('track')
    for a in ('clip', 'anchor_h', 'anchor', 'f0', 'f1', 'out'):
        t.add_argument(a)
    t.add_argument('--rules', default='nba')
    t.add_argument('--mask-bottom', type=int, default=840)
    a = ap.parse_args()
    if a.cmd == 'track':
        F = read_frames(a.clip, int(a.f1))
        Ha = json.load(open(a.anchor_h))
        Ha = Ha.get('H', Ha) if isinstance(Ha, dict) else Ha
        res = track(F, int(a.anchor), Ha, int(a.f0), int(a.f1), a.rules, a.mask_bottom, log=lambda g: print(g, end=' ', flush=True))
        json.dump(res, open(a.out, 'w'))
        print('\nwrote', a.out, len(res), 'frames')
