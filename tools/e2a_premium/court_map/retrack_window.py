"""Re-register the window with the measured arc geometry, then glue locally on the arc + left lane line and smooth in time."""
import sys, json, numpy as np, cv2
sys.path.insert(0, '/tmp/ose7/scripts'); sys.path.insert(0, '/tmp/ose6/scripts')
import court as C, v6fx as V, track_court as T, court_geom as G
GEO = json.load(open('/tmp/ose7/geo/court_geom.json')); C.RA_R, C.RA_C = GEO['ra_r'], GEO['ra_cy']
import local_fix as LF
def run(i0, i1, out):
    fr = V.load('/tmp/ose7/plate/g4382_full30.mp4'); Hs = [np.array(h) for h in json.load(open('/tmp/ose7/track/g4382_full.json'))['H']]
    m = np.load('/tmp/ose7/track/g4382_full_masks.npz')['m']; idx = list(range(i0, i1))
    S = C.model(ra_r=C.RA_R); S['ra'] = C.arc(0, C.RA_C, C.RA_R, -90, 90, 120)
    pts = np.concatenate([S[k] for k in ('lane_l', 'lane_r', 'ft', 'ftc', 'base', 'ra')])
    H1 = {}
    for i in idx:
        dt = G.prep(fr[i], m[i], Hs[i]); H, sol = C.refine(Hs[i], dt, pts); H1[i] = H / H[2, 2]
    mt = {i: V.refine(fr[i], m[i]) for i in idx}
    Hn, raw, sm = LF.fix_track(fr, mt, H1, -40, 40, idx)
    np.save(out, np.array(Hn)); json.dump(dict(i0=i0, i1=i1, raw=raw.tolist(), smooth=sm.tolist()), open(out.replace('.npy', '_glue.json'), 'w'))
    return fr, mt, idx, Hn, H1
if __name__ == '__main__':
    fr, mt, idx, Hn, H1 = run(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
    P, N = LF.samples(-40, 40, margin=45, step=4); Pl, Nl = LF.samples(0, 0, margin=0, step=4, lane=True); Pl, Nl = Pl[1:], Nl[1:]
    for name, HH in (('re-registered', [H1[i] for i in idx]), ('glued', Hn)):
        A = []; L = []
        for j, i in enumerate(idx):
            g = cv2.cvtColor(fr[i], cv2.COLOR_RGB2GRAY).astype(np.float32)
            A += [c for c, _ in LF.normal_offsets(g, mt[i], HH[j], P, N)]; L += [c for c, _ in LF.normal_offsets(g, mt[i], HH[j], Pl, Nl)]
        A = np.array(A); L = np.array(L)
        print(f'{name}: arc |off| median {np.nanmedian(np.abs(A)):.2f} p90 {np.nanpercentile(np.abs(A), 90):.2f} | lane median {np.nanmedian(np.abs(L)):.2f} p90 {np.nanpercentile(np.abs(L), 90):.2f}')
