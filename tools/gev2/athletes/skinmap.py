"""E2A Graphics Engine V2.1 / athletes "A4": what makes painted skin look like skin, as layers over the body colour of textures.py skin(). numpy + scipy.

  regions()      elbows, knees, knuckles, neck, ears, inner arm, palms and soles, mottling: one body is never one colour
  hands()        nails, folds over the finger joints, tendons and veins: masks and a height field in metres
  gloss()        roughness: nose, forehead and nails shine, forearms, elbows, palms do not
  close_seams()  the islands of the layout (hand and forearm, head and neck) get the same colour on both sides of the cut
Everything is measured on the reference body: P, N = position and normal per texel (metres, z up, the face looks to -y, his left at +x).
"""
import numpy as np
from scipy.ndimage import gaussian_filter as gf, map_coordinates
import scipy.sparse as sp
import scipy.sparse.csgraph as cg

smo = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
unit = lambda v: np.asarray(v, float) / max(np.linalg.norm(v), 1e-9)
# inside of the hand per tone (sRGB): lighter and pinker than the back, never orange
PALM = {1: (0.87, 0.67, 0.58), 2: (0.84, 0.62, 0.52), 3: (0.76, 0.54, 0.43), 4: (0.64, 0.435, 0.34), 5: (0.56, 0.375, 0.295), 6: (0.46, 0.31, 0.25)}
NAIL = {1: (0.86, 0.66, 0.60), 2: (0.82, 0.61, 0.54), 3: (0.72, 0.51, 0.43), 4: (0.60, 0.42, 0.35), 5: (0.54, 0.37, 0.31), 6: (0.45, 0.31, 0.265)}


def soft(w, m, s):
    """blur inside the islands: a mask must not fade at the border of its island"""
    return gf(np.where(m, w, 0.0), s) / np.maximum(gf(m.astype(float), s), 0.05) * m


def noise(rng, shape, s):
    q = gf(rng.normal(0, 1, shape), s); return q / q.std()


def fingers(b, s_):
    """joints of the five fingers of one side, tip = farthest skin along the last bone; direction of the back of every finger"""
    J = b.J; V = b.V[:len(b.reg)]; hv = V[(b.reg == 6) & (np.sign(V[:, 0]) == (1 if s_ == 'L' else -1))]; out = []
    for k in range(1, 6):
        p = [J[f'finger{k}-{i}.{s_}____head'] for i in (1, 2, 3)] + [J[f'finger{k}-3.{s_}____tail']]
        a = unit(p[3] - p[2]); q = hv[np.linalg.norm(np.cross(hv - p[2], a), axis=1) < 0.012]; L = max(((q - p[2]) @ a).max(), 0.02) if len(q) else np.linalg.norm(p[3] - p[2])
        bend = unit(p[3] - p[2]) - unit(p[1] - p[0]); pal = unit(bend - (bend @ a) * a)      # a relaxed finger is bent towards the palm
        out.append(dict(p=p, a=a, L=L, dors=-pal, lat=np.cross(a, -pal)))
    return out


def hands(b, P, N, reg):
    """{nail, rim, moon, edge, fold, knuckle, tip: masks; h: height in metres}"""
    sh = reg.shape; o = {k: np.zeros(sh) for k in ('nail', 'moon', 'edge', 'fold', 'knuckle', 'tip', 'h')}
    for s_, sg in (('L', 1), ('R', -1)):
        yy, xx = np.where((reg == 6) & (np.sign(P[..., 0]) == sg)); p, n = P[yy, xx].astype(float), N[yy, xx].astype(float); F = fingers(b, s_); val = {k: np.zeros(len(p)) for k in o}
        J = b.J; W = J[f'wrist.{s_}____head']; pn = np.cross(J[f'finger3-1.{s_}____head'] - W, J[f'finger5-1.{s_}____head'] - J[f'finger2-1.{s_}____head']); pn = unit(pn)
        if (J[f'finger1-3.{s_}____tail'] - J[f'finger3-1.{s_}____head']) @ pn < 0:
            pn = -pn                                                     # towards the palm
        # which finger is a texel on: nearest bone chain
        D = []
        for f in F:
            dd = np.full(len(p), 9.0)
            for i in range(3):
                q0, q1 = f['p'][i], f['p'][i + 1] if i < 2 else f['p'][2] + f['a'] * f['L']; e = q1 - q0; t = np.clip((p - q0) @ e / (e @ e), 0, 1); dd = np.minimum(dd, np.linalg.norm(p - q0 - t[:, None] * e, axis=1))
            D.append(dd)
        own = np.argmin(D, 0)
        for k, f in enumerate(F):
            m = own == k; q = p[m] - f['p'][2]; s = q @ f['a'] / f['L']; t = q @ f['lat']; up = n[m] @ f['dors']; r = 0.0082 if k == 0 else 0.0066 if k < 4 else 0.0056
            sc, hs = (0.67, 0.33) if k else (0.66, 0.34)
            d = (np.abs((s - sc) / hs) ** 3.2 + np.abs(t / (r * 0.95)) ** 3.2) ** (1 / 3.2)               # 1 = border of the nail
            on = smo((up - 0.05) / 0.25); nail = smo((1.05 - d) / 0.14) * on
            val['nail'][m] = nail; val['moon'][m] = nail * smo((sc - 0.62 * hs - s + 0.10 * (1 - (t / r) ** 2)) / 0.05); val['edge'][m] = nail * smo((s - sc - 0.74 * hs) / 0.05)
            val['tip'][m] = smo((s + 0.05) / 0.25)
            h = 0.00016 * nail - 0.00034 * np.exp(-((d - 1.10) / 0.10) ** 2) * on * smo((0.93 - s) / 0.05)
            for i, w in ((1, 1.0), (2, 0.8)):                                                               # folds over the two joints, a dimple under them
                a = unit(f['p'][i + 1] - f['p'][i - 1]); u = (p[m] - f['p'][i]) @ a; g = np.exp(-(u / 0.0062) ** 2) * smo((n[m] @ f['dors'] - 0.1) / 0.4)
                val['fold'][m] = np.maximum(val['fold'][m], w * g); h = h - 0.00022 * w * g * (0.5 + 0.5 * np.cos(2 * np.pi * u / 0.0030 + 0.8 * np.sin(t * 900)))
            val['h'][m] = h
        back = smo((-(n @ pn) - 0.15) / 0.4)
        for k in range(1, 5):                                              # knuckles and the tendons that run to them
            K = F[k]['p'][0]; e = K - W; t = (p - W) @ e / (e @ e); d = np.linalg.norm(np.cross(p - W, unit(e)), axis=1); d = np.linalg.norm((p - W - t[:, None] * e) - ((p - W - t[:, None] * e) @ pn)[:, None] * pn, axis=1)
            val['h'] += 0.00050 * back * np.exp(-(d / 0.0024) ** 2) * smo((t - 0.28) / 0.25) * smo((1.02 - t) / 0.10)
            q = p - K; q = q - (q @ pn)[:, None] * pn; g = back * np.exp(-(np.linalg.norm(q, axis=1) / 0.0085) ** 2); val['knuckle'] = np.maximum(val['knuckle'], g); val['h'] += 0.00045 * g
        for k in o:
            o[k][yy, xx] = val[k]
    return o


def veins(b, P, N, reg, rng):
    """height in metres of the veins that show on lean arms and calves: slow curves along the limb, each comes and goes"""
    out = np.zeros(reg.shape); J = b.J
    for s_, sg in (('L', 1), ('R', -1)):
        for regs, A, B, curves, amp in (((5, 6), f'lowerarm01.{s_}____head', f'wrist.{s_}____head', ((0.3, 0.55, 1.3, 0.2, 1.25), (1.5, -0.35, 1.1, 1.9, 1.2), (2.6, 0.45, 1.7, 3.1, 1.0), (-1.3, 0.40, 1.4, 4.2, 1.0)), 0.00052),
                                        ((4,), f'upperarm02.{s_}____head', f'lowerarm01.{s_}____head', ((0.4, 0.25, 0.9, 0.6, 1.0),), 0.00040), ((8,), f'lowerleg01.{s_}____head', f'foot.{s_}____head', ((2.2, 0.35, 1.2, 1.0, 0.9), (-2.4, 0.30, 0.9, 2.2, 0.9)), 0.00040)):
            a, c = J[A], J[B]; e = c - a; L = np.linalg.norm(e); e = e / L; yy, xx = np.where(np.isin(reg, regs) & (np.sign(P[..., 0]) == sg)); p = P[yy, xx] - a; u = p @ e / L; keep = (u > -0.05) & (u < 1.35); yy, xx, p, u = yy[keep], xx[keep], p[keep], u[keep]
            f = unit(np.array([0, -1.0, 0]) - (np.array([0, -1.0, 0]) @ e) * e); g = np.cross(e, f) * sg; rad = p - (p @ e)[:, None] * e; r = np.linalg.norm(rad, axis=1); an = np.arctan2(rad @ g, rad @ f); h = np.zeros(len(u))
            for ph, w, fr, c0, wd in curves:
                want = ph + w * np.sin(2 * np.pi * (fr * u + c0)) + 0.10 * np.sin(2 * np.pi * (4.3 * u + c0 * 2)); da = (an - want + np.pi) % (2 * np.pi) - np.pi
                h = np.maximum(h, np.exp(-(da * r / (0.0021 * wd)) ** 2) * smo(0.62 + 0.75 * np.sin(2 * np.pi * (1.7 * u + 1.37 * c0))) * smo((u + 0.02) / 0.12) * smo((1.30 - u) / 0.15))
            out[yy, xx] = np.maximum(out[yy, xx], amp * h)
    return out


def regions(col, tone, hx, P, N, reg, m, H, palm, elbow, knee, hidden, rng, detail):
    """colour of one tone: the parts of a body differ. detail = painted fine detail around 1 (from the source skin)"""
    dark = smo((tone - 2.2) / 2.0); x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; k3 = lambda w, c: 1 - w[..., None] * (1 - np.asarray(c, float))
    mix = lambda a, c, w: a * (1 - w[..., None]) + np.asarray(c, float) * w[..., None]; both = lambda light, deep: np.asarray(light) * (1 - dark) + np.asarray(deep) * dark
    limb = np.isin(reg, [4, 5]) & m; hand = (reg == 6) & m; head = (reg == 0) & m
    # the source has its own nails and stained tips in another place: flat skin there first, then our own
    col = mix(col, hx, soft(np.where(hand, H['tip'], 0), hand, 1.5)); fine = np.clip(1 + 0.55 * (detail - 1), 0.80, 1.12)[..., None]
    pal = soft(palm, hand, 5) * (0.62 + 0.23 * dark); col = col * (1 - pal[..., None]) + pal[..., None] * np.array(PALM[tone]) * fine
    # joints: dark skin gets darker, light skin redder
    ek = np.clip(np.maximum(elbow, np.clip(knee, 0, 1) * 0.9), 0, 1); col = col * k3(ek, both((0.985, 0.865, 0.855), (0.80, 0.775, 0.765)))
    col = col * k3(np.clip(H['knuckle'] * 0.8 + 0.7 * H['fold'], 0, 1), both((0.985, 0.90, 0.89), (0.85, 0.83, 0.82)))
    # inside of the arm and armpit side lighter, outside and nape tanned
    ins = np.where(limb | hand, smo((-N[..., 2] - 0.10) / 0.7) * (1 - palm), 0.0); out_ = np.where(limb, smo((N[..., 2] - 0.05) / 0.7), 0.0) + np.where((reg == 5) & m, 0.35, 0.0)
    ins, out_ = soft(ins, m, 6), soft(np.clip(out_, 0, 1), m, 6); col = col * k3(ins, both((1.015, 1.045, 1.055), (1.10, 1.09, 1.075))) * k3(out_, both((0.965, 0.925, 0.905), (0.94, 0.925, 0.915)))
    neck = soft(np.where((z > 1.80) & (z < 1.915) & (y > -0.10), 1.0, 0.0), m, 12); col = col * k3(neck, both((0.985, 0.925, 0.905), (0.95, 0.935, 0.925)))
    ear = 0.6 * gf(np.where(head & (x > 0.0800) & (((y + 0.053) / 0.0200) ** 2 + ((z - 1.950) / 0.036) ** 2 < 1.1), 1.0, 0.0), 3); col = col * k3(ear, both((1.0, 0.92, 0.905), (1.02, 0.95, 0.945)))
    # nails: plate, half moon, free edge
    nl = np.array(NAIL[tone]); col = col * (1 - 0.72 * H['nail'][..., None]) + 0.72 * H['nail'][..., None] * nl; col = mix(col, np.clip(nl * 1.10 + 0.03, 0, 1), 0.55 * H['moon']); col = mix(col, np.clip(nl * 1.06 + 0.06, 0, 1), 0.65 * H['edge'])
    # mottling: light and red wander apart from each other, large and small
    sh = reg.shape; a1, a2, a3, r1, r2 = (noise(rng, sh, s) for s in (46, 15, 2.6, 30, 7)); on = np.where(hidden, 0.4, 1.0) * np.where(head, 0.55, 1.0) * (1 - 0.6 * H['nail'])
    lum = 1 + on * (0.026 * a1 + 0.019 * a2 + 0.016 * a3); red = on * (0.9 * r1 + 0.7 * r2) * (1.0 - 0.25 * dark)
    return np.clip(col * lum[..., None] * (1 + red[..., None] * np.array([0.006, -0.015, -0.017])), 0.02, 0.97)


def gloss(R, P, N, reg, m, H, palm, elbow, knee, rng, pores):
    """roughness on top of textures.py (0.53 = body, forehead and nose already lower)"""
    z, y = P[..., 2], P[..., 1]; head = (reg == 0) & m; hand = (reg == 6) & m; sh = reg.shape
    fore = soft(np.where(reg == 5, 1.0, np.where(hand, 0.8, 0.0)), m, 8); cheek = np.where(head & (y < -0.06), smo((np.abs(P[..., 0]) - 0.030) / 0.03) * smo((1.975 - z) / 0.03), 0.0)
    R = R + 0.075 * fore + 0.055 * gf(cheek, 5) + 0.05 * np.clip(elbow, 0, 1) + 0.05 * np.clip(knee, 0, 1) + 0.05 * palm + 0.06 * H['fold']
    collar = np.where(m & np.isin(reg, [1, 2, 4]) & (N[..., 2] > 0.35) & (z > 1.62), 1.0, 0.0); R = R - 0.035 * gf(collar, 10)
    R = R + 0.030 * noise(rng, sh, 11) + 0.022 * noise(rng, sh, 4) + 0.018 * np.clip(pores, -1.5, 1.5)
    return R * (1 - H['nail']) + 0.30 * H['nail']


def close_seams(col, b, uv, T, TU, m, reach=0.045, low=5.0):
    """both sides of every cut between two islands take the mean of their colours, fading out over `reach` metres; eyes and mouth are left alone.
    Returns the colour and the mean difference (sRGB, 0..255) at the cuts before"""
    H, W = m.shape; n = len(uv); g = np.full(n, -1); g[TU.ravel()] = T.ravel(); V = b.V[:len(b.reg)]; w = gf(m.astype(float), low) + 1e-6; L = np.stack([gf(np.where(m, col[..., k], 0), low) / w for k in range(3)], -1)
    at = [np.clip(uv[:, 1] * H - 0.5, 0, H - 1), np.clip(uv[:, 0] * W - 0.5, 0, W - 1)]; c = np.stack([map_coordinates(L[..., k], at, order=1) for k in range(3)], -1)
    ok = g >= 0; z, y = V[np.maximum(g, 0), 2], V[np.maximum(g, 0), 1]; ok &= ~((z > 1.885) & (y < 0.02)); num = np.bincount(g[ok], minlength=len(V)); mean = np.stack([np.bincount(g[ok], c[ok, k], minlength=len(V)) for k in range(3)], -1) / np.maximum(num, 1)[:, None]
    seam = ok & (num[np.maximum(g, 0)] > 1); off = np.where(seam[:, None], mean[np.maximum(g, 0)] - c, 0.0)
    e = np.concatenate([TU[:, [0, 1]], TU[:, [1, 2]], TU[:, [2, 0]]]); ln = np.linalg.norm(V[g[e[:, 0]]] - V[g[e[:, 1]]], axis=1) + 1e-6
    G = sp.coo_matrix((ln, (e[:, 0], e[:, 1])), shape=(n, n)).tocsr(); G = G.maximum(G.T); d = cg.dijkstra(G, directed=False, indices=np.where(seam)[0], min_only=True, limit=reach * 1.2); d = np.where(np.isfinite(d), d, 9.0)
    A = (G > 0).astype(float); A = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; x = off.copy()
    for _ in range(40):
        x = np.where(seam[:, None], off, A @ x)
    x = x * (1 - smo(d / reach))[:, None]
    return x, float(np.abs(off[seam]).mean() * 255), c, seam
