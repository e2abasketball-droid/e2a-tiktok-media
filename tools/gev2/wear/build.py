"""E2A Graphics Engine V2 / wear: basketball athletes that wear REAL garments (a T-shirt with sleeves, shorts) instead of the built-in jersey.

    /opt/venv-bpy/bin/python tools/gev2/wear/build.py OUT [base escolta alero ala-pivot pivot]

Same A4 body, skeleton, faces and hands (ball grip) as tools/gev2/athletes, but the whole trunk stays under the clothes, as in the padel studio, whose
pattern cutter (tools/padel/athlete/garment.py) and cloth solver are used here. Writes OUT/athletes/a4_<profile>.glb + rig (put them in the bundle with
GEV2_ATHLETES=OUT/athletes: they replace the jersey bodies there and only there), OUT/body_*.npz, garment_*.npz and OUT/wear/wear_<profile>.json + .bin.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'padel', 'athlete'))
import build_players as BP  # noqa: E402
from build_players import *  # noqa: E402,F403
import a4hands as AH  # noqa: E402
import garment as GA  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

NAMES_C = ('knee.L', 'elbow.L', 'knee.R', 'elbow.R', 'hip.L', 'hip.R', 'trunk', 'shoulder.L', 'shoulder.R')
# a relaxed cotton T-shirt: sleeve to just above the elbow, hem over the waistband, air round belly and arms
TEE = dict(sleeve=0.70, hem=0.110, ease=(0.006, 0.056, 0.006, 0.030), loose_sides=True)

# a jersey shows shoulders and back, a T-shirt over them looks padded: leaner upper bodies on the same skeleton heights
for k, v in {'torso/torso-vshape-incr': 0.4, 'armslegs/l-upperarm-shoulder-muscle-incr': 0.3, 'armslegs/r-upperarm-shoulder-muscle-incr': 0.3}.items():
    L4.COMMON[k] *= v
for q in L4.PROFILES.values():
    for k in q['local']:
        if any(w in k for w in ('torso-scale-horiz', 'dorsi', 'pectoral', 'upperarm-muscle')):
            q['local'][k] *= 0.4
SHORTS = dict(leg_end=0.13, ease=0.040, safe=True)                     # basketball: loose, down to the knee


def body(name, out):
    b = L4.Body(name)
    face = AP.DEFAULT[name]['face']
    dF = {f: b.face_delta(f) for f in FACES}
    V_all = (b.V + dF[face]).copy()
    V_all[:NBODY], hands = AH.hand_shapes(b, V_all[:NBODY], name, finger_frames(b.J), log)
    V = V_all[:NBODY]
    t = BP.topology(b)
    W = BA.smooth_weights(b, t)
    for s in 'LR':
        for f in ('fingers1.', 'fingers2.', 'thumb.'):
            W[:, BI['hand.' + s]] += W[:, BI[f + s]]
            W[:, BI[f + s]] = 0
    poses = BA.key_poses(b)
    corr, _ = BA.body_correctives(b, V, W, t.Ab, poses)
    faces = {f'face.{f}': (dF[f] - dF[face])[:NBODY] for f in FACES if f != face}
    Nb = vnormals(V, t.Fb)
    p = Part('E2A_Body', 'E2A_skin', t.S @ V, t.T, t.UV, t.S @ W, weld=t.weld)
    N0 = t.S @ Nb
    p.N = N0 / np.linalg.norm(N0, axis=1, keepdims=True)
    p.morphN = {}
    for nm, d in {**corr, **faces, **hands}.items():
        p.morph[nm] = t.S @ d
        if np.abs(d).max() > 1e-5:
            n1 = t.S @ vnormals(V + d, t.Fb)
            n1 /= np.linalg.norm(n1, axis=1, keepdims=True)
            p.morphN[nm] = np.where(np.abs(p.morph[nm]).max(1, keepdims=True) > 5e-5, n1 - p.N, 0)
    parts = [p] + AP.socks(b, t, V, Nb, W, corr, '0') + AP.shoes(b, V, '0') + AP.eyes(b, V_all, {f'face.{f}': dF[f] - dF[face] for f in FACES if f != face}, '0')
    parts += [AP.under_band(q, b, BP._ref(), V, faces) for q in AP.hair(AP.DEFAULT[name]['hair'], b, BP._ref(), t, V, Nb, faces, '0')]
    for q in parts:
        q.color = AP.lid_shade(q.V[:, 2]) if q.name == 'E2A_Eyes' else np.ones(len(q.V))
    BP.ao(parts, b)
    A = os.path.join(out, 'athletes')
    os.makedirs(A, exist_ok=True)
    rig = rig_json(b, name, [dict(name=n, **poses[n]['meta']) for n in NAMES_C], AP.DEFAULT[name])
    json.dump(rig, open(os.path.join(A, f'a4-{name}.rig.json'), 'w'), separators=(',', ':'))
    sz = write_glb(os.path.join(A, f'a4_{name}.glb'), parts, b.rest, *AP.gltf_materials(name), extras={'profile': name, 'licence': 'CC0-1.0 (MakeHuman base) + E2A own work'})
    np.savez_compressed(os.path.join(out, f'body_{name}.npz'), V=V, F=b.F, W=W, N=Nb, reg=b.reg[:NBODY], corr=np.array([corr[n] for n in poses]), corr_names=np.array(list(poses)), **{'J_' + k: np.asarray(v) for k, v in b.J.items()})
    log(name, '%.2f MB' % (sz / 1e6), {q.name: len(q.T) for q in parts})
    return p, rig


def wear(name, out, p, rig):
    GA.PUB = out
    g = {'shirt': GA.shirt(name, **TEE), 'shorts': GA.shorts(name, **SHORTS)}
    W = g['shirt']['W']                                       # below the waist a T-shirt hangs from the pelvis, it does not follow each buttock
    for s in 'LR':
        W[:, BI['hips']] += 0.9 * W[:, BI['thigh.' + s]]
        W[:, BI['thigh.' + s]] *= 0.1
    np.savez_compressed(os.path.join(out, f'garment_{name}.npz'), **{f'{k}_{a}': v for k, q in g.items() for a, v in q.items()})
    buf, js = bytearray(), {'bones': [q['name'] for q in rig['bones']], 'parts': {}}

    def put(a, t):
        a = np.ascontiguousarray(a).astype(t)
        buf.extend(b'\0' * (-len(buf) % 4))
        o = len(buf)
        buf.extend(a.tobytes())
        return [o, int(a.size)]

    cover = np.full(len(p.V), -1.0)
    bare = p.W[:, [BI[q + '.' + s] for q in ('forearm', 'hand', 'foot', 'toe') for s in 'LR'] + [BI['head']]].sum(1) > 0.5
    for k, cols in (('shirt', (0, 1, 2)), ('shorts', (0, 1))):
        q = g[k]
        ix = np.argsort(-q['W'], 1)[:, :4]
        w = np.take_along_axis(q['W'], ix, 1)
        v = q['V']
        js['parts'][k] = {'n': len(v), 'pos': put(np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1), '<f4'), 'tri': put(q['T'], '<u4'), 'joint': put(ix, '<u2'), 'weight': put(w / w.sum(1, keepdims=True), '<f4'), 'edge': put(q['d'], '<f4')}
        d, i = cKDTree(v).query(p.V, k=4)
        u = 1 / np.maximum(d, 1e-4)                         # skin ends sooner under the collar: raised arms push the shoulders through it
        cover = np.maximum(cover, np.where((d[:, 0] < 0.15) & ~bare, ((q['d'][:, cols] * np.array([1.8, 1, 1])[list(cols)]).min(1)[i] * u).sum(1) / u.sum(1), -1))
    js['chest'], js['shirtHem'] = g['shirt']['chest'], float(g['shirt']['V'][g['shirt']['d'][:, 2] < 0.004, 2].max())
    js['body'] = {'n': len(p.V), 'cover': put(cover, '<f4')}
    os.makedirs(os.path.join(out, 'wear'), exist_ok=True)
    open(os.path.join(out, 'wear', f'wear_{name}.bin'), 'wb').write(bytes(buf))
    json.dump(js, open(os.path.join(out, 'wear', f'wear_{name}.json'), 'w'))
    s = g['shirt']['V']
    log(name, 'shirt', len(s), 'shorts', len(g['shorts']['V']), 'covered skin', int((cover > 0.025).sum()), 'of', len(p.V), 'chest', np.round(js['chest'], 3).tolist(), 'hem %.3f' % js['shirtHem'], 'half width %.3f' % np.abs(s[np.abs(s[:, 2] - 1.35) < 0.02, 0]).max())


if __name__ == '__main__':
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    out = os.path.abspath(sys.argv[1])
    for n in sys.argv[2:] or ['base', 'escolta', 'alero', 'ala-pivot', 'pivot']:
        wear(n, out, *body(n, out))
