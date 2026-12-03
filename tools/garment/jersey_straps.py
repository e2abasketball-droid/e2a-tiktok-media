#!/usr/bin/env python3
"""E2A garment fix (2026-12-03, FBCV V2 brief sec. 17-19): CONTINUOUS SHOULDER STRAPS for the skinned E2A player jersey.

Root cause (measured on players3d/e2a_player_{off,def}_v32.glb and the legacy e2a_player_off.glb): the jersey mesh has
ONE component with only TWO boundary loops (hem + one loop that runs neckline -> shoulder -> armhole -> ... ). A
sleeveless jersey must have FOUR (neck, two armholes, hem): the front panel stops at the clavicle and the back panel at
the top of the trapezius, so nothing joins them over either shoulder (an ~11 cm skin gap). The build (tools/blender/
build_player.py) cuts the garment with an iso-line of the MakeHuman torso region and the V3.1 deep-armhole ellipse; the
two cuts meet on top of the shoulder and erase the strap. The gold/orange piping then runs along the front and the back
edges separately, which reads as "straps that do not connect".

What this tool does (pure numpy, no Blender), on a copy of the GLB:
  1. bridges the gap on each shoulder with a real strap: a grid of rows stitched to the EXISTING front-edge and back-edge
     vertices (watertight: the old loop splits into neck + left armhole + right armhole), rows laid over the body surface
     (ray-marched outward from a shoulder axis so the strap hugs the trapezius at a fixed ease), skin weights, morph-target
     deltas (trunk / shoulder.L / shoulder.R correctives), UVs and the cloth attributes (_E2A_HEM / _E2A_EASE) interpolated
     from the two edges it joins, normals recomputed;
  2. optional V-neck (--vneck DEPTH): the front panel is cut along a V with an exact iso-line split (no staircase);
  3. rebuilds the trim mesh (E2A_JerseyTrim) as flat bands that follow the NEW boundaries (neck band, armhole bands), with
     the weights / morphs of the nearest jersey vertices, so the piping runs along the strap edges like a real jersey.
The topology is verified at the end (jersey: 1 component, 4 boundary loops, 0 non-manifold edges) or the tool fails.

  python3 tools/garment/jersey_straps.py IN.glb OUT.glb [--strap 0.055] [--vneck 0.09] [--neck-band 0.022] [--arm-band 0.010]
"""
import argparse, json, math, struct, sys
from collections import defaultdict
import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


# ------------------------------------------------------------------------------------------------------------ GLB I/O
def load(path):
    b = open(path, 'rb').read()
    assert b[:4] == b'glTF'
    off, js, bin_ = 12, None, None
    while off < len(b):
        ln, ty = struct.unpack('<II', b[off:off + 8])
        d = b[off + 8:off + 8 + ln]
        if ty == 0x4E4F534A:
            js = json.loads(d)
        else:
            bin_ = bytearray(d)
        off += 8 + ln
    return js, bin_


def acc(js, bin_, i):
    a = js['accessors'][i]
    if 'bufferView' not in a:  # sparse / all-zero accessor (Blender writes morph targets this way)
        arr = np.zeros((a['count'], NC[a['type']]), CT[a['componentType']])
        sp = a.get('sparse')
        if sp:
            ii = sp['indices']
            bvi = js['bufferViews'][ii['bufferView']]
            idx = np.frombuffer(bytes(bin_), dtype=CT[ii['componentType']], count=sp['count'],
                                offset=bvi.get('byteOffset', 0) + ii.get('byteOffset', 0))
            vv = sp['values']
            bvv = js['bufferViews'][vv['bufferView']]
            val = np.frombuffer(bytes(bin_), dtype=CT[a['componentType']], count=sp['count'] * NC[a['type']],
                                offset=bvv.get('byteOffset', 0) + vv.get('byteOffset', 0)).reshape(sp['count'], NC[a['type']])
            arr[idx] = val
        return arr if NC[a['type']] > 1 else arr.ravel()
    bv = js['bufferViews'][a['bufferView']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    n = a['count'] * NC[a['type']]
    stride = bv.get('byteStride')
    dt = CT[a['componentType']]
    if stride and stride != np.dtype(dt).itemsize * NC[a['type']]:
        raise SystemExit('interleaved buffers not supported')
    arr = np.frombuffer(bytes(bin_), dtype=dt, count=n, offset=o).copy()
    arr = arr.reshape(a['count'], NC[a['type']]) if NC[a['type']] > 1 else arr
    if a.get('normalized') and dt in (np.uint8, np.uint16):
        arr = arr.astype(np.float64) / np.iinfo(dt).max
    return arr


class Writer:
    """appends new accessors to the binary chunk (old data stays, unreferenced)"""

    def __init__(self, js, bin_):
        self.js, self.bin = js, bin_

    def add(self, arr, ctype, typ, target=None, minmax=False, normalized=False):
        arr = np.ascontiguousarray(arr.astype(CT[ctype]))
        while len(self.bin) % 4:
            self.bin.append(0)
        off = len(self.bin)
        self.bin.extend(arr.tobytes())
        bv = {'buffer': 0, 'byteOffset': off, 'byteLength': arr.nbytes}
        if target:
            bv['target'] = target
        self.js['bufferViews'].append(bv)
        a = {'bufferView': len(self.js['bufferViews']) - 1, 'componentType': ctype, 'count': int(arr.shape[0]), 'type': typ}
        if normalized:
            a['normalized'] = True
        if minmax:
            flat = arr.reshape(arr.shape[0], -1)
            a['min'] = [float(x) for x in flat.min(0)]
            a['max'] = [float(x) for x in flat.max(0)]
        self.js['accessors'].append(a)
        return len(self.js['accessors']) - 1

    def save(self, path):
        while len(self.bin) % 4:
            self.bin.append(0)
        self.js['buffers'][0]['byteLength'] = len(self.bin)
        j = json.dumps(self.js, separators=(',', ':')).encode()
        while len(j) % 4:
            j += b' '
        out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(self.bin))
        out += struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(self.bin), 0x004E4942) + bytes(self.bin)
        open(path, 'wb').write(out)


# ------------------------------------------------------------------------------------------------------------ mesh data
class Garment:
    """a skinned primitive as editable arrays (welded on position)"""

    def __init__(self, js, bin_, mesh_name):
        self.mi = next(i for i, m in enumerate(js['meshes']) if m['name'] == mesh_name)
        pr = js['meshes'][self.mi]['primitives'][0]
        self.pr = pr
        at = pr['attributes']
        self.P = acc(js, bin_, at['POSITION']).astype(np.float64)
        self.N = acc(js, bin_, at['NORMAL']).astype(np.float64)
        self.UV = acc(js, bin_, at['TEXCOORD_0']).astype(np.float64) if 'TEXCOORD_0' in at else None
        self.J = acc(js, bin_, at['JOINTS_0']).astype(np.int64)
        self.W = acc(js, bin_, at['WEIGHTS_0']).astype(np.float64)
        self.extra = {k: acc(js, bin_, v).astype(np.float64) for k, v in at.items() if k.startswith('_')}
        self.T = [{k: acc(js, bin_, v).astype(np.float64) for k, v in t.items()} for t in pr.get('targets', [])]
        self.F = acc(js, bin_, pr['indices']).reshape(-1, 3).astype(np.int64)
        self.jctype = js['accessors'][at['JOINTS_0']]['componentType']

    # --- topology helpers
    def weld(self, tol=1e-5):
        """topology view only: vertices that share a position (UV seams) map to one canonical index; the faces and the
        attributes stay untouched so the texture seams survive"""
        key = np.round(self.P / tol).astype(np.int64)
        _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        self.canon_map = idx[inv.ravel()]

    def CF(self):
        cm = getattr(self, 'canon_map', None)
        if cm is None or len(cm) != len(self.P):
            self.weld()
            cm = self.canon_map
        return cm[self.F]

    def edges(self):
        E = defaultdict(int)
        for f in self.CF():
            for i in range(3):
                a, b = f[i], f[(i + 1) % 3]
                E[(min(a, b), max(a, b))] += 1
        return E

    def loops(self):
        E = self.edges()
        adj = defaultdict(list)
        for (a, b), c in E.items():
            if c == 1:
                adj[a].append(b)
                adj[b].append(a)
        seen, out = set(), []
        for v in list(adj):
            if v in seen:
                continue
            loop, prev, cur = [v], None, v
            seen.add(v)
            while True:
                nx = [y for y in adj[cur] if y != prev and (y not in seen or (y == v and len(loop) > 2))]
                if not nx:
                    break
                if nx[0] == v:
                    break
                prev, cur = cur, nx[0]
                loop.append(cur)
                seen.add(cur)
            out.append(loop)
        return out

    def report(self):
        E = self.edges()
        par = list(range(len(self.P)))

        def fd(x):
            while par[x] != x:
                par[x] = par[par[x]]
                x = par[x]
            return x
        CF = self.CF()
        for f in CF:
            for i in range(3):
                a, b = fd(f[i]), fd(f[(i + 1) % 3])
                if a != b:
                    par[a] = b
        comps = len({fd(f[0]) for f in CF})
        return {'verts': len(self.P), 'tris': len(self.F), 'components': comps, 'boundary_loops': len(self.loops()),
                'loop_sizes': sorted((len(l) for l in self.loops()), reverse=True), 'non_manifold_edges': sum(1 for c in E.values() if c > 2)}

    def append(self, P, src):
        """new vertices: P (n,3); src = list of [(index, w), ...] blends of existing vertices for every attribute"""
        n0 = len(self.P)
        self.canon_map = None

        def blend(A):
            out = np.zeros((len(src),) + A.shape[1:])
            for i, s in enumerate(src):
                for j, w in s:
                    out[i] += A[j] * w
            return out
        # skin weights: blend per joint, keep the top 4, renormalise
        J = np.zeros((len(src), 4), np.int64)
        W = np.zeros((len(src), 4))
        for i, s in enumerate(src):
            d = defaultdict(float)
            for j, w in s:
                for k in range(4):
                    if self.W[j, k] > 0:
                        d[int(self.J[j, k])] += self.W[j, k] * w
            top = sorted(d.items(), key=lambda kv: -kv[1])[:4]
            tot = sum(v for _, v in top) or 1
            for k, (jj, ww) in enumerate(top):
                J[i, k], W[i, k] = jj, ww / tot
        self.P = np.vstack([self.P, P])
        self.N = np.vstack([self.N, blend(self.N)])
        if self.UV is not None:
            self.UV = np.vstack([self.UV, blend(self.UV)])
        self.J = np.vstack([self.J, J])
        self.W = np.vstack([self.W, W])
        self.extra = {k: np.concatenate([v, blend(v)]) for k, v in self.extra.items()}
        self.T = [{k: np.vstack([v, blend(v)]) for k, v in t.items()} for t in self.T]
        return np.arange(n0, n0 + len(P))

    def recompute_normals(self, only=None):
        N = np.zeros_like(self.P)
        a, b, c = self.P[self.F[:, 0]], self.P[self.F[:, 1]], self.P[self.F[:, 2]]
        fn = np.cross(b - a, c - a)
        for k in range(3):
            np.add.at(N, self.F[:, k], fn)
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        if only is None:
            self.N = N
        else:
            self.N[only] = N[only]

    def write(self, w, js):
        pr = self.pr
        at = pr['attributes']
        at['POSITION'] = w.add(self.P.astype(np.float32), 5126, 'VEC3', 34962, minmax=True)
        at['NORMAL'] = w.add(self.N.astype(np.float32), 5126, 'VEC3', 34962)
        if self.UV is not None:
            at['TEXCOORD_0'] = w.add(self.UV.astype(np.float32), 5126, 'VEC2', 34962)
        jt = self.jctype if self.J.max() < (256 if self.jctype == 5121 else 65536) else 5123
        at['JOINTS_0'] = w.add(self.J, jt, 'VEC4', 34962)
        at['WEIGHTS_0'] = w.add(self.W.astype(np.float32), 5126, 'VEC4', 34962)
        for k, v in self.extra.items():
            at[k] = w.add(v.astype(np.float32), 5126, 'SCALAR' if v.ndim == 1 else 'VEC%d' % v.shape[1], 34962)
        for t, tt in zip(pr.get('targets', []), self.T):
            for k, v in tt.items():
                t[k] = w.add(v.astype(np.float32), 5126, 'VEC3', 34962, minmax=(k == 'POSITION'))
        pr['indices'] = w.add(self.F.reshape(-1).astype(np.uint32), 5125, 'SCALAR', 34963)


# ------------------------------------------------------------------------------------------------------------ straps
def body_radius_fn(body_P, side, cx):
    """radius of the body surface around a shoulder axis (parallel to x through (y=cy, z=cz)) as f(x, angle)"""
    # shoulder only: the neck / head (|x| < 0.07 or high above the trapezius) must not lift the strap
    B = body_P[(np.sign(body_P[:, 0]) == side) & (np.abs(body_P[:, 0]) > 0.065) & (body_P[:, 1] > 1.55) & (body_P[:, 1] < cx)]

    def r(x, ang, cy, cz):
        sel = B[np.abs(B[:, 0] - x) < 0.014]
        d = sel[:, 1:] - [cy, cz]
        a = np.arctan2(d[:, 0], d[:, 1])  # angle from +z (front) toward +y (up)
        rr = np.hypot(d[:, 0], d[:, 1])
        m = np.abs((a - ang + np.pi) % (2 * np.pi) - np.pi) < math.radians(7)
        return rr[m].max() if m.any() else None
    return r


def arc_param(Q):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    return d / (d[-1] or 1)


def resample(Q, u):
    t = arc_param(Q)
    return np.stack([np.interp(u, t, Q[:, k]) for k in range(3)], 1), t


def zipper(A, B, ta, tb):
    """triangulate the band between index rows A and B (parameters ta, tb in [0,1], same direction)"""
    tris, i, j = [], 0, 0
    while i < len(A) - 1 or j < len(B) - 1:
        if j == len(B) - 1 or (i < len(A) - 1 and ta[i + 1] <= tb[j + 1]):
            tris.append((A[i], A[i + 1], B[j]))
            i += 1
        else:
            tris.append((A[i], B[j + 1], B[j]))
            j += 1
    return tris


def add_strap(g, body_P, side, rows=7, ease=0.0075, log=print):
    loops = g.loops()
    top = max(loops, key=lambda l: g.P[l][:, 1].max())  # the loop that contains the neckline
    L = np.array(top)
    Pl = g.P[L]
    n = len(L)
    sx = side * Pl[:, 0]
    # front edge on this shoulder: chest side (z > 0.03), between the neckline and the armhole turn (y >= 1.735)
    fr = (Pl[:, 2] > 0.03) & (sx > 0.074) & (Pl[:, 1] >= 1.735)
    bk = (Pl[:, 2] < 0.0) & (sx > 0.074) & (Pl[:, 1] >= 1.765)

    def run(mask):
        idx = np.where(mask)[0]
        # the longest contiguous run along the loop (cyclic)
        runs, cur = [], [idx[0]]
        for a, b in zip(idx, idx[1:]):
            if b == a + 1:
                cur.append(b)
            else:
                runs.append(cur)
                cur = [b]
        runs.append(cur)
        if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == n - 1:
            runs[0] = runs[-1] + runs[0]
            runs.pop()
        return max(runs, key=len)
    rf, rb = run(fr), run(bk)
    F_ = [L[i] for i in rf]
    B_ = [L[i] for i in rb]
    # orient both from the NECK side (small |x|) to the ARMHOLE side
    if side * g.P[F_[0], 0] > side * g.P[F_[-1], 0]:
        F_ = F_[::-1]
    if side * g.P[B_[0], 0] > side * g.P[B_[-1], 0]:
        B_ = B_[::-1]
    QF, QB = g.P[F_], g.P[B_]
    log(f'  side {side:+d}: front edge {len(F_)} v x {np.round(QF[[0, -1], 0], 3)}, back edge {len(B_)} v x {np.round(QB[[0, -1], 0], 3)}')
    M = max(len(F_), len(B_))
    u = np.linspace(0, 1, M)
    tF, tB = arc_param(QF), arc_param(QB)
    RF, _ = resample(QF, u)
    RB, _ = resample(QB, u)
    # shoulder axis: below the top of the trapezius, between the two edges
    cy = min(QF[:, 1].min(), QB[:, 1].min()) - 0.07
    cz = 0.5 * (QF[:, 2].mean() + QB[:, 2].mean())
    rfun = body_radius_fn(body_P, side, max(QF[:, 1].max(), QB[:, 1].max()) + 0.03)
    rows_idx = [F_]
    rows_t = [tF]
    dbg = []
    for k in range(1, rows):
        s = k / rows
        pts, src = [], []
        for c in range(M):
            pf, pb = RF[c], RB[c]
            x = pf[0] * (1 - s) + pb[0] * s
            af = math.atan2(pf[1] - cy, pf[2] - cz)
            ab = math.atan2(pb[1] - cy, pb[2] - cz)
            ang = af * (1 - s) + ab * s
            rl = np.hypot(pf[1] - cy, pf[2] - cz) * (1 - s) + np.hypot(pb[1] - cy, pb[2] - cz) * s
            rb_ = rfun(x, ang, cy, cz)
            r = min(max(rl, (rb_ + ease) if rb_ is not None else rl), rl + 0.03)
            dbg.append(round(r - rl, 4))
            pts.append([x, cy + r * math.sin(ang), cz + r * math.cos(ang)])
            # attribute sources: nearest front / back edge vertices at this column
            i_f = int(np.argmin(np.abs(tF - u[c])))
            i_b = int(np.argmin(np.abs(tB - u[c])))
            src.append([(F_[i_f], 1 - s), (B_[i_b], s)])
        ids = g.append(np.array(pts), src)
        rows_idx.append(list(ids))
        rows_t.append(u)
    rows_idx.append(B_)
    rows_t.append(tB)
    log(f'    strap lift over the chord: max {max(dbg):.3f} m, mean {np.mean(dbg):.3f} m')
    tris = []
    for a in range(len(rows_idx) - 1):
        tris += zipper(rows_idx[a], rows_idx[a + 1], rows_t[a], rows_t[a + 1])
    T = np.array(tris)
    # wind outward (away from the shoulder axis)
    a, b, c = g.P[T[:, 0]], g.P[T[:, 1]], g.P[T[:, 2]]
    nrm = np.cross(b - a, c - a)
    cen = (a + b + c) / 3 - np.array([0, cy, cz]) * [0, 1, 1]
    cen[:, 0] = 0
    flip = (nrm * cen).sum(1) < 0
    T[flip] = T[flip][:, [0, 2, 1]]
    # the existing jersey must agree: check the winding of a jersey face next to the front edge
    g.F = np.vstack([g.F, T])
    return [i for r in rows_idx[1:-1] for i in r]


# ------------------------------------------------------------------------------------------------------------ V-neck
def vneck(g, depth, half_width, log=print):
    """cut the FRONT panel along a V: remove the region above y = y0 + depth * |x| / half_width ... (exact iso split)"""
    top = max(g.loops(), key=lambda l: g.P[l][:, 1].max())
    Pl = g.P[top]
    front = Pl[(Pl[:, 2] > 0.04) & (np.abs(Pl[:, 0]) < 0.02)]
    y_top = front[:, 1].max()
    yb = y_top - depth
    k = depth / half_width

    def gfun(P):  # > 0 = removed (inside the V, front side only)
        v = P[:, 1] - (yb + k * np.abs(P[:, 0]))
        v[P[:, 2] < 0.02] = -1.0
        return v
    G = gfun(g.P)
    newF, cache, newP, newsrc = [], {}, [], []
    n0 = len(g.P)

    def cut(i, j):
        key = (min(i, j), max(i, j))
        if key not in cache:
            t = G[i] / (G[i] - G[j])
            newP.append(g.P[i] * (1 - t) + g.P[j] * t)
            newsrc.append([(i, 1 - t), (j, t)])
            cache[key] = n0 + len(newP) - 1
        return cache[key]
    for f in g.F:
        s = G[f] > 0
        if not s.any():
            newF.append(f)
            continue
        if s.all():
            continue
        # rotate so that the odd one out is first
        for r in range(3):
            ff = np.roll(f, -r)
            ss = G[ff] > 0
            if ss.sum() == 1 and ss[0]:
                a, b, c = ff
                newF.append([cut(a, b), b, c])
                newF.append([cut(a, b), c, cut(a, c)])
                break
            if ss.sum() == 2 and not ss[0]:
                a, b, c = ff
                newF.append([a, cut(a, b), cut(a, c)])
                break
    if newP:
        g.append(np.array(newP), newsrc)
    g.F = np.array(newF, np.int64)
    # drop vertices no face uses (compaction keeps every attribute aligned)
    used = np.unique(g.F)
    remap = -np.ones(len(g.P), np.int64)
    remap[used] = np.arange(len(used))
    g.P, g.N, g.J, g.W = g.P[used], g.N[used], g.J[used], g.W[used]
    if g.UV is not None:
        g.UV = g.UV[used]
    g.extra = {kk: v[used] for kk, v in g.extra.items()}
    g.T = [{kk: v[used] for kk, v in t.items()} for t in g.T]
    g.F = remap[g.F]
    g.canon_map = None
    log(f'  V-neck: bottom y {yb:.3f} (front neckline top {y_top:.3f}), {len(newP)} cut vertices')


# ------------------------------------------------------------------------------------------------------------ trim bands
def bands(g, trim, specs, lift=0.0022, overhang=0.0025, log=print):
    """replace the trim primitive by flat bands along the jersey boundary loops. specs: list of (name, width) for
    'neck', 'arm' (both armholes); the hem loop gets none (the original jersey has no hem piping)"""
    loops = g.loops()
    ys = [g.P[l][:, 1].max() for l in loops]
    hem = int(np.argmin(ys))
    rest = [l for i, l in enumerate(loops) if i != hem]
    neck = max(rest, key=lambda l: g.P[l][:, 1].min())  # the neck loop sits highest
    arms = [l for l in rest if l is not neck]
    width = dict(specs)
    # vertex normals of the jersey (outward), inward direction = toward the panel, along the surface
    g.recompute_normals()
    E = g.edges()
    nb = defaultdict(set)
    for (a, b) in E:
        nb[a].add(b)
        nb[b].add(a)
    P_all, src_all, F_all = [], [], []
    for loop, w in [(neck, width.get('neck', 0.02))] + [(a, width.get('arm', 0.01)) for a in arms]:
        L = list(loop)
        n = len(L)
        Q = g.P[L]
        # smooth the band edge a little (the iso cut leaves a few-mm ripple)
        Qs = Q.copy()
        for _ in range(3):
            Qs = 0.5 * Qs + 0.25 * (np.roll(Qs, 1, 0) + np.roll(Qs, -1, 0))
        Nn = g.N[L].copy()
        # outward = away from the torso's vertical axis (the face winding of the source mesh is not reliable)
        radial = Qs - np.array([0.0, 0.0, 0.02]) * [1, 0, 1]
        radial[:, 1] = 0
        flip = (Nn * radial).sum(1) < 0
        Nn[flip] = -Nn[flip]
        tang = np.roll(Qs, -1, 0) - np.roll(Qs, 1, 0)
        tang /= np.linalg.norm(tang, axis=1, keepdims=True) + 1e-12
        inw = np.cross(Nn, tang)
        # make inw point into the panel: compare with neighbours that are not on the loop
        Ls = set(L)
        for i, v in enumerate(L):
            inner = [u for u in nb[v] if u not in Ls]
            if inner:
                d = g.P[inner].mean(0) - g.P[v]
                if (d * inw[i]).sum() < 0:
                    inw[i] = -inw[i]
        # second pass: consistent sign along the loop
        for i in range(1, n):
            if (inw[i] * inw[i - 1]).sum() < 0:
                inw[i] = -inw[i]
        outer = Qs - inw * overhang + Nn * lift
        inner_ = Qs + inw * w + Nn * lift
        base = len(P_all) * 2 if False else sum(len(p) for p in P_all)
        P_all.append(np.vstack([outer, inner_]))
        # attributes from the boundary vertex (outer) and from the nearest jersey vertex to the inner point (inner)
        src = [[(v, 1.0)] for v in L]
        for p in inner_:
            j = int(np.argmin(((g.P - p) ** 2).sum(1)))
            src.append([(j, 1.0)])
        src_all += src
        for i in range(n):
            a0, a1 = base + i, base + (i + 1) % n
            b0, b1 = base + n + i, base + n + (i + 1) % n
            F_all += [(a0, a1, b0), (a1, b1, b0)]
    P_all = np.vstack(P_all)
    # rebuild the trim primitive from the jersey attributes
    trim.P = P_all
    trim.N = np.zeros_like(P_all)
    trim.J = np.zeros((len(P_all), 4), np.int64)
    trim.W = np.zeros((len(P_all), 4))
    trim.T = [{k: np.zeros((len(P_all), 3)) for k in t} for t in trim.T]
    trim.extra = {}
    trim.UV = None
    for i, s in enumerate(src_all):
        j = s[0][0]
        trim.J[i], trim.W[i] = g.J[j], g.W[j]
        for tt, gt in zip(trim.T, g.T):
            for k in tt:
                tt[k][i] = gt[k][j]
    F = np.array(F_all, np.int64)
    # wind every face outward (away from the torso axis): the V3.2 renderer draws trims FrontSide, so an inward-wound
    # band is culled from the outside and disappears (found in test J, 2026-12-03)
    tri = P_all[F]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    rad = tri.mean(1) - np.array([0.0, 0.0, 0.02])
    rad[:, 1] = 0
    bad = (fn * rad).sum(1) < 0
    F[bad] = F[bad][:, [0, 2, 1]]
    log(f'  trim bands: {int(bad.sum())}/{len(F)} faces re-wound outward')
    trim.F = F
    trim.recompute_normals()
    # outward normals (bands are double-sided anyway)
    log(f'  trim bands: neck {len(neck)} v (width {width.get("neck")}), armholes {[len(a) for a in arms]} (width {width.get("arm")})')


# ------------------------------------------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp')
    ap.add_argument('out')
    ap.add_argument('--vneck', type=float, default=0.0, help='V-neck depth in metres (0 = keep the round neck)')
    ap.add_argument('--vneck-half', type=float, default=0.075, help='half width of the V at the original neckline')
    ap.add_argument('--neck-band', type=float, default=0.012)
    ap.add_argument('--arm-band', type=float, default=0.009)
    ap.add_argument('--ease', type=float, default=0.0075, help='strap distance from the skin (m)')
    ap.add_argument('--report', default='')
    a = ap.parse_args()
    js, bin_ = load(a.inp)
    body = Garment(js, bin_, 'E2A_Body')
    g = Garment(js, bin_, 'E2A_Jersey')
    trim = Garment.__new__(Garment)
    tr = Garment.__init__  # trim has no UV: build manually
    ti = next(i for i, m in enumerate(js['meshes']) if m['name'] == 'E2A_JerseyTrim')
    trim.mi, trim.pr = ti, js['meshes'][ti]['primitives'][0]
    at = trim.pr['attributes']
    trim.P = acc(js, bin_, at['POSITION']).astype(np.float64)
    trim.N = acc(js, bin_, at['NORMAL']).astype(np.float64)
    trim.UV = None
    trim.J = acc(js, bin_, at['JOINTS_0']).astype(np.int64)
    trim.W = acc(js, bin_, at['WEIGHTS_0']).astype(np.float64)
    trim.extra = {}
    trim.T = [{k: acc(js, bin_, v).astype(np.float64) for k, v in t.items()} for t in trim.pr.get('targets', [])]
    trim.F = acc(js, bin_, trim.pr['indices']).reshape(-1, 3).astype(np.int64)
    trim.jctype = js['accessors'][at['JOINTS_0']]['componentType']
    rep = {'input': a.inp}
    g.weld()
    rep['before'] = g.report()
    print('jersey before:', rep['before'])
    new_ids = []
    for side in (+1, -1):
        new_ids += add_strap(g, body.P, side, ease=a.ease)
    g.recompute_normals(only=np.array(new_ids))
    if a.vneck > 0:
        vneck(g, a.vneck, a.vneck_half)
    # strap / cut normals: recompute everything near the top (smooth shading across the stitched seams)
    top = np.where(g.P[:, 1] > 1.62)[0]
    g.recompute_normals(only=top)
    rep['after'] = g.report()
    print('jersey after:', rep['after'])
    ok = rep['after']['components'] == 1 and rep['after']['boundary_loops'] == 4 and rep['after']['non_manifold_edges'] == 0
    if not ok:
        raise SystemExit('FAILED: the jersey is not a single sleeveless garment with 4 boundaries')
    bands(g, trim, [('neck', a.neck_band), ('arm', a.arm_band)])
    w = Writer(js, bin_)
    g.write(w, js)
    trim.write(w, js)
    js.setdefault('asset', {})['extras'] = {'e2a_garment_fix': f'jersey_straps.py vneck={a.vneck} neck_band={a.neck_band} arm_band={a.arm_band}'}
    w.save(a.out)
    rep['output'] = a.out
    if a.report:
        json.dump(rep, open(a.report, 'w'), indent=1)
    print('wrote', a.out)


if __name__ == '__main__':
    main()
