"""Track the OSE court floor through a plate: per frame, a homography H_t (court metres -> image px).
KLT on the parquet texture (people excluded) gives the frame-to-frame motion; every frame is then re-registered on the
painted lines themselves (chamfer to the FIBA model), so the result cannot drift: the map follows the real lines."""
import sys, os, numpy as np, cv2, json
sys.path.insert(0, '/tmp/ose7/scripts'); sys.path.insert(0, '/tmp/ose6/scripts')
import court as C, v6fx as V
def floor_poly(H, h=1920, w=1080):
    """image region below the projected baseline (the parquet in front of the wall), down to the frame bottom."""
    q = C.proj(H, np.array([[-30.0, -0.15], [30.0, -0.15]]))
    (x0, y0), (x1, y1) = q; yl = y0 + (0 - x0) * (y1 - y0) / (x1 - x0); yr = y0 + (w - x0) * (y1 - y0) / (x1 - x0)
    return np.array([[0, yl], [w, yr], [w, h], [0, h]])
def run(frames, masks, ref, Href, out_json, keys=('lane_l', 'lane_r', 'ft', 'ftc', 'ra', 'base')):
    N = len(frames); Hs = [None] * N; Hs[ref] = Href; gray = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in frames]
    S = C.model(); pts = np.concatenate([S[k] for k in keys]); log = {}
    def register(i, Hinit):
        occ = cv2.dilate((masks[i] > 90).astype(np.uint8), np.ones((15, 15), np.uint8))
        fp = floor_poly(Hinit); m = C.line_mask(frames[i], fp); m[occ > 0] = 0
        dt = C.dist_map(m); H, sol = C.refine(Hinit, dt, pts)
        r = sol.fun; return H / H[2, 2], float(np.median(r[r > 0])) if (r > 0).any() else 99
    Hs[ref], e = register(ref, Href); log[ref] = dict(res=e, inl=-1)
    for d in (1, -1):
        i = ref
        while 0 <= i + d < N:
            j = i + d
            occ = cv2.dilate((masks[i] > 70).astype(np.uint8), np.ones((25, 25), np.uint8))
            fm = np.zeros(gray[i].shape, np.uint8); cv2.fillPoly(fm, [np.int32(floor_poly(Hs[i]))], 255); fm[occ > 0] = 0; 
            p0 = cv2.goodFeaturesToTrack(gray[i], 1200, 0.004, 8, mask=fm, blockSize=7)
            p1, st, _ = cv2.calcOpticalFlowPyrLK(gray[i], gray[j], p0, None, winSize=(31, 31), maxLevel=4)
            pb, st2, _ = cv2.calcOpticalFlowPyrLK(gray[j], gray[i], p1, None, winSize=(31, 31), maxLevel=4)
            ok = (st[:, 0] == 1) & (st2[:, 0] == 1) & (np.linalg.norm((p0 - pb)[:, 0], axis=1) < 0.7)
            Hij, inl = cv2.findHomography(p0[ok], p1[ok], cv2.RANSAC, 1.2)          # image i -> image j
            Hinit = Hij @ Hs[i]; Hinit /= Hinit[2, 2]
            Hs[j], e = register(j, Hinit); log[j] = dict(res=e, inl=int(inl.sum()))
            i = j
    json.dump(dict(H=[h.tolist() for h in Hs], log={str(k): v for k, v in log.items()}), open(out_json, 'w'))
    return Hs, log
if __name__ == '__main__':
    plate, ref, Hpath, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    fr = V.load(plate); m = V.person_masks(fr, out.replace('.json', '_masks.npz'))
    Hs, log = run(fr, m, ref, np.load(Hpath), out)
    res = np.array([log[k]['res'] for k in sorted(log)]); print('frames', len(fr), 'median res px', np.median(res).round(2), 'max', res.max().round(2), 'worst', sorted(log, key=lambda k: -log[k]['res'])[:6])
