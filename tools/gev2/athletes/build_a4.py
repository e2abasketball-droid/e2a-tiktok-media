"""E2A Graphics Engine V2 / athletes "A4": build the skinned GLB athletes (Blender venv, headless).

  /opt/venv-bpy/bin/python tools/gev2/athletes/build_a4.py [--profiles base,escolta,alero,ala-pivot,pivot] [--lod 0,1]

One topology for every profile (built once on the reference body, `alero`): the shared normal / AO maps and the UV layouts fit all
five. Per profile: body morphs, face morph targets, garments carried by the body displacement, corrective morphs (delta mush in the
key pose + collision with the posed body), own rig JSON. See docs/graphics-engine-v2/ATHLETES_V2.md.
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a4lib import *  # noqa
import bpy
import a4parts as AP
import a4hands as AH
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HAND_TRIS = (1100, 1.45)         # LOD0: triangles per hand, LOD1: how much bigger the collapse sees a hand
LOD1_BODY = 3400                 # LOD1: triangles of the skin (2500 in the first build)
WRIST = (0.085, 0.030, 14)        # the bend of the wrist: reach on the forearm, on the hand (metres), passes
ROUND = (('upperarm01', 1.75, 0.05, 0.20), ('lowerarm01', 1.45, 0.03, 0.12))      # joint, how much bigger, reach (metres)
LIMB_SHARE = float(os.environ.get('GEV2_LIMBS', 0.67))      # LOD0: triangles of arms, legs and shoulders against the unrefined mesh (V2: 0.64). 0.67 = as many as the
# limit of test_gev2_athletes allowed in V2 (32500 a player; 33000 since the hair has a measured base); 0.86 = 33300 and visibly rounder; 1.40 = 37500, bodies for close shots
T0 = time.time()
log = lambda *x: print('[%.0fs]' % (time.time() - T0), *x, flush=True)


def decimate(P, T, UV, weld, ratio, vw=None, sym=True):
    """collapse decimation with UVs (Blender), mapped back to the source surface.
    P (n,3) split vertices, T tris, UV (n,2), weld ids; returns T2, UV2, S (sparse n2 x n: barycentric source of every new vertex)"""
    nw = weld.max() + 1
    rep = np.zeros(nw, int); rep[weld] = np.arange(len(P))
    Pw = P[rep]; Tw = weld[T]
    good = (Tw[:, 0] != Tw[:, 1]) & (Tw[:, 1] != Tw[:, 2]) & (Tw[:, 0] != Tw[:, 2])
    Tw, Tk = Tw[good], T[good]
    me = bpy.data.meshes.new('d'); me.from_pydata(Pw.tolist(), [], Tw.tolist()); me.update()
    ul = me.uv_layers.new(name='UVMap')
    ul.data.foreach_set('uv', UV[Tk.ravel()].ravel().astype(np.float32))
    ob = bpy.data.objects.new('d', me); bpy.context.collection.objects.link(ob)
    if vw is not None:
        w = np.zeros(nw); w[weld] = vw
        vg = ob.vertex_groups.new(name='w')
        for i in np.where(w > 0)[0]:
            vg.add([int(i)], float(w[i]), 'REPLACE')
    m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True
    if vw is not None:
        m.vertex_group = 'w'; m.vertex_group_factor = 1000
    if sym:
        m.use_symmetry = True; m.symmetry_axis = 'X'
    d = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    c = np.zeros(len(d.vertices) * 3); d.vertices.foreach_get('co', c); c = c.reshape(-1, 3)
    d.calc_loop_triangles()
    lt = np.zeros(len(d.loop_triangles) * 3, int); d.loop_triangles.foreach_get('vertices', lt)
    ll = np.zeros(len(d.loop_triangles) * 3, int); d.loop_triangles.foreach_get('loops', ll)
    uv = np.zeros(len(d.loops) * 2); d.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)[ll]
    key = np.c_[lt, np.round(uv * 8192).astype(int)]
    uq, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    T2 = inv.reshape(-1, 3); UV2 = uv[first]; v2 = lt[first]
    bt = BVHTree.FromPolygons([Vector(p) for p in Pw.tolist()], Tw.tolist())
    dd, ii = cKDTree(Pw).query(c)
    ri, ci, va = [], [], []
    for k in range(len(c)):
        if dd[k] < 1e-6:
            ri.append(k); ci.append(rep[ii[k]]); va.append(1.0); continue
        loc, nn, fi, _ = bt.find_nearest(Vector(c[k]))
        t = Tw[fi]; q = np.array(loc)
        a_, b_, c_ = Pw[t[0]], Pw[t[1]], Pw[t[2]]
        v0, v1, v2_ = b_ - a_, c_ - a_, q - a_
        d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2_ @ v0, v2_ @ v1
        den = max(d00 * d11 - d01 * d01, 1e-18)
        bb = np.clip([1 - (d11 * d20 - d01 * d21 + d00 * d21 - d01 * d20) / den, (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den], 0, 1); bb /= bb.sum()
        ri += [k] * 3; ci += [rep[j] for j in t]; va += bb.tolist()
    S = sp.csr_matrix((va, (ri, ci)), shape=(len(c), len(P)))[v2]
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return T2, UV2, S, v2


def refine(F, FU, UV, nV, sel):
    """one step of interpolating subdivision (four points, 9 9 -1 -1 over 16) on the chosen quads: the old points stay, the new ones lie on the curve through
    their neighbours instead of on the straight edge, so a shoulder is round. Everything is linear, so weights, morphs and hands use the same matrix.
    Returns triangles (T: points, TU: uv), C (points x nV) and the uv table; quads that only touch the chosen ones take the points of the shared edges (no holes)"""
    ek = lambda a, b: (a, b) if a < b else (b, a)
    faces = {}; around = {}
    for fi, f in enumerate(F):
        for k in range(4):
            e = ek(int(f[k]), int(f[(k + 1) % 4])); faces.setdefault(e, []).append(fi); around.setdefault(e[0], set()).add(e); around.setdefault(e[1], set()).add(e)
    split = {ek(int(F[i][k]), int(F[i][(k + 1) % 4])) for i in np.where(sel)[0] for k in range(4)}

    def beyond(a, b):
        """the point that continues the edge b -> a behind a: the edge at a that shares no quad with it"""
        mine = set(faces[ek(a, b)]); E = [e for e in around[a] if not mine & set(faces[e])]
        return (E[0][0] if E[0][1] == a else E[0][1]) if len(around[a]) == 4 and len(E) == 1 else None
    ri, ci, va = list(range(nV)), list(range(nV)), [1.0] * nV; pid, n = {}, nV; row = {}
    for a, b in sorted(split):
        p, q = beyond(a, b), beyond(b, a); w = {a: 0.5, b: 0.5}
        for far, near, other in ((p, a, b), (q, b, a)):
            if far is not None:
                w[near] += 1 / 16; w[far] = w.get(far, 0) - 1 / 16
        pid[a, b] = n; row[n] = w; n += 1
    uv, uid = [tuple(x) for x in UV], {}

    def umid(a, b):
        k = ek(int(a), int(b))
        if k not in uid:
            uid[k] = len(uv); uv.append(tuple(0.5 * (UV[k[0]] + UV[k[1]])))
        return uid[k]
    T, TU = [], []
    for i, (f, fu) in enumerate(zip(F, FU)):
        f = [int(x) for x in f]; fu = [int(x) for x in fu]; E = [ek(f[k], f[(k + 1) % 4]) for k in range(4)]
        if sel[i]:
            w = {}                                          # middle of the quad from its rim (Coons): half the four edge points minus a quarter of the corners
            for e in E:
                for v, x in row[pid[e]].items():
                    w[v] = w.get(v, 0) + 0.5 * x
            for v in f:
                w[v] = w.get(v, 0) - 0.25
            c = n; row[c] = w; n += 1; cu = len(uv); uv.append(tuple(np.mean([UV[x] for x in fu], 0)))
            m = [pid[e] for e in E]; mu = [umid(fu[k], fu[(k + 1) % 4]) for k in range(4)]
            for k in range(4):
                q, qu = (f[k], m[k], c, m[k - 1]), (fu[k], mu[k], cu, mu[k - 1]); T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]; TU += [(qu[0], qu[1], qu[2]), (qu[0], qu[2], qu[3])]
        else:
            P, U_ = [], []
            for k in range(4):
                P.append(f[k]); U_.append(fu[k])
                if E[k] in pid:
                    P.append(pid[E[k]]); U_.append(umid(fu[k], fu[(k + 1) % 4]))
            s0 = next((k for k in range(len(P)) if P[k] >= nV), 0)              # fan from a new point: no triangle without area
            P, U_ = P[s0:] + P[:s0], U_[s0:] + U_[:s0]
            for k in range(1, len(P) - 1):
                T.append((P[0], P[k], P[k + 1])); TU.append((U_[0], U_[k], U_[k + 1]))
    for r, w in row.items():
        for v, x in w.items():
            ri.append(r); ci.append(v); va.append(x)
    return np.array(T), np.array(TU), sp.csr_matrix((va, (ri, ci)), shape=(n, nV)), np.array(uv)


def knn_bind(P, B, ids, k=10, sig=0.03):
    """smooth transfer matrix (n x len(B)): gaussian weights over the k nearest allowed body vertices"""
    d, i = cKDTree(B[ids]).query(P, k=k)
    w = np.exp(-(d ** 2 - d[:, :1] ** 2) / (2 * sig ** 2)) + 1e-9
    w /= w.sum(1, keepdims=True)
    return sp.csr_matrix((w.ravel(), (np.repeat(np.arange(len(P)), k), ids[i].ravel())), shape=(len(P), len(B)))


# ------------------------------------------------------------------------------------------------ correctives
def children_of(bone):
    out = [bone]
    for n_, par, *_ in SK.BONES:
        if par in out and n_ not in out:
            out.append(n_)
    return out


def axang(ax, th):
    k = np.asarray(ax, float) / np.linalg.norm(ax)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K


def lbs(V, W, moves):
    """moves: [(bone, pivot, R)] applied in order to the bone and its children (world rotations about the pivots). Returns posed V and
    the per-vertex linear part."""
    M4 = {n: np.eye(4) for n in NAMES}
    for bone, piv, R in moves:
        A = np.eye(4); A[:3, :3] = R; A[:3, 3] = piv - R @ piv
        for n in children_of(bone):
            M4[n] = A @ M4[n]
    B = np.stack([M4[n] for n in NAMES])
    X = np.einsum('nk,kij->nij', W, B)
    return np.einsum('nij,nj->ni', X[:, :3, :3], V) + X[:, :3, 3], X[:, :3, :3]


def unskin(L, c, lam=0.06, cap=0.045):
    """posed-space correction c back through the blended skinning matrix L; damped, because L is nearly singular where two bones share a
    vertex at a large angle (an exact inverse explodes in every other pose)"""
    Lt = np.transpose(L, (0, 2, 1))
    d = np.linalg.solve(Lt @ L + lam * np.eye(3), (Lt @ c[..., None]))[..., 0]
    n = np.linalg.norm(d, axis=1, keepdims=True)
    return d * np.minimum(1, cap / np.maximum(n, 1e-9))


def dmush(V, Pp, L, A, mask, iters):
    """delta mush: smooth the posed surface, add the rest detail back (rotated by the skinning matrix)"""
    dm = lambda P: smooth(A, P, iters, 0.5, mask)
    off = V - dm(V)
    U_, _, Vt = np.linalg.svd(L)
    R = U_ @ Vt
    return dm(Pp) + np.einsum('nij,nj->ni', R, off)


def pushout(P, Q, N, eps, k=1, cap=0.05):
    """move P out of the surface sampled by points Q with normals N until it is eps outside"""
    d, i = cKDTree(Q).query(P, k=4)
    w = 1 / np.maximum(d, 1e-4) ** 2; w /= w.sum(1, keepdims=True)
    q = (Q[i] * w[..., None]).sum(1); n = (N[i] * w[..., None]).sum(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    s = ((P - q) * n).sum(1)
    near = d[:, 0] < 0.08
    m = near & (s < eps)
    P = P.copy(); P[m] += n[m] * np.minimum(eps - s[m], cap)[:, None]
    return P


def key_poses(b):
    J = b.J
    out = {}
    for s_ in 'LR':
        ep = J[f'lowerarm01.{s_}____head']; ua = ep - J[f'upperarm01.{s_}____head']; ua = ua / np.linalg.norm(ua)
        eax = np.cross(ua, np.array([0, -1.0, 0])); eax /= np.linalg.norm(eax)
        out[f'knee.{s_}'] = dict(moves=[(f'shin.{s_}', J[f'lowerleg01.{s_}____head'], axang([1, 0, 0], math.radians(110)))], piv=J[f'lowerleg01.{s_}____head'], rad=0.125,
                                 meta={'bone': f'shin.{s_}', 'parent': f'thigh.{s_}', 'key': 110})
        out[f'elbow.{s_}'] = dict(moves=[(f'forearm.{s_}', ep, axang(eax, math.radians(100)))], piv=ep, rad=0.09,
                                  meta={'bone': f'forearm.{s_}', 'parent': f'upperarm.{s_}', 'key': 100, 'axis': np.round(eax, 5).tolist()})
    for s_ in 'LR':
        out[f'hip.{s_}'] = dict(moves=[(f'thigh.{s_}', J[f'upperleg01.{s_}____head'], axang([-1, 0, 0], math.radians(80)))], piv=J[f'upperleg01.{s_}____head'], rad=0.2,
                                meta={'bone': f'thigh.{s_}', 'parent': 'hips', 'key': 80, 'mode': 'flex'})
    sp_, ch_ = J['spine03____head'], J['spine01____head']
    out['trunk'] = dict(moves=[('spine', sp_, axang([1, 0, 0], math.radians(22))), ('chest', None, axang([1, 0, 0], math.radians(23)))], piv=(sp_ + ch_) / 2, rad=0.24,
                        meta={'bone': 'chest', 'parent': 'hips', 'key': 45, 'mode': 'flexUp'})
    for s_ in 'LR':
        sg = 1 if s_ == 'L' else -1
        p = J[f'upperarm01.{s_}____head']; c = J[f'clavicle.{s_}____head']
        out[f'shoulder.{s_}'] = dict(moves=[(f'clavicle.{s_}', c, axang([0, -sg, 0], math.radians(14))), (f'upperarm.{s_}', None, axang([0, -sg, 0], math.radians(76)))], piv=p, rad=0.15,
                                     meta={'bone': f'upperarm.{s_}', 'parent': 'chest', 'key': 90, 'mode': 'raise'})
    return out


HEADS = {}


def resolve_moves(b, moves):
    """pivot None = the bone head after the previous moves"""
    out = []
    for bone, piv, R in moves:
        if piv is None:
            p = b.rest[bone]['head'].copy()
            for b2, p2, R2 in out:
                if bone in children_of(b2):
                    p = R2 @ (p - p2) + p2
            piv = p
        out.append((bone, np.asarray(piv, float), R))
    return out


def body_correctives(b, V, W, A, poses):
    out, posed = {}, {}
    for nm, k in poses.items():
        mv = resolve_moves(b, k['moves'])
        Pp, L = lbs(V, W, mv)
        d = np.linalg.norm(V - k['piv'], axis=1)
        mask = np.exp(-(d / k['rad']) ** 2); mask[mask < 0.03] = 0
        # opposite limb never moves; the head never moves
        mask = mask * (1 - smo((W[:, BI['head']] - 0.1) / 0.4))
        if nm == 'trunk':
            mask *= 0.0
        P2 = dmush(V, Pp, L, A, mask, 22)
        c = P2 - Pp
        out[nm] = smooth(A, unskin(L, c), 2, 0.5) * (mask > 0)[:, None]
        posed[nm] = (P2, mv)
    return out, posed


def garment_correctives(b, G, Vb, Fb, posed, poses, use, eps, radk=1.25, iters=18):
    """G: dict(V, W, A, T) of a garment; same key poses: delta mush, then out of the posed body, carried back through the skinning"""
    out = {}
    for nm in poses:
        if nm not in use:
            out[nm] = np.zeros_like(G['V']); continue
        k = poses[nm]; PB, mv = posed[nm]
        Pp, L = lbs(G['V'], G['W'], mv)
        d = np.linalg.norm(G['V'] - k['piv'], axis=1)
        mask = np.exp(-(d / (k['rad'] * radk)) ** 2); mask[mask < 0.03] = 0
        if 'gate' in G:
            mask = mask * G['gate']
        P2 = dmush(G['V'], Pp, L, G['A'], mask, iters)
        NB = vnormals(PB, Fb)
        for _ in range(3):
            P3 = pushout(P2, PB, NB, eps)
            P2 = P2 + smooth(G['A'], P3 - P2, 2, 0.5)
        P3 = pushout(P2, PB, NB, eps * 0.7)
        m = (mask > 0)[:, None] if nm not in ('trunk',) else 1.0
        c = (P3 - Pp) * m
        out[nm] = unskin(L, c)
    return out


# ================================================================================================ topology on the reference body
def tri_lookup(pat2, T, q):
    """barycentric lookup of points q in a planar triangulation (nearest triangle when outside)"""
    c = pat2[T].mean(1)
    _, cand = cKDTree(c).query(q, k=14)
    best = np.full(len(q), -1e9); bi = np.zeros(len(q), int); bb = np.zeros((len(q), 3))
    for j in range(cand.shape[1]):
        t = T[cand[:, j]]
        a_, b_, c_ = pat2[t[:, 0]], pat2[t[:, 1]], pat2[t[:, 2]]
        v0, v1, v2 = b_ - a_, c_ - a_, q - a_
        den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
        w1 = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / den
        w2 = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / den
        w = np.stack([1 - w1 - w2, w1, w2], 1)
        m = w.min(1)
        u = m > best
        best[u] = m[u]; bi[u] = cand[u, j]; bb[u] = w[u]
    bb = np.clip(bb, 0, 1); bb /= bb.sum(1, keepdims=True)
    return T[bi], bb


class Topo:
    pass


def build_topology(ref):
    t = Topo()
    D = np.load(os.path.join(WORK, 'drape_ref.npz'), allow_pickle=True)
    V, F, FU, UV, reg = ref.V, ref.F, ref.FU, ref.UV, ref.reg
    Vb = V[:NBODY]
    t.Fb = tris_of(F)
    t.Ab = adjacency(t.Fb, NBODY)
    t.D = D
    Nb = vnormals(Vb, t.Fb)
    # ---------------- jersey
    CJ, YT = float(D['CJ']), float(D['YTOP']) + 0.004
    t.CJ, t.YT = CJ, YT
    fine_pos = smooth(adjacency(D['J_weld'][D['J_tri']], len(D['J_pos'])), D['J_pos'], 2, 0.5)
    fine_pos = fine_pos[D['J_weld']]
    t.jerseys = {}
    for lod in ('0', '1'):
        pat, tri, weld, tag = D[f'G{lod}_pat'], D[f'G{lod}_tri'], D[f'G{lod}_weld'], D[f'G{lod}_tag']
        P = np.zeros((len(pat), 3))
        for side in (0, 1):
            m = pat[:, 2] == side
            Tf = D['J_tri'][D['J_pat'][D['J_tri'][:, 0], 2] == side]
            tt, bb = tri_lookup(D['J_pat'][:, :2], Tf, pat[m, :2])
            P[m] = np.einsum('nk,nkj->nj', bb, fine_pos[tt])
        P = P[weld]
        # even curves at the neck and the arm holes (the piping shows every wobble)
        wl = np.unique(weld, return_inverse=True)[1]; rp = np.zeros(wl.max() + 1, int); rp[wl] = np.arange(len(wl)); Pw_ = P[rp]
        for lp in AP.boundary_loops(wl[tri], len(Pw_)):
            if Pw_[lp][:, 2].max() > 1.33:
                q_ = Pw_[lp].copy()
                for it_ in range(10 if lod == '0' else 1):
                    q_ = q_ + (0.5 if it_ % 2 == 0 else -0.52) * (0.5 * (np.roll(q_, 1, 0) + np.roll(q_, -1, 0)) - q_)
                    q_ = q_ + 0.25 * (0.5 * (np.roll(q_, 1, 0) + np.roll(q_, -1, 0)) - q_)
                Pw_[lp] = q_
        P = Pw_[wl]
        u = np.where(pat[:, 2] == 0, 0.25 + pat[:, 0] / CJ, 0.75 - pat[:, 0] / CJ)
        uv = np.stack([u, 1 - pat[:, 1] / YT], 1)
        t.jerseys[lod] = dict(P=P, T=tri, UV=uv, weld=np.unique(weld, return_inverse=True)[1], tag=tag, pat=pat)
    t.fineJ = dict(P=fine_pos, T=D['J_tri'], UV=np.stack([np.where(D['J_pat'][:, 2] == 0, 0.25 + D['J_pat'][:, 0] / CJ, 0.75 - D['J_pat'][:, 0] / CJ), 1 - D['J_pat'][:, 1] / YT], 1), weld=D['J_weld'])
    # ---------------- shorts (grid, one column / row in two)
    nr, nc = int(D['NROW']), int(D['NCOL'])
    n1 = (nr + 1) * (nc + 1)
    SP = D['S_pos'][D['S_weld']]
    A_ = adjacency(np.concatenate([D['S_weld'][D['S_quad']][:, [0, 1, 2]], D['S_weld'][D['S_quad']][:, [0, 2, 3]]]), len(SP)); SP = smooth(A_, SP, 2, 0.5)
    m_ = np.zeros(len(SP)); x_ = np.abs(D['S_pat'][:, 0] - 0.25) / 0.5; m_[D['S_weld']] = np.exp(-((D['S_pat'][:, 1] - 0.42) / 0.05) ** 2) * smo((x_ - 0.05) / 0.10) * smo((0.95 - x_) / 0.10)
    SP = smooth(A_, SP, 14, 0.5, m_)[D['S_weld']]           # the row where the two legs begin left a line across the front
    SP = SP + shorts_folds(SP, D)
    t.shorts = {}
    kc = int(D['kc'])
    for lod, (rs, cs) in (('0', (3, 2)), ('1', (5, 3)), ('fine', (3, 1))):
        rows = sorted(set(range(0, nr + 1, rs)) | {kc, nr}); cols = list(range(0, nc + 1, cs))
        rows = [r for r in rows if not (r != kc and abs(r - kc) < rs * 0.5 and r not in (0, nr))]
        idx = np.array([r * (nc + 1) + c for r in rows for c in cols]); idx = np.r_[idx, idx + n1]
        m, k = len(rows), len(cols)
        q = []
        for i in range(m - 1):
            for j in range(k - 1):
                a0, b0, c0, d0 = i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j
                q += [(a0, d0, c0), (a0, c0, b0)]
                q += [(a0 + m * k, c0 + m * k, d0 + m * k), (a0 + m * k, b0 + m * k, c0 + m * k)]
        w = D['S_weld'][idx]; q = np.array(q); uv = D['S_pat'][idx].copy()
        # the back half of his right leg lives at u .75 .. 1 (canvases clamp): the outer side column exists twice
        neg = uv[q][:, :, 0].min(1) < -1e-6
        used = np.unique(q[neg]); mp = np.arange(len(idx)); mp[used] = len(idx) + np.arange(len(used))
        q[neg] = mp[q[neg]]; idx = np.r_[idx, idx[used]]; w = np.r_[w, w[used]]
        uv = np.concatenate([uv, uv[used] + [1.0, 0.0]])
        on = np.zeros(len(idx), bool); on[np.unique(q)] = True; mp = np.cumsum(on) - 1
        idx, w, uv, q = idx[on], w[on], uv[on], mp[q]
        t.shorts[lod] = dict(P=SP[idx], T=q, UV=uv, weld=np.unique(w, return_inverse=True)[1], rows=m, cols=k, kc=rows.index(kc), idx=idx)
    # the visible mesh has a column between every two of '0', where it takes the mean of their weights and correctives: same skinning, round folds
    at = {g: i for i, g in enumerate(t.shorts['0']['idx'])}; ij = [(i, at[h], 0.5 if (g % n1) % (nc + 1) % 2 else 1.0) for i, g in enumerate(t.shorts['fine']['idx']) for h in ((g - 1, g + 1) if (g % n1) % (nc + 1) % 2 else (g,))]
    i_, j_, x_ = map(np.array, zip(*ij)); t.shorts['fine']['M'] = sp.csr_matrix((x_, (i_, j_)), shape=(len(t.shorts['fine']['idx']), len(t.shorts['0']['idx'])))
    q = D['S_quad']
    t.fineS = dict(P=SP, T=np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), UV=D['S_pat'], weld=D['S_weld'])
    # ---------------- body: what stays visible
    fj = BVHTree.FromPolygons([Vector(p) for p in t.fineJ['P'].tolist()], t.fineJ['T'].tolist())
    fs = BVHTree.FromPolygons([Vector(p) for p in t.fineS['P'].tolist()], t.fineS['T'].tolist())
    cov = np.zeros(NBODY, bool); covJ, covS = cov.copy(), cov.copy()
    zone = (Vb[:, 2] > float(D['Z_HEM']) - 0.02) & (Vb[:, 2] < 1.90) & np.isin(reg[:NBODY], [1, 2, 3, 4, 7, 255])
    for i in np.where(zone)[0]:
        n, p = Vector(Nb[i]), Vector(Vb[i] + Nb[i] * 0.001)
        h1, h2 = fj.ray_cast(p, n, 0.16), fs.ray_cast(p, n, 0.16)
        covJ[i], covS[i] = h1[0] is not None and (reg[i] != 4 or h1[3] < 0.035), h2[0] is not None
    cov = covJ | covS
    t.covJ, t.covS = covJ, covS
    tag = D['J_tag']
    open_ = np.concatenate([t.fineJ['P'][np.isin(tag, ['neck', 'arm'])]])
    hemi = np.where(np.abs(t.fineS['UV'][:, 1] - 1) < 1e-6)[0]
    d1 = cKDTree(open_).query(Vb)[0]; d2 = cKDTree(t.fineS['P'][hemi]).query(Vb)[0]
    t.cov = cov; t.dJ, t.dS = d1, d2
    deep = cov & (d1 > 0.095) & (d2 > 0.19)                   # what can be seen along the shoulder blade into the arm hole, or into the leg opening when the knee is high, stays
    # the crotch looks down between the legs, its rays miss the shorts: always hidden
    deep |= (np.abs(Vb[:, 0]) < 0.075) & (Vb[:, 2] > float(D["Z_HEM"]) + 0.23) & (Vb[:, 2] < float(D['Z_W'])) & ~np.isin(reg[:NBODY], [4, 5, 6])
    sj = np.where(covJ, d1, -d1); ss_ = np.where(covS & ~covJ, d2, -1.0)
    flat_ = np.isin(reg[:NBODY], [0, 5, 6]) | ((reg[:NBODY] == 4) & ~covJ & (d1 > 0.012))
    t.shrink = np.where(flat_, 0.0, np.maximum(0.0085 * smo((sj + 0.012) / 0.024), 0.006 * smo((ss_ - 0.004) / 0.02) + 0.009 * smo((ss_ - 0.07) / 0.06)))     # the skin gives way under the piping; deep in the leg opening it is only there to be seen from below
    fl = np.zeros(len(F), bool)
    isl = uv_islands(FU, UV)
    fl |= np.isin(isl, [i for i in np.unique(isl) if is_inner(F[isl == i], FU[isl == i], UV)])
    c = Vb[F].mean(1)
    SOCK_Z = t.SOCK_Z = 0.285
    fl |= deep[F].all(1)
    fl |= (reg[F[:, 0]] == 9) | ((c[:, 2] < SOCK_Z - 0.03) & np.isin(reg[F[:, 0]], [8, 255]))
    keep = ~fl
    log('body faces kept', keep.sum(), 'of', len(F), 'hidden under the kit', int(deep[F].all(1).sum()))
    # arms, shoulders, neck, knees and calves get one step of subdivision before the collapse: it then spends its triangles where the outline bends
    Fk, FUk = F[keep], FU[keep]; rf, ck = reg[Fk[:, 0]], Vb[Fk].mean(1); sel = np.isin(rf, [4, 5]) | ((rf == 1) & (ck[:, 2] < 1.78)) | ((rf == 6) & (np.linalg.norm(ck - np.where(ck[:, :1] > 0, ref.J['wrist.L____head'], ref.J['wrist.R____head']), axis=1) < 0.05)) | ((rf == 2) & (ck[:, 2] > 1.62)) | (np.isin(rf, [7, 8, 255]) & (ck[:, 2] < 0.80))
    n_limb = 2 * int((np.isin(rf, [1, 2, 3, 4, 5, 7, 8, 255]) & (ck[:, 2] < 1.80)).sum())
    T_, TU_, C_, UVr = refine(Fk, FUk, UV, NBODY, sel); near = np.asarray(abs(C_).argmax(1)).ravel()
    # split by (vertex, uv)
    key = np.stack([T_.ravel(), TU_.ravel()], 1)
    uq, inv = np.unique(key, axis=0, return_inverse=True)
    T = inv.ravel().reshape(-1, 3)
    src = uq[:, 0]
    uv = np.stack([UVr[uq[:, 1], 0], 1 - UVr[uq[:, 1], 1]], 1)
    Sr = C_[src]; P = Sr @ Vb
    r = reg[near[src]]
    zt, yz = P[:, 2], P[:, 1]
    vw = np.zeros(len(P))
    hj = ref.J['head____head']
    scalp = (r == 0) & ((zt > hj[2] + 0.095) | ((yz > hj[1] + 0.02) & (zt > hj[2] - 0.03)))
    ear = (r == 0) & (np.abs(P[:, 0]) > 0.079) & (yz > hj[1] - 0.045) & (yz < hj[1] + 0.04) & (np.abs(zt - hj[2] - 0.03) < 0.05)
    vw[scalp] = 0.92; vw[ear] = 0.8
    weld = np.unique(src, return_inverse=True)[1]
    n0 = len(T)
    n_fix = int((~(vw[T].min(1) > 0.5)).sum())
    target = n_fix + 0.235 * (n0 - n_fix)
    T2, UV2, S, v2 = decimate(P, T, uv, weld, target / n0, vw)
    P1 = S @ P; r1 = np.round(S @ (np.isin(r, [4, 5, 7, 8, 255]) | (np.isin(r, [1, 2, 3]))).astype(float))
    lm = (r1 > 0.5) & (P1[:, 2] < 1.80); nl = int(lm[T2].all(1).sum())
    Pm = P1.copy()                                            # the collapse sees shoulders and elbows bigger than they are: they keep more triangles, their outline stays round
    for s_ in 'LR':
        for j_, k_, r0, r1_ in ROUND:
            q_ = P1 - ref.J[f'{j_}.{s_}____head']; Pm += ((k_ - 1) * smo((r1_ - np.linalg.norm(q_, axis=1)) / (r1_ - r0)))[:, None] * q_
    T2, UV2, S_, v2 = decimate(Pm, T2, UV2, v2, 1 - (nl - LIMB_SHARE * n_limb) / len(T2), lm.astype(float)); log('limb tris', nl, '->', int(LIMB_SHARE * n_limb), 'unrefined', n_limb)
    S = S_ @ S
    # hands: fingers need triangles (the first build left 87 per hand: claws). Their own step, about HAND_TRIS each
    P1 = S @ P; hd = S @ (r == 6).astype(float) > 0.5; nh = int(hd[T2].all(1).sum())
    T2, UV2, S_, v2 = decimate(P1, T2, UV2, v2, 1 - (nh - 2 * HAND_TRIS[0]) / len(T2), hd.astype(float))
    S = S_ @ S
    t.body = dict(T=T2, UV=UV2, S=(S @ Sr).tocsr(), weld=v2)
    log('body tris', n0, '->', len(T2), 'verts', len(UV2), 'left hand', int((np.linalg.norm(S @ P - ref.J['finger3-1.L____head'], axis=1) < 0.10)[T2].all(1).sum()))
    # LOD 1: skin under the kit goes first (never seen at that size), then plain quadric decimation (no vertex group: it wrecks thin limbs)
    P2 = t.body['S'] @ Vb
    hid = (t.body['S'] @ (cov & (np.where(covJ, d1, 9) > 0.012) & (np.where(covS, d2, 9) > 0.05)).astype(float)) > 0.97
    T2b = T2[~hid[T2].all(1)]
    used = np.unique(T2b); mp = -np.ones(len(P2), int); mp[used] = np.arange(len(used))
    # the collapse sees hands and head enlarged, so fingers and face keep their share of the triangles
    Pm = P2.copy()
    for s_ in 'LR':
        w_, k_ = ref.J[f'wrist.{s_}____head'], ref.J[f'finger3-1.{s_}____head']; ax = (k_ - w_) / np.linalg.norm(k_ - w_)
        u_ = (P2 - w_) @ ax; m_ = (np.linalg.norm(P2 - w_, axis=1) < 0.30)
        Pm += ((HAND_TRIS[1] - 1) * smo(u_ / 0.05) * m_)[:, None] * (P2 - w_)
    hc = ref.J['head____head']; Pm += (0.35 * smo((P2[:, 2] - hc[2]) / 0.06))[:, None] * (P2 - hc)
    T3, UV3, S3, v3 = decimate(Pm[used], mp[T2b], UV2[used], np.unique(v2[used], return_inverse=True)[1], LOD1_BODY / len(T2b), None)
    t.body1 = dict(T=T3, UV=UV3, S=S3 @ t.body['S'][used], weld=v3)
    P3 = S3 @ P2[used]; log('body LOD1 tris', len(T3), 'left hand', int((np.linalg.norm(P3 - ref.J['finger3-1.L____head'], axis=1) < 0.10)[T3].all(1).sum()))
    return t


def shorts_folds(P, D):
    """soft vertical folds of a loose leg: five uneven lobes round each leg that begin below the hip, each at its own height, and open towards the
    hem (about 12 mm there). Nothing at the front, inner and back seam, so the legs never meet and the halves stay joined"""
    uv, w, q = D['S_pat'], D['S_weld'], D['S_quad']; n = len(uv) // 2; rep = np.zeros(w.max() + 1, int); rep[w] = np.arange(len(w))
    N = vnormals(P[rep], w[np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])], len(rep))[w]
    h = np.zeros(len(uv)); v = uv[:, 1]
    for side, a, b, c in ((np.arange(len(uv)) < n, 0.6, 2.1, 4.0), (np.arange(len(uv)) >= n, 2.9, 0.3, 5.2)):
        x, y = np.abs(uv[side, 0] - 0.25) / 0.5, v[side]                                    # 0 front centre, 0.5 side seam, 1 back centre
        k = x + 0.030 * np.sin(2 * math.pi * (1.1 * y + x) + c)                             # the lines are not plumb
        f = 0.74 * np.sin(2 * math.pi * 5 * k + a) + 0.40 * np.sin(2 * math.pi * 3 * k + b)
        on = 0.08 + 0.20 * (0.5 + 0.5 * np.sin(2 * math.pi * 2 * x + b))
        h[side] = f * smo((y - on) / 0.78) * smo(x / 0.15) * smo((1 - x) / 0.15)
    return N * (0.0115 * h)[:, None] - [0, 0, 1] * (0.0045 * h * smo((v - 0.75) / 0.25))[:, None]         # the edge hangs lower where the cloth stands out


def uv_islands(FU, UV):
    import scipy.sparse.csgraph as cg
    e = np.concatenate([FU[:, [0, 1]], FU[:, [1, 2]], FU[:, [2, 3]]])
    A = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(UV), len(UV)))
    return cg.connected_components(A, directed=False)[1][FU[:, 0]]


def is_inner(F, FU, UV):
    """mouth cavity and eye sockets: small islands of the MakeHuman layout"""
    u = UV[FU].reshape(-1, 2); lo, hi = u.min(0), u.max(0)
    return (lo[0] > 0.75 and hi[1] < 0.14) or (hi[0] < 0.16 and lo[1] > 0.5 and hi[1] < 0.64)


# ================================================================================================ one profile
def grp(ref_reg, regs):
    return np.where(np.isin(ref_reg[:NBODY], regs))[0]


def smooth_weights(b, t):
    """MakeHuman weights on 27 bones, spread a little more round shoulders, hips, elbows and knees"""
    W = b.W[:NBODY].copy()
    V = b.V[:NBODY]
    m = np.zeros(NBODY)
    J = b.J
    for s_ in 'LR':
        for j, r in ((f'upperarm01.{s_}____head', 0.15), (f'upperleg01.{s_}____head', 0.17), (f'lowerarm01.{s_}____head', 0.07), (f'lowerleg01.{s_}____head', 0.09), (f'wrist.{s_}____head', 0.05)):
            m = np.maximum(m, np.exp(-(np.linalg.norm(V - J[j], axis=1) / r) ** 2))
    m[m < 0.05] = 0
    W = smooth(t.Ab, W, 7, 0.5, m)
    m = np.zeros(NBODY)                                       # the wrist bends over 9 cm of the forearm, not in one crease; the heel of the hand stays with the hand (contact with the ball)
    for s_ in 'LR':
        w, e = J[f'wrist.{s_}____head'], J[f'lowerarm01.{s_}____head']; u = (V - w) @ (e - w) / np.linalg.norm(e - w); m = np.maximum(m, np.exp(-(np.linalg.norm(V - w, axis=1) / np.where(u > 0, WRIST[0], WRIST[1])) ** 2))
    m[m < 0.05] = 0
    W = smooth(t.Ab, W, WRIST[2], 0.5, m)
    return W / W.sum(1, keepdims=True)


def build_profile(prof, t, ref, lods=('0', '1')):
    b = Body(prof)
    face = AP.DEFAULT[prof]['face']
    dF = {f: b.face_delta(f) for f in FACES}
    base_face = dF[face]
    V_all = b.V + base_face                         # default face baked in; the others are morph targets relative to it
    # hands: the MakeHuman hand is posed here (relaxed) and gets its morph targets; the finger bones of the rig move no vertex any more
    V_all = V_all.copy()
    V_all[:NBODY], hands = AH.hand_shapes(b, V_all[:NBODY], prof, finger_frames(b.J), log)
    V = V_all[:NBODY]
    W0 = smooth_weights(b, t)
    for s_ in 'LR':
        for f_ in ('fingers1.', 'fingers2.', 'thumb.'):
            W0[:, BI['hand.' + s_]] += W0[:, BI[f_ + s_]]; W0[:, BI[f_ + s_]] = 0
    poses = key_poses(b)
    Nb = vnormals(V, t.Fb)
    disp = V - ref.V[:NBODY]
    out = {}
    reg = b.reg[:NBODY]
    torso = grp(b.reg, [2, 3])
    x = ref.V[:NBODY, 0]
    low = np.where(np.isin(reg, [2, 3, 7, 255]) & (ref.V[:NBODY, 2] < 1.40))[0]
    iL, iR = low[x[low] >= -0.005], low[x[low] <= 0.005]

    def jersey_base(lod):
        G = t.jerseys[lod]
        PJ = G['P']
        St = knn_bind(PJ, ref.V[:NBODY], torso, 16, 0.045)
        A = adjacency(G['weld'][G['T']], G['weld'].max() + 1)
        rep = np.zeros(A.shape[0], int); rep[G['weld']] = np.arange(len(PJ))
        Pw = pushout(PJ[rep] + smooth(A, (St @ disp)[rep], 6, 0.5), V, Nb, 0.006)
        return G, PJ, rep, A, Pw, smooth_jersey_weights(b, t, (St @ W0)[rep], PJ[rep], A)

    def shorts_base(lod):
        H = t.shorts[lod]
        PS = H['P']
        A = adjacency(H['weld'][H['T']], H['weld'].max() + 1)
        rep = np.zeros(A.shape[0], int); rep[H['weld']] = np.arange(len(PS))
        Pr = PS[rep]
        SL, SR = knn_bind(Pr, ref.V[:NBODY], iL, 16, 0.045), knn_bind(Pr, ref.V[:NBODY], iR, 16, 0.045)
        wl = smo((Pr[:, 0] + 0.015) / 0.03)[:, None]
        ds = smooth(A, wl * (SL @ disp) + (1 - wl) * (SR @ disp), 6, 0.5)
        return H, PS, rep, A, Pr, pushout(Pr + ds, V, Nb, 0.006), smooth_shorts_weights(b, t, wl * (SL @ W0) + (1 - wl) * (SR @ W0), Pr, A)
    # the skin that is covered by the kit moves WITH the kit (same weights, blended in over the first 2.5 cm from the edge): it can never
    # come through the cloth, whatever the pose
    ZW = float(t.D['Z_W'])

    def tuck_in(J, S_):
        """the end of the jersey lies inside the elastic all round (5 mm under its cloth, 8 mm above its lower edge) and moves with the hips like the
        elastic: a raised thigh takes the shorts below it away, never the cloth in front of the end"""
        PJ, repj, Pw, Wj, Pr, repS, Ps = J[1], J[2], J[4], J[5], S_[4], S_[2], S_[5]
        dn = np.clip((ZW - 0.006 - PJ[repj][:, 2]) / (ZW - 0.006 - float(t.D['Z_TUCK'])), 0, 1)
        Pw[:, 2] += 0.023 * dn; k = smo(dn / 0.4)[:, None]; Wj *= 1 - k; Wj[:, BI['hips']] += k[:, 0]
        w = 1 - smo((PJ[repj][:, 2] - ZW + 0.006) / 0.016); m = np.where(w > 0)[0]
        Ns = vnormals(Ps, S_[0]['weld'][S_[0]['T']]); top = np.where(Pr[:, 2] > ZW - 0.13)[0]
        d, i = cKDTree(Ps[top]).query(Pw[m], k=4); q = 1 / np.maximum(d, 1e-4); q /= q.sum(1, keepdims=True)
        n = (Ns[top][i] * q[..., None]).sum(1); n[:, 2] = 0; n /= np.linalg.norm(n, axis=1, keepdims=True)
        sd = (((Pw[m][:, None] - Ps[top][i]) * n[:, None]).sum(2) * q).sum(1)
        Pw[m] -= n * (np.maximum(0, sd + 0.005) * w[m])[:, None]
    J0, S0 = jersey_base('0'), shorts_base('0'); tuck_in(J0, S0)
    sj = np.where(t.covJ, t.dJ, -t.dJ); kj = np.where(np.isin(reg, [0, 5, 6]), 0.0, smo((sj + 0.042) / 0.040)); kj[t.covS & ~t.covJ] = 0; kj = kj * (1 - smo((W0[:, BI['upperarm.L']] + W0[:, BI['upperarm.R']] - 0.45) / 0.35)); ks = np.where(t.covS & ~t.covJ, smo((t.dS - 0.004) / 0.05), 0.0)
    bj, bs = knn_bind(ref.V[:NBODY], J0[1][J0[2]], np.arange(len(J0[2])), 6, 0.016), knn_bind(ref.V[:NBODY], S0[4], np.arange(len(S0[2])), 5, 0.012)
    W = W0 * (1 - kj - ks)[:, None] + kj[:, None] * (bj @ J0[5]) + ks[:, None] * (bs @ S0[6])
    W /= W.sum(1, keepdims=True)
    corr, posed = body_correctives(b, V, W, t.Ab, poses)
    faces = {f'face.{f}': (dF[f] - base_face)[:NBODY] for f in FACES if f != face}
    names = list(poses) + list(faces) + list(hands)
    for lod in lods:
        parts = []
        # ---- garments
        S1 = shorts_base(lod) if lod != '0' else S0; J1 = jersey_base(lod) if lod != '0' else J0
        if lod != '0':
            tuck_in(J1, S1)
        G, PJ, rep, A, Pw, Wj = J1
        GJ = dict(V=Pw, W=Wj, A=A, T=G['weld'][G['T']])
        zt = PJ[rep][:, 2]
        gate = smo((zt - t.D['Z_TUCK'] - 0.03) / 0.05); GJ['gate'] = gate
        cj = garment_correctives(b, GJ, V, t.Fb, posed, poses, ('trunk', 'shoulder.L', 'shoulder.R'), 0.007)
        # soft folds of the belly when the trunk bends (fabric bunches, it does not shorten)
        Nj = vnormals(Pw, GJ['T'])
        fr = np.clip(-(Pw[:, 1] - float(t.D['yc'])) / 0.08, 0, 1); bd = smo((zt - 1.31) / 0.05) * smo((1.54 - zt) / 0.07)
        ph = np.sin(2 * math.pi * (zt - 1.30) / 0.062 + 1.3 * np.sin(9 * Pw[:, 0]))
        cj['trunk'] = cj['trunk'] + Nj * (0.0065 * ph * fr * bd)[:, None] * gate[:, None]
        if lod == '1':                               # coarse skin: the straps sit a little higher
            Pw = Pw + Nj * (0.0035 * smo((zt - 1.50) / 0.08))[:, None]
        pj = Part('E2A_Jersey', 'E2A_jersey', Pw[G['weld']], G['T'], G['UV'], Wj[G['weld']], {k: v[G['weld']] for k, v in cj.items()}, weld=G['weld'])
        free = smo((1.60 - zt) / 0.14) * smo((zt - t.D['Z_TUCK'] - 0.055) / 0.09)
        ease = np.clip(cKDTree(V).query(Pw)[0], 0.0, 0.08)
        pj.attr = {'_E2A_HEM': (0.45 * free)[G['weld']], '_E2A_EASE': ease[G['weld']]}
        H, PS, rep, A, Pr, Ps, Ws = S1
        GS = dict(V=Ps, W=Ws, A=A, T=H['weld'][H['T']], gate=smo((float(t.D['Z_W']) - 0.045 - Pr[:, 2]) / 0.05))
        cs = garment_correctives(b, GS, V, t.Fb, posed, poses, ('hip.L', 'hip.R'), 0.008)
        hem = 0.42 * smo((float(t.D['Z_HEM']) + 0.24 - Pr[:, 2]) / 0.24); U = H['weld']
        if lod == '0':                               # the finer mesh on the same weights and correctives
            K = t.shorts['fine']; M = K['M']; r_ = np.zeros(K['weld'].max() + 1, int); r_[K['weld']] = np.arange(len(K['P'])); Pk = pushout((M @ Ps[U] + K['P'] - M @ H['P'])[r_], V, Nb, 0.006)
        else:
            K, M, Pk = H, sp.identity(len(U), format='csr'), Ps
        ps_ = Part('E2A_Shorts', 'E2A_shorts', Pk[K['weld']], K['T'], K['UV'], M @ Ws[U], {k: M @ v[U] for k, v in cs.items()}, weld=K['weld'])
        ps_.attr = {'_E2A_HEM': M @ hem[U], '_E2A_EASE': np.clip(cKDTree(V).query(Pk)[0], 0, 0.08)[K['weld']]}
        if lod == '0':                               # covered skin also takes the garment correctives
            for nm in corr:
                corr[nm] = corr[nm] * (1 - kj - ks)[:, None] + kj[:, None] * (bj @ cj[nm]) + ks[:, None] * (bs @ cs[nm])
        # ---- skin
        B = t.body if lod == '0' else t.body1
        S = B['S']
        Vs = S @ (V - Nb * t.shrink[:, None] * (1.0 if lod == '0' else 2.6))
        p = Part('E2A_Body', 'E2A_skin', Vs, B['T'], B['UV'], S @ W, weld=B['weld'])
        N0 = S @ Nb; p.N = N0 / np.linalg.norm(N0, axis=1, keepdims=True)
        p.morphN = {}
        for nm in names:
            d = corr[nm] if nm in corr else faces[nm] if nm in faces else hands[nm]
            p.morph[nm] = S @ d
            if np.abs(d).max() > 1e-5:
                n1 = S @ vnormals(V + d, t.Fb); n1 /= np.linalg.norm(n1, axis=1, keepdims=True)
                p.morphN[nm] = np.where(np.abs(p.morph[nm]).max(1, keepdims=True) > 5e-5, n1 - p.N, 0)
        parts.append(p)
        parts.append(pj)
        parts += AP.jersey_trims(pj, G, lod)
        parts.append(ps_)
        parts += AP.shorts_trims(ps_, H, b, lod)
        # ---- shoes, socks, eyes, hair
        parts += AP.socks(b, t, V, Nb, W, corr, lod)
        parts += AP.shoes(b, V, lod)
        parts += AP.eyes(b, V_all, {f'face.{f}': dF[f] - base_face for f in FACES if f != face}, lod)
        parts += [AP.under_band(q, b, ref, V, faces) for q in AP.hair(AP.DEFAULT[prof]['hair'], b, ref, t, V, Nb, faces, lod)]
        out[lod] = parts
    return b, out, [dict(name=n, **poses[n]['meta']) for n in ('knee.L', 'elbow.L', 'knee.R', 'elbow.R', 'hip.L', 'hip.R', 'trunk', 'shoulder.L', 'shoulder.R')], (V, V_all, Nb, W, corr, faces, dF, base_face, hands)


def smooth_jersey_weights(b, t, W, P, A):
    W = W.copy()
    z = P[:, 2]
    for s_ in 'LR':
        ua, cl, th = BI['upperarm.' + s_], BI['clavicle.' + s_], BI['thigh.' + s_]
        mv = W[:, ua] * 0.88; W[:, ua] -= mv; W[:, cl] += mv
        lowr = smo((1.68 - z) / 0.12) * 0.55
        mv = W[:, cl] * lowr; W[:, cl] -= mv; W[:, BI['chest']] += mv
        W[:, BI['hips']] += W[:, th]; W[:, th] = 0
    for n in ('neck', 'head'):
        W[:, BI['chest']] += W[:, BI[n]]; W[:, BI[n]] = 0
    k = smo((float(t.D['Z_TUCK']) + 0.09 - z) / 0.05)[:, None]
    H = np.zeros_like(W); H[:, BI['hips']] = 1
    W = W * (1 - k) + H * k
    it = 26 if len(P) > 1200 else 8
    m = 1 - smo((float(t.D['Z_TUCK']) + 0.07 - z) / 0.03)
    W = smooth(A, W, it, 0.5, m)
    return W / W.sum(1, keepdims=True)


def smooth_shorts_weights(b, t, W, P, A):
    W = W.copy()
    z = P[:, 2]
    for n in ('spine', 'chest'):
        W[:, BI['hips']] += W[:, BI[n]]; W[:, BI[n]] = 0
    for s_ in 'LR':
        W[:, BI['thigh.' + s_]] += W[:, BI['shin.' + s_]]; W[:, BI['shin.' + s_]] = 0
    hz = b.J['HIPC'][2]
    k = smo((z - hz + 0.01) / 0.07)[:, None]
    H = np.zeros_like(W); H[:, BI['hips']] = 1
    W = W * (1 - k) + H * k
    legs = smo((hz - 0.24 - z) / 0.08)[:, None]       # the leg tubes follow their thigh
    L_ = np.zeros_like(W); L_[P[:, 0] >= 0, BI['thigh.L']] = 1; L_[P[:, 0] < 0, BI['thigh.R']] = 1
    W = W * (1 - legs) + L_ * legs
    W = smooth(A, W, 16 if len(P) > 700 else 5, 0.5, 1 - smo((z - hz - 0.05) / 0.03))
    return W / W.sum(1, keepdims=True)


def vertex_ao(parts, rays=40, dist=0.22, lo=0.5):
    """ambient occlusion per vertex of the assembled athlete in the rest pose (cos-weighted hemisphere, BVH ray casts)"""
    P, T, o = [], [], 0
    for p in parts:
        P.append(p.V); T.append(p.T + o); o += len(p.V)
    P, T = np.concatenate(P), np.concatenate(T)
    bt = BVHTree.FromPolygons([Vector(q) for q in P.tolist()], T.tolist())
    rng = np.random.default_rng(3)
    u1, u2 = rng.random(rays), rng.random(rays)
    r, th = np.sqrt(u1), 2 * np.pi * u2
    H = np.stack([r * np.cos(th), r * np.sin(th), np.sqrt(1 - u1)], 1)
    for p in parts:
        if p.name == 'E2A_Eyes':
            p.color = AP.lid_shade(p.V[:, 2]); continue
        N = p.N if p.N is not None else p.normals()
        nw = p.weld.max() + 1; rep = np.zeros(nw, int); rep[p.weld] = np.arange(len(p.V))
        ao = np.ones(nw)
        for k in range(nw):
            i = rep[k]
            n = N[i]; a_ = np.array([0, 0, 1.0]) if abs(n[2]) < 0.9 else np.array([1.0, 0, 0])
            x = np.cross(a_, n); x /= np.linalg.norm(x) + 1e-12; y = np.cross(n, x)
            o_ = Vector(p.V[i] + n * (0.006 if p.name in ('E2A_Jersey', 'E2A_Shorts') else 0.0035))
            occ = 0.0
            for h in H:
                hit = bt.ray_cast(o_, Vector(h[0] * x + h[1] * y + h[2] * n), dist)
                if hit[0] is not None:
                    occ += 1 - hit[3] / dist
            ao[k] = 1 - occ / rays
        ao = np.clip(ao * 1.12, 0, 1)
        if p.name in ('E2A_Waistband', 'E2A_JerseyTrim', 'E2A_ShortsTrim'):
            ao = (0.88 + 0.12 * ao) if p.name == 'E2A_Waistband' else 0.72 + 0.28 * ao      # they lie on the cloth: the near field is contact, not shade
        p.color = (lo + (1 - lo) * ao)[p.weld]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--profiles', default=','.join(PROFILES))
    ap.add_argument('--lod', default='0,1')
    ap.add_argument('--no-ao', action='store_true')
    a = ap.parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ref = Body('alero')
    t = build_topology(ref)
    np.savez_compressed(os.path.join(WORK, 'topo.npz'), bT=t.body['T'], bUV=t.body['UV'], jT=t.jerseys['0']['T'], jUV=t.jerseys['0']['UV'], jP=t.jerseys['0']['P'], jW=t.jerseys['0']['weld'],
                        sT=t.shorts['fine']['T'], sUV=t.shorts['fine']['UV'], sP=t.shorts['fine']['P'], sW=t.shorts['fine']['weld'], fjP=t.fineJ['P'], fjT=t.fineJ['T'], fjUV=t.fineJ['UV'], fjW=t.fineJ['weld'],
                        fsP=t.fineS['P'], fsT=t.fineS['T'], fsUV=t.fineS['UV'], fsW=t.fineS['weld'], CJ=t.CJ, YT=t.YT)
    os.makedirs(OUTDIR, exist_ok=True)
    stats = {}
    for prof in a.profiles.split(','):
        b, parts, corr, info = build_profile(prof, t, ref, a.lod.split(','))
        rig = rig_json(b, prof, corr, AP.DEFAULT[prof])
        json.dump(rig, open(os.path.join(OUTDIR, f'a4-{prof}.rig.json'), 'w'), separators=(',', ':'))
        for lod, pp in parts.items():
            if not a.no_ao and lod == '0':
                vertex_ao(pp)
            for p in pp:
                if p.name == 'E2A_Eyes':
                    p.color = AP.lid_shade(p.V[:, 2])
            fn = os.path.join(OUTDIR, f'a4_{prof}.glb' if lod == '0' else f'a4_{prof}_lod1.glb')
            sz = write_glb(fn, pp, b.rest, *AP.gltf_materials(prof), extras={'profile': prof, 'height_m': PROFILES[prof]['height_m'], 'face': AP.DEFAULT[prof]['face'], 'licence': 'CC0-1.0 (MakeHuman base) + E2A own work'})
            if lod == '0':
                V, V_all, Nb, W, corr_, faces, dF, base_face, hands = info
                ex = AP.extras(prof, b, ref, t, V, Nb, W, {**corr_, **faces, **hands}, faces)
                ez = write_glb(os.path.join(OUTDIR, f'a4_{prof}_extras.glb'), ex, b.rest, *AP.gltf_materials(prof), extras={'profile': prof, 'note': 'optional meshes on the skeleton of a4_' + prof})
                log('  extras', {p.name: len(p.T) for p in ex}, '%.2f MB' % (ez / 1e6))
            tr = {p.name: len(p.T) for p in pp}
            stats[os.path.basename(fn)] = {'bytes': sz, 'tris': sum(tr.values()), 'verts': sum(len(p.V) for p in pp), 'parts': tr}
            log(os.path.basename(fn), 'tris', sum(tr.values()), 'verts', stats[os.path.basename(fn)]['verts'], '%.2f MB' % (sz / 1e6), tr)
    sf = os.path.join(WORK, 'stats.json')
    old = json.load(open(sf)) if os.path.exists(sf) else {}
    old.update(stats); json.dump(old, open(sf, 'w'), indent=1)


if __name__ == '__main__':
    main()
