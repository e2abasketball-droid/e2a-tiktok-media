"""Test C (SPAIN TEAM TOURS 'perspective on court'): cut from Marcos to the wide OSE court (G4384, real 0.5x slow motion) on
"Spain" and paint SPAIN / TEAM TOURS on the parquet. Floor plane from the court's own lines: two vanishing points (court lines
parallel to the near line and to the depth lines) + focal length from their orthogonality -> metric homography; players walk over
the paint (person mattes). Output: picture of reel frames 479-520 and a full test clip (reel 12.9-18.6 s) with the V005 mix."""
import sys, json, subprocess, numpy as np, cv2
sys.path.insert(0, '/tmp/ose2/v3'); sys.path.insert(0, '/tmp/ose4/scripts')
import v3fx as V, build4
A, B = 479, 520; N = B - A; OUT = '/tmp/ose4/tests/C'
WORDS = json.load(open('/tmp/ose4/analysis/words_edit.json')); BY = {}
for w in WORDS: BY.setdefault(w['take'], []).append(w)
T = lambda tk, i: BY[tk][i]['s']
ORANGE = (243, 130, 15); WHITE = (246, 246, 244)

def line(p, q):
    return np.cross([*p, 1.0], [*q, 1.0])
def meet(l1, l2):
    x = np.cross(l1, l2); return x[:2] / x[2]
# court lines measured on frame 20 of the graded 1080x1920 shot (G4384 src 9.0 s)
L_near = line((97, 1570), (1080, 1330)); L_far = line((0, 1067), (1080, 940))
L_left = line((0, 1247), (97, 1570)); L_right = line((697, 1022), (1080, 1225))
vh = meet(L_near, L_far); vd = meet(L_left, L_right); c = np.array([540.0, 960.0])
f = float(np.sqrt(-np.dot(vh - c, vd - c)))
K = np.array([[f, 0, c[0]], [0, f, c[1]], [0, 0, 1]]); Ki = np.linalg.inv(K)
d1 = Ki @ [*vh, 1]; d1 /= np.linalg.norm(d1); d2 = Ki @ [*vd, 1]; d2 /= np.linalg.norm(d2)
if d1[2] < 0: d1 = -d1
if d2[2] < 0: d2 = -d2
print('vh', vh.round(1), 'vd', vd.round(1), 'f', round(f), 'orth', round(float(d1 @ d2), 4))

def plane_quad(origin_px, wd, hd, depth=10.0):
    O = Ki @ [*origin_px, 1]; O = O / O[2] * depth
    H = K @ np.column_stack([d1, d2, O])
    pts = [(0, hd), (wd, hd), (wd, 0), (0, 0)]  # TL TR BR BL of the text layer (top = away from camera)
    q = [(H @ [x, y, 1]) for x, y in pts]; return [[p[0] / p[2], p[1] / p[2]] for p in q]

if __name__ == '__main__':
    tmp = f'{OUT}/shot.mp4'
    subprocess.run(build4.shot_cmd('tC', 0, N, 'G4384', 9.0, 0.5, 1.0, None, tmp), check=True)
    fr = V.load(tmp); times = [(A + i) / 30 for i in range(N)]; m = V.person_masks(fr, f'{OUT}/masks.npz')
    lines = [dict(text='SPAIN', size=300, weight=800, color=ORANGE, times=[T('A03', 8)], lh=0.9),
             dict(text='TEAM TOURS', size=120, weight=800, color=WHITE, times=[T('A03', 9), T('A03', 10)], lh=0.95)]
    layer, boxes = V.render_lines(lines); asp = layer.shape[0] / layer.shape[1]
    wd = float(sys.argv[1]) if len(sys.argv) > 1 else 6.0
    origin = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (170.0, 1500.0)
    quad = plane_quad(origin, wd, wd * asp); print('quad', np.round(quad).tolist())
    json.dump(quad, open(f'{OUT}/quad.json', 'w'))
    Hs, st = V.track(fr, 20, [(0, 900), (1080, 900), (1080, 1920), (0, 1920)], m); print('floor track min/med', min(st), int(np.median(st)))
    cfg = dict(anim='rise', anim_dur=0.18, fade_out=[17.2, 17.333], floor=True, texture=0.6, soft=0.7, opacity=0.92)
    out, _ = V.composite(fr, m, Hs, layer, boxes, quad, times, cfg)
    V.save(out, f'{OUT}/fx_testC.mp4')
    idx = [0, 4, 10, 18, 26, 34, 40]
    cv2.imwrite(f'{OUT}/testC_strip.jpg', cv2.cvtColor(np.hstack([cv2.resize(out[i], (270, 480)) for i in idx]), cv2.COLOR_RGB2BGR))
