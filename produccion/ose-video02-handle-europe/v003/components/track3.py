"""Planar tracker (KLT + RANSAC homography, people/ball excluded via YOLO mattes).
usage: track3.py sid x0,y0 x1,y1 x2,y2 x3,y3   (region polygon in frame-0 full-res coords: the plane to follow)
writes /tmp/ose8/pic/A/{sid}_H_{tag}.npy : N x 3 x 3, maps frame-0 full-res coords -> frame-n full-res coords."""
import sys, os, subprocess, numpy as np, cv2
sid = sys.argv[1]; tag = sys.argv[2]; poly0 = np.array([[float(v) for v in p.split(',')] for p in sys.argv[3:]], np.float32)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'/tmp/ose8/pic/A/{sid}.mp4', '-vf', 'scale=540:960', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
G = np.frombuffer(raw, np.uint8).reshape(-1, 960, 540)
mp = f'/tmp/ose8/pic/A/{sid}_matte.npz'; M = np.load(mp)['m'] if os.path.exists(mp) else None
S = np.diag([0.5, 0.5, 1]).astype(np.float64); Si = np.linalg.inv(S)
def region(n, Hc):
    p = cv2.perspectiveTransform((poly0 * 0.5)[None], S @ Hc @ Si)[0] if n else poly0 * 0.5
    m = np.zeros((960, 540), np.uint8); cv2.fillPoly(m, [p.astype(np.int32)], 255)
    if M is not None: m[cv2.dilate(M[min(n, len(M) - 1)], np.ones((15, 15))) > 60] = 0
    return m
Hs = [np.eye(3)]; Hc = np.eye(3)
pts = cv2.goodFeaturesToTrack(G[0], 400, 0.01, 7, mask=region(0, Hc))
ref = pts.copy()          # positions of the same features in frame 0 (half res)
for n in range(1, len(G)):
    nxt, st, _ = cv2.calcOpticalFlowPyrLK(G[n - 1], G[n], pts, None, winSize=(21, 21), maxLevel=4)
    back, st2, _ = cv2.calcOpticalFlowPyrLK(G[n], G[n - 1], nxt, None, winSize=(21, 21), maxLevel=4)
    ok = (st[:, 0] == 1) & (st2[:, 0] == 1) & (np.linalg.norm(back - pts, axis=2)[:, 0] < 0.8)
    rm = region(n, Hc); xy = nxt[:, 0].astype(int).clip([0, 0], [539, 959]); ok &= rm[xy[:, 1], xy[:, 0]] > 0
    H, inl = cv2.findHomography(ref[ok], nxt[ok], cv2.RANSAC, 1.5) if ok.sum() >= 12 else (None, None)
    if H is None: H = S @ Hc @ Si; print('lost', n)
    Hc = Si @ H @ S; Hs.append(Hc.copy())
    pts, ref = nxt[ok], ref[ok]
    if len(pts) < 150:   # replenish: new features, their frame-0 position via inverse H
        new = cv2.goodFeaturesToTrack(G[n], 400, 0.01, 7, mask=rm)
        if new is not None:
            pts = np.concatenate([pts, new]); ref = np.concatenate([ref, cv2.perspectiveTransform(new, np.linalg.inv(H))])
Hs = np.array(Hs)
# light temporal smoothing of the corner trajectories (removes sub-pixel jitter, keeps real motion)
c = np.array([[0, 0], [1080, 0], [1080, 1920], [0, 1920]], np.float32)
C = np.array([cv2.perspectiveTransform(c[None], h)[0] for h in Hs]); k = np.array([1, 2, 3, 2, 1], float); k /= k.sum()
Cs = C.copy()
for i in range(len(C)):
    w = [(j, k[j - i + 2]) for j in range(i - 2, i + 3) if 0 <= j < len(C)]; ws = sum(x for _, x in w)
    Cs[i] = sum(C[j] * x for j, x in w) / ws
Hs = np.array([cv2.getPerspectiveTransform(c, cs) for cs in Cs])
np.save(f'/tmp/ose8/pic/A/{sid}_H_{tag}.npy', Hs)
print(sid, tag, len(Hs), 'corner drift px:', np.abs(C[-1] - C[0]).max().round(1), 'jitter removed:', np.abs(C - Cs).max().round(2))
