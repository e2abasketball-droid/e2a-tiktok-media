"""Privacy pass for the whiteboard shot (s6b): the JUGADORS column lists minors' first names. Track the wall/board plane
(KLT + RANSAC homography, people excluded), blur the names strip in plane space, keep the players in front sharp."""
import sys, numpy as np, cv2
sys.path.insert(0, '/tmp/ose2/v3'); import v3fx as F
SRC = '/tmp/ose6/pic/s6b.mp4'; OUT = '/tmp/ose6/pic/board_s6b.mp4'; REF = 21
NAMES = [(575, 760), (1050, 748), (1050, 1322), (575, 1345)]      # ref-frame polygon: names + tallies column, inside the board
frames = F.load(SRC); N = len(frames)
masks = F.person_masks(frames, '/tmp/ose6/fx/s6b/mask.npz')
Hs, st = F.track(frames, REF, [(0, 0), (1080, 0), (1080, 1450), (0, 1450)], masks)
print('inliers min/median', min(st), int(np.median(st)))
poly = np.array(NAMES, np.float32).reshape(-1, 1, 2)
out = []
for i, f in enumerate(frames):
    q = cv2.perspectiveTransform(poly, np.linalg.inv(Hs[i])).astype(np.float32)
    m = np.zeros((F.H // 4, F.W // 4), np.uint8); cv2.fillPoly(m, [np.round(q / 4).astype(np.int32)], 255)
    m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 3)
    m = cv2.resize(m, (F.W, F.H))
    person = F.refine(f, masks[i]).astype(np.float32)
    # normalized (person-excluded) blur: the players' dark hair/clothes do not bleed into the frosted board
    w = cv2.resize(1 - person, (F.W // 4, F.H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.resize(f, (F.W // 4, F.H // 4), interpolation=cv2.INTER_AREA).astype(np.float32)
    num = cv2.GaussianBlur(small * w[..., None], (0, 0), 6.0); den = cv2.GaussianBlur(w, (0, 0), 6.0)[..., None]
    bl = cv2.resize(num / np.maximum(den, 1e-3), (F.W, F.H), interpolation=cv2.INTER_CUBIC)
    a = (m * (1 - person))[..., None]
    out.append((f * (1 - a) + bl * a).astype(np.uint8))
F.save(out, OUT)
for k in (0, REF, N - 1): cv2.imwrite(f'/tmp/ose6/fx/s6b/chk_{k}.png', cv2.cvtColor(out[k], cv2.COLOR_RGB2BGR))
print('done', N)
