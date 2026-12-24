"""E2A Graphics Engine V2 / athletes "A4": every texture (system Python: numpy, scipy, Pillow).

  python3 tools/gev2/athletes/textures.py [skin] [cloth] [kits] [shoes] [small] [guide]     (no argument = all)
Needs work/topo.npz (build_a4.py) and work/drape_ref.npz (drape.py). Output: template/public/gev2/athletes/tex/. Sources: MakeHuman
young male skins, eyebrows and eyes (CC0) as detail layers; everything else is painted here.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a4lib import *  # noqa
import a4look as LK
import skinmap as SM
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as gf, map_coordinates, binary_dilation, distance_transform_edt

TEX = os.path.join(OUTDIR, 'tex')
MT = os.path.join(ASSETS, 'textures')
os.makedirs(TEX, exist_ok=True)
h2 = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
s2l = lambda x: np.where(x <= 0.04045, x / 12.92, ((np.maximum(x, 0) + 0.055) / 1.055) ** 2.4)
l2s = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - 0.055)


def save(a, name, q=88):
    a = np.asarray(a)
    im = Image.fromarray(np.clip(np.round(a * 255 if a.dtype.kind == 'f' else a), 0, 255).astype(np.uint8))
    im.save(os.path.join(TEX, name), **({'quality': q, 'subsampling': 0 if 'normal' in name else 2} if name.endswith('.jpg') else {'optimize': True}))
    print(name, im.size, '%.0f KB' % (os.path.getsize(os.path.join(TEX, name)) / 1e3), flush=True)


def raster(T, UV, W, H, wrap=False):
    """(tri index per pixel, -1 outside; barycentric (H, W, 3)); UV v down"""
    tid = np.full((H, W), -1, np.int32); bc = np.zeros((H, W, 3), np.float32)
    P = UV * [W, H] - 0.5
    for k, t in enumerate(T):
        a, b, c = P[t[0]], P[t[1]], P[t[2]]
        x0, x1 = int(np.floor(min(a[0], b[0], c[0]))), int(np.ceil(max(a[0], b[0], c[0])))
        y0, y1 = int(np.floor(min(a[1], b[1], c[1]))), int(np.ceil(max(a[1], b[1], c[1])))
        if not wrap:
            x0, x1 = max(x0, 0), min(x1, W - 1)
        y0, y1 = max(y0, 0), min(y1, H - 1)
        if x1 < x0 or y1 < y0 or x1 - x0 > W * 0.7:
            continue
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-12:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        w0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d
        w1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d
        w2 = 1 - w0 - w1
        m = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
        if not m.any():
            continue
        yy, xx = Y[m], X[m] % W
        tid[yy, xx] = k
        bc[yy, xx] = np.stack([w0[m], w1[m], w2[m]], 1)
    return tid, bc


def interp(A, T, tid, bc):
    A = np.asarray(A, float)
    m = tid >= 0
    out = np.zeros(tid.shape + A.shape[1:])
    out[m] = np.einsum('nk,nk...->n...', bc[m], A[T[tid[m]]])
    return out


def dilate(img, mask, px=12):
    """fill outside the islands with the nearest inside texel (no seams under mip-mapping)"""
    d, (iy, ix) = distance_transform_edt(~mask, return_indices=True)
    out = img.copy(); f = ~mask
    out[f] = img[iy[f], ix[f]]
    return out


def height_normal(h, mu, mv, W, H, mask):
    """tangent-space normal (glTF: +Y up in the image) of a height map in metres; mu / mv = metres per uv unit"""
    gx = np.gradient(h, axis=1) * W / np.maximum(mu, 1e-3); gy = np.gradient(h, axis=0) * H / np.maximum(mv, 1e-3)
    gx = np.clip(gx, -1.2, 1.2) * mask; gy = np.clip(gy, -1.2, 1.2) * mask
    n = np.stack([-gx, gy, np.ones_like(gx)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


enc = lambda n: n * 0.5 + 0.5


# ================================================================================================ skin
def skin():
    W = H = 2048
    b = Body('alero')
    V = b.V[:NBODY]; F = b.F; FU = b.FU
    T = tris_of(F); TU = tris_of(FU)
    uv = np.stack([b.UV[:, 0], 1 - b.UV[:, 1]], 1)
    tid, bc = raster(TU, uv, W, H)
    mask = tid >= 0
    # face -> vertex attributes: positions and normals per texel of the reference body
    P = np.zeros((H, W, 3)); m = mask
    P[m] = np.einsum('nk,nkj->nj', bc[m], V[T[tid[m]]])
    N0 = vnormals(V, T)
    NN = np.zeros((H, W, 3)); NN[m] = np.einsum('nk,nkj->nj', bc[m], N0[T[tid[m]]])
    regf = b.reg[F[:, 0]]; reg = np.full((H, W), -1); reg[m] = b.reg[T[tid[m], 0]]
    import a4parts_np as AP
    # ---------------- normal map: muscle relief = unsharp mask of the body itself + a max-muscle displacement, plus pores
    A = adjacency(T, NBODY)
    lapl = ((V - smooth(A, V, 14, 0.5)) * N0).sum(1)
    lap2 = ((V - smooth(A, V, 3, 0.5)) * N0).sum(1)
    _, TG = base_pack()
    dm_ = (TG.delta(U + 'maxmuscle-averageweight', len(b.V)) - TG.delta(U + 'averagemuscle-averageweight', len(b.V)))[:NBODY]
    dm_ = np.stack([dm_[:, 0], -dm_[:, 2], dm_[:, 1]], 1) * b.scale
    mus = (dm_ * N0).sum(1); mus = mus - smooth(A, mus, 16, 0.5)
    hd = b.reg[:NBODY] == 0
    hands = np.isin(b.reg[:NBODY], [6, 9])
    k = np.where(hd, 0.25, np.where(hands, 0.25, 0.62)); k = smooth(A, k, 6, 0.5)
    hv = np.clip(lapl * k + mus * np.where(hd | hands, 0.0, 0.9) + lap2 * 0.35, -0.006, 0.006)
    hv = smooth(A, hv, 1, 0.5)
    Hm = np.zeros((H, W)); Hm[m] = np.einsum('nk,nk->n', bc[m], hv[T[tid[m]]])
    # metric of the layout
    a_, b_, c_ = uv[TU[:, 0]], uv[TU[:, 1]], uv[TU[:, 2]]
    e1, e2 = b_ - a_, c_ - a_; d = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; d = np.where(np.abs(d) < 1e-12, 1e-12, d)
    p1, p2 = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]
    Pu = (p1 * e2[:, 1:2] - p2 * e1[:, 1:2]) / d[:, None]; Pv = (p2 * e1[:, 0:1] - p1 * e2[:, 0:1]) / d[:, None]
    mu, mv = np.zeros((H, W)), np.zeros((H, W)); mu[m] = np.linalg.norm(Pu, axis=1)[tid[m]]; mv[m] = np.linalg.norm(Pv, axis=1)[tid[m]]
    mu, mv = dilate(mu, m), dilate(mv, m); mu, mv = gf(mu, 6), gf(mv, 6)
    Hm = gf(dilate(Hm, m), 5)
    af = np.asarray(Image.open(os.path.join(MT, 'skin_young_african_male.jpg')).convert('RGB'), float) / 255
    ca = np.asarray(Image.open(os.path.join(MT, 'skin_young_caucasian_male2.jpg')).convert('RGB'), float) / 255
    asi = np.asarray(Image.open(os.path.join(MT, 'skin_young_asian_male.jpg')).convert('RGB'), float) / 255
    lum = lambda x: x @ [0.3, 0.59, 0.11]
    from scipy.ndimage import binary_erosion
    me = binary_erosion(m, iterations=3)                       # island borders of the source maps bleed: use the inside only
    ca, af, asi = dilate(ca, me), dilate(af, me), dilate(asi, me)
    hp = lum(ca); hp = hp - gf(hp, 5)
    rng = np.random.default_rng(1)
    pores = gf(rng.normal(0, 1, (H, W)), 0.9) - gf(rng.normal(0, 1, (H, W)), 2.2)
    HD = SM.hands(b, P, NN, reg); hr = gf(np.where((reg == 6) & m, HD['tip'], 0), 2)                  # skinmap.py: nails, folds of the joints, tendons; the relief of the source ends where our nails begin
    n = height_normal(Hm + 0.0012 * np.clip(hp, -0.12, 0.12) * (1 - hr) + 0.000035 * pores + gf(HD['h'], 0.6) + gf(SM.veins(b, P, NN, reg, rng), 0.8), mu, mv, W, H, 1.0)
    save(enc(dilate(n, me)), 'skin_normal.jpg', 88)
    # ---------------- masks
    z, y, x = P[..., 2], P[..., 1], P[..., 0]
    head = (reg == 0) & m
    hsd = np.full((H, W), -1.0); hsd[head] = AP.hair_sd(P[head])
    hsd = np.where(head, hsd, -1)
    e1_, e2_ = gf(rng.normal(0, 1, (H, W)), 1.6), gf(rng.normal(0, 1, (H, W)), 5)
    ragged = hsd + 0.0011 * e1_ / e1_.std() + 0.0012 * e2_ / e2_.std()                # hair ends one by one, not at a stencil
    crisp = smo((ragged + 0.0022) / 0.0080)
    top = smo((z - (1.988 + 0.022 * smo((y + 0.04) / 0.12))) / 0.040)            # low fade: skin at the ears, full density 4 cm above
    lowf = smo((z - 1.965) / 0.05)
    strands = np.clip(0.5 + 0.55 * (gf(rng.normal(0, 1, (H, W)), 1.0) * 2.2), 0, 1)
    dens = {'fade': crisp * (0.06 + 0.94 * top), 'buzz': crisp * (0.35 + 0.65 * lowf) * 0.86, 'curls': crisp * (0.10 + 0.90 * top), 'afro': crisp * (0.25 + 0.75 * lowf), 'twists': crisp * (0.05 + 0.95 * top)}
    # crop, bun = straight hair pulled or cut close; high top = skin fade; shaved = shadow only; cornrows = braids from the forehead to the nape
    dens['crop'] = crisp * (0.30 + 0.70 * lowf); dens['bun'] = crisp * (0.55 + 0.45 * lowf); dens['hightop'] = crisp * smo((z - (2.006 + 0.014 * smo((y + 0.04) / 0.12))) / 0.028); dens['shaved'] = 0.24 * smo((ragged + 0.010) / 0.026) * (0.4 + 0.6 * lowf)
    ang = np.arctan2(x, np.maximum(z - 1.965, 0.004)); row = np.abs(((ang / 0.235 + 0.5) % 1) - 0.5) * 2                        # distance from the parting
    plait = 0.82 + 0.18 * np.cos((y + 0.0025 * np.sin(ang * 26)) * 2 * np.pi / 0.0085 + np.sign(np.sin(ang / 0.235 * np.pi)) * row * 1.6)
    dens['cornrows'] = crisp * (0.35 + 0.65 * lowf) * np.clip((1 - smo((row - 0.70) / 0.22)) * plait + 0.10, 0, 1)
    nape = np.where(head, 1 - smo((y + 0.030) / 0.030) * (1 - smo((z - 1.900) / 0.065)), 1.0)      # the neck line fades out, no stencil
    dens = {k_: v_ * nape for k_, v_ in dens.items()}
    # lips / lids
    isl_edge = _lid_margin(b)
    kd = cKDTree(V[isl_edge]); lid = np.zeros((H, W)); fm = head & (y < -0.09)
    dl, il = kd.query(P[fm]); up = P[fm][:, 2] > V[isl_edge][il][:, 2] - 0.0002
    lid[fm] = np.exp(-(dl / np.where(up, 0.0021, 0.0011)) ** 2) * np.where(up, 0.78, 0.26)
    a_ca = ca[..., 0] - 0.5 * (ca[..., 1] + ca[..., 2])
    mz = 1.905                                                                    # mouth height on the reference head (measured below)
    mouth = head & (y < -0.135) & (np.abs(x) < 0.034) & (np.abs(z - _mouth_z(b)) < 0.017)
    fa = a_ca[head & (y < -0.12)]
    lips = np.where(mouth, smo((gf(a_ca, 1.5) - np.percentile(fa, 72)) / 0.10), 0.0)
    brow = _brow_layer(b, P, head, W, H)
    beard_z = _beard(P, b, head)
    hidden = _hidden_mask(P, reg)                                                # under the kit: flat tone, no body detail
    cover = SM.soft(hidden.astype(float), m, 24)                                  # it fades in over three centimetres: a sharp border showed as a scratch beside the strap
    # ---------------- albedo per tone
    palms = _palm(b, reg, NN, P)
    knee = smo(1 - np.abs(z - 0.645) / 0.055) * (y < -0.03) * ((reg == 7) | (reg == 8) | (reg == 255))
    el = np.zeros((H, W))
    for s_ in 'LR':
        e = b.J[f'lowerarm01.{s_}____head']; q = np.isin(reg, [4, 5]) & m
        dd = np.linalg.norm(P[q] - (e + [0, 0.045, 0]), axis=1); t_ = np.zeros((H, W)); t_[q] = np.exp(-(dd / 0.038) ** 2); el = np.maximum(el, t_)
    blot = gf(rng.normal(0, 1, (H, W)), 38); blot /= blot.std(); blot2 = gf(rng.normal(0, 1, (H, W)), 9); blot2 /= blot2.std()
    base = {}
    for tone, hx in LK.TONES.items():
        src = af if tone >= 4 else (0.5 * af / af[head | (reg == 5)].mean(0) + 0.5 * ca / ca[head | (reg == 5)].mean(0)) if tone == 3 else (asi if tone == 2 else ca)
        limb = np.isin(reg, [4, 5, 7, 8]) & m
        fc = head & (y < -0.10) & (hsd < -0.004)
        mean_b, mean_f = src[limb & ~hidden].mean(0), src[fc].mean(0)
        wh = np.where(head, 1.0, 0.0); wh = gf(wh, 14)[..., None]
        ref_ = mean_b * (1 - wh) + (0.45 * mean_b + 0.55 * mean_f) * wh
        ratio = src / ref_
        flat = np.clip(np.where(hidden, 0.0, np.where(head, np.maximum(smo((hsd + 0.012) / 0.010), smo((y + 0.045) / 0.06) * smo((z - 1.80) / 0.05)), np.where(reg == 1, smo((y + 0.045) / 0.06), 0))), 0, 1)     # scalp (wider at the nape: the source has long hair painted there) and covered skin
        flat = np.maximum(gf(flat, 5), cover)[..., None]
        # the source is painted with its own short hair at the temples and behind the ears: outside of our hairline that reads as dirt.
        # There the skin takes the soft tone of the face around it
        ear_ = (np.abs(x) > 0.0800) & (((y + 0.053) / 0.0185) ** 2 + ((z - 1.950) / 0.034) ** 2 < 1)
        side = gf(np.where(head & ~ear_, smo((y + 0.130) / 0.020) * smo((z - 1.922 + 0.030 * smo((y + 0.045) / 0.02)) / 0.022), 0), 4)[..., None]
        ok_ = (head & (hsd < -0.010) & (y < -0.05) & (lum(ratio) > 0.80)).astype(float); so = gf(ok_, 40)[..., None]
        soft = (gf(ratio * ok_[..., None], (40, 40, 0)) + 0.02) / (so + 0.02)
        ratio = ratio * (1 - side) + side * soft
        ratio = ratio * (1 - flat) + flat
        lo_ = np.stack([gf(dilate(ratio[..., k_], me), 22) for k_ in range(3)], -1); ratio = ratio / (lo_ / lum(lo_)[..., None]) ** 0.7      # the source is green and yellow in places as large as a hand: its light and shade stay, its large stains go
        g = 0.80 if tone >= 4 else 0.92
        r = np.clip(ratio, 0.25, 2.6) ** g
        col = h2(hx) * r
        col *= (1 + 0.022 * blot + 0.014 * blot2)[..., None]
        col = SM.regions(col, tone, h2(hx), P, NN, reg, m, HD, palms, el, knee, cover, np.random.default_rng(20 + tone), np.clip(lum(r) / np.maximum(gf(lum(r), 6), 0.05), 0.6, 1.5))      # joints, palms, inner arm, neck, ears, nails, mottling
        if tone <= 2:                                          # light faces: as deep as the neck and arms, a little warmer (no pale mask)
            col = col * (1 - wh * (1 - np.array([0.93, 0.885, 0.86])))
        # warm centre of the face, lips
        fa_ = np.where(head, np.exp(-((x / 0.045) ** 2 + ((z - 1.945) / 0.05) ** 2)) * (y < -0.11), 0)[..., None]
        col *= 1 + fa_ * np.array([0.035, -0.015, -0.02])
        if tone <= 2:                                          # light faces: the nose keeps its shading but takes the hue of the cheeks (it looked frozen)
            ch_ = np.where(head, np.exp(-(((np.abs(x) - 0.045) / 0.016) ** 2 + ((z - 1.945) / 0.016) ** 2)) * (y < -0.10), 0) > 0.5; Y_ = lambda c: c @ np.array([0.30, 0.59, 0.11])
            no = 0.70 * np.where(head, np.exp(-((np.abs(x) / 0.024) ** 4 + ((z - 1.948) / 0.036) ** 4)) * (y < -0.12), 0); no = gf(no, 6)[..., None]; cr = col[ch_].mean(0)
            col = col * (1 - no) + no * cr * (Y_(col) / Y_(cr))[..., None]
        lipc = np.clip(h2(hx) * np.array([0.98, 0.74, 0.76]) + np.array([0.05, 0.012, 0.02]), 0, 1)
        col = col * (1 - 0.62 * lips[..., None]) + 0.62 * lips[..., None] * lipc * np.clip(r, 0.8, 1.2)
        x_, was, _, _ = SM.close_seams(col, b, uv, T, TU, m); fld = np.zeros((H, W, 3)); fld[m] = np.einsum('nk,nkj->nj', bc[m], x_[TU[tid[m]]])
        print('tone', tone, 'colour step at the cuts of the layout before: %.1f of 255' % was)
        base[tone] = np.clip(col + fld, 0.02, 0.97)
    for tone in base:
        c = _face_ink(base[tone], brow, lid, None, None, tone, strands)
        save(dilate(c, m), f'skin_tone{tone}.jpg', 82)
    frk = gf((rng.random((H, W)) > 0.9965).astype(float), 1.1); frk = np.clip(frk / 0.10, 0, 1) * np.where(head, np.exp(-(((z - 1.958) / 0.024) ** 2 + (np.abs(x) / 0.062) ** 4)) * (y < -0.10), 0.0)
    for ch in AP.CHARS:
        br = _brow_layer(b, P, head, W, H, ch['brow']) if 'brow' in ch else brow
        col = base[ch['tone']]
        if ch.get('freckles'):
            col = col * (1 - ch['freckles'] * 0.30 * frk[..., None] * np.array([0.6, 1.0, 1.2]))
        c = _face_ink(col, br, lid, dens[ch['hair']], beard_z.get(ch['beard']), ch['tone'], strands, ch.get('ink'))
        save(dilate(c, m), f'skin_{ch["char"]}.jpg', 84)
    # separate layers for other combinations (engine canvas): R = hair density, G = beard short, B = brows
    for hname in ('fade', 'buzz'):
        L = np.stack([dens[hname], beard_z['short'], brow], -1)
        Image.fromarray((np.clip(L, 0, 1) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(os.path.join(TEX, f'layers_{hname}.png'), optimize=True)
    # ---------------- roughness (G), AO (R)
    R = np.full((H, W), 0.53)
    fore = np.where(head, np.exp(-((x / 0.05) ** 2 + ((z - 2.028) / 0.022) ** 2)) * (y < -0.10), 0); nose = np.where(head, np.exp(-((x / 0.012) ** 2 + ((z - 1.945) / 0.018) ** 2)) * (y < -0.16), 0)
    cheek = np.where(head, np.exp(-(((np.abs(x) - 0.045) / 0.016) ** 2 + ((z - 1.955) / 0.014) ** 2)) * (y < -0.10), 0)
    R -= 0.11 * fore + 0.12 * nose + 0.07 * cheek
    sh = np.isin(reg, [2, 4]) * smo((z - 1.62) / 0.10); R -= 0.075 * sh
    R += 0.09 * np.clip(knee, 0, 1) + 0.09 * el + 0.07 * palms - 0.10 * lips
    R += np.where(head, 0.22 * crisp * top, 0)
    R = SM.gloss(R, P, NN, reg, m, HD, palms, el, knee, np.random.default_rng(11), pores)
    R = np.clip(gf(dilate(R, m), 1.0), 0.32, 0.9)
    save(np.stack([np.ones_like(R), R, np.zeros_like(R)], -1)[::2, ::2], 'skin_orm.jpg', 86)


def _lid_margin(b):
    """vertices shared by the face and the eye socket islands"""
    import scipy.sparse.csgraph as cg
    FU, UV, F = b.FU, b.UV, b.F
    e = np.concatenate([FU[:, [0, 1]], FU[:, [1, 2]], FU[:, [2, 3]]])
    lab = cg.connected_components(sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(UV), len(UV))), directed=False)[1][FU[:, 0]]
    sock = []
    for i in np.unique(lab):
        u = UV[FU[lab == i]].reshape(-1, 2)
        if u[:, 0].max() < 0.16 and u[:, 1].min() > 0.5 and u[:, 1].max() < 0.64:
            sock.append(i)
    fv = set(F[~np.isin(lab, sock)].ravel()); sv = set(F[np.isin(lab, sock)].ravel())
    return np.array(sorted(fv & sv))


def _mouth_z(b):
    """height of the lip line: the most recessed point of the front profile between nose and chin"""
    V = b.V[:NBODY]; h = (b.reg[:NBODY] == 0) & (np.abs(V[:, 0]) < 0.004) & (V[:, 2] > 1.875) & (V[:, 2] < 1.93)
    q = V[h]; zs = np.linspace(1.885, 1.925, 41); f = [q[np.abs(q[:, 2] - z_) < 0.004][:, 1].min() if (np.abs(q[:, 2] - z_) < 0.004).any() else -1 for z_ in zs]
    return float(zs[int(np.argmax(np.array(f)))])


def _brow_layer(b, P, head, W, H, name='eyebrow006'):
    P0 = np.stack([b.V[:, 0], b.V[:, 2], -b.V[:, 1]], 1)
    out = np.zeros((H, W))
    r = M.proxy(os.path.join(ASSETS, 'proxies', f'eyebrows_{name}.pack'), P0)
    Vb = np.stack([r['V'][:, 0], -r['V'][:, 2], r['V'][:, 1]], 1)
    im = np.asarray(Image.open(os.path.join(MT, f'eyebrows_{name}.png')).convert('RGBA'), float)[..., 3] / 255
    yy, xx = np.where(head & (P[..., 1] < -0.09) & (P[..., 2] > 1.965) & (P[..., 2] < 2.04))
    kd = cKDTree(P[yy, xx])
    d, i = kd.query(Vb)
    T, uvb, tex = [], [], []
    for f, fu in zip(r['faces'], r['fuv']):
        for k in range(1, len(f) - 1):
            T.append([len(uvb), len(uvb) + 1, len(uvb) + 2])
            for a in (0, k, k + 1):
                uvb.append([(xx[i[f[a]]] + 0.5) / W, (yy[i[f[a]]] + 0.5) / H]); tex.append(r['uv'][fu[a]])
    tid, bc = raster(np.array(T), np.array(uvb), W, H)
    q = interp(np.array(tex), np.array(T), tid, bc)
    m = tid >= 0
    out[m] = map_coordinates(im, [(1 - q[m][:, 1]) * im.shape[0] - 0.5, q[m][:, 0] * im.shape[1] - 0.5], order=1, mode='nearest')
    print('brow texels', int(m.sum()), 'max alpha', out.max().round(2), 'card distance', d.max().round(4))
    from scipy.ndimage import maximum_filter
    rng = np.random.default_rng(3); hairs = gf(rng.normal(0, 1, (H, W)), (0.7, 1.6)); hairs /= hairs.std()
    full = gf(maximum_filter(out, size=(6, 6)), 1.8)                              # fuller, soft-edged male brow
    return np.clip(np.maximum(full * 1.10, gf(out, 0.8) * 1.5) * (0.86 + 0.16 * hairs), 0, 1)


def _beard(P, b, head):
    rng = np.random.default_rng(9); j = gf(rng.normal(0, 1, P.shape[:2]), 2.4); j /= j.std(); j2 = gf(rng.normal(0, 1, P.shape[:2]), 9); j2 /= j2.std()
    wob = 0.0007 * j + 0.0011 * j2                                                # irregular edge: hair, not a stencil
    x, y, z = np.abs(P[..., 0]) + wob, P[..., 1], P[..., 2] + wob
    mz = _mouth_z(b)
    print('mouth z', mz)
    chinz = b.V[:NBODY][(b.reg[:NBODY] == 0)][:, 2].min()
    # upper edge: from the sideburn down the cheek to the mouth corner; lower edge: 1.5 cm under the jaw line
    side = smo((mz + 0.024 + 0.055 * smo((y + 0.135) / 0.075) - z) / 0.015)
    front = smo((y + 0.05 * 0 - (-0.2)) / 0.01)
    jaw = smo((z - (chinz - 0.008 + 0.052 * smo((y + 0.12) / 0.09))) / 0.020)
    back = 1 - smo((y + 0.075) / 0.008)
    lipz = np.exp(-(((z - mz + 0.001) / 0.0085) ** 4 + (x / 0.027) ** 4)) * (y < -0.13)
    full = np.where(head, side * jaw * back, 0) * (1 - lipz)
    must = np.where(head & (y < -0.13), np.exp(-(((z - (mz + 0.0135)) / 0.0058) ** 4 + (x / 0.031) ** 6)), 0) * (1 - lipz)
    chin = np.where(head & (y < -0.10), smo((mz - 0.013 - z) / 0.006) * jaw * (1 - smo((x - 0.021) / 0.008)), 0)
    link = np.where(head & (y < -0.11), np.exp(-(((x - 0.031) / 0.0055) ** 4)) * smo((mz + 0.014 - z) / 0.006) * jaw, 0) * (1 - lipz)
    full = np.maximum(full, must)
    strap = np.where(head, full * np.clip(1 - smo((z - (chinz + 0.030 + 0.050 * smo((y + 0.12) / 0.09))) / 0.010) + 0.0, 0, 1), 0)
    return {'full': np.clip(1.05 * np.maximum(full, 0.9 * np.maximum(chin, link)), 0, 1), 'moustache': np.clip(0.92 * must + 0.62 * chin * (x < 0.013), 0, 1), 'chinstrap': np.clip(0.80 * np.maximum(strap, chin) + 0.35 * must, 0, 1), 'stubble': 0.30 * full, 'short': 0.90 * full, 'goatee': 0.84 * np.clip(np.maximum(np.maximum(must, chin), link), 0, 1), 'none': 0.10 * full}


def _hidden_mask(P, reg):
    z, x = P[..., 2], np.abs(P[..., 0])
    return ((z > 0.80) & (z < 1.60) & np.isin(reg, [2, 3, 7, 255]) & (x < 0.30)) | ((z >= 1.60) & (z < 1.66) & (reg == 2) & (x < 0.12))


def _palm(b, reg, NN, P):
    out = np.zeros(reg.shape)
    for s_, sg in (('L', 1), ('R', -1)):
        g = lambda k: b.J[k.replace('#', s_)]
        K_, W_, I_, L_ = g('finger3-1.#____head'), g('wrist.#____head'), g('finger2-1.#____head'), g('finger5-1.#____head')
        n = np.cross(K_ - W_, L_ - I_); n /= np.linalg.norm(n)
        tt = g('finger1-3.#____tail')
        if (tt - K_) @ n < 0:
            n = -n
        m = (reg == 6) & (np.sign(P[..., 0]) == sg)
        out[m] = smo((NN[m] @ n - 0.05) / 0.45) * smo(((P[m] - W_) @ ((K_ - W_) / np.linalg.norm(K_ - W_)) + 0.004) / 0.045)     # no edge at the wrist
    return gf(out, 3)


def _face_ink(col, brow, lid, hair, beard, tone, strands, ink=None):
    ink = h2(ink or LK.HAIRCOL[tone])
    out = col.copy()
    def lay(c, a):
        a = np.clip(a, 0, 1)[..., None]
        return c * (1 - a) + ink * a
    if hair is not None:
        out = lay(out, hair * (0.74 + 0.26 * strands) * 0.97)
    if beard is not None:
        out = lay(out, beard * (0.55 + 0.45 * strands))
    out = lay(out, brow * 0.92)
    out = lay(out, lid)
    return out


# ================================================================================================ jersey and shorts: folds
BROAD = {'jersey': 0.45, 'shorts': 0.55}                       # how much of the waves wider than about 7 cm goes out of the relief


def cloth_maps(name, P, T, UV, weld, cP, cT, cUV, cW, W=2048, H=1024, size_m=(1.0, 1.0)):
    """tangent-space normal (fine drape against the game mesh), cavity AO + roughness"""
    wrap = True
    Nw = vnormals(np.asarray(P), weld[T], len(P))[weld]
    rep = np.zeros(cW.max() + 1, int); rep[cW] = np.arange(len(cW))
    Nc = vnormals(cP[rep], cW[cT], len(rep))[cW]
    tid, bc = raster(T, UV, W, H, wrap); m1 = tid >= 0
    nf = interp(Nw, T, tid, bc)
    tid2, bc2 = raster(cT, cUV, W, H, wrap); m2 = tid2 >= 0
    nc = interp(Nc, cT, tid2, bc2)
    a, b, c = cUV[cT[:, 0]], cUV[cT[:, 1]], cUV[cT[:, 2]]
    e1, e2 = b - a, c - a; d = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; d = np.where(np.abs(d) < 1e-14, 1e-14, d)
    p1, p2 = cP[cT[:, 1]] - cP[cT[:, 0]], cP[cT[:, 2]] - cP[cT[:, 0]]
    Pu = (p1 * e2[:, 1:2] - p2 * e1[:, 1:2]) / d[:, None]; Pv = (p2 * e1[:, 0:1] - p1 * e2[:, 0:1]) / d[:, None]
    m = m1 & m2
    nf = nf / np.maximum(np.linalg.norm(nf, axis=-1, keepdims=True), 1e-9); nc = nc / np.maximum(np.linalg.norm(nc, axis=-1, keepdims=True), 1e-9)
    Tu, Tv = np.zeros((H, W, 3)), np.zeros((H, W, 3)); Tu[m] = Pu[tid2[m]]; Tv[m] = Pv[tid2[m]]
    Tu -= (Tu * nc).sum(-1, keepdims=True) * nc; Tv -= (Tv * nc).sum(-1, keepdims=True) * nc
    Tu /= np.maximum(np.linalg.norm(Tu, axis=-1, keepdims=True), 1e-9); Tv /= np.maximum(np.linalg.norm(Tv, axis=-1, keepdims=True), 1e-9)
    n = np.stack([(nf * Tu).sum(-1), -(nf * Tv).sum(-1), np.maximum((nf * nc).sum(-1), 0.25)], -1)
    n[~m] = [0, 0, 1]
    n = dilate(n, m)
    for k in range(2):
        n[..., k] = gf(n[..., k], 2.0, mode=('nearest', 'wrap'))
        # broad waves are the business of the mesh and of the simulated cloth: painted into the relief they stay where they are, whatever the player does, and on a white kit they read as stains
        n[..., k] -= BROAD[name] * gf(n[..., k], (0.022 / size_m[1] * H, 0.022 / size_m[0] * W), mode=('nearest', 'wrap'))
    # extra soft creases (finer than the simulation) that follow the drape: ridged noise stretched along the fall of the cloth
    rng = np.random.default_rng(7)
    q = gf(rng.normal(0, 1, (H, W)), (46, 13), mode=('nearest', 'wrap')); q /= q.std()
    q2 = gf(rng.normal(0, 1, (H, W)), (17, 30), mode=('nearest', 'wrap')); q2 /= q2.std()
    hgt = 0.0011 * (1 - np.abs(q)) + 0.0006 * q2
    px, py = size_m[0] / W, size_m[1] / H
    cre = np.stack([-np.gradient(hgt, axis=1) / px, np.gradient(hgt, axis=0) / py], -1)
    # knit: 3 mm mesh, faint (fades out through the mip levels)
    X, Y = np.meshgrid(np.arange(W) * px, np.arange(H) * py)
    kn = 0.10 * np.stack([np.sin(2 * np.pi * X / 0.0032) * np.cos(np.pi * Y / 0.0032), np.cos(np.pi * X / 0.0032) * np.sin(2 * np.pi * Y / 0.0032)], -1)
    n[..., :2] = n[..., :2] * 1.15 + 0.42 * np.clip(cre, -0.5, 0.5) + kn * 0.6
    if name == 'shorts':
        n[..., :2] += sewing(W, H, size_m, rng, m)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    if name == 'jersey':                                      # the shoulder seam folds over: no baked detail on the last centimetres of the straps
        vv = (np.arange(H) + 0.5) / H; uu = (np.arange(W) + 0.5) / W
        fd = np.where(uu[None] < 0.5, smo((vv[:, None] - 0.205) / 0.055), smo((vv[:, None] - 0.030) / 0.055))
        n[..., 0] *= fd; n[..., 1] *= fd; n[..., 2] = np.sqrt(np.clip(1 - n[..., 0] ** 2 - n[..., 1] ** 2, 0.05, 1))
    # cavity: divergence of the fold normals, wide + narrow
    cav = 0
    for s_, w_ in ((4, 0.5), (14, 0.9)):
        g = np.gradient(gf(n[..., 0], s_, mode=('nearest', 'wrap')), axis=1) * s_ * 1.0 - np.gradient(gf(n[..., 1], s_, mode=('nearest', 'wrap')), axis=0) * s_
        cav = cav + w_ * g
    save(enc(n), f'{name}_normal.jpg', 86)
    ao = np.clip(1.0 + np.clip(cav, -1, 0.0) * 1.5, 0.55, 1)      # a fold is a line of shade, not a grey patch
    R = np.clip(0.86 + 0.05 * gf(rng.normal(0, 1, (H, W)), 1.2) - 0.03 * np.clip(cav, 0, 1), 0.6, 1)
    save(np.stack([ao, R, np.zeros_like(R)], -1)[::1, ::1], f'{name}_orm.jpg', 82)


def sewing(W, H, size_m, rng, m):
    """how the shorts are made, as slopes (x along u, y up): the cloth gathered under the elastic, the side panels, the seams front, back and inside,
    creases that run out from the crotch, the stitches of the hem"""
    x, y = (np.arange(W)[None] + 0.5) / W * size_m[0], (np.arange(H)[:, None] + 0.5) / H * size_m[1]; mode = ('nearest', 'wrap')
    noise = lambda sy, sx: (lambda q: q / q.std())(gf(rng.normal(0, 1, (H, W)), (sy, sx), mode=mode))
    h = 0.00055 * noise(46, 3.4) * np.exp(-np.maximum(y - 0.041, 0) / 0.032) + 0.0012 * noise(80, 9.0) * np.exp(-np.maximum(y - 0.041, 0) / 0.075)       # 20 % more cloth than elastic
    half = (20 + 54 * y / size_m[1]) / 1024 * size_m[0]                                     # the side panel of kits.ts shortsTexture: sewn on, a little proud, one line of stitches
    for uc in (0.0, 0.5, 1.0):
        d = np.abs(x - uc * size_m[0]); h = h + 0.0006 * smo((half - d) / 0.0016) - 0.0005 * np.exp(-((d - half + 0.0045) / 0.0011) ** 2)
    pucker = noise(3.2, 12.0)
    for uc in (0.25, 0.75):                                 # rise and inner seam; the cloth puckers along it
        d = x - uc * size_m[0]; h = h - 0.0008 * np.exp(-(d / 0.0014) ** 2) + 0.00013 * pucker * np.exp(-(d / 0.012) ** 2)
        r, a = np.hypot(d, y - 0.42 * size_m[1]), np.arctan2(0.42 * size_m[1] - y, np.abs(d))
        h = h + 0.0012 * np.sin(7.0 * a + 1.5 * noise(70, 70) + (1.1 if uc < 0.5 else 2.6)) * smo((r - 0.012) / 0.05) * np.exp(-(r / 0.125) ** 2) * smo((a + 0.45) / 0.35)
    e = size_m[1] - y                                       # metres above the edge; the coloured hem covers the first 18 mm
    for q in (0.0225, 0.0275):
        h = h - 0.0005 * np.exp(-((e - q) / 0.0010) ** 2)
    h = h + 0.00040 * noise(9, 5.0) * np.exp(-np.maximum(e - 0.018, 0) / 0.014)
    s = np.stack([-np.gradient(h, axis=1) / (size_m[0] / W), np.gradient(h, axis=0) / (size_m[1] / H)], -1)
    return np.clip(s, -0.55, 0.55) * m[..., None]


def shorts():
    t = np.load(os.path.join(WORK, 'topo.npz'))
    cloth_maps('shorts', t['fsP'], t['fsT'], t['fsUV'], t['fsW'], t['sP'], t['sT'], t['sUV'], t['sW'], size_m=(1.42, 0.597))


def cloth():
    t = np.load(os.path.join(WORK, 'topo.npz'))
    cloth_maps('jersey', t['fjP'], t['fjT'], t['fjUV'], t['fjW'], t['jP'], t['jT'], t['jUV'], t['jW'], size_m=(float(t['CJ']), float(t['YT'])))
    shorts()


# ================================================================================================ kits
def anton(size):
    for p in ('/mnt/attach/project-files/hway/gym-training-final-v02/project/Anton-Regular.ttf', '/mnt/attach/project-files/first-training-australia/build/fonts/anton.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    try:                                                      # the repository ships the font as woff2 (OFL)
        from fontTools.ttLib import TTFont
        f = TTFont(os.path.join(ROOT, 'template/public/anton.woff2')); f.flavor = None; q = os.path.join(WORK, 'anton.ttf'); f.save(q)
        return ImageFont.truetype(q, size)
    except Exception:
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', size)


# centre below the top of the pattern (v = y / YT) and height, metres on the cloth
DRAPE_X = 0.885                                              # measured: 1 m across the pattern is 0.885 m on the draped jersey (guide())
WORDMARK, FRONT_NUM, BACK_NUM = (0.322, 0.040), (0.438, 0.160), (0.335, 0.265)


def jersey_canvas(kit, num='23', W=2048, H=1024, name='E2A'):
    """the same recipe the engine paints on a canvas; every size in metres on the cloth, converted with px/m in u and v"""
    t = np.load(os.path.join(WORK, 'topo.npz')); CJ, YT = float(t['CJ']), float(t['YT'])
    K = LK.KITS[kit]; kx, ky = W / CJ, H / YT; kt = kx / DRAPE_X      # text is drawn wider by what the drape takes up
    im = Image.new('RGB', (W, H), K['jersey']); d = ImageDraw.Draw(im)
    # side panels under the arms: a tapered band with a thin second line
    for uc in (0.0, 0.5, 1.0):
        x = uc * W
        for half, col in ((0.040, K['panel2']), (0.034, K['panel'])):
            pts_l, pts_r = [], []
            for v in np.linspace(0, 1, 40):
                w = half * (1.0 + 0.35 * (v - 0.45) ** 2 * 4) * kx
                pts_l.append((x - w, v * H)); pts_r.append((x + w, v * H))
            d.polygon(pts_l + pts_r[::-1], fill=col)
        w = 0.021 * kx
        d.polygon([(x - w, 0), (x + w, 0), (x + w * 1.4, H), (x - w * 1.4, H)], fill=K['jersey'])

    def text(s, u, yc_m, h_m, stroke, fill, line, track=0):
        S = 4
        f = anton(int(h_m * 1000 / 0.73)); bb = f.getbbox(s, stroke_width=0)
        sw = int(stroke * 1000)
        im2 = Image.new('L', (bb[2] - bb[0] + 6 * sw + 20, bb[3] - bb[1] + 6 * sw + 20), 0); im3 = im2.copy()
        o = (3 * sw + 10 - bb[0], 3 * sw + 10 - bb[1])
        ImageDraw.Draw(im2).text(o, s, font=f, fill=255); ImageDraw.Draw(im3).text(o, s, font=f, fill=255, stroke_width=sw)
        g = np.asarray(im2); hh = np.where(g.max(1) > 0)[0]; scale = h_m * 1000 / (hh[-1] - hh[0] + 1)
        w_px, h_px = int(im2.width * scale / 1000 * kt), int(im2.height * scale / 1000 * ky)
        for a, c in ((im3, line), (im2, fill)):
            q = a.resize((w_px, h_px), Image.LANCZOS)
            im.paste(Image.new('RGB', q.size, c), (int(u * W - w_px / 2), int(yc_m * ky - h_px / 2)), q)
    text(num, 0.25, FRONT_NUM[0], FRONT_NUM[1], 0.0070, K['number'], K['outline'])
    text(name, 0.25, WORDMARK[0], WORDMARK[1], 0.0, K['number'], K['number'])
    text(num, 0.75, BACK_NUM[0], BACK_NUM[1], 0.0085, K['number'], K['outline'])
    return im


def shorts_canvas(kit, W=1024, H=512):
    K = LK.KITS[kit]
    im = Image.new('RGB', (W * 2, H * 2), K['shorts']); d = ImageDraw.Draw(im); W, H = W * 2, H * 2
    for uc in (0.0, 0.5, 1.0):                                # outer side of each leg
        x = uc * W
        def band(h0, h1, col):
            d.polygon([(x - h0 * W, 0), (x + h0 * W, 0), (x + h1 * W, H), (x - h1 * W, H)], fill=col)
        band(0.030, 0.062, K['panel2']); band(0.025, 0.056, K['panel']); band(0.014, 0.034, K['shorts'])
    return im.resize((W // 2, H // 2), Image.LANCZOS)


def kits():
    for k in LK.KITS:
        jersey_canvas(k).save(os.path.join(TEX, f'jersey_{k}.jpg'), quality=88)
        shorts_canvas(k).save(os.path.join(TEX, f'shorts_{k}.jpg'), quality=88)
        print('kit', k, flush=True)


# ================================================================================================ shoes (u = toe 0 -> collar 1, v = 0 top centre, .25 lateral, .5 sole / heel, .75 medial)
def shoes():
    """the E2A shoe (a4shoe.py): painted in centimetres on the shoe itself, so a circle is a circle when you look at the shoe from the side. Gold
    quarter ball on the heel, quiet knit, gold eyelets, E2A on the heel and on the tongue label. NOTHING may repeat along the side (no stripes)"""
    import a4shoe as SH
    W, H = 2048, 1024
    P, UV, deg, _ = SH.grid('0'); F = SH.upper_tris(*P.shape[:2]); tid, bc = raster(F, UV.reshape(-1, 2), W, H)
    X = interp(P.reshape(-1, 3), F, tid, bc); X = dilate(X, tid >= 0, 0); s, w, h = X[..., 0], X[..., 1], X[..., 2]
    u, v = np.meshgrid((np.arange(W) + 0.5) / W, (np.arange(H) + 0.5) / H); a = np.minimum(v, 1 - v) * 360                    # a = angle from the middle of the instep
    e = 0.05; ss = lambda x, k=e: smo(x / k + 0.5); Y = np.radians(a) * 4.6
    mu, mv = (gf(np.linalg.norm(np.gradient(X, axis=ax), axis=-1), 4) * n / 100 for ax, n in ((1, W), (0, H)))
    # ---- overlays (1 = there)
    cx, cy, R0 = 1.6, 4.4, 10.3; dx, dy = s - cx, h - cy; rr = np.hypot(dx, dy); ball = ss(R0 - rr)
    fi = np.radians(66); al, ac = dx * np.cos(fi) + dy * np.sin(fi), -dx * np.sin(fi) + dy * np.cos(fi)                       # along and across the middle seam of the ball
    seam = np.maximum(ss(0.14 - np.abs(ac)), ss(0.14 - np.abs(np.hypot(al, ac + 1.28 * R0) - 0.92 * R0))) * ball
    back = ss(2.5 - np.abs(w)) * (s < 4.2) * (h > 6.8); seam = seam * (1 - back)
    toe = ss(s - (30.5 - 0.12 * w ** 2)); mud = ss(3.9 + 0.012 * (s - 19) ** 2 - h) * (1 - ball)
    lim = lambda deg_, s1: deg_ * np.sqrt(np.clip(1 - (np.maximum(s - 23.0, 0) / (s1 - 23.0)) ** 2, 0, 1))
    da = np.radians(1.0) * np.maximum(np.hypot(h - 4.6, w), 2.5)                                                              # centimetres per degree
    thr = ss((lim(SH.THROAT, 24.5) - a) * da); stay = ss((lim(48.0, 26.3) - a) * da) * (1 - thr)
    rim = np.interp(v * 360, deg, P[-1, :, 2]); collar = ss(h - (rim - 1.55)) * (1 - thr); ball, seam = ball * (1 - collar), seam * (1 - collar)
    # ---- small things: eyelets, painted laces (seen on the distant player), stitches, holes of the knit
    eye_ = np.full(s.shape, 9.0); lace = np.zeros(s.shape)
    for i, l in enumerate(SH.ROWS):
        lean = 0.32 * (1 if i % 2 else -1)
        for g in (-1, 1):
            q = SH.over(l + lean * g, g * (SH.EYE + 1.5)); eye_ = np.minimum(eye_, np.linalg.norm(X - q, axis=-1))
        L = SH.over(l + lean * np.linspace(-1, 1, 15), np.linspace(-1, 1, 15) * SH.EYE)
        for p, q in zip(L[:-1], L[1:]):
            t = np.clip(((X - p) @ (q - p)) / ((q - p) @ (q - p)), 0, 1); lace = np.maximum(lace, ss(0.40 - np.linalg.norm(X - p - t[..., None] * (q - p), axis=-1)))
    hole, ring_ = ss(0.17 - eye_), ss(0.36 - eye_) * ss(eye_ - 0.17)
    dash = lambda q, on: ss(0.045 - np.abs(on), 0.05) * ss(0.13 - np.abs((q / 0.42) % 1 - 0.5) * 0.42, 0.04)
    st = np.maximum.reduce([dash(np.arctan2(dy, dx) * R0, R0 - rr - 0.28) * ball, dash(s, 3.9 + 0.012 * (s - 19) ** 2 - h - 0.24) * (1 - ball) * (1 - toe), dash(s - h, (lim(48.0, 26.3) - a) * da - 0.26) * (1 - thr), dash(v * 34, h - rim + 1.25) * (1 - thr)]) * (1 - back)
    quiet = np.maximum.reduce([ball, toe, mud, stay, thr, collar])
    gx, gy = s / 0.62, Y / 0.50; row = np.floor(gy); fx, fy = (gx + 0.5 * (row % 2)) % 1 - 0.5, gy % 1 - 0.5
    k = np.clip(1 - np.abs(s - 26.4) / 4.2, 0, 1) * np.clip(1 - np.abs(a - 20) / 62, 0, 1); k2 = np.clip(1 - np.hypot((s - 14.6) / 4.6, (h - 7.0) / 2.9), 0, 1); size = 0.24 * np.sqrt(np.maximum(k, k2 * 0.8))
    perf = ss(size - np.hypot(fx * 0.62, fy * 0.95), 0.05) * (size > 0.05) * (1 - quiet)
    knit = np.sin(2 * np.pi * s / 0.17 + 1.6 * np.sin(2 * np.pi * Y / 0.34)) * (1 - quiet); ribs = np.sin(2 * np.pi * h / 0.42) * toe
    # ---- lettering, sampled in centimetres
    def word(t, size, x, y):
        """mask of a word with capitals `size` cm high, centred at (0, 0) of the plane x (reading direction), y (up)"""
        q = 60; f = anton(int(size * q / 0.73)); b = f.getbbox(t); im = Image.new('L', (b[2] - b[0] + 20, b[3] - b[1] + 20)); ImageDraw.Draw(im).text((10 - b[0], 10 - b[1]), t, font=f, fill=255)
        m = np.asarray(im, float) / 255; return map_coordinates(m, [m.shape[0] / 2 - y * q, m.shape[1] / 2 + x * q], order=1, cval=0)
    heel = word('E2A', 2.2, -w, h - 9.1) * (s < 4.2) * ss(3.0 - np.abs(w))
    # ---- the free part of the picture: tongue, collar, pull tab
    B = {k_: ((u > b[0] - 0.012) & (u < b[1] + 0.012) & (v > b[2] - 0.02) & (v < b[3] + 0.02), (u - b[0]) / (b[1] - b[0]), (v - b[2]) / (b[3] - b[2]) * 2 - 1) for k_, b in SH.BOX.items()}
    mt, lt, qt = B['tongue']; lt = lt * (SH.TOP + 1.6) - 0.2; wt = qt * 1.95; label = ss(1.42 - np.abs(wt)) * ss(0.95 - np.abs(lt - 13.75)) * mt; tw = word('E2A', 1.12, wt, lt - 13.75) * mt
    mesh = np.hypot((lt / 0.30 + 0.5 * (np.floor(wt / 0.26) % 2)) % 1 - 0.5, (wt / 0.26) % 1 - 0.5) < 0.24
    mc, lc, qc = B['collar']; mb, lb, qb = B['tab']; free = mt | mc | mb
    # ---- height in metres -> normals
    hgt = 0.0009 * ball - 0.0009 * seam + 0.0009 * toe + 0.0005 * mud + 0.0010 * stay + 0.0007 * collar + 0.0004 * heel + 0.00022 * st - 0.0009 * perf - 0.0012 * hole + 0.0006 * ring_ + 0.00010 * knit + 0.00022 * ribs + 0.0014 * lace * thr - 0.0012 * thr
    hgt = np.where(free, 0, hgt); hgt = np.where(mt, 0.0006 * label + 0.0003 * tw - 0.0004 * mesh * (1 - label), hgt); hgt = np.where(mc, 0.0002 * np.sin(qc * np.pi * 60), hgt); hgt = np.where(mb, 0.0003 * np.sin(qb * 30) + 0.0004 * (np.abs(qb) > 0.78), hgt)
    mu = np.where(free, 0.42, np.clip(mu, 0.12, 0.9)); mv = np.where(free, 0.19, np.clip(mv, 0.10, 0.6))
    save(enc(height_normal(gf(hgt, 0.8), mu, mv, W, H, 1.0)), 'shoe_normal.jpg', 82)
    edge = 0
    for m in (ball, toe, mud, stay, collar, thr):
        g = np.hypot(*np.gradient(gf(m, 1.6))); edge = np.maximum(edge, g / max(np.percentile(g[g > 0], 99.5), 1e-6))
    for kit, K in LK.KITS.items():
        c = lambda n_: h2(K[n_]); base, acc, ink, over_ = c('shoe'), c('accent'), c('ink'), c('overlay'); q = np.ones(s.shape + (3,)) * base * (0.985 + 0.03 * knit)[..., None]

        def lay(m, col, k_=1.0):
            nonlocal q
            m = (m * k_)[..., None]; q = q * (1 - m) + m * np.asarray(col)
        lay(perf, base * 0.42); lay(mud, over_); lay(toe, over_ * (0.98 + 0.02 * ribs[..., None])); lay(collar, over_); lay(ball, acc); lay(stay, over_); lay(seam, ink); lay(heel, ink)
        lay(np.clip(edge, 0, 1) * (1 - ball * 0.4), q * 0.62, 0.8); lay(st, base * 0.72 + 0.10, 0.75); lay(thr, base * 0.88); lay(thr * ss(a - 21, 9), base * 0.30); lay(lace * thr, c('lace')); lay(lace * (1 - thr) * stay * ss(0.30 - np.abs(eye_), 0.2), c('lace')); lay(ring_, acc); lay(hole, ink * 0.5)
        t_ = np.ones(s.shape + (3,)) * over_ * (1 - 0.30 * mesh)[..., None]; t_ = t_ * (1 - label[..., None]) + acc * label[..., None]; t_ = t_ * (1 - tw[..., None]) + ink * tw[..., None]; t_ = t_ * (1 - 0.55 * ss(3.0 - lt, 3.0))[..., None]
        q = np.where(mt[..., None], t_, q); q = np.where(mc[..., None], over_, q); q = np.where(mb[..., None], np.where((np.abs(qb) > 0.74)[..., None], ink, acc), q)
        save(np.clip(q, 0, 1), f'shoe_{kit}.jpg', 86)


# ================================================================================================ small shared maps
def small():
    im = Image.open(os.path.join(MT, 'eyes_darkbrown.png')).convert('RGBA')
    a = np.asarray(im, float) / 255; bg = np.array([0.80, 0.775, 0.75])
    c = a[..., :3] * a[..., 3:] + bg * (1 - a[..., 3:])
    # sclera a little darker and warmer than white (eyes must not glow), iris kept dark
    l = c.mean(-1, keepdims=True); c = np.where(l > 0.5, c * [0.86, 0.82, 0.79], c * 1.25)
    Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(os.path.join(TEX, 'eye.jpg'), quality=90)
    # rib knit: 1 uv = 5 cm, 14 ribs
    n = 256; x = np.arange(n) / n
    h = 0.0007 * np.abs(np.sin(np.pi * x * 14)) ** 0.6
    H_ = np.tile(h, (n, 1)); gx = (np.roll(H_, -1, 1) - np.roll(H_, 1, 1)) / 2 * n / 0.05
    N = np.stack([-gx, np.zeros_like(gx), np.ones_like(gx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    save(enc(N), 'rib_normal.jpg', 88)
    # curls: tileable worley cells with a swirl
    rng = np.random.default_rng(4); m = 512; pts = rng.random((150, 2)); Q = np.concatenate([pts + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)])
    X, Y = np.meshgrid((np.arange(m) + 0.5) / m, (np.arange(m) + 0.5) / m); g = np.stack([X, Y], -1).reshape(-1, 2)
    d, i = cKDTree(Q).query(g, k=2)
    ang = np.arctan2(g[:, 1] - Q[i[:, 0], 1], g[:, 0] - Q[i[:, 0], 0]); ph = rng.random(150)[i[:, 0] % 150] * 6.28
    h = 0.0022 * np.sqrt(np.clip(1 - (d[:, 0] / 0.062) ** 2, 0, 1)) + 0.0006 * np.sin(ang * 1.0 + d[:, 0] * 260 + ph)
    h = gf(h.reshape(m, m), 1.1, mode='wrap'); s = m / 0.055
    N = np.stack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * s, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 * s, np.ones((m, m))], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    save(enc(N), 'curl_normal.jpg', 86)


def guide():
    """UV guide of the jersey: pattern, 5 cm grid, number boxes; measured texel density and stretch"""
    t = np.load(os.path.join(WORK, 'topo.npz')); CJ, YT = float(t['CJ']), float(t['YT'])
    W, H = 2048, 1024
    kx, ky = W / CJ, H / YT
    im = Image.new('RGB', (W, H + 230), '#FFFFFF'); d = ImageDraw.Draw(im)
    P, T, UV = t['jP'], t['jT'], t['jUV']
    p1, p2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
    M_ = UV * [CJ, YT]; a, b = M_[T[:, 1]] - M_[T[:, 0]], M_[T[:, 2]] - M_[T[:, 0]]
    dt = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    Pu = (p1 * b[:, 1:2] - p2 * a[:, 1:2]) / dt[:, None]; Pv = (p2 * a[:, 0:1] - p1 * b[:, 0:1]) / dt[:, None]
    su, sv = np.linalg.norm(Pu, axis=1), np.linalg.norm(Pv, axis=1); sh = np.degrees(np.arccos(np.clip((Pu * Pv).sum(1) / (su * sv), -1, 1))) - 90
    c = UV[T].mean(1)
    zones = {}
    for nm, (u, yc, h, w) in {'front number': (0.25, FRONT_NUM[0], FRONT_NUM[1], 0.20), 'back number': (0.75, BACK_NUM[0], BACK_NUM[1], 0.32), 'wordmark': (0.25, WORDMARK[0], WORDMARK[1] + 0.02, 0.24)}.items():
        q = (np.abs(c[:, 0] - u) * CJ < w / 2) & (np.abs(c[:, 1] * YT - yc) < h / 2)
        zones[nm] = dict(stretch_u=[round(float(x), 3) for x in np.percentile(su[q], [5, 50, 95])], stretch_v=[round(float(x), 3) for x in np.percentile(sv[q], [5, 50, 95])], shear_deg=round(float(np.percentile(np.abs(sh[q]), 95)), 1))
    for k, tr in enumerate(T):
        s_ = max(abs(su[k] - 1), abs(sv[k] - 1)); g = int(np.clip(255 - s_ * 900, 90, 250))
        d.polygon([tuple(UV[i] * [W, H]) for i in tr], fill=(255, g, max(60, g - 20)) if s_ > 0.05 else (232, 240, 250), outline=(205, 212, 222))
    f1, f2, f3 = anton(34), anton(22), anton(60)
    for i in range(int(CJ / 0.05) + 1):
        for s_ in (-1, 1):
            for u0 in (0.25, 0.75):
                x = (u0 * CJ + s_ * i * 0.05) * kx
                if abs(x - u0 * W) <= W * 0.25 + 1:
                    d.line([(x, 0), (x, H)], fill=(170, 184, 205) if i % 2 else (120, 140, 170), width=1)
    for i in range(int(YT / 0.05) + 1):
        d.line([(0, i * 0.05 * ky), (W, i * 0.05 * ky)], fill=(170, 184, 205) if i % 2 else (120, 140, 170), width=1)
    d.line([(W / 2, 0), (W / 2, H)], fill='#0B1C3D', width=4)
    for nm, (u, yc, h, w) in {'WORDMARK 4 cm': (0.25, WORDMARK[0], WORDMARK[1], 0.16), 'FRONT NUMBER 16 cm': (0.25, FRONT_NUM[0], FRONT_NUM[1], 0.20), 'BACK NUMBER 26.5 cm': (0.75, BACK_NUM[0], BACK_NUM[1], 0.33)}.items():
        bx = [(u * CJ - w / 2) * kx, (yc - h / 2) * ky, (u * CJ + w / 2) * kx, (yc + h / 2) * ky]
        d.rectangle(bx, outline='#A9842F', width=6); d.text((bx[0] + 10, bx[1] + 4), nm, font=f2, fill='#A9842F')
    d.text((W * 0.25 - 190, H - 110), 'FRONT  u = 0.25', font=f3, fill='#0B1C3D'); d.text((W * 0.75 - 180, H - 110), 'BACK  u = 0.75', font=f3, fill='#0B1C3D')
    d.line([(0, 0.725 * H), (W, 0.725 * H)], fill='#C9A24D', width=3); d.text((12, 0.725 * H + 4), 'waistband (below: inside the shorts)', font=f2, fill='#A9842F')
    d.text((12, 6), 'his right side', font=f2, fill='#0B1C3D'); d.text((W / 2 + 12, 6), 'his left side', font=f2, fill='#0B1C3D')
    y = H + 12
    d.text((16, y), 'E2A ATHLETES A4: JERSEY UV GUIDE.  v 0 = top, v 1 = hem edge.  Grid 5 cm on the cloth.', font=f1, fill='#0B1C3D')
    d.text((16, y + 48), f'Canvas 2048 x 1024: {kx / 100:.1f} px/cm across, {ky / 100:.1f} px/cm down.  The drape takes up 11.5 % across: draw text with ctx.scale(1, {ky / kx * DRAPE_X:.3f}).', font=f2, fill='#0B1C3D')
    for j, (nm, z_) in enumerate(zones.items()):
        d.text((16, y + 86 + 32 * j), f'{nm}: stretch across {z_["stretch_u"]}, down {z_["stretch_v"]} (5 %, median, 95 %; 1 = no stretch), shear 95 % {z_["shear_deg"]} deg', font=f2, fill='#0B1C3D')
    im.save(os.path.join(OUTDIR, 'jersey_uv_guide.png'), optimize=True)
    zones['px_per_cm'] = [round(kx / 100, 2), round(ky / 100, 2)]
    # waistband height on the cloth
    print(json.dumps(zones)); json.dump(zones, open(os.path.join(WORK, 'uv_stats.json'), 'w'))


if __name__ == '__main__':
    import time
    todo = sys.argv[1:] or ['skin', 'cloth', 'kits', 'shoes', 'small']
    for f in todo:
        t = time.time(); globals()[f](); print('--', f, '%.1fs' % (time.time() - t), flush=True)
