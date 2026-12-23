"""E2A athletes "A4": numeric check of the clothes in real animation (skin that comes through the kit), Blender venv.

  /opt/venv-bpy/bin/python tools/gev2/athletes/qa_a4.py [profiles] [frames per player]
For every sampled frame: body vertices that are under the jersey / shorts in the rest pose, signed distance to the posed cloth.
poke = share of those vertices more than 2 mm outside; max = the worst one (mm). Also checks weights, NaN and winding of the files."""
import glob
import sys

import view
from a4lib import *  # noqa


def cloth(prims):
    P, N = [], []
    for pr, p, n in prims:
        if pr['name'] in ('E2A_Jersey', 'E2A_Shorts'):
            P.append(p); N.append(n)
            c = p[pr['tris']].mean(1); m = n[pr['tris']].mean(1); P.append(c); N.append(m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9))
    return np.concatenate(P), np.concatenate(N)


def main():
    profs = sys.argv[1].split(',') if len(sys.argv) > 1 else list(PROFILES)
    nf = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    anims = ['spain-a-roll-ss', 'hammer-a-skip-ss', 'zo-main', 'e2al9-iso', 'lab-lm-right-v4']
    res = {}
    for prof in profs:
        fn = os.path.join(OUTDIR, f'a4_{prof}.glb'); rig = os.path.join(OUTDIR, f'a4-{prof}.rig.json'); sc = PROFILES[prof]['height_m'] / 2.1
        G = read_glb(fn)
        for pr in G['prims']:
            assert np.isfinite(pr['pos']).all() and np.isfinite(pr['nor']).all() and np.abs(pr['weights'].sum(1) - 1).max() < 1e-6, pr['name']
        base = [(pr, P, N) for pr, P, N in view.posed(dict(glb=fn, rig=rig, sc=sc, ground=False))]
        body = [i for i, (pr, *_r) in enumerate(base) if pr['name'] == 'E2A_Body'][0]
        Q, NQ = cloth(base); d, i = cKDTree(Q).query(base[body][1]); s0 = ((base[body][1] - Q[i]) * NQ[i]).sum(1)
        cov = (s0 < -0.002) & (d < 0.05) & (np.abs(s0) > 0.6 * d)
        rows = []
        for a in anims:
            an = json.load(open(f'/tmp/gev2/anim/{a}.v33.anim.json')); ids = list(an['players']) if isinstance(an.get('players'), dict) else [p.get('id') or p.get('pid') for p in an['players']]
            n = an['n']
            for k, pid in enumerate(ids[:10:3]):
                for f in np.linspace(n * 0.1, n * 0.92, nf).astype(int) + 7 * k:
                    try:
                        X = view.posed(dict(glb=fn, rig=rig, sc=sc, anim=f'/tmp/gev2/anim/{a}.v33.anim.json', pid=pid, frame=int(f), ground=False))
                    except Exception as e:
                        rows.append((a, pid, int(f), None, str(e)[:60])); continue
                    Q, NQ = cloth(X); B = X[body][1][cov]
                    d, i = cKDTree(Q).query(B, k=4); w = 1 / np.maximum(d, 1e-4); w /= w.sum(1, keepdims=True)
                    s = (((B[:, None] - Q[i]) * NQ[i]).sum(2) * w).sum(1); s = np.where(d[:, 0] < 0.05, s, 0)
                    rows.append((a, pid, int(f), float((s > 0.002).mean()), float(s.max() * 1000)))
        ok = [r for r in rows if r[3] is not None]
        p = np.array([r[3] for r in ok]) * 100; mx = np.array([r[4] for r in ok])
        worst = sorted(ok, key=lambda r: -r[3])[:3]
        res[prof] = dict(frames=len(ok), covered=int(cov.sum()), poke_pct_median=round(float(np.median(p)), 2), poke_pct_p95=round(float(np.percentile(p, 95)), 2), max_mm_median=round(float(np.median(mx)), 1), worst=[(w[0], w[1], w[2], round(w[3] * 100, 1), round(w[4], 1)) for w in worst])
        print(prof, json.dumps(res[prof]), 'errors', len(rows) - len(ok), flush=True)
    json.dump(res, open(os.path.join(WORK, 'qa.json'), 'w'), indent=1)


main()
